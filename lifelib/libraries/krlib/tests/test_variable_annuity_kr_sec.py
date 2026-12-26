"""In-force tests for VA_KR_SEC: the splice, future business, counts, regeneration.

``VA_KR_SEC`` is ``VA_KR_S`` taught to run in force at a valuation date (KRLIB-SEC-PLAN.md,
milestone M17, after Term's M1 and Immediate's M15, and after USLIB-SEC-PLAN.md's
``VA_US_SEC`` for the funds and JPLIB-SEC-PLAN.md's ``Annuity_JP_SEC`` for the amount struck
at the switch), and represented so that it compiles under modelx-cython (milestone M18, the
C step, after Term's M2, Immediate's M16 and ``VA_US_SEC``'s), which left the numbers as
the E step made them.  It runs on two clocks: ``t`` counts months from the valuation date,
the same month for every model point, and ``duration_mth(t)`` counts the months since the
계약일, ``duration_mth_init() + t``.  A model point may be a contract already in force at
the valuation date, in its 연금개시 전 보험기간 (deferral) or in payment after it, one
issued at it, or one to be issued after it, as in ``basiclife/BasicTerm_SE``.  Its count
is Term's chassis, ``BEF_NB`` carried one cell a month through the month's decrements; and
a contract in force opens with the value of each 특별계정 fund, the 이미 납입한 보험료
(premiums paid, the strike of both guarantees) and the 중도인출 to date, and in payment
with the 연금 연액 struck at its 연금개시 and the count that annuitised, history.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``VA_KR_S``, and ``test_model_conventions_kr.py`` asserts
that cell by cell on the twins of S's ten new-business points (T1), so every golden of
``test_variable_annuity_kr.py`` holds on this model with no number copied.  The conventions
also hold the SEC family's other rules: every frame opens at ``t = 0``, ``pols_if`` is
``BEF_DECR``, which is ``BEF_NB`` plus the month's new business, new business enters once,
and nothing happens before issue.  This module holds the rest of the plan's tests (its §5)
and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  each of S's four reports, the statement cells no report or check reads among them, and
  each residual within a tenth of its check's tolerance, month by month where the check's
  tolerance scales with the month's amounts.  The months straddle the product's events
  (KRLIB-SEC-PLAN.md §6.9): the first anniversary, the GMAB premium charge's and the
  surrender charge's ends, 납입완료, the three de-riskings before the 연금개시, the 연금개시 itself, the
  annuity's anniversaries and the 보증기간's end, the 중도인출's anniversaries, and the frame's last
  month.  Eight variants of S's points, in a copy of S's tables, add both modules on the
  anchor, a 15% path binding the 50%, cumulative and residual caps of the 중도인출, a −60% path
  exhausting the account, the 추가납입 at its 200% cap, a set of three funds, the longest cover
  the contract issues, and two paths on which the funds earn apart, the one the floor holds
  on and the one it does not.  The two charge lines ``VA_KR_S`` ships at 0, the 기타비용 and the
  third-party fund costs, are switched on throughout the splice.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, none reads beyond ``t + 1``;
  on the committed points no recursion runs backward over the frame; the policy clock is a
  closed form; each chain, called cold, runs one cell a month back to its base, at the
  longest cover the contract issues; no cell a chain recurses through formats a refusal;
  and a fund's month is its instants' steps grown, to the last bit.
* T4, the count algebra: the count rolls forward through its new business and its
  decrements, ``result_pols`` is S's report with the new business beside it, multiplying
  ``policy_count`` and the annuitised count by 2.5 multiplies every flow and every counted
  cell by 2.5 and moves no per-contract value, and the count check closes on a million
  contracts.
* T5, validation: each malformed row of the table is refused as it is read, naming its
  point, a 납입기간 off the menu, a deferral below the minimum, a fund a set does not hold
  and a state no contract holds among them; each assumption table, malformed or holding a
  value that is not a number in its range, is refused before a value of it is read, naming
  its lines, and a read beyond a table is refused naming the point; the future horizon is a
  Reference that bounds future business; a point past its frame, one the contract does
  not issue and an opening state ``VA_KR_S`` never reaches, a strike above the premiums
  paid, or below them with nothing withdrawn, and withdrawals to date before any can
  fall, are refused by the frame, each value just past a bound, in the frame's order;
  each Reference not a finite number, or outside its domain, is refused on every point;
  each range of the table, of the assumption tables and of the References is refused one
  float past its edge; the edges of the interface, of each bound, of each table's range
  and of each Reference's domain are accepted, and the 납입기간 the contract writes; and
  so is every state ``VA_KR_S`` reaches.
* T6, regeneration: the committed ``model_point_table_sec.csv`` is what the generator makes
  of ``VA_KR_S`` and its tables as they stand.
* Then the product's own facts: the two clocks on the shipped points; the acquisition
  expense on new business alone; the premium's end, the charge windows, the de-risking,
  the 중도인출 and the annuity on the policy clock; the committed rows continuing their S
  points; each fund, the strike, the withdrawals to date, the annuity in payment and the
  annuitised count read rather than recomputed, each reader held by value, and a table
  changed at the valuation date reaching back over no month already run (UKLIB-SEC-PLAN.md
  K14); the gross premiums paid summed from issue in S's order; each floor and cap keeping
  a NaN; each check failing a residual that is not a number; the values outside cover; the
  block; an in-force extract; the runner; the docstrings; and what the default grid
  reaches.
* The C step's representation, in modelx: the sums S takes with ``sum`` over a set's
  funds, the account at each instant and at the month's end, the month's income and fees,
  the 채권형 weight and the de-risking, are S's bits, written out as ``sum`` compensates from
  Python 3.12: Python 3.11's ``sum`` adds left to right, and there S's sums part from
  these on a set of three funds or more, so their bits skip, naming 3.11, and the rest is
  held, the sums of rows opened by hand among it, each its own terms so added where their
  reverse order or a plain sum parts from it; the account, the month's income and its 운용보수
  summed to an infinity are S's infinities, and so is an opening account past the largest
  float, each loop's finite guard holding; each fund of a set written out of its ids'
  order opens at its own column, and a de-risking into 채권형 at nil splits its amount by
  their count, as S does; the claims total is S's chain of ``+``, bit for bit and at an
  infinite total, its order unable to show, no more than two kinds paying in a month; each
  decode is S's reading of its text, on every value a column can hold; each reader refuses
  a key outside its table at both ends, the mortality arrays held from the table's first
  age, and a set holding a fund past ``fund_id_max`` is refused; each ``Data`` vector is
  the int64 or float64 its docstring states, of the shape and from the source it states,
  and each code the value the *Codes* table states; each parameterless cell returns a
  Python number; the spec's sizes and the sample's recursion limit are what their comments
  derive; the runner rebuilds exactly when a source is newer; what the vectors cannot
  hold, or a cell cannot take, is refused; a power past the largest float raises Python's
  own error, and one from a base that is not finite returns what S's returns; and each
  fund, return, band and charge vector is the file's on tables that move every value, the
  crediting table's bases out of their sorted order among them, and the twins and a row
  restated on a set written out of its ids' order S's there, the 부가보험료 rate by its bits.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid, at
  the contract's extremes, every cache to its last index, on points counting no policy,
  on keys written as floats, at an account and a claims total past the largest float,
  where a compensated total parts from a plain one, on tables that move every vector, on
  rows opened at the edges of the opening state and beside a set no point holds, each
  with the model's ``also``, every code no swept cell reads, which a test holds to the
  codes each cell takes in modelx, row by row; the mortality arrays from the table's first
  age; the quantities struck at the 연금개시 NaN after it; the refusals, message for
  message, each naming its point's label on an extract; the deepest cold call of each
  chain on a 1 MiB stack; a Reference set late; and the runner.
  ``test_compiled_conventions_kr.py`` holds C3, C4 on the committed points, with the same
  ``also``, and the release.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``kr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (KRLIB-SEC-PLAN.md KR6).  T2 and T3 over every S point
and variant at the months of its events, 336 cases, run by default on a core of 24 splices
and 5 futures, chosen so that between them they reach every branch, every opening-state
column, every kind of valuation month, each of the contract's boundaries and both sides of
every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``KRLIB_SEC_FULL=1`` is set.  So do the other cases of the tests over the committed
points, T4's two, the checks' NaN test, the committed rows against S, the guards, the
extract's and the float keys' (``GRIDS``), as in Term's module: the default run takes five
points among which every counted cell is nonzero and the count check's scaling shows
(``CORE_POINTS``), or two where the test asks only how a table is read (``KEYED_POINTS``),
and the full grid the rest.  And so do the contract's edges projected whole, the runner's
in-force points and its block, the chains' depths on the row issued 120 months on, and the
table cases beyond a case of each kind of fault (``UNREADABLE_CORE``,
``TABLE_EDGES_CORE``), so that the default run keeps within KR6's five minutes.  They are
never dropped: one leg of the CI matrix sets it, and ``KRLIB_SEC_FULL=1 python -m pytest -m
sec_full lifelib/libraries/krlib/tests/test_variable_annuity_kr_sec.py`` runs them alone.
Each splice row is released once it has been read (``_release``), as ``run_sec.py
--block`` releases its points.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest.variable_annuity`` reads S under its default name, and reading a model under a
name in use renames the open one.  No test writes inside the library tree: every changed
input goes through ``kr_sec_support.temp_inputs`` into a temporary directory, because a CSV
added beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``kr_registry.point_keys`` and the ItemSpaces from
``kr_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing, an instant or a kind is passed through
``_code``, which gives the model's int Reference of its name, as at stage ``"EC"``, and the
string where the model has none, as S and this model at stage ``"E"``; every comparison
with S passes ``kr_sec_support.codes`` and the spec's ``twin_arg_map``, which maps S's
total, ``claims(t)``, to ``ALL``.

What Term's and Immediate's modules hold that this one does not, and why: Term's 부활 pool,
waived share, premium of the term under way and renewal decline, and Immediate's survival,
persistency and pricing at inception, which this product has none of; the caps on a rate,
since ``VA_KR_S`` caps no rate (KRLIB-SEC-PLAN.md §6.9: mortality and lapse are read
uncapped, ``Data`` holding each table's rates to probabilities), so that its floors and caps
of values, each written to keep a NaN, are held instead; the expense inflation's clock,
since the model has no expense inflation, nor any input on the valuation clock (§6.9,
*Decided* 1 and 2); the test of a Reference held where no point refuses it, since every
Reference of this model's ``Projection`` is refused on every point when it is not finite;
the caps' compiled test, since every cap of a value, the 중도인출's three, the 추가납입's
and the 월공제액's at an account run dry, binds on the splice grid's core, which the
compiled C4 compares; the order of the claims total, which no row can show, two kinds at
most paying in a month; and a zero divisor, which no accepted input brings, every
division being guarded by its formula or by a quantity ``Data`` or ``proj_len()`` holds
above 0.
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
from kr_sec_support import _VA_CODED, _va_c4_also

SEC, TWIN = "VA_KR_SEC", "VA_KR_S"
TABLE = "model_point_table_sec.csv"
MORT, LAPSE, FUND, CHARGE = ("mort_table.csv", "lapse_table.csv", "fund_table.csv",
                             "charge_table.csv")
RISK, RETURN, CREDIT = "risk_prem_table.csv", "return_scenario.csv", "crediting_table.csv"
SPEC = SEC_SPECS[SEC]

# The terminal age S's frame runs to, its omega_age Reference, and the table's last.
OMEGA = 120

# S's ten new-business points: the worked-example anchor, 남자 보험나이 40, 기본보험료
# 300,000 won a month, 10년납, 연금개시나이 60, 보증형, 채권형 50% / 주식형 50%, on the base
# path (1); the same female (2); the 미보증형 (3); on the low path, the GMAB in the money at
# the 연금개시 (4); on the high path (5); 5년납 from 55 to 65 on the 80/20 rung, its
# surrender charge at the statutory cap (6); 5년납 from female 48 to 60 on the 70/30 rung
# (7); the 추가납입 at 100% from 35 (8); the 중도인출, 10% a year from the eleventh
# anniversary, from female 45 to 62 (9); and the issue envelope, female 70 to 80 at the
# 1,000,000-won maximum on the floor-only crediting basis (10).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)

# Eight more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed in its columns alone, on tables the splice's copy holds
# besides S's (SPLICE_EDITS), to reach what S's own points cannot (KRLIB-SEC-PLAN.md §6.9,
# *Splice months*, its variants V101 to V108):
#
# 11 (V101), S point 1 with both modules on, the 추가납입 at 100% and the 중도인출 at 10%
#   from the third anniversary: the ten-year cumulative cap read, the 10% ratio binding;
# 12 (V102), S point 1 at 1,000,000 won a month, 5년납, on a 15% path, 80% withdrawn from the
#   first anniversary: the 50% cap binding from 12, the cumulative cap at 84 and the
#   5,000,000-won residual from 120;
# 13 (V103), S point 1 from 25, 5년납, on a −60% path, the 중도인출 on from the first
#   anniversary: the account exhausted at 114, the 월공제액 capped at it for 306 months, and
#   the withdrawal's nil base at each anniversary after it;
# 14 (V104), S point 8 with the 추가납입 at the 200% cap, where its room equals the month's
#   payment in the last paying month (KRLIB-SEC-PLAN.md §6.9, *Decided* 6: a ratio above the
#   cap is refused, so the cap is reached at equality alone);
# 15 (V105), S point 4 on a set of three funds, two of them 채권형, on the low path;
# 16 (V108), S point 1 at the longest cover, 보험나이 15 to 80, 20년납, both modules on;
# 17, S point 1 on a path whose 채권형 earns 4% and 주식형 1%: the funds part, the floor
#   holding, so that each fund's value is state the allocation cannot rebuild;
# 18, S point 1 on a path whose 주식형 out-earns the 채권형 by more than the fee gap: the
#   mix drifts below the floor, and ``check_bond_floor`` fails in both models (§6.9,
#   *Decided* 8: the check stays as S has it, its limitation recorded).
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    11: (1, {"policy_id": "VA-009011", "addl_prem_ratio": 1.0, "wd_ratio": 0.1,
             "wd_start_year": 3}),
    12: (1, {"policy_id": "VA-009012", "scenario_id": "boom", "basic_prem_pp": 1000000,
             "pay_term": 5, "wd_ratio": 0.8, "wd_start_year": 1}),
    13: (1, {"policy_id": "VA-009013", "age_at_entry": 25, "pay_term": 5,
             "scenario_id": "crash", "wd_ratio": 0.1, "wd_start_year": 1}),
    14: (8, {"policy_id": "VA-009014", "addl_prem_ratio": 2.0}),
    15: (4, {"policy_id": "VA-009015", "fund_set": "bond3"}),
    16: (1, {"policy_id": "VA-009016", "age_at_entry": 15, "annuity_age": 80,
             "pay_term": 20, "addl_prem_ratio": 1.0, "wd_ratio": 0.1,
             "wd_start_year": 3}),
    17: (1, {"policy_id": "VA-009017", "scenario_id": "split"}),
    18: (1, {"policy_id": "VA-009018", "scenario_id": "equity_up"}),
}


def _with_rows(rows):
    """An edit of a table that appends ``rows``, each a dict of the columns it sets, its
    ``provenance`` the table's first row's, the copy a test's alone."""
    def edit(table):
        first = table["provenance"].iloc[0]
        added = pd.DataFrame([{**row, "provenance": first} for row in rows])
        return pd.concat([table, added], ignore_index=True)
    return edit


def _charge_lines(table):
    """The charge table with the two lines ``VA_KR_S`` ships at 0 switched on: the 기타비용 at
    1% of the 기본보험료 and the third-party fund costs at 0.3% of the account a year."""
    table = table.copy()
    table.loc[table["line"] == "other_charge", "value"] = 0.01
    table.loc[table["line"] == "fund_expense", "value"] = 0.003
    return table


# The splice's tables beside S's: the two lines that ship at 0 switched on, on every row of
# the splice (T2's rule, USLIB-SEC-PLAN.md §5.2); the variants' paths, 15% and −60% on both
# funds, the funds parting at 4% and 1%, the 주식형 out-earning at 3.5% against 3%, and the
# low path for a third fund; and a set of three funds, two of them 채권형 at different fees,
# 60% of the premium to them, above the floor of a deferral over twelve years.
SPLICE_EDITS = {
    CHARGE: _charge_lines,
    RETURN: _with_rows([
        {"scenario_id": s, "fund_id": j, "gross_return": r}
        for s, rates in (("boom", (0.15, 0.15)), ("crash", (-0.60, -0.60)),
                         ("split", (0.04, 0.01)), ("equity_up", (0.03, 0.035)))
        for j, r in zip((1, 2), rates)] + [
        {"scenario_id": "low", "fund_id": 3, "gross_return": -0.005}]),
    FUND: _with_rows([
        {"fund_set": "bond3", "fund_id": 1, "asset_class": "bond", "alloc": 0.30,
         "mgmt_fee": 0.0040, "label": "chaegwonhyeong"},
        {"fund_set": "bond3", "fund_id": 2, "asset_class": "equity", "alloc": 0.40,
         "mgmt_fee": 0.0060, "label": "jusikhyeong"},
        {"fund_set": "bond3", "fund_id": 3, "asset_class": "bond", "alloc": 0.30,
         "mgmt_fee": 0.0035, "label": "chaegwonhyeong"}]),
}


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


S_ROWS = _s_table_with_variants()
COVER = {p: 12 * (OMEGA - int(row["age_at_entry"])) for p, row in S_ROWS.iterrows()}
T_ANN = {p: 12 * (int(row["annuity_age"]) - int(row["age_at_entry"]))
         for p, row in S_ROWS.iterrows()}

# T2's months for S's points (KRLIB-SEC-PLAN.md §6.9, *Splice months*): every event of
# their frames.  Points 1 to 5, the 50/50 set over a twenty-year deferral: the first month;
# the first anniversary, its lapse and commission years and the surrender charge's first
# step; the commission's end; the GMAB premium charge's end and the surrender charge run
# off; 납입완료, the deduction stepping up; the de-risking at T - 36, the only one moving
# money on the 50/50 sets, and at T - 24 and T - 12, at the floor; the 연금개시; the first
# instalment after it; the last guaranteed instalment and the 보증기간's end; and the
# frame's middle and its last month.  The other points, at their own events, each named.
POINT_MTHS = {
    1: (1, 11, 12, 13, 59, 60, 83, 84, 85, 119, 120, 121, 203, 204, 205, 216, 228, 239, 240,
        241, 252, 348, 359, 360, 361, 600, 959),
    6: (11, 12, 59, 60, 61, 83, 84, 85, 96, 108, 119, 120, 121, 239, 240, 241, 779),
    7: (59, 60, 61, 83, 84, 107, 108, 109, 120, 132, 143, 144, 145, 263, 264, 265, 863),
    8: (11, 12, 84, 119, 120, 121, 264, 276, 288, 299, 300, 301, 419, 420, 421, 1019),
    9: (119, 120, 121, 131, 132, 133, 143, 144, 145, 156, 168, 180, 192, 203, 204, 205, 323,
        324, 325, 899),
    10: (59, 60, 61, 84, 96, 108, 119, 120, 121, 239, 240, 241, 599),
}
POINT_MTHS.update({p: POINT_MTHS[1] for p in (2, 3, 4, 5)})

# Each variant's months, the events it is there for: the 중도인출's anniversaries, its caps'
# turns and the window's end; the account's exhaustion and the anniversaries after it; the
# 추가납입's last paying month at its cap; the three funds through the de-risking; the
# longest cover's windows, its 연금개시 and its last month; and the funds parting.
VARIANT_MTHS = {11: (1, 35, 36, 37, 48, 108, 119, 120, 121, 204, 239, 240, 241),
                12: (1, 11, 12, 13, 24, 60, 72, 83, 84, 85, 119, 120, 121, 132, 239, 240),
                13: (1, 12, 113, 114, 115, 120, 240, 419, 420, 421),
                14: (1, 60, 118, 119, 120, 121, 299, 300, 301),
                15: (1, 12, 60, 120, 204, 205, 239, 240, 241),
                16: (1, 12, 36, 119, 120, 239, 240, 241, 744, 756, 768, 779, 780, 781,
                     900, 1259),
                17: (1, 60, 120, 204, 205, 230, 239, 240, 241),
                18: (1, 120, 239, 240)}

# T3's months: issued one month on, which puts the policy anniversaries a month off the
# valuation years, and twelve, which puts them back on; and later, more than a year after
# the valuation date and at the horizon itself (USLIB-SEC-PLAN.md §7.1, *Record — M14*,
# *Splice grid*).
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((1, 13), (9, 25), (16, 120), (6, 13))

# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months, then each variant at its months.  T3's cases, as (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS for d in POINT_MTHS[p])
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with KRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 1): "the anchor in its second month",
    ("derived", 1, 12): "the first anniversary in month 0",
    ("derived", 1, 84): "the GMAB premium charge stopped, the surrender charge run off",
    ("derived", 1, 205): "a month after the de-risking: the funds 80/20 against a 50/50 "
                         "allocation, the de-riskings at T - 24 and T - 12 at the floor",
    ("derived", 1, 240): "the 연금개시 in month 0, struck from the opening funds",
    ("derived", 1, 252): "an instalment in payment, the annuity carried",
    ("derived", 1, 360): "the 보증기간's end at t = 0",
    ("derived", 1, 959): "the anchor's last month, a one-row frame",
    ("derived", 3, 240): "the 미보증형 at its 연금개시, no GMAB",
    ("derived", 4, 240): "the low path at its 연금개시, the GMAB in the money",
    ("derived", 5, 204): "the high path at its de-risking at T - 36, moving money at t = 0",
    ("derived", 6, 60): "a 5년납 at 납입완료 in month 0 on the 80/20 rung, the deduction "
                        "stepping up",
    ("derived", 7, 145): "a month into payment, on the 70/30 rung",
    ("derived", 8, 121): "the 추가납입 paid, paid up",
    ("derived", 9, 144): "the second 중도인출 at t = 0, the strike re-based by the first "
                         "carried",
    ("derived", 10, 120): "the floor-only basis at its 연금개시, the floor striking",
    ("derived", 11, 37): "a month past the first 중도인출, the cumulative cap read",
    ("derived", 12, 12): "the 50% cap binding at t = 0, the cumulative cap at 84 and the "
                         "5,000,000-won residual from 120",
    ("derived", 13, 114): "the account exhausted at t = 0, and the 연금개시 on it at 420, "
                          "the GMAB paying it",
    ("derived", 14, 119): "the 추가납입 at its cap at t = 0",
    ("derived", 15, 205): "three funds after the de-risking",
    ("derived", 16, 780): "the longest cover at its 연금개시",
    ("derived", 17, 230): "the funds parting, the floor holding",
    ("derived", 18, 120): "the floor breached in both models",
}
CORE_FUTURES = {
    (1, 1): "issued a month off the valuation anniversaries",
    (1, 12): "issued on them, a year on",
    (10, 12): "the issue envelope issued a year on: the oldest issue age, the latest "
              "연금개시, the shortest deferral and the maximum premium",
    (16, 120): "the longest cover, issued at the horizon",
    (9, 25): "the 중도인출 point two years on",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("KRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "KRLIB_SEC_FULL=1 (KRLIB-SEC-PLAN.md KR6)"))

# The tests below that would run over every committed point, T4's two and the float keys',
# run the core's by default and the rest on the full grid (GRIDS), as Term's module's do,
# so that the default run stays within KR6's five minutes: the anchor in force 84 months,
# its premiums, charges, deaths and lapses on the books; the 중도인출 point at its second
# withdrawal, in month 0; the anchor in payment inside its 보증기간, owing the annuitised
# count; the anchor issued 13 months on, its acquisition expense, its surrender charges and
# the 연금개시's transfer in its frame; and the low path at its 연금개시, the GMAB paying;
# each by what it is (CORE_POINTS, below the helpers).
CORE_ROWS = (("derived", 1, 84), ("derived", 9, 144), ("derived", 1, 300),
             ("future", 1, -13), ("derived", 4, 240))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# The cells T2 skips beyond T1's, which already drops result_pols as a whole, each with its
# reason.  proj_len counts from the valuation date on SEC and from issue on S, so it differs
# by d by design; frame_mismatches asserts what it must get right, that both frames end at
# the same instant.  On a row valued after its 연금개시, the four quantities struck there,
# which no cell reads after it, are NaN, the point carrying no account or strike to strike
# them from (KRLIB-SEC-PLAN.md §6.9, *Decided* 4), where S's are numbers; the annuity they
# struck is the column, which annuity_ann_pp, compared, reads.  Each test compares
# result_pols column by column instead.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}
STRUCK = frozenset({"av_ann_pp", "gmab_base_pp", "gmab_claim_pp", "annuity_fund_pp"})
FUTURE_EXEMPT = SPLICE_EXEMPT

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals, held at a floor of their own and every other cell at none (_compare).  Each
# floor sits ten times inside its check's own tolerance and at least ten times above the
# largest parting of the two models' residuals the full grid measures (KRLIB-SEC-PLAN.md §4,
# *Decided at the review of M15*, and its rule where a check's tolerance scales with a
# month's own amounts; §6.9, *Decided* 5), the model reading its inputs with the family's
# default parser:
# - the money residuals, whose checks hold them to val_tol, 1e-8, times max(1, the month's
#   scale): check_net_cf the month's two ledgers, |net_cf_gen| + |net_cf_sep|,
#   check_av_roll_fwd and check_charge_split the account, check_gmdb_floor the death
#   benefit (MONEY_SCALES).  Such a scale runs from the account's tens of millions of won
#   in the deferral to the 3,000-won expense on the count between instalments, a count and
#   flows of 1e-7 late in the frame, and 0 on an account exhausted or moved at the
#   연금개시, so each is floored month by month, at a tenth of its check's tolerance in
#   that month, S's scale (_money_floor): one figure for the frame, 1e-13 of the
#   보험료총액, lay above the checks' own tolerance in most months of a row in force,
#   comparing nothing there (M17's review, finding 5).  Over the full grid's 336 rows,
#   256,369 months in all, they part by at most 1.3e-6 of that floor (check_net_cf_resid,
#   1.5e-11 won against 1.1e-5, variant 16 restated at 120, at S month 225); the account's
#   by 3.9e-7 of theirs, 1.5e-8 won, where an opening float the parser reads an ulp off
#   moves the account by an ulp; the death benefit's by none;
# - the residuals held to an absolute tolerance, the count's and the 채권형 weight's at
#   roll_fwd_tol, 1e-10, the count's times max(policy_count(), 1), and the surrender cap's
#   and the premium split's at val_tol, 1e-8 won: ABSOLUTE_FLOOR, 1e-11, where they part by
#   at most 2.8e-17 (check_pols_roll_fwd_resid), the other three by none.
# Each floor is held in one place, so that a change of the rule is one line here.
ABSOLUTE_RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_bond_floor_resid",
                                "check_surr_chg_cap_resid", "check_prem_alloc_resid"})
MONEY_RESIDUALS = frozenset({"check_net_cf_resid", "check_av_roll_fwd_resid",
                             "check_charge_split_resid", "check_gmdb_floor_resid"})
RESIDUALS = ABSOLUTE_RESIDUALS | MONEY_RESIDUALS
ABSOLUTE_FLOOR = 1e-11
MONEY_SCALES = {
    "check_net_cf_resid": lambda p, t: abs(p.net_cf_gen(t)) + abs(p.net_cf_sep(t)),
    "check_av_roll_fwd_resid": lambda p, t: abs(p.av_pp(t)),
    "check_charge_split_resid": lambda p, t: abs(p.av_pp(t)),
    "check_gmdb_floor_resid": lambda p, t: abs(p.db_pp(t))}
assert set(MONEY_SCALES) == MONEY_RESIDUALS


def _money_floor(proj, name, t, factor=1.0):
    """A tenth of the tolerance money residual ``name``'s check holds it to in month ``t``
    of ``proj``: ``0.1 val_tol max(1, scale)``, the scale :data:`MONEY_SCALES`' in that
    month, times ``factor``, the count's multiple where a test scales it."""
    return 0.1 * proj.val_tol * max(1.0, factor * MONEY_SCALES[name](proj, t))

# The rates and the reads keyed by an attained age or a policy year, none of which may be
# evaluated before issue (R1, D4), though each answers 0 there.
DECREMENT_RATES = ("mort_rate", "mort_rate_mth", "lapse_rate", "lapse_rate_mth")

# The cells that scale with policy_count.  Every other cell is a per-contract amount, a
# rate, a weight, a clock or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at", "pols_death",
    "pols_lapse", "pols_maturity", "pols_annuitised", "pols_annuitised_init",
    "pols_annuity_oblig", "pols_decr", "premiums", "claims", "claims_from_av",
    "withdrawals", "fund_expenses", "expenses", "commissions", "prem_to_av", "av_charges",
    "surr_charges", "av_transfer", "prem_charges", "annuity_charges", "gmdb_charges",
    "gmab_charges", "gmdb_claims", "gmab_claims", "charge_income", "net_cf", "net_cf_sep",
    "net_cf_gen", "check_net_cf_resid", "check_pols_roll_fwd_resid", "result_cf",
    "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the month's
# decrements, the count at the month's end, and the count an instalment is owed to.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_death", "pols_lapse", "pols_maturity",
               "pols_if_aft_decr", "pols_annuity_oblig"]
OUTFLOWS = ("pols_death", "pols_lapse", "pols_maturity")

# The count's four timings, BEF_NB the one running in force adds; the funds' and the
# account's four instants; and the kinds, in result_cf's order.
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
INSTANTS = ("BEF_PREM", "BEF_DEDUCT", "AFT_DEDUCT", "AFT_DERISK")
KINDS = ("DEATH", "LAPSE", "ANNUITY", "MATURITY")

# What each cell holds outside cover, before issue and from the month the frame has ended,
# as its docstring says: no flow, no rate read at an age or a policy year the contract does
# not have, no fund, no charge.  The type is part of the value.  The guard test also calls
# pols_if_at at each timing, 0.0 outside cover, the funds and the account at each instant,
# 0.0, and claims at each kind, 0.0; and the strike, the withdrawals to date and the gross
# premiums paid, 0 before issue and, at t = proj_len(), the state the frame closes on, a
# number (the guard test asserts each side).
OUTSIDE_COVER = {
    "is_active": False, "in_deferral": False, "mort_rate": 0.0, "mort_rate_mth": 0.0,
    "lapse_rate": 0.0, "lapse_rate_mth": 0.0, "premium_mth_pp": 0.0, "addl_prem_pp": 0.0,
    "prem_pp": 0.0, "acq_charge_pp": 0.0, "maint_charge_in_pp": 0.0,
    "other_charge_pp": 0.0, "prem_charge_pp": 0.0, "prem_alloc_ratio": 0.0,
    "prem_to_av_pp": 0.0, "risk_prem_pp": 0.0, "maint_charge_after_pp": 0.0,
    "gmdb_charge_pp": 0.0, "gmab_prem_base_pp": 0.0, "gmab_charge_asset_pp": 0.0,
    "gmab_charge_prem_pp": 0.0, "gmab_charge_pp": 0.0, "mth_deduct_pp": 0.0, "wd_pp": 0.0,
    "derisk_amount_pp": 0.0, "av_pp": 0.0, "bond_weight": 1.0, "inv_income_pp": 0.0,
    "mgmt_fee_pp": 0.0, "fund_expense_pp": 0.0, "db_pp": 0.0, "gmdb_claim_pp": 0.0,
    "surr_chg_pp": 0.0, "cv_pp": 0.0, "pols_if": 0.0, "pols_new_biz": 0.0,
    "pols_death": 0.0, "pols_lapse": 0.0, "pols_maturity": 0.0, "is_annuity_month": False,
    "pols_annuity_oblig": 0.0, "premiums": 0.0, "withdrawals": 0.0, "fund_expenses": 0.0,
    "expenses": 0.0, "commissions": 0.0, "prem_to_av": 0.0, "av_charges": 0.0,
    "surr_charges": 0.0, "av_transfer": 0.0, "prem_charges": 0.0, "annuity_charges": 0.0,
    "gmdb_charges": 0.0, "gmab_charges": 0.0, "gmdb_claims": 0.0, "gmab_claims": 0.0,
    "charge_income": 0.0, "net_cf": 0.0, "net_cf_sep": 0.0, "net_cf_gen": 0.0,
    "check_net_cf_resid": 0.0, "check_pols_roll_fwd_resid": 0.0,
    "check_av_roll_fwd_resid": 0.0, "check_charge_split_resid": 0.0,
    "check_gmdb_floor_resid": 0.0, "check_bond_floor_resid": 0.0,
    "check_surr_chg_cap_resid": 0.0, "check_prem_alloc_resid": 0.0}

# The cells on the books, each 0 before issue and a number at the frame's closing time.
ON_THE_BOOKS = ("prem_paid_pp", "wd_cum_pp", "prem_paid_gross_pp")

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract, keyed by a policy year, a completed year or an attained age the contract does
# not have there.  The rates that guard themselves are held by their values in OUTSIDE_COVER
# instead.
IN_COVER_ONLY = ("policy_year", "age", "yrs_completed")

# The opening state, in the table's order, and the cells running in force and the C step's
# decodes add to VA_KR_S's, each of which the symbol map must name.
STATE = ("prem_paid_pp_init", "wd_cum_pp_init", "annuity_ann_pp_init",
         "pols_annuitised_init")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "is_active",
             "in_deferral", "end_mth", "pols_new_biz", "premium_mth_pp_pm",
             "addl_prem_pp_pm", "prem_pp_pm", "fund_pp_init", "av_pp_init",
             "wd_cum_pp_init", "prem_paid_pp_init", "pols_annuitised_init",
             "annuity_ann_pp_init",
             "point_id", "sex_code", "fund_set_code", "fund_count", "fund_id",
             "scenario_code", "basis_code")

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached: the committed points'
# sweep runs about two dozen cells deep, and passes under this limit.  A backward recursion
# over the frame, through t + 1, opens a chain as long as the frame.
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
    row, ``-k`` for a future one.  The twins keep S's ``point_id`` and ``policy_id``, so the
    S policy is the twin's.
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
    --block`` releases its points (USLIB-SEC-PLAN.md F5).  Asked for again, the ItemSpace is
    made afresh and recomputes.
    """
    del model.Projection[key]


def _code(proj, label):
    """The argument that selects timing, instant or kind ``label``: the model's int
    Reference of that name where it has one, as at stage ``"EC"``, else the string, as at
    ``"E"``."""
    value = proj.refs.get(label) if label in proj.refs else None
    return value if isinstance(value, int) and not isinstance(value, bool) else label


def _committed():
    """The committed SEC table as the file holds it, unvalidated, indexed by point_id."""
    return pd.read_csv(model_path(SEC).parent / TABLE, index_col="point_id")


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is read,
# not how a flow is made: the anchor in force 84 months, whose frame reads both mortality
# bases, the lapse bands and the crediting bands, and the anchor issued 13 months on, whose
# duration_mth is below 0.  The full grid compares the rest.
KEYED_POINTS = CORE_POINTS[0], CORE_POINTS[3]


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
    """VA_KR_SEC read from a copy whose SEC table is ``edit(_committed())``."""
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


# The statement cells no report or check reads (KRLIB-SEC-PLAN.md §6.9, *C*, *Never
# reached by the reports and checks*): the charges by kind and their sum, the GMAB's
# claims, the share of the 기본보험료 reaching the 특별계정, the gross premiums paid and the
# withdrawals to date, each of t; and, of the cells of a timing, an instant or a kind, the
# count at each of VA_KR_S's timings, the account at each instant and the account released
# at each kind, which the reports read at some alone.  _sweep_s evaluates them over the
# frame, so that T2 and T3, which compare the cells S's sweep caches, compare them too
# (M17's review, finding 2).
STATEMENT_CELLS = ("charge_income", "prem_charges", "annuity_charges", "gmdb_charges",
                   "gmab_charges", "gmab_claims", "prem_alloc_ratio", "prem_paid_gross_pp",
                   "wd_cum_pp")
STATEMENT_ARGS = (("pols_if_at", ("BEF_DECR", "BEF_LAPSE", "AFT_DECR")),
                  ("av_pp_at", INSTANTS), ("claims_from_av", KINDS))


def _sweep_s(proj):
    """Evaluate on a point what the splice compares: the sweep, and the statement cells no
    report or check reads.

    :func:`kr_sec_support.sweep` reaches every cell the four reports and the eight checks
    read; then each of :data:`STATEMENT_CELLS` is evaluated at every month of the frame in
    cover, from ``t = 0`` on S and from ``t_entry()`` on this model, and each of
    :data:`STATEMENT_ARGS` there at each of its timings, instants or kinds, through
    :func:`_code`, so that the comparisons, which read the cells S's sweep caches, see them
    too, as ``Immediate_KR_SEC``'s, ``SPIA_US_SEC``'s and ``Term_KR_SEC``'s sweeps do.  It
    is this module's one sweep of S's points, so that a test that adds a cell here adds it
    everywhere.
    """
    sweep(proj)
    start = proj.t_entry() if "t_entry" in proj.cells else 0
    for t in range(start, proj.proj_len()):
        for name in STATEMENT_CELLS:
            proj.cells[name](t)
        for name, labels in STATEMENT_ARGS:
            for label in labels:
                proj.cells[name](t, _code(proj, label))


def _mismatches(s_proj, sec_proj, **kwargs):
    """:func:`kr_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`kr_sec_support.codes`, which map S's timing, instant
    and kind strings to the int codes the C step gave them, ``{}`` at stage ``"E"``, and
    the spec's ``twin_arg_map``, ``_va_args``, which maps S's total, ``claims(t)``, to
    ``ALL``, ``None`` at stage ``"E"``.  Every comparison of a row with S goes through here,
    so each took the C step's codes and map when they came (USLIB-SEC-PLAN.md §7.1,
    *Record -- M14*, *Carried into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=SPEC.twin_arg_map, **kwargs)


REPORTS = ("result_cf", "result_pols", "result_av", "result_charges")


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in three passes.

    First the frames, each of S's four reports, ``result_cf`` over ``columns`` or every
    column both hold, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock (:func:`_mismatches`); on a
    row valued after its 연금개시, the four quantities struck there, :data:`STRUCK`, NaN by
    design, are left out, and so is a check whose S verdict turns on months before
    ``month`` (:func:`_verdict_before`).  Both to 1e-9 relative with no absolute floor
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M11): a floor of 1e-9 passes an error of 1% in
    any value below 1e-7, and the anchor's count falls to 9.2e-8 in its last month.  Then
    the residuals alone, each a rounding about 0 whose exact value is 0:
    :data:`ABSOLUTE_RESIDUALS` at the floor :data:`ABSOLUTE_FLOOR`, and
    :data:`MONEY_RESIDUALS` month by month, each at a tenth of its check's tolerance in
    that month of S's point (:func:`_money_mismatches`).  Returns the mismatch lines, empty
    when the row is S's.
    """
    if month > s_proj.t_ann():
        exempt = exempt | STRUCK
    exempt = exempt | _verdict_before(s_proj, month)
    found = []
    for report in REPORTS:
        keep = columns if report == "result_cf" else None
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, t_offset=month, exempt=exempt | RESIDUALS,
                         atol=0.0)
    found += _mismatches(s_proj, sec_proj, t_offset=month,
                         exempt=exempt | (set(s_proj.cells) - ABSOLUTE_RESIDUALS),
                         atol=ABSOLUTE_FLOOR)
    return found + _money_mismatches(s_proj, sec_proj, month, exempt)


def _money_mismatches(s_proj, sec_proj, month, exempt):
    """Where SEC's money residuals depart from S's from S month ``month`` on, each month by
    month at :func:`_money_floor` of S's point in that month (KRLIB-SEC-PLAN.md §4, *A check
    whose tolerance scales with a month's own amounts*).

    Each of :data:`MONEY_RESIDUALS` but ``exempt`` at every month S cached inside its frame,
    moved onto SEC's clock as :func:`_mismatches` moves it, SEC month ``t - month``; two
    NaNs agree, as there.  Returns the mismatch lines, empty when every residual is S's
    within its floor.
    """
    found = []
    end = s_proj.proj_len()
    for name in sorted(MONEY_RESIDUALS - exempt):
        for (t,) in _cached_args(s_proj.cells[name]):
            if t >= end or t - month < 0:
                continue
            want, got = s_proj.cells[name](t), sec_proj.cells[name](t - month)
            floor = _money_floor(s_proj, name, t)
            if not (want == got or (want != want and got != got)
                    or abs(got - want) <= floor):
                found.append(f"{name}({t}) [SEC {name}({t - month})]: S {want!r}, SEC "
                             f"{got!r}, diff {got - want:+.3g}, floor {floor:.3g}")
    return found


def _verdict_before(s_proj, month):
    """The checks whose S verdict turns on months before ``month``, which the row restated
    there does not run: ``check_bond_floor`` where S's is False and its residual passes in
    every month from ``month`` on.

    A check is one bool over its frame, and S's frame from issue holds months before ``d``
    that the row's frame does not.  Only ``check_bond_floor`` fails on an S point of the
    grid: on variant 18 the 주식형 out-earns the 채권형 and the mix drifts below the floor
    in the deferral, as ``VA_KR_S``'s check allows (KRLIB-SEC-PLAN.md §6.9, *Decided* 8),
    and a row restated after the last de-risking has topped the 채권형 up runs no month of
    the breach.  Its residual, compared month by month from ``d`` on, is what the row is
    held to there.  Empty for a row issued at or after the valuation date, whose frame
    runs every month of S's.
    """
    if month <= 0 or s_proj.check_bond_floor():
        return set()
    tol = s_proj.roll_fwd_tol
    later = all(abs(s_proj.check_bond_floor_resid(t)) < tol
                for t in range(month, s_proj.proj_len()))
    return {"check_bond_floor"} if later else set()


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
# by WholeLife's E step*): the splice's two models are read for the class of tests that read
# them (TestTheSplice) and closed as it ends, and S as shipped, swept, for its own class
# (TestBesideS).  The committed model is the module's, swept once, cold (sec_read).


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

    Each fixture that sweeps a model calls this once its sweep is done, and the splice's S
    once more for each point it sweeps (:func:`_swept`), so that the collections after it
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
    """VA_KR_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(500)`` on the twin of S point 1, and the
    keys that call leaves in ``duration_mth`` are kept.  Then every committed point is swept
    (:func:`kr_sec_support.sweep`: ``result_cf``, the other reports and the checks), in
    table order and each column in ascending ``t``, under a recursion limit lowered to
    :data:`CALL_DEPTH`, and whatever that raises is kept, point by point, rather than
    raised.  So the record says what a cold model does, which the clock and depth test
    asserts (D3, R2), and every test on the committed model reads a model already swept: the
    sweep is paid once, not once for each.  The model is then frozen out of the collector
    (:func:`_freeze`).  Returns ``(model, record)``.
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
    """VA_KR_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """VA_KR_S read in place, as committed, with every point swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point again
    (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's months
    off it.  Scoped to :class:`TestBesideS`, which holds every test that reads it, so that S
    is closed as the class ends, its points released first (:func:`_release_all`).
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


def _splice_s(root):
    """S read from a copy of the product directory holding S's table with the variants
    appended and the splice's tables, :data:`SPLICE_EDITS`; a model of its own."""
    folder = temp_inputs(root, model_path(TWIN), model_points=_s_table_with_variants(),
                         edits=SPLICE_EDITS)
    return mx.read_model(folder, name=_name("s_spliced"))


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs: S's table with the variants appended, on the
    splice's tables.

    S is read from a copy of the product directory whose table has the variants appended and
    whose charge, return and fund tables are :data:`SPLICE_EDITS`'.  SEC runs on the same
    assumption tables, and on a model point table of its own, built by the generator from
    the registered spec with its rows replaced by the cases this run selects, the core or
    the full grid (:func:`_selected`), out of this S model, so each row opens with the state
    of the very run it is compared with, a fund column for each fund the copy's fund table
    holds, the third fund's among them.  No input moves with ``d`` and no Reference is set:
    the model has no valuation-clock input, and none of its References ships at 0 or off
    (KRLIB-SEC-PLAN.md §6.9).  Each S point is swept by the first case that compares a row
    of it (:func:`_swept`), and stays swept, frozen out of the collector; each SEC row is
    projected by the case that compares it and released once compared (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its two
    models are closed as the class ends, their points released first
    (:func:`_release_all`).
    """
    root = tmp_path_factory.mktemp("spliced")
    s = _splice_s(root / "s")
    derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)]
    spec = dataclasses.replace(SPEC, derived=tuple(derived),
                               future=tuple(_selected(FUTURES, CORE_FUTURES)))
    table, companions = build_sec_table(spec, s)
    assert companions == {}
    sec_folder = _sec_inputs(root / "sec", table, SPLICE_EDITS)
    sec = mx.read_model(sec_folder, name=_name("sec_spliced"))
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


def _paying(x, t):
    """Whether month ``t`` of row ``x`` is in the 연금개시 전 보험기간's premium months."""
    return x.premium_mth_pp(t) > 0.0


def _caps(x, t):
    """The 중도인출's four limits in month ``t`` of row ``x``, each as ``wd_pp`` floors it,
    by name; the cumulative one inside the ten-year window alone."""
    base = x.av_pp_at(t, _code(x, "BEF_DEDUCT")) - x.mth_deduct_pp(t)
    cv = max(0.0, base - x.surr_chg_pp(t))
    caps = {"ratio": x.wd_ratio() * cv, "half": x.wd_max_cv_ratio * cv,
            "residual": max(0.0, base - x.wd_min_residual_pp)}
    if x.duration_mth(t) < 12 * x.wd_cum_cap_years:
        prior = x.wd_cum_pp(t - 1) if t > x.t_entry() else x.wd_cum_pp_init()
        caps["cumulative"] = max(0.0, x.prem_paid_gross_pp(t) - prior)
    return caps


def _binds(cap):
    """Whether the 중도인출 of a month is the limit ``cap``, the least of them."""
    def holds(x, t):
        if x.wd_pp(t) <= 0.0:
            return False
        caps = _caps(x, t)
        return cap in caps and x.wd_pp(t) == caps[cap] == min(caps.values())
    return holds


def _raw_deduct(x, t):
    """The month's 월공제액 before its cap at the account."""
    return (x.risk_prem_pp(t) + x.maint_charge_after_pp(t) + x.gmdb_charge_pp(t)
            + x.gmab_charge_pp(t))


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use, the
# funds apart from their allocation, a strike re-based by a 중도인출, the withdrawals to date,
# an annuity and an annuitised count carried, the annuitised count above the count, and each
# event at t = 0: a premium, 납입완료, a de-risking, a withdrawal, the 연금개시, an instalment
# and the 보증기간's end.  Later in the frame, every branch and both sides of each min and max
# the full grid reaches: the 추가납입 at its cap and below it, the 월공제액 at the account and
# below it, the 중도인출 at each of its four limits and its nil base, the de-risking moving
# money and at its floor, the surrender charge at its level, at its cap and run off, the
# surrender value at the account less the charge and at its floor of 0, the death benefit at
# the strike and at the account, the GMAB in and out of the money and nil on the 미보증형,
# the crediting rate at the 공시이율 and at the floor, an instalment inside the 보증기간 and
# after it, the GMAB premium charge running and stopped, the acquisition charge stopped
# before 납입완료, the fund costs, an account exhausted, the 채권형 weight on and below its
# floor, and the acquisition expense of an issue.
AT_VALUATION = {
    "funds carried": lambda x: (
        0 < x.duration_mth_init() <= x.t_ann() and x.av_pp_init() > 0.0),
    "funds carried apart from their allocation": lambda x: (
        0 < x.duration_mth_init() < x.t_ann() and x.av_pp_init() > 0.0
        and any(abs(x.fund_pp_init(j) / x.av_pp_init() - x.fund_alloc(j)) > 0.01
                for j in x.fund_ids())),
    "a strike re-based by a withdrawal carried": lambda x: (
        x.duration_mth_init() > 0 and x.wd_cum_pp_init() > 0.0
        and x.prem_paid_pp_init() < x.prem_paid_gross_pp(0) - x.prem_pp(0)),
    "an annuity in payment carried": lambda x: x.duration_mth_init() > x.t_ann(),
    "an annuitised count above the count": lambda x: (
        x.duration_mth_init() > x.t_ann()
        and x.pols_annuitised_init() > x.policy_count()),
    "a premium at t = 0": lambda x: x.premiums(0) > 0.0,
    "납입완료 at t = 0": lambda x: x.duration_mth_init() == min(x.pay_months(), x.t_ann()),
    "a de-risking at t = 0": lambda x: x.derisk_amount_pp(0) > 0.0,
    "a withdrawal at t = 0": lambda x: x.wd_pp(0) > 0.0,
    "the 연금개시 at t = 0": lambda x: x.duration_mth_init() == x.t_ann(),
    "an instalment at t = 0": lambda x: (
        x.is_annuity_month(0) and x.duration_mth_init() > x.t_ann()),
    "the 보증기간's end at t = 0": lambda x: (
        x.duration_mth_init() == x.t_ann() + 12 * x.guar_period_years),
    "the frame's last month at t = 0": lambda x: x.proj_len() == 1,
}
IN_FRAME = {
    "a 추가납입 below its cap": lambda x, t: (
        x.addl_prem_pp(t) > 0.0 and x.addl_prem_ratio() < x.addl_prem_cap_ratio),
    "the 추가납입 at its cap": lambda x, t: (
        x.addl_prem_pp(t) > 0.0 and x.addl_prem_ratio() == x.addl_prem_cap_ratio
        and x.duration_mth(t) + 1 == min(x.pay_months(), x.t_ann())),
    "the 월공제액 below the account": lambda x, t: (
        x.in_deferral(t) and 0.0 < x.mth_deduct_pp(t) == _raw_deduct(x, t)),
    "the 월공제액 capped at the account": lambda x, t: (
        x.in_deferral(t) and x.mth_deduct_pp(t) < _raw_deduct(x, t)),
    "a withdrawal at the ratio": _binds("ratio"),
    "a withdrawal at the 50% cap": _binds("half"),
    "a withdrawal at the residual floor": _binds("residual"),
    "a withdrawal at the cumulative cap": _binds("cumulative"),
    "a withdrawal's nil base": lambda x, t: (
        x.in_deferral(t) and x.wd_ratio() > 0.0 and x.duration_mth(t) % 12 == 0
        and x.duration_mth(t) >= 12 * max(x.wd_start_year(), 1)
        and x.av_pp_at(t, _code(x, "BEF_DEDUCT")) - x.mth_deduct_pp(t) <= 0.0),
    "a de-risking moving money": lambda x, t: x.derisk_amount_pp(t) > 0.0,
    "a de-risking at its floor": lambda x, t: (
        x.in_deferral(t) and x.duration_mth(t) % 12 == 0
        and 0 < x.t_ann() - x.duration_mth(t) <= 12 * x.derisk_lead_years
        and x.derisk_amount_pp(t) == 0.0),
    "the surrender charge at its level": lambda x, t: (
        0.0 < x.surr_chg_pp(t) and x.charge_rate("surr_charge") * x.prem_ann_pp()
        < x.surr_chg_cap_pp()),
    "the surrender charge at its cap": lambda x, t: (
        0.0 < x.surr_chg_pp(t) and x.charge_rate("surr_charge") * x.prem_ann_pp()
        > x.surr_chg_cap_pp()),
    "the surrender charge run off": lambda x, t: (
        x.in_deferral(t) and x.surr_chg_pp(t) == 0.0),
    "the surrender value at the account less the charge": lambda x, t: (
        x.cv_pp(t) > 0.0),
    "the surrender value at its floor": lambda x, t: (
        x.in_deferral(t) and x.cv_pp(t) == 0.0),
    "the death benefit at the strike": lambda x, t: (
        x.in_deferral(t) and x.db_pp(t) == x.prem_paid_pp(t) > x.av_pp(t)),
    "the death benefit at the account": lambda x, t: (
        x.in_deferral(t) and x.db_pp(t) == x.av_pp(t) > x.prem_paid_pp(t)),
    "the GMAB in the money": lambda x, t: (
        x.duration_mth(t) == x.t_ann() and x.gmab_claim_pp() > 0.0),
    "the GMAB out of the money": lambda x, t: (
        x.duration_mth(t) == x.t_ann() and x.gmab_flag() == 1
        and x.gmab_claim_pp() == 0.0),
    "the 미보증형's GMAB nil": lambda x, t: (
        x.duration_mth(t) == x.t_ann() and x.gmab_flag() == 0),
    "the crediting rate at the 공시이율": lambda x, t: (
        x.duration_mth(t) == x.t_ann()
        and x.annuity_int_rate() == x.decl_rate(0) > x.min_guar_rate(0)),
    "the crediting rate at the floor": lambda x, t: (
        x.duration_mth(t) == x.t_ann()
        and x.annuity_int_rate() == x.min_guar_rate(0) > x.decl_rate(0)),
    "an instalment inside the 보증기간": lambda x, t: (
        x.is_annuity_month(t)
        and x.duration_mth(t) - x.t_ann() < 12 * x.guar_period_years
        and x.pols_annuity_oblig(t) == x.pols_annuitised() > x.pols_if(t)),
    "an instalment past the 보증기간": lambda x, t: (
        x.is_annuity_month(t)
        and x.duration_mth(t) - x.t_ann() >= 12 * x.guar_period_years
        and x.pols_annuity_oblig(t) == x.pols_if(t) > 0.0),
    "the GMAB premium charge running": lambda x, t: x.gmab_charge_prem_pp(t) > 0.0,
    "the GMAB premium charge stopped": lambda x, t: (
        _paying(x, t) and x.gmab_flag() == 1 and x.gmab_charge_prem_pp(t) == 0.0),
    "the acquisition charge stopped before 납입완료": lambda x, t: (
        _paying(x, t) and x.acq_charge_pp(t) == 0.0),
    "the deduction stepped up after 납입완료": lambda x, t: (
        x.maint_charge_after_pp(t) > 0.0),
    "the fund costs": lambda x, t: x.fund_expense_pp(t) > 0.0,
    "an account exhausted": lambda x, t: x.in_deferral(t) and x.av_pp(t) == 0.0,
    "the 채권형 weight on or above its floor": lambda x, t: (
        x.in_deferral(t) and x.av_pp(t) > 0.0
        and x.bond_weight(t) >= x.bond_floor() - 1e-12),
    "the 채권형 weight below its floor": lambda x, t: (
        x.in_deferral(t) and x.av_pp(t) > 0.0
        and x.bond_weight(t) < x.bond_floor() - 1e-12),
    "an acquisition expense": lambda x, t: x.pols_new_biz(t) > 0.0,
    "the survivors carried out at the horizon": lambda x, t: x.pols_maturity(t) > 0.0,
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
    ``model``, the splice's SEC model.  A T2 or T3 case calls this once it has compared the
    row, whatever the comparison found, so the row is released either way.  The record is
    :func:`_rule_breaches`'s, with the row's :func:`_branches`, and a row that raises is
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


def _every_state_months(end, deferral, pay, wd_start):
    """The S months a point whose S frame runs to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first policy year and the first anniversary; each anniversary of the deferral and the
    month before it, on which the policy year, the attained age, the surrender charge's
    step, the de-risking and the 중도인출 turn; the months either side of 납입완료,
    ``pay``, the GMAB premium charge's end at 84 and the acquisition charge's at 120, and
    the 중도인출's first, ``12 wd_start``; the 연금개시 and the months either side of it,
    ``deferral``, between which ``Data``'s rules of a contract in payment turn, and the
    payout's first anniversary; the 보증기간's end and either side; and the last 13 months
    of the frame.  With ``KRLIB_SEC_FULL=1``, every month of the deferral and of the
    payout's first year besides, and every anniversary of the payout and the month before
    it.  Each after the twin's month, 0, and before ``end``.
    """
    last = end if SEC_FULL else deferral + 13
    months = {*range(1, 14), *range(end - 13, end),
              *(m for a in range(12, last, 12) for m in (a - 1, a))}
    for edge in (pay, 84, 120, deferral, deferral + 120, 12 * wd_start):
        months |= {edge - 1, edge, edge + 1}
    if SEC_FULL:
        months |= set(range(1, min(deferral + 13, end)))
    return sorted(m for m in months if 0 < m < end)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        p = projection(s, key)
        found += [(point_id, d) for d in _every_state_months(
            p.proj_len(), p.t_ann(), min(p.pay_months(), p.t_ann()), p.wd_start_year())]
    return found


def _restated(root, s, states, edits):
    """The twins of ``s``'s points and a row in force at each of ``states``, ``(S point,
    month)``, built by the generator out of ``s`` into a copy of the product directory on
    the tables ``edits`` gives: ``(folder, table)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=())
    table, companions = build_sec_table(spec, s)
    assert companions == {}
    return _sec_inputs(root, table, edits), table


def _refused_in_force(folder):
    """What ``Data`` and ``proj_len()`` refuse of the table in ``folder``: ``Data``'s
    refusal, or each row's ``proj_len()``'s, each by the line that names it.  Each row is
    released once asked (:func:`_release`)."""
    model = mx.read_model(folder, name=_name("every"))
    try:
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

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each timing, the funds and the
    account at each instant, and ``claims`` at each kind of :data:`KINDS`, in every month
    before issue and at ``t = proj_len()``, the frame's closing time, which the
    roll-forward reads, against :data:`OUTSIDE_COVER`; the cells on the books,
    :data:`ON_THE_BOOKS`, 0.0 before issue and a number at ``t = proj_len()``, the state the
    frame closes on.  Then whether any of :data:`IN_COVER_ONLY` was evaluated at a month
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
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("av_pp_at", (t, _code(p, instant)), 0.0) for instant in INSTANTS]
        calls += [("fund_pp_at", (t, j, _code(p, instant)), 0.0)
                  for j in p.fund_ids() for instant in INSTANTS]
        calls += [("fund_pp", (t, j), 0.0) for j in p.fund_ids()]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        for name, args, want in calls:
            ask(name, args, want)
    for t in range(p.t_entry()):
        for name in ON_THE_BOOKS:
            ask(name, (t,), 0.0)
    for name in ON_THE_BOOKS:
        value = ask(name, (end,), None)
        if value is not None and not (type(value) is float and math.isfinite(value)):
            faults.append(f"{where}: {name}({end}) = {value!r}, not a number")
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
        coincide and the opening state is the state at issue: each fund, the strike, the
        withdrawals to date, and past the 연금개시 the annuity and the annuitised count.  For
        the same reason it is the test that catches a policy month passed as ``t`` (R1a): a
        charge window, a de-risking, a 중도인출, an attained age or a policy year read on the
        valuation clock.  The frame comparisons read SEC row ``t`` against S row ``t + d``
        in every column of each of S's four reports both hold, and fail frames that end
        apart.  The cell comparison then evaluates every cell of S's but
        :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month
        ``d`` on, moved onto SEC's clock: each fund at each instant, the count at each
        timing and the claims of each kind among them; on a row valued after its 연금개시,
        the four quantities struck there, :data:`STRUCK`, are left out.  Each compares to
        1e-9 relative with no absolute floor, but the residuals, which keep a floor of their
        own (:func:`_compare`).  An S cell this model lacked would fail it.

        The row is then recorded for the rules test and released (:func:`_settle`).
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
            for j in s_proj.fund_ids():
                assert sec_proj.fund_pp(0, j) == pytest.approx(
                    s_proj.fund_pp(month, j), rel=1e-9, abs=0.0), j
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

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of the frame, in
        each of S's four reports, and every cell of S's but :data:`FUTURE_EXEMPT` agrees at
        every argument S cached inside its own frame, moved ``k`` later, the funds at each
        instant and the annuity struck at the 연금개시 among them.  Each compares as the
        splice compares (:func:`_compare`).  Before issue every column of each report is an
        exact zero, but the 채권형 weight, 1.0 there as ``VA_KR_S`` gives it outside the
        연금개시 전 보험기간, and the contracts arrive in month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        rate or read keyed by an attained age or a policy year has been evaluated at a month
        before issue.  A recursion based at ``t == 0`` rather than at ``t_entry()``, or a
        decrement that evaluates its rate before asking whether the month is in cover,
        still gives the right numbers.  This is the only test that sees the first, and the
        guard test sees the second too.  The rows before issue are asserted present before
        they are asserted zero, in every report: a frame that opened at issue would have
        none, and its zeros would hold of nothing.
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, "future", s_point, -k)
        sec_proj = projection(sec, key)
        try:
            frames = {report: sec_proj.cells[report]() for report in REPORTS}
            assert _compare(s_proj, sec_proj, -k, FUTURE_EXEMPT) == []
            for report, frame in frames.items():
                assert list(frame.index[:k]) == list(range(k)), report
                before = frame.loc[:k - 1]
                if report == "result_av":
                    assert (before.pop("bond_weight") == 1.0).all(), report
                assert (before == 0.0).all().all(), report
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
          negative on a point past it: the 연금개시's month on a point in payment, which
          the amount struck there and the annuitised count would read.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion
          based at ``t == 0`` reads the zeros before issue, so no number shows it and no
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
        """Every state ``VA_KR_S`` reaches is a valid opening state (T5).

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a contract in
        force can be, the strike to the premiums paid and the withdrawals to date to the
        anniversaries that bear one among them, so they must accept each state the S model
        reaches: a rule exercised only on the rows the other tests choose could refuse a
        state S reaches elsewhere (D6).  So each point of S, its ten and the splice's eight
        variants, is restated in force by the generator at the edges of its windows, or with
        ``KRLIB_SEC_FULL=1`` at every month of its deferral besides
        (:func:`_every_state_months`), into one table beside the twins, on the splice's
        tables: ``Data`` reads it, and no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md
        §5.2, T5, precised at M10).  Among the states, the variants reach those S's own
        points do not: an account exhausted, a fund a rounding below 0 after it, three
        funds, funds parted from their allocation by their returns, the withdrawals to date
        at the cumulative cap, and the 채권형 weight below its floor.  ``VA_KR_SEC`` refuses no
        state ``VA_KR_S`` reaches, so none is set aside.
        """
        s = spliced[0]
        reached = _states(s)
        folder, rows = _restated(tmp_path / "every", s, reached, SPLICE_EDITS)
        assert len(rows) == len(s.Data.model_point_table()) + len(reached)
        refused = _refused_in_force(folder)
        assert not refused, f"{len(refused)} refused, first: {refused[:5]}"
        derived = rows[rows["row_kind"] == "derived"]
        funds = derived[[c for c in derived.columns if c.startswith("fund_pp_init_")]]
        deferring = derived["annuity_ann_pp_init"].isna()
        assert (funds[deferring].sum(axis=1) <= 0.01).any()
        assert funds["fund_pp_init_3"].notna().any()
        assert (derived["wd_cum_pp_init"] > 0.0).any()
        assert (derived["pols_annuitised_init"] > derived["policy_count"]).any()
        assert (derived["prem_paid_pp_init"] > 0.0).all()
        first = 12 * derived["wd_start_year"].clip(lower=1)
        assert ((derived["wd_cum_pp_init"] > 0.0)
                & (derived["duration_mth"] == first + 1)).any()

    # ---------------------------------------------------------------------------
    # The guards outside cover, on the committed points and the splice's future rows

    @pytest.mark.parametrize("grid", GRIDS)
    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced, grid):
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

        On every committed point, in every month before issue and at the frame's closing
        time, ``t = proj_len()``, which the roll-forward reads, on a model that evaluates
        nothing else; the cells on the books are 0.0 before issue and a number at the
        closing time.  So afterwards none of :data:`IN_COVER_ONLY` may hold a value from
        outside cover: ``is_active``'s docstring promises that outside cover no cell reads
        a rate, a band or an attained age the contract does not have.

        The committed table's points issued after the valuation date are two, so the same
        scan runs on the splice's future rows.  The default run scans :data:`CORE_POINTS`
        and the core's future rows, and the full grid the other committed points and the
        other future rows.  Each row is made afresh first and released after.

        Several of these guards change no number the frame shows: once the count is zero
        outside cover, every cash flow is too, and an unguarded value multiplies a zero
        count.  They are held here because they are what the docstrings promise a caller,
        and because the C step needs them: a table read at an age or a policy year the
        contract does not have would wrap round in a compiled model rather than fail
        (USLIB-SEC-PLAN.md F4, R1).
        """
        faults = []
        model = mx.read_model(model_path(SEC), name=_name("cover"))
        try:
            table = model.Data.model_point_table()
            for key, point_id in zip(point_keys(model), table.index):
                if not _on_grid(grid, point_id):
                    continue
                faults += _outside_cover_faults(projection(model, key), f"point {point_id}")
                _release(model, key)
        finally:
            _release_all(model)
            model.close()
        sec = spliced[1]
        futures = [case for case in _selected(FUTURES, CORE_FUTURES)
                   if (case in CORE_FUTURES) == (grid == "core")]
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
        summed as ``run_sec.py --block`` sums them, are indexed 0..971 and equal S's frame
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
        assert list(block.index) == list(range(COVER[1] + 12))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # What the core reaches

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: both sexes, both
        crediting bases, both modules, the youngest and the oldest issue age, the latest
        연금개시, the shortest deferral, the longest 납입기간 and the 기본보험료 at its
        maximum, which are the contract's boundaries, and a point below every S point's
        issue age, whose frame reads the bands of the 위험보험료 and the mortality no S point
        reads; the 보증형 and the 미보증형, each fund set and each path; and each kind of
        valuation month: the second month, an anniversary and a month off one, 납입완료 and
        the month after it, the GMAB premium charge's and the surrender charge's end, each
        de-risking and the month after one, the 연금개시, the month after it, an
        instalment, the 보증기간's end, a withdrawal's anniversary and the month after it,
        and the frame's last month.  And of some core future case the same
        boundaries, as Term's review asked (KRLIB-SEC-PLAN.md §6.1, *Review and rework*,
        finding 3), and issued off the valuation anniversaries and on them, more than a year
        on and at the horizon.

        Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use and each kind of state at the valuation date, and every branch and both sides of
        every ``min`` and ``max`` the full grid reaches.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``KRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = _s_table_with_variants()

        def at(p, column):
            return s_table.at[p, column]

        def pay(p):
            return 12 * int(at(p, "pay_term"))

        youngest = int(_s_table()["age_at_entry"].min())
        boundaries = {
            **{f"sex {x}": (lambda p, x=x: at(p, "sex") == x) for x in ("M", "F")},
            **{f"the {b} basis": (lambda p, b=b: at(p, "crediting_basis") == b)
               for b in sorted(set(s_table["crediting_basis"]))},
            "the 추가납입": lambda p: float(at(p, "addl_prem_ratio")) > 0.0,
            "the 중도인출": lambda p: float(at(p, "wd_ratio")) > 0.0,
            "the youngest issue age": lambda p: int(at(p, "age_at_entry")) == 15,
            "the oldest issue age": lambda p: int(at(p, "age_at_entry")) == 70,
            "the latest 연금개시": lambda p: int(at(p, "annuity_age")) == 80,
            "the shortest deferral": lambda p: (
                T_ANN[p] - pay(p) == 60 and int(at(p, "pay_term")) == 5),
            "the longest 납입기간": lambda p: int(at(p, "pay_term")) == 20,
            "the 기본보험료 at its maximum": lambda p: float(at(p, "basic_prem_pp")) == 1e6,
            "issued below every S point's issue age": lambda p: (
                int(at(p, "age_at_entry")) < youngest),
        }
        splices = {
            **{what: (lambda k, p, d, holds=holds: holds(p))
               for what, holds in boundaries.items()},
            "the 보증형": lambda k, p, d: int(at(p, "gmab")) == 1,
            "the 미보증형": lambda k, p, d: int(at(p, "gmab")) == 0,
            **{f"the {f} set": (lambda k, p, d, f=f: at(p, "fund_set") == f)
               for f in sorted(set(s_table["fund_set"]))},
            **{f"the {s} path": (lambda k, p, d, s=s: at(p, "scenario_id") == s)
               for s in sorted(set(s_table["scenario_id"]))},
            "the 추가납입 at its cap": lambda k, p, d: (
                float(at(p, "addl_prem_ratio")) == 2.0),
            "in the second month": lambda k, p, d: d == 1,
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "off an anniversary": lambda k, p, d: d % 12 not in (0, 11),
            "at 납입완료": lambda k, p, d: d == min(pay(p), T_ANN[p]),
            "a month past 납입완료": lambda k, p, d: d == pay(p) + 1,
            "at the end of the GMAB premium charge": lambda k, p, d: (
                d == 84 and int(at(p, "gmab")) == 1),
            "at a de-risking": lambda k, p, d: (
                d % 12 == 0 and 0 < T_ANN[p] - d <= 36),
            "a month past a de-risking": lambda k, p, d: (
                d % 12 == 1 and 0 < T_ANN[p] - d + 1 <= 36),
            "at the 연금개시": lambda k, p, d: d == T_ANN[p],
            "a month past the 연금개시": lambda k, p, d: d == T_ANN[p] + 1,
            "at an instalment in payment": lambda k, p, d: (
                d > T_ANN[p] and (d - T_ANN[p]) % 12 == 0),
            "at the 보증기간's end": lambda k, p, d: d == T_ANN[p] + 120,
            "at a withdrawal's anniversary": lambda k, p, d: (
                float(at(p, "wd_ratio")) > 0.0 and d % 12 == 0
                and d >= 12 * max(int(at(p, "wd_start_year")), 1) and d < T_ANN[p]),
            "a month past a withdrawal": lambda k, p, d: (
                float(at(p, "wd_ratio")) > 0.0 and d % 12 == 1
                and d > 12 * max(int(at(p, "wd_start_year")), 1) and d < T_ANN[p]),
            "in the frame's last month": lambda k, p, d: d == COVER[p] - 1,
        }
        futures = {
            **{what: (lambda p, k, holds=holds: holds(p))
               for what, holds in boundaries.items()},
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            "issued at the horizon": lambda p, k: k == 120,
        }
        missing = [what for what, holds in splices.items()
                   if not any(holds(*case) for case in CORE_SPLICES)]
        missing += [f"a future {what}" for what, holds in futures.items()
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

        Nothing in a comparison shows what it leaves out: dropped from :func:`_va_c4_also`,
        a code is simply not compared.  So the cells of a code are read from the model,
        each of a month and a timing or a kind (:func:`_coded_cells`); and what each takes
        is derived in modelx, not read from :data:`CODED`: on a fresh read of the committed
        model, and on every row of the splice grid this run selects, the twins, the rows
        restated in force and in payment and the future rows among them, each such cell is
        asked every code in the caches' one inner width, 0 to 7, in the row's first month
        on the books, and the codes it takes are those it does not refuse, ``invalid
        timing`` or ``VA_KR_S``'s ``unknown kind`` (:func:`_codes_taken`): the count's
        four timings, the account's four instants on a row in its deferral, where a fund
        refuses an instant it does not take, the claims' four kinds and their total, and the
        claim per contract's and the decrement's four kinds.  :data:`CODED` must name
        exactly the codes each takes, by the model's own References, row by row.
        ``claims_from_av`` refuses no code, answering 0.0 at every kind but ``DEATH`` and
        ``LAPSE``, as ``VA_KR_S``'s does, which is asserted at every code of the width, and
        :data:`CODED` names its four kinds.  Then :func:`_va_c4_also` is run on a stand-in
        of each of those rows (:class:`_Asked`), one at a time: it must ask each cell of a
        code at every code :data:`CODED` names, in every month of the frame and the month
        after it, each fund of the row's set at each instant, and the payout's crediting
        rate at every year of the factor, and nothing else, so that a code left out on one
        kind of row fails here, where a union over the rows would pass it.  And it must be
        the spec's ``c4_also``, which the conventions' C4 on the committed points passes
        (``kr_sec_support.spec_c4_also``).  Needs no compiler.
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
                    apart = {cell: (codes, named[cell]) for cell, codes in taken.items()
                             if codes != named[cell]}
                    if apart or set(taken) - set(named):
                        found.append(f"{where}: the cells of a code take, and CODED "
                                     f"names, {apart}")
                    stand_in = _Asked(p)
                    _va_c4_also(stand_in)
                    months = range(p.proj_len() + 1)
                    want = {cell: {(t, code) for t in months for code in codes}
                            for cell, codes in named.items()}
                    want["fund_pp_at"] = {(t, j, _code(p, i)) for t in months
                                          for j in p.fund_ids() for i in INSTANTS}
                    want["credit_rate"] = {(k,) for k in range(OMEGA - p.annuity_age())}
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
        assert SPEC.c4_also is _va_c4_also, SPEC.c4_also

    @pytest.mark.cython
    def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(
            self, spliced, sec_build, tmp_path):
        """C4 on the branches: compiled, every cell of the splice grid is modelx's.

        The sample traces the committed points alone, and they leave branches untaken,
        which are typed all the same, because every branch of a cell returns the one type
        the others return (sample_sec.py).  What the compiled model computes on them is
        held here: the splice grid's rows, S's points and its variants as twins, restated in
        force and in payment at T2's months and issued later, on the splice's tables, the
        two charge lines that ship at 0 switched on: the 중도인출 at its 50%, cumulative and
        residual caps, the account exhausted and the 월공제액 capped at it, the 추가납입 at
        its cap, a set of three funds, the longest cover, the funds parting and the floor
        breached, the de-riskings, the 연금개시 and the 보증기간's end among them.  The grid
        is the one this run's ``spliced`` selects, the core by default and the full grid
        under ``KRLIB_SEC_FULL=1``, and the test carries no ``sec_full`` mark, since a
        skipped compile test fails the cython_kr job.  The grid's SEC table goes beside the
        build :data:`C4_CHUNK` rows at a time, with the splice's tables, modelx sweeps every
        point fully, and the compiled model must agree at every argument modelx caches,
        identically on x86-64 and to 1e-12 relative elsewhere, with every raise and every
        ``Data`` array (``kr_sec_support.compiled_mismatches``).  Each chunk counts its
        rows, so that a chunk read short fails.
        """
        build = sec_build(SEC)
        folder = spliced[1].Data.input_dir()
        table = pd.read_csv(folder / TABLE, index_col="point_id")
        found, counted = [], 0
        for start in range(0, len(table), C4_CHUNK):
            chunk = table.iloc[start:start + C4_CHUNK]
            counted += len(chunk)
            case = compiled_case(build, tmp_path / f"chunk{start}", model_points=chunk,
                                 edits=SPLICE_EDITS)
            found += [f"rows {start} on: {line}" for line in compiled_mismatches(
                build, case, also=_va_c4_also)]
        assert counted == len(table) > len(_committed()), counted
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
# Data's first reads of its tables.  Measured at M17 on a model just read, at the longest
# cover, issued now or 120 months on: a cold net_cf in the 연금개시's month ran 15 cells
# beyond its chain, 795 deep at a chain of 780, through the transfer and the account; in the
# frame's last month 9, through the annuity's strike; and each chain head alone 5 to 11,
# which Term's 16 held.  The C step (M18) moved the fund's month above its chain: fund_pp
# reads its own previous month first and then takes the month's steps from fund_pp_at,
# instant by instant, so that its compiled frame is a small cell's, where a cell making
# the steps itself needed 376 KiB of C stack over the deferral, past K22's 320
# (KRLIB-SEC-PLAN.md §6.9, *C*, *The stack*).  At the chain's foot the first month's
# instants run above fund_pp(t_entry()), three of fund_pp_at and two of av_pp_at between
# them: the 연금개시's net_cf now runs 20 cells beyond its chain, 800 deep; the fund and
# the account alone 12 and 13; the strike and the withdrawals to date 16, the first
# 중도인출, in month 36, opening the fund's chain, and its foot, beneath theirs; the gross
# premiums 7, the count 5 and net_cf in the frame's last month 9, as at M17.  So 24, eight
# more than Term's; any chain of two cells a month still runs a frame's length beyond.
CHAIN_OVERHEAD = 24

# The contract's longest cover (product-spec.md, held by proj_len() and Data): issued at
# issue_age_min, 15, its 연금개시 at annuity_age_max, 80, paid over the longest 납입기간,
# 20 years, and run to omega_age, 120: 105 years, 1,260 months, 780 of them deferred.
YOUNGEST, LATEST, LONGEST_TERM = 15, 80, 20

# Each chain of the model and the cell that heads it, called cold, each on a read of its
# own: (cell, its arguments after t, the month it is called at).  The count, one cell a
# month to the frame's end, and net_cf over everything, in the frame's last month and in
# the 연금개시's, where the transfer reads the account; and in the deferral's last month,
# each chain on the books, one cell a month: each fund, the account over them, the strike,
# the withdrawals to date and the gross premiums paid.
CHAIN_HEADS = (("net_cf", (), "last"), ("net_cf", (), "annuity"),
               ("pols_if_at", ("BEF_NB",), "last"), ("fund_pp", (1,), "deferral"),
               ("av_pp", (), "deferral"), ("prem_paid_pp", (), "deferral"),
               ("wd_cum_pp", (), "deferral"), ("prem_paid_gross_pp", (), "deferral"))


def _head_month(p, when):
    """The month a chain head is called at on ``p``: the frame's last, the 연금개시's or
    the deferral's last."""
    annuity = p.t_ann() - p.duration_mth_init()
    return {"last": p.proj_len() - 1, "annuity": annuity, "deferral": annuity - 1}[when]


def _head_args(p, month, extra):
    """The arguments of a chain head called at ``month``, timings through :func:`_code`."""
    return (month, *(_code(p, a) if isinstance(a, str) else a for a in extra))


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
    """The contract at its longest cover, both modules on, and each row's frame and
    ``t_entry()``.

    S point 1's twin, issued at 15 with its 연금개시 at 80, 20년납, the 추가납입 at 100% and
    the 중도인출 at 10% from the third anniversary, as variant 16 is, issued at the
    valuation date and 120 months on, the shipped ``future_horizon_mth``: frames of 1,260
    and 1,380 months, whose chains stop at ``t_entry()``.  The shipped tables serve both:
    the mortality table runs from 15 to 120.  Returns ``(rows, frames)``.
    """
    committed = _committed()
    twin = _label(committed, "twin", 1, 0)
    top = committed.index.max()
    rows = committed.loc[[twin, twin]].assign(
        age_at_entry=YOUNGEST, annuity_age=LATEST, pay_term=LONGEST_TERM,
        addl_prem_ratio=1.0, wd_ratio=0.1, wd_start_year=3,
    ).set_axis([twin, top + 1]).rename_axis("point_id")
    rows = _set("duration_mth", [top + 1], -120)(rows)
    months = 12 * (OMEGA - YOUNGEST)
    return rows, ((twin, months, 0), (top + 1, months + 120, 120))


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
@pytest.mark.parametrize("grid", GRIDS)
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path, grid):
    """Called cold, each chain runs one cell a month back to ``t_entry()``, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of two cells a month, which gives the same numbers, needs twice the stack on
    every platform (F7): a fund read through the account's instants, each instant reading
    the month before through the next, or the strike through the 중도인출 it re-bases on,
    would be one.  On a model just read, nothing is cached, so modelx's stack trace counts
    how deep a call runs, against one cell a month back to ``t_entry()`` and
    :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` at its month, each on a read of
    its own, at the longest cover, 105 years from issue age 15, 65 of them deferred, issued
    now and 120 months on, both modules on (:func:`_longest_rows`), each row's frame
    asserted first, as uslib's §7.5 *Record — M5* and uklib's M1 ask.  The default run
    takes the row issued now, and the full grid the row issued 120 months on, whose chains
    stop at ``t_entry()``, 120, which the rules test holds of every future row besides.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows)
    found = []
    for label, months, entry in frames:
        if (entry == 0) != (grid == "core"):
            continue
        for cell, extra, when in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                p = _point(fresh, label)
                assert p.proj_len() == months and p.t_entry() == entry, label
                month = _head_month(p, when)
                args = _head_args(p, month, extra)
                depth, chain = _cold_depth(p, cell, args), month - entry
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where one cell a month back to its base {entry} "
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
    (UKLIB-SEC-PLAN.md, M10): at stage E this model's timings, instants and kinds were
    strings, which its chain cells compared, and the half that refuses every other string
    constant waited for the C step, which made them int codes (JPLIB-SEC-PLAN.md §4,
    *Settled by Term's E step*; KRLIB-SEC-PLAN.md §6.9, *Record — M17*).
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


# The cells the chains recurse through, one a chain: the count, each fund, the strike, the
# withdrawals to date and the gross premiums paid.  Each must be among those the test below
# checks.
CHAIN_CELLS = frozenset({"pols_if_at", "fund_pp", "prem_paid_pp", "wd_cum_pp",
                         "prem_paid_gross_pp"})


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
    through: ``proj_len()``, which every report reads first, ``mort_rate_at_age`` and
    ``ann_mort_rate_at_age``, which name an age outside the table, ``risk_prem_rate``,
    which names an age below the first band, and ``decl_rate`` and ``min_guar_rate``,
    which name a basis or a year the crediting table lacks, each held once at a chain's
    foot.  On a model just read, at the longest cover, issued now (:func:`_longest_rows`),
    each of :data:`CHAIN_HEADS` is called cold at its month, under modelx's stack trace,
    and the cells on the stack at its deepest point are counted.  A cell held there twice
    or more is one a chain recurses through; none of them may format text anywhere in its
    formula, at a raise, in an error branch or into a local, nor raise other than one
    exception on one string constant (:func:`_text_faults`): the frame holds a message's
    code whether or not its branch runs.  :data:`CHAIN_CELLS` must be among the cells
    checked, or the test would check less than it says.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows)
    found, checked = [], set()
    for label, months, entry in frames:
        if entry != 0:
            continue
        for cell, extra, when in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("deepest"))
            try:
                p = _point(fresh, label)
                month = _head_month(p, when)
                args = _head_args(p, month, extra)
                stack = _deepest_stack(p, cell, args)
                assert len(stack) > month - entry, (label, cell, len(stack))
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


def test_the_count_rolls_forward_through_new_business_and_decrements(sec_model):
    """The count leaves month t by its deaths, lapses and maturities, and is carried.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the three outflows of month ``t``, to 1e-12 of the
    count.  The count carried into the next month is exactly the end-of-month count,
    ``pols_if_at(t, "AFT_DECR")``, one sum in one order, Term's chassis (KRLIB-SEC-PLAN.md
    §6.9).  The count carried into ``t = proj_len()`` is 0.0, every survivor of the last
    month having matured at omega, as S's ``pols_if(proj_len())`` is, and so the step from
    the last row closes too.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t``, plus the new business of ``t + 1``, and row 0 opens from
    ``pols_if_init()``.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        end, tol = p.proj_len(), 1e-12 * max(p.policy_count(), 1.0)
        for t in range(end):
            out = p.pols_death(t) + p.pols_lapse(t) + p.pols_maturity(t)
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out, abs=tol), (point_id, t)
            assert p.pols_if_at(t, aft) == p.pols_if_at(t + 1, bef_nb), (point_id, t)
        assert p.pols_if_at(end, bef_nb) == 0.0 == p.pols_if(end), point_id
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(end))
        carried = (pols["pols_if"] - pols[list(OUTFLOWS)].sum(axis=1)).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= tol).all(), point_id


def test_the_annuitised_count_is_struck_once_and_owed_through_the_guarantee(sec_model):
    """The contracts that annuitised are counted at the 연금개시 and owed the 보증기간.

    On every committed point whose frame holds a 연금개시 or follows one, at every
    instalment of its frame: inside the 보증기간, policy months before ``T + 12
    guar_period_years``, the count an instalment is owed to, ``pols_annuity_oblig(t)``, is
    the annuitised count, ``pols_annuitised()``, whether the annuitant lives or not; after
    it, the survivors, ``pols_if(t)``.  The annuitised count is the count in force at the
    연금개시 on a point valued before it or at it, struck in the projection, and the
    ``pols_annuitised_init`` column on one valued after it, history (UKLIB-SEC-PLAN.md K14);
    the two are one number on S's split at its 연금개시.  Between instalments nothing is
    owed.
    """
    table = sec_model.Data.model_point_table()
    seen = set()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        at = p.t_ann() - p.duration_mth_init()
        if at >= 0:
            assert p.pols_annuitised() == p.pols_if(at), point_id
            seen.add("struck")
        else:
            assert p.pols_annuitised() == p.pols_annuitised_init(), point_id
            seen.add("carried")
        for t in range(p.proj_len()):
            owed = p.pols_annuity_oblig(t)
            if not p.is_annuity_month(t):
                assert owed == 0.0, (point_id, t)
            elif p.duration_mth(t) - p.t_ann() < 12 * p.guar_period_years:
                assert owed == p.pols_annuitised(), (point_id, t)
                seen.add("inside")
            else:
                assert owed == p.pols_if(t), (point_id, t)
                seen.add("after")
    assert seen == {"struck", "carried", "inside", "after"}, seen


def _struck_after(table):
    """The labels of ``table``'s rows valued after their 연금개시, ``duration_mth`` past
    ``12 (annuity_age - age_at_entry)``."""
    after = table["duration_mth"] > 12 * (table["annuity_age"] - table["age_at_entry"])
    return table.index[after].tolist()


def test_the_quantities_struck_at_the_yeongeum_gaesi_are_nan_on_a_point_valued_after_it(
        sec_model):
    """On a point valued after its 연금개시, the four quantities struck there are NaN, and
    on every other point numbers (KRLIB-SEC-PLAN.md §6.9, *Decided* 4).

    A point valued after its 연금개시 carries the annuity struck there and the count that
    annuitised, history, and no account or strike to strike anything else from: the
    account struck, ``av_ann_pp()``, and the GMAB's base, ``gmab_base_pp()``, return
    ``Data.struck_unknown()``, NaN, and through them the GMAB's payoff,
    ``gmab_claim_pp()``, and the 연금재원, ``annuity_fund_pp()``, are NaN too, where S's are
    numbers; no cell reads them after the 연금개시, and T2 leaves them out on such a row
    (:data:`STRUCK`).  So on every committed point valued after its 연금개시 each of the
    four must be the float NaN, and on every other point a finite number, so that a NaN
    made 0.0, which T2 cannot see, fails here (M18's review, finding 7).  The compiled
    section holds the compiled model to the same.
    """
    table = sec_model.Data.model_point_table()
    after = _struck_after(table)
    assert len(after) >= 5, after
    found = []
    for key, label in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        for name in sorted(STRUCK):
            value = p.cells[name]()
            nan = type(value) is float and math.isnan(value)
            number = type(value) is float and math.isfinite(value)
            if (label in after and not nan) or (label not in after and not number):
                found.append(f"point {label}: {name}() = {value!r}")
        del p
    assert not found, found[:10]


# What T4 multiplies policy_count by: not a whole number, because a count of contracts need
# not be one, so that a flow which read the count as whole contracts would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf
# and its two accounts' parts, premiums and transfers less outgo, each crossing 0.
CANCELLING = frozenset({"net_cf", "net_cf_sep", "net_cf_gen"})

# The two lines VA_KR_S ships at 0, switched on wherever a test asks every counted cell to
# be nonzero somewhere, as the splice switches them on (SPLICE_EDITS).
LINES_ON = {CHARGE: _charge_lines}


def _scaled(table, factor):
    """``table`` with every count multiplied by ``factor``: ``policy_count`` and, on a
    point valued after its 연금개시, ``pols_annuitised_init``."""
    return table.assign(policy_count=factor * table["policy_count"],
                        pols_annuitised_init=factor * table["pols_annuitised_init"])


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_contract_value(tmp_path, grid):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same
    per contract.

    The committed table, and a copy with every count multiplied by :data:`COUNT_FACTOR`,
    ``policy_count`` and the annuitised count beside it, are each read, on the committed
    tables with the two lines that ship at 0 switched on (:data:`LINES_ON`).  On every
    point ``result_cf`` and ``result_pols`` are 2.5 times the committed table's, element
    by element, to 1e-12 relative, :data:`CANCELLING`'s to 1e-12 of the column's largest
    magnitude: a scaled count is a computed float, which may come back from the CSV within
    two ulps (``kr_sec_support``'s module docstring).  ``result_av`` and
    ``result_charges``, per contract, are the committed table's exactly.  So is every
    other cell of :data:`COUNTED`, at every argument the sweep of the committed table's
    point cached: the count at each timing, the exits and the claims of each kind, which
    no report shows, among them, and the residuals, a rounding about 0 on that many
    contracts, to the residuals' floors scaled by the count (:func:`_compare`), the money
    residual's month by month at its check's scale on the scaled count
    (:func:`_money_floor`).  And every cell outside :data:`COUNTED` (each fund, the
    account, the strike, the annuity, every rate, both clocks, the flags) agrees bit for
    bit at every argument that sweep cached.
    So a flow that dropped the count, read it as whole contracts or met it twice, fails.

    The sweep is the reports' and the checks', and every counted cell of ``t`` over the
    frame, the claims of each kind among them, which the reports read through ``claims``.
    The default run takes :data:`CORE_POINTS`, on which each counted cell but the
    residuals is nonzero somewhere, and the full grid the other committed points.
    """
    table = _committed()
    base = mx.read_model(_sec_inputs(tmp_path / "base", table, LINES_ON),
                         name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", _scaled(table, COUNT_FACTOR),
                                       LINES_ON), name=_name("scaled"))
    reports = ("result_cf", "result_pols")
    counted = sorted(COUNTED - set(reports))
    residuals = RESIDUALS & COUNTED
    nonzero = set()
    try:
        for key, scaled_key, label in zip(point_keys(base), point_keys(scaled),
                                          table.index):
            if not _on_grid(grid, label):
                continue
            one, many = projection(base, key), projection(scaled, scaled_key)
            sweep(one)
            for name in counted:
                params = tuple(one.cells[name].parameters)
                if params == ("t",):
                    for t in range(one.proj_len()):
                        one.cells[name](t)
                elif params == ("t", "kind"):
                    for t in range(one.proj_len()):
                        for kind in KINDS:
                            one.cells[name](t, _code(one, kind))
            for report in reports:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                want = COUNT_FACTOR * b
                scale = want.abs().copy()
                for c in CANCELLING & set(b.columns):
                    scale[c] = scale[c].max()
                bad = ((d - want).abs() > 1e-12 * scale).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
            for report in ("result_av", "result_charges"):
                assert many.cells[report]().equals(one.cells[report]()), (key, report)
            for name in counted:
                keys = _cached_args(one.cells[name])
                wants = [COUNT_FACTOR * one.cells[name](*args) for args in keys]
                largest = max((abs(w) for w in wants), default=0.0)
                for args, want in zip(keys, wants):
                    floor = (_money_floor(one, name, *args, factor=COUNT_FACTOR)
                             if name in MONEY_RESIDUALS
                             else ABSOLUTE_FLOOR * COUNT_FACTOR if name in residuals
                             else 0.0)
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
    want = set(counted) - residuals
    if grid == "core":
        assert want <= nonzero, f"0 on every core point: {sorted(want - nonzero)}"


# The count the scaled-tolerance test projects every committed point at: a million
# contracts, at which the count residual passes its unscaled tolerance on some point of the
# core and of the rest.
MANY = 1e6

# The checks, each read by the tests that ask every check of a point.
CHECK_CELLS = ("check_net_cf", "check_pols_roll_fwd", "check_av_roll_fwd",
               "check_charge_split", "check_gmdb_floor", "check_bond_floor",
               "check_surr_chg_cap", "check_prem_alloc")


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_a_million_contracts(tmp_path, grid):
    """The count check scales its tolerance with the contracts on the books, and closes at
    1e6.

    A residual that weighs the count is rounding on that many contracts, so
    ``check_pols_roll_fwd`` holds its to ``roll_fwd_tol``, 1e-10, times
    ``max(policy_count(), 1)``, where ``VA_KR_S``'s tolerance is absolute: at the counts the
    other tests use, one contract, the two are one (KRLIB-SEC-PLAN.md §4, *Settled by Term's
    E step*).  So every committed point is projected from a copy where each counts
    :data:`MANY` contracts, the annuitised count beside it scaled alike: every check closes
    on each, and on some point the largest count residual exceeds its unscaled tolerance,
    so the scaling is what closes it (USLIB-SEC-PLAN.md §5.2, T4, precised at M10).
    ``check_net_cf``'s tolerance is ``VA_KR_S``'s, relative to the month's flows, which
    scale with the count; the checks of a per-contract amount, the account's, the
    guarantees' and the floor's, keep ``VA_KR_S``'s tolerances, and close too.  The default
    run takes :data:`CORE_POINTS`, and the full grid the other committed points, each set
    showing the scaling at work.
    """
    table = _committed()
    factor = MANY / table["policy_count"]
    many = table.assign(policy_count=MANY,
                        pols_annuitised_init=factor * table["pols_annuitised_init"])
    model = mx.read_model(_sec_inputs(tmp_path, many), name=_name("many"))
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if not _on_grid(grid, point_id):
                continue
            p = projection(model, key)
            assert p.policy_count() == MANY
            for check in CHECK_CELLS:
                assert p.cells[check]() is True, (point_id, check)
            worst = max(abs(p.check_pols_roll_fwd_resid(t)) for t in range(p.proj_len()))
            if worst > p.roll_fwd_tol:
                past.add("check_pols_roll_fwd_resid")
            del p
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert past == {"check_pols_roll_fwd_resid"}, past


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another contract under the same label, as
# a bad extract would, so that the check must look at the labels and not at whole rows.
# The point_ids are the committed table's: 1 to 10 the twins of S's points; 11 to 18 the
# anchor in force at 12, 84, 120, 205, 240, 300, 361 and 959, the last five at and after
# its 연금개시 at 240; 19, S point 4 at its 연금개시; 20, S point 6, 5년납, at 60; 21, S
# point 7 at 145, a month after its 연금개시; 22, S point 8, the 추가납입, at 121; 23 and 24,
# S point 9, the 중도인출, at 133 and 144; 25, S point 10 at 200, in payment; and 26 and 27
# S points 1 and 9 issued 13 and 25 months on.  A {file} in a message is the table's
# filename: every case is read by one model, from a file of its own (the malformed
# fixture).


def _drop(column):
    return lambda table: table.drop(columns=column)


def _count(points):
    return (f"{{file}}: policy_count must be a number, zero or more; it is not at point_id "
            f"{points}")


def _months(points):
    return (f"{{file}}: duration_mth must be a whole number of months; it is not at "
            f"point_id {points}")


def _whole(column, points):
    return (f"{{file}}: {column} must be a whole number, 0 or more; it is not at point_id "
            f"{points}")


def _below(column, points):
    return f"{{file}}: {column} must be below 2**53 in size; it is not at point_id {points}"


def _gmab(points):
    return f"{{file}}: gmab must be 0 or 1; it is not at point_id {points}"


def _sex(points):
    return f"{{file}}: sex must be M or F; it is not at point_id {points}"


def _menu(points):
    return (f"{{file}}: pay_term must be 5, 7, 10, 12, 15 or 20 years; it is not at "
            f"point_id {points}")


def _deferral(points):
    return (f"{{file}}: annuity_age - age_at_entry - pay_term, the deferral after napip "
            f"wallyo, must be 7 years or more, or 5 or more on a 5-year pay_term; it is "
            f"not at point_id {points}")


def _premium(points):
    return (f"{{file}}: basic_prem_pp must be a number above 0; it is not at point_id "
            f"{points}")


def _addl(points):
    return (f"{{file}}: addl_prem_ratio must be a number, 0 or more; it is not at point_id "
            f"{points}")


def _wd(points):
    return (f"{{file}}: wd_ratio must be a number from 0 to 1; it is not at point_id "
            f"{points}")


def _books(column, points):
    return (f"{{file}}: {column} must be a number, 0 or more, on a contract in force; it "
            f"is not at point_id {points}")


def _books_blank(column, points):
    return (f"{{file}}: {column} must be blank on a contract not yet in force, whose "
            f"premiums paid and withdrawals open at nil; it is not at point_id {points}")


def _none_taken(points):
    return (f"{{file}}: wd_cum_pp_init must be 0 on a contract whose jungdo inchul is off, "
            f"wd_ratio 0; it is not at point_id {points}")


def _annuitised(points):
    return (f"{{file}}: pols_annuitised_init must be a number, at least policy_count, on a "
            f"contract valued after its yeongeum gaesi, the contracts that annuitised; it "
            f"is not at point_id {points}")


def _annuitised_blank(points):
    return (f"{{file}}: pols_annuitised_init must be blank but on a contract valued after "
            f"its yeongeum gaesi; it is not at point_id {points}")


def _struck(points):
    return (f"{{file}}: annuity_ann_pp_init must be a number, 0 or more, on a contract "
            f"valued after its yeongeum gaesi, the annuity struck then; it is not at "
            f"point_id {points}")


def _struck_blank(points):
    return (f"{{file}}: annuity_ann_pp_init must be blank but on a contract valued after "
            f"its yeongeum gaesi; it is not at point_id {points}")


def _fund_set(points):
    return (f"{{file}}: fund_set must be a fund set of {FUND}; it is not at point_id "
            f"{points}")


def _scenario(points):
    return (f"{{file}}: scenario_id must be a scenario of {RETURN} that sets a return for "
            f"each fund of the point's fund set; it is not at point_id {points}")


def _basis(points):
    return (f"{{file}}: crediting_basis must be a basis of {CREDIT}; it is not at point_id "
            f"{points}")


def _fund(j, points):
    return (f"{{file}}: fund_pp_init_{j} must be a number, 0 or more within a cent, on a "
            f"contract in force; it is not at point_id {points}")


def _fund_moved(j, points):
    return (f"{{file}}: fund_pp_init_{j} must be 0 on a contract valued after its yeongeum "
            f"gaesi, the account having moved to the ilban gyejeong; it is not at point_id "
            f"{points}")


def _fund_blank(j, points):
    return (f"{{file}}: fund_pp_init_{j} must be blank on a contract not yet in force and "
            f"on one whose fund set does not hold fund {j}; it is not at point_id {points}")


ALL = list(range(1, 28))

# The first float below 0 and past 1, each of which pandas' default parser reads back:
# each range is refused one float past its edge (JPLIB-SEC-PLAN.md §4, *Settled by
# Medical's E step*), and read at it in the edges tests.
_BELOW_ZERO, _PAST_ONE = math.nextafter(0.0, -1.0), math.nextafter(1.0, 2.0)

MALFORMED = [
    ("a negative count", _set("policy_count", [11], -0.1), _count([11])),
    ("a count one float below 0", _set("policy_count", [12], _BELOW_ZERO), _count([12])),
    ("a blank count", _set("policy_count", [12], float("nan")), _count([12])),
    ("two bad counts", _set("policy_count", [11, 13], -1.0), _count([11, 13])),
    ("a text count", _set("policy_count", [14], "abc"), _count([14])),
    ("an infinite count", _set("policy_count", [14], float("inf")), _count([14])),
    # VA_KR_S reads none of the table's whole numbers with a check: int() cuts each, and
    # the columns read with it are refused at a half (KRLIB-SEC-PLAN.md §4, *Decided at the
    # review of M1*).
    ("a duration at a half", _set("duration_mth", [12], 84.5), _months([12])),
    ("a blank duration", _set("duration_mth", [26], float("nan")), _months([26])),
    ("a text duration", _set("duration_mth", [12], "x84"), _months([12])),
    ("an infinite duration", _set("duration_mth", [13], float("inf")), _months([13])),
    # numpy casts a float past int64 to the least int64, a contract issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [11], 1e19),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [11]"),
    ("durations of 2**53 months at two points", _set("duration_mth", [11, 13], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [11, 13]"),
    ("issued beyond the horizon", _set("duration_mth", [26], -121),
     "{file}: duration_mth must be -120 or more, a contract issued at most 120 months "
     "after the valuation date; it is not at point_id [26]"),
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_id", "policy_count", "duration_mth", *STATE, "sex",
                     "age_at_entry", "basic_prem_pp", "pay_term", "annuity_age", "gmab",
                     "fund_set", "scenario_id", "crediting_basis", "addl_prem_ratio",
                     "wd_ratio", "wd_start_year")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[11]].assign(policy_id="VA-009099")]),
     "{file}: point_id [11] appears more than once"),
    # VA_KR_S reads gmab with int(), which reads 0.5 as the 미보증형 and 2 as the 보증형.
    ("a gmab of 0.5", _set("gmab", [3], 0.5), _gmab([3])),
    ("a gmab of 2", _set("gmab", [1], 2), _gmab([1])),
    ("a blank gmab", _set("gmab", [2], float("nan")), _gmab([2])),
    ("a text gmab", _set("gmab", [4], "yes"), _gmab([4])),
    ("an unknown sex", _set("sex", [2], "X"), _sex([2])),
    ("a blank sex", _set("sex", [7], float("nan")), _sex([7])),
    ("an issue age at a half", _set("age_at_entry", [12], 40.5),
     _whole("age_at_entry", [12])),
    ("a blank issue age", _set("age_at_entry", [1], float("nan")),
     _whole("age_at_entry", [1])),
    ("a text issue age", _set("age_at_entry", [3], "x40"), _whole("age_at_entry", [3])),
    ("an infinite issue age", _set("age_at_entry", [5], float("inf")),
     _whole("age_at_entry", [5])),
    ("a negative issue age", _set("age_at_entry", [6], -1), _whole("age_at_entry", [6])),
    # numpy casts a number past int64 to the least int64, without a word: the table refuses
    # an age or a term of 2**53 or more, which an int64 vector cannot hold whole.
    ("an issue age past int64", _set("age_at_entry", [1], 1e19),
     _below("age_at_entry", [1])),
    ("an issue age of 2**53", _set("age_at_entry", [4], 2.0 ** 53),
     _below("age_at_entry", [4])),
    ("a 연금개시나이 at a half", _set("annuity_age", [15], 60.5),
     _whole("annuity_age", [15])),
    ("a blank 연금개시나이", _set("annuity_age", [8], float("nan")),
     _whole("annuity_age", [8])),
    ("a 연금개시나이 of 2**53", _set("annuity_age", [9], 2.0 ** 53),
     _below("annuity_age", [9])),
    ("a 납입기간 at a half", _set("pay_term", [13], 10.5), _whole("pay_term", [13])),
    ("a blank 납입기간", _set("pay_term", [6], float("nan")), _whole("pay_term", [6])),
    ("a text 납입기간", _set("pay_term", [7], "5y"), _whole("pay_term", [7])),
    ("a 중도인출 start at a half", _set("wd_start_year", [23], 11.5),
     _whole("wd_start_year", [23])),
    ("a blank 중도인출 start", _set("wd_start_year", [1], float("nan")),
     _whole("wd_start_year", [1])),
    ("a negative 중도인출 start", _set("wd_start_year", [9], -1),
     _whole("wd_start_year", [9])),
    # The contract writes a 납입기간 of 5, 7, 10, 12, 15 or 20 years (product-spec.md), a
    # menu Data holds as it holds a code.
    ("a 납입기간 of 8 years", _set("pay_term", [1], 8), _menu([1])),
    ("a 납입기간 of 0", _set("pay_term", [2], 0), _menu([2])),
    ("a 납입기간 of 25 years", _set("pay_term", [3], 25), _menu([3])),
    # The minimum 거치기간 after 납입완료: seven years, five on a 5년납 contract.
    ("a deferral of 6 years on a 10년납", _set("annuity_age", [1], 56), _deferral([1])),
    ("a deferral of 4 years on a 5년납", _set("annuity_age", [6], 64), _deferral([6])),
    ("a 연금개시 before 납입완료", _set("annuity_age", [2], 45), _deferral([2])),
    ("a negative premium", _set("basic_prem_pp", [1], -1.0), _premium([1])),
    ("a premium of 0", _set("basic_prem_pp", [2], 0.0), _premium([2])),
    ("a text premium", _set("basic_prem_pp", [9], "300k"), _premium([9])),
    ("an infinite premium", _set("basic_prem_pp", [8], float("inf")), _premium([8])),
    ("a blank premium", _set("basic_prem_pp", [3], float("nan")), _premium([3])),
    ("a 추가납입 one float below 0", _set("addl_prem_ratio", [8], _BELOW_ZERO), _addl([8])),
    ("a blank 추가납입", _set("addl_prem_ratio", [1], float("nan")), _addl([1])),
    ("an infinite 추가납입", _set("addl_prem_ratio", [3], float("inf")), _addl([3])),
    ("a 중도인출 one float below 0", _set("wd_ratio", [9], _BELOW_ZERO), _wd([9])),
    ("a 중도인출 one float past 1", _set("wd_ratio", [9], _PAST_ONE), _wd([9])),
    ("a blank 중도인출", _set("wd_ratio", [1], float("nan")), _wd([1])),
    ("a text 중도인출", _set("wd_ratio", [2], "10%"), _wd([2])),
    ("a blank strike in force", _set("prem_paid_pp_init", [12], float("nan")),
     _books("prem_paid_pp_init", [12])),
    ("a strike one float below 0", _set("prem_paid_pp_init", [13], _BELOW_ZERO),
     _books("prem_paid_pp_init", [13])),
    ("a text strike", _set("prem_paid_pp_init", [14], "36m"),
     _books("prem_paid_pp_init", [14])),
    ("an infinite strike", _set("prem_paid_pp_init", [11], float("inf")),
     _books("prem_paid_pp_init", [11])),
    ("a strike on new business", _set("prem_paid_pp_init", [1], 3600000.0),
     _books_blank("prem_paid_pp_init", [1])),
    ("a strike on future business", _set("prem_paid_pp_init", [26], 0.0),
     _books_blank("prem_paid_pp_init", [26])),
    ("a blank withdrawal to date in force", _set("wd_cum_pp_init", [23], float("nan")),
     _books("wd_cum_pp_init", [23])),
    ("a withdrawal to date one float below 0", _set("wd_cum_pp_init", [24], _BELOW_ZERO),
     _books("wd_cum_pp_init", [24])),
    ("a withdrawal to date on new business", _set("wd_cum_pp_init", [9], 0.0),
     _books_blank("wd_cum_pp_init", [9])),
    ("a withdrawal to date on future business", _set("wd_cum_pp_init", [27], 100.0),
     _books_blank("wd_cum_pp_init", [27])),
    ("a withdrawal of one float taken with the 중도인출 off",
     _set("wd_cum_pp_init", [12], math.nextafter(0.0, 1.0)), _none_taken([12])),
    ("no annuitised count in payment", _set("pols_annuitised_init", [16], float("nan")),
     _annuitised([16])),
    ("an annuitised count one float below the count",
     _set("pols_annuitised_init", [17], math.nextafter(_committed().at[17, "policy_count"],
                                                       0.0)), _annuitised([17])),
    ("a text annuitised count", _set("pols_annuitised_init", [18], "all"),
     _annuitised([18])),
    ("an infinite annuitised count", _set("pols_annuitised_init", [21], float("inf")),
     _annuitised([21])),
    # The 연금개시's own month strikes the annuity in the projection, from the opening
    # funds: a row valued at it carries no history of the payout.
    ("an annuitised count at the 연금개시", _set("pols_annuitised_init", [15], 0.1),
     _annuitised_blank([15])),
    ("an annuitised count in the deferral", _set("pols_annuitised_init", [12], 0.3),
     _annuitised_blank([12])),
    ("an annuitised count on future business", _set("pols_annuitised_init", [26], 1.0),
     _annuitised_blank([26])),
    ("no annuity in payment", _set("annuity_ann_pp_init", [16], float("nan")),
     _struck([16])),
    ("an annuity one float below 0", _set("annuity_ann_pp_init", [17], _BELOW_ZERO),
     _struck([17])),
    ("an infinite annuity", _set("annuity_ann_pp_init", [18], float("inf")),
     _struck([18])),
    ("a text annuity", _set("annuity_ann_pp_init", [25], "4m"), _struck([25])),
    ("an annuity at the 연금개시", _set("annuity_ann_pp_init", [19], 2000000.0),
     _struck_blank([19])),
    ("an annuity in the deferral", _set("annuity_ann_pp_init", [12], 2000000.0),
     _struck_blank([12])),
    ("an annuity on future business", _set("annuity_ann_pp_init", [27], 2000000.0),
     _struck_blank([27])),
    ("an unknown fund set", _set("fund_set", [1], "bond60_eq40"), _fund_set([1])),
    ("a blank fund set", _set("fund_set", [2], float("nan")), _fund_set([2])),
    ("an unknown scenario", _set("scenario_id", [1], "boom"), _scenario([1])),
    ("a blank scenario", _set("scenario_id", [3], float("nan")), _scenario([3])),
    ("an unknown crediting basis", _set("crediting_basis", [10], "decl_2017"),
     _basis([10])),
    ("a blank crediting basis", _set("crediting_basis", [2], float("nan")), _basis([2])),
    # Every committed point's set holds funds 1 and 2, so each needs both columns.
    ("no fund_pp_init_1 column", _drop("fund_pp_init_1"),
     f"{{file}} has no fund_pp_init_1 column, which point_id {ALL} needs: its fund set "
     f"holds fund 1"),
    ("no fund_pp_init_2 column", _drop("fund_pp_init_2"),
     f"{{file}} has no fund_pp_init_2 column, which point_id {ALL} needs: its fund set "
     f"holds fund 2"),
    ("a fund one float below a cent below 0",
     _set("fund_pp_init_1", [12], math.nextafter(-0.01, -1.0)), _fund(1, [12])),
    ("a blank fund in force", _set("fund_pp_init_2", [13], float("nan")), _fund(2, [13])),
    ("a text fund", _set("fund_pp_init_1", [14], "18m"), _fund(1, [14])),
    ("an infinite fund", _set("fund_pp_init_2", [11], float("inf")), _fund(2, [11])),
    ("a fund at minus infinity", _set("fund_pp_init_1", [20], -math.inf), _fund(1, [20])),
    ("a fund left in payment", _set("fund_pp_init_1", [16], 5.0), _fund_moved(1, [16])),
    ("a fund on new business", _set("fund_pp_init_2", [1], 150000.0),
     _fund_blank(2, [1])),
    ("a fund on future business", _set("fund_pp_init_1", [27], 0.0),
     _fund_blank(1, [27])),
    # Data's rules are held in their order (JPLIB-SEC-PLAN.md §4, *Decided at the review of
    # M12*): each row below breaks two rules, one in each stretch of the list, and is named
    # by the first, as the docstring of Data.model_point_table numbers them.
    ("a repeated point_id whose copy counts below 0 (rules 2, 3)",
     lambda t: pd.concat([t, t.loc[[11]].assign(policy_id="VA-009099", policy_count=-1.0)]),
     "{file}: point_id [11] appears more than once"),
    ("a negative count and a duration at a half (rules 3, 4)",
     _then(_set("policy_count", [16], -1.0), _set("duration_mth", [16], 300.5)),
     _count([16])),
    ("a duration at a half beyond the horizon (rules 4, 5)",
     _set("duration_mth", [26], -121.5), _months([26])),
    ("issued beyond the horizon with a gmab of 2 (rules 5, 6)",
     _then(_set("duration_mth", [26], -121), _set("gmab", [26], 2)),
     "{file}: duration_mth must be -120 or more, a contract issued at most 120 months "
     "after the valuation date; it is not at point_id [26]"),
    ("a gmab of 0.5 and an unknown sex (rules 6, 7)",
     _then(_set("gmab", [5], 0.5), _set("sex", [5], "X")), _gmab([5])),
    ("an unknown sex and an issue age at a half (rules 7, 8)",
     _then(_set("sex", [8], "X"), _set("age_at_entry", [8], 35.5)), _sex([8])),
    ("an issue age at a half with a 납입기간 of 8 years (rules 8, 9)",
     _then(_set("age_at_entry", [2], 40.5), _set("pay_term", [2], 8)),
     _whole("age_at_entry", [2])),
    ("a 납입기간 at a half, off the menu (rules 8, 9)", _set("pay_term", [4], 9.5),
     _whole("pay_term", [4])),
    ("a 납입기간 of 8 years and a deferral of 2 (rules 9, 10)",
     _then(_set("pay_term", [1], 8), _set("annuity_age", [1], 50)), _menu([1])),
    ("a deferral of 6 years and a premium of 0 (rules 10, 11)",
     _then(_set("annuity_age", [3], 56), _set("basic_prem_pp", [3], 0.0)), _deferral([3])),
    ("a premium of 0 and a negative 추가납입 (rules 11, 12)",
     _then(_set("basic_prem_pp", [8], 0.0), _set("addl_prem_ratio", [8], -1.0)),
     _premium([8])),
    ("a negative 추가납입 and a 중도인출 past 1 (rules 12, 13)",
     _then(_set("addl_prem_ratio", [9], -1.0), _set("wd_ratio", [9], 1.5)), _addl([9])),
    ("a 중도인출 past 1 and no strike in force (rules 13, 14)",
     _then(_set("wd_ratio", [23], 1.5), _set("prem_paid_pp_init", [23], float("nan"))),
     _wd([23])),
    ("a negative withdrawal to date with the 중도인출 off (rules 14, 15)",
     _set("wd_cum_pp_init", [12], -1.0), _books("wd_cum_pp_init", [12])),
    ("a withdrawal taken with the 중도인출 off and no annuitised count (rules 15, 16)",
     _then(_set("wd_cum_pp_init", [16], 5.0),
           _set("pols_annuitised_init", [16], float("nan"))), _none_taken([16])),
    ("an annuitised count below the count and no annuity (rules 16, 17)",
     _then(_set("pols_annuitised_init", [17], 0.05),
           _set("annuity_ann_pp_init", [17], float("nan"))), _annuitised([17])),
    ("no annuity and an unknown fund set (rules 17, 18)",
     _then(_set("annuity_ann_pp_init", [18], float("nan")),
           _set("fund_set", [18], "bond60_eq40")), _struck([18])),
    ("an unknown fund set and an unknown scenario (rules 18, 19)",
     _then(_set("fund_set", [12], "bond60_eq40"), _set("scenario_id", [12], "boom")),
     _fund_set([12])),
    ("an unknown scenario and a fund below 0 (rules 19, 20)",
     _then(_set("scenario_id", [13], "boom"), _set("fund_pp_init_1", [13], -1.0)),
     _scenario([13])),
]


# The labels an extract carries in the tests below: the committed points' in reverse, from
# 127 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(127, 100, -1))


def _extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    return extract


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
    the rows at fault by the labels the file gives them.  Each column ``VA_KR_S`` reads
    with ``int()`` is refused at a half, which ``int()`` would cut (KRLIB-SEC-PLAN.md §4,
    *Decided at the review of M1*), and each range one float past its edge, a count, a
    strike, withdrawals to date, an annuity, a 추가납입 and a 중도인출 one float below 0, a
    fund one float below a cent below it, an annuitised count one float below the count
    and withdrawals of one float where the 중도인출 is off, as the edges test reads each
    edge (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).  The last cases hold the
    rules' order, each row breaking two rules and named by the first.
    """
    model, files = malformed
    model.Data.model_point_file = files[case]
    _refused(model.Data.model_point_table,
             _relabelled(message.format(file=files[case])))


# Each horizon the horizon test sets, as (horizon, what modelx does): None, the committed
# table read; or the refusal's kind, "later" the point issued 25 months on past it, "no
# future" the two future points at 0, and "negative", "not finite" and "not whole" the
# horizon itself.
HORIZONS = [(120, None), (25, None), (24, "later"), (0, "no future"), (-1, "negative"),
            (24.0, "later"), (-1.0, "negative"),
            *[(value, "not finite") for value in (math.nan, math.inf, -math.inf)],
            *[(value, "not whole") for value in (24.5, -0.5)], (120.0, None)]


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a contract issued later than it, and 0 refuses
    all.

    The committed table's future points are issued 13 and 25 months on.  They read at the
    shipped 120 months and at 25, the shortest horizon that admits them both, and the
    second is refused at 24, by name.  At 0 the model takes no future new business, D4's
    fallback for a product that cannot support it, and the message says so, naming both.
    A negative horizon is itself refused, and so is one that is not a finite number, at NaN
    or plus infinity admitting any date of issue and at minus infinity raising
    ``OverflowError`` from the message's ``int()``, as jplib's W1 probe found
    (JPLIB-SEC-PLAN.md §4): refused by name, printed as ``float()`` prints it.  And one
    that is not a whole number of months is refused by name, printed as a float, before its
    sign is read: 24.5, which a compiled model would hold as 24, and -0.5, which it would
    hold as 0 (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).  Setting the
    Reference clears the table, so each value is read afresh.
    """
    committed = _committed()
    futures = [_label(committed, "future", p, k) for p, k in ((1, -13), (9, -25))]
    later = (f"{TABLE}: duration_mth must be -24 or more, a contract issued at most 24 "
             f"months after the valuation date; it is not at point_id [{futures[1]}]")
    no_future = (f"{TABLE}: duration_mth must be 0 or more: this model takes no future new "
                 f"business; it is not at point_id {futures}")
    model = mx.read_model(_sec_inputs(tmp_path, committed), name=_name("horizon"))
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
                assert len(model.Data.model_point_table()) == len(committed), horizon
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


def test_a_point_past_its_frame_is_refused_by_proj_len(tmp_path):
    """A point whose frame has ended has no projection, and ``proj_len()`` refuses it by
    name.

    The anchor in its last month is moved on to ``duration_mth`` 960, the month its frame
    ends, at omega.  That is a rule of the product, not of the table: it needs the frame
    the point's own columns and ``omega_age`` give, read where the frame is defined, so the
    table reads, and the point is refused on its first projection, rather than projecting
    nothing.  A loop over the block would meet the point only when it reached it, after
    projecting the points before it, so ``run_sec.py --block``, run beside the table, asks
    every point for its frame first: it fails naming the point, and prints nothing but its
    header before.
    """
    moved = _label(_committed(), "derived", 1, 959)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 960))
    message = (f"point_id {moved}: duration_mth 960 is at or past the end of the frame, "
               f"policy month 960")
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


# What the contract does not issue, refused by proj_len() as a point past its frame is, as
# (case, the table's edit, the References set, the point, the message, and the frame the
# point projects at the shipped References, or None).  Data reads an age, a premium, a
# ratio and a fund set as VA_KR_S does, so each reads.  product-spec.md writes issue ages
# from 15 to 70, a 연금개시나이 from 45 to 80, a 기본보험료 of at most 1,000,000 won a 구좌,
# a 추가납입 of at most 200% of the 기본보험료 and a 채권형 floor by the deferral's length,
# and the compiled caches will be sized from them and from omega_age; each bound is
# refused just outside it here, and accepted at it in the edges test.  And each bound,
# moved past a committed twin, refuses it, which at the shipped bound projects its frame:
# the Reference is what refuses it.  Point 1 is the anchor, male 40 to 60; point 6 male 55
# to 65, 5년납, on the 80/20 rung; point 8 male 35, the 추가납입 at 100%; point 9 female 45,
# the 중도인출; point 10 female 70 to 80 at the maximum premium.  A 납입기간 off the menu
# and a deferral below the minimum are Data's, in MALFORMED.
def _age_bounds(point, age, low, high):
    return (f"point_id {point}: the issue age, {age}, is outside issue_age_min to "
            f"issue_age_max, {low} to {high}")


def _annuity_bounds(point, age, low, high):
    return (f"point_id {point}: the yeongeum gaesi nai, {age}, is outside annuity_age_min "
            f"to annuity_age_max, {low} to {high}")


def _premium_bound(point, premium, high):
    return (f"point_id {point}: the gibon boheomnyo, {premium}, is above "
            f"basic_prem_pp_max, {high}")


def _addl_cap(point, ratio, cap):
    return (f"point_id {point}: addl_prem_ratio, {ratio}, is above addl_prem_cap_ratio, "
            f"{cap}, the chuga napip cap")


def _ladder(point, held, floor, years):
    return (f"point_id {point}: its fund set puts {held} of the premium in the "
            f"chaegwonhyeong, below the ladder's floor of {floor} for a {years}-year "
            f"deferral")


def _past_fund_max(point, fund, bound):
    return (f"point_id {point}: the fund set holds fund {fund}, past fund_id_max, {bound}, "
            f"the last fund id a compiled model's caches hold; raise fund_id_max, and "
            f"rebuild a compiled model, to project it")


def _past_omega(point, age, omega):
    return (f"point_id {point}: the yeongeum gaesi nai, {age}, is at or past omega_age, "
            f"{omega}, where the frame ends before the yeongeum gaesi")


def _past_frame(point, d):
    return (f"point_id {point}: duration_mth {d} is at or past the end of the frame, "
            f"policy month {d}")


def _strike_above(point, strike, paid):
    return (f"point_id {point}: prem_paid_pp_init, {strike}, is above the premiums paid "
            f"before the valuation month, {paid}, which a jungdo inchul only lowers")


def _strike_below(point, strike, paid):
    return (f"point_id {point}: prem_paid_pp_init, {strike}, is below the premiums paid "
            f"before the valuation month, {paid}, with no jungdo inchul taken")


def _taken_early(point, taken, d, first, t_ann):
    return (f"point_id {point}: wd_cum_pp_init, {taken}, is above 0 at duration_mth {d}, "
            f"though no jungdo inchul can have fallen before it: the first falls at policy "
            f"month {first}, and none from the yeongeum gaesi, at {t_ann}")


def _strike_edges(paid):
    """The lowest and the highest strike ``proj_len()`` admits on a point in force that
    has paid ``paid`` before the valuation month, as ``(low, high)``: each the last float
    whose gap from the premiums paid, computed as ``proj_len()`` computes it, is within
    ``1e-12`` of them, the next float past it refused."""
    tol = 1e-12 * paid
    high = paid + tol
    while not high - paid <= tol:
        high = math.nextafter(high, -math.inf)
    while math.nextafter(high, math.inf) - paid <= tol:
        high = math.nextafter(high, math.inf)
    low = paid - tol
    while not paid - low <= tol:
        low = math.nextafter(low, math.inf)
    while paid - math.nextafter(low, -math.inf) <= tol:
        low = math.nextafter(low, -math.inf)
    return low, high


def _in_payment(point, d):
    """An edit moving committed row ``point`` to ``duration_mth`` ``d``, after its
    연금개시, with the state ``Data`` asks of a row there: its funds 0, an annuity of
    1,000,000 won and an annuitised count equal to its count."""
    def edit(table):
        table = _set("duration_mth", [point], d)(table)
        for j in (1, 2):
            table = _set(f"fund_pp_init_{j}", [point], 0.0)(table)
        table = _set("annuity_ann_pp_init", [point], 1000000.0)(table)
        return _set("pols_annuitised_init", [point], table.at[point, "policy_count"])(table)
    return edit


# The committed rows the opening state's cases read, each found by what it is (_label): the
# anchor paid up at 120, its 120 premiums of 300,000 won paid and nothing withdrawn; S
# point 9 at 133, a month after its first 중도인출 at the eleventh anniversary, its strike
# re-based from the 48,000,000 won its 120 premiums of 400,000 paid, and at 144; and S point
# 10 in payment at 200, female 70 to 80, its 연금개시 at 120.
PAID_UP = _label(_committed(), "derived", 1, 120)
DRAWN = _label(_committed(), "derived", 9, 133)
DRAWING = _label(_committed(), "derived", 9, 144)
ENVELOPE = _label(_committed(), "derived", 10, 200)
PAID_UP_PREMIUMS, DRAWN_PREMIUMS = 36000000.0, 48000000.0
STRIKE_LOW, STRIKE_HIGH = _strike_edges(PAID_UP_PREMIUMS)
TAKEN = float(_committed().at[DRAWN, "wd_cum_pp_init"])


NOT_ISSUED = [
    ("an issue age of 14", _set("age_at_entry", [1], 14), {}, 1,
     _age_bounds(1, 14, 15, 70), None),
    ("an issue age of 71", _then(_set("age_at_entry", [10], 71),
                                 _set("annuity_age", [10], 81)), {}, 10,
     _age_bounds(10, 71, 15, 70), None),
    ("an issue age below a bound raised to 36", None, {"issue_age_min": 36}, 8,
     _age_bounds(8, 35, 36, 70), 1020),
    ("an issue age above a bound lowered to 69", None, {"issue_age_max": 69}, 10,
     _age_bounds(10, 70, 15, 69), 600),
    ("a 연금개시나이 of 44", _then(_set("age_at_entry", [1], 34), _set("annuity_age", [1], 44),
                                _set("pay_term", [1], 5)), {}, 1,
     _annuity_bounds(1, 44, 45, 80), None),
    ("a 연금개시나이 of 81", _set("annuity_age", [10], 81), {}, 10,
     _annuity_bounds(10, 81, 45, 80), None),
    ("a 연금개시나이 below a bound raised to 61", None, {"annuity_age_min": 61}, 1,
     _annuity_bounds(1, 60, 61, 80), 960),
    ("a 연금개시나이 above a bound lowered to 79", None, {"annuity_age_max": 79}, 10,
     _annuity_bounds(10, 80, 45, 79), 600),
    # Each threshold one float past (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*),
    # or the first float past it pandas' default parser reads back: 3.0.5's read
    # 1000000.0000000001 as 1,000,000, where 3.1.2's reads it as written, and the case
    # asserts what it writes, which either reads exactly.
    ("a 기본보험료 two floats above 1,000,000, the first the parser reads back",
     _set("basic_prem_pp", [10], 1000000.0000000002), {}, 10,
     _premium_bound(10, 1000000.0000000002, 1000000.0), None),
    ("a 기본보험료 above a bound lowered to 999,999", None, {"basic_prem_pp_max": 999999.0},
     10, _premium_bound(10, 1000000.0, 999999.0), 600),
    ("a 추가납입 one float above the cap", _set("addl_prem_ratio", [8], 2.0000000000000004),
     {}, 8, _addl_cap(8, 2.0000000000000004, 2.0), None),
    ("a 추가납입 above a cap lowered to 0.5", None, {"addl_prem_cap_ratio": 0.5}, 8,
     _addl_cap(8, 1.0, 0.5), 1020),
    ("a fund set below the ladder's floor", _set("fund_set", [6], "bond50_eq50"), {}, 6,
     _ladder(6, 0.5, 0.8, 10), None),
    ("a fund set below a floor raised to 0.6", None, {"bond_floor_long": 0.6}, 1,
     _ladder(1, 0.5, 0.6, 20), 960),
    ("a fund set one float below a floor raised a float", None,
     {"bond_floor_short": math.nextafter(0.8, 1.0)}, 6,
     _ladder(6, 0.8, 0.8000000000000002, 10), 780),
    # A rung at 1, the edge of its domain, read: the ladder refuses a set below it, and
    # prints the rung as the float a compiled model holds, written as an int too (M18's
    # review, finding 2).
    ("a fund set below a floor raised to 1", None, {"bond_floor_long": 1.0}, 1,
     _ladder(1, 0.5, 1.0, 20), 960),
    ("a fund set below a floor raised to 1, written as an int", None,
     {"bond_floor_long": 1}, 1, _ladder(1, 0.5, "1.0", 20), 960),
    # A fund past fund_id_max, the last id the compiled caches of a fund hold: the anchor's
    # set, funds 1 and 2, under a bound lowered to 1, written as an int and as a float,
    # which a message prints as an int either way; read before the ladder, which the set
    # meets.  A fund table naming a fund past the shipped bound is the readers' test's.
    ("a fund past a fund_id_max lowered to 1", None, {"fund_id_max": 1}, 1,
     _past_fund_max(1, 2, 1), 960),
    ("a fund past a fund_id_max lowered to 1, written as a float", None,
     {"fund_id_max": 1.0}, 1, _past_fund_max(1, 2, 1), 960),
    # A 연금개시 at or past omega_age, whose frame would end before it: point 10's at 80
    # under an omega_age lowered to 80.
    ("a 연금개시 at an omega_age lowered to 80", None, {"omega_age": 80}, 10,
     _past_omega(10, 80, 80), 600),
    ("an omega_age above omega_age_max", None, {"omega_age_max": 119}, 1,
     "point_id 1: omega_age, 120, is above omega_age_max, 119", 960),
    # The 중도인출's two limits, read on a point that withdraws alone: refused there, and
    # in the domain test on every point.
    ("a 50% cap above 1 on a 중도인출 point", None, {"wd_max_cv_ratio": 1.5}, 9,
     "point_id 9: wd_max_cv_ratio must be a number from 0 to 1, not 1.5", 900),
    ("a residual floor below 0 on a 중도인출 point", None, {"wd_min_residual_pp": -1.0}, 9,
     "point_id 9: wd_min_residual_pp must be a number, 0 or more, not -1.0", 900),
    # Each age bound written as a float too, which a message prints as an int either way:
    # a refusal printing a bound as set would print 36.0 here, and 36 above.  And each
    # Reference a refusal prints as a float, the premium bound, the 추가납입's cap and the
    # 중도인출's two limits, written as an int, which a message prints as the float a
    # compiled model holds: a refusal printing one as set would print 0 here, and 0.0
    # where it is written so (M18's review, finding 3).
    ("an issue age below a bound raised to 36, written as a float", None,
     {"issue_age_min": 36.0}, 8, _age_bounds(8, 35, 36, 70), 1020),
    ("an issue age above a bound lowered to 69, written as a float", None,
     {"issue_age_max": 69.0}, 10, _age_bounds(10, 70, 15, "69"), 600),
    ("a 연금개시나이 below a bound raised to 61, written as a float", None,
     {"annuity_age_min": 61.0}, 1, _annuity_bounds(1, 60, "61", 80), 960),
    ("a 연금개시나이 above a bound lowered to 79, written as a float", None,
     {"annuity_age_max": 79.0}, 10, _annuity_bounds(10, 80, 45, 79), 600),
    ("a 기본보험료 above a bound lowered to 999,999, written as an int", None,
     {"basic_prem_pp_max": 999999}, 10, _premium_bound(10, 1000000.0, 999999.0), 600),
    ("a 추가납입 above a cap lowered to 0, written as an int", None,
     {"addl_prem_cap_ratio": 0}, 8, _addl_cap(8, 1.0, "0.0"), 1020),
    ("a 50% cap of 2 on a 중도인출 point, written as an int", None, {"wd_max_cv_ratio": 2},
     9, "point_id 9: wd_max_cv_ratio must be a number from 0 to 1, not 2.0", 900),
    ("a residual floor of -1 on a 중도인출 point, written as an int", None,
     {"wd_min_residual_pp": -1}, 9,
     "point_id 9: wd_min_residual_pp must be a number, 0 or more, not -1.0", 900),
    ("a 연금개시 at an omega_age lowered to 80, written as a float", None,
     {"omega_age": 80.0}, 10, _past_omega(10, 80, 80), 600),
    ("an omega_age above omega_age_max lowered to 119.0", None, {"omega_age_max": 119.0},
     1, "point_id 1: omega_age, 120, is above omega_age_max, 119", 960),
    # An opening state VA_KR_S never reaches: its strike is the premiums paid until a
    # 중도인출, each withdrawal scaling it by a factor of 1 or less, and its withdrawals to
    # date 0 until an anniversary bearing one.  Each refused one float past proj_len()'s
    # edge, 1e-12 of the premiums paid either side of them, both edges read in the edges
    # test, and each refusal's month.
    ("a strike one float above the premiums paid", _set("prem_paid_pp_init", [PAID_UP],
                                                         math.nextafter(STRIKE_HIGH, 4e7)),
     {}, PAID_UP, _strike_above(PAID_UP, math.nextafter(STRIKE_HIGH, 4e7),
                                PAID_UP_PREMIUMS), None),
    ("a strike one float below the premiums paid, nothing withdrawn",
     _set("prem_paid_pp_init", [PAID_UP], math.nextafter(STRIKE_LOW, 0.0)), {}, PAID_UP,
     _strike_below(PAID_UP, math.nextafter(STRIKE_LOW, 0.0), PAID_UP_PREMIUMS), None),
    ("a strike above the premiums paid on a withdrawing point",
     _set("prem_paid_pp_init", [DRAWING], 48000001.0), {}, DRAWING,
     _strike_above(DRAWING, 48000001.0, DRAWN_PREMIUMS), None),
    ("withdrawals to date in the first 중도인출's own month",
     _set("duration_mth", [DRAWN], 132), {}, DRAWN,
     _taken_early(DRAWN, TAKEN, 132, 132, 204), None),
    ("withdrawals to date where the first 중도인출 falls at the 연금개시",
     _then(_set("wd_ratio", [ENVELOPE], 0.1), _set("wd_start_year", [ENVELOPE], 10),
           _set("wd_cum_pp_init", [ENVELOPE], 1000000.0)), {}, ENVELOPE,
     _taken_early(ENVELOPE, 1000000.0, 200, 120, 120), None),
    # proj_len()'s order past the References (JPLIB-SEC-PLAN.md §4, *Decided at the review
    # of M17*): each row breaks two of its stretches either side of a boundary and is named
    # by the first.  The contract's bounds, then the frame: S point 10 in payment moved to
    # its frame's end at a premium above the maximum.  The frame, then the 중도인출's
    # limits: S point 9 moved to its frame's end, in payment, under a 50% cap above 1.  The
    # limits, then the opening state: S point 9 at 144 under that cap, its strike above the
    # premiums paid.  And within the state, the strike before the withdrawals to date: S
    # point 9 at 132 with that strike.  The References' place is held by the Reference
    # cases, each refusing every point.
    ("a premium above the maximum past the frame (the bounds, then the frame)",
     _then(_set("duration_mth", [ENVELOPE], 600),
           _set("basic_prem_pp", [ENVELOPE], 1000001)), {}, ENVELOPE,
     _premium_bound(ENVELOPE, 1000001.0, 1000000.0), None),
    ("past the frame under a 50% cap above 1 (the frame, then the limits)",
     _in_payment(DRAWING, 900), {"wd_max_cv_ratio": 1.5}, DRAWING,
     _past_frame(DRAWING, 900), None),
    ("a 50% cap above 1 and a strike above the premiums paid (the limits, then the state)",
     _set("prem_paid_pp_init", [DRAWING], 48000001.0), {"wd_max_cv_ratio": 1.5}, DRAWING,
     f"point_id {DRAWING}: wd_max_cv_ratio must be a number from 0 to 1, not 1.5", None),
    ("a strike above the premiums paid and withdrawals to date early (the strike, then "
     "the withdrawals)",
     _then(_set("duration_mth", [DRAWN], 132), _set("prem_paid_pp_init", [DRAWN],
                                                    48000001.0)), {}, DRAWN,
     _strike_above(DRAWN, 48000001.0, DRAWN_PREMIUMS), None),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.9).

    ``VA_KR_S`` enforces none of the product's bounds: an issue age of 85 projects, every
    check True, and so does a 기본보험료 above the maximum, a 추가납입 above its cap or a
    fund set below its 채권형 floor (KRLIB-SEC-PLAN.md §6.9, *S's own defects met*).  The
    contract does not write them, and the compiled model's caches will be sized from the
    contract: a frame of at most 105 years from issue and the horizon, attained ages to
    omega.  So the frame refuses such a point, naming it, as it refuses a point past its
    frame, and every report with it (:data:`NOT_ISSUED`): each value just past a bound,
    and each bound moved past a committed twin, whose frame ``proj_len()`` gives at the
    shipped bound, on a model read afresh.  It refuses an opening state ``VA_KR_S`` never
    reaches too: a strike above the premiums paid, or below them with nothing withdrawn,
    and withdrawals to date where none can have fallen, each one float or one month past
    its edge.  And four rows, each breaking two of its stretches, are named by the first,
    its order past the References.  A bound off by one, or a refusal lost, lets a point
    through.  The table reads either way.  Each message is asserted whole, so that a bound
    printed as set, ``36.0`` where the message ends ``36``, fails, as a substring would
    not (JPLIB-SEC-PLAN.md §4).  Every Reference is set on a model just read, before its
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


# The References of the frame, refused by name on every point, first in the frame, at each
# value read as another, a check vacuous at, or a refusal unformable at (JPLIB-SEC-PLAN.md
# §4, *Decided at the reviews of M10, M4 and Term's pool*), as (case, the Reference, the
# value, the message after the point's label).  A contract bound, which only refusals read,
# not finite, at NaN bounding nothing and at an infinity bounding nothing or its refusal's
# int() raising OverflowError, or an age bound not a whole number; omega_age, a parameter
# the frame counts its years with, not finite or not whole; each count of years a window
# runs, not finite, not whole or below 0, -1 the first whole number past it; the
# de-risking's target and each rung of the 채권형 ladder not finite or outside 0 to 1, one
# float past either end; the 추가납입's cap and the 중도인출's two limits not finite; and a
# tolerance not finite, at infinity passing every check and at NaN or minus infinity
# failing each.  Each domain's edge is read (REFERENCE_EDGES).  Data's horizon not finite
# is Data's, in the horizon's own test.  No Reference of the model is left that a point
# reads and no point refuses, so no value of one is held to fail a check instead.
_BOUNDS = ("issue_age_min", "issue_age_max", "annuity_age_min", "annuity_age_max",
           "omega_age_max", "fund_id_max")
_YEARS = ("acq_charge_years", "gmab_charge_years", "surr_chg_years", "guar_period_years",
          "derisk_lead_years", "wd_cum_cap_years")
_SHARES = ("derisk_bond_target", "bond_floor_short", "bond_floor_mid", "bond_floor_long")
_FINITE = ("basic_prem_pp_max", "omega_age", "addl_prem_cap_ratio", "wd_max_cv_ratio",
           "wd_min_residual_pp", "roll_fwd_tol", "val_tol")
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
NONFINITE_DOMAINS = [
    *[(f"{ref} at {name}", ref, value, f"{ref} must be a finite number, not {float(value)}")
      for ref in (*_BOUNDS, *_YEARS, *_SHARES, *_FINITE) for name, value in _VALUES],
    *[(f"{ref} at {half}", ref, half, f"{ref} must be a whole number, not {half}")
      for ref, half in zip((*_BOUNDS, "omega_age", *_YEARS),
                           (15.5, 69.5, 45.5, 79.5, 119.5, 7.5, 119.5, 9.5, 6.5, 6.5, 9.5,
                            2.5, 9.5))],
    *[(f"{ref} at -1", ref, -1, f"{ref} must be 0 years or more, not -1")
      for ref in _YEARS],
    *[(f"{ref} at {value}", ref, value, f"{ref} must be a number from 0 to 1, not "
       f"{float(value)}")
      for ref, value in zip(_SHARES, (_PAST_ONE, _BELOW_ZERO, _PAST_ONE, _BELOW_ZERO))],
    # Each share written as an int past its domain, which the refusal prints as the float
    # a compiled model holds (M18's review, finding 3).
    *[(f"{ref} at {value}", ref, value, f"{ref} must be a number from 0 to 1, not {text}")
      for ref, value, text in zip(_SHARES, (2, -1, 2, -1), ("2.0", "-1.0", "2.0", "-1.0"))],
]

# The default run asks each Reference of NONFINITE_DOMAINS at one value, and the full grid
# at every one (KR6): each bound at a value at which it would bound nothing, and the issue
# age's maximum at one at which it would refuse every point, so that the References' place
# before the contract's bounds is held by default (M17's review, finding 4); each count of
# years and each share at a value at which a window or a rung would vanish or never end,
# each tolerance at infinity, the value at which it would be vacuous; the whole numbers
# at a half, a count of years below 0 and a share above 1, once each; and each share
# written as an int, so that a refusal printing a share as set fails by default.
NONFINITE_CORE = frozenset({
    "issue_age_min at NaN", "issue_age_max at infinity", "issue_age_max at minus infinity",
    "annuity_age_min at minus infinity",
    "annuity_age_max at NaN", "omega_age_max at infinity", "fund_id_max at minus infinity",
    "acq_charge_years at NaN",
    "gmab_charge_years at infinity", "surr_chg_years at minus infinity",
    "guar_period_years at NaN", "derisk_lead_years at infinity", "wd_cum_cap_years at NaN",
    "derisk_bond_target at NaN", "bond_floor_short at infinity", "bond_floor_mid at NaN",
    "bond_floor_long at minus infinity", "basic_prem_pp_max at NaN", "omega_age at NaN",
    "addl_prem_cap_ratio at infinity", "wd_max_cv_ratio at NaN",
    "wd_min_residual_pp at minus infinity", "roll_fwd_tol at infinity",
    "val_tol at infinity", "issue_age_min at 15.5", "omega_age at 119.5",
    "guar_period_years at 9.5", "derisk_lead_years at -1",
    "derisk_bond_target at 1.0000000000000002", "derisk_bond_target at 2",
    "bond_floor_short at -1", "bond_floor_mid at 2", "bond_floor_long at -1"})
assert NONFINITE_CORE <= {c[0] for c in NONFINITE_DOMAINS}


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
    (:data:`NONFINITE_DOMAINS`), whether the point reads the Reference or not: a point in
    payment the de-risking's, a point that never withdraws the 중도인출's limits, a point
    issued at the valuation date the bounds.  Under a tolerance each check of every point
    is refused with the same message, each reading ``proj_len()`` first, so that no check
    answers on a point whose reports are refused.  By default each Reference at one value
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


# Each Reference of the frame's domains at its edge, read as one float or one whole number
# past it is refused (NONFINITE_DOMAINS), as (case, the References set together, the points
# projected on them): the de-risking's target at 0, a de-risking that would move nothing,
# each rung of the 채권형 ladder at 0, which every fund set meets, and each count of years
# at 0, a window that never opens; and the target at 1, a de-risking that moves the whole
# account to the 채권형.  A rung at 1, which a set only wholly in the 채권형 would meet,
# refuses the anchor by the ladder and not by its domain (NOT_ISSUED).  Each on the
# anchor, which de-risks and reads every window but the 중도인출's, and the first on S
# point 9 besides, which withdraws.
REFERENCE_EDGES = [
    ("each at 0", {"derisk_bond_target": 0.0, "bond_floor_short": 0.0,
                   "bond_floor_mid": 0.0, "bond_floor_long": 0.0,
                   **{ref: 0 for ref in _YEARS}}, (1, 9)),
    ("the de-risking's target at 1", {"derisk_bond_target": 1.0}, (1,)),
]


@pytest.mark.parametrize("case, refs, points", REFERENCE_EDGES,
                         ids=[c[0] for c in REFERENCE_EDGES])
def test_a_reference_at_the_edge_of_its_domain_is_read(case, refs, points):
    """A Reference at the edge of its domain is read on every point, and the points that
    read it project, every check True (§4, *Settled by Medical's E step*).

    Each domain :data:`NONFINITE_DOMAINS` refuses one float or one whole number past its
    edge is held at the edge too (:data:`REFERENCE_EDGES`), on the committed model read
    for the case, its References set before it computes anything (K7): a share of the
    account at 0 and at 1, and a count of years at 0.  At the target's 1 the anchor's
    de-risking at ``T - 36`` moves its whole account to the 채권형, whose weight is then 1
    to the 연금개시; at 0, with no lead year, no de-risking moves money.
    """
    model = mx.read_model(model_path(SEC), name=_name("reference_edge"))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        for point in points:
            p = _point(model, point)
            assert all(p.cells[check]() for check in CHECK_CELLS), (case, point)
            moved = [t for t in range(p.proj_len()) if p.derisk_amount_pp(t) > 0.0]
            if refs["derisk_bond_target"] == 1.0:
                assert moved[0] == p.t_ann() - 36 - p.duration_mth_init(), moved
                assert all(p.bond_weight(t) == 1.0 for t in range(moved[0], p.t_ann()))
            else:
                assert moved == [], (case, point, moved)
            del p
    finally:
        _release_all(model)
        model.close()


@pytest.mark.parametrize("grid", GRIDS)
def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path, grid):
    """A zero count, whole numbers in any type, the horizon and each bound's edge are read.

    A count of 0 is a point that projects zeros, here in the anchor's last month;
    ``84.0`` is a whole number of months, read back as the int the policy clock counts in;
    a contract issued 120 months after the valuation date, the shipped
    ``future_horizon_mth``, is the last one the table admits.  Each range's edge is read,
    as one float past it is refused (:data:`MALFORMED`): a fund a cent below 0, a rounding
    an exhausted account closes on, which an extract carries to the cent; a strike of 0, on
    the 중도인출 point at its second withdrawal, whose strike each withdrawal has scaled
    down; an annuitised count equal to the count, no annuitant having died since the
    연금개시; an annuity of 0; a 중도인출 of all the 해약환급금 the caps allow,
    ``wd_ratio`` 1; and the 추가납입 at its cap.  Each edge of the opening state
    ``proj_len()`` holds is read, as one float or one month past it is refused
    (:data:`NOT_ISSUED`): on the anchor paid up, the strike ``1e-12`` of its premiums paid
    above them, and on it a deferral later, below them, nothing withdrawn; and withdrawals
    to date on S point 10 in payment, its 중도인출 switched on from the anniversary before
    its 연금개시, the last that bears one, as on the committed 중도인출 point a month after
    its first.  And each bound of the contract at its edge projects: an issue age of 15
    and of 70; a 연금개시나이 of 45 and of 80; a 기본보험료 of 1,000,000; the deferral's
    minimum, 7 years after a 10년납 and 5 after a 5년납; and each 납입기간 the contract
    writes, the committed twins holding 5, 10 and 20 years and the edits 7, 12 and 15, on
    twins 5, 7 and 6.  The edits hold the edges the committed twins do not; the committed
    twins hold the rest, female 70 to 80 at the maximum premium and a 5년납 with a deferral
    of 5 years after it, as twins 10 and 6, which the conventions project with every
    check.  The default run reads the interface's edges, each on the point that carries
    it, and the full grid projects the contract's, each on a twin, from issue to omega.
    """
    committed = _committed()
    last = _label(committed, "derived", 1, 959)
    early = _label(committed, "derived", 1, 84)
    deferring = _label(committed, "derived", 1, 205)
    late = _label(committed, "future", 1, -13)
    paid = _label(committed, "derived", 1, 300)
    later = _label(committed, "derived", 1, 361)

    def edit(table):
        table = _set("policy_count", [last], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [late], -120.0)(table)
        table = _set("fund_pp_init_2", [early], -0.01)(table)
        table = _set("prem_paid_pp_init", [DRAWING], 0.0)(table)
        table = _set("prem_paid_pp_init", [PAID_UP], STRIKE_HIGH)(table)
        table = _set("prem_paid_pp_init", [deferring], STRIKE_LOW)(table)
        table = _then(_set("wd_ratio", [ENVELOPE], 0.1),
                      _set("wd_start_year", [ENVELOPE], 9),
                      _set("wd_cum_pp_init", [ENVELOPE], 1000000.0))(table)
        table = _set("pols_annuitised_init", [paid], table.at[paid, "policy_count"])(table)
        table = _set("annuity_ann_pp_init", [later], 0.0)(table)
        table = _set("wd_ratio", [9], 1.0)(table)
        table = _set("addl_prem_ratio", [8], 2.0)(table)
        table = _then(_set("age_at_entry", [1], 15), _set("annuity_age", [2], 57),
                      _set("age_at_entry", [3], 30), _set("annuity_age", [3], 45),
                      _set("pay_term", [3], 5), _set("pay_term", [4], 20),
                      _set("annuity_age", [4], 67), _set("pay_term", [5], 7),
                      _set("pay_term", [7], 12), _set("annuity_age", [7], 67),
                      _set("pay_term", [6], 15), _set("annuity_age", [6], 77))(table)
        return table

    model = _read_edited(tmp_path, edit)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, last).result_cf()
        assert len(df) == 1 and (df == 0.0).all().all()
        cent = _point(model, early)
        assert cent.duration_mth(0) == 84 and type(cent.duration_mth(0)) is int
        assert cent.fund_pp_init(2) == -0.01
        assert all(cent.cells[check]() for check in CHECK_CELLS)
        nil = _point(model, DRAWING)
        assert nil.prem_paid_pp_init() == 0.0 < nil.wd_cum_pp_init()
        assert all(nil.cells[check]() for check in CHECK_CELLS)
        high, low = _point(model, PAID_UP), _point(model, deferring)
        assert high.prem_paid_pp_init() == STRIKE_HIGH and high.proj_len() == 840
        assert low.prem_paid_pp_init() == STRIKE_LOW and low.proj_len() == 755
        taken = _point(model, ENVELOPE)
        assert taken.wd_cum_pp_init() == 1000000.0 and taken.proj_len() == 400
        issued = _point(model, late)
        assert (issued.t_entry(), issued.proj_len(), issued.pols_new_biz(120)) == (
            120, 1080, 1.0)
        level = _point(model, paid)
        assert level.pols_annuitised() == level.policy_count()
        assert all(level.cells[check]() for check in CHECK_CELLS)
        struck = _point(model, later)
        assert struck.annuity_ann_pp() == 0.0 and struck.is_annuity_month(11)
        assert struck.claims(11, _code(struck, "ANNUITY")) == 0.0 < (
            struck.pols_annuity_oblig(11))
        assert all(struck.cells[check]() for check in CHECK_CELLS)
        del cent, nil, high, low, taken, issued, level, struck
        for point, months in ((1, 1260), (2, 960), (3, 1080), (4, 960), (5, 960),
                              (6, 780), (7, 864), (8, 1020), (9, 900)):
            p = _point(model, point)
            assert p.proj_len() == months, point
            if grid == "full":
                assert len(p.result_cf()) == months, point
                assert all(p.cells[check]() for check in CHECK_CELLS), point
            del p
        assert [int(read.at[p, "pay_term"]) for p in (5, 7, 6)] == [7, 12, 15]
    finally:
        _release_all(model)
        model.close()


# A fund table holding a set no point holds, UNUSED_SET, of the anchor's 채권형 and a fund
# no shipped set holds, 3, whose column the committed table lacks: rule 20 asks a fund's
# column only where a point's set holds the fund (M18's review, finding 1).
UNUSED_SET = "unused"
UNUSED_EDITS = {FUND: _with_rows([
    {"fund_set": UNUSED_SET, "fund_id": 1, "asset_class": "bond", "alloc": 0.60,
     "mgmt_fee": 0.0040, "label": "chaegwonhyeong"},
    {"fund_set": UNUSED_SET, "fund_id": 3, "asset_class": "equity", "alloc": 0.40,
     "mgmt_fee": 0.0065, "label": "jusikhyeong"}])}

# The committed rows the unused set's test projects: the anchor in force 84 months, in
# payment at 300 and the 중도인출 point a month after its first withdrawal, each reading
# its opening state.
UNUSED_POINTS = (_label(_committed(), "derived", 1, 84),
                 _label(_committed(), "derived", 1, 300), DRAWN)


def test_a_set_no_point_holds_needs_no_column_for_its_funds(sec_model, tmp_path):
    """A fund table may hold a set no point holds, whose fund has no column in the model
    point table, and every point projects as it does without it.

    ``Data.model_point_table()`` asks for a fund's ``fund_pp_init_<j>`` column only where
    a point's set holds the fund (rule 20), and the in-force model read a fund with no
    column as blank; so ``Data.fund_pp_init()``, which holds each set's funds by position,
    reads it as blank too, the 0.0 of a blank read by no formula, at the positions of no
    point's row (M18's review, finding 1).  On the committed table, which has no column for
    fund 3, beside a fund table holding :data:`UNUSED_SET`, funds 1 and 3, the table is
    read, ``Data.fund_pp_init()`` is the shipped model's array, and each point of
    :data:`UNUSED_POINTS`, in force, projects the shipped model's ``result_cf()`` exactly.
    The compiled section holds the compiled model on the same tables.
    """
    committed = _committed()
    assert "fund_pp_init_3" not in committed.columns
    model = mx.read_model(_sec_inputs(tmp_path, committed, UNUSED_EDITS),
                          name=_name("unused"))
    try:
        sets = model.Data.fund_sets().index.get_level_values("fund_set")
        assert UNUSED_SET in set(sets) and UNUSED_SET not in set(
            model.Data.model_point_table()["fund_set"])
        np.testing.assert_array_equal(model.Data.fund_pp_init(),
                                      sec_model.Data.fund_pp_init())
        for label in UNUSED_POINTS:
            p = _point(model, label)
            assert p.duration_mth_init() > 0, label
            assert frame_mismatches(_point(sec_model, label).result_cf(), p.result_cf(),
                                    rtol=0, atol=0) == [], label
            del p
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
# the first point that reads the table.  The model point table reads the fund, return and
# crediting tables as it joins its keys to them, so a fault in any of the three is refused
# as the table is read.  The lines are the shipped files': mort_table.csv holds M at ages
# 15 to 120 on lines 2 to 107, then F on lines 108 to 213, so age a of M is on line a - 13
# and of F on line a + 93; lapse_table.csv the policy years from 1 to 8 on lines 2 to 9;
# fund_table.csv the sets bond50_eq50, bond70_eq30 and bond80_eq20, funds 1 and 2 of each,
# on lines 2 to 7; charge_table.csv its eighteen lines, acq_charge on line 2 to
# expense_maint on line 19; risk_prem_table.csv the bands from 15, 30, 40, 50, 60 and 70 on
# lines 2 to 7; return_scenario.csv the paths base, low and high, funds 1 and 2 of each, on
# lines 2 to 7; and crediting_table.csv decl_2026's bands from 0, 5 and 10 years on lines 2
# to 4, then min_guar's on lines 5 to 7.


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


def _keys(**values):
    return lambda t: np.logical_and.reduce([t[c] == v for c, v in values.items()])


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


def _rate(column, line):
    return f"{MORT}: {column} must be a number from 0 to 1; it is not on line [{line}]"


AGES = (f"{MORT}: the ages of each sex must run from 15 to 120, the table's first and "
        f"last, one row an age, none below 0; ")
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "
LAPSE_KEYS = (f"{LAPSE}: dur_from must rise down the file from 1 or less, each band above "
              f"the one before; it does not ")
CHARGE_LINES = f"{CHARGE}: each charge line a formula reads must be on one line; "
SHARE = f"{CHARGE}: value must be a number from 0 to 1 on a rate's line; it is not on line "
AMOUNT = (f"{CHARGE}: value must be a number, 0 or more, on the surrender charge's and the "
          f"two expenses' lines; it is not on line ")
CREDIT_KEYS = f"{CREDIT}: each basis's dur_from must rise down the file from 0; "


def _whole_key(file, column, line, least=0):
    return (f"{file}: {column} must be a whole number, {least} or more; it is not on line "
            f"[{line}]")


def _big_key(file, column, line):
    return f"{file}: {column} must be below 2**53 in size; it is not on line [{line}]"


# The edges of the two ranges a table's values are held to as a sum, each the last float
# a reader accepts, the next refused, each read back by pandas' default parser: the 50/50
# set's second allocation whose sum with the first, 0.5, is within the 1e-9 Data.fund_sets
# allows of 1, 1.0000000009999999; and the acquisition charge beside the shipped
# maintenance charge, 0.035, and other charge, 0, that leaves the three summing, in
# Projection.loading_rate's order, to 0.9999999999999999, the last below 1 (0.965 sums to
# 1, refused).
ALLOC_EDGE, LOAD_EDGE = 0.5000000009999999, 0.9649999999999999

# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every table is read by every point, each Data cell checking its whole table.  A
# value no point reads is refused too: the female rate at 41, which no female point
# reaches, the floor-only basis' rates on the anchor, which reads the other, and the low
# path's on a point on the base path.  Each key read as a whole number is refused at a half
# (KRLIB-SEC-PLAN.md §4, *Decided at the review of M1*), and each range one float past its
# edge, or at it where the edge is outside it, a return or a rate of -100% (§4, *Settled
# by Medical's E step*), the edge read in TABLE_EDGES.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _mort("M", 50)),
     "mort_age_first", _rate("mort_rate", 37), 1),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 45)),
     "mort_age_first", _rate("mort_rate", 32), 1),
    ("an infinite mortality rate", MORT, _written("mort_rate", math.inf, _mort("F", 80)),
     "mort_age_first", _rate("mort_rate", 173), 1),
    ("a mortality rate one float below 0", MORT,
     _written("mort_rate", _BELOW_ZERO, _mort("F", 41)), "mort_age_first",
     _rate("mort_rate", 134), 1),
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", math.nextafter(1.0, 2.0), _mort("M", 120)),
     "mort_age_first", _rate("mort_rate", 107), 1),
    ("a blank annuity mortality rate", MORT,
     _written("ann_mort_rate", float("nan"), _mort("M", 60)), "mort_age_first",
     _rate("ann_mort_rate", 47), 1),
    ("an annuity mortality rate one float past 1", MORT,
     _written("ann_mort_rate", _PAST_ONE, _mort("F", 100)), "mort_age_first",
     _rate("ann_mort_rate", 193), 1),
    ("an age at a half", MORT, _written("age", 60.5, _mort("M", 60)), "mort_age_first",
     f"{MORT}: age must be a whole number; it is not on line [47]", 1),
    ("a text age", MORT, _written("age", "x40", _mort("F", 40)), "mort_age_first",
     f"{MORT}: age must be a whole number; it is not on line [133]", 1),
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _mort("M", 70)), "mort_age_first",
     f"{MORT}: age must be below 2**53 in size; it is not on line [57]", 1),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 60)), "mort_age_first",
     f"{MORT}: sex must be M or F; it is not on line [153]", 1),
    ("an age missing", MORT, _dropped(_mort("M", 75)), "mort_age_first",
     AGES + "no line holds sex M, age 75", 1),
    ("an age twice", MORT, _repeated(_mort("F", 90)), "mort_age_first",
     AGES + "sex F, age 90 repeats on lines [183, 214]", 1),
    ("an age below 0", MORT, _written("age", -1, _mort("M", 15)), "mort_age_first",
     AGES + "age -1, below 0, is on lines [2]; no line holds sex M, age 15", 1),
    ("a policy year at a half", LAPSE, _written("dur_from", 3.5, _key_is("dur_from", 3)),
     "lapse_rates", _whole_key(LAPSE, "dur_from", 4), 1),
    ("a negative policy year", LAPSE, _written("dur_from", -1, _key_is("dur_from", 1)),
     "lapse_rates", _whole_key(LAPSE, "dur_from", 2), 1),
    ("a text policy year", LAPSE, _written("dur_from", "x4", _key_is("dur_from", 4)),
     "lapse_rates", _whole_key(LAPSE, "dur_from", 5), 1),
    ("a policy year of 2**53", LAPSE,
     _written("dur_from", 2.0 ** 53, _key_is("dur_from", 8)), "lapse_rates",
     _big_key(LAPSE, "dur_from", 9), 1),
    ("a policy year out of order", LAPSE, _written("dur_from", 3, _key_is("dur_from", 4)),
     "lapse_rates", LAPSE_KEYS + "on line [5]", 1),
    ("the first policy year missing", LAPSE, _dropped(_key_is("dur_from", 1)),
     "lapse_rates", LAPSE_KEYS + "on line 2, the first", 1),
    ("a lapse rate one float past 1", LAPSE,
     _written("lapse_rate", _PAST_ONE, _key_is("dur_from", 2)), "lapse_rates",
     LAPSE_RATE + "[3]", 1),
    ("a blank lapse rate", LAPSE,
     _written("lapse_rate", float("nan"), _key_is("dur_from", 5)), "lapse_rates",
     LAPSE_RATE + "[6]", 1),
    ("a lapse rate one float below 0", LAPSE,
     _written("lapse_rate", _BELOW_ZERO, _key_is("dur_from", 8)), "lapse_rates",
     LAPSE_RATE + "[9]", 1),
    ("a fund_id at a half", FUND,
     _written("fund_id", 1.5, _keys(fund_set="bond50_eq50", fund_id=1)), "fund_sets",
     _whole_key(FUND, "fund_id", 2, 1), 1),
    ("a fund_id of 0", FUND,
     _written("fund_id", 0, _keys(fund_set="bond50_eq50", fund_id=2)), "fund_sets",
     _whole_key(FUND, "fund_id", 3, 1), 1),
    ("a fund_id of 2**53", FUND,
     _written("fund_id", 2.0 ** 53, _keys(fund_set="bond70_eq30", fund_id=1)), "fund_sets",
     _big_key(FUND, "fund_id", 4), 1),
    ("a fund twice in a set", FUND, _repeated(_keys(fund_set="bond70_eq30", fund_id=2)),
     "fund_sets", f"{FUND}: each (fund_set, fund_id) pair must be on one line; a pair "
     f"repeats on lines [5, 8]", 1),
    ("an unknown asset class", FUND,
     _written("asset_class", "cash", _keys(fund_set="bond50_eq50", fund_id=2)), "fund_sets",
     f"{FUND}: asset_class must be bond or equity; it is not on line [3]", 1),
    ("a set without a bond fund", FUND,
     _written("asset_class", "equity", _keys(fund_set="bond70_eq30", fund_id=1)),
     "fund_sets",
     f"{FUND}: each fund set must hold a bond fund; ['bond70_eq30'] do not", 1),
    ("an allocation one float past 1", FUND,
     _written("alloc", _PAST_ONE, _keys(fund_set="bond80_eq20", fund_id=1)), "fund_sets",
     f"{FUND}: alloc must be a number from 0 to 1; it is not on line [6]", 1),
    ("an allocation one float below 0", FUND,
     _written("alloc", _BELOW_ZERO, _keys(fund_set="bond70_eq30", fund_id=2)), "fund_sets",
     f"{FUND}: alloc must be a number from 0 to 1; it is not on line [5]", 1),
    ("a blank fee", FUND,
     _written("mgmt_fee", float("nan"), _keys(fund_set="bond80_eq20", fund_id=2)),
     "fund_sets", f"{FUND}: mgmt_fee must be a number from 0 to 1; it is not on line [7]",
     1),
    ("allocations short of 1", FUND,
     _written("alloc", 0.4, _keys(fund_set="bond50_eq50", fund_id=2)), "fund_sets",
     f"{FUND}: each fund set's allocations must sum to 1; ['bond50_eq50'] do not", 1),
    ("allocations one float past the sum's tolerance", FUND,
     _written("alloc", math.nextafter(ALLOC_EDGE, 1.0),
              _keys(fund_set="bond50_eq50", fund_id=2)), "fund_sets",
     f"{FUND}: each fund set's allocations must sum to 1; ['bond50_eq50'] do not", 1),
    ("a charge line missing", CHARGE, _dropped(_key_is("line", "gmdb_charge")),
     "charge_rates", CHARGE_LINES + "gmdb_charge is on 0 lines", 1),
    ("a charge line twice", CHARGE, _repeated(_key_is("line", "surr_charge_cap")),
     "charge_rates", CHARGE_LINES + "surr_charge_cap is on 2 lines, [10, 20]", 1),
    ("an acquisition charge one float past 1", CHARGE,
     _written("value", _PAST_ONE, _key_is("line", "acq_charge")), "charge_rates",
     SHARE + "[2]", 1),
    ("a blank GMAB charge", CHARGE,
     _written("value", float("nan"), _key_is("line", "gmab_charge_asset")), "charge_rates",
     SHARE + "[7]", 1),
    ("a commission one float below 0", CHARGE,
     _written("value", _BELOW_ZERO, _key_is("line", "comm_yr3")), "charge_rates",
     SHARE + "[15]", 1),
    ("a text fund cost", CHARGE, _written("value", "0.3%", _key_is("line", "fund_expense")),
     "charge_rates", SHARE + "[12]", 1),
    ("a surrender charge one float below 0", CHARGE,
     _written("value", _BELOW_ZERO, _key_is("line", "surr_charge")), "charge_rates",
     AMOUNT + "[9]", 1),
    ("an infinite expense", CHARGE,
     _written("value", math.inf, _key_is("line", "expense_maint")), "charge_rates",
     AMOUNT + "[19]", 1),
    # The deductions from the premium taking all of it leave the 특별계정 nothing.
    ("charges leaving no premium for the fund", CHARGE,
     _then(_written("value", 0.6, _key_is("line", "acq_charge")),
           _written("value", 0.4, _key_is("line", "maint_charge_in"))), "charge_rates",
     f"{CHARGE}: acq_charge, maint_charge_in and other_charge must sum below 1, leaving "
     f"some of the premium for the teukbyeol gyejeong; they do not on lines [2, 3, 5]", 1),
    ("a band start at a half", RISK, _written("age_from", 30.5, _key_is("age_from", 30)),
     "risk_prem_rates", _whole_key(RISK, "age_from", 3), 1),
    ("a negative band start", RISK, _written("age_from", -1, _key_is("age_from", 15)),
     "risk_prem_rates", _whole_key(RISK, "age_from", 2), 1),
    ("a band start of 2**53", RISK,
     _written("age_from", 2.0 ** 53, _key_is("age_from", 70)), "risk_prem_rates",
     _big_key(RISK, "age_from", 7), 1),
    ("a band out of order", RISK, _written("age_from", 40, _key_is("age_from", 50)),
     "risk_prem_rates", f"{RISK}: age_from must rise down the file, each band above the "
     f"one before; it does not on line [5]", 1),
    ("a risk rate one float past 1", RISK,
     _written("rate", _PAST_ONE, _key_is("age_from", 40)), "risk_prem_rates",
     f"{RISK}: rate must be a number from 0 to 1; it is not on line [4]", 1),
    ("a blank risk rate", RISK, _written("rate", float("nan"), _key_is("age_from", 60)),
     "risk_prem_rates", f"{RISK}: rate must be a number from 0 to 1; it is not on line [6]",
     1),
    ("a return's fund_id at a half", RETURN,
     _written("fund_id", 1.5, _keys(scenario_id="base", fund_id=1)), "return_rates",
     _whole_key(RETURN, "fund_id", 2, 1), 1),
    ("a return's fund_id of 0", RETURN,
     _written("fund_id", 0, _keys(scenario_id="low", fund_id=1)), "return_rates",
     _whole_key(RETURN, "fund_id", 4, 1), 1),
    ("a return twice", RETURN, _repeated(_keys(scenario_id="low", fund_id=1)),
     "return_rates", f"{RETURN}: each (scenario_id, fund_id) pair must be on one line; a "
     f"pair repeats on lines [4, 8]", 1),
    ("a return of -100%", RETURN,
     _written("gross_return", -1.0, _keys(scenario_id="high", fund_id=1)), "return_rates",
     f"{RETURN}: gross_return must be a number above -1; it is not on line [6]", 1),
    ("a blank return", RETURN,
     _written("gross_return", float("nan"), _keys(scenario_id="base", fund_id=2)),
     "return_rates",
     f"{RETURN}: gross_return must be a number above -1; it is not on line [3]", 1),
    ("an infinite return", RETURN,
     _written("gross_return", math.inf, _keys(scenario_id="high", fund_id=2)),
     "return_rates",
     f"{RETURN}: gross_return must be a number above -1; it is not on line [7]", 1),
    ("a blank basis", CREDIT,
     _written("basis", float("nan"), _keys(basis="decl_2026", dur_from=5)),
     "crediting_rates", f"{CREDIT}: basis must be text; it is not on line [3]", 1),
    ("a band start of years at a half", CREDIT,
     _written("dur_from", 5.5, _keys(basis="decl_2026", dur_from=5)), "crediting_rates",
     _whole_key(CREDIT, "dur_from", 3), 1),
    ("a negative band start of years", CREDIT,
     _written("dur_from", -1, _keys(basis="decl_2026", dur_from=0)), "crediting_rates",
     _whole_key(CREDIT, "dur_from", 2), 1),
    ("a band start of 2**53 years", CREDIT,
     _written("dur_from", 2.0 ** 53, _keys(basis="decl_2026", dur_from=10)),
     "crediting_rates", _big_key(CREDIT, "dur_from", 4), 1),
    ("a basis not from 0", CREDIT, _dropped(_keys(basis="decl_2026", dur_from=0)),
     "crediting_rates", CREDIT_KEYS + "basis decl_2026 starts at 5 on line 2", 1),
    ("a basis's bands out of order", CREDIT,
     _written("dur_from", 5, _keys(basis="min_guar", dur_from=10)), "crediting_rates",
     CREDIT_KEYS + "basis min_guar's band on line 7 is not above the one before", 1),
    ("a declared rate of -1", CREDIT,
     _written("decl_rate", -1.0, _keys(basis="min_guar", dur_from=0)), "crediting_rates",
     f"{CREDIT}: decl_rate must be a number above -1; it is not on line [5]", 1),
    ("a floor of -1", CREDIT,
     _written("min_guar_rate", -1.0, _keys(basis="decl_2026", dur_from=0)),
     "crediting_rates",
     f"{CREDIT}: min_guar_rate must be a number above -1; it is not on line [2]", 1),
    ("a blank floor", CREDIT,
     _written("min_guar_rate", float("nan"), _keys(basis="min_guar", dur_from=10)),
     "crediting_rates",
     f"{CREDIT}: min_guar_rate must be a number above -1; it is not on line [7]", 1),
]


# The default run reads each table with a fault of each kind its cell refuses, a key not
# whole, past 2**53, repeated, missing or out of order, a code or a line unknown, and a
# value out of its range, one float past its edge where it has one, a set's allocations
# summing one float past their tolerance among them, at one case each (KR6), and the full
# grid every case of UNREADABLE.
UNREADABLE_CORE = frozenset({
    "a blank mortality rate", "a mortality rate one float below 0", "an age at a half",
    "an age of 2**53", "an unknown sex", "an age missing", "an age twice",
    "an age below 0", "a policy year at a half", "a policy year of 2**53",
    "a policy year out of order", "the first policy year missing",
    "a lapse rate one float past 1", "a fund_id at a half", "a fund_id of 2**53",
    "a fund twice in a set", "an unknown asset class", "a set without a bond fund",
    "an allocation one float past 1", "allocations short of 1",
    "allocations one float past the sum's tolerance", "a charge line missing",
    "a charge line twice", "an acquisition charge one float past 1",
    "a surrender charge one float below 0", "charges leaving no premium for the fund",
    "a band start at a half", "a band start of 2**53", "a band out of order",
    "a risk rate one float past 1",
    "a return's fund_id at a half", "a return twice", "a return of -100%", "a blank basis",
    "a band start of years at a half", "a band start of 2**53 years", "a basis not from 0",
    "a basis's bands out of order", "a declared rate of -1"})
assert UNREADABLE_CORE <= {c[0] for c in UNREADABLE}


@pytest.mark.parametrize(
    "case, file, edit, cell, message, point",
    [pytest.param(*c, id=c[0], marks=() if c[0] in UNREADABLE_CORE else FULL_ONLY)
     for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file,
                                                                  edit, cell, message,
                                                                  point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``VA_KR_S`` reads a blank rate as NaN, which every flow carries; a mortality or lapse
    rate past 1 as a complex monthly rate, every check passing; a return of -100% or below
    as a fund that grows through nothing; allocations that do not sum to 1 as money made or
    lost at each premium; and a key that is not whole, gapped or repeated as a ``KeyError``
    only where a projection reaches it, or as a wrong row (KRLIB-SEC-PLAN.md §6.9, *S's own
    defects met*).  Here the cell the projection asks first refuses each, naming the file,
    the column and its lines (:data:`UNREADABLE`), and so does a projection of a point that
    reads the table: for the fund, return and crediting tables, which the model point table
    reads as it joins its keys to them, as the point's key is read.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(lambda: _point(model, point).result_cf(), message)
    finally:
        _release_all(model)
        model.close()


# A table's value at either edge of its range, as (case, the file, its edit, the Data cell
# that reads it, the point that projects on it): each refused one float past the edge
# (:data:`UNREADABLE`).  The male rate at 60 is read by point 1, the anchor, from policy
# month 240, and the female rate at 70 by point 10, female 70, from its issue; the lapse
# rate of 1 in the first policy year by the anchor; a fund's allocation of 1 by the 80/20
# set's points made 100/0; and the GMAB premium charge of 0 and a fund cost of 1 on the
# anchor.  And the ranges open at -1 one float inside it: the high path's 주식형 return,
# read by point 5, whose 채권형 then holds the floor; the floor-only basis's declared rate
# at year 0, beside the 1% floor point 10's annuity is credited; and the representative
# basis's floor at year 0, beside the 2.5% declared rate the anchor is credited.  And the
# sums' edges (ALLOC_EDGE, LOAD_EDGE), on the anchor: its set's allocations within 1e-9 of
# 1, and the three charges taken from its premium one float below 1, the 특별계정 receiving
# 1e-16 of the premium while they run.
TABLE_EDGES = [
    ("a mortality rate of 0", MORT, _written("mort_rate", 0.0, _mort("M", 60)),
     "mort_age_first", 1),
    ("a mortality rate of 1", MORT, _written("mort_rate", 1.0, _mort("F", 70)),
     "mort_age_first", 10),
    ("an annuity mortality rate of 1", MORT, _written("ann_mort_rate", 1.0, _mort("M", 90)),
     "mort_age_first", 1),
    ("a lapse rate of 1", LAPSE, _written("lapse_rate", 1.0, _key_is("dur_from", 1)),
     "lapse_rates", 1),
    ("an allocation of 1", FUND,
     _then(_written("alloc", 1.0, _keys(fund_set="bond80_eq20", fund_id=1)),
           _written("alloc", 0.0, _keys(fund_set="bond80_eq20", fund_id=2))), "fund_sets",
     6),
    ("a GMAB premium charge of 0", CHARGE,
     _written("value", 0.0, _key_is("line", "gmab_charge_prem")), "charge_rates", 1),
    ("a fund cost of 1", CHARGE, _written("value", 1.0, _key_is("line", "fund_expense")),
     "charge_rates", 1),
    ("a return one float above -100%", RETURN,
     _written("gross_return", math.nextafter(-1.0, 0.0), _keys(scenario_id="high",
                                                                fund_id=2)),
     "return_rates", 5),
    ("a declared rate one float above -100%", CREDIT,
     _written("decl_rate", math.nextafter(-1.0, 0.0), _keys(basis="min_guar", dur_from=0)),
     "crediting_rates", 10),
    ("a floor one float above -100%", CREDIT,
     _written("min_guar_rate", math.nextafter(-1.0, 0.0),
              _keys(basis="decl_2026", dur_from=0)), "crediting_rates", 1),
    ("allocations at the sum's tolerance", FUND,
     _written("alloc", ALLOC_EDGE, _keys(fund_set="bond50_eq50", fund_id=2)), "fund_sets",
     1),
    ("charges taken from the premium one float below 1", CHARGE,
     _written("value", LOAD_EDGE, _key_is("line", "acq_charge")), "charge_rates", 1),
]


# The default run reads six edges, a probability at 0 and at 1, a set wholly in one fund,
# a return and a crediting rate one float above -100% and a set's allocations at the sum's
# tolerance, and the full grid every case of TABLE_EDGES.
TABLE_EDGES_CORE = frozenset({"a mortality rate of 0", "a lapse rate of 1",
                              "an allocation of 1", "a return one float above -100%",
                              "a floor one float above -100%",
                              "allocations at the sum's tolerance"})
assert TABLE_EDGES_CORE <= {c[0] for c in TABLE_EDGES}


@pytest.mark.parametrize(
    "case, file, edit, cell, point",
    [pytest.param(*c, id=c[0], marks=() if c[0] in TABLE_EDGES_CORE else FULL_ONLY)
     for c in TABLE_EDGES])
def test_a_table_rate_at_the_edge_of_its_range_is_read(tmp_path, case, file, edit, cell,
                                                       point):
    """A rate at the edge of its range is read, and a point projects on it (§4, *Settled by
    Medical's E step*).

    Each range :data:`UNREADABLE` refuses one float past its edge is held at the edge too:
    the cell that checks the table reads a copy of it holding the edge's rate, and the
    point of :data:`TABLE_EDGES` that reads that row projects on it, every number finite
    and every check closing but ``check_bond_floor``, which a set wholly in the 채권형
    passes too.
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


def test_a_read_beyond_a_table_is_refused_naming_its_point(tmp_path):
    """A read past the mortality table's ages or below the 위험보험료's first band is
    refused by the cell that reads it, naming the point; and so is a crediting band the
    table lacks, which only a call the model never makes reaches.

    ``VA_KR_S``'s lookups raise ``KeyError`` beyond the mortality table and ``IndexError``
    below the 위험보험료's first band, naming nothing.  Here each raises ``ValueError``
    naming the point: the mortality table cut to ages 36 to 118 leaves point 8, issued at
    35, without its first rate, and the anchor without its rate at 119, in its frame's last
    year; and the 위험보험료's bands from 40 leave point 8 without one at 35.  The crediting
    table's bands start at 0 on every basis, which ``Data`` holds, and the model reads the
    rate of the year 0 alone, at the 연금개시, so no projection reads past them: a call at
    year -1 is refused, naming the point and the year, the basis as the point's own.
    """
    cut = {MORT: _dropped(lambda t: (t["age"] > 118) | (t["age"] < 36))}
    model = _read_edited(tmp_path / "cut", lambda t: t, edits=cut)
    try:
        _refused(_point(model, 8).result_cf,
                 "point_id 8: mort_table.csv has no rate at attained age 35")
        _refused(_point(model, 1).result_cf,
                 "point_id 1: mort_table.csv has no rate at attained age 119")
    finally:
        _release_all(model)
        model.close()
    banded = {RISK: _dropped(lambda t: t["age_from"] < 40)}
    model = _read_edited(tmp_path / "bands", lambda t: t, edits=banded)
    try:
        _refused(_point(model, 8).result_cf,
                 "point_id 8: risk_prem_table.csv has no band at attained age 35")
        assert len(_point(model, 1).result_cf()) == 960
    finally:
        _release_all(model)
        model.close()
    model = mx.read_model(model_path(SEC), name=_name("year"))
    try:
        cells = _point(model, 10).cells
        for cell in ("decl_rate", "min_guar_rate"):
            _refused_exactly(lambda: cells[cell](-1),
                             "point_id 10: crediting_table.csv has no band for its "
                             "crediting_basis at year -1")
    finally:
        _release_all(model)
        model.close()


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_va_kr_s_reads_it(sec_model, tmp_path, grid):
    """A key written ``60.0`` is the key 60, in every table and in every extent.

    ``VA_KR_S``'s lookups match a float key to the int the projection asks, so a table
    written by a tool that writes every number with a decimal point reads the same.  The
    mortality table's ages, the lapse table's policy years, the 위험보험료's and the
    crediting table's band starts, the fund and return tables' fund ids, and the model point
    table's ``duration_mth``, ``age_at_entry``, ``annuity_age``, ``pay_term``,
    ``wd_start_year`` and ``gmab`` are written as floats, and every committed point
    projects what the committed tables project, exactly, in each of its four reports:
    :data:`KEYED_POINTS` by default, and the others with the full grid.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    edits = {MORT: as_float("age"), LAPSE: as_float("dur_from"),
             RISK: as_float("age_from"), CREDIT: as_float("dur_from"),
             FUND: as_float("fund_id"), RETURN: as_float("fund_id")}
    model = _read_edited(tmp_path, as_float("duration_mth", "age_at_entry", "annuity_age",
                                            "pay_term", "wd_start_year", "gmab"),
                         edits=edits)
    try:
        for point_id in _committed().index:
            if not _on_grid(grid, point_id, KEYED_POINTS):
                continue
            for report in REPORTS:
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# A NaN that reaches a floor or a cap, and the checks' NaN


def _nan_value():
    """NaN: the formula a test puts in place of a cell of no argument, read in the Space's
    namespace."""
    return float("nan")


def _nan_of_t(t):
    """NaN in every month, in place of a cell of ``t``."""
    return float("nan")


def _nan_of_j(j):
    """NaN for every fund, in place of a cell of ``j``."""
    return float("nan")


def _nan_of_k(k):
    """NaN at every year, in place of a cell of ``k``."""
    return float("nan")


# The edit that puts S point 9's 중도인출 inside the ten-year cumulative limit, from its
# third anniversary, on its twin.
WITHDRAWING_EARLY = _set("wd_start_year", [9], 3)

# A NaN sent to each floor and cap, as (the bound, the cell whose formula is replaced by
# one that returns NaN, the formula, the S point whose twin reads it, the table's edit or
# None, and the calls that must give the float NaN).  No input the frame accepts makes any
# of them NaN, Data and proj_len() refusing a NaN in every table and Reference, so the
# formula is replaced (KRLIB-SEC-PLAN.md §4, *Settled by Immediate's E step*): the 보험료총액,
# against which the 추가납입 is capped; each fund's growth, which reaches the account and
# with it the 월공제액's cap at the account, the 중도인출's four limits and its floor, the
# de-risking's floor, the surrender value's floor of 0, the surrender charge kept from the
# account, the death benefit's max and the GMAB's floor; the gross premiums paid, the
# cumulative limit's base; the surrender charge's statutory cap; the declared rate and the
# floor, against each other; the strike, against the account in the death benefit; the
# GMAB's base; and the 채권형 floor, in the check's residual.  A bound written first, or a
# comparison that skipped the NaN, would turn each NaN into the bound: a blank account read
# as a 월공제액 of 0, a blank rate as the floor, a blank strike as no guarantee.
NAN_BOUNDS = [
    ("the 추가납입's cap, min(r P, room)", "prem_total_pp", _nan_value, 8, None,
     [("addl_prem_pp_pm", (0,)), ("addl_prem_pp", (0,))]),
    ("the account's floors and caps", "fund_growth", _nan_of_j, 1, None,
     [("mth_deduct_pp", (1,)), ("cv_pp", (1,)), ("db_pp", (1,)), ("gmdb_claim_pp", (1,)),
      ("surr_charges", (1,)), ("claims", (1, "LAPSE")), ("derisk_amount_pp", (204,)),
      ("gmab_claim_pp", ())]),
    ("the 중도인출's limits and its floor", "fund_growth", _nan_of_j, 9, None,
     [("wd_pp", (132,)), ("withdrawals", (132,))]),
    ("the 중도인출's cumulative limit", "prem_paid_gross_pp", _nan_of_t, 9,
     WITHDRAWING_EARLY, [("wd_pp", (36,))]),
    ("the surrender charge's cap, min(C, cap)", "surr_chg_cap_pp", _nan_value, 1, None,
     [("surr_chg_pp", (0,)), ("cv_pp", (0,)), ("surr_charges", (0,)),
      ("check_surr_chg_cap_resid", (0,))]),
    ("the crediting rate's, max(decl_rate, floor)", "decl_rate", _nan_of_k, 1, None,
     [("credit_rate", (0,)), ("annuity_int_rate", ()), ("annuity_ann_pp", ())]),
    ("the crediting rate's floor", "min_guar_rate", _nan_of_k, 10, None,
     [("credit_rate", (0,)), ("annuity_ann_pp", ())]),
    ("the death benefit's, max(av, strike)", "prem_paid_pp", _nan_of_t, 1, None,
     [("db_pp", (0,)), ("gmdb_claim_pp", (0,)), ("claims", (0, "DEATH"))]),
    ("the GMAB's floor, max(0, base - av)", "gmab_base_pp", _nan_value, 1, None,
     [("gmab_claim_pp", ()), ("annuity_fund_pp", ()), ("gmab_claims", (240,))]),
    ("the 채권형 floor's residual, min(0, weight - floor)", "bond_floor", _nan_value, 1, None,
     [("check_bond_floor_resid", (0,))]),
]


@pytest.mark.parametrize("bound, cell, formula, s_point, edit, calls", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_floor_or_a_cap_stays_nan(tmp_path, bound, cell, formula,
                                                       s_point, edit, calls):
    """A NaN that reaches a floor or a cap stays NaN, and is not read as the bound.

    ``max`` keeps its first argument unless a later one compares greater, and ``min``
    unless a later one compares less, in modelx and compiled alike, and no comparison with
    NaN holds, so each would keep or drop a NaN by the order of its operands.
    ``VA_KR_S``'s floors and caps are written ``max(0.0, v)`` and ``min(raw, cap)``, the
    bound first, so this model writes each to keep a NaN of either operand, ``v if v != v
    else max(0.0, v)``, and otherwise ``VA_KR_S``'s own (KRLIB-SEC-PLAN.md §4, *Settled by
    Immediate's E step*).  The cell that feeds each has its formula replaced by NaN on a
    model read for the test (:data:`NAN_BOUNDS`), and every call must give the float NaN.
    """
    model = (_read_edited(tmp_path, edit) if edit is not None
             else mx.read_model(model_path(SEC), name=_name("nan")))
    try:
        model.Projection.cells[cell].formula = formula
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


# Each check, its residual over the frame, t = 0 to proj_len() - 1.
CHECKS = tuple((check, f"{check}_resid") for check in CHECK_CELLS)


def _nan_at_the_first_month(t):
    """A residual NaN at ``t = 0``, the first month of a check's range, and 0 at every
    other: one of the formulas a test puts in place of a residual's, each read in the
    Space's namespace."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_frame_s_last_month(t):
    """A residual NaN in the frame's last month, ``proj_len() - 1``, and 0 elsewhere."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


def _nan_death_benefit_at_the_deferral_s_ends(t):
    """``db_pp``'s own formula, but NaN at the deferral's first month, ``t_entry()`` where
    the point is then in its deferral, and its last, the month before the 연금개시, the ends
    of the range ``in_deferral`` guards: a cell the GMDB floor's residual reads, in place of
    its own formula, read in the Space's namespace."""
    if in_deferral(t) and (t == t_entry()                            # noqa: F821
                           or duration_mth(t) == t_ann() - 1):       # noqa: F821
        return float("nan")
    if not in_deferral(t):                                           # noqa: F821
        return 0.0
    a = av_pp(t)                                                     # noqa: F821
    k = prem_paid_pp(t)                                              # noqa: F821
    return a if a != a else k if k != k else max(a, k)


def _nan_bond_weight_at_the_deferral_s_ends(t):
    """``bond_weight``'s own formula, but NaN at the deferral's first and last months."""
    if in_deferral(t) and (t == t_entry()                            # noqa: F821
                           or duration_mth(t) == t_ann() - 1):       # noqa: F821
        return float("nan")
    if not in_deferral(t) or av_pp(t) <= 0.0:                        # noqa: F821
        return 1.0
    total = 0.0
    c = 0.0
    for pos in range(fund_count()):                                  # noqa: F821
        j = fund_id(pos)                                             # noqa: F821
        if fund_is_bond(j):                                          # noqa: F821
            x = fund_pp(t, j)                                        # noqa: F821
            u = total + x
            if abs(total) >= abs(x):
                c = c + ((total - u) + x)
            else:
                c = c + ((x - u) + total)
            total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total / av_pp(t)                                          # noqa: F821


def _nan_surrender_charge_at_the_deferral_s_ends(t):
    """``surr_chg_pp``'s own formula, but NaN at the deferral's first and last months."""
    if in_deferral(t) and (t == t_entry()                            # noqa: F821
                           or duration_mth(t) == t_ann() - 1):       # noqa: F821
        return float("nan")
    if not in_deferral(t):                                           # noqa: F821
        return 0.0
    n = min(pay_term(), surr_chg_years)                              # noqa: F821
    k = yrs_completed(t)                                             # noqa: F821
    if k >= n:
        return 0.0
    c = data.surr_charge() * prem_ann_pp()                           # noqa: F821
    cap = surr_chg_cap_pp()                                          # noqa: F821
    level = c if c != c else cap if cap != cap else min(c, cap)
    return level * (n - k) / n


# The checks whose residual answers the months outside its range by a guard of its own,
# in_deferral(t), and is 0 in every month the deferral holds, as (check, the cell the test
# replaces, its own formula but NaN at the deferral's two ends): a guard shortened at
# either end would answer that month 0.0, which no comparison with S can see, the residual
# being 0 there to the bit in both models (M18's review, finding 10).  So a cell each
# residual reads is replaced instead, the residual's own formula, its guard among it, left
# as it is, as M16's review asked of Immediate's fund residual.
REPLACED_FOR = {
    "check_gmdb_floor": ("db_pp", _nan_death_benefit_at_the_deferral_s_ends),
    "check_bond_floor": ("bond_weight", _nan_bond_weight_at_the_deferral_s_ends),
    "check_surr_chg_cap": ("surr_chg_pp", _nan_surrender_charge_at_the_deferral_s_ends),
}


@pytest.mark.parametrize("grid", GRIDS)
@pytest.mark.parametrize("check, resid", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, grid):
    """Each check returns False where its residual is NaN at one month of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    A check is ``abs(resid) < tolerance`` or ``<=`` over the frame, which no NaN passes, as
    ``VA_KR_S``'s is; but no input the frame accepts gives a residual NaN, Data and
    ``proj_len()`` refusing a NaN in every table and Reference, so each residual's formula
    is replaced, on a model read for the test, by one that is NaN at one month and 0 at
    every other: the first of the frame, ``t = 0``, then its last, ``proj_len() - 1``.  On
    every committed point the residual is NaN at that month and at no other of the frame,
    and the check is the bool False each time, where with its own formula it is True.  A
    check that asked whether any residual was past its tolerance, ``not abs(r) > tol``,
    would pass NaN, and a loop that stopped a month short, or started one late, would pass
    the month it skips.  Every check reads its residual over the frame alone, the closing
    time ``t = proj_len()`` reading nothing (``check_pols_roll_fwd_resid`` reads the count
    carried into it).  And where a residual answers the months outside the deferral by a
    guard of its own and is 0 in every month inside it, the GMDB floor's, the 채권형
    floor's and the surrender cap's, a cell it reads is replaced too, by its own formula
    but NaN at the deferral's first and last months (:data:`REPLACED_FOR`), on every point
    whose frame holds a deferral: the residual must be NaN at those two months and at no
    other of the frame, every other month of the cell the shipped value bit for bit, and
    the check False, so that the residual's own formula, its guard among it, is what the
    check reads at either end of the deferral, and a guard a month short at either end
    fails here (M18's review, finding 10).  The default run takes :data:`CORE_POINTS`,
    and the full grid the other committed points.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    labels = model.Data.model_point_table().index
    try:
        for formula in (_nan_at_the_first_month, _nan_in_the_frame_s_last_month):
            model.Projection.cells[resid].formula = formula
            for key, label in zip(point_keys(model), labels):
                if not _on_grid(grid, label):
                    continue
                p, shipped = projection(model, key), projection(sec_model, key)
                months = list(range(p.proj_len()))
                month = months[0] if formula is _nan_at_the_first_month else months[-1]
                where = (key, formula.__name__, month)
                assert math.isnan(p.cells[resid](month)), where
                assert sum(math.isnan(p.cells[resid](t)) for t in months) == 1, where
                assert shipped.cells[check]() is True, where
                assert p.cells[check]() is False, where
                del p, shipped
                _release(model, key)
    finally:
        _release_all(model)
        model.close()
    if check not in REPLACED_FOR:
        return
    cell, formula = REPLACED_FOR[check]
    model = mx.read_model(model_path(SEC), name=_name("nan_cell"))
    deferring = 0
    try:
        model.Projection.cells[cell].formula = formula
        for key, label in zip(point_keys(model), labels):
            if not _on_grid(grid, label):
                continue
            p, shipped = projection(model, key), projection(sec_model, key)
            months = list(range(p.proj_len()))
            ends = [t for t in months if p.in_deferral(t)
                    and (t == p.t_entry() or p.duration_mth(t) == p.t_ann() - 1)]
            if ends:
                deferring += 1
                where = (key, cell, ends)
                assert ends[0] == p.t_entry() and len(ends) in (1, 2), where
                assert [t for t in months if math.isnan(p.cells[resid](t))] == ends, where
                assert all(p.cells[cell](t) == shipped.cells[cell](t)
                           for t in months if t not in ends), where
                assert shipped.cells[check]() is True, where
                assert p.cells[check]() is False, where
            del p, shipped
            _release(model, key)
        assert deferring > 0, (check, grid)
    finally:
        _release_all(model)
        model.close()


def _comment_above(name):
    """The comment right above this module's assignment of ``name``, its lines joined into
    one line."""
    lines = pathlib.Path(__file__).read_text(encoding="utf-8").splitlines()
    at = next(i for i, line in enumerate(lines) if line.startswith(f"{name} = "))
    block = []
    for line in reversed(lines[:at]):
        if not line.startswith("#"):
            break
        block.insert(0, line.lstrip("# "))
    return " ".join(block)


def _stub_residual_in_one_month(t):
    """A residual's formula, in place of its own: the Reference ``residual_stub`` in month
    ``stub_month``, another Reference, and 0 in every other, read in the Space's
    namespace."""
    return residual_stub if t == stub_month else 0.0                 # noqa: F821


def test_each_residual_floor_sits_ten_times_inside_its_checks_tolerance(sec_model):
    """Each residual's floor in a comparison is a tenth of its check's tolerance, at least
    ten times above the largest parting the comment states (KRLIB-SEC-PLAN.md §4, *Decided
    at the review of M15*, and its rule where a check's tolerance scales with a month's own
    amounts).

    A floor at or above a check's tolerance compares nothing the check's bool does not, so
    the floors are held here, read against what the comment on
    :data:`ABSOLUTE_RESIDUALS` derives them from (M18's review, finding 9).  The shipped
    tolerances are ``roll_fwd_tol`` 1e-10 and ``val_tol`` 1e-8.  The residuals held to an
    absolute tolerance part by at most 2.8e-17, the figure the comment states, which this
    reads from it: a tenth of ``roll_fwd_tol`` lies more than ten times above it, so
    :data:`ABSOLUTE_FLOOR` is that tenth, 1e-11, the figure the comment states, and a
    thousandth of ``val_tol``.  The money residuals part by at most the fractions of their
    floors the comment states, each read from it and a tenth or less, so that each floor
    is ten times or more above its partings; and each floor, :func:`_money_floor`, is a
    tenth of the tolerance its check holds the residual to in that month: on the anchor in
    force 84 months, in month 0, where each check's scale is above 1, each residual,
    replaced by a Reference in that month and 0 in every other
    (:func:`_stub_residual_in_one_month`), passes its check at 0.99 of ten times its floor
    and fails at 1.01 of it, so that a floor at another fraction of the tolerance, or a
    scale the check does not take, fails here.
    """
    proj = sec_model.Projection
    assert (proj.roll_fwd_tol, proj.val_tol) == (1e-10, 1e-08)
    comment = _comment_above("ABSOLUTE_RESIDUALS")
    stated = re.search(r"ABSOLUTE_FLOOR, ([\d.]+e-\d+), where they part by at most "
                       r"([\d.]+e-\d+)", comment)
    money = (re.search(r"they part by at most ([\d.]+e-\d+) of that floor", comment),
             re.search(r"the account's by ([\d.]+e-\d+) of theirs", comment))
    assert stated and all(money), comment
    parting = float(stated.group(2))
    assert float(stated.group(1)) == ABSOLUTE_FLOOR and parting == 2.8e-17, stated.groups()
    assert ABSOLUTE_FLOOR == pytest.approx(proj.roll_fwd_tol / 10.0, rel=1e-15)
    assert ABSOLUTE_FLOOR <= proj.val_tol / 10.0 and ABSOLUTE_FLOOR >= 10.0 * parting
    fractions = [float(found.group(1)) for found in money]
    assert all(0.0 < fraction <= 0.1 for fraction in fractions), fractions
    model = mx.read_model(model_path(SEC), name=_name("floors"))
    try:
        space = model.Projection
        key = _key(model, CORE_POINTS[0])
        space.stub_month, space.residual_stub = 0, 0.0
        found = []
        for name in sorted(MONEY_RESIDUALS):
            p = projection(model, key)
            assert p.in_deferral(0) and MONEY_SCALES[name](p, 0) > 1.0, name
            floor = _money_floor(p, name, 0)
            del p
            cells = space.cells[name]
            kept = cells.formula
            cells.formula = _stub_residual_in_one_month
            try:
                for factor, passes in ((0.99, True), (1.01, False)):
                    space.residual_stub = factor * 10.0 * floor
                    got = projection(model, key).cells[name[:-len("_resid")]]()
                    if got is not passes:
                        found.append(f"{name} at {factor} of ten times its floor "
                                     f"{floor!r}: its check is {got}")
            finally:
                cells.formula = kept
                space.residual_stub = 0.0
        assert not found, found
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The product's own facts on the committed model


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from the 계약일 (D3, D4).

    On a twin of S's new business the two coincide, and its contracts enter as new business
    at ``t = 0``.  The anchor in force 84 months is in policy year 8, at attained 보험나이
    47 at ``t = 0``, has 876 months of its frame left, 156 of them deferred, and is on the
    books from ``t = 0`` with no new business.  The anchor issued 13 months on has nothing
    on the books and nothing to do before ``t = 13``, and a frame of 973 months.  The anchor
    in its last month, at attained age 119, has a one-month frame, its survivors matured
    out of it, so that nothing is carried into ``t = 1``.  A timing, an instant or a kind
    the model does not know is refused rather than answered with another.
    """
    bef_nb = _code(sec_model.Projection, "BEF_NB")
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 959)] == [0, 1, 959]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len(), twin.t_ann()) == (960, 960, 240)
    old = _row(sec_model, "derived", 1, 84)
    assert (old.duration_mth(0), old.policy_year(0), old.age(0)) == (84, 8, 47)
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0)) == (876, 0, 0.0)
    assert old.is_active(875) and not old.is_active(876)
    assert old.in_deferral(155) and not old.in_deferral(156)
    assert old.pols_if_init() == old.policy_count() == old.pols_if(0) == old.pols_if_at(
        0, bef_nb)
    fut = _row(sec_model, "future", 1, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 973)
    assert not fut.is_active(12) and fut.is_active(13)
    assert not fut.in_deferral(12) and fut.in_deferral(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 1, 959)
    assert (last.proj_len(), last.age(0), last.policy_year(0)) == (1, 119, 80)
    assert last.pols_maturity(0) == last.pols_if(0) - last.pols_death(0) > 0.0
    assert last.pols_if_at(1, bef_nb) == 0.0 == last.pols_if(1)
    for cell, args in (("pols_if_at", (0, "BEF_NOTHING")),
                       ("fund_pp_at", (0, 1, "BEF_NOTHING")),
                       ("av_pp_at", (0, "BEF_NOTHING"))):
        _refused(lambda: old.cells[cell](*args), "invalid timing")
    for cell in ("claim_pp", "pols_decr"):
        _refused(lambda: old.cells[cell](0, "NOTHING"), "unknown kind")


def test_the_premiums_charges_and_acquisition_fall_on_the_policy_clock(sec_model):
    """The 기본보험료 and the 추가납입 to 납입완료, the commission in the first five policy
    years and the acquisition expense in the month of issue, on the contracts in force.

    On every committed point, ``premiums(t)`` is ``prem_pp(t) * pols_if(t)``, nonzero in
    the policy months before ``min(pay_months(), t_ann())`` alone; ``commissions(t)`` is
    nonzero in policy years 1 to 5 alone; and what ``expenses(t)`` holds beyond the
    maintenance expense on the contracts in force is the 300,000-won acquisition expense on
    the contracts issued, in the month of issue, ``t = -duration_mth``, and 0 in every
    other: the twins of S's new business bear it at ``t = 0``, the points issued later in
    their month of issue, and the points already in force never, though on the valuation
    clock their row 0 is ``t = 0``.  ``VA_KR_S`` charges it at ``t == 0`` on its count,
    which on a point issued at the valuation date is the count issued, so the twins agree
    with S.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        ts = range(p.proj_len())
        issue = -int(table.at[point_id, "duration_mth"])
        paying = min(p.pay_months(), p.t_ann())
        assert all((p.premiums(t) > 0.0) == (0 <= p.duration_mth(t) < paying)
                   for t in ts), point_id
        assert all(p.premiums(t) == p.prem_pp(t) * p.pols_if(t) for t in ts), point_id
        assert all((p.commissions(t) > 0.0) == (0 <= p.duration_mth(t) < 60)
                   for t in ts), point_id
        acq = [p.expenses(t) - p.charge_rate("expense_maint") * p.pols_if(t) for t in ts]
        assert acq == pytest.approx(
            [300000.0 * p.policy_count() if t == issue else 0.0 for t in ts],
            abs=1e-9), point_id


def test_the_contract_s_events_fall_on_the_policy_clock(sec_model):
    """The charge windows, the surrender charge's run-off, the de-risking, the 중도인출, the
    연금개시 and the 보증기간 fall on the policy clock, wherever the frame opens (R1a).

    ``VA_KR_S`` reads each at a ``t`` that is a policy month only on a point issued at
    ``t = 0``.  On the anchor in force 12 months, the GMAB premium charge runs to policy
    month 83, ``t = 71``, and stops; the surrender charge steps down a seventh in the last
    month of each policy year, as ``VA_KR_S`` counts whole years completed, ``(d + 1) //
    12``, and is nil from policy month 83, ``t = 71``.
    On the anchor in force 84 months, the 계약체결비용 runs to 119, ``t = 35``, the
    납입 후 계약관리비용 starts at 120, the de-risking falls at 204, ``t = 120``, the
    연금개시 at 240, ``t = 156``, where the account moves to the 일반계정 and the first
    instalment falls.  On the 중도인출 point in force 133 months, the second withdrawal falls
    at 144, ``t = 11``, and none in between.  And on the anchor in payment 300 months, the
    instalments are owed to the annuitised count to 348, ``t = 48``, inside the 보증기간,
    and to the survivors from 360, ``t = 60``.
    """
    annuity = _code(sec_model.Projection, "ANNUITY")
    young = _row(sec_model, "derived", 1, 12)
    assert young.gmab_charge_prem_pp(71) > 0.0 == young.gmab_charge_prem_pp(72)
    level = young.surr_chg_pp(0) * 7 / 6
    assert [young.surr_chg_pp(t) for t in (0, 10, 11, 70, 71)] == pytest.approx(
        [level * 6 / 7, level * 6 / 7, level * 5 / 7, level * 1 / 7, 0.0], rel=1e-15)
    old = _row(sec_model, "derived", 1, 84)
    assert old.acq_charge_pp(35) > 0.0 == old.acq_charge_pp(36)
    assert old.maint_charge_after_pp(35) == 0.0 < old.maint_charge_after_pp(36)
    assert [old.derisk_amount_pp(t) > 0.0 for t in (108, 120, 132)] == [False, True, False]
    assert old.av_pp(155) > 0.0 == old.av_pp(156)
    assert old.av_transfer(156) == old.av_pp(155) * old.pols_if(156) > 0.0
    assert old.claims(156, annuity) > 0.0 == old.claims(155, annuity)
    drawing = _row(sec_model, "derived", 9, 133)
    assert [t for t in range(60) if drawing.wd_pp(t) > 0.0] == [11, 23, 35, 47, 59]
    paid = _row(sec_model, "derived", 1, 300)
    assert paid.pols_annuity_oblig(48) == paid.pols_annuitised() > paid.pols_if(48)
    assert paid.pols_annuity_oblig(60) == paid.pols_if(60)
    assert paid.claims(48, annuity) == paid.annuity_net_pp() * paid.pols_annuitised()


HEADER = ("VA_KR_SEC - byeonaek yeongeum boheom (variable annuity), KRW, monthly grid, "
          "boheom nai, t = 0 the valuation date")
ANCHOR = ("M40 gibon boheomnyo 300,000 KRW per month, 10-nyeonnap, yeongeum gaesi nai 60, "
          "bojeunghyeong (GMAB on), fund set bond50_eq50, return path 'base', crediting "
          "basis decl_2026")
DRAWER = ("F45 gibon boheomnyo 400,000 KRW per month, 10-nyeonnap, yeongeum gaesi nai 62, "
          "bojeunghyeong (GMAB on), fund set bond50_eq50, return path 'base', crediting "
          "basis decl_2026, jungdo inchul 10% a year from policy year 12")
FRAME = ("proj_len = {} months from the valuation date (t = 0..{}); the frame ends at "
         "policy month {}; the yeongeum gaesi falls at policy month {}")


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    if d < p.t_ann():
        return (f"in force {d} months, before the yeongeum gaesi: policy year "
                f"{p.policy_year(0)}, boheom nai {p.age(0)}, {p.pols_if(0):.6f} contracts "
                f"in force")
    if d == p.t_ann():
        return (f"in force {d} months, at the yeongeum gaesi in month 0: boheom nai "
                f"{p.age(0)}, {p.pols_if(0):.6f} contracts in force")
    return (f"in payment since policy month {p.t_ann()}, in force {d} months: boheom nai "
            f"{p.age(0)}, {p.pols_if(0):.6f} annuitants alive of "
            f"{p.pols_annuitised():.6f} annuitised")


def _frame_line(p):
    """``run_sec.py``'s line on the frame of point ``p``."""
    return FRAME.format(p.proj_len(), p.proj_len() - 1, p.end_mth(), p.t_ann())


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path, grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made each
    shipped row, and an administration extract carries none of them.  Read without them,
    and with every label changed, every point projects what the committed table projects,
    in each of its four reports, to 1e-12: :data:`CORE_POINTS` by default and the others
    with the full grid.  ``run_sec.py``, run beside that extract, prints the point without
    saying where it came from.  On every shipped row in force ``source_mth`` equals
    ``duration_mth``, so a formula that read the one for the other would pass every test
    that leaves ``duration_mth`` as generated.  And a refusal names the extract's label.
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
            if not _on_grid(grid, label):
                continue
            mine, base = projection(model, key), projection(sec_model, base_key)
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (key, report)
            del mine, base
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    if grid == "full":
        return
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "VA-000001-M84"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 1, 84).pols_if(0)
    assert out.splitlines()[:3] == [
        HEADER,
        f"model point {label}: VA-000001-M84 - {ANCHOR}",
        f"at the valuation date: in force 84 months, before the yeongeum gaesi: policy "
        f"year 8, boheom nai 47, {count:.6f} contracts in force"]
    last = extract.index[extract["policy_id"] == "VA-000001-M959"][0]
    moved = _set("duration_mth", [last], 960)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved), name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 960 is at or past the end of the frame, "
                 f"policy month 960")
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
    named by ``{file}`` or by its own name, whatever the message says after it, as a fund's
    column names the points that need it; its edit, applied to the ``committed`` file, must
    take out that column and no other; and no column is held twice.
    """
    refused = []
    for case, edit, message in cases:
        found = re.fullmatch(r"(?:\{file\}|" + re.escape(file) + r") has no (\w+) column"
                             r"(?:, .*)?", message)
        if found is not None:
            gone = set(_columns(committed)) - set(_columns(edit(committed.copy())))
            assert gone == {found.group(1)}, (case, gone)
            refused.append(found.group(1))
    assert len(refused) == len(set(refused)), refused
    return refused


def _page_folder(tmp_path, drop):
    """A copy of the product directory whose table is the committed one without the
    columns ``drop`` names, ``run_sec.py`` beside the model; its SEC folder."""
    folder = _sec_inputs(tmp_path, _committed().drop(columns=drop))
    shutil.copy(model_path(SEC).parent / "run_sec.py", folder.parent / "run_sec.py")
    return folder


@pytest.mark.parametrize("grid", GRIDS)
def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path, grid):
    """``model-sec.md`` names each column of the model's own table that no cell or check
    reads, and no other, and says truly which of them ``run_sec.py``'s report reads.

    The columns ``Data`` accepts a table without are its committed columns less those the
    module's malformed cases hold it refused without, by name (:data:`MALFORMED`), each
    case's edit taking its column out of the committed file.  They are the columns the page
    names, in the file's order, and each count word of a list numbers the names after it
    there.  No formula of the model, the checks' among them, names one of them as a string
    constant, and ``run_sec.py`` names, of them, those the page says its report reads and
    no other, the page saying of each once whether the report reads it.  Read on the
    committed table without every column the page names, the model answers every ``Data``
    cell that takes no argument and projects its first point in force.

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
    model = mx.read_model(_page_folder(tmp_path / "unread", unread), name=_name("unread"))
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
        script = _page_folder(tmp_path / tag, drop).parent / "run_sec.py"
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
    romanized "byeonaek yeongeum boheom", the age basis "boheom nai", the accounts, the
    account value, the strike, the withdrawal and the annuity romanized, amounts in KRW, as
    ``run.py`` prints ``VA_KR_S``.  The numbers are the model's.  By default, the anchor,
    the runner's default, with its lines at the valuation date, each asserted whole, so
    that a longer number cannot pass for the one asserted, and its first twelve rows of
    cash flows and of the account.  On the full grid, point 24, the 중도인출 point in
    force 144 months, with each fund, the account, the strike re-based by its first
    withdrawal and the withdrawals to date carried, each apart from what a runner reading
    the premiums paid or no withdrawals would print (M17's review, finding 6); point 16,
    the anchor in payment 300 months, its annuity and the count that annuitised
    carried; and point 26, the anchor to be issued 13 months on: each with the lines that
    say where its row came from and where it stands, which only the committed table's
    generator columns can say; and the block: a line for each of the 27 points, in table
    order, its first twelve rows, which must be the committed points' frames summed row by
    row, as this test sums them, and those frames summed into projection years, each year's
    count that in force in its first month.  Nothing else runs the runner on the committed
    table; ``test_the_runner_sums_the_block_as_groupby_does`` holds the block's sum by
    default.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    if grid == "core":
        out = _run_sec(runner)
        anchor = _row(sec_model, "twin", 1, 0)
        assert out.splitlines()[:4] == [
            HEADER, f"model point 1: VA-000001 (S's VA-000001) - {ANCHOR}",
            "at the valuation date: issued at the valuation date, t = 0",
            _frame_line(anchor)]
        assert anchor.result_cf().head(12).round(2).to_string() in out
        assert anchor.result_av()[["av_pp_bef_deduct", "prem_to_av_pp", "mth_deduct_pp",
                                   "wd_pp", "av_pp", "prem_paid_pp"]].head(12).round(
            2).to_string() in out
        return
    _run_sec_points(sec_model, runner)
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


def _run_sec_points(sec_model, runner):
    """The runner's lines on points 24, 16 and 26, in force, in payment and to be issued
    (:func:`test_run_sec_prints_a_point_and_the_block`'s full grid)."""
    def carried(p):
        lines = ["carried into t = 0, per contract:"]
        for j in p.fund_ids():
            lines.append("  {:<26} {:>18,.2f} KRW".format(
                f"fund {j} ({'chaegwonhyeong' if p.fund_is_bond(j) else 'jusikhyeong'})",
                p.fund_pp_init(j)))
        return lines + [
            "  {:<26} {:>18,.2f} KRW".format("gyeyakja jeongnibaek", p.av_pp_init()),
            "  {:<26} {:>18,.2f} KRW (the strike of both guarantees)".format(
                "imi nabiphan boheomnyo", p.prem_paid_pp_init()),
            "  {:<26} {:>18,.2f} KRW".format("jungdo inchul to date", p.wd_cum_pp_init())]

    drawing, paid = _row(sec_model, "derived", 9, 144), _row(sec_model, "derived", 1, 300)
    issued = _row(sec_model, "future", 1, -13)
    assert drawing.prem_paid_pp_init() < drawing.prem_paid_gross_pp(0) - drawing.prem_pp(0)
    assert drawing.wd_cum_pp_init() > 0.0
    for point_id, lines in (
            ("24", [HEADER,
                    f"model point 24: VA-000009-M144 (S's VA-000009 at its month 144) - "
                    f"{DRAWER}",
                    f"at the valuation date: {_standing(drawing)}", _frame_line(drawing),
                    *carried(drawing)]),
            ("16", [HEADER,
                    f"model point 16: VA-000001-M300 (S's VA-000001 at its month 300) - "
                    f"{ANCHOR}",
                    f"at the valuation date: {_standing(paid)}", _frame_line(paid),
                    f"carried into t = 0: yeongeum yeonaek "
                    f"{paid.annuity_ann_pp_init():,.2f} KRW, struck at the yeongeum gaesi; "
                    f"{paid.pols_annuitised_init():.6f} contracts annuitised"]),
            ("26", [HEADER,
                    f"model point 26: VA-000001-F13 (S's VA-000001, issued 13 months on) - "
                    f"{ANCHOR}",
                    "at the valuation date: to be issued at t = 13, 13 months after the "
                    "valuation date", _frame_line(issued)])):
        assert _run_sec(runner, point_id).splitlines()[:len(lines)] == lines, point_id


# run_sec.py run as though it sat at /m/products/variable_annuity, in a products/ folder
# whose parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/variable_annuity/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (KRLIB-SEC-PLAN.md §6.1, *Record — M1*), so that the C step changed nothing in it.
    ``--cython`` builds with the ``build_sec_cy.py`` the library carries at its root,
    beside ``products/``, so that lifelib and every ``lifelib.create()`` copy of the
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
    outside the parentheses of the column, ``fund_pp_init`` of ``fund_pp_init(j)``.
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


# What only VA_KR_S's docstrings may say: a reference into its Spaces, which the SEC pages
# would link to the wrong model; its clock, t counting projection months from the month
# containing the 계약일; and its frame's reads at policy months passed as t.
STALE = re.compile(r"~\.VA_KR_S\.|``t`` counts projection months"
                   r"|the month containing the 계약일|first projected (?:year|period|month)"
                   r"|``t >= 12``|``t == 0``|``t < t_ann\(\)``")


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
# Beside S: T6, result_pols, the committed rows and K14's history tests.  Every test that
# reads S as shipped, swept, is in this class, whose fixture it is, so that S is closed as
# it ends (s_model).

# The tables the K14 tests set at the valuation date: the representative basis's declared
# rate raised from 2.50% to 3.00% on every band, and every mortality rate of both bases
# but the terminal age's certain death 15% lighter, as a revision of the 연금사망률 would
# make it; and the base path's gross returns raised to 4.00% on the 채권형 and 6.00% on the
# 주식형.
DECLARED = 0.03
LIGHTER = 0.85
REVISED = {
    CREDIT: _written("decl_rate", DECLARED, _key_is("basis", "decl_2026")),
    MORT: lambda t: t.assign(**{c: t[c].where(t[c] >= 1.0, t[c] * LIGHTER)
                                for c in ("mort_rate", "ann_mort_rate")}),
}
REVISED_PATH = {
    RETURN: _then(_written("gross_return", 0.04, _keys(scenario_id="base", fund_id=1)),
                  _written("gross_return", 0.06, _keys(scenario_id="base", fund_id=2))),
}


class TestBesideS:
    """T6, ``result_pols``, the committed rows against S, and K14's history tests: the
    tests that read ``s_model``."""

    # ---------------------------------------------------------------------------
    # T6 -- regeneration

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` is what VA_KR_S and its tables generate today.

        Every row and column, the text cells, each fund's column and the four other
        opening-state columns included: an edit to an S row the table copies or derives
        from, to the fund table, or to an S formula a row's state is read from, fails here
        until ``python tools/gen_sec_points.py VA_KR_SEC`` regenerates it, in the same
        commit.  Text and integers compare exactly, and a float by its value, to 1e-12,
        because the text the writer picks for a computed float depends on the platform's
        parser (§5).
        """
        assert check_generated(SEC, s_model=s_model) == []

    def test_the_generator_counts_as_s_counts(self, s_model, tmp_path):
        """Generated from S counting 2 contracts on a point, the counts are twice S's at 1,
        and the state per contract the same.

        S counts 1.0 on every shipped point, so a generator that wrote a count read per
        contract, or a state scaled by the count, would match every committed row.  Here
        S's points 9 and 1 count 2.0, in a copy of S's table, and their rows restated at
        133 and 300, in force and in payment, are generated from it and from the committed
        S: the ``policy_count`` and the annuitised count are twice the committed S's, and
        each fund, the strike, the withdrawals to date and the annuity the same, bit for
        bit, a count of 2 scaling S's numbers exactly.
        """
        table = _s_table().loc[[1, 9]].assign(pols_if_init=2.0)
        twice = mx.read_model(temp_inputs(tmp_path, model_path(TWIN), model_points=table),
                              name=_name("issued_twice"))
        try:
            spec = dataclasses.replace(SPEC, derived=((9, 133), (1, 300)), future=())
            rows = {}
            for key, s in (("one", s_model), ("two", twice)):
                built, companions = build_sec_table(spec, s)
                assert companions == {}
                rows[key] = built[built["row_kind"] == "derived"].set_index("source_mth")
        finally:
            _release_all(twice)
            twice.close()
        one, two = rows["one"], rows["two"]
        for month in (133, 300):
            assert two.at[month, "policy_count"] == 2.0 * one.at[month, "policy_count"]
        assert two.at[300, "pols_annuitised_init"] == 2.0 * one.at[300,
                                                                   "pols_annuitised_init"]
        per_contract = ("fund_pp_init_1", "fund_pp_init_2", "prem_paid_pp_init",
                        "wd_cum_pp_init", "annuity_ann_pp_init")
        for column in per_contract:
            a, b = one.at[133, column], two.at[133, column]
            assert a == b or (math.isnan(a) and math.isnan(b)), column
        assert one.at[133, "wd_cum_pp_init"] > 0.0
        struck = one.at[300, "annuity_ann_pp_init"]
        assert two.at[300, "annuity_ann_pp_init"] == struck > 0.0

    def test_result_pols_is_s_report_with_the_new_business_beside_it(self, sec_model,
                                                                      s_model):
        """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

        T1 skips the report as a whole, because its frame has a column S's lacks (the
        spec's exempt), so it is compared here, on every twin, issued at the valuation
        date.  Every column S's report has agrees, to 1e-9 with no absolute floor, frames
        ending together, and ``pols_new_biz`` holds the count in the month of issue and 0
        in every other.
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
        11): the fifteen rows in force from their months, as the splice compares them, the
        four quantities struck at the 연금개시 left out on the five valued after it, and the
        two issued later from S's month of issue, all to 1e-9 relative with no absolute
        floor but on the residuals (:func:`_compare`): :data:`CORE_POINTS` by default, and
        the others with the full grid.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        found = []
        for point_id in table.index:
            kind = table.at[point_id, "row_kind"]
            month = int(table.at[point_id, "source_mth"])
            if kind == "twin" or not _on_grid(grid, point_id):
                continue
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_table.index[s_table["policy_id"] == policy][0])
            exempt = SPLICE_EXEMPT if kind == "derived" else FUTURE_EXEMPT
            found += [f"point {point_id}: {line}" for line in _compare(
                _point(s_model, s_point), _point(sec_model, point_id), month, exempt)]
        assert not found, found[:20]

    def test_the_gross_premiums_paid_are_summed_from_issue_as_s_sums_them(self, sec_model,
                                                                         s_model):
        """The gross premiums paid at the valuation date are S's running sum, bit for bit
        (KRLIB-SEC-PLAN.md §6.9, *Decided* 3).

        They need no column: the premiums are a deterministic schedule, so at ``t_entry()``
        one loop sums the premiums of the policy months before it from issue, in S's order,
        and adds the month's; and the ten-year cumulative limit of the 중도인출 reads the sum.
        On every committed row, at ``t_entry()`` and at every later month of its frame, the
        sum is S's at the same policy month, to the last bit, the 추가납입's point among
        them.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        for point_id in table.index:
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_table.index[s_table["policy_id"] == policy][0])
            p, s = _point(sec_model, point_id), _point(s_model, s_point)
            offset = int(table.at[point_id, "source_mth"])
            for t in range(p.t_entry(), p.proj_len()):
                assert p.prem_paid_gross_pp(t) == s.prem_paid_gross_pp(t + offset), (
                    point_id, t)
            del p, s

    # ---------------------------------------------------------------------------
    # K14 -- history, read and not recomputed

    def test_the_annuity_struck_at_the_yeongeum_gaesi_is_read_from_the_model_point(
            self, tmp_path):
        """The 연금 연액 struck at the 연금개시, and the count that annuitised, are history,
        read and not recomputed (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md §6.9, *Decided*
        4).

        ``VA_KR_S`` strikes the annuity from today's ``mort_table.csv`` and
        ``crediting_table.csv``, so a model that dropped the column and did the same would
        pass every test at the shipped tables.  With the declared rate raised to
        :data:`DECLARED` and both mortality bases made :data:`LIGHTER` at the valuation date
        (:data:`REVISED`), the anchor in payment 300 months pays the annuity it carries in
        every instalment of its frame, its 연금 연액 net of the annuity charge, to the count
        it carries inside the 보증기간, where ``VA_KR_S`` read on the revised tables pays
        another; and the anchor at its 연금개시 strikes at the revised tables, from the funds
        it carries, as ``VA_KR_S`` on the revised tables does from its own.  The revisions
        reach the payout's deaths from the valuation date on, and reach back over no month
        already run: the opening state is the shipped tables'.
        """
        model = _read_edited(tmp_path / "sec", lambda t: t, edits=REVISED)
        s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=REVISED),
                          name=_name("revised_s"))
        annuity = _code(model.Projection, "ANNUITY")
        try:
            paying = _row(model, "derived", 1, 300)
            striking = _row(model, "derived", 1, 240)
            committed = _committed()
            row = committed.loc[_label(committed, "derived", 1, 300)]
            carried, annuitised = row["annuity_ann_pp_init"], row["pols_annuitised_init"]
            assert paying.annuity_ann_pp() == carried and paying.pols_annuitised() == (
                annuitised)
            net = carried - paying.charge_rate("annuity_charge") * carried
            instalments = [t for t in range(paying.proj_len())
                           if paying.is_annuity_month(t)]
            assert instalments[:2] == [0, 12]
            for t in instalments:
                assert paying.claims(t, annuity) == net * paying.pols_annuity_oblig(t), t
            assert paying.pols_annuity_oblig(0) == annuitised
            restruck = _point(s, 1)
            assert restruck.annuity_ann_pp() != carried
            assert striking.annuity_int_rate() == DECLARED
            assert striking.annuity_ann_pp() == pytest.approx(restruck.annuity_ann_pp(),
                                                              rel=1e-12)
            assert striking.av_ann_pp() == striking.av_pp_init()
            shipped = mx.read_model(model_path(SEC), name=_name("shipped"))
            try:
                before = _row(shipped, "derived", 1, 300).pols_death(0)
                assert before != paying.pols_death(0)
            finally:
                _release_all(shipped)
                shipped.close()
            assert paying.check_net_cf() and paying.check_pols_roll_fwd()
            del paying, striking, restruck
        finally:
            for each in (s, model):
                _release_all(each)
                each.close()

    def test_each_fund_is_read_from_the_model_point(self, s_model, tmp_path):
        """The value of each fund at the valuation date is history, read and not rebuilt
        (K14; D6; USLIB-SEC-PLAN.md §7.7, ``VA_US_SEC``'s funds).

        The de-risking moves money from the 주식형 to the 채권형, and the funds earn apart,
        so each fund's value is state the account and the allocation cannot rebuild.  The
        anchor in force 205 months, a month after its de-risking at 204, carries its funds
        at about 80/20 against a 50/50 allocation, and opens each at the value it carries,
        ``fund_pp_at(0, j, "BEF_PREM")``, exactly, the 채권형 weight at ``t = 0`` read from
        them.  With the base path's returns revised at the valuation date
        (:data:`REVISED_PATH`), each fund grows at its revised return from ``t = 0``, and
        reaches back over no month already run: its opening value is the shipped path's,
        where ``VA_KR_S`` read on the revised path would have grown it at the revised
        returns from issue.
        """
        model = _read_edited(tmp_path / "sec", lambda t: t, edits=REVISED_PATH)
        s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=REVISED_PATH),
                          name=_name("revised_path"))
        try:
            committed = _committed()
            label = _label(committed, "derived", 1, 205)
            p = _point(model, label)
            before = _code(p, "BEF_PREM")
            opened = [committed.at[label, f"fund_pp_init_{j}"] for j in p.fund_ids()]
            assert [p.fund_pp_at(0, j, before) for j in p.fund_ids()] == opened
            assert opened[0] / sum(opened) > 0.79 > p.fund_alloc(1) + 0.25
            assert p.bond_weight(0) == pytest.approx(
                p.fund_pp(0, 1) / p.av_pp(0), rel=1e-15)
            after = _code(p, "AFT_DERISK")
            for j in p.fund_ids():
                assert p.fund_pp(0, j) == p.fund_pp_at(0, j, after) * p.fund_growth(j), j
                assert p.gross_return(j) == (0.04, 0.06)[j - 1]
                assert p.fund_pp_at(0, j, before) != _point(s, 1).fund_pp(204, j), j
                assert p.fund_pp_at(0, j, before) == pytest.approx(
                    _point(s_model, 1).fund_pp(204, j), rel=1e-15), j
            del p
        finally:
            for each in (s, model):
                _release_all(each)
                each.close()

    def test_each_opening_state_is_read_by_value(self, tmp_path):
        """Each opening-state column is read as the table holds it, at ``t_entry()``, by
        every cell that reads it (D6; KRLIB-SEC-PLAN.md §4, *Decided at the review of M1*'s
        lesson, each reader of a history column held).

        The shipped columns are what S reaches, so a reader that recomputed one from S's
        formulas, or read another column, would pass on them.  Written with values no
        formula gives, each in a state ``VA_KR_S`` can reach, which ``proj_len()`` admits:

        * on the 중도인출 point a month after its first withdrawal, a strike of 46,000,000
          won, below the 48,000,000 its premiums paid and above its account, which the
          strike of the month, ``prem_paid_pp(0)``, carries, no premium or withdrawal
          falling in it, and the death benefit's floor reads;
        * on the anchor at its 연금개시, its 중도인출 switched on with 5,000,000 won
          withdrawn to date, funds of 1,000,000 and 2,000,000 won and a strike of
          30,000,000, below its premiums paid: the account struck, ``av_ann_pp()``, is
          the funds' sum, which the transfer moves to the 일반계정, ``av_transfer(0)``;
          the GMAB's base, ``gmab_base_pp()``, is the strike, and the GMAB pays the
          difference, which the annuity is struck on;
        * on the anchor in force 84 months, the 중도인출 switched on from its sixth
          anniversary, its first at 72, and 25,000,000 won withdrawn to date, within the
          ten-year limit of the 25,200,000 paid: at ``t = 0``, an anniversary inside the
          limit, the withdrawal of the month is the room the limit leaves, the gross
          premiums paid less that, and the withdrawals to date carry it;
        * on the anchor in payment 300 months, an annuity of 1,000,000 won and an
          annuitised count of 0.5: each instalment inside the 보증기간 pays the annuity net
          of its charge to the count carried.
        """
        committed = _committed()
        early = _label(committed, "derived", 1, 84)
        striking = _label(committed, "derived", 1, 240)
        paying = _label(committed, "derived", 1, 300)
        edit = _then(_set("prem_paid_pp_init", [DRAWN], 46000000.0),
                     _set("wd_ratio", [striking], 0.1),
                     _set("wd_start_year", [striking], 3),
                     _set("wd_cum_pp_init", [striking], 5000000.0),
                     _set("fund_pp_init_1", [striking], 1000000.0),
                     _set("fund_pp_init_2", [striking], 2000000.0),
                     _set("prem_paid_pp_init", [striking], 30000000.0),
                     _set("annuity_ann_pp_init", [paying], 1000000.0),
                     _set("pols_annuitised_init", [paying], 0.5))
        drawing = _then(_set("wd_ratio", [early], 0.1), _set("wd_start_year", [early], 6),
                        _set("wd_cum_pp_init", [early], 25000000.0))
        model = _read_edited(tmp_path / "state", edit)
        withdrawn = _read_edited(tmp_path / "withdrawn", drawing)
        annuity = _code(model.Projection, "ANNUITY")
        try:
            p, q, r = (_point(model, label) for label in (DRAWN, striking, paying))
            assert p.prem_pp(0) == 0.0 == p.wd_pp(0)
            assert p.prem_paid_pp(0) == 46000000.0 > p.av_pp(0)
            assert p.db_pp(0) == 46000000.0
            assert q.av_ann_pp() == 3000000.0 == q.av_pp_init()
            assert q.av_transfer(0) == 3000000.0 * q.pols_if(0)
            assert q.gmab_base_pp() == 30000000.0
            assert q.gmab_claim_pp() == 27000000.0
            assert q.annuity_ann_pp() == 30000000.0 / q.annuity_factor()
            assert q.gmab_claims(0) == 27000000.0 * q.pols_annuitised()
            assert r.annuity_ann_pp() == 1000000.0 and r.pols_annuitised() == 0.5
            assert r.claims(0, annuity) == r.annuity_net_pp() * 0.5
            assert r.annuity_net_pp() == 1000000.0 - r.charge_rate("annuity_charge") * 1e6
            w = _point(withdrawn, early)
            room = w.prem_paid_gross_pp(0) - 25000000.0
            assert 0.0 < w.wd_pp(0) == room < w.wd_ratio() * w.cv_pp(0)
            assert w.wd_cum_pp(0) == 25000000.0 + room
            assert all(each.cells[check]() for each in (p, q, r, w)
                       for check in CHECK_CELLS)
            del p, q, r, w
        finally:
            for each in (withdrawn, model):
                _release_all(each)
                each.close()

    # ---------------------------------------------------------------------------
    # The docstrings and the shared tables

    def test_the_docstrings_describe_the_valuation_clock(self, sec_model, s_model):
        """The docstrings say what this model is, and none says what only VA_KR_S is.

        Whitespace is collapsed first, as ``test_model_conventions_kr`` collapses it, so
        that a phrase split across a line break still matches.  The Projection docstring
        names the valuation date, BasicTerm_SE, the policy clock, the SEC table and the
        history the opening state carries.  The symbol map in it maps every cell running in
        force adds, which are exactly the cells ``VA_KR_S`` lacks, and names nothing the
        model lacks: every name in it is a cell or a Reference.  No row of a simple table in
        any docstring puts text between two of its columns (:func:`_table_overruns`), which
        would drop the table from the rendered page.  And no docstring says what
        :data:`STALE` matches.
        """
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, "history"):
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
        assert not stale, f"docstrings that describe VA_KR_S: {stale}"

    def test_the_sec_model_reads_the_s_tables_in_place(self, sec_model, s_model):
        """One copy of each assumption table serves both models (D1).

        The two ``input_dir()`` s are one directory, and SEC's filename References are S's
        with ``model_point_file`` changed, to ``model_point_table_sec.csv``: an edit to a
        table reaches both models, and the two can never drift apart.
        """
        assert sec_model.Data.input_dir() == s_model.Data.input_dir()
        files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE}


# ---------------------------------------------------------------------------
# The C step's representation (KRLIB-SEC-PLAN.md §6.9, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array or a vector indexed by integers (USLIB-SEC-PLAN.md R5-R8); a
# timing, an instant and a kind are int codes, and the claims total is a code of its own
# (R9); and every sum VA_KR_S takes with Python's sum is written out as the loop sum runs
# (R12).  These tests hold the representation in modelx, with no compiler, in seconds: the
# compiled section after the fingerprint holds the compiled model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_kr.py's SUM_COMPENSATES reads
# it.  The account at each instant and at the month's end, the month's investment income
# and fees and the 채권형 total sum the funds of a set as VA_KR_S's sum() does, written
# out, so they are S's bits only where sum() compensates.  Python 3.11's sum() adds left to
# right, and there S's sums part from these on a set of three funds or more: the bit test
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


def _unguarded(terms):
    """``terms`` added as :func:`_compensated` adds them, but the carried error added back
    whatever it is: a loop without CPython's finite guard."""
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
    if c:
        total = total + c
    return total


# A set of four funds, three of them 채권형, written in an order other than their ids', on
# the base path, its 채권형 earning 1.37%, 3.01% and 3.00% at fees of 0.35%, 0.42% and
# 0.40%, 60% of the premium to them, above the floor of a twenty-year deferral: S point 1
# on it, under a label of its own (BOND_TWIN), is the bits test's own row, whose three
# de-riskings, at T - 36, T - 24 and T - 12, each total three 채권형 funds, and whose
# 채권형 weight totals three in every month of its deferral.  No set of the grid or its
# variants holds more than two 채권형 funds, over which a compensated total is the plain
# one; on this set a plain total parts from sum's in the last bit and moves the amount
# de-risked in each of the three (M18's search: twelve of sixteen such sets moved it in
# some de-risking month).
BOND_SET = "bond4"
BOND_FUNDS = [
    {"fund_set": BOND_SET, "fund_id": 3, "asset_class": "bond", "alloc": 0.20,
     "mgmt_fee": 0.0035, "label": "chaegwonhyeong"},
    {"fund_set": BOND_SET, "fund_id": 2, "asset_class": "equity", "alloc": 0.40,
     "mgmt_fee": 0.0060, "label": "jusikhyeong"},
    {"fund_set": BOND_SET, "fund_id": 4, "asset_class": "bond", "alloc": 0.20,
     "mgmt_fee": 0.0042, "label": "chaegwonhyeong"},
    {"fund_set": BOND_SET, "fund_id": 1, "asset_class": "bond", "alloc": 0.20,
     "mgmt_fee": 0.0040, "label": "chaegwonhyeong"}]
BOND_RETURNS = [{"scenario_id": "base", "fund_id": 3, "gross_return": 0.0137},
                {"scenario_id": "base", "fund_id": 4, "gross_return": 0.0301}]
BOND_TWIN = 19

# The splice's tables with BOND_SET beside them: the bits test's.
SUM_EDITS = {**SPLICE_EDITS,
             FUND: _then(SPLICE_EDITS[FUND], _with_rows(BOND_FUNDS)),
             RETURN: _then(SPLICE_EDITS[RETURN], _with_rows(BOND_RETURNS))}

# The twins the bits test reads: the anchor; variant 12, the 15% path withdrawing to its
# caps; variant 15, three funds, two of them 채권형, on which a plain total parts from sum's
# in the account and the month's income and fees; and BOND_TWIN, three 채권형.  Every
# other twin's sets hold two funds, where a compensated sum is the plain one, and T1 holds
# S's ten twins at atol 0 besides.
SUM_TWINS = (1, 12, 15, BOND_TWIN)


def _sum_table():
    """S's table with the :data:`VARIANTS` and :data:`BOND_TWIN` appended."""
    table = _s_table_with_variants()
    bond = _s_table().loc[[1]].assign(policy_id="VA-009019", fund_set=BOND_SET)
    bond.index = pd.Index([BOND_TWIN], name="point_id")
    return pd.concat([table, bond])


def _variant_twins(tmp_path, edits=None, table=None, derived=()):
    """S on ``table``, by default :func:`_sum_table`, read from a copy on ``edits``, by
    default :data:`SUM_EDITS`, and SEC on the twins the generator builds of it, each S
    point's issued at the valuation date under its own ``point_id``, and the rows it
    restates in force at the ``derived`` months, as (S point, month): ``(s, sec)``, both
    for the caller to release and close."""
    edits = SUM_EDITS if edits is None else edits
    table = _sum_table() if table is None else table
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table,
                                  edits=edits), name=_name("twins_s"))
    spec = dataclasses.replace(SPEC, derived=tuple(derived), future=())
    twins, companions = build_sec_table(spec, s)
    assert companions == {}
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins, edits), name=_name("twins"))
    return s, sec


def _derisking(x, t):
    """Whether month ``t`` of point ``x``, S's or SEC's, is one of its de-riskings, where
    ``derisk_amount_pp`` totals the 채권형: an anniversary in the deferral, other than the
    계약일, within ``derisk_lead_years`` of the 연금개시."""
    d = x.duration_mth(t) if "duration_mth" in x.cells else t
    return (0 <= d < x.t_ann() and d % 12 == 0 and d != 0
            and 0 < x.t_ann() - d <= 12 * x.derisk_lead_years)


def _sum_terms(x, name, t, total):
    """The terms ``VA_KR_S``'s ``sum`` adds for cell ``name`` in month ``t`` of point
    ``x``, S's or SEC's, in its set's order, each instant through :func:`_code`; and the
    cell's value from them, their sum made by ``total``, :func:`_compensated` or
    :func:`_plain`: ``(terms, value)``."""
    ids = list(x.fund_ids())
    after = _code(x, "AFT_DERISK")
    if name.startswith("av_pp_at "):
        instant = _code(x, name.split()[1])
        terms = [x.fund_pp_at(t, j, instant) for j in ids]
        return terms, total(terms)
    if name == "av_pp":
        terms = [x.fund_pp(t, j) for j in ids]
        return terms, total(terms)
    if name == "inv_income_pp":
        terms = [x.fund_pp_at(t, j, after) * ((1.0 + x.gross_return(j)) ** (1.0 / 12.0)
                                              - 1.0) for j in ids]
        return terms, total(terms)
    if name == "mgmt_fee_pp":
        terms = [x.fund_pp_at(t, j, after) * (1.0 + x.gross_return(j)) ** (1.0 / 12.0)
                 * x.fund_mgmt_fee(j) / 12.0 for j in ids]
        return terms, total(terms)
    if name == "bond_weight":
        terms = [x.fund_pp(t, j) for j in ids if x.fund_is_bond(j)]
        return terms, total(terms) / x.av_pp(t)
    assert name == "derisk_amount_pp", name
    terms = [x.fund_pp_at(t, j, _code(x, "AFT_DEDUCT")) for j in ids if x.fund_is_bond(j)]
    v = x.derisk_bond_target * x.av_pp_at(t, _code(x, "AFT_DEDUCT")) - total(terms)
    return terms, v if v != v else max(0.0, v)


# The sums VA_KR_S takes with sum(), each named for the cell that takes it: the account at
# each instant and at the month's end, the month's gross investment income and its 운용보수,
# and the 채권형 total, which bond_weight takes at the month's end and derisk_amount_pp at
# a de-risking (fund_pp_at at AFT_DERISK takes it too, and is held by its bits).
SUM_CELLS = (*(f"av_pp_at {i}" for i in INSTANTS), "av_pp", "inv_income_pp",
             "mgmt_fee_pp", "bond_weight", "derisk_amount_pp")


def _sum_value(x, name, t):
    """Cell ``name`` of :data:`SUM_CELLS` in month ``t`` of point ``x``, S's or SEC's."""
    if name.startswith("av_pp_at "):
        return x.av_pp_at(t, _code(x, name.split()[1]))
    return x.cells[name](t)


def _summed(x, name, t):
    """Whether ``name`` takes its ``sum`` in month ``t`` of point ``x``: in the deferral,
    the weight where the account is above 0 and the de-risking at a de-risking."""
    d = x.duration_mth(t) if "duration_mth" in x.cells else t
    if not 0 <= d < x.t_ann():
        return False
    if name == "bond_weight":
        return x.av_pp(t) > 0.0
    if name == "derisk_amount_pp":
        return _derisking(x, t)
    return True


# Rows at the edges of the opening state Data accepts, which no row the generator writes
# reaches (M18's review, findings 4 to 6): the anchor paid up, PAID_UP, its 120 premiums of
# 300,000 won paid and nothing withdrawn, opened by hand, each accepted by Data and
# proj_len(), on three sets of the module's own beside the shipped ones, each written out of
# its ids' order: ORDER_SET, funds 4, 2, 3 and 1, three of them 채권형; THREE_SET, funds 3,
# 1 and 2, two of them 채권형; and FIVE_SET, funds 2, 5, 4, 3 and 1, four of them 채권형;
# 60% of the premium to the 채권형 in each, their third, fourth and fifth funds earning their
# own returns on the base path.  As (label, duration_mth, fund set, the opening value of
# each fund by id), the rest of the row PAID_UP's:
# - ORDER_ROW, its funds 2**25, 2**-28, 2**-81 and 2**-81 in ORDER_SET's order, each read
#   back exactly: S's sum of them, in that order, is 2**25, and in the reverse order the
#   float after it, so the opening account and the account at BEF_PREM and BEF_DEDUCT in
#   month 0 show a sum's order (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4
#   and Term's pool*: a compensated sum's order shows on terms such as 1, 2**-53, 2**-106
#   and 2**-106);
# - DERISK_ORDER_ROW, on ORDER_SET at the anchor's de-risking at T - 36, policy month 204,
#   its funds 2**-81, 2**25, 2**-81 and 2**25 in the set's order, where the order shows
#   again later in its deferral;
# - PLAIN_ROW, its funds 2**-28, 2**25 and 2**-28 in THREE_SET's order, whose opening
#   account is S's 2**25 + 2**-27 where a plain sum gives 2**25;
# - INFINITE_ROW and INFINITE_PAYOUT_ROW, on the anchor's set, both funds 1e308, which rule
#   20 accepts, so that the opening account sums past the largest float, in the deferral
#   and in the 연금개시 month itself, where the annuity is struck from it;
# - NIL_BOND_ROW and NIL_BONDS_ROW, at the de-risking at T - 36, their 채권형 at nil and the
#   주식형 at 30,000,000 won, on the anchor's set, one 채권형, and on THREE_SET, two, so that
#   the amount de-risked is split over the set's 채권형 by their count;
# - DERISK_SUM_ROW, the 미보증형 at the de-risking at T - 36 on FIVE_SET, its 주식형 at 2**25
#   and its four 채권형 at 2**25, 2**-28, 2**-81 and 2**-81 in the set's order, on tables
#   whose 월공제액 is nil, the risk rates and the two charges it takes from the account at
#   0 (NIL_DEDUCTION_EDITS), so that the 채권형 enter the de-risking as they opened: their
#   total in the set's order is 2**25, and in the reverse order the float after it, which
#   moves the amount de-risked, 0.8 of the account less that total, by two ulps.
ORDER_SET, THREE_SET, FIVE_SET = "zz4", "zz3", "zz5"
OPENING_EDITS = {
    FUND: _with_rows([
        {"fund_set": name, "fund_id": j, "asset_class": kind, "alloc": alloc,
         "mgmt_fee": fee, "label": "chaegwonhyeong" if kind == "bond" else "jusikhyeong"}
        for name, j, kind, alloc, fee in (
            (ORDER_SET, 4, "bond", 0.20, 0.0037), (ORDER_SET, 2, "equity", 0.40, 0.0058),
            (ORDER_SET, 3, "bond", 0.15, 0.0033), (ORDER_SET, 1, "bond", 0.25, 0.0041),
            (THREE_SET, 3, "bond", 0.30, 0.0035), (THREE_SET, 1, "bond", 0.30, 0.0040),
            (THREE_SET, 2, "equity", 0.40, 0.0060), (FIVE_SET, 2, "equity", 0.40, 0.0058),
            (FIVE_SET, 5, "bond", 0.15, 0.0037), (FIVE_SET, 4, "bond", 0.15, 0.0034),
            (FIVE_SET, 3, "bond", 0.15, 0.0033), (FIVE_SET, 1, "bond", 0.15, 0.0041))]),
    RETURN: _with_rows([{"scenario_id": "base", "fund_id": j, "gross_return": r}
                        for j, r in ((3, 0.0177), (4, 0.0311), (5, 0.0263))]),
}


def _nil_deductions(table):
    """*charge_table.csv* with the two charges the 월공제액 takes from the account, the GMDB
    charge and the maintenance charge after 납입완료, at 0."""
    table = table.copy()
    for line in ("gmdb_charge", "maint_charge_after"):
        table.loc[table["line"] == line, "value"] = 0.0
    return table


NIL_DEDUCTION_EDITS = {**OPENING_EDITS, CHARGE: _nil_deductions,
                       RISK: lambda table: table.assign(rate=0.0)}
_A, _B, _C = 2.0 ** 25, 2.0 ** -28, 2.0 ** -81
ORDER_ROW, INFINITE_ROW, DERISK_ORDER_ROW = 201, 203, 207
NIL_BOND_ROW, NIL_BONDS_ROW, INFINITE_PAYOUT_ROW, PLAIN_ROW = 208, 209, 210, 211
DERISK_SUM_ROW = 212
OPENING_ROWS = {
    ORDER_ROW: (120, ORDER_SET, {4: _A, 2: _B, 3: _C, 1: _C}),
    INFINITE_ROW: (120, "bond50_eq50", {1: 1e308, 2: 1e308}),
    DERISK_ORDER_ROW: (204, ORDER_SET, {4: _C, 2: _A, 3: _C, 1: _A}),
    NIL_BOND_ROW: (204, "bond50_eq50", {1: 0.0, 2: 30000000.0}),
    NIL_BONDS_ROW: (204, THREE_SET, {3: 0.0, 1: 0.0, 2: 30000000.0}),
    INFINITE_PAYOUT_ROW: (240, "bond50_eq50", {1: 1e308, 2: 1e308}),
    PLAIN_ROW: (120, THREE_SET, {3: _B, 1: _A, 2: _B}),
    DERISK_SUM_ROW: (204, FIVE_SET, {2: _A, 5: _A, 4: _B, 3: _C, 1: _C}),
}
# The rows read on NIL_DEDUCTION_EDITS' tables, each a 미보증형; every other on
# OPENING_EDITS'.
NIL_DEDUCTION_ROWS = (DERISK_SUM_ROW,)


def _opening_rows(labels):
    """The rows of :data:`OPENING_ROWS` labelled ``labels``, each :data:`PAID_UP`'s row
    opened as it says, a column for each of the five fund ids, blank where the set does not
    hold the fund, and a 미보증형 where it is one of :data:`NIL_DEDUCTION_ROWS`."""
    committed = _committed()
    rows = []
    for label in labels:
        d, name, funds = OPENING_ROWS[label]
        row = committed.loc[[PAID_UP]].assign(
            duration_mth=d, fund_set=name,
            **{f"fund_pp_init_{j}": funds.get(j, np.nan) for j in (1, 2, 3, 4, 5)})
        if label in NIL_DEDUCTION_ROWS:
            row = row.assign(gmab=0)
        row.index = pd.Index([label], name="point_id")
        rows.append(row)
    return pd.concat(rows)


def _opened(tmp_path, labels):
    """VA_KR_SEC read on the rows of :func:`_opening_rows` labelled ``labels``, on the
    tables of :data:`NIL_DEDUCTION_EDITS` if they are :data:`NIL_DEDUCTION_ROWS` and of
    :data:`OPENING_EDITS` if none is."""
    nil = [label in NIL_DEDUCTION_ROWS for label in labels]
    assert all(nil) or not any(nil), labels
    folder = _sec_inputs(tmp_path, _opening_rows(labels),
                         NIL_DEDUCTION_EDITS if all(nil) else OPENING_EDITS)
    return mx.read_model(folder, name=_name("opened"))


# The rows opened by hand whose sums the bits test reads: where the order of a sum over the
# set shows, the de-risking's 채권형 total's among them, and where the opening account's
# compensation shows.
ORDER_ROWS = (ORDER_ROW, DERISK_ORDER_ROW, PLAIN_ROW, DERISK_SUM_ROW)


def _opened_sums(tmp_path):
    """Each sum of each row of :data:`ORDER_ROWS`, the opening account, ``av_pp_init()``,
    and each of :data:`SUM_CELLS` in every month it sums, as (row, cell, month or
    ``None``, its value, and the row's own terms added three ways: as ``sum`` adds them
    from 3.12, in the set's order, :func:`_compensated`; the same in the reverse order;
    and plainly, :func:`_plain`)."""
    def backward(terms):
        return _compensated(terms[::-1])

    sums = []
    for i, labels in enumerate((tuple(label for label in ORDER_ROWS
                                      if label not in NIL_DEDUCTION_ROWS),
                                NIL_DEDUCTION_ROWS)):
        model = _opened(tmp_path / f"read{i}", labels)
        try:
            for label in labels:
                p = _point(model, label)
                terms = [p.fund_pp_init(j) for j in p.fund_ids()]
                sums.append((label, "av_pp_init", None, p.av_pp_init(),
                             _compensated(terms), backward(terms), _plain(terms)))
                for t in range(p.proj_len()):
                    for name in SUM_CELLS:
                        if _summed(p, name, t):
                            sums.append((label, name, t, _sum_value(p, name, t),
                                         *(_sum_terms(p, name, t, total)[1]
                                           for total in (_compensated, backward, _plain))))
                del p
        finally:
            _release_all(model)
            model.close()
    return sums


def test_the_sums_are_s_sums_bit_for_bit(tmp_path):
    """The sums ``VA_KR_S`` takes with ``sum`` are S's floats to the last bit.

    S sums the funds of a set with Python's ``sum``, which compensates from Python 3.12,
    Neumaier's improvement of Kahan's summation, and a compiled cell cannot call it, so
    each sum here is that loop written out over the set's positions
    (``Projection.av_pp_at`` and the others, :data:`SUM_CELLS`): the account at each
    instant and at the month's end, the month's investment income and fees, and the
    채권형 total, which the weight and the de-risking take.  Nothing else sees the loops
    bit for bit: T1 compares S's twins, each of two funds, and T2 and T3 to 1e-9, the
    fingerprint covers the reports alone, and C4 compares two engines that run the same
    loop; and a plain sum leaves every check closing.  So, on the twins of
    :data:`SUM_TWINS` (:func:`_variant_twins`), in every month of the deferral, where each
    sums, each is compared with S's by ``float.hex``, and ``fund_pp_at`` at ``AFT_DERISK``,
    which totals the 채권형 too, at every fund.

    First, what rests on no ``sum``: each agrees with S's to 1e-12 relative, and each is
    the sum of the twin's own terms, in their set's order, added as ``sum`` adds floats
    from 3.12, written out in this test (:func:`_compensated`), on any Python, so that the
    loop's order is the set's and its compensation ``sum``'s.  Then, where ``sum()`` adds
    left to right, on Python 3.11 (:data:`SUM_COMPENSATES`), S's sums are plain and these
    are not, and the bits skip, naming Python 3.11 (:data:`SUM_311`).  Elsewhere every bit
    must agree with S's, and each sum S takes must part from a plain sum of the same terms
    on some twin, so that the comparison can fail (KRLIB-SEC-PLAN.md §6.9, *C*, *Sums*): on
    variant 15's three funds the account and the month's income and fees, and on
    :data:`BOND_TWIN`'s three 채권형 the weight and the de-risking.

    And the opening state is an input too: a row in force opens with its funds as written,
    and their sum's order and compensation show where the twins, which open at 0, cannot
    (M18's review, finding 4).  So, before the guard, on the rows of :data:`ORDER_ROWS`,
    opened by hand (:data:`OPENING_ROWS`), the opening account and every sum of
    :data:`SUM_CELLS` in every month it sums must be the row's own terms added as ``sum``
    adds them, in the set's order, by ``float.hex``; and the same terms added in the
    reverse order must part from it in the opening account and the account at
    ``BEF_PREM`` and ``BEF_DEDUCT`` in month 0 of :data:`ORDER_ROW`, somewhere in
    :data:`DERISK_ORDER_ROW`'s deferral and in the amount :data:`DERISK_SUM_ROW` de-risks
    in month 0, and added plainly in :data:`PLAIN_ROW`'s opening account, so that a loop
    summing in another order, or a sum dropping its compensation, fails here on any
    Python.
    """
    rows, apart_plainly, found = [], dict.fromkeys(SUM_CELLS, 0), []
    opened = _opened_sums(tmp_path / "opened")
    s, sec = _variant_twins(tmp_path)
    try:
        table = sec.Data.model_point_table()
        for key, label in zip(point_keys(sec), table.index):
            if label not in SUM_TWINS:
                continue
            p, sp = projection(sec, key), _point(s, label)
            for t in range(sp.t_ann()):
                for name in SUM_CELLS:
                    if not _summed(sp, name, t):
                        continue
                    mine, want = _sum_value(p, name, t), _sum_value(sp, name, t)
                    _, written = _sum_terms(p, name, t, _compensated)
                    _, plain = _sum_terms(sp, name, t, _plain)
                    rows.append((name, label, t, mine, want, written))
                    apart_plainly[name] += float(plain).hex() != float(want).hex()
                for j in sp.fund_ids():
                    rows.append(("fund_pp_at AFT_DERISK", label, t,
                                 p.fund_pp_at(t, j, _code(p, "AFT_DERISK")),
                                 sp.fund_pp_at(t, j, "AFT_DERISK"), None))
            del p, sp
            _release(sec, key)
        assert {row[1] for row in rows} == set(SUM_TWINS), {row[1] for row in rows}
        found = [f"{name}, point {label}, t = {t}: {mine!r}, S {want!r}"
                 for name, label, t, mine, want, _ in rows
                 if not mine == pytest.approx(want, rel=1e-12, abs=0)]
        assert not found, f"a sum parts from S's: {found[:10]}"
        found = [f"{name}, point {label}, t = {t}: {mine!r}, its terms {written!r}"
                 for name, label, t, mine, _, written in rows
                 if written is not None and float(mine).hex() != float(written).hex()]
        assert not found, f"a sum is not its terms added as sum() adds them: {found[:10]}"
        found = [f"{name}, row {label}, t = {t}: {mine!r}, its terms {written!r}"
                 for label, name, t, mine, written, _, _ in opened
                 if float(mine).hex() != float(written).hex()]
        assert not found, (f"a sum of a row opened by hand is not its terms added as sum() "
                           f"adds them: {found[:10]}")
        apart = {(label, name, t, way)
                 for label, name, t, mine, _, back, flat in opened
                 for way, other in (("reversed", back), ("plain", flat))
                 if float(other).hex() != float(mine).hex()}
        assert {(ORDER_ROW, "av_pp_init", None, "reversed"),
                (ORDER_ROW, "av_pp_at BEF_PREM", 0, "reversed"),
                (ORDER_ROW, "av_pp_at BEF_DEDUCT", 0, "reversed"),
                (PLAIN_ROW, "av_pp_init", None, "plain"),
                (DERISK_SUM_ROW, "derisk_amount_pp", 0, "reversed")} <= apart and any(
            (label, way) == (DERISK_ORDER_ROW, "reversed")
            for label, _, _, way in apart), sorted(apart, key=repr)[:20]
        _hold_the_sums_bits()
        found = [f"{name}, point {label}, t = {t}: {mine!r}, S {want!r}"
                 for name, label, t, mine, want, _ in rows
                 if float(mine).hex() != float(want).hex()]
        assert not found, f"{len(found)} sums apart: {found[:10]}"
        assert all(apart_plainly.values()), apart_plainly
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# A path on which both funds earn 1e30 a year, a return the return table accepts, every
# number above -1 being one: each fund grows about 316-fold a month and passes the largest
# float about ten years in, where the account totals an infinity (JPLIB-SEC-PLAN.md §4,
# *Decided at the review of M8*: a total's compensation is held at an infinite total;
# Term's C step's review, finding 3).  The sum's carried error is NaN there, which
# CPython's sum leaves out as not finite, and a loop that added it back would give NaN
# where S gives an infinity.
SOARING = 1e30


def _soaring(table):
    """*return_scenario.csv* with a path, ``soaring``, on which both funds earn
    :data:`SOARING` a year."""
    return _with_rows([{"scenario_id": "soaring", "fund_id": j, "gross_return": SOARING}
                       for j in (1, 2)])(table)


def test_the_account_is_s_total_at_an_infinite_total(tmp_path):
    """Where the funds pass the largest float, the account, the month's income and its
    운용보수 are ``VA_KR_S``'s infinities, and so is an opening account past it, each
    compensation's finite guard keeping it one.

    On S point 1 and its twin on the path of :data:`SOARING`, the account at the end of
    each month, ``av_pp(t)``, and at each instant, the month's investment income and its
    운용보수 are compared with S's by ``float.hex`` and by ``repr``, month by month, to the
    first month whose account is not a finite number, which must be an infinity, so that
    the case is the one it names, and the instant that opens the month after it.  There the
    account, the income and the fee are each an infinity, and the terms of each added with
    the carried error put back whatever it is give NaN (:func:`_unguarded`), so a loop
    without the guard parts from S there.  On any Python: ``sum`` gives the infinity
    whether it adds left to right or compensates.  Past that month the fund cancels units
    of an infinite account, a share of infinity over infinity, NaN, and the floors part as
    their own tests say.

    And a row may open past the largest float, which no twin can, every twin opening at 0
    (M18's review, finding 5): :data:`INFINITE_ROW` in its deferral and
    :data:`INFINITE_PAYOUT_ROW` in its 연금개시 month, each with two funds of 1e308, which
    rule 20 accepts.  On each the opening account, ``av_pp_init()``, is its terms' ``sum``,
    an infinity, by ``repr``, where those terms added with the carried error put back give
    NaN; and on the second the account struck at the 연금개시, ``av_ann_pp()``, the 연금
    연액 struck from it and the transfer to the 일반계정, ``av_transfer(0)``, are infinities
    too.  The compiled section holds the compiled loops on the same rows.
    """
    table = _s_table().loc[[1]].assign(scenario_id="soaring")
    s, sec = _variant_twins(tmp_path, edits={RETURN: _soaring}, table=table)
    try:
        sp, p = _point(s, 1), _point(sec, 1)
        apart, t = [], 0
        while True:
            for name in ("av_pp", *(f"av_pp_at {i}" for i in INSTANTS), "inv_income_pp",
                         "mgmt_fee_pp"):
                want, have = _sum_value(sp, name, t), _sum_value(p, name, t)
                if (float(want).hex(), repr(want)) != (float(have).hex(), repr(have)):
                    apart.append(f"{name}({t}): {have!r}, S {want!r}")
            if not math.isfinite(sp.av_pp(t)):
                break
            t += 1
        assert t < sp.t_ann() and math.isinf(sp.av_pp(t)), (t, sp.av_pp(t))
        for name in ("av_pp", "inv_income_pp", "mgmt_fee_pp"):
            terms, _ = _sum_terms(sp, name, t, _compensated)
            assert math.isinf(_sum_value(sp, name, t)), (name, t, terms)
            assert math.isnan(_unguarded(terms)), (name, t, terms)
        for instant in ("BEF_PREM", "BEF_DEDUCT"):
            want = sp.av_pp_at(t + 1, instant)
            have = p.av_pp_at(t + 1, _code(p, instant))
            if repr(want) != repr(have) or not math.isinf(want):
                apart.append(f"av_pp_at({t + 1}, {instant}): {have!r}, S {want!r}")
        assert not apart, apart[:10]
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    model = _opened(tmp_path / "opened", (INFINITE_ROW, INFINITE_PAYOUT_ROW))
    try:
        for label in (INFINITE_ROW, INFINITE_PAYOUT_ROW):
            p = _point(model, label)
            terms = [p.fund_pp_init(j) for j in p.fund_ids()]
            assert terms == [1e308, 1e308], (label, terms)
            assert (repr(p.av_pp_init()), repr(_compensated(terms))) == (
                "inf", "inf"), label
            assert math.isnan(_unguarded(terms)), (label, terms)
            del p
        p = _point(model, INFINITE_PAYOUT_ROW)
        assert p.duration_mth_init() == p.t_ann(), p.duration_mth_init()
        struck = [repr(v) for v in (p.av_ann_pp(), p.annuity_ann_pp(), p.av_transfer(0))]
        assert struck == ["inf"] * 3, struck
        del p
    finally:
        _release_all(model)
        model.close()


def test_a_row_opened_by_hand_reads_its_own_funds_and_de_risks_into_a_nil_chaegwonhyeong(
        tmp_path):
    """Each row opened by hand reads each fund from its own column, on a set written out of
    its ids' order, and a de-risking into 채권형 holding nothing splits its amount over
    them by their count, as ``VA_KR_S`` splits it.

    The generator opens every row on a set written in its ids' order, and no row of the
    grid de-risks into 채권형 at nil (M18's review, finding 6).  On the rows of
    :data:`OPENING_ROWS`, each fund's opening value, ``fund_pp_init(j)``, must be its own
    column's, so that an array held by the set's ids in another order than the file's,
    which the readers scan, fails on :data:`ORDER_SET` and :data:`THREE_SET`.  And on
    :data:`NIL_BOND_ROW` and :data:`NIL_BONDS_ROW`, at the de-risking at ``T - 36`` in
    month 0, the 채권형 holding nothing and the 주식형 the account, ``VA_KR_S`` moves the
    amount de-risked into the 채권형 evenly, ``1 / n`` of it to each of the set's ``n``,
    which it counts from the set's funds, and out of the 주식형 by its share of what is
    not 채권형: each fund after the de-risking is compared with that, written out here, by
    ``float.hex``, on a set of one 채권형 and of two, so that a count of the set's funds
    other than its 채권형 fails here; and every check is True on both.  The compiled
    section holds the compiled model on the same rows.
    """
    nil = _opened(tmp_path / "nil", NIL_DEDUCTION_ROWS)
    try:
        for label in NIL_DEDUCTION_ROWS:
            d, name, funds = OPENING_ROWS[label]
            p = _point(nil, label)
            assert (p.duration_mth_init(), p.fund_set()) == (d, name), label
            assert {j: p.fund_pp_init(j) for j in p.fund_ids()} == funds, label
            del p
    finally:
        _release_all(nil)
        nil.close()
    model = _opened(tmp_path / "opened", tuple(label for label in OPENING_ROWS
                                               if label not in NIL_DEDUCTION_ROWS))
    try:
        for label, (d, name, funds) in OPENING_ROWS.items():
            if label in NIL_DEDUCTION_ROWS:
                continue
            p = _point(model, label)
            assert (p.duration_mth_init(), p.fund_set()) == (d, name), label
            assert {j: p.fund_pp_init(j) for j in p.fund_ids()} == funds, label
            del p
        for label, count in ((NIL_BOND_ROW, 1), (NIL_BONDS_ROW, 2)):
            p = _point(model, label)
            after, derisked = _code(p, "AFT_DEDUCT"), _code(p, "AFT_DERISK")
            ids = list(p.fund_ids())
            bonds = [j for j in ids if p.fund_is_bond(j)]
            assert len(bonds) == count and _derisking(p, 0), (label, bonds)
            assert all(p.fund_pp_at(0, j, after) == 0.0 for j in bonds), label
            amount, total = p.derisk_amount_pp(0), p.av_pp_at(0, after)
            assert 0.0 < amount < total, (label, amount, total)
            for j in ids:
                held = p.fund_pp_at(0, j, after)
                want = (held + amount * (1.0 / len(bonds)) if j in bonds
                        else held * (1.0 - amount / (total - 0.0)))
                have = p.fund_pp_at(0, j, derisked)
                assert have.hex() == want.hex(), (label, j, have, want)
            assert all(p.cells[check]() for check in CHECK_CELLS), label
            del p
    finally:
        _release_all(model)
        model.close()


# The twins the all-total test reads beside the committed points: the anchor, the
# 중도인출 point, and the variants withdrawing to their caps, exhausting the account and at
# the longest cover, each kind of month the claims meet.
ALL_TWINS = (1, 9, 12, 13, 16)


def test_the_all_total_is_s_total_bit_for_bit(sec_model, tmp_path):
    """``claims(t, ALL)`` is ``VA_KR_S``'s ``claims(t)``, its chain of ``+``, to the last
    bit, and no order of its kinds can show.

    S totals its four kinds as a chain of ``+``, ``DEATH``, ``LAPSE``, ``ANNUITY`` then
    ``MATURITY``, not with ``sum``, so the total is the same on any Python, and here it
    is the same chain, a code of its own, ``ALL``, for S's ``kind=None``
    (``Projection.claims``, USLIB-SEC-PLAN.md R9).  At most two kinds are non-zero in a
    month (KRLIB-SEC-PLAN.md §6.9, *C*, *Codes*): the death and the surrender claims in the
    deferral, the annuity after it, the maturity 0 by construction; and two floats add to
    the same float in either order, so no order of the kinds can part from S's on any row
    the frame accepts.  So, in every month of every committed point's frame and the month
    after it, and of the twins of :data:`ALL_TWINS` (:func:`_variant_twins`): the kinds
    non-zero together are counted, the annuity never
    beside the death or the surrender claim and the maturity always 0, which is asserted,
    two in some month, so that the count is no vacuous one; the total is compared by
    ``float.hex`` with the row's own four kinds added in S's order, written out here; and
    on every twin with S's ``claims(t)`` itself, by ``float.hex``.  T1 compares the totals
    to 1e-9; this compares their bits.
    """
    total = _code(sec_model.Projection, "ALL")
    kinds = [_code(sec_model.Projection, kind) for kind in KINDS]
    assert kinds == list(range(4)) and total == 4, (kinds, total)
    found, counts = [], dict.fromkeys(range(5), 0)
    s, sec = _variant_twins(tmp_path, edits=SPLICE_EDITS,
                            table=_s_table_with_variants().loc[list(ALL_TWINS)])
    try:
        for model in (sec_model, sec):
            table = model.Data.model_point_table()
            for key, label in zip(point_keys(model), table.index):
                p = projection(model, key)
                sp = _point(s, label) if model is sec else None
                for t in range(p.proj_len() + 1):
                    death, lapse, annuity, maturity = (p.claims(t, kind) for kind in kinds)
                    counts[sum(v != 0.0 for v in (death, lapse, annuity, maturity))] += 1
                    if maturity != 0.0 or (annuity != 0.0 and (death != 0.0
                                                               or lapse != 0.0)):
                        found.append(f"{model.name} point {label}, t = {t}: the kinds "
                                     f"{(death, lapse, annuity, maturity)}")
                    chain = ((death + lapse) + annuity) + maturity
                    if p.claims(t, total).hex() != chain.hex():
                        found.append(f"{model.name} point {label}, t = {t}: "
                                     f"{p.claims(t, total)!r}, its kinds {chain!r}")
                    if sp is not None and t < sp.proj_len():
                        want = sp.claims(t)
                        if p.claims(t, total).hex() != float(want).hex():
                            found.append(f"twin {label}, t = {t}: {p.claims(t, total)!r},"
                                         f" S {want!r}")
                del p, sp
                if model is sec:
                    _release(model, key)
        assert counts[3] == counts[4] == 0 and counts[2] > 0 and counts[1] > 0, counts
        assert not found, found[:10]
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# The death claim past the largest float: S point 1 and its twin at a count of 1e305, which
# Data accepts, every other column as committed, so that the deaths times the death
# benefit pass the largest float in every month of the deferral (Term's C step's review,
# finding 3; JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*: a total is held at an
# infinite total).
INFINITE_COUNT = 1e305


def test_the_all_total_is_s_total_at_an_infinite_total(tmp_path):
    """Where the death claim passes the largest float, ``claims(t, ALL)`` is ``VA_KR_S``'s
    ``claims(t)``, an infinity, in every month of the frame.

    On the twin of S point 1 at :data:`INFINITE_COUNT`, and on S's point at the same count,
    the total is compared with S's ``claims(t)`` in every month by ``float.hex`` and by
    ``repr``, and the death claim must be infinite in some month, so that the case is the
    one it names.  The total adds no carried error, S's chain of ``+`` being no ``sum``,
    so that an infinite kind and the others give the infinity in either engine.  The
    compiled section holds the compiled chain on the same row.
    """
    table = _s_table().loc[[1]].assign(pols_if_init=INFINITE_COUNT)
    s, sec = _variant_twins(tmp_path, edits={}, table=table)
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
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each sex, on the anchor and its female twin, whose mortality the sex's row
# is read by; each fund set, on a point whose deferral its rung of the ladder admits, the
# anchor's 50/50, point 7's 70/30 and point 6's 80/20; each return path, the anchor's base,
# point 4's low and point 5's high; each crediting basis, the anchor's and point 10's; the
# GMAB on and off; and the numbers VA_KR_S reads with int, the ages, the term and the
# 중도인출's first year, written as floats, which Data reads by value: a fraction Data
# refuses (its rules), so the decodes meet none.
DECODED = [
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    (1, {"fund_set": "bond50_eq50"}), (7, {"fund_set": "bond70_eq30"}),
    (6, {"fund_set": "bond80_eq20"}),
    (1, {"scenario_id": "base"}), (4, {"scenario_id": "low"}), (5, {"scenario_id": "high"}),
    (1, {"crediting_basis": "decl_2026"}), (10, {"crediting_basis": "min_guar"}),
    (1, {"gmab": 1}), (3, {"gmab": 0}),
    (9, {"age_at_entry": 45.0, "pay_term": 10.0, "annuity_age": 62.0,
         "wd_start_year": 11.0}),
]

# The cells each decoded point is compared on, VA_KR_S's own, which read the text or the
# number themselves, and their decodes here, each against S's reading of the text.  The
# cells of a fund are compared at each fund of the point's set, of an age at every age the
# mortality table holds, and of a payout year at every year of the annuity factor.
DECODING_CELLS = ("sex", "fund_set", "scenario_id", "crediting_basis", "age_at_entry",
                  "pay_term", "annuity_age", "gmab_flag", "wd_start_year", "bond_floor",
                  "defer_years", "annuity_int_rate")
FUND_CELLS = ("fund_alloc", "fund_mgmt_fee", "fund_is_bond", "gross_return", "fund_growth")
AGE_CELLS = ("mort_rate_at_age", "ann_mort_rate_at_age")
YEAR_CELLS = ("decl_rate", "min_guar_rate", "credit_rate")


def _first_named(file, column):
    """The values of ``column`` of S's ``file``, in the order the file first names each."""
    return list(dict.fromkeys(pd.read_csv(model_path(TWIN).parent / file)[column]))


DECODES = {
    "sex_code": lambda s: ("M", "F").index(s.sex()),
    "fund_set_code": lambda s: _first_named(FUND, "fund_set").index(s.fund_set()),
    "scenario_code": lambda s: _first_named(RETURN, "scenario_id").index(s.scenario_id()),
    "basis_code": lambda s: sorted(_first_named(CREDIT, "basis")).index(
        s.crediting_basis()),
    "fund_count": lambda s: len(s.fund_ids()),
}


def test_every_decode_is_va_kr_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``VA_KR_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin,
    generated from it, into a copy of SEC's.  On each pair every cell of
    :data:`DECODING_CELLS` agrees exactly, in value and in type, the labels, the ladder's
    floor and the payout's rate among them; each decode of :data:`DECODES` is S's
    reading of the text, as an int: the sex's row, M 0 and F 1, the set's and the path's
    numbers their places in the order the fund and return tables first name each, the
    basis's its place among the crediting table's bases in their sorted order, and the
    set's size S's count of its funds; each number S reads with ``int``, the ages, the term
    and the 중도인출's first year, written as a float, is S's ``int`` of its column; the set's
    funds are S's, in S's order, ``fund_id(pos)`` S's ``pos``-th id and ``fund_ids()`` S's
    tuple as a list, and every cell of :data:`FUND_CELLS` is S's at each of them; the cells
    of :data:`AGE_CELLS` are S's at every age the mortality table holds, the sex's row of
    each array read at the age less the table's first; and the cells of
    :data:`YEAR_CELLS` S's at every year of the payout from 0 to the limiting age.  T1 and
    the splice see these through the cells that use them, at the values their points carry;
    this sees every value, on its own.
    """
    s_table = _s_table()
    rows = []
    for i, (base, changes) in enumerate(DECODED, start=1):
        row = s_table.loc[[base]].assign(**changes, policy_id=f"VA-8{i:05d}")
        row.index = pd.Index([i], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    s, sec = _variant_twins(tmp_path, edits={}, table=table)
    found = []
    try:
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
            ids = list(sp.fund_ids())
            if p.fund_ids() != ids or [p.fund_id(pos) for pos in range(len(ids))] != ids:
                found.append(f"{case}: the funds {p.fund_ids()!r}, S {ids!r}")
            for cell in FUND_CELLS:
                for j in ids:
                    want, got = sp.cells[cell](j), p.cells[cell](j)
                    if got != want or type(got) is not type(want):
                        found.append(f"{case}: {cell}({j}) is {got!r}, S {want!r}")
            for cell in AGE_CELLS:
                for age in range(first, last + 1):
                    want, got = sp.cells[cell](age), p.cells[cell](age)
                    if got != want or type(got) is not type(want):
                        found.append(f"{case}: {cell}({age}) is {got!r}, S {want!r}")
            for cell in YEAR_CELLS:
                for k in range(OMEGA - sp.annuity_age()):
                    want, got = sp.cells[cell](k), p.cells[cell](k)
                    if got != want or type(got) is not type(want):
                        found.append(f"{case}: {cell}({k}) is {got!r}, S {want!r}")
            del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    assert not found, found[:20]


# A set holding a fund whose id lies past fund_id_max, 7, the last id the compiled caches
# of a fund hold: the anchor's set with its 주식형 numbered 8, under a set of its own,
# FAR_SET, on the anchor's twin, its path setting fund 8 the 주식형's return, and the
# table a column for fund 8's opening value, blank on every point.  proj_len() refuses the
# point by name, before any of its funds is read; every other point projects.
FAR_SET = "bond50_eq8"
FAR_EDITS = {
    FUND: _with_rows([
        {"fund_set": FAR_SET, "fund_id": 1, "asset_class": "bond", "alloc": 0.50,
         "mgmt_fee": 0.0040, "label": "chaegwonhyeong"},
        {"fund_set": FAR_SET, "fund_id": 8, "asset_class": "equity", "alloc": 0.50,
         "mgmt_fee": 0.0060, "label": "jusikhyeong"}]),
    RETURN: _with_rows([{"scenario_id": s, "fund_id": 8, "gross_return": r}
                        for s, r in (("base", 0.03), ("low", -0.005), ("high", 0.0425))]),
}


def _far(table):
    """The table with a blank ``fund_pp_init_8`` column, and its first row, the anchor's
    twin, on :data:`FAR_SET`."""
    table = table.assign(fund_pp_init_8=np.nan)
    first = table.index[0]
    return _set("fund_set", [first], FAR_SET)(table)



def test_each_reader_refuses_a_key_outside_its_table_at_both_ends(sec_model, tmp_path):
    """Each table is held whole, and its one reader refuses a key outside it, by name, at
    both ends.

    ``Data`` holds the mortality table by sex and age from its first age, 15 as shipped,
    to its last, 120, padding nothing (:func:`test_the_mortality_array_is_held_from_the_
    table_s_first_age`), so nothing in it is NaN; the fund table by set and by each fund's
    position in its set, its ids beside it; and the return, lapse, 위험보험료 and
    crediting tables line by line.  None holds a cell no file does.

    And on the extract labelled otherwise than by position (:func:`_extract`), where a
    label read as ``idx + 1`` would name another point, each reader refuses a key outside
    its table before it reads it, at both ends, naming the point and the key: an attained
    age below the mortality table's first and past its last, in each of its two readers,
    which below the first would otherwise read the arrays held from their first age at a
    negative index; a position below the point's set's first and past its last,
    ``fund_id``; a fund the set does not hold, below its ids and past them, in each reader
    of a fund, and in the opening fund's on a point in force; a fund the path sets no
    return for; an attained age below the 위험보험료 table's first band; and a payout year
    below the crediting table's first band, -1, in both of its readers.  The bands run on
    from their last, and ``Data`` refuses a lapse table whose first band leaves policy
    year 1 uncovered, so no other end is reached.  And a set holding a fund past
    ``fund_id_max`` (:data:`FAR_SET`) is refused by ``proj_len()``, naming the point and
    the fund, the other points projecting.
    """
    data = sec_model.Data
    first, last = data.mort_age_first(), data.mort_age_last()
    assert (first, last) == (15, 120)
    for array in (data.mort_rate_array(), data.ann_mort_rate_array()):
        assert array.shape == (2, last - first + 1) and not np.isnan(array).any()
    sets = len(_first_named(FUND, "fund_set"))
    assert data.set_size().tolist() == [2] * sets
    for name in ("set_fund_id", "set_alloc", "set_mgmt_fee", "set_is_bond"):
        held = data.cells[name]()
        assert held.shape == (sets, 2) and not np.isnan(held.astype(float)).any(), name
    for name, file in (("return_line", RETURN), ("lapse_band", LAPSE),
                       ("risk_band", RISK), ("credit_band", CREDIT)):
        assert data.cells[f"{name}_count"]() == len(pd.read_csv(
            model_path(TWIN).parent / file)), name
    extract = _extract()
    anchor = extract.index[extract["policy_id"] == "VA-000001-M84"][0]
    model = mx.read_model(_sec_inputs(tmp_path / "extract", extract), name=_name("ends"))
    try:
        p = _point(model, anchor)
        position = list(extract.index).index(anchor)
        assert p.point_id() == anchor != point_keys(model)[position] + 1
        assert p.duration_mth_init() == 84 and p.fund_ids() == [1, 2]
        for cell in AGE_CELLS:
            for age in (first - 1, last + 1):
                _refused_exactly(lambda: p.cells[cell](age),
                                 f"point_id {anchor}: mort_table.csv has no rate at "
                                 f"attained age {age}")
            assert p.cells[cell](first) > 0.0 and p.cells[cell](last) == 1.0, cell
        for pos in (-1, 2):
            _refused_exactly(lambda: p.fund_id(pos),
                             f"point_id {anchor}: its fund set holds no fund at position "
                             f"{pos}")
        for j in (0, 3):
            for cell in ("fund_alloc", "fund_mgmt_fee", "fund_is_bond", "fund_pp_init"):
                _refused_exactly(lambda: p.cells[cell](j),
                                 f"point_id {anchor}: its fund set holds no fund {j}")
            _refused_exactly(lambda: p.gross_return(j),
                             f"point_id {anchor}: return_scenario.csv sets no return for "
                             f"fund {j} on its scenario_id")
        _refused_exactly(lambda: p.risk_prem_rate(first - 1),
                         f"point_id {anchor}: risk_prem_table.csv has no band at attained "
                         f"age {first - 1}")
        assert p.risk_prem_rate(first) > 0.0 and p.risk_prem_rate(last) > 0.0
        for cell in ("decl_rate", "min_guar_rate"):
            _refused_exactly(lambda: p.cells[cell](-1),
                             f"point_id {anchor}: crediting_table.csv has no band for its "
                             f"crediting_basis at year -1")
        del p
    finally:
        _release_all(model)
        model.close()
    far = _far(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "far", far, FAR_EDITS), name=_name("far"))
    try:
        label = far.index[0]
        _refused_exactly(_point(model, label).result_cf, _past_fund_max(label, 8, 7))
        assert len(_point(model, anchor).result_cf()) == 960 - 84
    finally:
        _release_all(model)
        model.close()


# The mortality table moved whole by MOVED_AGES, every age that far past any a frame reads
# and no gap in it, so that every frame refuses it by name before a rate of it is read: its
# arrays, asked directly, are held from the table's first age (KRLIB-SEC-PLAN.md §4,
# *Decided at M2*, after JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
MOVED_AGES = 2 ** 40


def _moved_mortality(table):
    """*mort_table.csv* with every age moved by :data:`MOVED_AGES`."""
    return table.assign(age=table["age"] + MOVED_AGES)


def test_the_mortality_array_is_held_from_the_table_s_first_age(sec_model, tmp_path):
    """``Data.mort_rate_array()`` and ``Data.ann_mort_rate_array()`` hold the table's ages
    alone, from its first, and pad nothing below it (KRLIB-SEC-PLAN.md §4, *Decided at
    M2*).

    Asked directly on the table moved whole by ``2**40`` (:data:`MOVED_AGES`), each is the
    shipped table's array, every rate in its place, where an array padded from age 0 asked
    for 16 TiB and raised an unnamed ``MemoryError``; ``Data.mort_age_first()`` is the
    shipped first age moved; and the first point's frame is refused by name, by the
    mortality reader, its whole message held.  The compiled model's arrays and the first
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
        assert data.mort_age_last() == shipped.mort_age_last() + MOVED_AGES
        for name in ("mort_rate_array", "ann_mort_rate_array"):
            np.testing.assert_array_equal(data.cells[name](), shipped.cells[name]())
        p = projection(model, point_keys(model)[0])
        _refused_exactly(p.result_cf, f"point_id {p.point_id()}: mort_table.csv has no "
                                      f"rate at attained age 40")
        del p
    finally:
        _release_all(model)
        model.close()


# Data's readers and checks, each a DataFrame or a path, which only the label accessors,
# the reports, the engine cell charge_rate and Data's own cells read.  Every other Data
# cell is a vector, an int or a float in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "mort_lines", "mort_table", "lapse_table",
           "lapse_rates", "fund_table", "fund_sets", "charge_table", "charge_rates",
           "risk_prem_table", "risk_prem_rates", "return_scenario", "return_rates",
           "crediting_table", "crediting_rates")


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
    each vector is of R5's kind, int64 for ages, months, terms, codes, flags, ids and keys,
    float64 for counts, amounts, rates and shares, as the table states it: a month held as
    a float64 reads the same numbers, and compiled reads a double through ``int()``,
    Python arithmetic, which neither C3 nor C5 sees.  Every cell is in the table, and every
    cell the table names is a cell.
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


# The charge table's lines, by the cell of Data that holds each: every line but the five
# years of commission, which comm_rates holds by year.
CHARGE_LINES = ("acq_charge", "maint_charge_in", "maint_charge_after", "other_charge",
                "gmdb_charge", "gmab_charge_asset", "gmab_charge_prem", "surr_charge",
                "surr_charge_cap", "annuity_charge", "fund_expense", "expense_acq",
                "expense_maint")


def test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code(sec_model):
    """The ``Data`` docstring's table of its vectors states each vector's shape and source,
    and the ``Projection`` docstring's *Codes* table each code's value, as the model holds
    them.

    The dtype column is held by the dtype test.  The Shape column must name, for every
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points,
    ``[point, pos]`` the points by the widest set's funds, ``[set]`` and ``[set, pos]`` the
    fund table's sets and their funds, ``[line]`` the return table's lines, ``[sex, age]``
    the two sexes by the mortality table's ages, its first to its last, ``[band]`` a band
    table's lines, ``[year]`` the five years of commission, and ``scalar`` an int or a
    float, and the vector must have that shape.  The From column must name only files
    ``Data`` reads and only columns or values of the table the vector reads; and where it
    names one column alone, as read, or ``0.0 where blank``, the vector must be that
    column, element by element, and where it names a charge line alone, the line's value.
    And the *Codes* table must list exactly the timings, the instants, the kinds and the
    total, each with the value the model's Reference of that name holds and the cell it is
    a code of.  A table the docutils build renders without a fault can still say what the
    model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    tables = {MORT: data.mort_lines(), LAPSE: data.lapse_table(),
              FUND: data.fund_table().reset_index(), CHARGE: data.charge_table(),
              RISK: data.risk_prem_table(), RETURN: data.return_scenario().reset_index(),
              CREDIT: data.crediting_table()}
    n, sets = len(table), len(_first_named(FUND, "fund_set"))
    width = int(data.set_size().max())
    ages = data.mort_age_last() - data.mort_age_first() + 1
    shapes = {"[point]": (n,), "[point, pos]": (n, width), "[set]": (sets,),
              "[set, pos]": (sets, width), "[line]": (len(tables[RETURN]),),
              "[sex, age]": (2, ages), "[year]": (5,), "scalar": ()}
    bands = {"lapse_band": LAPSE, "risk_band": RISK, "credit_band": CREDIT}
    files = {data.model_point_file, data.mort_table_file, data.lapse_table_file,
             data.fund_file, data.charge_file, data.risk_prem_file,
             data.return_scenario_file, data.crediting_file}
    found = []
    for name, (dtype, shape, came) in rows.items():
        value = data.cells[name]()
        band = next((file for prefix, file in bands.items() if name.startswith(prefix)),
                    None)
        if shape == "[band]" and band is not None:
            want_shape = (len(tables[band]),)
        else:
            want_shape = shapes.get(shape)
        if want_shape is None:
            found.append(f"{name}: the Shape {shape!r} is none this test knows")
        elif np.shape(value) != want_shape:
            found.append(f"{name}: the Shape {shape} is {want_shape}, the vector "
                         f"{np.shape(value)}")
        if not came:
            found.append(f"{name}: no From")
        named = re.findall(r"\*([\w.]+\.csv)\*", came)
        for file in named:
            if file not in files:
                found.append(f"{name}: From names {file}, which Data does not read")
        sources = {*named, band or (RETURN if name.startswith("return_line")
                                    else MORT if shape == "[sex, age]" else TABLE)}
        if shape.startswith("[point"):
            sources.add(TABLE)
        known = set()
        for source_file in sources - {None}:
            frame = table if source_file == TABLE else tables[source_file]
            known |= set(frame.columns) | {
                v for c in frame.columns if not pd.api.types.is_numeric_dtype(frame[c])
                for v in frame[c].dropna().unique() if isinstance(v, str)}
            if source_file == CHARGE:
                known |= set(frame.index)
        for column in re.findall(r"``(\w+)``", came):
            if column not in known and not column.startswith("fund_pp_init_"):
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"``(\w+)``(, 0\.0 where blank)?", came)
        if alone and shape == "[point]":
            cells = pd.to_numeric(table[alone.group(1)], errors="coerce")
            if not np.array_equal(value, cells.fillna(0.0).to_numpy(dtype=dtype)):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
        line = re.fullmatch(r"\*charge_table\.csv\*'s ``(\w+)``", came)
        if line and line.group(1) in CHARGE_LINES:
            if value != float(tables[CHARGE].at[line.group(1), "value"]):
                found.append(f"{name}: From {came!r}, and the value is not that line's")
    for name in CHARGE_LINES:
        if rows.get(name, [None, None, ""])[2] != f"*charge_table.csv*'s ``{name}``":
            found.append(f"{name}: no row reads it from its line")
    want = [float(tables[CHARGE].at[f"comm_yr{y}", "value"]) for y in range(1, 6)]
    if data.comm_rates().tolist() != want:
        found.append(f"comm_rates: {data.comm_rates().tolist()}, the lines {want}")
    proj_source = (model_path(SEC) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    codes = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = _references("Projection")
    names = [*TIMINGS, *INSTANTS, *KINDS, "ALL"]
    assert [c[0] for c in codes] == names, [c[0] for c in codes]
    for code, value, meaning in codes:
        cell = ("pols_if_at" if code in TIMINGS else "fund_pp_at" if code in INSTANTS
                else "claims")
        named = (meaning.startswith(f":func:`{cell}`")
                 or (code in INSTANTS[1:] and meaning.startswith("the same,")))
        if int(value) != refs[code] or not named:
            found.append(f"*Codes*: {code} {value} {meaning!r}, the model's {code} "
                         f"{refs[code]}, a code of {cell}")
    assert not found, found


def test_every_parameterless_cell_returns_a_python_number(sec_model):
    """Every parameterless cell but the reporting and engine ones returns a Python int,
    float or bool.

    R11: a ``Projection`` cell that reads a ``Data`` vector converts the element, ``int()``,
    ``float()`` or ``bool()``, so that modelx returns a Python number, as the compiled cell
    does, and not a numpy scalar, whose arithmetic and printing differ, and which C4
    compares as a kind of its own.  A conversion left out moves no number and still
    compiles, so it is asserted here: on every committed point, each parameterless cell
    outside :func:`kr_sec_support.reporting_cells` returns exactly an ``int``, a ``float``
    or a ``bool``; ``fund_ids``, an engine cell, a list of the set's ids, each an ``int``.
    """
    space = sec_model.Projection
    reporting = reporting_cells(SEC, space)
    names = sorted(name for name, cell in space.cells.items()
                   if not cell.parameters and name not in reporting)
    assert {"point_id", "sex_code", "fund_set_code", "fund_count", "scenario_code",
            "basis_code", "age_at_entry", "basic_prem_pp", "pay_term", "annuity_age",
            "gmab_flag", "addl_prem_ratio", "wd_ratio", "wd_start_year", "policy_count",
            "duration_mth_init", "prem_paid_pp_init", "wd_cum_pp_init",
            "annuity_ann_pp_init", "pols_annuitised_init", "av_pp_init",
            "loading_rate"} <= set(names)
    assert "fund_ids" in reporting and "fund_ids" not in names
    found = []
    for key in point_keys(sec_model):
        proj = projection(sec_model, key)
        for name in names:
            value = proj.cells[name]()
            if type(value) not in (int, float, bool):
                found.append(f"{key}: {name} {type(value).__name__}")
        ids = proj.fund_ids()
        if type(ids) is not list or any(type(j) is not int for j in ids):
            found.append(f"{key}: fund_ids {ids!r}")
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


# The cells each size of spec_sec.py sizes, by the parameters it is keyed by, read from the
# model's source; every other cell with a parameter takes t alone, but the engine cell
# charge_rate, of a charge line's name, which no size names.
SIZED_CELLS = {
    "k": {"decl_rate", "min_guar_rate", "credit_rate", "ann_surv"},
    "x": {"mort_rate_at_age", "ann_mort_rate_at_age", "risk_prem_rate"},
    "y": {"comm_rate"},
    "m": {"premium_mth_pp_pm", "addl_prem_pp_pm", "prem_pp_pm"},
    "j": {"fund_alloc", "fund_mgmt_fee", "fund_is_bond", "gross_return", "fund_growth",
          "fund_pp_init"},
    "pos": {"fund_id"},
    ("t", "timing"): {"pols_if_at", "av_pp_at"},
    ("t", "kind"): {"claims", "claim_pp", "pols_decr", "claims_from_av"},
    ("t", "j"): {"fund_pp"},
    ("t", "j", "timing"): {"fund_pp_at"},
    "line": {"charge_rate"},
}


def test_the_spec_sizes_each_cache_as_its_comment_derives():
    """``spec_sec.py`` gives each cache the size its comment derives from the contract.

    The spec check, C3, holds the compiled caches to the spec, and C4 at the contract's
    extremes holds the spec to the largest argument a projection reads; neither sees a
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References, and holds each size to the comment's
    derivation from them: ``t`` to ``12 * (omega_age_max - issue_age_min) +
    future_horizon_mth + 2``; ``m`` to ``12 * (omega_age_max - issue_age_min)``; ``k`` to
    ``omega_age_max - annuity_age_min``; ``x`` to ``omega_age_max``; ``y`` to
    ``omega_age_max - issue_age_min + 1``; ``j`` to ``fund_id_max + 1`` and ``pos`` to
    ``fund_id_max``.  The caches of ``t`` and a code or a fund share one inner width, 8,
    the codes' and the ids' alike, since gcc refuses two widths of one outer size and MSVC,
    which builds the Windows leg, accepts them (UKLIB-SEC-PLAN.md §6.3, *Record -- M8*),
    and the fund's 3-D cache the same width twice; and the codes are dense from 0, ints,
    the timings and the instants one numbering of 8, the kinds and the total of 5, as the
    caches index them.  A change to a bound or a size is derived again in the comment and
    here.  And each cell takes the parameters the comment sizes it by, read from the
    model's source (:data:`SIZED_CELLS`), and ``t`` every other cell with a parameter, so
    that a cell renamed off its cache is held here as well as by C3 on a build.  The return
    types the spec gives are the five labels', ``object``.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (omega_age_max - issue_age_min) + future_horizon_mth + 2",
                    "which is 12 * (omega_age_max - issue_age_min).",
                    "which is omega_age_max - annuity_age_min",
                    "which is omega_age_max.",
                    "which is omega_age_max - issue_age_min + 1",
                    "which is fund_id_max + 1", "which is fund_id_max."):
        assert formula in comment, formula
    spec = ast.literal_eval(source)["spaces"]["Projection"]
    sizes = spec["cells_param_size"]
    assert spec["cells"] == {name: {"return_type": "object"} for name in (
        "policy_id", "sex", "fund_set", "scenario_id", "crediting_basis")}, spec["cells"]
    proj, data = _references("Projection"), _references("Data")
    for names in ((*TIMINGS, *INSTANTS), (*KINDS, "ALL")):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    youngest, oldest = proj["issue_age_min"], proj["omega_age_max"]
    funds = proj["fund_id_max"]
    assert all(type(proj[n]) is int for n in ("issue_age_min", "omega_age_max",
                                              "annuity_age_min", "fund_id_max"))
    months = 12 * (oldest - youngest)
    t = months + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS) + len(INSTANTS), len(KINDS) + 1, funds + 1)
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     ("t", "j"): (t, width), ("t", "j", "timing"): (t, width, width),
                     "j": funds + 1, "pos": funds, "m": months,
                     "k": oldest - proj["annuity_age_min"], "x": oldest,
                     "y": oldest - youngest + 1}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).update(size[1:])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width) == (1382, 8)
    source = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    taking = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and node.args.args:
            params = tuple(a.arg for a in node.args.args)
            key = params[0] if len(params) == 1 else params
            taking.setdefault(key, set()).add(node.name)
    assert {key: names for key, names in taking.items() if key != "t"} == SIZED_CELLS, (
        taking)
    assert set(taking) - {"line"} == set(sizes), (set(taking), set(sizes))
    for key in ("k", "x", "y", "m", "j", "pos"):
        assert all(name in comment for name in SIZED_CELLS[key]), SIZED_CELLS[key]


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: the deepest call the contract allows,
    at the closing time of the longest frame, from 15 to the terminal age, 1,260 months,
    the withdrawals to date and the strike, needs the limit the comment states in the
    export, every cell the last month and the closing time read bisected, and the reports
    and checks the sample runs in ascending ``t`` less, from a script's top level
    (measured at M18).  The limit is four times the first, rounded up to the thousand. No
    build can tell a lower limit above the reports' need: a limit of 1,000 builds the same
    model.  So this holds the limit, read from the sample's code, to the value derived
    from its comment's need, and holds the call before the import of the export.  A change
    to the need is measured again and written in the comment.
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


# What the C step's Data cannot hold, or a cell cannot take, as (case, the table's edit, the
# call, its arguments, the message): a point_id that is not a whole number below 2**53,
# which Data.point_id refuses when a refusal first names a point, here a point past its
# frame; a timing, an instant and a kind no cell takes, inside the caches' width, each
# refused by the cell, as VA_KR_S's are, ValueError and its message: an instant, 4, which
# the count refuses, a timing, 0, which the account refuses, and a kind, 5, past the total,
# which the claims refuse, naming it.  The point moved past its frame is the anchor in its
# last month, point 8, moved to policy month 960, the end of its frame.
NOT_HELD_POINT = _label(_committed(), "derived", 1, 959)


def _past_its_frame(table):
    """The committed table with :data:`NOT_HELD_POINT` moved to the end of its frame."""
    return _set("duration_mth", [NOT_HELD_POINT], 960)(table)


NOT_HELD = [
    ("a label with a fraction",
     lambda t: _past_its_frame(t).rename(index={NOT_HELD_POINT: NOT_HELD_POINT + 0.5}),
     "result_cf", (), f"model_point_table_sec.csv: point_id must be a whole number; "
                      f"[{NOT_HELD_POINT + 0.5}] is not"),
    ("a label of 2**53", lambda t: _past_its_frame(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"model_point_table_sec.csv: point_id must be below 2**53 in size; [{2 ** 53}] is "
     f"not"),
    ("an instant the count does not take", None, "pols_if_at", (0, 4), "invalid timing"),
    ("a timing the account does not take", None, "av_pp_at", (0, 0), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, 5), "unknown kind 5"),
]


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole
    number, or is ``2**53`` or more in size, naming every such label, when a refusal first
    names a point: here the anchor in its last month moved past its frame, a refusal of
    ``proj_len()``'s, which meets the label's own first.  A projection that names no point
    reads no label, and runs.  And a timing, an instant or a kind no cell takes is refused
    by the cell, as ``VA_KR_S``'s are (:data:`NOT_HELD`), on point 1: an instant the count
    does not take, a timing the account does not take, each inside the caches' width of 8,
    and the kind 5, past the total, inside it too, ``VA_KR_S``'s own message naming it;
    compiled, a code past a cache raises ``IndexError`` instead, which the compiled refusal
    test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        keys = point_keys(model)
        position = list(_committed().index).index(NOT_HELD_POINT)
        p = projection(model, keys[position] if edit is not None else keys[0])
        _refused_exactly(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[0]).result_cf()) == 960
        del p
    finally:
        _release_all(model)
        model.close()


def _rates_at(rate):
    """An edit of the crediting table that credits ``rate`` on the representative basis in
    every year: its declared rate, and every band's floor, at ``rate``, so that
    ``Max[공시이율, 최저보증이율]`` is ``rate`` throughout."""
    def edit(table):
        at = table["basis"] == "decl_2026"
        return table.assign(decl_rate=table["decl_rate"].where(~at, rate),
                            min_guar_rate=table["min_guar_rate"].where(~at, rate))
    return edit


# A power an input the model accepts pushes past the largest float: a declared rate and a
# floor a little above -1, -0.9999999, which the crediting table accepts, every rate above
# -1 being one, take the annuity factor's discount v past 1e7, and v to the power of a
# payout of 44 years or more past it, in the factor's sum: the anchor's payout, from 60 to
# 120, runs 60 years.  Python's float power raises OverflowError past the largest float,
# where C's pow gives an infinity, so the factor calls Python's own power where its power
# is infinite from a finite base, and raises the platform's message in both engines
# (USLIB-SEC-PLAN.md, *Record -- M22*).  The report meets it at the 연금개시, the annuity
# struck there.  No other power of the model can pass the largest float at an accepted
# input: a fund's growth, its income and its fee take a monthly root of 1 + i, i above -1,
# and the monthly rates of decrement a root of 1 - q, q from 0 to 1.
OVERFLOWS = [
    ("the annuity factor's discount past the largest float", -0.9999999, 1,
     "annuity_factor", (), "result_cf"),
]


@pytest.mark.parametrize("case, rate, s_point, cell, args, report", OVERFLOWS,
                         ids=[c[0] for c in OVERFLOWS])
def test_a_power_past_the_largest_float_raises_python_s_overflow(tmp_path, case, rate,
                                                                 s_point, cell, args,
                                                                 report):
    """Each power an accepted input pushes past the largest float raises what ``VA_KR_S``
    raises: Python's ``OverflowError``, on the twin of the S point, through the same call,
    and its report does what S's does (:data:`OVERFLOWS`), S and this model each read on
    the same crediting table, the representative basis crediting the case's rate.  The
    compiled refusal test holds the compiled model, whose C power gives an infinity there,
    to the same.
    """
    edits = {CREDIT: _rates_at(rate)}
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits),
                      name=_name("overflow_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _committed(), edits),
                        name=_name("overflow"))
    try:
        outcomes = []
        for proj in (_point(s, s_point), _row(sec, "twin", s_point, 0)):
            for call in (lambda: proj.cells[cell](*args), proj.cells[report]):
                try:
                    call()
                    outcomes.append("returned")
                except Exception as err:            # the outcome compared
                    outcomes.append(_raised(err))
        assert outcomes[0].startswith("OverflowError"), outcomes
        assert outcomes[2:] == outcomes[:2], outcomes
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


def _infinite_rate():
    """An annuity rate of infinity: the formula a test puts in place of
    ``annuity_int_rate``'s, read in the Space's namespace, S's and this model's alike."""
    return float("inf")


def _nan_rate():
    """An annuity rate of NaN, in place of ``annuity_int_rate``'s."""
    return float("nan")


# The power of M22's form, from a base that is not finite, which no accepted input gives,
# Data refusing a rate that is not finite: so the annuity rate is replaced, as (case, the
# S point, the formula of annuity_int_rate in both models): an infinite rate, whose
# discount's base is 0 and its powers 0 past the first; a rate of NaN, whose base and
# powers are NaN.  Python's power of a base that is not finite raises nothing, so the
# factor must return what Python's arithmetic gives, and not raise: M22's finite-base half
# (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*), without which
# it would raise the float Python's power returns, which is no exception, a TypeError.
INFINITE_BASES = [
    ("the annuity factor from a base of 0, an infinite rate", 1, _infinite_rate),
    ("the annuity factor from a base of NaN", 1, _nan_rate),
]


@pytest.mark.parametrize("case, s_point, formula", INFINITE_BASES,
                         ids=[c[0] for c in INFINITE_BASES])
def test_a_power_from_a_base_not_finite_returns_what_s_returns(case, s_point, formula):
    """The annuity factor's power, written in M22's form, returns ``VA_KR_S``'s value from
    a base that is not finite, and raises nothing (:data:`INFINITE_BASES`).

    No accepted input gives such a base, so the annuity rate is replaced, in both models,
    each read afresh, and the factor on the twin is S's on its S point, by ``repr``, 1.0
    from a base of 0 and NaN from a base of NaN, where without M22's finite-base half the
    cell would raise.
    """
    s = mx.read_model(model_path(TWIN), name=_name("infinite_s"))
    sec = mx.read_model(model_path(SEC), name=_name("infinite"))
    try:
        values = []
        for model in (s, sec):
            model.Projection.cells["annuity_int_rate"].formula = formula
        for proj in (_point(s, s_point), _point(sec, s_point)):
            try:
                values.append(("ok", repr(proj.annuity_factor())))
            except Exception as err:            # the outcome compared
                values.append(("raised", _raised(err)))
        assert values[0] == values[1] and values[0][1] in ("1.0", "nan"), values
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# Tables on which every vector's element differs from every other the reader could take in
# its place, each reachable value distinct (Term's C step's review, finding 5: an array is
# held on inputs that move it): the shipped fund table gives fund 1 and fund 2 the same fee
# in every set, and every set the same funds in the same order; the shipped return table
# gives both funds of a path the same return; the crediting table gives both bases the
# same bands and floors, in their sorted order, each basis's lines together; and the risk
# table its last two bands the same rate.  So each set's funds here are written in an
# order of their own, the 50/50 set's 주식형 first, each fund's fee in each set its own;
# each path's two funds earn apart, and the low path's lines come 주식형 first; the
# crediting table's bases come out of their sorted order, their lines interleaved, with a
# third basis, a_basis, sorted first and written second, so that the bases numbered by
# their first appearance are each another's, every band starting, declaring and flooring
# apart, a_basis's floor above its declared rate from its seventh year (M18's review,
# finding 6); and every band of the risk table holds its own rate.  The two charge lines
# that ship at 0 are the splice's, under which the 부가보험료's three charges sum to
# another float in another order (finding 4).
FUNDS_APART = [("bond50_eq50", 2, "equity", 0.50, 0.0061),
               ("bond50_eq50", 1, "bond", 0.50, 0.0041),
               ("bond70_eq30", 1, "bond", 0.70, 0.0042),
               ("bond70_eq30", 2, "equity", 0.30, 0.0062),
               ("bond80_eq20", 1, "bond", 0.80, 0.0043),
               ("bond80_eq20", 2, "equity", 0.20, 0.0063)]
RETURNS_APART = [("base", 1, 0.031), ("base", 2, 0.029), ("low", 2, -0.006),
                 ("low", 1, -0.004), ("high", 1, 0.041), ("high", 2, 0.044)]
BANDS_APART = [("min_guar", 0, 0.0, 0.012), ("a_basis", 0, 0.0291, 0.0137),
               ("decl_2026", 0, 0.0253, 0.011), ("min_guar", 6, 0.0, 0.0085),
               ("decl_2026", 4, 0.0247, 0.008), ("a_basis", 7, 0.0291, 0.0313),
               ("decl_2026", 11, 0.0251, 0.0055), ("min_guar", 13, 0.0, 0.0045),
               ("a_basis", 15, 0.0291, 0.0061)]
RISK_APART = [(15, 0.000041), (30, 0.000056), (40, 0.000081), (50, 0.000096),
              (60, 0.000111), (70, 0.000125)]


def _lines_apart(columns, lines):
    """An edit that writes ``lines`` over a table's ``columns``, each line's provenance the
    table's first line's."""
    def edit(table):
        first = table["provenance"].iloc[0]
        return pd.DataFrame([{**dict(zip(columns, line)), "provenance": first}
                             for line in lines])
    return edit


APART_EDITS = {
    CHARGE: _charge_lines,
    FUND: lambda t: _lines_apart(("fund_set", "fund_id", "asset_class", "alloc",
                                  "mgmt_fee"), FUNDS_APART)(t).assign(
        label=lambda f: f["asset_class"].map({"bond": "chaegwonhyeong",
                                              "equity": "jusikhyeong"})),
    RETURN: _lines_apart(("scenario_id", "fund_id", "gross_return"), RETURNS_APART),
    CREDIT: _lines_apart(("basis", "dur_from", "decl_rate", "min_guar_rate"), BANDS_APART),
    RISK: _lines_apart(("age_from", "rate"), RISK_APART),
}

# Four twins that between them hold each set, path, basis and sex the moved tables hold:
# the anchor, the 50/50 set on the base path and the declared basis, male; point 7, the
# 70/30 set, female, moved to the low path; point 10, the 80/20 set on the floor's basis,
# female, moved to the high path; and point 6, the 80/20 set, male, moved to a_basis.
# Each path is accepted on any set.  And the anchor restated in force at 84, on the 50/50
# set written 주식형 first, so that its funds open apart, each from its own column, on a
# set written out of its ids' order (M18's review, finding 6).
APART_TWINS = {1: {}, 7: {"scenario_id": "low"}, 10: {"scenario_id": "high"},
               6: {"crediting_basis": "a_basis"}}
APART_DERIVED = ((1, 84),)


def test_each_table_vector_is_s_reading_on_tables_that_move_it(tmp_path):
    """Each fund, return, band and charge vector is the file's, element by element, on
    tables whose values differ wherever a reader could take one for another, and the twins
    are ``VA_KR_S``'s there.

    On the tables of :data:`APART_EDITS`: each set's funds are held in the file's order
    with each fund's id, allocation, fee and 채권형 flag at its position; each return line
    holds its path's number, its fund and its return; each crediting band its basis's
    number, its start, its declared rate and its floor, in the file's order, the bases
    numbered in their sorted order, which the file's order is not; and each risk band its
    start and its rate.  And on S's points, the twins of four that hold each set, path,
    basis and sex between them (:data:`APART_TWINS`), each numbering its basis in the
    bases' sorted order, and the anchor restated in force on a set written out of its ids'
    order (:data:`APART_DERIVED`) are S's points in every cell T1 and T2 compare, to 1e-9
    relative, their residuals at their floors (:func:`_compare`), the funds, the returns,
    the fees, the declared rates and floors of each year and the risk premium of each age
    among them; each row's declared rate, floor and crediting rate at every payout year of
    the annuity factor, which no formula reads past the first year and C4's ``also`` asks,
    are S's by ``float.hex``, so that a scan of the interleaved bands that stops at
    another basis's line takes an earlier band; and each row's 부가보험료 rate,
    ``loading_rate()``, is S's chain of its three charges by ``float.hex``, which the
    charges added in another order are not on these lines.  So a vector filled in another
    set's, fund's, path's or basis's order, a basis numbered or a band scanned in the
    file's order, a fund opened by the set's ids in another order than the file's, or the
    charges chained in another order, which the shipped tables cannot tell, fails here.
    """
    table = pd.concat([_s_table().loc[[p]].assign(**changes)
                       for p, changes in APART_TWINS.items()])
    s, sec = _variant_twins(tmp_path, edits=APART_EDITS, table=table,
                            derived=APART_DERIVED)
    try:
        data = sec.Data
        sets = list(dict.fromkeys(f for f, *_ in FUNDS_APART))
        for code, name in enumerate(sets):
            lines = [line for line in FUNDS_APART if line[0] == name]
            assert data.set_size()[code] == len(lines), name
            for pos, (_, j, kind, alloc, fee) in enumerate(lines):
                assert (data.set_fund_id()[code, pos], data.set_alloc()[code, pos],
                        data.set_mgmt_fee()[code, pos], data.set_is_bond()[code, pos]) == (
                    j, alloc, fee, kind == "bond"), (name, pos)
        paths = list(dict.fromkeys(p for p, *_ in RETURNS_APART))
        assert [(paths[c], j, r) for c, j, r in zip(
            data.return_line_scenario().tolist(), data.return_line_fund().tolist(),
            data.return_line_rate().tolist())] == RETURNS_APART
        bases = sorted({line[0] for line in BANDS_APART})
        assert [(bases[b], f, d, g) for b, f, d, g in zip(
            data.credit_band_basis().tolist(), data.credit_band_from().tolist(),
            data.credit_band_decl().tolist(), data.credit_band_floor().tolist())] == (
            BANDS_APART)
        assert list(zip(data.risk_band_from().tolist(),
                        data.risk_band_rate().tolist())) == RISK_APART
        assert [line[0] for line in BANDS_APART[:3]] != bases, BANDS_APART
        loading = (data.acq_charge() + data.maint_charge_in()) + data.other_charge()
        later = (data.other_charge() + data.acq_charge()) + data.maint_charge_in()
        assert loading.hex() != later.hex(), (loading, later)
        policies = dict(zip(s.Data.model_point_table()["policy_id"],
                            s.Data.model_point_table().index))
        rows = data.model_point_table()
        found, seen, restated = [], set(), []
        for key, label in zip(point_keys(sec), rows.index):
            month = int(rows.at[label, "source_mth"])
            sp = _point(s, policies[rows.at[label, "source_policy_id"]])
            p = projection(sec, key)
            sweep(sp)
            seen.add((p.fund_set(), p.scenario_id(), p.crediting_basis(), p.sex()))
            restated += [label] if month else []
            if p.basis_code() != bases.index(p.crediting_basis()):
                found.append(f"row {label}: basis_code {p.basis_code()}")
            if p.loading_rate().hex() != sp.loading_rate().hex():
                found.append(f"row {label}: loading_rate {p.loading_rate()!r}, S "
                             f"{sp.loading_rate()!r}")
            for k in range(int(sp.omega_age) - sp.annuity_age()):
                for name in YEAR_CELLS:
                    have, want = p.cells[name](k), sp.cells[name](k)
                    if have.hex() != float(want).hex():
                        found.append(f"row {label}: {name}({k}) {have!r}, S {want!r}")
            found += [f"row {label}: {line}"
                      for line in _compare(sp, p, month,
                                           SPLICE_EXEMPT if month else FUTURE_EXEMPT)]
            del sp, p
            _release(sec, key)
        assert not found, found[:10]
        assert len(restated) == len(APART_DERIVED), restated
        assert {x[0] for x in seen} == set(sets) and {x[1] for x in seen} == set(paths)
        assert {x[2] for x in seen} == set(bases) and {x[3] for x in seen} == {"M", "F"}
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
    model as M17 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-10 relative, floored at 1e-10 of
    the column's own magnitude (``kr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py VA_KR_SEC
    --check`` runs the same comparison from the command line.  Until the freeze, the block
    below is empty, and the test says so.
    """
    if not FINGERPRINT:
        pytest.fail("VA_KR_SEC's fingerprint is not frozen: run python "
                    "tools/gen_sec_fingerprint.py VA_KR_SEC in a commit of its own")
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# VA_KR_SEC's fingerprint, frozen from the model as M17 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: VA_KR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 960, "months": (0, 239, 479, 719, 959),
        "result_cf": {
            "pols_if": (99.61224238850247, 1.0, (
                1.0, 0.09327222647440458, 0.07106468619473945, 0.012250490093930649,
                9.165242731171505e-08)),
            "premiums": (15215257.479666164, 300000.0, (
                300000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (310883.370340028, 1986.8487601809618, (
                27.860533600121418, 1866.770324187968, 0.0, 0.0, 0.0)),
            "claims_lapse": (11077101.663174227, 69275.25472998637, (
                0.0, 28329.632151735146, 0.0, 0.0, 0.0)),
            "claims_annuity": (5759786.331199155, 200728.5776812762, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (598836.7271655074, 303000.0, (
                303000.0, 279.81667942321377, 213.19405858421834, 36.751470281791946,
                0.00027495728193514514)),
            "commissions": (617364.0994934881, 40200.0, (
                40200.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3148714.711706238, 249787.94907916224, (
                -43227.86053360015, -30476.219155346327, -213.19405858421834,
                -36.751470281791946, -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (99.61224238850247, 1.0, (
                1.0, 0.09327222647440458, 0.07106468619473945, 0.012250490093930649,
                9.165242731171505e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.1041028463149758, 0.00029445984627048837, (
                9.286844533373806e-05, 4.2538800576797724e-05, 0.00016715908171461422,
                0.00019134905725238185, 9.202371836005994e-09)),
            "pols_lapse": (0.8958970712349688, 0.02700152245035668, (
                0.02700152245035668, 0.0006455580297704337, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (98.61224238850247, 0.9729056091043096, (
                0.9729056091043096, 0.09258412964405735, 0.07089752711302484,
                0.012059141036678267, 0.0)),
            "pols_annuity_oblig": (2.656646156565451, 0.09258412964405735, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    2: {"rows": 960, "months": (0, 239, 479, 719, 959),
        "result_cf": {
            "pols_if": (104.32371547691697, 1.0, (
                1.0, 0.09471686372968699, 0.07839951951818303, 0.023594932201872282,
                7.497261446576754e-06)),
            "premiums": (15235356.694095906, 300000.0, (
                300000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (223369.24902879243, 1405.2481473219093, (
                21.092134187816747, 1322.325375018243, 0.0, 0.0, 0.0)),
            "claims_lapse": (11130253.171755282, 69314.65528997575, (
                0.0, 28772.382887830718, 0.0, 0.0, 0.0)),
            "claims_annuity": (6068723.060698566, 188667.84551725615, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (612971.1464307508, 303000.0, (
                303000.0, 284.15059118906095, 235.19855855454907, 70.78479660561685,
                0.022491784339730262)),
            "commissions": (617550.5079381823, 40200.0, (
                40200.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3417510.441755667, 249806.75547593477, (
                -43221.09213418781, -30378.85885403802, -235.19855855454907,
                -70.78479660561685, -0.022491784339730262)),
        },
        "result_pols": {
            "pols_if": (104.32371547691697, 1.0, (
                1.0, 0.09471686372968699, 0.07839951951818303, 0.023594932201872282,
                7.497261446576754e-06)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.10240029967232162, 0.00029447984770640485, (
                7.030711395938916e-05, 3.0132327848102425e-05, 0.0001263013531388954,
                0.00025220681812137765, 5.222046724945777e-07)),
            "pols_lapse": (0.8975927252709043, 0.027002131697232104, (
                0.027002131697232104, 0.0006556471580493464, 0.0, 0.0, 0.0)),
            "pols_maturity": (6.975056774082177e-06, 6.975056774082177e-06, (
                0.0, 0.0, 0.0, 0.0, 6.975056774082177e-06)),
            "pols_if_aft_decr": (103.32371547691697, 0.9729275611888085, (
                0.9729275611888085, 0.09403108424378954, 0.07827321816504412,
                0.023342725383750904, 0.0)),
            "pols_annuity_oblig": (3.024620373483736, 0.09403108424378954, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    3: {"rows": 960, "months": (0, 239, 479, 719, 959),
        "result_cf": {
            "pols_if": (99.61224238850247, 1.0, (
                1.0, 0.09327222647440458, 0.07106468619473945, 0.012250490093930649,
                9.165242731171505e-08)),
            "premiums": (15215257.479666164, 300000.0, (
                300000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (322470.6465680625, 2110.4104026153545, (
                27.860533600121418, 1987.5352418892526, 0.0, 0.0, 0.0)),
            "claims_lapse": (11577514.157092683, 72072.10221613807, (
                0.0, 30162.329860169186, 0.0, 0.0, 0.0)),
            "claims_annuity": (6132397.848133796, 213714.09060157606, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (598836.7271655074, 303000.0, (
                303000.0, 279.81667942321377, 213.19405858421834, 36.751470281791946,
                0.00027495728193514514)),
            "commissions": (617364.0994934881, 40200.0, (
                40200.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-4033325.998787371, 249787.94907916224, (
                -43227.86053360015, -32429.68178148165, -213.19405858421834,
                -36.751470281791946, -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (99.61224238850247, 1.0, (
                1.0, 0.09327222647440458, 0.07106468619473945, 0.012250490093930649,
                9.165242731171505e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.1041028463149758, 0.00029445984627048837, (
                9.286844533373806e-05, 4.2538800576797724e-05, 0.00016715908171461422,
                0.00019134905725238185, 9.202371836005994e-09)),
            "pols_lapse": (0.8958970712349688, 0.02700152245035668, (
                0.02700152245035668, 0.0006455580297704337, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (98.61224238850247, 0.9729056091043096, (
                0.9729056091043096, 0.09258412964405735, 0.07089752711302484,
                0.012059141036678267, 0.0)),
            "pols_annuity_oblig": (2.656646156565451, 0.09258412964405735, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    4: {"rows": 960, "months": (0, 239, 479, 719, 959),
        "result_cf": {
            "pols_if": (99.61224238850247, 1.0, (
                1.0, 0.09327222647440458, 0.07106468619473945, 0.012250490093930649,
                9.165242731171505e-08)),
            "premiums": (15215257.479666164, 300000.0, (
                300000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (291252.63764722634, 1661.351363543013, (
                27.860533600121418, 1531.396820764718, 0.0, 0.0, 0.0)),
            "claims_lapse": (9175159.494387388, 66575.65617268252, (
                0.0, 16757.924944437997, 0.0, 0.0, 0.0)),
            "claims_annuity": (4725015.370982677, 164666.80539902239, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (598836.7271655074, 303000.0, (
                303000.0, 279.81667942321377, 213.19405858421834, 36.751470281791946,
                0.00027495728193514514)),
            "commissions": (617364.0994934881, 40200.0, (
                40200.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-192370.85001012357, 249787.94907916224, (
                -43227.86053360015, -18569.13844462593, -213.19405858421834,
                -36.751470281791946, -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (99.61224238850247, 1.0, (
                1.0, 0.09327222647440458, 0.07106468619473945, 0.012250490093930649,
                9.165242731171505e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.1041028463149758, 0.00029445984627048837, (
                9.286844533373806e-05, 4.2538800576797724e-05, 0.00016715908171461422,
                0.00019134905725238185, 9.202371836005994e-09)),
            "pols_lapse": (0.8958970712349688, 0.02700152245035668, (
                0.02700152245035668, 0.0006455580297704337, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (98.61224238850247, 0.9729056091043096, (
                0.9729056091043096, 0.09258412964405735, 0.07089752711302484,
                0.012059141036678267, 0.0)),
            "pols_annuity_oblig": (2.656646156565451, 0.09258412964405735, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 960, "months": (0, 239, 479, 719, 959),
        "result_cf": {
            "pols_if": (99.61224238850247, 1.0, (
                1.0, 0.09327222647440458, 0.07106468619473945, 0.012250490093930649,
                9.165242731171505e-08)),
            "premiums": (15215257.479666164, 300000.0, (
                300000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (340853.5912938956, 2364.3492089587417, (
                27.860533600121418, 2246.5312037503672, 0.0, 0.0, 0.0)),
            "claims_lapse": (11899795.252122406, 70247.5854746135, (
                0.0, 34092.78677457394, 0.0, 0.0, 0.0)),
            "claims_annuity": (6931511.366082143, 241563.20003724805, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (598836.7271655074, 303000.0, (
                303000.0, 279.81667942321377, 213.19405858421834, 36.751470281791946,
                0.00027495728193514514)),
            "commissions": (617364.0994934881, 40200.0, (
                40200.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-5173103.556491278, 249787.94907916224, (
                -43227.86053360015, -36619.13465774753, -213.19405858421834,
                -36.751470281791946, -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (99.61224238850247, 1.0, (
                1.0, 0.09327222647440458, 0.07106468619473945, 0.012250490093930649,
                9.165242731171505e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.1041028463149758, 0.00029445984627048837, (
                9.286844533373806e-05, 4.2538800576797724e-05, 0.00016715908171461422,
                0.00019134905725238185, 9.202371836005994e-09)),
            "pols_lapse": (0.8958970712349688, 0.02700152245035668, (
                0.02700152245035668, 0.0006455580297704337, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (98.61224238850247, 0.9729056091043096, (
                0.9729056091043096, 0.09258412964405735, 0.07089752711302484,
                0.012059141036678267, 0.0)),
            "pols_annuity_oblig": (2.656646156565451, 0.09258412964405735, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    6: {"rows": 780, "months": (0, 194, 389, 584, 779),
        "result_cf": {
            "pols_if": (110.3415098744934, 1.0, (
                1.0, 0.19957025057188882, 0.1214453038616801, 0.01188586181050574,
                2.1606240717341476e-07)),
            "premiums": (16885244.645981915, 500000.0, (
                500000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (464199.7774936508, 5168.69018177883, (
                159.22605732043849, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (8933902.96264777, 118965.09043785506, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (9016322.438357819, 366579.104515449, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (631024.5296234802, 303000.0, (
                303000.0, 598.7107517156664, 364.3359115850403, 35.65758543151722,
                0.0006481872215202443)),
            "commissions": (512922.4437105651, 33500.0, (
                33500.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2673127.5058513656, 450530.26132647716, (
                163340.77394267957, -598.7107517156664, -364.3359115850403,
                -35.65758543151722, -0.0006481872215202443)),
        },
        "result_pols": {
            "pols_if": (110.3415098744934, 1.0, (
                1.0, 0.19957025057188882, 0.1214453038616801, 0.01188586181050574,
                2.1606240717341476e-07)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.23417267389664315, 0.0006941627741591014, (
                0.00031845211464087697, 0.00022099043351093533, 0.0006091081315465915,
                0.00027073330019520723, 2.1693769264069974e-08)),
            "pols_lapse": (0.7658271317347183, 0.02699543078212169, (
                0.02699543078212169, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (1.9436863790934479e-07, 1.9436863790934479e-07, (
                0.0, 0.0, 0.0, 0.0, 1.9436863790934479e-07)),
            "pols_if_aft_decr": (109.34150987449338, 0.9726861171032374, (
                0.9726861171032374, 0.1993492601383779, 0.12083619573013352,
                0.011615128510310532, 0.0)),
            "pols_annuity_oblig": (5.2145573835154835, 0.21200969565610248, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    7: {"rows": 864, "months": (0, 215, 431, 647, 863),
        "result_cf": {
            "pols_if": (125.3650854098772, 1.0, (
                1.0, 0.18027088547846712, 0.13974494604999665, 0.03451022468596753,
                1.4736657203684124e-05)),
            "premiums": (6789253.776322805, 200000.0, (
                200000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (90436.65339370797, 821.5981399366108, (
                25.141970982289763, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (4053021.5426593143, 47807.80778961075, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (3543677.8586105844, 110167.83268971632, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (676095.2562296316, 303000.0, (
                303000.0, 540.8126564354013, 419.23483814998997, 103.5306740579026,
                0.04420997161105237)),
            "commissions": (205697.6571615626, 13400.0, (
                13400.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1779675.1917319947, 178570.6830521056, (
                -116425.14197098228, -540.8126564354013, -419.23483814998997,
                -103.5306740579026, -0.04420997161105237)),
        },
        "result_pols": {
            "pols_if": (125.3650854098772, 1.0, (
                1.0, 0.18027088547846712, 0.13974494604999665, 0.03451022468596753,
                1.4736657203684124e-05)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.19488160446842515, 0.000578831163881028, (
                0.00012570985491144882, 7.884221090257938e-05, 0.0003283561152646282,
                0.00044571812432287475, 1.026448297628531e-06)),
            "pols_lapse": (0.8051046853226688, 0.027000635599938247, (
                0.027000635599938247, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (1.3710208906055592e-05, 1.3710208906055592e-05, (
                0.0, 0.0, 0.0, 0.0, 1.3710208906055592e-05)),
            "pols_if_aft_decr": (124.3650854098772, 0.9728736545451503, (
                0.9728736545451503, 0.18019204326756455, 0.13941658993473202,
                0.034064506561644656, 0.0)),
            "pols_annuity_oblig": (5.94520998539549, 0.18482800217993972, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    8: {"rows": 1020, "months": (0, 254, 509, 764, 1019),
        "result_cf": {
            "pols_if": (93.7868477905481, 1.0, (
                1.0, 0.08518479457729597, 0.04976939582485088, 0.010120289990204038,
                6.013268308123722e-08)),
            "premiums": (30478486.38442781, 600000.0, (
                600000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (602383.2175872009, 3076.1986367972063, (
                39.570345123718376, 2836.198931386345, 0.0, 0.0, 0.0)),
            "claims_lapse": (27223406.266247433, 155440.50864181382, (
                0.0, 56396.765960335084, 0.0, 0.0, 0.0)),
            "claims_annuity": (8922998.098619616, 310966.52097782755, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (581360.5433716442, 303000.0, (
                303000.0, 255.5543837318879, 149.30818747455265, 30.360869970612114,
                0.00018039804924371166)),
            "commissions": (617586.516967285, 40200.0, (
                40200.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-7469248.2583653685, 533694.1497165316, (
                256760.42965487624, -59488.51927545332, -149.30818747455265,
                -30.360869970612114, -0.00018039804924371166)),
        },
        "result_pols": {
            "pols_if": (93.7868477905481, 1.0, (
                1.0, 0.08518479457729597, 0.04976939582485088, 0.010120289990204038,
                6.013268308123722e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.07024763679418988, 0.00019319358074076752, (
                6.595057520619729e-05, 2.9653394831165604e-05, 9.692099832448185e-05,
                0.0001438238885708236, 6.037628521590943e-09)),
            "pols_lapse": (0.9297523091107555, 0.02700224934133648, (
                0.02700224934133648, 0.0005896467803142437, 0.0, 0.0, 0.0)),
            "pols_maturity": (5.409505455964628e-08, 5.409505455964628e-08, (
                0.0, 0.0, 0.0, 0.0, 5.409505455964628e-08)),
            "pols_if_aft_decr": (92.7868477905481, 0.9729318000834574, (
                0.9729318000834574, 0.08456549440215055, 0.049672474826526404,
                0.009976466101633214, 0.0)),
            "pols_annuity_oblig": (1.7430117900578281, 0.060743968158131566, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    9: {"rows": 900, "months": (0, 224, 449, 674, 899),
        "result_cf": {
            "pols_if": (107.5754702973089, 1.0, (
                1.0, 0.11945981294384257, 0.09540538493309934, 0.02542443178182141,
                9.65809092437721e-06)),
            "premiums": (20278688.826215863, 400000.0, (
                400000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (298087.3381364567, 2379.2498337406405, (
                39.95379856811532, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (12095178.233490262, 92350.6752814695, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (5065844.149558951, 166543.34713680856, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (4022275.0157114067, 987750.3378043021, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (622726.4108919266, 303000.0, (
                303000.0, 358.3794388315277, 286.216154799298, 76.27329534546423,
                0.02897427277313163)),
            "commissions": (823074.8741641705, 53600.0, (
                53600.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2648497.195737315, 1052203.5787431032, (
                43360.04620143189, -358.3794388315277, -286.216154799298,
                -76.27329534546423, -0.02897427277313163)),
        },
        "result_pols": {
            "pols_if": (107.5754702973089, 1.0, (
                1.0, 0.11945981294384257, 0.09540538493309934, 0.02542443178182141,
                9.65809092437721e-06)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.13103426435000368, 0.0003793536032872144, (
                9.98844964202883e-05, 4.354276529853342e-05, 0.0002039660984293731,
                0.0003283702192288585, 6.72712328898456e-07)),
            "pols_lapse": (0.8689567502714008, 0.027001332988700742, (
                0.027001332988700742, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.985378595478755e-06, 8.985378595478755e-06, (
                0.0, 0.0, 0.0, 0.0, 8.985378595478755e-06)),
            "pols_if_aft_decr": (106.5754702973089, 0.9728987825148789, (
                0.9728987825148789, 0.11941627017854405, 0.09520141883466997,
                0.025096061562592552, 0.0)),
            "pols_annuity_oblig": (3.658882720190772, 0.1202884567727286, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 600, "months": (0, 149, 299, 449, 599),
        "result_cf": {
            "pols_if": (83.54753447545518, 1.0, (
                1.0, 0.18061109029900274, 0.09813546831526888, 0.013218209455395792,
                1.8283646497331957e-05)),
            "premiums": (33277920.954738524, 1000000.0, (
                1000000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2438999.8903706083, 27468.35780016503, (
                866.9257260879303, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (17169848.8703303, 234658.08352693223, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (13041012.732945316, 771189.9783156929, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (550642.6034263655, 303000.0, (
                303000.0, 541.8332708970082, 294.4064049458066, 39.654628366187374,
                0.05485093949199587)),
            "commissions": (1018402.6043080986, 67000.0, (
                67000.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-940985.7466421686, 902416.2147305585, (
                629133.0742739121, -541.8332708970082, -294.4064049458066,
                -39.654628366187374, -0.05485093949199587)),
        },
        "result_pols": {
            "pols_if": (83.54753447545518, 1.0, (
                1.0, 0.18061109029900274, 0.09813546831526888, 0.013218209455395792,
                1.8283646497331957e-05)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.24963500614942102, 0.0008669257260879304, (
                0.0008669257260879304, 0.0003861264167341802, 0.0006533016822120622,
                0.00030075870192002534, 1.2735057592936674e-06)),
            "pols_lapse": (0.7503479837098412, 0.026980619784114417, (
                0.026980619784114417, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (1.701014073803829e-05, 1.701014073803829e-05, (
                0.0, 0.0, 0.0, 0.0, 1.701014073803829e-05)),
            "pols_if_aft_decr": (82.54753447545518, 0.9721524544897977, (
                0.9721524544897977, 0.18022496388226855, 0.09748216663305682,
                0.012917450753475767, 0.0)),
            "pols_annuity_oblig": (3.227923931186995, 0.19088568023616878, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    11: {"rows": 948, "months": (0, 236, 473, 710, 947),
        "result_cf": {
            "pols_if": (89.2484008562441, 0.7191980263440007, (
                0.7191980263440007, 0.09228856596541764, 0.06998576765680047,
                0.011648668802580751, 9.165242731171505e-08)),
            "premiums": (12106105.019988654, 215759.4079032002, (
                215759.4079032002, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (309100.88827262993, 1986.8487601809618, (
                280.40083406603316, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (10821631.16666962, 69275.25472998637, (
                40913.80280660528, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (5759786.331199155, 200728.5776812762, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (267745.2025687323, 2157.594079032002, (
                2157.594079032002, 276.8656978962529, 209.9573029704014, 34.94600640774225,
                0.00027495728193514514)),
            "commissions": (200737.66989670185, 8846.13572403121, (
                8846.13572403121, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-5252896.238618184, 201006.33007020835, (
                163561.47445946562, -276.8656978962529, -209.9573029704014,
                -34.94600640774225, -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (89.2484008562441, 0.7191980263440007, (
                0.7191980263440007, 0.09228856596541764, 0.06998576765680047,
                0.011648668802580751, 9.165242731171505e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.10314037246418974, 0.00029445984627048837, (
                7.189764976052133e-05, 3.687905450416625e-05, 0.00018093998394417461,
                0.00019996659669982165, 9.202371836005994e-09)),
            "pols_lapse": (0.6160575714297555, 0.014736501032119069, (
                0.014736501032119069, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (88.52920282990011, 0.704389627662121, (
                0.704389627662121, 0.09225168691091347, 0.06980482767285628,
                0.01144870220588093, 0.0)),
            "pols_annuity_oblig": (2.656646156565451, 0.09258412964405735, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    12: {"rows": 876, "months": (0, 218, 437, 656, 875),
        "result_cf": {
            "pols_if": (58.01202707653074, 0.2860629837816974, (
                0.2860629837816974, 0.0898195029857881, 0.06288308265886695,
                0.008412123686481126, 9.165242731171505e-08)),
            "premiums": (2735192.8860746454, 85818.89513450922, (
                85818.89513450922, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (258430.1721620616, 1986.8487601809618, (
                1168.8323055188728, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (6712337.402503583, 55276.39853615496, (
                48216.27173214397, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (5759786.331199155, 200728.5776812762, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (174036.0812295922, 858.1889513450923, (
                858.1889513450923, 269.4585089573643, 188.64924797660086, 25.23637105944338,
                0.00027495728193514514)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-10169397.101019748, 201006.33007020835, (
                35575.60214550128, -269.4585089573643, -188.64924797660086,
                -25.23637105944338, -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (58.01202707653074, 0.2860629837816974, (
                0.2860629837816974, 0.0898195029857881, 0.06288308265886695,
                0.008412123686481126, 9.165242731171505e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.09944966910543981, 0.00029445984627048837, (
                4.5836561000740104e-05, 5.683973437559178e-05, 0.00021593438901341578,
                0.00015869569103835069, 9.202371836005994e-09)),
            "pols_lapse": (0.18661323222620213, 0.0019804921656107494, (
                0.0019804921656107494, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (57.72596409274904, 0.2840366550550859, (
                0.2840366550550859, 0.08976266325141251, 0.06266714826985353,
                0.008253427995442776, 0.0)),
            "pols_annuity_oblig": (2.656646156565451, 0.09258412964405735, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    13: {"rows": 840, "months": (0, 209, 419, 629, 839),
        "result_cf": {
            "pols_if": (48.89471745628191, 0.22135849906413, (
                0.22135849906413, 0.08817518588358775, 0.05888556567409396,
                0.0070199215612215225, 9.165242731171505e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (209779.54046804615, 1986.8487601809613, (
                1641.8340747357315, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (4833224.643171138, 54973.951994689225, (
                54973.951994689225, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (5759786.331199154, 200728.57768127616, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (146684.15236884577, 664.07549719239, (
                664.07549719239, 264.52555765076323, 176.6566970222819, 21.059764683664568,
                0.00027495728193514514)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-10949474.667207185, 201006.33007020832, (
                -57279.86156661734, -264.52555765076323, -176.6566970222819,
                -21.059764683664568, -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (48.89471745628191, 0.22135849906413, (
                0.22135849906413, 0.08817518588358775, 0.05888556567409396,
                0.0070199215612215225, 9.165242731171505e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.09786595852109195, 0.00029445984627048826, (
                4.560650207599254e-05, 6.718896281682495e-05, 0.00022228722277723277,
                0.000145524585368864, 9.202371836005994e-09)),
            "pols_lapse": (0.12349245809298252, 0.0015324551486753824, (
                0.0015324551486753824, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (48.673358957217786, 0.2197804374133786, (
                0.2197804374133786, 0.08810799692077093, 0.058663278451316726,
                0.006874396975852659, 0.0)),
            "pols_annuity_oblig": (2.6566461565654507, 0.09258412964405734, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    14: {"rows": 755, "months": (0, 188, 377, 565, 754),
        "result_cf": {
            "pols_if": (34.76629284161769, 0.11981840336063145, (
                0.11981840336063145, 0.0828117623667958, 0.04811184040777754,
                0.004370747121592703, 9.165242731171505e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (65899.27844688823, 1986.8487601809618, (
                1887.1907311055772, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (1093231.3343690748, 34309.89017367671, (
                34309.89017367671, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (5759786.331199156, 200728.5776812762, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (104298.87852485308, 359.45521008189434, (
                359.45521008189434, 248.4352871003874, 144.33552122333262,
                13.112241364778109, 0.00027495728193514514)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-7023215.822539972, 201006.33007020835, (
                -36556.536114864175, -248.4352871003874, -144.33552122333262,
                -13.112241364778109, -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (34.76629284161769, 0.11981840336063145, (
                0.11981840336063145, 0.0828117623667958, 0.04811184040777754,
                0.004370747121592703, 9.165242731171505e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.09413061584265905, 0.00029445984627048837, (
                4.561794053040436e-05, 0.00010071986259567627, 0.0002652847518860624,
                0.000109378374254656, 9.202371836005994e-09)),
            "pols_lapse": (0.025687705067916906, 0.0008293525947059816, (
                0.0008293525947059816, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (34.64647443825706, 0.11894343282539506, (
                0.11894343282539506, 0.08271104250420012, 0.04784655565589147,
                0.004261368747338047, 0.0)),
            "pols_annuity_oblig": (2.6566461565654516, 0.09258412964405735, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    15: {"rows": 720, "months": (0, 179, 359, 539, 719),
        "result_cf": {
            "pols_if": (31.054999650514457, 0.09258412964405735, (
                0.09258412964405735, 0.07989538452185847, 0.04353083162087861,
                0.003479337887701119, 9.165242731171505e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (5759786.331199155, 200728.5776812762, (
                200728.5776812762, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (93164.99895154338, 277.75238893217204, (
                277.75238893217204, 239.6861535655754, 130.59249486263585,
                10.438013663103357, 0.00027495728193514514)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-5852951.330150698, 201006.33007020835, (
                -201006.33007020835, -239.6861535655754, -130.59249486263585,
                -10.438013663103357, -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (31.054999650514457, 0.09258412964405735, (
                0.09258412964405735, 0.07989538452185847, 0.04353083162087861,
                0.003479337887701119, 9.165242731171505e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.09258404719400182, 0.00029445984627048837, (
                3.6997163490907795e-05, 0.000117271124893312, 0.0002638794166655122,
                8.707077098084306e-05, 9.202371836005994e-09)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (30.962415520870398, 0.09254713248056644, (
                0.09254713248056644, 0.07977811339696517, 0.0432669522042131,
                0.003392267116720276, 0.0)),
            "pols_annuity_oblig": (2.656646156565451, 0.09258412964405735, (
                0.09258412964405735, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    16: {"rows": 660, "months": (0, 164, 329, 494, 659),
        "result_cf": {
            "pols_if": (25.572712227411166, 0.0899332904539195, (
                0.0899332904539195, 0.07355734108193862, 0.035109482534718094,
                0.002283388552092833, 9.165242731171505e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (4756143.442792773, 200728.5776812762, (
                200728.5776812762, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (76718.13668223351, 269.7998713617585, (
                269.7998713617585, 220.67202324581586, 105.32844760415428, 6.8501656562785,
                0.00027495728193514514)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-4832861.579475006, 200998.37755263795, (
                -200998.37755263795, -220.67202324581586, -105.32844760415428,
                -6.8501656562785, -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (25.572712227411166, 0.0899332904539195, (
                0.0899332904539195, 0.07355734108193862, 0.035109482534718094,
                0.002283388552092833, 9.165242731171505e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.08993320800386399, 0.00029445984627048826, (
                5.691174155943117e-05, 0.0001574265438058946, 0.0002827906564082246,
                6.895082417286308e-05, 9.202371836005994e-09)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (25.48277893695725, 0.08987637871236007, (
                0.08987637871236007, 0.07339991453813273, 0.03482669187830987,
                0.00221443772791997, 0.0)),
            "pols_annuity_oblig": (2.1937255083451643, 0.09258412964405735, (
                0.09258412964405735, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    17: {"rows": 599, "months": (0, 149, 299, 448, 598),
        "result_cf": {
            "pols_if": (20.20237579449992, 0.08579110293920077, (
                0.08579110293920077, 0.06518623855987273, 0.026516055657466134,
                0.001419646554696593, 9.165242731171505e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (3566311.9777202643, 183948.21229062113, (
                0.0, 0.0, 57488.57993592824, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (60607.12738349976, 257.3733088176023, (
                257.3733088176023, 195.5587156796182, 79.5481669723984, 4.258939664089779,
                0.00027495728193514514)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3626919.105103764, 184202.74533217264, (
                -257.3733088176023, -195.5587156796182, -57568.128102900635,
                -4.258939664089779, -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (20.20237579449992, 0.08579110293920077, (
                0.08579110293920077, 0.06518623855987273, 0.026516055657466134,
                0.001419646554696593, 9.165242731171505e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.08579102048914528, 0.00029445984627048837, (
                8.650349753730264e-05, 0.00020362892611717388, 0.0002837363038923952,
                4.708127072909286e-05, 9.202371836005994e-09)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (20.116584691560718, 0.08570459944166346, (
                0.08570459944166346, 0.06498260963375554, 0.02623231935357374,
                0.0013725652839675002, 0.0)),
            "pols_annuity_oblig": (1.644927166378297, 0.0848443471838343, (
                0.0, 0.0, 0.026516055657466134, 0.0, 0.0)),
        },
    },
    18: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (9.165242731171505e-08, 9.165242731171505e-08, (
                9.165242731171505e-08,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_death": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_annuity": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (0.0, 0.0, (
                0.0,)),
            "withdrawals": (0.0, 0.0, (
                0.0,)),
            "fund_expenses": (0.0, 0.0, (
                0.0,)),
            "expenses": (0.00027495728193514514, 0.00027495728193514514, (
                0.00027495728193514514,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-0.00027495728193514514, 0.00027495728193514514, (
                -0.00027495728193514514,)),
        },
        "result_pols": {
            "pols_if": (9.165242731171505e-08, 9.165242731171505e-08, (
                9.165242731171505e-08,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_death": (9.202371836005994e-09, 9.202371836005994e-09, (
                9.202371836005994e-09,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                8.245005547570906e-08,)),
            "pols_if_aft_decr": (0.0, 0.0, (
                0.0,)),
            "pols_annuity_oblig": (0.0, 0.0, (
                0.0,)),
        },
    },
    19: {"rows": 720, "months": (0, 179, 359, 539, 719),
        "result_cf": {
            "pols_if": (31.054999650514457, 0.09258412964405735, (
                0.09258412964405735, 0.07989538452185847, 0.04353083162087861,
                0.003479337887701119, 9.165242731171505e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (4725015.370982678, 164666.80539902239, (
                164666.80539902239, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (93164.99895154338, 277.75238893217204, (
                277.75238893217204, 239.6861535655754, 130.59249486263585,
                10.438013663103357, 0.00027495728193514514)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-4818180.36993422, 164944.55778795455, (
                -164944.55778795455, -239.6861535655754, -130.59249486263585,
                -10.438013663103357, -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (31.054999650514457, 0.09258412964405735, (
                0.09258412964405735, 0.07989538452185847, 0.04353083162087861,
                0.003479337887701119, 9.165242731171505e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.09258404719400182, 0.00029445984627048837, (
                3.6997163490907795e-05, 0.000117271124893312, 0.0002638794166655122,
                8.707077098084306e-05, 9.202371836005994e-09)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (30.962415520870398, 0.09254713248056644, (
                0.09254713248056644, 0.07977811339696517, 0.0432669522042131,
                0.003392267116720276, 0.0)),
            "pols_annuity_oblig": (2.656646156565451, 0.09258412964405735, (
                0.09258412964405735, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    20: {"rows": 720, "months": (0, 179, 359, 539, 719),
        "result_cf": {
            "pols_if": (76.57102058252956, 0.3447294763434317, (
                0.3447294763434317, 0.18834622942530485, 0.1026200455584165,
                0.00820222815081166, 2.1606240717341476e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (293640.9515209692, 5168.69018177883, (
                5165.589248394224, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (3661473.963046588, 85999.69449167851, (
                85999.69449167851, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (9016322.438357819, 366579.104515449, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (229713.06174758868, 1034.188429030295, (
                1034.188429030295, 565.0386882759145, 307.8601366752495, 24.606684452434983,
                0.0006481872215202443)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13201150.414672965, 367215.1336024173, (
                -92199.47216910304, -565.0386882759145, -307.8601366752495,
                -24.606684452434983, -0.0006481872215202443)),
        },
        "result_pols": {
            "pols_if": (76.57102058252956, 0.3447294763434317, (
                0.3447294763434317, 0.18834622942530485, 0.1026200455584165,
                0.00820222815081166, 2.1606240717341476e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.22169075450137143, 0.0006941627741591014, (
                0.00017218630827980748, 0.00027645619739243395, 0.0006220721440836253,
                0.00020526156179784477, 2.1693769264069974e-08)),
            "pols_lapse": (0.12303852747342223, 0.0030119857810918995, (
                0.0030119857810918995, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (1.9436863790934479e-07, 1.9436863790934479e-07, (
                0.0, 0.0, 0.0, 0.0, 1.9436863790934479e-07)),
            "pols_if_aft_decr": (76.22629110618612, 0.34154530425406, (
                0.34154530425406, 0.1880697732279124, 0.10199797341433288,
                0.007996966589013816, 0.0)),
            "pols_annuity_oblig": (5.2145573835154835, 0.21200969565610248, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    21: {"rows": 719, "months": (0, 179, 359, 538, 718),
        "result_cf": {
            "pols_if": (69.6966191970055, 0.18477658080419648, (
                0.18477658080419648, 0.16681019852759857, 0.10977151176900576,
                0.019642699135649425, 1.4736657203684124e-05)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (3433510.025920868, 110167.83268971632, (
                0.0, 99428.21339612684, 65429.96407487867, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (209089.85759101657, 554.3297424125894, (
                554.3297424125894, 500.4305955827957, 329.3145353070173, 58.928097406948275,
                0.04420997161105237)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3642599.883511884, 110720.46835670124, (
                -554.3297424125894, -99928.64399170964, -65759.27861018569,
                -58.928097406948275, -0.04420997161105237)),
        },
        "result_pols": {
            "pols_if": (69.6966191970055, 0.18477658080419648, (
                0.18477658080419648, 0.16681019852759857, 0.10977151176900576,
                0.019642699135649425, 1.4736657203684124e-05)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.18476287059529029, 0.000578831163881028, (
                5.140706969732484e-05, 0.00018451716803970217, 0.0005002558387684143,
                0.00033683380644196695, 1.026448297628531e-06)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (1.3710208906055592e-05, 1.3710208906055592e-05, (
                0.0, 0.0, 0.0, 0.0, 1.3710208906055592e-05)),
            "pols_if_aft_decr": (69.51184261620132, 0.18472517373449915, (
                0.18472517373449915, 0.16662568135955888, 0.10927125593023734,
                0.01930586532920746, 0.0)),
            "pols_annuity_oblig": (5.76038198321555, 0.18482800217993972, (
                0.0, 0.16681019852759857, 0.10977151176900576, 0.0, 0.0)),
        },
    },
    22: {"rows": 899, "months": (0, 224, 449, 673, 898),
        "result_cf": {
            "pols_if": (42.766869397207664, 0.22093030442813763, (
                0.22093030442813763, 0.05950864390666578, 0.042768353654696147,
                0.006187282675832804, 6.013268308123722e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (460263.6621196843, 3076.1986367972063, (
                2285.7598709961717, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (13349766.46570811, 116176.05993126966, (
                116176.05993126966, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (8922998.098619614, 310966.52097782755, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (128300.60819162296, 662.7909132844129, (
                662.7909132844129, 178.52593171999735, 128.30506096408843,
                18.561848027498414, 0.00018039804924371166)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-22861328.834639035, 311148.7528823019, (
                -119124.61071555024, -178.52593171999735, -128.30506096408843,
                -18.561848027498414, -0.00018039804924371166)),
        },
        "result_pols": {
            "pols_if": (42.766869397207664, 0.22093030442813763, (
                0.22093030442813763, 0.05950864390666578, 0.042768353654696147,
                0.006187282675832804, 6.013268308123722e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06591636454598883, 0.00019319358074076752, (
                3.0094778185356174e-05, 3.130483186980039e-05, 0.00013359988425327374,
                0.00011672380679196108, 6.037628521590943e-09)),
            "pols_lapse": (0.15501388578709427, 0.0015295975742878293, (
                0.0015295975742878293, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (5.409505455964628e-08, 5.409505455964628e-08, (
                0.0, 0.0, 0.0, 0.0, 5.409505455964628e-08)),
            "pols_if_aft_decr": (42.54593909277953, 0.21937061207566444, (
                0.21937061207566444, 0.05947733907479598, 0.042634753770442874,
                0.006070558869040843, 0.0)),
            "pols_annuity_oblig": (1.7430117900578281, 0.060743968158131566, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    23: {"rows": 767, "months": (0, 191, 383, 574, 766),
        "result_cf": {
            "pols_if": (54.125009600440265, 0.201376448830795, (
                0.201376448830795, 0.11300708242770598, 0.07912608838109625,
                0.015818087428604133, 9.65809092437721e-06)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (122292.53377562683, 2165.6246294926577, (
                2165.6246294926577, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (2860963.145851549, 61326.74039112667, (
                61326.74039112667, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (5065844.149558951, 166543.34713680856, (
                0.0, 156462.0435129093, 109552.68658678445, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (3034524.6779071046, 831862.1287549069, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (162375.02880132076, 604.129346492385, (
                604.129346492385, 339.02124728311793, 237.37826514328876, 47.4542622858124,
                0.02897427277313163)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-11245999.535894552, 886354.8042161954, (
                -64096.494367111714, -156801.0647601924, -109790.06485192773,
                -47.4542622858124, -0.02897427277313163)),
        },
        "result_pols": {
            "pols_if": (54.125009600440265, 0.201376448830795, (
                0.201376448830795, 0.11300708242770598, 0.07912608838109625,
                0.015818087428604133, 9.65809092437721e-06)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.1236724812332771, 0.0003793536032872144, (
                4.922852863670842e-05, 9.442042362628232e-05, 0.0002983714223969814,
                0.00024680835934710947, 6.72712328898456e-07)),
            "pols_lapse": (0.07769498221892246, 0.001394066706864075, (
                0.001394066706864075, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.985378595478755e-06, 8.985378595478755e-06, (
                0.0, 0.0, 0.0, 0.0, 8.985378595478755e-06)),
            "pols_if_aft_decr": (53.923633151609465, 0.19993315359529423, (
                0.19993315359529423, 0.11291266200407969, 0.07882771695869926,
                0.015571279069257024, 0.0)),
            "pols_annuity_oblig": (3.6588827201907717, 0.1202884567727286, (
                0.0, 0.11300708242770598, 0.07912608838109625, 0.0, 0.0)),
        },
    },
    24: {"rows": 756, "months": (0, 188, 377, 566, 755),
        "result_cf": {
            "pols_if": (51.9875673117221, 0.1860570791161324, (
                0.1860570791161324, 0.1122539242930101, 0.07764544001700782,
                0.015041824028493878, 9.65809092437721e-06)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (99117.21482730194, 2000.9429242403835, (
                2000.9429242403835, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (2204678.2342053233, 51933.56129969974, (
                51933.56129969974, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (5065844.149558949, 166543.3471368085, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (3034524.6779071046, 831862.1287549068, (
                831862.1287549068, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (155962.70193516632, 558.1712373483972, (
                558.1712373483972, 336.7617728790303, 232.93632005102347, 45.12547208548163,
                0.02897427277313163)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-10560126.978433846, 886354.8042161952, (
                -886354.8042161952, -336.7617728790303, -232.93632005102347,
                -45.12547208548163, -0.02897427277313163)),
        },
        "result_pols": {
            "pols_if": (51.9875673117221, 0.1860570791161324, (
                0.1860570791161324, 0.1122539242930101, 0.07764544001700782,
                0.015041824028493878, 9.65809092437721e-06)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.12314996164605421, 0.0003793536032872143, (
                4.962471244949721e-05, 9.379113996894111e-05, 0.00029278814174325997,
                0.0002579378123321402, 6.72712328898456e-07)),
            "pols_lapse": (0.0628981320914827, 0.0012879867860070581, (
                0.0012879867860070581, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.985378595478755e-06, 8.985378595478755e-06, (
                0.0, 0.0, 0.0, 0.0, 8.985378595478755e-06)),
            "pols_if_aft_decr": (51.80151023260597, 0.18471946761767585, (
                0.18471946761767585, 0.11216013315304116, 0.07735265187526456,
                0.014783886216161737, 0.0)),
            "pols_annuity_oblig": (3.6588827201907703, 0.12028845677272858, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    25: {"rows": 400, "months": (0, 99, 199, 299, 399),
        "result_cf": {
            "pols_if": (20.967377218417226, 0.15806212386837917, (
                0.15806212386837917, 0.09813546831526888, 0.03395963118402847,
                0.0032516497598117553, 1.8283646497331957e-05)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (7642682.884735468, 771189.978315693, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (62902.13165525169, 474.18637160513754, (
                474.18637160513754, 294.4064049458066, 101.87889355208542,
                9.754949279435266, 0.05485093949199587)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-7705585.016390719, 771658.2736539996, (
                -474.18637160513754, -294.4064049458066, -101.87889355208542,
                -9.754949279435266, -0.05485093949199587)),
        },
        "result_pols": {
            "pols_if": (20.967377218417226, 0.15806212386837917, (
                0.15806212386837917, 0.09813546831526888, 0.03395963118402847,
                0.0032516497598117553, 1.8283646497331957e-05)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.15804511372764113, 0.0007181509507728924, (
                0.0004932232524936296, 0.0006533016822120622, 0.0005298694228612334,
                0.00010772305331502084, 1.2735057592936674e-06)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (1.701014073803829e-05, 1.701014073803829e-05, (
                0.0, 0.0, 0.0, 0.0, 1.701014073803829e-05)),
            "pols_if_aft_decr": (20.80931509454885, 0.15756890061588555, (
                0.15756890061588555, 0.09748216663305682, 0.033429761761167236,
                0.0031439267064967344, 0.0)),
            "pols_annuity_oblig": (1.8917241695338145, 0.1908856802361688, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    26: {"rows": 973, "months": (0, 243, 486, 729, 972),
        "result_cf": {
            "pols_if": (99.61224238850247, 1.0, (
                0.0, 0.09969984974308879, 0.07207594981267577, 0.012842948188652656,
                9.165242731171505e-08)),
            "premiums": (15215257.479666166, 300000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (310883.370340028, 1986.8487601809618, (
                0.0, 1964.4529491316862, 0.0, 0.0, 0.0)),
            "claims_lapse": (11077101.663174223, 69275.25472998637, (
                0.0, 29812.038849771336, 0.0, 0.0, 0.0)),
            "claims_annuity": (5759786.331199154, 200728.5776812762, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (598836.7271655074, 303000.0, (
                0.0, 299.09954922926636, 216.22784943802733, 38.52884456595797,
                0.00027495728193514514)),
            "commissions": (617364.0994934881, 40200.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3148714.711706239, 249787.94907916224, (
                0.0, -32075.59134813229, -216.22784943802733, -38.52884456595797,
                -0.00027495728193514514)),
        },
        "result_pols": {
            "pols_if": (99.61224238850247, 1.0, (
                0.0, 0.09969984974308879, 0.07207594981267577, 0.012842948188652656,
                9.165242731171505e-08)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.10410284631497581, 0.00029445984627048837, (
                0.0, 4.547025611018069e-05, 0.00016953778633989615, 0.0002006030786847786,
                9.202371836005994e-09)),
            "pols_lapse": (0.8958970712349688, 0.02700152245035668, (
                0.0, 0.0006900450541535927, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.245005547570906e-08, 8.245005547570906e-08, (
                0.0, 0.0, 0.0, 0.0, 8.245005547570906e-08)),
            "pols_if_aft_decr": (98.61224238850247, 0.9729056091043096, (
                0.0, 0.09896433443282501, 0.07190641202633588, 0.012642345109967878, 0.0)),
            "pols_annuity_oblig": (2.6566461565654507, 0.09258412964405735, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    27: {"rows": 925, "months": (0, 231, 462, 693, 924),
        "result_cf": {
            "pols_if": (107.5754702973089, 1.0, (
                0.0, 0.12020836864288484, 0.09775519537380847, 0.02735742062476358,
                9.65809092437721e-06)),
            "premiums": (20278688.82621586, 400000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (298087.3381364567, 2379.2498337406405, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (12095178.233490262, 92350.6752814695, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (5065844.149558951, 166543.34713680856, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (4022275.0157114067, 987750.3378043021, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "fund_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (622726.4108919268, 303000.0, (
                0.0, 360.62510592865453, 293.26558612142543, 82.07226187429075,
                0.02897427277313163)),
            "commissions": (823074.8741641705, 53600.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2648497.1957373144, 1052203.5787431032, (
                0.0, -360.62510592865453, -293.26558612142543, -82.07226187429075,
                -0.02897427277313163)),
        },
        "result_pols": {
            "pols_if": (107.5754702973089, 1.0, (
                0.0, 0.12020836864288484, 0.09775519537380847, 0.02735742062476358,
                9.65809092437721e-06)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.13103426435000368, 0.0003793536032872144, (
                0.0, 4.0024066679809753e-05, 0.00019016424135525294, 0.00032144681946232777,
                6.72712328898456e-07)),
            "pols_lapse": (0.8689567502714007, 0.027001332988700742, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (8.985378595478755e-06, 8.985378595478755e-06, (
                0.0, 0.0, 0.0, 0.0, 8.985378595478755e-06)),
            "pols_if_aft_decr": (106.5754702973089, 0.9728987825148789, (
                0.0, 0.12016834457620502, 0.09756503113245323, 0.027035973805301254, 0.0)),
            "pols_annuity_oblig": (3.658882720190771, 0.1202884567727286, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
}
# END generated fingerprint: VA_KR_SEC


# ---------------------------------------------------------------------------
# Compiled (KRLIB-SEC-PLAN.md KR2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_kr CI job, which sets KRLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_kr.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is VA's
# own: the comparison on the splice grid (TestTheSplice, whose fixture builds it), at the
# contract's extremes, on points counting no policy, on keys written as floats, at an
# account and a claims total past the largest float, on a set totalling three 채권형 funds
# and on tables that move every vector; the mortality arrays; the refusals; the deepest
# calls on a 1 MiB stack; a Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _va_c4_also, the spec's c4_also, which
# the conventions' C4 passes on the committed points: every cell of a code at every code it
# takes, and each fund at each instant, in every month of the frame and the month after
# it, the count at AFT_DECR, which no swept cell reads outside the reports, among them, and
# the payout's crediting rate at every year of the factor (UKLIB-SEC-PLAN.md, M15).
# TestTheSplice.test_the_c4_comparisons_ask_every_code_on_every_row, which needs no
# compiler, holds it to the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (kr_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _va_c4_also, the spec's c4_also,
# asks in every month of every row.  What each takes is derived in modelx, row by row, and
# this must name exactly that (TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _VA_CODED


def _coded_cells(proj):
    """``{cell: its code's parameter}`` for every cell of ``proj`` of a month and a code, a
    timing or a kind, read from the space, so that such a cell added later, under whatever
    name, is held with the others."""
    return {name: cells.parameters[1] for name, cells in proj.cells.items()
            if len(cells.parameters) == 2 and cells.parameters[0] == "t"
            and cells.parameters[1] in ("timing", "kind")}


def _inner_width():
    """The one inner width ``spec_sec.py`` gives the caches of ``t`` and a code."""
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    (width,) = {w for key, size in sizes.items()
                if isinstance(size, tuple) and key[0] == "t" for w in size[1:]}
    return width


def _refused_code(parameter, code):
    """What a cell of a code refuses a code it does not take with, by its parameter's name:
    ``invalid timing``, the count's and the account's, and ``VA_KR_S``'s ``unknown kind``,
    naming the code, the claims'."""
    if parameter == "timing":
        return "ValueError: invalid timing"
    return f"ValueError: unknown kind {code}"


def _codes_taken(proj, width):
    """``({cell: codes}, lines)``: the codes each cell of :func:`_coded_cells` takes on
    point ``proj``, in modelx, and a line for each other raise.

    Each such cell is asked every code of the caches' inner width, ``width``, in the
    point's first month on the books, and the codes it takes are those it does not refuse
    by its parameter's message (:func:`_refused_code`).  A refused call caches nothing.
    The account at an instant is asked only where that month is in the deferral: outside
    it, ``VA_KR_S``'s guard answers 0.0 before the instant is read, at every code.  And
    ``claims_from_av`` refuses no code, answering 0.0 at every kind but ``DEATH`` and
    ``LAPSE``, as ``VA_KR_S``'s does: it is held to that here, a line for each code at
    which it does otherwise, and left out of the codes taken.
    """
    taken, lines, t = {}, [], proj.t_entry()
    released = {_code(proj, "DEATH"), _code(proj, "LAPSE")}
    for cell, parameter in sorted(_coded_cells(proj).items()):
        if cell == "av_pp_at" and not proj.in_deferral(t):
            continue
        codes = set()
        for code in range(width):
            try:
                value = proj.cells[cell](t, code)
            except Exception as err:            # a code the cell does not take
                if (cell == "claims_from_av"
                        or _raised(err) != _refused_code(parameter, code)):
                    lines.append(f"{cell}{(t, code)} raised {_raised(err)}")
                continue
            if cell == "claims_from_av" and code not in released and value != 0.0:
                lines.append(f"{cell}{(t, code)} is {value!r}, not 0.0")
            codes.add(code)
        if cell != "claims_from_av":
            taken[cell] = codes
    return taken, lines


class _Asked:
    """A stand-in for a point, which records what :func:`_va_c4_also` asks of each cell of
    a code, of each fund at each instant and of the payout's crediting rate, the arguments
    of each call, over the point's frame; its References, funds and 연금개시나이 are the
    point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.ids, self.age, self.omega_age = proj.fund_ids(), proj.annuity_age(), \
            proj.omega_age
        self.cells = {name: self._cell(name)
                      for name in (*_coded_cells(proj), "fund_pp_at", "credit_rate")}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months

    def fund_ids(self):
        return self.ids

    def annuity_age(self):
        return self.age


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  A VA row runs at most 1,380 months, and each month holds
# the four instants of every fund besides the cells Term's months hold, so a chunk holds
# ten, where Term's twenty of up to 972 months peaked at 1.2 GB here (KRLIB-SEC-PLAN.md
# §6.1, *Record — M2*).
C4_CHUNK = 10


# A set of seven funds, every id to fund_id_max, 7, at every position a set can hold, four
# of them 채권형, 60% of the premium to them, above the floor of a thirty-year deferral; on
# the base path, each fund earning its own return.
SEVEN_SET = "seven"
SEVEN_EDITS = {
    FUND: _with_rows([
        {"fund_set": SEVEN_SET, "fund_id": j, "asset_class": kind, "alloc": alloc,
         "mgmt_fee": fee, "label": "chaegwonhyeong" if kind == "bond" else "jusikhyeong"}
        for j, kind, alloc, fee in ((1, "bond", 0.15, 0.0040), (2, "equity", 0.15, 0.0060),
                                    (3, "bond", 0.15, 0.0035), (4, "equity", 0.15, 0.0065),
                                    (5, "bond", 0.15, 0.0045), (6, "equity", 0.10, 0.0055),
                                    (7, "bond", 0.15, 0.0038))]),
    RETURN: _with_rows([{"scenario_id": "base", "fund_id": j, "gross_return": r}
                        for j, r in ((3, 0.021), (4, 0.047), (5, 0.026), (6, 0.039),
                                     (7, 0.018))]),
}

# The contract's extremes (product-spec.md, held by proj_len() and Data), as (the S point
# it changes, its changes): the longest cover, from issue_age_min, 15, to the terminal age,
# 120, its 연금개시 at annuity_age_max, 80, 20년납, both modules on, variant 16's; the
# longest payout, from 15 with its 연금개시 at annuity_age_min, 45, 5년납, on SEVEN_SET; and
# the issue envelope, the oldest issue age, 70, at the latest 연금개시, 80, at the largest
# 기본보험료, S point 10.
EXTREMES = {
    31: (1, {"age_at_entry": 15, "annuity_age": 80, "pay_term": 20, "addl_prem_ratio": 1.0,
             "wd_ratio": 0.1, "wd_start_year": 3}),
    32: (1, {"age_at_entry": 15, "annuity_age": 45, "pay_term": 5, "fund_set": SEVEN_SET}),
    33: (10, {}),
}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, built by the generator.

    Each of :data:`EXTREMES` in a copy of S's table, on :data:`SEVEN_EDITS`' tables, its
    twin issued at the valuation date, the same issued ``future_horizon_mth``, 120 months,
    after it, and the same restated in payment in its last month, opened with S's state
    there; so ``t`` reaches 1,381, the policy month ``m`` 1,259, the policy year ``y``
    105, the attained age ``x`` 119, the payout year ``k`` 74, the fund id ``j`` 7 and the
    position ``pos`` 6, the furthest ``spec_sec.py`` sizes for.  S's tables serve: the
    mortality table runs from 15 to 120.  Returns the rows.
    """
    s_table = _s_table()
    rows = []
    for point_id, (base, changes) in EXTREMES.items():
        row = s_table.loc[[base]].assign(**changes, policy_id=f"VA-0070{point_id}")
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table,
                                  edits=SEVEN_EDITS), name=_name("extremes_s"))
    try:
        last = {p: s.Projection[p].proj_len() - 1 for p in EXTREMES}
        spec = dataclasses.replace(SPEC, derived=tuple(last.items()),
                                   future=tuple((p, 120) for p in EXTREMES))
        sec_rows, companions = build_sec_table(spec, s)
        assert companions == {}
    finally:
        _release_all(s)
        s.close()
    return sec_rows


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest covers, every cell compiled.

    The rows of :func:`_contract_extremes`, the longest cover from 15 to the terminal age,
    the longest payout, from 45, on a set of every fund id to ``fund_id_max``, and the
    issue envelope, issued now and 120 months on and in payment in their last month, read
    every cache as far as ``spec_sec.py`` sizes it for: ``t`` to 1,381, the roll-forward's
    month after the month after the 1,380-month frame; ``m`` to 1,259, the premium read at
    the frame's last policy month; ``y`` to 105, the commission's policy year there; ``x``
    to 119, the attained age of the frame's last year; ``k`` to 74, the payout's last
    year; ``j`` to 7 and ``pos`` to 6, the last fund of the seven; and every timing,
    instant and kind.  modelx sweeps every row fully, with the also, and the compiled model
    must agree everywhere.  A cache one too small for the contract raises ``IndexError``
    compiled where modelx reads on, and fails here, though the spec check passes it, which
    holds the caches to the spec and not the spec to the contract.
    """
    build = sec_build(SEC)
    rows = _contract_extremes(tmp_path / "rows")
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows,
                           edits=SEVEN_EDITS)
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        reach = {}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _va_c4_also(p)
            for name, cells in (("t", ("pols_if_at",)), ("m", ("premium_mth_pp_pm",)),
                                ("y", ("comm_rate",)), ("k", ("credit_rate",)),
                                ("x", ("mort_rate_at_age", "ann_mort_rate_at_age")),
                                ("j", ("fund_alloc",)), ("pos", ("fund_id",))):
                for cell in cells:
                    reach.setdefault(name, set()).update(
                        args[0] for args in _cached_args(p.cells[cell]))
            del p
        assert {name: max(args) for name, args in reach.items()} == {
            "t": 1381, "m": 1259, "y": 105, "k": 74, "x": 119, "j": 7, "pos": 6}, reach
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, also=_va_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_counting_no_policy(sec_build,
                                                                            tmp_path):
    """C4 on points counting no policy: compiled, a point whose contracts are all gone
    projects modelx's zeros, and one in payment owes modelx's instalments.

    The anchor in force 84 months, every policy gone, and in payment 300 months, inside
    its 보증기간, its annuitant dead and the annuity still owed to the guarantee's end on
    the count that annuitised (``pols_annuitised_init``, as committed): ``policy_count``
    0 on both, which ``Data`` accepts.  modelx sweeps both fully, and the compiled model
    must agree everywhere: no ratio to the count, which is 0, and the obligation carried
    on the annuitised count.
    """
    build = sec_build(SEC)
    committed = _committed()
    labels = [_label(committed, "derived", 1, 84), _label(committed, "derived", 1, 300)]
    rows = committed.loc[labels].assign(policy_count=0.0)
    assert (rows["pols_annuitised_init"].fillna(0.0) > 0.0).tolist() == [False, True]
    folder = compiled_case(build, tmp_path / "none", model_points=rows)
    model = mx.read_model(folder, name=_name("none"))
    try:
        paying = _point(model, labels[1])
        assert paying.pols_if(0) == 0.0 and paying.pols_annuity_oblig(0) > 0.0
        del paying
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, also=_va_c4_also)
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the ages, the term, the GMAB switch, the 중도인출's first year and the month.  And
# the assumption tables' keys: the mortality table's ages, the lapse and risk tables' band
# starts, the fund and return tables' fund ids and the crediting table's band starts; the
# charge table is keyed by text.
FLOAT_COLUMNS = ("age_at_entry", "pay_term", "annuity_age", "gmab", "wd_start_year",
                 "duration_mth")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              LAPSE: lambda t: t.assign(dur_from=t["dur_from"].astype(float)),
              RISK: lambda t: t.assign(age_from=t["age_from"].astype(float)),
              FUND: lambda t: t.assign(fund_id=t["fund_id"].astype(float)),
              RETURN: lambda t: t.assign(fund_id=t["fund_id"].astype(float)),
              CREDIT: lambda t: t.assign(dur_from=t["dur_from"].astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 60.0 as 60, as modelx does.

    The committed table with its labels written ``1.0`` to ``27.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), and the assumption tables' keys as floats
    (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first, in seconds, modelx's
    ``Data`` on the floats is held to its ``Data`` on the same rows as written: every array
    of the same dtype and values, and every count of the same type, so that a key read as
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
            elif type(got) is not type(want) or not (got == want or got != got):
                apart.append(f"{name}: {got!r}, not {want!r}")
        assert not apart, apart
    finally:
        model.close()
        as_written.close()
    found = compiled_mismatches(build, folder, also=_va_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_past_the_largest_float(
        sec_build, tmp_path):
    """C4 where a sum and the claims total pass the largest float: compiled, the account
    and the claims total are modelx's infinities, the account's carried error, NaN, not
    added back.

    The twin of S point 1 on the path of :data:`SOARING`, whose funds pass the largest
    float and whose account sums to an infinity
    (:func:`test_the_account_is_s_total_at_an_infinite_total`), and the twin of S point 1
    at :data:`INFINITE_COUNT`, whose death claim passes it
    (:func:`test_the_all_total_is_s_total_at_an_infinite_total`), go beside the build, each
    with its own tables.  modelx sweeps each row fully, the account, the funds and the
    total in every month among it, and the compiled model must agree everywhere, NaN with
    NaN, so that a compiled loop whose finite guard compiled otherwise than modelx runs it
    parts here (Term's C step's review, finding 3).
    """
    build = sec_build(SEC)
    twin = _committed().loc[[1]]
    for case, table, edits in (("soaring", twin.assign(scenario_id="soaring"),
                                {RETURN: _soaring}),
                               ("counted", twin.assign(policy_count=INFINITE_COUNT), {})):
        folder = compiled_case(build, tmp_path / case, model_points=table, edits=edits)
        found = compiled_mismatches(build, folder, also=_va_c4_also)
        assert not found, f"{case}: {_mismatch_lines(found)}"


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_the_compensation_shows(
        sec_build, tmp_path):
    """C4 where a compensated total parts from a plain one: compiled, the sums over a set
    of three funds and over three 채권형 are modelx's, summed as ``sum`` sums them.

    The twins of variant 15, three funds, and of :data:`BOND_TWIN`, three 채권형, built by
    the generator from S on :data:`SUM_EDITS`' tables, where a plain total parts from the
    compensated one in the account, the month's income and fees, the 채권형 weight and the
    de-risking (:func:`test_the_sums_are_s_sums_bit_for_bit`), go beside the build with
    those tables.  modelx sweeps both fully, and the compiled model must agree everywhere,
    so that a compiled loop that added otherwise than modelx's parts here.
    """
    build = sec_build(SEC)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_sum_table().loc[[15, BOND_TWIN]],
                                  edits=SUM_EDITS), name=_name("compensated_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=(), future=())
        rows, companions = build_sec_table(spec, s)
        assert companions == {}
    finally:
        _release_all(s)
        s.close()
    folder = compiled_case(build, tmp_path / "compensated", model_points=rows,
                           edits=SUM_EDITS)
    found = compiled_mismatches(build, folder, also=_va_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_tables_that_move_every_vector(
        sec_build, tmp_path):
    """C4 on tables whose values differ wherever a reader could take one for another:
    compiled, every vector is read as modelx reads it.

    The twins of :data:`APART_TWINS` and the anchor restated in force at
    :data:`APART_DERIVED`'s month, built by the generator from S on :data:`APART_EDITS`'
    tables, go beside the build with those tables, every set, path, basis and sex among
    them, the crediting table's bases out of their sorted order and interleaved, and a set
    written out of its ids' order opening in force
    (:func:`test_each_table_vector_is_s_reading_on_tables_that_move_it`).  modelx sweeps
    them fully, and the compiled model must agree everywhere.
    """
    build = sec_build(SEC)
    table = pd.concat([_s_table().loc[[p]].assign(**changes)
                       for p, changes in APART_TWINS.items()])
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table,
                                  edits=APART_EDITS), name=_name("apart_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=APART_DERIVED, future=())
        rows, companions = build_sec_table(spec, s)
        assert companions == {}
    finally:
        _release_all(s)
        s.close()
    folder = compiled_case(build, tmp_path / "apart", model_points=rows, edits=APART_EDITS)
    found = compiled_mismatches(build, folder, also=_va_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_opening_state_s_edges(
        sec_build, tmp_path):
    """C4 on the rows opened by hand: compiled, a sum's order, an opening account's
    compensation and its infinity, and a de-risking into 채권형 at nil are modelx's.

    The rows of :data:`OPENING_ROWS`, on :data:`OPENING_EDITS`' tables, each opened at an
    edge of the state ``Data`` accepts that no row the generator writes reaches: funds
    whose sum shows its order and its compensation, on sets written out of their ids'
    order, the de-risking's 채권형 total on tables whose 월공제액 is nil among them
    (:func:`test_the_sums_are_s_sums_bit_for_bit`); funds past the largest float in
    the deferral and in the 연금개시 month (:func:`test_the_account_is_s_total_at_an_
    infinite_total`); and the 채권형 at nil at a de-risking, on a set of one 채권형 and of
    two (:func:`test_a_row_opened_by_hand_reads_its_own_funds_and_de_risks_into_a_nil_
    chaegwonhyeong`).  modelx sweeps every row fully, and the compiled model must agree
    everywhere, NaN with NaN (M18's review, findings 4 to 6).
    """
    build = sec_build(SEC)
    for case, labels, edits in (
            ("opened", tuple(label for label in OPENING_ROWS
                             if label not in NIL_DEDUCTION_ROWS), OPENING_EDITS),
            ("nil", NIL_DEDUCTION_ROWS, NIL_DEDUCTION_EDITS)):
        folder = compiled_case(build, tmp_path / case, model_points=_opening_rows(labels),
                               edits=edits)
        found = compiled_mismatches(build, folder, also=_va_c4_also)
        assert not found, f"{case}: {_mismatch_lines(found)}"


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_beside_a_set_no_point_holds(
        sec_build, tmp_path):
    """C4 beside a set no point holds: compiled, ``Data.fund_pp_init()`` reads a fund with
    no column as blank, as modelx does, and every point projects.

    The committed points of :data:`UNUSED_POINTS`, in force, beside a fund table holding
    :data:`UNUSED_SET`, whose fund 3 has no column in the table
    (:func:`test_a_set_no_point_holds_needs_no_column_for_its_funds`).  modelx sweeps them
    fully, and the compiled model must agree everywhere, ``Data``'s arrays included (M18's
    review, finding 1).
    """
    build = sec_build(SEC)
    rows = _committed().loc[list(UNUSED_POINTS)]
    assert "fund_pp_init_3" not in rows.columns
    folder = compiled_case(build, tmp_path / "unused", model_points=rows,
                           edits=UNUSED_EDITS)
    found = compiled_mismatches(build, folder, also=_va_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_leaves_the_quantities_struck_at_the_yeongeum_gaesi_nan(
        sec_build, tmp_path):
    """Compiled, the four quantities struck at the 연금개시 are NaN on every committed point
    valued after it, and numbers on every other, as in modelx.

    ``Data.struck_unknown()`` is a ``Data`` scalar the compiled ``Projection`` reads where
    modelx's read ``float("nan")``, and C4 holds the compiled model to modelx, NaN with NaN,
    so a NaN made 0.0 in both engines would pass it: each of :data:`STRUCK` is asked of
    every committed point in a child, and must be the float NaN on the points valued after
    their 연금개시 and a finite float on the others
    (:func:`test_the_quantities_struck_at_the_yeongeum_gaesi_are_nan_on_a_point_valued_
    after_it`; M18's review, finding 7).
    """
    build = sec_build(SEC)
    table = _committed()
    after = _struck_after(table)
    folder = compiled_case(build, tmp_path / "struck")
    got = run_compiled(folder.parent, build.package.name,
                       {"refs": {}, "calls": {idx: [(name, ()) for name in sorted(STRUCK)]
                                              for idx in range(len(table))}})
    assert got["exit"] == 0, got["stderr"]
    assert all(got["compiled"].values()), got["compiled"]
    found = []
    for idx, label in enumerate(table.index):
        for name, (kind, value) in zip(sorted(STRUCK), got["values"][idx], strict=True):
            nan = kind == "ok" and type(value) is float and math.isnan(value)
            number = kind == "ok" and type(value) is float and math.isfinite(value)
            if (label in after and not nan) or (label not in after and not number):
                found.append(f"point {label}: {name}() = {(kind, value)!r}")
    assert len(after) >= 5 and not found, (after, found[:10])


@pytest.mark.cython
def test_the_compiled_mortality_array_is_held_from_the_table_s_first_age(sec_build,
                                                                         tmp_path):
    """Compiled, ``Data.mort_rate_array()`` and ``Data.ann_mort_rate_array()`` asked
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
                        "data": ["mort_age_first", "mort_rate_array",
                                 "ann_mort_rate_array"]})
    assert got["exit"] == 0, got["stderr"]
    assert all(got["compiled"].values()), got["compiled"]
    model = mx.read_model(model_path(SEC), name=_name("shipped_mortality"))
    try:
        shipped = model.Data
        assert got["data"]["mort_age_first"] == ("ok",
                                                 shipped.mort_age_first() + MOVED_AGES)
        for name in ("mort_rate_array", "ann_mort_rate_array"):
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
# of the nine files by absolute path.  A refusal names a file by its Reference, so the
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
CASE_FILES = {"model_point_file": TABLE, "mort_table_file": MORT,
              "lapse_table_file": LAPSE, "fund_file": FUND, "charge_file": CHARGE,
              "risk_prem_file": RISK, "return_scenario_file": RETURN,
              "crediting_file": CREDIT}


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
# engines, as (call, arguments), on the anchor's twin: an instant, 4, which the count
# refuses, in the frame's first month and in the cache's last, and a timing, 0, which the
# account refuses in the deferral, both ValueError("invalid timing"); and a kind past the
# total, 5, which the claims refuse, the total, 4, which the claim per contract and the
# decrement refuse, VA_KR_S's ValueError("unknown kind ..."), naming it.  Every other code
# inside the width is one the cell takes.
CODES_IN_CACHE = [("pols_if_at", (0, 4)), ("pols_if_at", (1381, 7)), ("av_pp_at", (0, 0)),
                  ("fund_pp_at", (0, 1, 3)), ("claims", (0, 5)), ("claim_pp", (0, 4)),
                  ("pols_decr", (0, 7))]

# Projection's idx past the extract's last row, 27, and -1, beside the last row, 26, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(27, "point_id", ()), (27, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (26, "point_id", ()),
             (26, "proj_len", ()), (26, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (call, arguments, what modelx does), on the extract's first row, the anchor's
# twin, labelled 127: a month either side of the t cache, the count and a fund at the month
# past it; a timing, an instant and a kind past their codes, in the count, the account, a
# fund and the claims; a fund id past the j cache, in a fund's month and in each reader of a
# fund, and a position past the pos cache; a policy month past the m cache; a payout year
# either side of the k cache, in each crediting reader and the survival; an attained age
# past the x cache, in each mortality reader and the 위험보험료's; and a policy year past
# the y cache.  And each cell inside its cache that reads past another's (JPLIB-SEC-PLAN.md
# §4, *Decided at the review of M18*; Term's C step's review, finding 7): the roll-forward's
# residual at 1,381, the t cache's last month, which reads the count at 1,382, past it;
# and the survival at years 61 and 62 of the anchor's payout, from 60, inside the k cache,
# which read the 연금사망률 at 120 and 121, past the x cache, which holds ages to 119:
# modelx returns 0.0 at year 61, the table holding 120 at a rate of 1, and refuses 121
# (M18's review, finding 8).  modelx answers a month outside cover with zero, the residual
# there among them, refuses a code, a fund, a position and a year it does not hold, an age
# the table does not hold, and computes a rate the tables hold at any age and year.  None
# is a number modelx computes.
_EXTRACT_FIRST = EXTRACT_LABELS[0]
COMPILED_ONLY = [
    ("net_cf", (1382,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("pols_if_at", (1382, 0), ("ok", 0.0)), ("fund_pp_at", (1382, 1, 4), ("ok", 0.0)),
    ("check_pols_roll_fwd_resid", (1381,), ("ok", 0.0)),
    ("pols_if_at", (0, 8), ("raised", "ValueError: invalid timing")),
    ("av_pp_at", (0, 8), ("raised", "ValueError: invalid timing")),
    ("fund_pp_at", (0, 1, 8), ("raised", "ValueError: invalid timing")),
    ("claims", (0, 8), ("raised", "ValueError: unknown kind 8")),
    ("fund_pp", (0, 8), ("raised", f"ValueError: point_id {_EXTRACT_FIRST}: its fund set "
                                   f"holds no fund 8")),
    ("fund_alloc", (8,), ("raised", f"ValueError: point_id {_EXTRACT_FIRST}: its fund set "
                                    f"holds no fund 8")),
    ("gross_return", (8,), ("raised", f"ValueError: point_id {_EXTRACT_FIRST}: "
                                      f"return_scenario.csv sets no return for fund 8 on "
                                      f"its scenario_id")),
    ("fund_pp_init", (8,), ("ok", 0.0)),
    ("fund_id", (7,), ("raised", f"ValueError: point_id {_EXTRACT_FIRST}: its fund set "
                                 f"holds no fund at position 7")),
    ("fund_id", (-1,), ("raised", f"ValueError: point_id {_EXTRACT_FIRST}: its fund set "
                                  f"holds no fund at position -1")),
    ("premium_mth_pp_pm", (1260,), ("ok", 0.0)),
    ("credit_rate", (75,), None), ("decl_rate", (75,), None),
    ("decl_rate", (-1,), ("raised", f"ValueError: point_id {_EXTRACT_FIRST}: "
                                    f"crediting_table.csv has no band for its "
                                    f"crediting_basis at year -1")),
    ("ann_surv", (61,), ("ok", 0.0)),
    ("ann_surv", (62,), ("raised", f"ValueError: point_id {_EXTRACT_FIRST}: "
                                   f"mort_table.csv has no rate at attained age 121")),
    ("mort_rate_at_age", (120,), None), ("ann_mort_rate_at_age", (120,), None),
    ("risk_prem_rate", (120,), None),
    ("comm_rate", (106,), ("ok", 0.0)),
]

# And on a point whose set holds a fund past fund_id_max, the far extract's first row
# (_far, FAR_SET's funds 1 and 8), which proj_len() refuses in both engines alike, the cells
# of that point called on their own, past the frame's check (JPLIB-SEC-PLAN.md §4,
# *Decided at the review of M12*: a step names each cell that moves at a setting it
# refuses): the fund past the j cache, read by its reader of the set and through every sum
# over the set, raises IndexError compiled where modelx computes, the anchor's twin's
# allocation of 0.5 to the fund and the account of 273,990 won entering month 0 among them
# (M18's review, finding 8).  The account's instant is BEF_DEDUCT, 5.
FAR_CASE = "compiled only, past fund_id_max"
COMPILED_ONLY_FAR = [
    ("fund_alloc", (8,), ("ok", 0.5)), ("fund_growth", (8,), None),
    ("av_pp_at", (0, 5), ("ok", 273990.0)), ("av_pp_init", (), None), ("av_pp", (0,), None),
    ("inv_income_pp", (0,), None), ("mth_deduct_pp", (0,), None),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    edits, the References, [(position, cell, arguments)], the Data cells to read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    so that a refusal naming a point by ``idx + 1`` names another; a case that edits the
    committed table edits it first, by its own labels, and is then relabelled.  A position,
    not a label, since a table ``Data`` refuses has no keys to give: each is the row's place
    in the table written, ``Projection``'s ``idx``, which the test indexes ``Projection`` by
    in modelx too.  A case that sets an int Reference to a value the compiled model cannot
    hold as set is left out (:func:`_held_compiled`), and held by itself instead
    (:data:`UNHELD`).
    """
    committed = _committed()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def at(point):
        return list(committed.index).index(point)

    paid, future = _label(committed, "derived", 1, 300), _label(committed, "future", 1, -13)
    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, ref, value, _ in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            calls = [(at(p), "result_cf", ()) for p in (1, PAID_UP, paid, future)]
            if ref.endswith("_tol"):
                calls += [(at(PAID_UP), check, ()) for check in CHECK_CELLS]
            cases.append((case, extract(), None, {ref: value}, calls, ()))
    for case, file, edit, cell, _, point in UNREADABLE:
        cases.append((case, extract(), {file: edit}, {}, [(at(point), "result_cf", ())],
                      (cell,)))
    for case, edit, refs, point, _, _ in NOT_ISSUED:
        cases.append((case, extract(edit), None, refs,
                      [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    moved = _label(committed, "derived", 1, 959)
    cases.append(("past its frame", extract(_set("duration_mth", [moved], 960)), None, {},
                  [(at(moved), "result_cf", ()), (at(moved), "proj_len", ())], ()))
    cut = {MORT: _dropped(lambda t: (t["age"] > 118) | (t["age"] < 36))}
    young = 8
    cases.append(("an age outside the mortality table", extract(), cut, {},
                  [(at(young), "result_cf", ()), (at(1), "result_cf", ()),
                   *[(at(1), cell, (age,)) for cell in AGE_CELLS for age in (35, 119)],
                   (at(1), "mort_rate_at_age", (14,)),
                   (at(1), "ann_mort_rate_at_age", (14,))], ()))
    banded = {RISK: _dropped(lambda t: t["age_from"] < 40)}
    cases.append(("an age below the risk table's first band", extract(), banded, {},
                  [(at(young), "result_cf", ()), (at(young), "risk_prem_rate", (35,)),
                   (at(1), "risk_prem_rate", (14,))], ()))
    cases.append(("a fund, a position or a return the set does not hold", extract(), None,
                  {}, [(at(PAID_UP), cell, (j,)) for j in (0, 3)
                       for cell in ("fund_alloc", "fund_mgmt_fee", "fund_is_bond",
                                    "gross_return", "fund_growth", "fund_pp_init")]
                  + [(at(PAID_UP), "fund_id", (2,)), (at(PAID_UP), "fund_id", (6,))], ()))
    cases.append(("a fund past fund_id_max", extract(_far), FAR_EDITS, {},
                  [(0, "result_cf", ()), (0, "proj_len", ())], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), None, {},
                          [(at(NOT_HELD_POINT), cell, args)], ("point_id",)))
    cases.append(("a code no cell takes, inside the caches", extract(), None, {},
                  [(0, cell, args) for cell, args in CODES_IN_CACHE], ()))
    for case, rate, s_point, cell, args, report in OVERFLOWS:
        cases.append((case, extract(), {CREDIT: _rates_at(rate)}, {},
                      [(at(s_point), cell, args), (at(s_point), report, ())], ()))
    for horizon, kind in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), None,
                          {"Data.future_horizon_mth": horizon},
                          [(at(future), "result_cf", ())], ("model_point_table",)))
    return cases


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
    the mortality, risk, crediting and fund readers among them, names that row's label, the
    References held alike on every point among them.
    """
    committed = _committed()
    positions = set(range(1, len(committed) + 1))
    assert not positions & set(EXTRACT_LABELS)
    groups = {}
    for case, table, edits, refs, calls, cells in _refusal_cases():
        if not set(table.index) <= set(EXTRACT_LABELS) or cells:
            continue
        key = (table.to_csv(), repr(sorted((edits or {}).items(), key=lambda e: e[0])))
        groups.setdefault(key, (table, edits, []))[2].append((case, refs, calls))
    named, by_row = [], 0
    for i, (table, edits, members) in enumerate(groups.values()):
        model = mx.read_model(_sec_inputs(tmp_path / f"case{i:03d}", table, edits),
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
# anything computes; and each bound at a value that is not whole, and the horizon at 24.5
# and -0.5, which modelx refuses by name and the compiled model truncates toward 0 as it is
# set, 24.5 to 24 and -0.5 to 0.  The refusal test holds it to every value of an int
# Reference its cases leave out, and to no other.
UNHELD = [
    *[(ref, value, ("raised", "ValueError: cannot convert float NaN to integer"
                    if math.isnan(value) else
                    "OverflowError: cannot convert float infinity to integer"))
      for ref in INT_REFERENCES for value in (math.nan, math.inf, -math.inf)],
    *[(ref, half, ("ok", int(half)))
      for ref, half in zip(_BOUNDS, (15.5, 69.5, 45.5, 79.5, 119.5, 7.5))],
    ("Data.future_horizon_mth", 24.5, ("ok", 24)),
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
    the anchor's twin, of the anchor paid up and in payment and of the point issued later,
    and under a tolerance by each check of the point paid up, the bounds not finite or not
    whole held by :data:`UNHELD` instead; every case of :data:`UNREADABLE`, by a projection
    and by the ``Data`` cell that checks the table, so that a compiled ``Data`` cell refuses
    each value its modelx cell refuses; every case of :data:`NOT_ISSUED`, by ``result_cf``
    and ``proj_len``, each bound written as a float or an int among them; a point past its
    frame; an age outside a mortality table cut to 36 to 118, by the reports of the point
    issued at 35 and of the anchor, whose last year reads 119, and by each of the table's
    two readers at both, and below the table's first age, 14, by each; an age below a risk
    table's first band, by a report and by its reader; a fund, a position and a return the
    point's set does not hold, by each reader of a fund at ids 0 and 3, the opening fund's
    on a point in force among them, and by ``fund_id`` at positions 2 and 6, inside the
    ``pos`` cache; a set holding a fund past ``fund_id_max``; a label the vectors cannot
    hold, by ``Data.point_id`` (:data:`NOT_HELD`); the codes of :data:`CODES_IN_CACHE`,
    inside the caches, which the count, the account, a fund, the claims, the claim per
    contract and the decrement refuse by their own formulas; and ``Data``'s
    ``future_horizon_mth`` below the future point, at 0 and below 0 (:data:`HORIZONS`), by
    a projection and by the ``Data`` cell that reads it, a ``Data`` Reference set as a
    ``Projection`` one is.

    And each power of :data:`OVERFLOWS` past the largest float: compiled, the annuity
    factor calls Python's own power where C's gives an infinity, so that it raises the
    platform's ``OverflowError`` as modelx does, where it would carry an infinity on.  No
    divisor an accepted input brings to 0 is left: each division of the model is guarded
    by its formula, or its divisor is a quantity ``Data`` or ``proj_len()`` holds above 0.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, a code past its cache, a fund id past the ``j``
    cache, a position either side of the ``pos`` cache, a policy month past the ``m``
    cache, a payout year either side of the ``k`` cache, an age past the ``x`` cache, a
    policy year past the ``y`` cache, the roll-forward's residual in the ``t`` cache's last
    month, which reads the month after, past it, and the survival in years 61 and 62 of the
    anchor's payout, which read ages past the ``x`` cache, the first of which modelx
    computes, each raising ``IndexError`` compiled, beside what modelx does; and on a
    point whose set holds a fund past ``fund_id_max``, refused by ``proj_len()`` in both
    engines, the cells of that point called on their own past the frame's check, which
    read the fund past the ``j`` cache, each raising ``IndexError`` compiled where modelx
    computes (:data:`COMPILED_ONLY_FAR`).  And ``Projection``'s ``idx`` at the table's edges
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
    that reads the case's own copies of the nine files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    extract = _extract()
    assert len(extract) == 27
    cases.append(("compiled only", extract, None, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    cases.append((FAR_CASE, _far(extract), FAR_EDITS, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY_FAR], ()))
    cases.append((IDX_CASE, extract, None, {}, IDX_EDGES, ()))
    root = tmp_path / "refused"
    compiled_case(build, root / "base")
    jobs, wants = [], []
    for i, (case, table, edits, refs, calls, data) in enumerate(cases):
        folder = _sec_inputs(root / f"case{i:03d}", table, edits)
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
    only = {"compiled only": iter(COMPILED_ONLY), FAR_CASE: iter(COMPILED_ONLY_FAR)}
    for (case, *_, calls, data), (files, *_), (want, want_data), (have, have_data) in zip(
            cases, jobs, wants, got, strict=True):
        have = [_named(did, files) for did in have]
        have_data = [_named(did, files) for did in have_data]
        for (idx, cell, args), modelx_did, compiled_did in zip(calls, want, have,
                                                              strict=True):
            where = f"{case}: idx {idx}: {cell}{args}"
            if case == IDX_CASE:
                edges[idx, cell, args] = (modelx_did, compiled_did)
                if idx == 27:
                    for engine, did in (("modelx", modelx_did), ("compiled", compiled_did)):
                        if (did[0], str(did[1]).split(":")[0]) != ("raised", "IndexError"):
                            found.append(f"{where}: {engine} {did}, not IndexError")
                elif compiled_did != modelx_did:
                    found.append(f"{where}: compiled {compiled_did}, modelx {modelx_did}")
                continue
            if case in only:
                _, _, does = next(only[case])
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
        if idx == -1 and outcomes != edges[26, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[26, cell, args]}")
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
STACK_KIB = (64, 96, 128, 160, 192, 256, 288, 320, 384, 512, 768, 1024, 2048)

# How long the stack test waits for each child, in seconds: one runs in a few seconds, more
# under load.  A bracketing size may kill its child on a stack overflow by design, and
# where the overflow hangs instead, as Windows Error Reporting could, the wait ends sooner
# than for the two runs asserted, and the size is recorded as timed out.
BRACKET_TIMEOUT, ASSERTED_TIMEOUT = 120, 300

# The chain heads the stack test calls cold, each on a row of its own, as (cell, its
# arguments after t, the month it is called at): the count's head and the claims' total in
# the frame's last month, and net_cf and the roll-forward residuals at the closing time,
# the deepest chains the contract allows, the count's, 1,259 months long, which measured
# 294 and 296 KiB here at the C step (M18); the strike, the withdrawals to date and the
# gross premiums at the closing time, whose chains run the frame's length too, 238, 220
# and 214 KiB; and the fund and the account in the deferral's last month and net_cf at the
# 연금개시, where the transfer reads them, the fund's chain 780 months long, 168 and 192
# KiB (KRLIB-SEC-PLAN.md §6.9, *C*, *The stack*).
STACK_HEADS = (("pols_if_at", ("BEF_NB",), "last"), ("claims", ("ALL",), "last"),
               ("net_cf", (), "closing"), ("check_net_cf_resid", (), "closing"),
               ("check_pols_roll_fwd_resid", (), "closing"),
               ("prem_paid_pp", (), "closing"), ("wd_cum_pp", (), "closing"),
               ("prem_paid_gross_pp", (), "closing"), ("fund_pp", (1,), "deferral"),
               ("av_pp", (), "deferral"), ("net_cf", (), "annuity"))


def _stack_month(p, when):
    """The month a stack head is called at on ``p``: the frame's closing time,
    ``proj_len()``, or :func:`_head_month`'s."""
    return p.proj_len() if when == "closing" else _head_month(p, when)


def _stack_rows():
    """The longest cover, and each stack head on a row of its own.

    The rows of :func:`_longest_rows`, issued at 15 with the 연금개시 at 80, 20년납, both
    modules on, now and 120 months on, each copied once for each of :data:`STACK_HEADS`
    under a label of its own, so that each head runs cold on an ItemSpace of its own.
    Returns ``(rows, heads)``, each head ``(label, cell, its arguments after t, when, the
    row's proj_len(), its t_entry())``.
    """
    rows, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for label, months, entry in frames:
        for cell, extra, when in STACK_HEADS:
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, extra, when, months, entry))
    return pd.concat(copies), heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_stack_rows`: the longest cover, issued at 15 with its 연금개시
    at 80, projected to the terminal age, 1,260 months, both modules on, issued now and 120
    months on.  Each chain head of :data:`STACK_HEADS`, cold, on a row of its own, runs its
    chain one cell a month back to its base, as many cells deep and at most
    :data:`CHAIN_OVERHEAD` more in modelx on a model just read
    (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`): the count's,
    1,259 months, the claims' total and net_cf over it, and the residuals at the closing
    time; the strike's, the withdrawals' and the gross premiums', which run the frame's
    length; and the fund's and the account's over the deferral, 780 months, and net_cf at
    the 연금개시 over them.  Compiled each runs on the C stack, which the interpreter's
    recursion limit does not count.  1 MiB is the stack MSVC gives an executable's main
    thread unless the executable asks for more: a host that embeds Python, where
    python.exe itself asks for 2,000,000 bytes.  A thread whose stack is reserved at 1 MiB
    stands in for it on every platform (``kr_sec_support.run_compiled``), and in one each
    call runs cold and returns modelx's number, identically on x86-64
    (``kr_sec_support.exact_here``) and to 1e-12 elsewhere.  A stack too small kills the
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
    rows, heads = _stack_rows()
    folder = compiled_case(build, tmp_path / "longest", model_points=rows)
    model = mx.read_model(folder, name=_name("longest"))
    try:
        calls, want = {}, {}
        for label, cell, extra, when, months, entry in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
            args = _head_args(proj, _stack_month(proj, when), extra)
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            del proj
    finally:
        _release_all(model)
        model.close()
    assert {cell for _, cell, *_ in heads} == {cell for cell, *_ in STACK_HEADS}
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
# acq_charge_pp(12), before acq_charge_years is set to 0 and after.
STALE_CHILD = """\
import json, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
p = model.Projection
early = p[11]
values = [p.acq_charge_pp(12), early.acq_charge_pp(12)]
p.acq_charge_years = 0.0
values += [p.acq_charge_pp(12), early.acq_charge_pp(12), p[10].acq_charge_pp(12)]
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
    imported.  This holds the compiled model to what they say, on ``acq_charge_years``,
    which at 0 stops the 계약체결비용 that ``acq_charge_pp(12)`` deducts on every point
    paying its premium inside its first ten years then: the base ``Projection``, the
    anchor's twin at ``idx`` 0, the anchor in force 84 months, at ``idx`` 11, made before,
    and the anchor in force 12 months, at ``idx`` 10, made after, so that a modelx-cython
    that began to clear caches would be seen here, and the advice changed with it.  A
    compiled value meets modelx's as C4 holds it (:func:`_as_modelx`), and one the compiled
    model kept, its own value of before, identically.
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
        before = (p.acq_charge_pp(12), projection(model, 11).acq_charge_pp(12))
        p.acq_charge_years = 0.0
        fresh = (p.acq_charge_pp(12), projection(model, 11).acq_charge_pp(12),
                 projection(model, 10).acq_charge_pp(12))
    finally:
        _release_all(model)
        model.close()
    assert before[0] > 0.0 and before[1] > 0.0, before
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
    modelx's: point 12's description, the anchor in force 84 months with its funds, its
    strike and its withdrawals carried, its first twelve rows and counts; point 16's, the
    anchor in payment, its annuity carried; and the block's lines for each point, its
    first twelve rows and its first twelve projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("12",), ("16",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "12", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
