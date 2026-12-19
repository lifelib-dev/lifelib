"""In-force tests for Medical_JP_SEC: the splice, future business, counts, regeneration.

``Medical_JP_SEC`` is ``Medical_JP_S`` taught to run in force at a valuation date
(JPLIB-SEC-PLAN.md, milestone M9, after UKLIB-SEC-PLAN.md's and USLIB-SEC-PLAN.md's Phase
1), and represented so that it compiles under modelx-cython (milestone M10, the C step,
after their Phase 2).  It runs on two clocks: ``t`` counts months from the valuation date,
the same month for every model point, and ``duration_mth(t)`` counts the months the policy
has been in force, ``duration_mth_init() + t``.  A model point may be a policy already in
force at the valuation date, one issued at it, or one to be issued after it, as in
``basiclife/BasicTerm_SE``.  A policy in force opens with nine columns of state beside its
count, each a scalar measured at the valuation instant: the issued cohort's lapsed share
and its share in force, the two limbs' 通算 day ledgers, the 先進医療 ledger and the
入院一時金 count with a flag beside each saying whether its rider is exhausted, and the
share on 保険料払込免除.  No companion is needed.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Medical_JP_S``, and ``test_model_conventions_jp.py``
asserts that cell by cell on the twins of S's nine new-business points (T1), so every
golden of ``test_medical_jp.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``.  The months straddle the product's events (JPLIB-SEC-PLAN.md §6.6): the
  first month, the anniversary, the lapse ratio crossing ``sel_lapse_ref``, the ultimate
  lapse years, the 定期 renewals, the 65歳払済 premium end, the stay and 受療率 band edges,
  the riders' caps binding, the mortality cap at the terminal age and the last two
  months.  Every switch that ships off is on, the riders' caps are lowered so that they
  bind, and five variants of S's points, in a copy of S's table, add the waiver on the
  65歳払済 and 定期 points, the five-day floor at the youngest ages, and the aggregate
  limit at 30 and 5 days, where the 疾病 and 災害 limbs' rooms bind.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each of the eight chains, called cold, runs one cell a month back
  to ``t_entry()``, at the longest cover of each chassis; and no cell a chain recurses
  through formats a refusal.
* T4, the count algebra: the count rolls forward through new business and decrements,
  ``result_pols`` is S's report with the new business beside it, multiplying
  ``policy_count`` by 2.5 with every switch that ships off switched on multiplies every
  flow and every counted cell by 2.5 and moves no per-policy value, the ledgers among them,
  and the checks whose tolerances scale with the count close on a million policies.
* T5, validation: each malformed row of the table is refused as it is read, naming its
  point, a per-hospitalization limit or daily amount off the contract's menu among them;
  each assumption table, malformed or holding a value that is not a number in its range,
  is refused before a value of it is read, naming its lines, and a read below a table is
  refused naming the point; the future horizon is a Reference that bounds future business;
  a point past its cover, one the contract does not issue, a frame that would outrun the
  contract's longest cover, a ledger past its rider's cap, flagged or not, a Reference
  outside its domain, a rider's Reference every point reads that is not finite, and a
  loading that would take a day ledger past its limit are refused by the frame, each value
  one float past a bound, the menu's and the projection's References refused when not
  whole, each Reference a refusal prints written as the compiled model does not hold it,
  each refusal naming its point on a table labelled otherwise than by position; the edges
  of the interface and of each bound are
  accepted, one limb at its limit and the other one float short among them; and so is
  every state ``Medical_JP_S`` reaches, on each set of inputs on which those states
  differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` is what the generator makes
  of ``Medical_JP_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points, those read under References of their own under those
  References; each opening column read rather than recomputed, worked by hand where it
  departs from what the References give (UKLIB-SEC-PLAN.md K14): the lapse ratio and the
  cohort's share, each limb's ledger binding its room from ``t = 0``, both limbs exhausted
  ending cover at the close of month 0, the 先進医療 ledger and the flag that keeps an
  exhausted rider closed under a raised cap, the 入院一時金 count and its flag, and the
  waived share, the base waiver's among it; expense inflation on the valuation clock;
  acquisition and the initial commission on new business, renewal commission on the policy
  clock; the premium end, the surrender value and the waiver's close on the policy clock;
  the 定期 cover ending at its final renewal; the mortality cap at the terminal age, a NaN
  that reaches a bound, and each check failing a residual that is NaN; the values outside
  cover; the block; an in-force extract; the runner; the docstrings; the shared input
  tables; and what the default grid reaches.
* The C step's representation, in modelx: the claims total, a code of its own, and the four
  stay sums, the sums ``Medical_JP_S`` takes with ``sum``, are S's bits, written out as
  ``sum`` compensates from Python 3.12, and each band's stay arrays are S's tuples, on the
  shipped table and on one reshaped: Python 3.11's ``sum`` adds left to right, and there
  S's sums part from these, so their bits skip, naming 3.11, and the rest is held; each
  decode is S's reading of its text, on every value a column can hold; each padded array
  holds NaN or 0 where no file does, and its one reader refuses a key below it; each
  ``Data`` vector is the int64 or float64 its docstring states; each parameterless cell
  returns a Python number; the spec's sizes and the sample's recursion limit are what their
  comments derive; the runner rebuilds exactly when a source is newer; what the vectors
  cannot hold, or a cell cannot take, is refused; and a power past the largest float raises
  Python's own error.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid and
  its bound variants, at the contract's longest covers, where both limbs end cover, on
  keys written as floats and on assumption tables past the contract, each with the model's
  ``also``, every code no swept cell reads, which a test holds to the codes each cell takes
  in modelx, row by row; the refusals, message for message; every check failing a residual
  that is not a number; the deepest cold call of each chain on a 1 MiB stack; a Reference
  set late; and the runner.  ``test_compiled_conventions_jp.py`` holds C3, C4 on the
  committed points, with the same ``also``, and the release.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``jp_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (JPLIB-SEC-PLAN.md J6).  T2 and T3 over every S point
at every month, 245 cases, run by default on a core of 28, chosen so that between them they
reach every branch, every opening-state column, every kind of valuation month and both
sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``JPLIB_SEC_FULL=1`` is set.  So do the tests that project committed rows one at a
time beyond a core of them (:data:`GRIDS`), and the Reference edges beyond each
Reference's edge and NaN and an edge on each twin (:func:`_domain_params`), so that the
default run stays within five minutes.  They are never dropped: one leg of the CI matrix
sets it, and ``JPLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/jplib/tests/test_medical_jp_sec.py`` runs them alone.  Each splice row is
released once it has been read (``_release``), as ``run_sec.py --block`` releases its
points, and the swept models the module holds are frozen out of the collector
(``_freeze``).

**The aggregate limit's variants.**  The contract writes an aggregate limit of 1,000 or
1,095 days, and ``proj_len()`` holds a point to that menu through two References,
``limit_agg_short`` and ``limit_agg_long``.  A limit of 30 or 5 days, where the rooms
bind, is a point the contract does not issue, so the splice reads those variants' rows on
a second model of the same table, whose two References are 5 and 30 (:data:`BOUND_REFS`):
each case takes the model of its point's limit (:func:`_sec_of`).

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest.medical`` reads S under its default name, and reading a model under a name in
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
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated, codes,
    compiled_case, compiled_mismatches, exact_here, fingerprint_mismatches,
    frame_mismatches, full_sweep, generated_columns, reporting_cells, require_cython,
    run_compiled, sweep, temp_inputs, twin_mismatches)
from jp_sec_support import _MEDICAL_CODED, _medical_c4_also

SEC, TWIN = "Medical_JP_SEC", "Medical_JP_S"
TABLE = "model_point_table_sec.csv"
MORT, LAPSE = "mort_table.csv", "lapse_table.csv"
INC, LOS = "incidence_table.csv", "los_table.csv"
SPEC = SEC_SPECS[SEC]

# S's nine new-business points: the anchor cell, M40 終身, ¥5,000, 60-day and 1,095-day
# limits, the 先進医療 rider (1); the same F30 (2); M55 with the 120-day limit, the
# five-day floor and the 入院一時金 rider (3); M45 65歳払済 on the 1,000-day limit with the
# 三大疾病 特則 (4); F40 with surgery after the limit unpaid (5); M35 定期, ten-year renewable
# to 75, without the rider (6); M70 with the 120-day limit, the floor, the 入院一時金 rider
# and the 特定三疾病 waiver (7); F80 with the floor (8); and M20, the longest frame (9).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9)

# T2's months (JPLIB-SEC-PLAN.md §6.6): 1, the first month; 11 to 13, the anniversary and
# renewal commission's start; 34 to 37, where the lapse ratio crosses sel_lapse_ref, 0.2,
# at 35, 36 or 37 by point under the splice's loading; 59 to 61, lapse year 6 and a
# 受療率 band edge at every issue age, which are multiples of five; 119 to 121 and 239 to
# 241, the 定期 renewals, lapse year 21 and the 65歳払済 point's premium end at 240.  Then
# each point's own: its last two months, T - 2 and T - 1, the 定期 point's maturity at
# 479 among them; and :data:`POINT_MTHS`.  A month at or past a point's cover is left out.
# T3's: issued one month on, which puts the policy anniversaries a month off the
# valuation years, and twelve, which puts them back on; and later, more than a year after
# the valuation date (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Splice grid*).
SPLICE_MTHS = (1, 11, 12, 13, 34, 35, 36, 37, 59, 60, 61, 119, 120, 121, 239, 240, 241)
END_MTHS = (2, 1)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((7, 13), (4, 25))

# Each point's own months, measured under the splice's References: on every 先進医療 point
# the room under the splice's adv_cap of 151,000 binds from month 201 (200 to 202 on the
# anchor); the 入院一時金 count under its lump_max_count of 2 binds from month 182 on point
# 3 and 125 on point 7, used up the month after; the stay band edges at ages 35 and 65,
# months 180 and 540 on point 9 and 300 on the anchor; and the mortality cap binds in the
# first month of each 終身 point's terminal age, 12 (omega - x), 912 on the anchor and 456
# on point 8, every policy dying in it.
POINT_MTHS = {1: (200, 201, 202, 299, 300, 911, 912, 913),
              3: (181, 182, 183, 184),
              7: (124, 125, 126, 127),
              8: (455, 456, 457),
              9: (179, 180, 539, 540)}

# Five more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed in its columns alone, to reach what S's own points cannot:
#
# 10, S point 4, 65歳払済, with the 特定三疾病 waiver: the waiver's incidence closing at the
#   premium end, 240;
# 11, S point 6, 定期, with the waiver: the waiver on a renewable term to its maturity;
# 12, S point 9, issued at 20, with the five-day floor: the floor in the 15-34 stay band,
#   whose 2-day stays it lifts to 5;
# 13, S point 1 with an aggregate limit of 30 days: its 疾病 limb's room binds from month
#   189 and its 災害 limb's from 436 under the splice's References;
# 14, S point 3 with an aggregate limit of 5 days: both rooms bind from month 0, on the
#   120-day limit, the floor and the 入院一時金 rider.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.  13 and 14 are points the contract does not issue, whose rows are
# read on the bound model (the module docstring, :data:`BOUND`).
VARIANTS = {
    10: (4, {"policy_id": "MED-JP-9010", "waiver_3dis": True}),
    11: (6, {"policy_id": "MED-JP-9011", "waiver_3dis": True}),
    12: (9, {"policy_id": "MED-JP-9012", "min_days_5": True}),
    13: (1, {"policy_id": "MED-JP-9013", "limit_agg": 30}),
    14: (3, {"policy_id": "MED-JP-9014", "limit_agg": 5}),
}
VARIANT_MTHS = {10: (12, 239, 240, 241),
                11: (1, 60, 119, 120, 478),
                12: (1, 12, 179, 180),
                13: (1, 188, 189, 190, 435, 436, 437, 922),
                14: (1, 12, 182, 183, 742)}

# The variants whose aggregate limit is off the contract's menu, read on the bound model.
BOUND = frozenset({13, 14})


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
    """The months of cover from issue of an S row: Medical_JP_S's proj_len(), on its
    columns, the terminal ages of its shipped mortality table, 116 male and 118 female."""
    x = int(row["issue_age"])
    if row["chassis"] == "teiki":
        return 12 * 10 * ((80 - x) // 10)
    return 12 * ((116 if row["sex"] == "M" else 118) - x + 1)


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

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with JPLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 12): "the first anniversary: renewal commission, lapse year 2",
    ("derived", 1, 201): "the 先進医療 room binding at t = 0",
    ("derived", 1, 300): "the stay band moving to the 65+ row at t = 0",
    ("derived", 1, 912): "the mortality cap at the terminal age, every policy dying",
    ("derived", 1, 922): "the anchor cell after its cap: no policy in force",
    ("derived", 2, 35): "female, the lapse ratio crossing sel_lapse_ref",
    ("derived", 3, 120): "the 120-day limit, the floor and the 入院一時金 count",
    ("derived", 3, 183): "the 入院一時金 count used up at t = 0, flagged",
    ("derived", 4, 240): "the 65歳払済 premium end at t = 0: the surrender value starts",
    ("derived", 4, 862): "the 65歳払済 point after its cap, paid up",
    ("derived", 5, 61): "surgery after the limit unpaid",
    ("derived", 6, 120): "the 定期 point on a renewal, not repriced",
    ("derived", 6, 479): "the 定期 point in its last month: its maturity",
    ("derived", 7, 37): "the waiver point, a share waived, the lapse ratio crossing",
    ("derived", 7, 126): "the waiver point's 入院一時金 count used up",
    ("derived", 8, 456): "the oldest point's mortality cap",
    ("derived", 9, 180): "the stay band moving to the 35-64 row at t = 0",
    ("derived", 9, 1162): "the longest frame's last months",
    ("derived", 10, 240): "the waiver closing at the premium end",
    ("derived", 11, 120): "the waiver on a 定期 renewal",
    ("derived", 13, 189): "the 疾病 room binding at t = 0, the 災害 room not",
    ("derived", 13, 436): "both rooms binding at t = 0",
    ("derived", 14, 1): "a 5-day limit, both rooms bound from issue, its second month",
}
CORE_FUTURES = {
    (1, 12): "the anchor cell issued a year on, on the valuation anniversaries",
    (6, 1): "the 定期 chassis, issued a month off the valuation anniversaries",
    (7, 13): "the waiver point, more than a year on",
    (4, 25): "the 65歳払済 point, more than two years on",
    (13, 1): "a 30-day limit",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("JPLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6)"))

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input Medical reads on the valuation clock (D7): S inflates
# from issue and SEC from the valuation date, so at the shipped 1% the expenses of a point
# opened at d differ by 1.01^(d // 12), by design, and at 0 both factors are 1.  The clock
# itself is then asserted on its own, at the shipped rate.  There is no scenario table and
# no mortality improvement, so no input table moves with d.  The rest are switches that
# ship off, or caps that ship out of reach, each of which hides some of the state from any
# comparison:
#   sel_lapse_lambda, the selective-lapse loading on incidence, without which the lapse
#     ratio and the cohort's share reach no number;
#   age_basis_offset, at 0.5, which reads the mortality table between ages;
#   adv_cap, at 151,000, a cap the 先進医療 ledger reaches from month 201, without which
#     the room never binds and the ledger's column moves no number;
#   lump_max_count, at 2, a count the 入院一時金 ledger uses up from month 183 on point 3
#     and 126 on point 7.
# Each differs from the value it ships at, and from every value it could be mistaken for
# (UKLIB-SEC-PLAN.md §6.2, *Record — M3*).  The identity does not depend on the values,
# only on both models having the same ones.
SPLICED_REFS = {"inflation_rate": 0.0, "sel_lapse_lambda": 0.3, "age_basis_offset": 0.5,
                "adv_cap": 151000.0, "lump_max_count": 2.0}

# The splice's switches, for T4, at the shipped inflation.
SWITCHED_ON = {ref: value for ref, value in SPLICED_REFS.items() if ref != "inflation_rate"}

# The contract's menu of aggregate limits, moved on the bound model, which reads the
# variants of BOUND: 5 and 30 days in place of 1,000 and 1,095.  S holds no menu, and has no
# such Reference.
BOUND_REFS = {"limit_agg_short": 5, "limit_agg_long": 30}

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  Both tests compare result_pols column by column instead.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}
FUTURE_EXEMPT = SPLICE_EXEMPT

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1%, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf")
INFLATION_CELLS = frozenset({"expense_maint_pp", "expenses", "net_cf", "result_cf",
                             "check_net_cf_resid"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_agg_days_resid",
                       "check_day_limits_resid", "check_adv_ledger_resid",
                       "check_lump_ledger_resid", "check_waiver_roll_fwd_resid",
                       "check_net_cf_resid"})

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which may be evaluated before issue (R1, D4).
DECREMENT_RATES = ("mort_rate_base", "mort_rate", "mort_rate_mth", "lapse_rate",
                   "lapse_rate_mth", "inc_band", "inc_band_index", "inc_rate_base",
                   "inc_rate", "inc_rate_mth", "los_band", "los_band_index", "d_raw",
                   "d_pay_capped", "d_ben_capped", "d_ben_raw")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a rate,
# a share, a ledger per surviving policy, a clock or a flag, and must not move when the
# count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_death", "pols_lapse", "pols_term", "pols_maturity", "pols_payer", "premiums",
    "claims", "claim_expenses", "expenses", "commissions", "net_cf",
    "check_pols_roll_fwd_resid", "check_net_cf_resid", "result_cf", "result_pols",
    "result_days"})

# result_pols' columns, in its order: the count, the new business within it, the month's
# deaths, lapses, terminations and maturities in processing order, the payers, then S's
# rates and the waived share, which no count moves.  result_days' columns: the count,
# then S's per-policy days and ledgers, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_death", "pols_lapse", "pols_term",
               "pols_maturity", "pols_payer", "mort_rate", "lapse_rate", "inc_rate",
               "waived"]
OUTFLOWS = RESULT_POLS[2:6]
PER_POLICY = {"result_cf": (), "result_pols": tuple(RESULT_POLS[7:]),
              "result_days": ("d_pay", "d_ben", "agg_days_dis", "agg_days_acc",
                              "adv_paid", "lump_count", "term_rate")}

# S's three timings and BEF_NB, the one running in force adds; and the kinds, in
# result_cf's order, and their total, ALL, S's kind None, a code of its own from stage EC.
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("HOSP", "SURGERY", "ADVANCED", "LUMP", "LAPSE", "ALL")

# What each cell holds outside cover, before issue and from the month cover has ended, as
# its docstring says: no flow, no rate read at an age or a policy year the policy does not
# have, no band, no termination, no reimbursement, no lump sum, no waiver incidence, no
# surrender value.  The type is part of the value.  A count is a float in every branch and
# a flag a bool, because the C step types a cell by the values it returns
# (USLIB-SEC-PLAN.md F3).  The guard test also calls pols_if_at at each timing and claims at
# each kind and at None, all 0.0 but BEF_NB and BEF_DECR, which carry the count; the count,
# BEF_NB and BEF_DECR, and the cohort's share are 0 before issue and at t = proj_len(),
# where S's pols_if(proj_len()) is 0; and every ledger is 0 before issue.
OUTSIDE_COVER = {
    "is_active": False, "inc_band": 0, "los_band": 0, "mort_rate_base": 0.0,
    "lapse_rate": 0.0, "inc_rate_base": 0.0, "inc_rate": 0.0, "d_raw": 0.0,
    "d_pay_capped": 0.0, "d_ben_capped": 0.0, "d_ben_raw": 0.0, "term_rate": 0.0,
    "surg_ih_eff": 0.0, "adv_pay_pp": 0.0, "adv_claim_pp": 0.0, "lump_claims_pp": 0.0,
    "waiver_inc_mth": 0.0, "cv_pp": 0.0, "pols_death": 0.0, "pols_lapse": 0.0,
    "inc_band_index": -1, "los_band_index": -1,
    "pols_term": 0.0, "pols_maturity": 0.0, "pols_payer": 0.0, "premiums": 0.0,
    "claim_expenses": 0.0, "expenses": 0.0, "commissions": 0.0, "net_cf": 0.0}

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract and the rates, each keyed by a policy year or an attained age the policy does
# not have there.  The reads that guard themselves are held by their values in
# OUTSIDE_COVER instead.
IN_COVER_ONLY = ("age", "policy_year", "mort_rate", "mort_rate_mth", "lapse_rate_mth",
                 "sel_lapse_factor", "inc_rate_mth")

# The opening state, in the table's order, and the cells running in force and compiling
# add to Medical_JP_S's, each of which the symbol map must name: from stage EC the label,
# the decodes and the bands' positions in Data's vectors.
STATE = ("lapse_cum_init", "cohort_frac_init", "agg_days_dis_init", "agg_days_acc_init",
         "adv_paid_init", "adv_exhausted_init", "lump_count_init", "lump_exhausted_init",
         "waived_init")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "is_active",
             "end_mth", "pols_new_biz", *STATE, "cohort_frac", "point_id", "sex_code",
             "is_teiki", "is_short_pay", "inc_band_index", "los_band_index")

INFLATION = 0.01        # the shipped inflation_rate, which the inflation test reads

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached: the committed points'
# sweep runs about a dozen cells deep, and passes under this limit.  A backward recursion
# over the frame, through t + 1, opens a chain as long as the frame, and the shortest
# committed frame longer than a month is 12.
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
    the S policy is the twin's.  A row read under References of its own is found by
    :func:`_under`.
    """
    policy = table.at[s_point, "policy_id"]
    hit = table.index[(table["row_kind"] == kind) & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month)
                      & _shipped_refs(table)].tolist()
    assert len(hit) == 1, f"{kind} rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


def _shipped_refs(table):
    """Which rows of ``table`` were read from S at its own References: every row of a table
    without ``source_refs``, and the rows whose ``source_refs`` is blank."""
    if "source_refs" not in table.columns:
        return pd.Series(True, index=table.index)
    return table["source_refs"].isna()


def _under(table, s_point, month):
    """The ``point_id`` of the row read from S point ``s_point`` at month ``month`` under
    References of its own, the spec's ``derived_refs``."""
    policy = table.at[s_point, "policy_id"]
    hit = table.index[(table["row_kind"] == "derived")
                      & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month) & ~_shipped_refs(table)].tolist()
    assert len(hit) == 1, f"rows of S point {s_point} at month {month} under refs: {hit}"
    return hit[0]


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


def _freeze():
    """Collect what is garbage, then freeze everything still alive out of the collector.

    Each module fixture that sweeps a model calls this once its sweep is done, so that the
    collections after it, automatic or :func:`_release`'s, no longer scan the millions of
    objects a swept model holds, as uslib's SEC modules freeze theirs.  The collection
    first means no garbage is frozen with them.  The freeze is undone as the module ends
    (:func:`_collector`).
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


def _sec_inputs(tmp_path, table, edits=None):
    """A copy of the product directory whose SEC table is ``table``, other inputs changed by
    ``edits``, as :func:`jp_sec_support.temp_inputs` takes them; its SEC folder."""
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, edits=None):
    """Medical_JP_SEC read from a copy whose SEC table is ``edit(_committed())``."""
    folder = _sec_inputs(tmp_path, edit(_committed()), edits)
    return mx.read_model(folder, name=_name("edited"))


def _extract_label(point):
    """The label committed point ``point`` takes in an extract labelled
    :data:`EXTRACT_LABELS`, otherwise than by position."""
    return dict(zip(_committed().index, EXTRACT_LABELS))[point]


def _read_extract(tmp_path, edit=None, edits=None):
    """Medical_JP_SEC read from a copy whose SEC table is ``edit(_committed())``, edited by
    its own labels and then labelled :data:`EXTRACT_LABELS`, so that a refusal naming a
    point by its position, ``idx + 1``, names another (:func:`_on_extract`)."""
    table = edit(_committed()) if edit is not None else _committed()
    labels = dict(zip(_committed().index, EXTRACT_LABELS))
    folder = _sec_inputs(tmp_path, table.rename(index=labels), edits)
    return mx.read_model(folder, name=_name("extract"))


def _on_extract(message, point):
    """``message``, a refusal naming committed point ``point``, as it names the point on
    the extract :func:`_read_extract` reads, by its label there."""
    prefix = f"point_id {point}: "
    assert message.startswith(prefix), (message, point)
    return f"point_id {_extract_label(point)}: " + message[len(prefix):]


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
    printed ``79.0`` where the compiled model prints ``79`` among them, fails (M10's review,
    its finding 4).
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
    """Evaluate on an S point what the splice compares: the sweep, and one cell more.

    :func:`jp_sec_support.sweep` reaches ``Medical_JP_S``'s ``pols_if_at(t, "BEF_DECR")``
    nowhere, since S's ``pols_if`` is a recursion of its own; a cell S never evaluates is
    compared nowhere.  It is evaluated here over the frame, so the splice and the future
    comparison see it too.  The timing is passed through :func:`_code`, so the same sweep
    serves an SEC point.
    """
    sweep(proj)
    bef_decr = _code(proj, "BEF_DECR")
    for t in range(proj.proj_len()):
        proj.pols_if_at(t, bef_decr)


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


REPORTS = ("result_cf", "result_pols", "result_days")


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in two passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold),
    ``result_pols`` and ``result_days``, SEC row ``t`` against S row ``t + month``, frames
    ending together; then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every
    argument S cached inside its frame from ``month`` on, moved onto SEC's clock
    (:func:`_mismatches`).  Both to 1e-9 relative with no absolute floor
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M11): a floor of 1e-9 passes an error of 1% in
    any value below 1e-7, and the counts late in a long frame fall below 1e-8.  Then the
    cells of :data:`RESIDUALS` alone, at the floor of 1e-9: their exact value is 0, and the
    computed one moves by an ulp of what it closes when an opening state comes back from
    the CSV one ulp off.  Returns the mismatch lines, empty when the row is S's.
    """
    found = []
    for report in REPORTS:
        keep = columns if report == "result_cf" else None
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, t_offset=month, exempt=exempt | RESIDUALS,
                         atol=0.0)
    return found + _mismatches(s_proj, sec_proj, t_offset=month,
                               exempt=exempt | (set(s_proj.cells) - RESIDUALS))


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), at the assumptions both models are read
    under: frame by frame, then cell by cell over every cell of S's but
    :data:`SPLICE_EXEMPT`.  The shipped 1% expense inflation runs from issue in S and from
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
    """The cases this run makes rows for: the core, or every one under JPLIB_SEC_FULL."""
    return [case for case in cases if SEC_FULL or case in core]


# The two grids of a test that projects committed rows one at a time: the default run's
# core, and the rest, which run with JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6).
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]


def _rows_of(table, core, grid):
    """The labels of ``table`` a test of :data:`GRIDS` projects in ``grid``: on the core the
    rows ``core`` names, as (row_kind, S point, source_mth), read at the shipped References
    (:func:`_label`), and on the full grid every other row, so that the two grids together
    project every row once."""
    rows = {_label(table, *row) for row in core}
    return [label for label in table.index if (label in rows) == (grid == "core")]


def _sec_of(spliced, s_point):
    """The splice's SEC model that reads S point ``s_point``'s rows: the bound model for a
    variant of :data:`BOUND`, whose aggregate limit is off the contract's menu, and the
    splice's own for every other (the module docstring)."""
    return spliced[2] if s_point in BOUND else spliced[1]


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
    """Medical_JP_SEC read in place, as committed, and swept once, cold; what it met.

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
    model.close()


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """Medical_JP_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="module")
def s_model():
    """Medical_JP_S read in place, as committed, with every point swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it.  The swept model is then frozen out of the collector (:func:`_freeze`).
    """
    model = mx.read_model(model_path(TWIN), name=_name("s"))
    for key in point_keys(model):
        _sweep_s(projection(model, key))
    _freeze()
    yield model
    model.close()


@pytest.fixture(scope="module")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both: ``(s, sec,
    bound)``.

    S is read from a copy of the product directory whose table has the variants appended.
    SEC runs on the same assumption tables, and on a model point table of its own, built by
    the generator from the registered spec with its rows replaced by the cases this run
    selects, the core or the full grid (:func:`_selected`), and no row under References of
    its own, out of this S model, so each row opens with the state of the very run it is
    compared with.  The table is read twice: by ``sec``, at the contract's menu of
    aggregate limits, and by ``bound``, at :data:`BOUND_REFS`, for the variants of
    :data:`BOUND` (:func:`_sec_of`).  No input table moves with ``d``: Medical's one
    valuation-clock input is the ``inflation_rate`` Reference.  Every S point is then swept
    (:func:`_sweep_s`), and stays swept, frozen out of the collector (:func:`_freeze`);
    each SEC row is projected by the case that compares it and released once compared, and
    collected (:func:`_settle`).
    """
    root = tmp_path_factory.mktemp("spliced")
    s_folder = temp_inputs(root / "s", model_path(TWIN),
                           model_points=_s_table_with_variants())
    s = mx.read_model(s_folder, name=_name("s_spliced"))
    for ref, value in SPLICED_REFS.items():
        setattr(s.Projection, ref, value)
    derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)]
    spec = dataclasses.replace(SPEC, derived=tuple(derived),
                               future=tuple(_selected(FUTURES, CORE_FUTURES)),
                               derived_refs={})
    table, companions = build_sec_table(spec, s)
    assert companions == {}
    sec_folder = _sec_inputs(root / "sec", table)
    sec = mx.read_model(sec_folder, name=_name("sec_spliced"))
    bound = mx.read_model(sec_folder, name=_name("sec_bound"))
    for ref, value in SPLICED_REFS.items():
        setattr(sec.Projection, ref, value)
    for ref, value in {**SPLICED_REFS, **BOUND_REFS}.items():
        setattr(bound.Projection, ref, value)
    for key in point_keys(s):
        _sweep_s(projection(s, key))
    _freeze()
    yield s, sec, bound
    bound.close()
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
    """The selective-lapse loading's argument in month ``t``, ``w_cum - w_ref``."""
    return x.lapse_cum(t) - x.sel_lapse_ref


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use: a
# lapse ratio and a cohort's share, each ledger under way, the 入院一時金 count used up and
# flagged, a share waived, the loading's argument past 0, a room binding at t = 0 and the
# premium end there.  Later in the frame, every branch and both sides of each min and max
# the full grid reaches: the lapse table's last year, the loading's max, each band's edge
# crossed, the floor, the 特則's exempt days, surgery after the limit unpaid, each room
# binding and not, the proportional benefit scaling under it, the 先進医療 room binding and
# not, the top-up below its cap, the 入院一時金 count's room binding and not, the waiver's
# incidence and its close at the premium end, the surrender value, the mortality cap
# binding, a 定期 maturity and a 終身 frame's end with no policy left.  The adv_exhausted
# flag is never 1 on the splice's rows, the ledger reaching the cap only at a monthly
# frequency of 1, and the termination is never reached from their state; both are held by
# the K14 tests.
AT_VALUATION = {
    "a lapse ratio carried": lambda x: x.lapse_cum_init() > 0.0,
    "the cohort's share below 1": lambda x: x.cohort_frac_init() < 1.0,
    "a 疾病 ledger carried": lambda x: x.agg_days_dis_init() > 0.0,
    "a 災害 ledger carried": lambda x: x.agg_days_acc_init() > 0.0,
    "a 先進医療 ledger carried": lambda x: x.adv_paid_init() > 0.0,
    "a 入院一時金 count carried": lambda x: x.lump_count_init() > 0.0,
    "the 入院一時金 count used up, flagged": lambda x: x.lump_exhausted_init(),
    "a share waived at t = 0": lambda x: x.waived_init() > 0.0,
    "the loading's argument past 0 at t = 0": lambda x: _excess(x, 0) > 0.0,
    "the 疾病 room binding at t = 0": lambda x: (
        x.is_active(0) and x.d_pay_dis(0) < x.d_pay(0)),
    "the premium end at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.duration_mth_init() == x.prem_end_month()),
}
IN_FRAME = {
    "inside the lapse table": lambda x, t: x.policy_year(t) <= x.data.lapse_last_year(),
    "past the lapse table's last year": lambda x, t: (
        x.is_active(t) and x.policy_year(t) > x.data.lapse_last_year()),
    "the loading's argument at 0": lambda x, t: _excess(x, t) <= 0.0,
    "the loading's argument past 0": lambda x, t: _excess(x, t) > 0.0,
    "a 受療率 band edge crossed": lambda x, t: (
        t > 0 and x.is_active(t - 1) and x.is_active(t)
        and x.inc_band(t) != x.inc_band(t - 1)),
    "a stay band edge crossed": lambda x, t: (
        t > 0 and x.is_active(t - 1) and x.is_active(t)
        and x.los_band(t) != x.los_band(t - 1)),
    "the five-day floor lifting a stay": lambda x, t: (
        x.is_active(t) and x.d_ben_capped(t) > x.d_pay_capped(t)),
    "the 特則's days outside the count": lambda x, t: x.d_ben_free(t) > 0.0,
    "surgery after the limit unpaid": lambda x, t: (
        x.is_active(t) and not x.surg_after_limit() and x.surg_ih_eff(t) > 0.0),
    "the 疾病 room binding": lambda x, t: (
        x.is_active(t) and x.d_pay_dis(t) < x.d_pay(t)),
    "the 疾病 room not binding": lambda x, t: (
        x.is_active(t) and 0.0 < x.d_pay(t) == x.d_pay_dis(t)),
    "the 災害 room binding": lambda x, t: (
        x.is_active(t) and x.d_pay_acc(t) < x.d_pay(t)),
    "the 災害 room not binding": lambda x, t: (
        x.is_active(t) and 0.0 < x.d_pay(t) == x.d_pay_acc(t)),
    "the 先進医療 room binding": lambda x, t: (
        x.is_active(t) and x.adv_rider() and x.adv_pay_pp(t) < x.adv_sev),
    "the 先進医療 room not binding": lambda x, t: (
        x.is_active(t) and x.adv_rider() and x.adv_pay_pp(t) == x.adv_sev),
    "the 入院一時金 room binding": lambda x, t: (
        x.is_active(t) and x.lump_rider() and not x.lump_exhausted_init()
        and x.lump_claims_pp(t) < x.inc_rate_mth(t)),
    "the 入院一時金 room not binding": lambda x, t: (
        x.lump_rider() and 0.0 < x.lump_claims_pp(t) == x.inc_rate_mth(t)),
    "a waiver entrant": lambda x, t: x.waiver_inc_mth(t) > 0.0,
    "the waiver closed at the premium end": lambda x, t: (
        x.waiver_3dis() and x.is_active(t) and x.duration_mth(t) >= x.prem_end_month()),
    "a surrender value": lambda x, t: x.cv_pp(t) > 0.0,
    "the mortality cap binding": lambda x, t: (
        x.is_active(t) and x.mort_rate(t) == 1.0 and x.pols_if(t) > 0.0),
    "a 定期 maturity": lambda x, t: x.pols_maturity(t) > 0.0,
    "a 終身 frame's end with no policy left": lambda x, t: (
        x.chassis() == "shushin" and t == x.proj_len() - 1 and x.pols_if(t) == 0.0),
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
    policy month passed as ``t`` (R1a) and a recursion based at the wrong month.  The frame
    comparisons read SEC row ``t`` against S row ``t + d`` in every column of
    ``result_cf``, ``result_pols`` and ``result_days`` both reports hold, and fail frames
    that end apart.  The cell comparison then evaluates every cell of S's but
    :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month ``d``
    on, moved onto SEC's clock: the counts at every timing, the lapse ratio and its
    loading, each limb's ledger and room, the riders' ledgers and their rooms, the waived
    share and the benefit days among them.  Each compares to 1e-9 relative with no absolute
    floor, but the residuals, which keep the floor of 1e-9 (:func:`_compare`).  An S cell
    this model lacked would fail it.

    The months where a room binds are the ones that see a ledger's column carried wrong:
    at the shipped References no ledger binds, so a ledger lost at the valuation date moves
    no cash flow, but under the splice's caps and on the variants with an aggregate limit
    of 30 or 5 days each binds, and its column decides the benefit.  The row is then
    recorded for the rules test and released (:func:`_settle`).
    """
    s, sec = spliced[0], _sec_of(spliced, s_point)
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
    ``result_cf``, ``result_days`` and every column of ``result_pols`` S's has, and every
    cell of S's but :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own
    frame, moved ``k`` later.  Each compares as the splice compares, with no absolute floor
    but on the residuals (:func:`_compare`).  Before issue every column of ``result_cf``
    and ``result_pols`` is an exact zero, and the policies arrive in month ``k`` as new
    business.

    The last assertions are R1 and D4's base rule made testable.  After the reports, no
    decrement rate or read keyed by an attained age or a policy year has been evaluated at
    a month before issue.  A recursion based at ``t == 0`` rather than at ``t_entry()``,
    or a decrement count that evaluates its rate before asking whether the month is in
    cover, still gives the right numbers.  This is the only test that sees the first, and
    the guard test sees the second too.  The pre-issue rows are asserted present before
    they are asserted zero, in both reports: a frame that opened at issue would have none,
    and its zeros would hold of nothing.
    """
    s, sec = spliced[0], _sec_of(spliced, s_point)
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
      a point in force past it.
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
# Data's first reads of its tables.  Measured at M10 on a model just read, at the longest
# cover of each chassis with every rider, 特則 and switch on: a cold net_cf in the last
# month runs 12 cells beyond its chain, the count's head and the cohort's share 6, the
# lapse ratio 5, each day ledger 7, the 入院一時金 count 9, the waived share 4 and the
# 先進医療 ledger 3, issued now or 120 months on, on either chassis; at M9, before the
# tables were read through Data's arrays, the count's head, the cohort's share and the
# lapse ratio ran 7 and the 入院一時金 count 11.  Term's 16, as for uslib's and uklib's Term
# (USLIB-SEC-PLAN.md D5).  Any chain of two cells a month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# The contract's longest cover (product-spec.md, held by proj_len()), from issue_age_min,
# 20, to omega_age_max + 1, 119, 99 years, 1,188 months, on either chassis: a female 終身
# point to her terminal age, 118, and a 定期 point renewing every year to 119, under
# TEIKI_LONGEST.  Beside them the 定期 point as shipped, renewing every ten years to 80,
# 60 years, 720 months.
YOUNGEST = 20

# The References a 定期 point at the contract's longest cover is read under: renewing every
# year to omega_age_max + 1, the latest expiry proj_len() admits.  Product-wide, so a row
# under them is read on a model of its own.
TEIKI_LONGEST = {"teiki_expiry_age": 119.0, "teiki_renewal_term": 1.0}

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, each on an ItemSpace made afresh: (cell, the timing it takes, or None).  The
# count, the cohort's share in force and the lapse ratio it feeds, whose chains run beside
# the count's, the two day ledgers, the 先進医療 ledger, the 入院一時金 count and the
# waived share; and net_cf over them.  With every rider, 特則 and switch on, every chain
# runs the frame's length.
CHAIN_HEADS = (("net_cf", None), ("pols_if_at", "BEF_NB"), ("cohort_frac", None),
               ("lapse_cum", None), ("agg_days_dis", None), ("agg_days_acc", None),
               ("adv_paid", None), ("lump_count", None), ("waived", None))


def _longest_rows():
    """Each chassis at the contract's longest cover, and the 定期 point as shipped, every
    rider, 特則 and switch on, and each row's frame, ``t_entry()`` and the References it is
    read under beside :data:`SWITCHED_ON`.

    S point 2's twin, the female 終身 point, and S point 6's twin, the 定期 point, each
    issued at 20 with the five-day floor, both riders, the 三大疾病 特則 and the waiver
    switched on, and issued now and 120 months on, the shipped ``future_horizon_mth``: the
    終身 point to her terminal age, frames of 1,188 and 1,308 months; the 定期 point
    renewing every year to 119 under :data:`TEIKI_LONGEST`, 1,188 and 1,308 months, the
    deepest chains of all (M10's review, its finding 2); and the 定期 point renewing every
    ten years to 80, as shipped, 720 and 840 months.  Each chain stops at ``t_entry()``.
    The shipped tables serve them all: the mortality table runs from 20.  Returns ``(rows,
    frames)``, each frame ``(label, proj_len(), t_entry(), References)``.
    """
    committed = _committed()
    shushin, teiki = _label(committed, "twin", 2, 0), _label(committed, "twin", 6, 0)
    top = committed.index.max()
    rows = committed.loc[[shushin, shushin, teiki, teiki, teiki, teiki]].assign(
        issue_age=YOUNGEST, min_days_5=True, adv_rider=True, lump_rider=True,
        tokusoku_3dis=True, waiver_3dis=True,
    ).set_axis([shushin, top + 1, teiki, top + 2, top + 3, top + 4]).rename_axis("point_id")
    rows = _set("duration_mth", [top + 1, top + 2, top + 4], -120)(rows)
    frames = ((shushin, 1188, 0, {}), (top + 1, 1308, 120, {}),
              (top + 3, 1188, 0, TEIKI_LONGEST), (top + 4, 1308, 120, TEIKI_LONGEST),
              (teiki, 720, 0, {}), (top + 2, 840, 120, {}))
    return rows, frames


# The rows of _longest_rows() called cold by default, by position: the 終身 point issued
# now, the 定期 point renewing every year to 119 issued 120 months on, the deepest chain of
# all, its chains stopping at t_entry() 120, and the 定期 point as shipped issued now; every
# row with JPLIB_SEC_FULL=1 (J6).  Each chain's depth is its frame less t_entry(), the same
# 1,188 months now and 120 months on.
COLD_CORE = (0, 3, 4)


def _cold_frames():
    """The frames of :func:`_longest_rows` this run calls cold: :data:`COLD_CORE` by
    default, and every one with ``JPLIB_SEC_FULL=1``."""
    _, frames = _longest_rows()
    return [frame for i, frame in enumerate(frames) if SEC_FULL or i in COLD_CORE]


def _deepest_stack(proj, cell, args):
    """The cells on modelx's stack where ``cell(*args)`` on ``proj`` runs deepest, from the
    call down, each by name: as many as the call runs deep."""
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


@pytest.fixture(scope="module")
def cold_calls(tmp_path_factory):
    """Each of :data:`CHAIN_HEADS` called cold in the last month of each row of
    :func:`_longest_rows`, under modelx's stack trace: ``{(label, cell): (proj_len,
    t_entry, args, stack)}``, ``stack`` the cells on the call's deepest path, from the call
    down (:func:`_deepest_stack`).

    One model is read for each row the run calls (:func:`_cold_frames`), with
    :data:`SWITCHED_ON` and the row's own References set before it computes anything, and
    each call is made on an ItemSpace of its own, made afresh and released once called
    (:func:`_release`), so that nothing of the row is cached as the call starts and its
    chain runs its whole length; the first call on each model pays Data's first reads of its
    tables too, which :data:`CHAIN_OVERHEAD` allows.  The two tests below read the same
    calls, which are made once.
    """
    rows, _ = _longest_rows()
    folder = _sec_inputs(tmp_path_factory.mktemp("cold"), rows)
    calls = {}
    with warnings.catch_warnings():
        # modelx warns as its stack trace starts and stops, which is all this does with it.
        warnings.filterwarnings("ignore", "call stack trace", UserWarning)
        for label, _, _, refs in _cold_frames():
            model = mx.read_model(folder, name=_name("cold"))
            try:
                for ref, value in {**SWITCHED_ON, **refs}.items():
                    setattr(model.Projection, ref, value)
                key = _key(model, label)
                for cell, timing in CHAIN_HEADS:
                    p = projection(model, key)
                    last = p.proj_len() - 1
                    args = (last,) if timing is None else (last, _code(p, timing))
                    calls[label, cell] = (p.proj_len(), p.t_entry(), args,
                                          _deepest_stack(p, cell, args))
                    del p
                    _release(model, key, collect=True)
            finally:
                model.close()
    return calls


def test_every_chain_runs_one_cell_a_month_from_a_cold_start(cold_calls):
    """Called cold, each chain runs one cell a month back to ``t_entry()``, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of two cells a month, which gives the same numbers, needs twice the stack on
    every platform (F7); ``Medical_JP_S``'s count chain runs three cells a month, its cold
    ``net_cf`` 3,568 deep at the longest cover.  On an ItemSpace made afresh nothing is
    cached, so modelx's stack trace counts how deep a call runs, against one cell a month
    back to ``t_entry()`` and :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in
    the last month of the frame, each on an ItemSpace of its own, with :data:`SWITCHED_ON`
    set, at the contract's longest cover on each chassis and on the 定期 point as shipped,
    issued at 20, now and 120 months on, every rider on (:func:`_longest_rows`,
    :func:`cold_calls`), each row's frame asserted first, as uslib's §7.5 *Record — M5* and
    uklib's M1 ask.  By default three rows, the 終身 point now, the deepest chain 120 months
    on and the 定期 point as shipped now (:data:`COLD_CORE`); every row on the full grid.
    """
    found = []
    for label, months, entry, _ in _cold_frames():
        for cell, _ in CHAIN_HEADS:
            frame, first, args, stack = cold_calls[label, cell]
            assert (frame, first) == (months, entry), label
            depth, chain = len(stack), args[0] - first
            if not chain <= depth <= chain + CHAIN_OVERHEAD:
                found.append(f"point {label}: {cell}{args} cold runs {depth} cells deep, "
                             f"where one cell a month back to t_entry() {first} is {chain} "
                             f"and {CHAIN_OVERHEAD} more are allowed")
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
    or ``+`` on numbers, ``duration_mth(t) // 12``, builds none.  This is uklib's form whole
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


# The cells the eight chains recurse through, one a chain: the count, the cohort's share,
# the lapse ratio, the two day ledgers, the 先進医療 ledger, the 入院一時金 count and the
# waived share.  Each must be among those the test below checks.
CHAIN_CELLS = frozenset({"pols_if_at", "cohort_frac", "lapse_cum", "agg_days_dis",
                         "agg_days_acc", "adv_paid", "lump_count", "waived"})


def test_no_cell_a_chain_recurses_through_formats_a_refusal(cold_calls, sec_model):
    """No cell a cold call's deepest path holds more than once formats a refusal
    (JPLIB-SEC-PLAN.md §0, after UKLIB-SEC-PLAN.md's M10).

    A compiled cell's C frame holds the code that formats each of its messages, whether a
    run reaches it or not, and a chain holds a frame of each cell it recurses through at
    each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
    recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB of C
    stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So every
    refusal of this model whose message is formatted sits in a cell no chain recurses
    through: ``proj_len()``, which every report reads first, and ``mort_rate_at_age``,
    ``inc_band_index`` and ``los_band_index``, which name an age below their table, each
    held once at a chain's foot.  On each row of :func:`_cold_frames` issued now, each of
    :data:`CHAIN_HEADS` is called cold in the last month, under modelx's stack trace, with
    :data:`SWITCHED_ON` set (:func:`cold_calls`), and the cells on the stack at its deepest
    point are counted.  A cell held there twice or more is one a chain recurses through;
    none of them may raise other than one exception on one string constant, nor format text
    anywhere in its formula (:func:`_text_faults`): the frame holds a message's code whether
    or not its branch runs.  :data:`CHAIN_CELLS` must be among the cells checked, or the
    test would check less than it says.
    """
    found, checked = [], set()
    for label, _, entry, _ in _cold_frames():
        if entry != 0:
            continue
        for cell, _ in CHAIN_HEADS:
            _, _, args, stack = cold_calls[label, cell]
            assert len(stack) > args[0], (label, cell, len(stack))
            held = {name for name in stack if stack.count(name) > 1}
            checked |= held
            for name in sorted(held):
                faults = _text_faults(sec_model.Projection.cells[name])
                if faults:
                    found.append(f"point {label}: {cell}{args}: {name}, held "
                                 f"{stack.count(name)} times on the deepest path, formats "
                                 f"text: {faults}")
    assert CHAIN_CELLS <= checked, sorted(checked)
    assert not found, found


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_count_rolls_forward_through_new_business_and_decrements(sec_model):
    """The count leaves month t by its deaths, lapses, terminations and maturities.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the four outflows of month ``t``, to 1e-12.  The
    count carried into ``t = proj_len()`` is 0, S's ``pols_if(proj_len())``, the survivors
    of the last month leaving by maturity, so the step from the last row closes too.  And
    the count carried into the next month is exactly the end-of-month count,
    ``pols_if_at(t, "AFT_DECR")``, in every month but the last, where the end-of-month
    count is 0 and the survivors mature.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t``, plus the new business of ``t + 1``, and row 0 opens from
    ``pols_if_init()``.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        last = p.proj_len() - 1
        for t in range(p.proj_len()):
            out = p.pols_death(t) + p.pols_lapse(t) + p.pols_term(t) + p.pols_maturity(t)
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out, abs=1e-12), (point_id, t)
            if t < last:
                assert p.pols_if_at(t, aft) == p.pols_if_at(t + 1, bef_nb), (point_id, t)
        assert p.pols_if_at(last, aft) == 0.0 and p.pols_if_at(last + 1, bef_nb) == 0.0
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        carried = (pols["pols_if"] - pols[OUTFLOWS].sum(axis=1)).shift(1)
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

# What T4 sets on the committed table: the splice's two switches, the loading and the age
# offset, and no cap.  The committed rows read under References of their own hold each room
# binding at the shipped caps, the 先進医療 room, each limb's and both, and two counts used
# up and flagged; a cap lowered to the splice's would refuse their ledgers, as proj_len()
# refuses a ledger past its cap.
COUNT_REFS = {ref: value for ref, value in SWITCHED_ON.items()
              if ref in ("sel_lapse_lambda", "age_basis_offset")}

# The rows T4 scales by default, as (row_kind, S point, source_mth), between them nonzero
# in every counted cell: the 定期 twin, issued at the valuation date and maturing; the F80
# twin, the floor and the 先進医療 rider; the waiver point in force, a share waived and the
# 入院一時金 count under way; the 定期 point in its last month; the anchor cell at its
# mortality cap; and the waiver point issued 13 months on.  The 入院一時金 point's three
# rows read under References of their own, its count used up and flagged at 200, its 疾病
# room binding at 600 and both rooms at 450, and the terminated row join them
# (:func:`_scaled_tables`); every other row is scaled on the full grid.
COUNT_CORE = (("twin", 6, 0), ("twin", 8, 0), ("derived", 7, 60), ("derived", 6, 479),
              ("derived", 1, 912), ("future", 7, -13))


def _scaled_tables():
    """The table T4 scales: the committed one, with one row more, the 定期 point in its last
    month with both its ledgers at their limit, whose survivors of month 0 then terminate
    rather than mature, since no S run reaches the termination (K14); and the labels of the
    core, the rows of :data:`COUNT_CORE`, the 入院一時金 point's rows at 200, 600 and 450,
    read under References of their own, and the terminated row.  Returns ``(table,
    core)``."""
    table = _committed()
    top = table.index.max() + 1
    core = {*_rows_of(table, COUNT_CORE, "core"), _under(table, 3, 200),
            _under(table, 3, 600), _under(table, 3, 450), top}
    ended = table.loc[[_label(table, "derived", 6, 479)]].assign(
        agg_days_dis_init=1095.0, agg_days_acc_init=1095.0)
    return pd.concat([table, ended.set_axis(pd.Index([top], name="point_id"))]), core

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 where claims overtake premiums.
CANCELLING = frozenset({"net_cf"})


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path, grid):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same per
    policy.

    The committed table, and a copy with every count multiplied by :data:`COUNT_FACTOR`, are
    each read with :data:`COUNT_REFS` set before either computes anything: the switches that
    ship off, at the splice's values, so that every flow is nonzero on some point and the
    loading reads the lapse ratio, and the shipped caps, at which the rows read under
    References of their own hold each room binding and two counts used up.  On every point
    ``result_cf`` and the counts of ``result_pols`` and ``result_days`` are 2.5 times the
    committed table's, element by element, to 1e-12 relative: a scaled count is a computed
    float, which may come back from the CSV within two ulps (``jp_sec_support``'s module
    docstring).  The per-policy columns, :data:`PER_POLICY`, are the committed table's
    exactly: the rates, the waived share, the benefit days and every ledger.  So is every
    other cell of :data:`COUNTED`, at every argument the sweep of the committed table's
    point cached, :data:`CANCELLING`'s ``net_cf`` to 1e-12 of its largest magnitude on the
    point, where it crosses 0: the count at each timing and the claims of each kind, which
    no report shows, among them, and the residuals, a rounding about 0 on that many
    policies, to the residuals' floor of 1e-9.  And every cell outside :data:`COUNTED` (the
    ledgers, the lapse ratio, the cohort's share, the loading and every rate, both clocks,
    the flags) agrees bit for bit at every argument that sweep cached.  So a flow that
    dropped the count, or read it as whole policies, which a table of counts of 1 hides from
    every comparison with S and a count doubled hides here, fails, and so does a lapse ratio
    taken as the lapses over the point's count, S's form, which a count of 2.5 would move.
    Each counted cell but the residuals is nonzero on some point of the core: so the table
    holds one row more, whose policies terminate (:func:`_scaled_tables`).  The default run
    scales the core's rows and ``JPLIB_SEC_FULL=1`` every other (:data:`GRIDS`).
    """
    table, core = _scaled_tables()
    rows = [label for label in table.index if (label in core) == (grid == "core")]
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled"))
    counted = sorted(COUNTED - set(REPORTS))
    nonzero = set()
    try:
        for model in (base, scaled):
            for ref, value in COUNT_REFS.items():
                setattr(model.Projection, ref, value)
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
    if grid == "core":
        want = set(counted) - RESIDUALS
        assert want <= nonzero, f"0 on every point: {sorted(want - nonzero)}"


# The rows the million-policy test projects by default, as (row_kind, S point,
# source_mth): the 定期 twin, the waiver twin and the F80 twin, the waiver point in force and
# issued 13 months on, on which the cash residual passes its unscaled tolerance, the 定期
# point in its last month and the anchor cell at its mortality cap; every other row on the
# full grid.
MILLION_CORE = (("twin", 6, 0), ("twin", 7, 0), ("twin", 8, 0), ("derived", 7, 60),
                ("derived", 6, 479), ("derived", 1, 912), ("future", 7, -13))


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_a_million_policies(tmp_path, grid):
    """The count checks scale their tolerances with the count, and close at 1e6.

    A residual is rounding on that many policies, so ``check_pols_roll_fwd`` holds its
    residual to ``roll_fwd_tol``, 1e-10, times ``max(policy_count(), 1)``, and
    ``check_net_cf`` to ``cash_tol``, 1e-6, times the same, where ``Medical_JP_S``'s
    tolerances are absolute: at the counts the other tests use, one policy or less, the two
    are one.  So the committed points are projected from a copy where each counts a million
    policies, the core's rows by default and every other with ``JPLIB_SEC_FULL=1``
    (:data:`MILLION_CORE`, :data:`GRIDS`): every check closes on each, and on some point of
    the core the largest residual of each of the two exceeds its unscaled tolerance, so the
    scaling is what closes it (USLIB-SEC-PLAN.md §5.2, T4, precised at M10).  The ledger
    checks hold a per-policy quantity, which no count moves, and keep ``Medical_JP_S``'s
    tolerances.
    """
    table = _committed()
    rows = _rows_of(table, MILLION_CORE, grid)
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e6)),
                          name=_name("million"))
    unscaled = {"check_pols_roll_fwd_resid": 1e-10, "check_net_cf_resid": 1e-6}
    checks = ("check_pols_roll_fwd", "check_agg_days", "check_day_limits",
              "check_adv_ledger", "check_lump_ledger", "check_waiver_roll_fwd",
              "check_net_cf")
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if point_id not in rows:
                continue
            p = projection(model, key)
            assert p.policy_count() == 1e6
            for check in checks:
                assert getattr(p, check)() is True, (point_id, check)
            for check, tol in unscaled.items():
                worst = max(abs(p.cells[check](t)) for t in range(p.proj_len()))
                if worst > tol:
                    past.add(check)
            _release(model, key)
    finally:
        model.close()
    if grid == "core":
        assert past == set(unscaled), past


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
# at 60; 11, the 入院一時金 point at 120; 12, the waiver point at 60, a share waived; 13,
# the 65歳払済 point at 240, on the 1,000-day limit; 14, the 定期 point in its last month,
# 479, without the 先進医療 rider; 15, the point issued at 20, at 180; 16, the anchor cell
# at 912; 17, the waiver point issued 13 months on; then the rows read under References of
# their own: 18, the 入院一時金 point at 590, its 災害 room binding; 19, the anchor cell at
# 133, its 先進医療 room binding; 20, the 入院一時金 point at 200, its count used up and
# flagged; 21, the same at 600, its 疾病 room binding; 22, the same at 450, both rooms
# binding, its count used up and flagged.  A {file} in a message is the table's filename:
# every case is read by one model, from a file of its own (the malformed fixture).  Each
# range is held one float past its edge, ``math.nextafter``, but where pandas' default
# parser cannot read that float back: a ledger one float past the 1,000-day limit,
# 1000.0000000000001, reads as 1,000, so that case is two floats past, the first it reads.

ALL_POINTS = list(range(1, 23))

# The float next below 0 and next above 1, the first values outside a share's range or a
# domain from 0, and the first past the 1,095-day limit and past 2**53 (the parser reads
# each back exactly).
_BELOW = math.nextafter(0.0, -1.0)
_ABOVE = math.nextafter(1.0, 2.0)
_PAST_LONG = math.nextafter(1095.0, 2000.0)
_PAST_SHORT = math.nextafter(math.nextafter(1000.0, 2000.0), 2000.0)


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


def _rider(column, rider, points):
    return (f"{{file}}: {column} must be 0 unless {rider} is attached; it is not at "
            f"point_id {points}")


MALFORMED = [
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
    ("a fractional duration", _set("duration_mth", [10], 60.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [10]"),
    ("a blank duration", _set("duration_mth", [17], float("nan")),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [17]"),
    ("a text duration", _set("duration_mth", [12], "x60"),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [12]"),
    # numpy casts a float past int64 to the least int64, a policy issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [10], 1e19),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [10]"),
    ("durations of 2**53 months at two points", _set("duration_mth", [10, 12], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [10, 12]"),
    ("issued beyond the horizon", _set("duration_mth", [17], -121),
     "{file}: duration_mth must be -120 or more, a policy issued at most 120 months after "
     "the valuation date; it is not at point_id [17]"),
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *STATE, "chassis", "issue_age", "sex",
                     "daily_amount", "limit_per_hosp", "limit_agg", "prem_period",
                     "premium", "prem_mode", "surg_mult_ih", "surg_mult_op", "min_days_5",
                     "adv_rider", "lump_rider", "tokusoku_3dis", "waiver_3dis",
                     "surg_after_limit")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[10]].assign(policy_id="MED-JP-9099")]),
     "{file}: point_id [10] appears more than once"),
    # Medical_JP_S reads each flag with bool(), which reads a blank, NaN, as True and any
    # text, "False" and "0" among it, as True too.  A blank leaves the column's other cells
    # bools as read; a text cell, or a number among bools, makes the whole column text as
    # it is read, every cell of which bool() would misread, so every point is named.
    ("a blank flag", _set("adv_rider", [3], float("nan")), _flag("adv_rider", [3])),
    ("a flag written yes", _set("lump_rider", [2], "yes"), _flag("lump_rider", ALL_POINTS)),
    ("a flag of 2", _set("min_days_5", [1], 2), _flag("min_days_5", ALL_POINTS)),
    ("a flag of 1 among bools", _set("waiver_3dis", [7], 1),
     _flag("waiver_3dis", ALL_POINTS)),
    ("a flag of 0.5", _set("tokusoku_3dis", [4], 0.5), _flag("tokusoku_3dis", ALL_POINTS)),
    ("an unknown chassis", _set("chassis", [2], "both"),
     "{file}: chassis must be shushin or teiki; it is not at point_id [2]"),
    ("an unknown sex", _set("sex", [2], "X"),
     "{file}: sex must be M or F; it is not at point_id [2]"),
    ("an unknown premium period", _set("prem_period", [4], "to_60"),
     "{file}: prem_period must be whole_life or to_65; it is not at point_id [4]"),
    ("an unknown premium mode", _set("prem_mode", [5], "quarterly"),
     "{file}: prem_mode must be monthly or semiannual or annual; it is not at point_id "
     "[5]"),
    ("a blank issue age", _set("issue_age", [1], float("nan")),
     "{file}: issue_age must be a finite number; it is not at point_id [1]"),
    ("an infinite issue age", _set("issue_age", [2], float("inf")),
     "{file}: issue_age must be a finite number; it is not at point_id [2]"),
    ("a text issue age", _set("issue_age", [3], "x55"),
     "{file}: issue_age must be a finite number; it is not at point_id [3]"),
    # numpy casts a number past int64 to the least int64, without a word: the table refuses
    # an age of 2**53 or more, which an int64 vector cannot hold whole.
    ("an issue age past int64", _set("issue_age", [1], 1e19),
     "{file}: issue_age must be below 2**53 in size; it is not at point_id [1]"),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53),
     "{file}: issue_age must be below 2**53 in size; it is not at point_id [1]"),
    # The contract writes a per-hospitalization limit of 60 or 120 days and a daily amount
    # of 3,000 to 15,000 yen in six steps, menus Data holds as it holds a code.
    ("a limit of 90 days", _set("limit_per_hosp", [1], 90),
     "{file}: limit_per_hosp must be 60 or 120 days; it is not at point_id [1]"),
    ("a limit of 60.5 days", _set("limit_per_hosp", [3], 60.5),
     "{file}: limit_per_hosp must be 60 or 120 days; it is not at point_id [3]"),
    ("a blank limit", _set("limit_per_hosp", [2], float("nan")),
     "{file}: limit_per_hosp must be 60 or 120 days; it is not at point_id [2]"),
    ("a daily amount of 4,000 yen", _set("daily_amount", [1], 4000),
     "{file}: daily_amount must be 3000, 5000, 8000, 10000, 12000 or 15000 yen; it is not "
     "at point_id [1]"),
    ("a negative daily amount", _set("daily_amount", [3], -5000),
     "{file}: daily_amount must be 3000, 5000, 8000, 10000, 12000 or 15000 yen; it is not "
     "at point_id [3]"),
    ("a blank aggregate limit", _set("limit_agg", [1], float("nan")),
     _state("limit_agg", "a number above 0", [1])),
    ("an aggregate limit of 0", _set("limit_agg", [2], 0),
     _state("limit_agg", "a number above 0", [2])),
    ("an infinite aggregate limit", _set("limit_agg", [3], float("inf")),
     _state("limit_agg", "a number above 0", [3])),
    ("a premium of 0", _set("premium", [1], 0),
     _state("premium", "a number above 0", [1])),
    ("a text premium", _set("premium", [2], "1700 yen"),
     _state("premium", "a number above 0", [2])),
    ("a negative surgery multiple", _set("surg_mult_ih", [1], _BELOW),
     _state("surg_mult_ih", "a number, zero or more", [1])),
    ("a text surgery multiple", _set("surg_mult_op", [6], "none"),
     _state("surg_mult_op", "a number, zero or more", [6])),
    ("a negative lapse ratio", _set("lapse_cum_init", [10], _BELOW),
     _state("lapse_cum_init", "a number from 0 to 1", [10])),
    ("a lapse ratio past 1", _set("lapse_cum_init", [11], _ABOVE),
     _state("lapse_cum_init", "a number from 0 to 1", [11])),
    ("a text lapse ratio", _set("lapse_cum_init", [12], "x"),
     _state("lapse_cum_init", "a number from 0 to 1", [12])),
    ("a negative cohort's share", _set("cohort_frac_init", [10], _BELOW),
     _state("cohort_frac_init", "a number from 0 to 1", [10])),
    ("a cohort's share past 1", _set("cohort_frac_init", [13], _ABOVE),
     _state("cohort_frac_init", "a number from 0 to 1", [13])),
    ("a blank cohort's share", _set("cohort_frac_init", [14], float("nan")),
     _state("cohort_frac_init", "a number from 0 to 1", [14])),
    ("a negative waived share", _set("waived_init", [12], _BELOW),
     _state("waived_init", "a number from 0 to 1", [12])),
    ("a waived share past 1", _set("waived_init", [12], _ABOVE),
     _state("waived_init", "a number from 0 to 1", [12])),
    ("a negative 疾病 ledger", _set("agg_days_dis_init", [10], _BELOW),
     _state("agg_days_dis_init", "a number from 0 to the point's limit_agg", [10])),
    ("a 疾病 ledger past its limit", _set("agg_days_dis_init", [10], _PAST_LONG),
     _state("agg_days_dis_init", "a number from 0 to the point's limit_agg", [10])),
    ("a 災害 ledger past the 1,000-day limit", _set("agg_days_acc_init", [13], _PAST_SHORT),
     _state("agg_days_acc_init", "a number from 0 to the point's limit_agg", [13])),
    ("a 災害 ledger past the 1,095-day limit", _set("agg_days_acc_init", [12], _PAST_LONG),
     _state("agg_days_acc_init", "a number from 0 to the point's limit_agg", [12])),
    ("a negative 災害 ledger", _set("agg_days_acc_init", [12], _BELOW),
     _state("agg_days_acc_init", "a number from 0 to the point's limit_agg", [12])),
    ("a blank 災害 ledger", _set("agg_days_acc_init", [15], float("nan")),
     _state("agg_days_acc_init", "a number from 0 to the point's limit_agg", [15])),
    ("a negative 先進医療 ledger", _set("adv_paid_init", [10], _BELOW),
     _state("adv_paid_init", "a number, zero or more", [10])),
    ("an infinite 先進医療 ledger", _set("adv_paid_init", [11], float("inf")),
     _state("adv_paid_init", "a number, zero or more", [11])),
    ("a negative 入院一時金 count", _set("lump_count_init", [11], _BELOW),
     _state("lump_count_init", "a number, zero or more", [11])),
    ("an exhausted flag of 2", _set("adv_exhausted_init", [10], 2),
     _state("adv_exhausted_init", "0 or 1", [10])),
    ("an exhausted flag one float past 1", _set("adv_exhausted_init", [10], _ABOVE),
     _state("adv_exhausted_init", "0 or 1", [10])),
    ("a blank exhausted flag", _set("adv_exhausted_init", [10], float("nan")),
     _state("adv_exhausted_init", "0 or 1", [10])),
    ("a used-up flag of 0.5", _set("lump_exhausted_init", [11], 0.5),
     _state("lump_exhausted_init", "0 or 1", [11])),
    ("a lapse ratio on new business", _set("lapse_cum_init", [1], 0.1),
     _issued("lapse_cum_init", 0, [1])),
    ("a cohort's share below 1 on new business", _set("cohort_frac_init", [1], 0.9),
     _issued("cohort_frac_init", 1, [1])),
    ("a cohort's share below 1 on future business", _set("cohort_frac_init", [17], 0.9),
     _issued("cohort_frac_init", 1, [17])),
    ("a 疾病 ledger on future business", _set("agg_days_dis_init", [17], 1.0),
     _issued("agg_days_dis_init", 0, [17])),
    ("a 災害 ledger on new business", _set("agg_days_acc_init", [2], 0.1),
     _issued("agg_days_acc_init", 0, [2])),
    ("a 先進医療 ledger on new business", _set("adv_paid_init", [1], 10.0),
     _issued("adv_paid_init", 0, [1])),
    ("an exhausted rider on new business", _set("adv_exhausted_init", [1], 1),
     _issued("adv_exhausted_init", 0, [1])),
    ("a 入院一時金 count on new business", _set("lump_count_init", [3], 1.0),
     _issued("lump_count_init", 0, [3])),
    ("a used-up count on future business", _set("lump_exhausted_init", [17], 1),
     _issued("lump_exhausted_init", 0, [17])),
    ("a waived share on new business", _set("waived_init", [7], 0.1),
     _issued("waived_init", 0, [7])),
    ("a 先進医療 ledger without the rider", _set("adv_paid_init", [14], 100.0),
     _rider("adv_paid_init", "adv_rider", [14])),
    ("an exhausted flag without the rider", _set("adv_exhausted_init", [14], 1),
     _rider("adv_exhausted_init", "adv_rider", [14])),
    ("a 入院一時金 count without the rider", _set("lump_count_init", [10], 1.0),
     _rider("lump_count_init", "lump_rider", [10])),
    ("a used-up flag without the rider", _set("lump_exhausted_init", [10], 1),
     _rider("lump_exhausted_init", "lump_rider", [10])),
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
    refused by name, printed as a float, before its sign is read: 12.5, which the compiled
    model holds as 12, and -0.5, which it holds as 0 (:data:`UNHELD`; JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M12*).  The horizons are :data:`HORIZONS`, which the compiled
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

    The 定期 point in its last covered month, 479, is moved on to ``duration_mth`` 480, the
    month its cover at its final renewal ends.  That is a rule of the product, not of the
    table: it needs the frame the point's own columns give, read where the frame is
    defined, so the table reads, and the point is refused on its first projection, rather
    than projecting nothing.  A loop over the block would meet the point only when it
    reached it, after projecting the points before it, so ``run_sec.py --block``, run beside
    the table, asks every point for its frame first: it fails naming the point, and prints
    nothing before.
    """
    moved = _label(_committed(), "derived", 6, 479)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 480))
    message = (f"point_id {moved}: duration_mth 480 is at or past the end of cover, policy "
               f"month 480")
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


def _mort_with(sex, age, rate):
    """An edit of the mortality table that appends a row for ``sex`` at ``age``."""
    def edit(table):
        row = table[table["sex"] == sex].iloc[[-1]].assign(age=age, mort_rate=rate)
        return pd.concat([table, row], ignore_index=True)
    return edit


# What the contract does not issue, refused by proj_len() as a point past its cover is, as
# (case, the table's edit, the input files' edits, the References set, the point, the
# message, and the frame the point projects at the shipped References, or None).  Data
# reads an age as Medical_JP_S does, so each reads.  product-spec.md writes issue ages from
# 20 to 80, a 定期 point renewing every ten years to 80, a 65歳払済 point issued below 65 and
# an aggregate limit of 1,000 or 1,095 days, and the compiled caches will be sized from the
# ages and the terminal age; each bound is refused just inside it here, and accepted at it
# in the edges test.  And each bound, moved past a committed twin, refuses it, which at the
# shipped bound projects its frame: the Reference is what refuses it.  The three References
# the projection computes with, prem_period_end_age, teiki_expiry_age and
# teiki_renewal_term, are floats refused where read when not a whole number of years, as a
# non-whole value would move a premium end or a 定期 frame without a word, and an int
# compiled would truncate it.  Point 1 is the anchor cell, issued at 40, 終身 on the 1,095-day
# limit; point 2, F30; point 4, 65歳払済 from 45 on the 1,000-day limit; point 6, 定期 from
# 35 to 75; point 8, F80; point 9, M20.
NOT_ISSUED = [
    ("an issue age of 19", _set("issue_age", [9], 19), None, {}, 9,
     "point_id 9: the issue age, 19, is outside issue_age_min to issue_age_max, 20 to 80",
     None),
    ("an issue age of 81", _set("issue_age", [8], 81), None, {}, 8,
     "point_id 8: the issue age, 81, is outside issue_age_min to issue_age_max, 20 to 80",
     None),
    ("an issue age below a bound raised to 21", None, None, {"issue_age_min": 21}, 9,
     "point_id 9: the issue age, 20, is outside issue_age_min to issue_age_max, 21 to 80",
     1164),
    ("an issue age above a bound lowered to 79", None, None, {"issue_age_max": 79}, 8,
     "point_id 8: the issue age, 80, is outside issue_age_min to issue_age_max, 20 to 79",
     468),
    ("a terminal age of 119", None, {MORT: _mort_with("F", 119, 1.0)}, {}, 2,
     "point_id 2: mort_table.csv's terminal age for sex F, 119, is above omega_age_max, "
     "118", None),
    ("a terminal age above a bound lowered to 117", None, None, {"omega_age_max": 117}, 2,
     "point_id 2: mort_table.csv's terminal age for sex F, 118, is above omega_age_max, "
     "117", 1068),
    ("an aggregate limit of 1,050 days", _set("limit_agg", [1], 1050), None, {}, 1,
     "point_id 1: the aggregate limit, 1050.0 days, is neither limit_agg_short nor "
     "limit_agg_long, 1000 or 1095", None),
    ("an aggregate limit of 1,095.5 days", _set("limit_agg", [1], 1095.5), None, {}, 1,
     "point_id 1: the aggregate limit, 1095.5 days, is neither limit_agg_short nor "
     "limit_agg_long, 1000 or 1095", None),
    ("the long limit moved to 1,094", None, None, {"limit_agg_long": 1094}, 1,
     "point_id 1: the aggregate limit, 1095.0 days, is neither limit_agg_short nor "
     "limit_agg_long, 1000 or 1094", 924),
    ("the short limit moved to 999", None, None, {"limit_agg_short": 999}, 4,
     "point_id 4: the aggregate limit, 1000.0 days, is neither limit_agg_short nor "
     "limit_agg_long, 999 or 1095", 864),
    # A menu Reference that is not a whole number of days, 1 or more, is refused by name
    # before the menu is compared, as the computation References are, rather than raising
    # another error while the menu's message is formatted.
    ("the short limit at NaN", None, None, {"limit_agg_short": math.nan}, 4,
     "point_id 4: limit_agg_short must be a whole number of days, 1 or more, not nan", 864),
    ("the long limit at infinity", None, None, {"limit_agg_long": math.inf}, 1,
     "point_id 1: limit_agg_long must be a whole number of days, 1 or more, not inf", 924),
    ("the long limit at 1,094.5", None, None, {"limit_agg_long": 1094.5}, 1,
     "point_id 1: limit_agg_long must be a whole number of days, 1 or more, not 1094.5",
     924),
    ("the short limit at 0", None, None, {"limit_agg_short": 0}, 4,
     "point_id 4: limit_agg_short must be a whole number of days, 1 or more, not 0.0", 864),
    ("a teiki point issued at 71", _set("issue_age", [6], 71), None, {}, 6,
     "point_id 6: a teiki point issued at 71 leaves no complete renewal term of 10.0 years "
     "before teiki_expiry_age, 80.0", None),
    ("a teiki expiry lowered to 44", None, None, {"teiki_expiry_age": 44.0}, 6,
     "point_id 6: a teiki point issued at 35 leaves no complete renewal term of 10.0 years "
     "before teiki_expiry_age, 44.0", 480),
    ("a teiki expiry of 80.5", None, None, {"teiki_expiry_age": 80.5}, 6,
     "point_id 6: teiki_expiry_age must be a whole number of years, 0 or more, not 80.5",
     480),
    # No frame may outrun the contract's longest cover, which M10's caches are sized from:
    # a 定期 frame ends at its final expiry, held to omega_age_max + 1, where a 終身 frame
    # ends at its terminal age plus one, held to omega_age_max.
    ("a teiki expiry past omega_age_max + 1", None, None, {"teiki_expiry_age": 120.0}, 6,
     "point_id 6: teiki_expiry_age, 120.0, is above omega_age_max + 1, 119: a teiki frame "
     "would outrun the contract's longest cover", 480),
    ("a teiki expiry of 10**6", None, None, {"teiki_expiry_age": 1e6}, 6,
     "point_id 6: teiki_expiry_age, 1000000.0, is above omega_age_max + 1, 119: a teiki "
     "frame would outrun the contract's longest cover", 480),
    ("a teiki renewal term of 10.5", None, None, {"teiki_renewal_term": 10.5}, 6,
     "point_id 6: teiki_renewal_term must be a whole number of years, 1 or more, not 10.5",
     480),
    ("a teiki renewal term of 0", None, None, {"teiki_renewal_term": 0.0}, 6,
     "point_id 6: teiki_renewal_term must be a whole number of years, 1 or more, not 0.0",
     480),
    ("a teiki renewal term of NaN", None, None, {"teiki_renewal_term": math.nan}, 6,
     "point_id 6: teiki_renewal_term must be a whole number of years, 1 or more, not nan",
     480),
    ("a to_65 point issued at 65", _set("issue_age", [4], 65), None, {}, 4,
     "point_id 4: a to_65 point issued at 65 pays no premium before prem_period_end_age, "
     "65.0", None),
    ("a premium end lowered to 45", None, None, {"prem_period_end_age": 45.0}, 4,
     "point_id 4: a to_65 point issued at 45 pays no premium before prem_period_end_age, "
     "45.0", 864),
    ("a premium end of 65.5", None, None, {"prem_period_end_age": 65.5}, 4,
     "point_id 4: prem_period_end_age must be a whole number of years, 0 or more, not 65.5",
     864),
    # Each bound written as a float, which the compiled model will hold as an int, printed
    # as it will.
    ("an issue age below a bound raised to 21, written as a float", None, None,
     {"issue_age_min": 21.0}, 9,
     "point_id 9: the issue age, 20, is outside issue_age_min to issue_age_max, 21 to 80",
     1164),
    ("a terminal age above a bound lowered to 117, written as a float", None, None,
     {"omega_age_max": 117.0}, 2,
     "point_id 2: mort_table.csv's terminal age for sex F, 118, is above omega_age_max, "
     "117", 1068),
    ("the long limit moved to 1,094, written as a float", None, None,
     {"limit_agg_long": 1094.0}, 1,
     "point_id 1: the aggregate limit, 1095.0 days, is neither limit_agg_short nor "
     "limit_agg_long, 1000 or 1094", 924),
    ("an issue age above a bound lowered to 79, written as a float", None, None,
     {"issue_age_max": 79.0}, 8,
     "point_id 8: the issue age, 80, is outside issue_age_min to issue_age_max, 20 to 79",
     468),
    ("the long limit at 0, written as a float", None, None, {"limit_agg_long": 0.0}, 1,
     "point_id 1: limit_agg_long must be a whole number of days, 1 or more, not 0.0", 924),
    ("the long limit at 0", None, None, {"limit_agg_long": 0}, 1,
     "point_id 1: limit_agg_long must be a whole number of days, 1 or more, not 0.0", 924),
    # And each age, term and premium end the frame prints, which the compiled model holds
    # as a float, written as an int, printed as it will (JPLIB-SEC-PLAN.md §4, *Settled
    # by IncomeTerm's C step*): at each refusal that prints it.
    ("a teiki expiry of -1, written as an int", None, None, {"teiki_expiry_age": -1}, 6,
     "point_id 6: teiki_expiry_age must be a whole number of years, 0 or more, not -1.0",
     480),
    ("a teiki expiry past omega_age_max + 1, written as an int", None, None,
     {"teiki_expiry_age": 120}, 6,
     "point_id 6: teiki_expiry_age, 120.0, is above omega_age_max + 1, 119: a teiki frame "
     "would outrun the contract's longest cover", 480),
    ("a teiki expiry lowered to 44, written as an int", None, None,
     {"teiki_expiry_age": 44}, 6,
     "point_id 6: a teiki point issued at 35 leaves no complete renewal term of 10.0 years "
     "before teiki_expiry_age, 44.0", 480),
    ("a teiki renewal term of 0, written as an int", None, None,
     {"teiki_renewal_term": 0}, 6,
     "point_id 6: teiki_renewal_term must be a whole number of years, 1 or more, not 0.0",
     480),
    ("a teiki renewal term of 50, written as an int", None, None,
     {"teiki_renewal_term": 50}, 6,
     "point_id 6: a teiki point issued at 35 leaves no complete renewal term of 50.0 years "
     "before teiki_expiry_age, 80.0", 480),
    ("a premium end of -1, written as an int", None, None, {"prem_period_end_age": -1}, 4,
     "point_id 4: prem_period_end_age must be a whole number of years, 0 or more, not -1.0",
     864),
    ("a premium end lowered to 45, written as an int", None, None,
     {"prem_period_end_age": 45}, 4,
     "point_id 4: a to_65 point issued at 45 pays no premium before prem_period_end_age, "
     "45.0", 864),
]


@pytest.mark.parametrize("case, edit, edits, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(
        tmp_path, case, edit, edits, refs, point, message, frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.6).

    ``Medical_JP_S`` projects any issue age its tables hold, an aggregate limit off the
    contract's menu, and a terminal age or a 定期 expiry that runs past the contract's frames;
    it refuses a 定期 point that leaves no renewal term and a 65歳払済 point issued at 65 deep in
    a formula, as ``ValueError`` naming nothing.  The contract does not write them, and the
    compiled model's caches will be sized from the contract: a frame of at most 1,188 months
    and the horizon.  So the frame refuses such a point, naming it, as it refuses a point
    past its cover, and every report with it (:data:`NOT_ISSUED`): each value just past a
    bound, and each bound moved past a committed twin, whose frame at the shipped bound is
    its cover, on a model read afresh.  A bound off by one, or a refusal lost, lets a point
    through.  The table reads either way.  Every Reference is set on a model just read,
    before its projection computes anything (K7).  The table is the committed one, edited by
    its own labels and then labelled otherwise than by position (:func:`_read_extract`), so
    that a refusal naming its point by ``idx + 1`` names another and fails.
    """
    model = _read_extract(tmp_path, edit, edits)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused(_point(model, _extract_label(point)).result_cf, _on_extract(message, point))
    finally:
        model.close()
    if frame is not None:
        shipped = mx.read_model(model_path(SEC), name=_name("bound"))
        try:
            assert _point(shipped, point).proj_len() == frame
        finally:
            shipped.close()


# A rider's ledger past its cap, refused by proj_len(), since each cap is a Reference that
# Data cannot read, as (case, the References set, the point, the message, or None for one
# that projects).  Point 10 is the anchor cell at 60, its 先進医療 ledger ¥300; point 11
# the 入院一時金 point at 120, its count 1.3109282178217843; point 20 the same point at
# 200, its count of 2 used up and flagged, which is refused past its cap as a clear one is:
# a flag keeps the rider closed, and a ledger past its cap fails the ledger check in every
# month.  Each cap is held one float below the ledger, and at the ledger exactly each point
# projects, its room 0.
_ADV, _LUMP = 300.0, 1.3109282178217843
LEDGER_CAPS = [
    ("a 先進医療 ledger past a cap lowered below it",
     {"adv_cap": math.nextafter(_ADV, 0.0)}, 10,
     f"point_id 10: adv_paid_init, 300.0, is above adv_cap, {math.nextafter(_ADV, 0.0)}"),
    ("a 先進医療 ledger at a cap lowered to it", {"adv_cap": _ADV}, 10, None),
    ("a 入院一時金 count past a limit lowered below it",
     {"lump_max_count": math.nextafter(_LUMP, 0.0)}, 11,
     f"point_id 11: lump_count_init, {_LUMP}, is above lump_max_count, "
     f"{math.nextafter(_LUMP, 0.0)}"),
    ("a 入院一時金 count at a limit lowered to it", {"lump_max_count": _LUMP}, 11, None),
    ("a flagged count past a limit lowered below it",
     {"lump_max_count": math.nextafter(2.0, 0.0)}, 20,
     f"point_id 20: lump_count_init, 2.0, is above lump_max_count, "
     f"{math.nextafter(2.0, 0.0)}"),
    # Each cap written as an int, which the compiled model holds as a float, printed as it
    # will.
    ("a 先進医療 ledger past a cap of 299, written as an int", {"adv_cap": 299}, 10,
     "point_id 10: adv_paid_init, 300.0, is above adv_cap, 299.0"),
    ("a 入院一時金 count past a limit of 1, written as an int", {"lump_max_count": 1}, 11,
     f"point_id 11: lump_count_init, {_LUMP}, is above lump_max_count, 1.0"),
]


@pytest.mark.parametrize("case, refs, point, message", LEDGER_CAPS,
                         ids=[c[0] for c in LEDGER_CAPS])
def test_a_ledger_past_its_rider_s_cap_is_refused_by_proj_len(tmp_path, case, refs, point,
                                                               message):
    """``proj_len()`` refuses a rider's opening ledger past the rider's cap (§6.6).

    ``adv_paid_init`` is yen toward ``adv_cap``, ``lump_count_init`` payments toward
    ``lump_max_count``, both product-wide References, so ``Data`` cannot hold the ledger to
    its cap; past it ``Medical_JP_S``'s ledger check, which adds the overflow above the cap,
    would fail every month.  So the frame refuses it, naming the point, the ledger and the
    cap, one float past and on a rider flagged exhausted too, and at the cap exactly the
    point projects, its room 0 and its ledger check closing (:data:`LEDGER_CAPS`).  On an
    extract labelled otherwise than by position (:func:`_read_extract`).
    """
    model = _read_extract(tmp_path)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        p = _point(model, _extract_label(point))
        if message is None:
            assert len(p.result_cf()) == p.proj_len()
            if "adv_cap" in refs:
                assert p.adv_pay_pp(0) == 0.0 and p.check_adv_ledger()
            else:
                assert p.lump_claims_pp(0) == 0.0 and p.check_lump_ledger()
        else:
            _refused(p.result_cf, _on_extract(message, point))
    finally:
        model.close()


# Each Reference's domain at its edges, as (case, the References set, the points that read
# them, what the model does): "accepted", every such point projected and the twin of the S
# point that reads it S's in every report column; "refused", proj_len() refusing on every
# such point.  Each is a Reference with no table to hold it, which Medical_JP_S reads
# unchecked: a rate or a share past its range projects a count, a claim or a premium no
# policy can have, and a NaN or an infinity reaching a min or a max written with its bound
# second is lost there, or bounds nothing.  The float next outside each edge and NaN are
# refused, and, where the domain has no upper edge, infinity.  A Reference written as an
# int, which the compiled model will hold as a float, is refused in the same words.  "all"
# reads every point; "to_65" the 65歳払済 points; a flag column the points that carry it.
#
# The contract's bounds and the three tolerances not finite, which every point reads alike
# and so every point refuses, by name (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of
# M10, M4 and Term's pool*): at NaN a bound bounds nothing, no comparison with NaN holding,
# and at an infinity it bounds nothing or its refusal's int() raises OverflowError; and a
# tolerance at infinity passes whatever its test compares, the limbs' sum or a check's
# residual, and at NaN or minus infinity fails whatever it compares.  The compiled model
# holds each bound as an int and raises as it is set (UNHELD).
NONFINITE_DOMAINS = [
    (f"{ref} at {case}", {ref: value}, "all", "refused")
    for ref in ("issue_age_min", "issue_age_max", "omega_age_max", "limb_split_tol",
                "roll_fwd_tol", "cash_tol")
    for case, value in (("NaN", math.nan), ("infinity", math.inf),
                        ("minus infinity", -math.inf))]

# The default run asks each Reference of NONFINITE_DOMAINS at one value, and the full grid
# at every one (JPLIB-SEC-PLAN.md J6): each tolerance at infinity, the value the W1 probe
# found made its test vacuous, where NaN and minus infinity were refused or failed every
# check already.
NONFINITE_CORE = frozenset({"issue_age_min at NaN", "issue_age_max at infinity",
                            "omega_age_max at minus infinity",
                            "limb_split_tol at infinity", "roll_fwd_tol at infinity",
                            "cash_tol at infinity"})

DOMAINS = [
    *[(f"{ref} at {case}", {ref: value}, reads, outcome)
      for ref, reads in (("mort_be_factor", "all"), ("surg_ih_per_hosp", "all"),
                         ("surg_op_per_hosp", "all"), ("adv_sev", "adv_rider"),
                         ("adv_topup_rate", "adv_rider"), ("adv_topup_cap", "adv_rider"),
                         ("lump_amount", "lump_rider"),
                         ("cv_mult_short_pay", "to_65"))
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("a large value", 1e9, "accepted"),
          ("the float below 0", _BELOW, "refused"), ("the int -1", -1, "refused"),
          ("NaN", math.nan, "refused"), ("infinity", math.inf, "refused"))],
    # The loading has an upper edge of its own, where the table's largest incidence,
    # loaded, takes a day ledger past its limit; the loading test holds it.
    *[(f"sel_lapse_lambda at {case}", {"sel_lapse_lambda": value}, "all", outcome)
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("the float below 0", _BELOW, "refused"),
          ("the int -1", -1, "refused"), ("NaN", math.nan, "refused"),
          ("infinity", math.inf, "refused"))],
    # The caps hold every committed ledger below them, so their lower edge is the largest
    # ledger they cap; the ledger tests hold that edge.
    *[(f"{ref} at {case}", {ref: value}, reads, outcome)
      for ref, reads, high in (("adv_cap", "adv_rider", 1e12),
                               ("lump_max_count", "lump_rider", 1e6))
      for case, value, outcome in (
          ("a large value", high, "accepted"), ("the float below 0", _BELOW, "refused"),
          ("the int -1", -1, "refused"), ("NaN", math.nan, "refused"),
          ("infinity", math.inf, "refused"))],
    *[(f"{ref} at {case}", {ref: value}, reads, outcome)
      for ref, reads in (("age_basis_offset", "all"), ("sel_lapse_ref", "all"),
                         ("share_3dis", "tokusoku_3dis"))
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("1", 1.0, "accepted"),
          ("the float below 0", _BELOW, "refused"),
          ("the float above 1", _ABOVE, "refused"),
          ("the int 2", 2, "refused"), ("NaN", math.nan, "refused"))],
    # A month's frequency or incidence of at most 1: the 先進医療 reimbursements then never
    # pass the room left, and the waiver's incidence is a probability.
    *[(f"{ref} at {case}", {ref: value}, reads, outcome)
      for ref, reads in (("adv_freq", "adv_rider"), ("waiver_inc_mult", "waiver_3dis"))
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("12", 12.0, "accepted"),
          ("the float below 0", _BELOW, "refused"),
          ("the float above 12", math.nextafter(12.0, 13.0), "refused"),
          ("the int 13", 13, "refused"), ("NaN", math.nan, "refused"),
          ("infinity", math.inf, "refused"))],
    # The two limbs' shares, each from 0 to 1 and together 1, to limb_split_tol, 1e-12:
    # pinned from both sides, at half the tolerance and twice it.
    ("the limbs at 1 and 0", {"s_dis": 1.0, "s_acc": 0.0}, "all", "accepted"),
    ("the limbs at 0 and 1", {"s_dis": 0.0, "s_acc": 1.0}, "all", "accepted"),
    ("s_dis at the float below 0", {"s_dis": _BELOW, "s_acc": 1.0}, "all", "refused"),
    ("s_acc at the float above 1", {"s_dis": 0.0, "s_acc": _ABOVE}, "all", "refused"),
    ("s_dis at NaN", {"s_dis": math.nan}, "all", "refused"),
    ("s_dis at the int 2", {"s_dis": 2}, "all", "refused"),
    ("s_acc at the int -1", {"s_acc": -1}, "all", "refused"),
    ("the limbs half the tolerance apart", {"s_acc": 0.08 + 5e-13}, "all", "accepted"),
    ("the limbs twice the tolerance apart", {"s_acc": 0.08 + 2e-12}, "all", "refused"),
    ("the limbs apart under a tolerance of the int 0",
     {"s_acc": 0.08 + 2e-12, "limb_split_tol": 0}, "all", "refused"),
    *NONFINITE_DOMAINS,
]

# The riders' References every point reads: a point without the 先進医療 rider reads the
# first four in its reimbursement, times a frequency of 0, and in its ledger's residual,
# and a point without the 入院一時金 rider the last two in its claim, times a count of 0,
# and in its count's residual.  NaN or an infinity times 0 is NaN, and a cap of NaN or of
# minus infinity fails the ledger's check, so proj_len() refuses each not finite on every
# point, its range on the points with the rider (JPLIB-SEC-PLAN.md §4, *Settled by
# WholeLife's E step*).
EVERY_POINT = ("adv_sev", "adv_topup_rate", "adv_topup_cap", "adv_cap", "lump_amount",
               "lump_max_count")

# The S point whose twin each domain's accepted case is compared on: the shortest frame
# that reads the Reference, the F80 point's 468 months for those every point reads and the
# 先進医療 rider's, the waiver point's 552 for the 入院一時金 rider's and the waiver's, and
# the 65歳払済 point, the one that holds the 特則.
DOMAIN_TWIN = {"all": 8, "adv_rider": 8, "lump_rider": 7, "to_65": 4,
               "tokusoku_3dis": 4, "waiver_3dis": 7}


# The accepted cases the default run compares with S: an edge of each twin
# :data:`DOMAIN_TWIN` names, and the limbs' shares half the tolerance apart.
DOMAIN_CORE = frozenset({"mort_be_factor at 0", "adv_freq at 0", "lump_amount at 0",
                         "cv_mult_short_pay at 0", "share_3dis at 1",
                         "waiver_inc_mult at 12", "the limbs half the tolerance apart"})

# The refused cases the default run asks, by the value's case: each Reference at the float
# next outside its range, at NaN and at infinity, which the finiteness clause alone refuses
# where the range has no upper edge, the limbs twice the tolerance apart, and each written
# as an int outside its range, which the compiled model holds as a float: every refused
# value.
DOMAIN_REFUSED_CORE = ("the float below 0", "the float above 1", "the float above 12",
                       "NaN", "infinity", "the limbs twice the tolerance apart",
                       "the int -1", "the int 2", "the int 13", "of the int 0")


def _domain_params():
    """:data:`DOMAINS` as parametrized cases: by default the refused ones of
    :data:`DOMAIN_REFUSED_CORE` and the accepted ones of :data:`DOMAIN_CORE`, and every
    other case on the full grid.

    Each case reads a model, and an accepted one projects a twin in both models, which
    costs a second or more, so the default run asks each Reference at its range's edge, at
    NaN and at infinity, and compares an edge on each twin with S, and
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
        return any(case[0].endswith(value) for value in DOMAIN_REFUSED_CORE)

    return [pytest.param(*case, id=case[0], marks=() if core(case) else FULL_ONLY)
            for case in DOMAINS]


def _domain_points(table, refs, reads):
    """The points of ``table`` that read ``refs``: every point where one of
    :data:`EVERY_POINT` is not finite, which every point refuses; else those ``reads``
    names, "all" every point, "to_65" the 65歳払済 points and a flag column the points that
    carry it."""
    if reads == "all" or any(ref in EVERY_POINT and not math.isfinite(value)
                             for ref, value in refs.items()):
        return list(table.index)
    if reads == "to_65":
        return [p for p in table.index if table.at[p, "prem_period"] == "to_65"]
    return [p for p in table.index if bool(table.at[p, reads])]


def _domain_message(refs, point_id):
    """What ``proj_len()`` says of point ``point_id`` under ``refs``, the first refused."""
    for ref, value in refs.items():
        if ref in ("s_dis", "s_acc") and value == value and 0.0 <= value <= 1.0:
            continue
        if ref == "limb_split_tol" and math.isfinite(value):
            continue
        if ref in ("issue_age_min", "issue_age_max", "omega_age_max", "limb_split_tol",
                   "roll_fwd_tol", "cash_tol"):
            return f"point_id {point_id}: {ref} must be a finite number, not {float(value)}"
        if ref in EVERY_POINT and not math.isfinite(value):
            return (f"point_id {point_id}: {ref} must be a finite number, not "
                    f"{float(value)}")
        if ref in ("age_basis_offset", "sel_lapse_ref", "share_3dis", "s_dis", "s_acc"):
            return (f"point_id {point_id}: {ref} must be a number from 0 to 1, not "
                    f"{float(value)}")
        if ref in ("waiver_inc_mult", "adv_freq"):
            return (f"point_id {point_id}: {ref} must be a number from 0 to 12, not "
                    f"{float(value)}")
        return (f"point_id {point_id}: {ref} must be a finite number, 0 or more, not "
                f"{float(value)}")
    total = 0.92 + refs.get("s_acc", 0.08) if "s_dis" not in refs else None
    return (f"point_id {point_id}: s_dis and s_acc must sum to 1, within "
            f"{float(refs.get('limb_split_tol', 1e-12))!r}; they sum to {total!r}")


@pytest.mark.parametrize("case, refs, reads, outcome", _domain_params())
def test_a_reference_outside_its_domain_is_refused(tmp_path, case, refs, reads, outcome):
    """A Reference outside its domain is refused on the points that read it, and inside it
    every such point projects (§6.6, T5).

    Each is set in both models as each is read, before either computes anything, the form
    that runs compiled unchanged (K7).  Outside the domain the frame refuses every point
    whose module reads the Reference, naming the point and the Reference, the float next
    outside either edge, NaN and, where the domain has no upper edge, infinity among them
    (:data:`DOMAINS`), each written as an int too, which the compiled model holds as a
    float; one of :data:`EVERY_POINT` not finite is refused on every point, which every
    point reads; and a point without the module reads none of its other References, and its
    frame takes whatever the Reference is.  Inside it, at each edge, no such point is
    refused, and the twin of S's point that reads it, the shortest such frame
    (:data:`DOMAIN_TWIN`), is S's in every column of ``result_cf``, ``result_pols`` and
    ``result_days``, frames ending together: the Reference reaches the cells it should, in
    both models alike.  The default run asks each Reference at its edge, at NaN, at
    infinity and written as an int, and compares an edge on each such twin so, and the full
    grid every value of every Reference (:func:`_domain_params`).  The SEC table is labelled
    otherwise than by position (:func:`_read_extract`), so that a refusal naming its point
    by ``idx + 1`` names another and fails.
    """
    sec = _read_extract(tmp_path)
    s = (mx.read_model(model_path(TWIN), name=_name("domain_s"))
         if outcome == "accepted" else None)
    try:
        for model in (sec, s):
            for ref, value in (refs.items() if model is not None else ()):
                setattr(model.Projection, ref, value)
        table = sec.Data.model_point_table()
        points = _domain_points(table, refs, reads)
        others = [p for p in table.index if p not in points]
        assert points
        if outcome == "refused":
            for label in points:
                _refused(_point(sec, label).result_cf, _domain_message(refs, label))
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
        sec.close()
        if s is not None:
            s.close()


# The References every point reads that no point refuses not finite, as (case, the
# Reference, the value, the committed points whose numbers it leaves as they are): the
# three expenses and the two commission rates reach the cash flow statement in every
# month of cover, the acquisition expense and the initial commission times a count issued
# of 0 on a point in force, so that its residual is NaN, NaN itself or inf - inf, and
# check_net_cf fails on every committed point; the inflation reaches no month before the
# valuation date's first anniversary, NaN or an infinity to the power 0 being 1, so the
# two points whose frames end before it, 14 and 16, change no number, and every other
# fails check_net_cf (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's
# pool*; the W1 probe in M10's record).  The default run asks each Reference at NaN, and
# the full grid at both infinities too (J6).
HELD_NONFINITE = [
    (f"{ref} at {name}", ref, value, (14, 16) if ref == "inflation_rate" else ())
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
    [pytest.param(*case, id=case[0], marks=() if case[0].endswith(" NaN") else FULL_ONLY)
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
    False, or else every check is True and every report, ``result_cf``, ``result_pols``
    and ``result_days``, is the shipped model's, NaN for NaN: on the points
    :data:`HELD_NONFINITE` names and no other.  So a value read silently as a number on a
    point, a check made vacuous, or a refusal of it on some points alone fails here.  The
    default run asks each Reference at NaN, and the full grid at both infinities too.
    """
    model = mx.read_model(model_path(SEC), name=_name("held"))
    left = []
    try:
        setattr(model.Projection, ref, value)
        for key, label in zip(point_keys(model), _committed().index):
            p = projection(model, key)
            if p.check_net_cf() is False:
                continue
            assert all(p.cells[check]() is True for check, _ in CHECKS), (case, label)
            q = projection(sec_model, key)
            for report in REPORTS:
                assert _same_report(q.cells[report](), p.cells[report]()), (case, label,
                                                                            report)
            left.append(label)
    finally:
        model.close()
    assert left == list(unchanged), (case, left)


# Each of :data:`EVERY_POINT` not finite on a point without its rider, as (case, the
# References set, the point, the message): the 定期 twin, 6, and the 定期 point in its last
# month, 14, which hold no 先進医療 rider, and the anchor cell, 1, one of the 13 that hold
# no 入院一時金 rider (JPLIB-SEC-PLAN.md §4, *Settled by WholeLife's E step*).
OFF_THE_RIDER = [
    (f"{ref} at {name} on a point without the rider", {ref: value}, point,
     f"point_id {point}: {ref} must be a finite number, not {float(value)}")
    for ref, point, rider in (("adv_sev", 6, "adv_rider"), ("adv_topup_rate", 14, "adv_rider"),
                              ("adv_topup_cap", 6, "adv_rider"), ("adv_cap", 14, "adv_rider"),
                              ("lump_amount", 1, "lump_rider"),
                              ("lump_max_count", 1, "lump_rider"))
    for name, value in (("NaN", math.nan), ("infinity", math.inf),
                        ("minus infinity", -math.inf))]

# The rider each of OFF_THE_RIDER's points lacks, by Reference.
RIDER_OF = {"adv_sev": "adv_rider", "adv_topup_rate": "adv_rider",
            "adv_topup_cap": "adv_rider", "adv_cap": "adv_rider",
            "lump_amount": "lump_rider", "lump_max_count": "lump_rider"}


# The value of each of OFF_THE_RIDER's References the default run asks, and the full grid
# every one (J6).
OFF_THE_RIDER_CORE = {"adv_sev": "NaN", "adv_topup_rate": "infinity",
                      "adv_topup_cap": "minus infinity", "adv_cap": "NaN",
                      "lump_amount": "infinity", "lump_max_count": "minus infinity"}


@pytest.mark.parametrize(
    "case, refs, point, message",
    [pytest.param(*case, id=case[0],
                  marks=() if case[0].startswith(f"{ref} at {OFF_THE_RIDER_CORE[ref]} on")
                  else FULL_ONLY)
     for case in OFF_THE_RIDER for ref in case[1]])
def test_a_rider_s_reference_is_refused_not_finite_on_a_point_without_the_rider(
        tmp_path, case, refs, point, message):
    """A rider's Reference that every point reads is refused, not finite, on a point without
    the rider (JPLIB-SEC-PLAN.md §4, *Settled by WholeLife's E step*; M10's review).

    ``adv_claim_pp`` is the 先進医療 reimbursement times the month's frequency, 0 without
    the rider, and ``claims(t, LUMP)`` the 入院一時金 amount times the month's count, 0
    without it; NaN or an infinity times 0 is NaN, so the cash flows were NaN on a point the
    frame accepted.  And each ledger's residual adds its overflow above the cap, which a cap
    of NaN or of minus infinity fails on every point.  So ``proj_len()`` refuses each of
    :data:`EVERY_POINT` at NaN, infinity and minus infinity on every point, naming the
    point, before the ranges it holds on the points with the rider, and every report with
    it (:data:`OFF_THE_RIDER`): on a point without the rider, the message asserted whole, on
    an extract labelled otherwise than by position (:func:`_read_extract`).
    """
    model = _read_extract(tmp_path)
    try:
        (ref, value), = refs.items()
        assert not bool(_committed().at[point, RIDER_OF[ref]]), (point, ref)
        setattr(model.Projection, ref, value)
        _refused(_point(model, _extract_label(point)).result_cf, _on_extract(message, point))
    finally:
        model.close()


def _loading_peak(model, lam):
    """``proj_len()``'s bound on the loading, stated as it states it: the incidence table's
    largest rate, loaded at a lapse ratio of 1 by ``lam``, a twelfth of it a month, times
    the larger limb's share."""
    proj = model.Projection
    return (model.Data.inc_rate_max() * (1.0 + lam * (1.0 - proj.sel_lapse_ref)) / 12.0
            * max(proj.s_dis, proj.s_acc))


def _loading_refusal(point_id, lam, peak):
    return (f"point_id {point_id}: sel_lapse_lambda, {float(lam)}, loads the incidence "
            f"table's largest rate, at a lapse ratio of 1, to {peak!r} hospitalizations a "
            f"month on the larger limb, past 1, where a day ledger would outrun its limit")


def test_a_loading_that_would_take_a_day_ledger_past_its_limit_is_refused(tmp_path):
    """``proj_len()`` refuses a loading under which a month's incidence on a limb could pass
    1, naming the point and the loading (JPLIB-SEC-PLAN.md §4, §6.6).

    A day ledger steps by ``i s min(d_pay, room)``, which stays within its room while the
    month's incidence times the limb's share is 1 or less; past it the ledger outruns its
    limit and the ledger check fails, as at ``sel_lapse_lambda`` 50 on the row read at 600
    under a loading of 3, whose 疾病 ledger reached 1,097.17 against 1,095.  So the frame
    bounds the loading by the table's largest rate, ``Data.inc_rate_max``, the 90+ band's
    male 0.645 a year, loaded at a lapse ratio of 1, a twelfth of it a month, times the
    larger limb's share, 0.92 (:func:`_loading_peak`): at the shipped tables the largest
    loading it admits is 24.021160741192464, whose bound is exactly 1, found here one float
    at a time.  At it every point projects, and that row's ledger check closes; one float
    above it every point is refused by name; and at 50, that row, at 50 written as an int
    too, which the compiled model holds as a float, each on an extract labelled otherwise
    than by position (:func:`_read_extract`).
    """
    model = mx.read_model(model_path(SEC), name=_name("loading"))
    try:
        lam = (12.0 / (model.Data.inc_rate_max() * 0.92) - 1.0) / 0.8
        while _loading_peak(model, lam) > 1.0:
            lam = math.nextafter(lam, 0.0)
        while _loading_peak(model, math.nextafter(lam, 100.0)) <= 1.0:
            lam = math.nextafter(lam, 100.0)
        assert lam == 24.021160741192464 and _loading_peak(model, lam) == 1.0
    finally:
        model.close()
    row = _under(_committed(), 3, 600)
    for i, (value, refused) in enumerate(((lam, None), (math.nextafter(lam, 100.0), "all"),
                                          (50.0, [row]), (50, [row]))):
        model = _read_extract(tmp_path / f"loading{i}")
        try:
            model.Projection.sel_lapse_lambda = value
            peak = _loading_peak(model, value)
            for point in (_committed().index if refused in (None, "all") else refused):
                label = _extract_label(point)
                if refused is None:
                    assert _point(model, label).proj_len() > 0, label
                else:
                    _refused(_point(model, label).result_cf,
                             _loading_refusal(label, value, peak))
            if refused is None:
                assert _point(model, _extract_label(row)).check_agg_days()
        finally:
            model.close()


def test_no_frame_outruns_the_contract_s_longest_cover(tmp_path):
    """No frame on either chassis runs past age ``omega_age_max + 1`` (§6.6, M10's caches).

    A 終身 frame ends at its sex's terminal age plus one, which ``proj_len()`` holds to
    ``omega_age_max``, 118, and a 定期 frame at its final expiry, which it holds to
    ``omega_age_max + 1``; from an issue age of ``issue_age_min``, 20, each is 1,188 months
    at the most, the contract's longest cover, from which M10 sizes the ``t`` cache.  So
    the 定期 point issued at 20, renewing every year to an expiry raised to 119, has the
    female 終身 point's frame, 1,188 months, and no more; and an expiry of 120 is refused
    (:data:`NOT_ISSUED`).
    """
    committed = _committed()
    teiki, shushin = _label(committed, "twin", 6, 0), _label(committed, "twin", 2, 0)
    model = _read_edited(tmp_path, _set("issue_age", [teiki, shushin], YOUNGEST))
    try:
        model.Projection.teiki_expiry_age = float(model.Projection.omega_age_max + 1)
        model.Projection.teiki_renewal_term = 1.0
        long_teiki, long_shushin = _point(model, teiki), _point(model, shushin)
        assert (long_teiki.expiry_age(), long_teiki.proj_len()) == (119.0, 1188)
        assert long_shushin.proj_len() == 1188
    finally:
        model.close()


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count, whole numbers in any type, the horizon and each bound's edge are read.

    A count of 0 is a point that projects zeros, and a cohort's share of 0 with it, a
    point whose lives have all left; ``60.0`` is a whole number of months, read back as
    the int the policy clock counts in; a policy issued 120 months after the valuation date,
    the shipped ``future_horizon_mth``, is the last one the table admits.  Flags written 0
    and 1 throughout their columns read as True and False do.  A ledger at its limit, a
    rider flagged exhausted and a share waived on a point without the 特則, by the base
    waiver, are states a policy in force can hold, and read.  One limb at its limit ends no
    cover, the other at 0.28 days or one float short of its limit, ``math.nextafter(LA,
    0)``, each way round: [S9] ends cover when both limits are reached, and the
    termination is 0 and the policies run on.  And each bound of the contract at its edge
    has its frame: an issue age of 20 and of 80, a female terminal age of 118, the
    aggregate limits of 1,000 and 1,095 days, and a 定期 point issued at 70, its one term to
    80.  The 65歳払済 twin and the waiver twin, which between them hold every flag True,
    project with their flags written as 0 and 1 what the committed table projects, exactly.
    """
    committed = _committed()
    cap = _label(committed, "derived", 1, 912)
    future = _label(committed, "future", 7, -13)
    anchor = _label(committed, "derived", 1, 60)
    teiki = _label(committed, "twin", 6, 0)
    short = math.nextafter(1095.0, 0.0)
    acc_short, dis_short = (_label(committed, "derived", 7, 60),
                            _label(committed, "derived", 9, 180))
    flags = ("min_days_5", "adv_rider", "lump_rider", "tokusoku_3dis", "waiver_3dis",
             "surg_after_limit")

    def edit(table):
        table = _set("policy_count", [cap], 0.0)(table)
        table = _set("cohort_frac_init", [cap], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        table = table.assign(**{f: table[f].astype(int) for f in flags})
        table = _set("agg_days_dis_init", [anchor], 1095.0)(table)
        table = _set("adv_exhausted_init", [anchor], 1)(table)
        table = _set("waived_init", [anchor], 0.25)(table)
        table = _then(_set("agg_days_dis_init", [acc_short], 1095.0),
                      _set("agg_days_acc_init", [acc_short], short),
                      _set("agg_days_dis_init", [dis_short], short),
                      _set("agg_days_acc_init", [dis_short], 1095.0))(table)
        return _set("issue_age", [teiki], 70)(table)

    model = _read_edited(tmp_path, edit)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        assert all(read[f].dtype == "int64" for f in flags)
        df = _point(model, cap).result_cf()
        assert len(df) == 12 and (df == 0.0).all().all()
        p = _point(model, anchor)
        assert p.duration_mth(0) == 60 and type(p.duration_mth(0)) is int
        assert p.room_dis(0) == 0.0 and p.d_pay_dis(0) == 0.0 and p.adv_pay_pp(0) == 0.0
        assert p.term_rate(0) == 0.0 and p.pols_if(1) > 0.0
        assert p.premiums(0) == pytest.approx(0.75 * p.premium_mth_pp() * p.pols_if(0),
                                              rel=1e-15)
        assert p.check_agg_days() and p.check_adv_ledger() and p.check_waiver_roll_fwd()
        for label, limb in ((acc_short, "acc"), (dis_short, "dis")):
            q = _point(model, label)
            assert q.cells[f"agg_days_{limb}_init"]() == short, label
            assert q.term_rate(0) == 0.0 and q.pols_if(1) > 0.0, label
            assert 0.0 < q.cells[f"room_{limb}"](0) < 1e-12, label
            assert q.check_pols_roll_fwd() and q.check_agg_days(), label
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 684, 1.0)
        one = _point(model, teiki)
        assert (one.expiry_age(), one.proj_len()) == (80.0, 120)
        for point, months in ((9, 1164), (8, 468), (2, 1068), (4, 864), (1, 924)):
            assert _point(model, point).proj_len() == months, point
        for point in (4, 7):
            assert frame_mismatches(_point(sec_model, point).result_cf(),
                                    _point(model, point).result_cf(),
                                    rtol=0, atol=0) == [], point
    finally:
        model.close()


def _every_state_months(start, end, prem_end):
    """The S months a point whose S frame runs from ``start`` to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first policy year and the first anniversary, through which ``Data``'s rules for a
    policy not yet in force end; the months either side of 36, where the lapse ratio
    crosses its reference; each anniversary to the 21st, where the lapse table ends, and
    every fifth after it, where the 受療率 and stay bands step for issue ages that are
    multiples of five, as every S point's is, with the month before each; the premium end
    and the months either side of it; and the last 13 months, the mortality cap among them
    on every 終身 point, and the months after it, which hold no policy.  With
    ``JPLIB_SEC_FULL=1``, every month.  Each after ``start``, the twin's month.
    """
    if SEC_FULL:
        return list(range(start + 1, end))
    months = {*range(1, 14), 35, 36, 37, *range(end - 13, end),
              *(m for a in range(12, end, 12) if a <= 252 or a % 60 == 0
                for m in (a - 1, a)),
              prem_end - 1, prem_end, prem_end + 1}
    return sorted(m for m in months if start < m < end)


def _states(s, points):
    """Each ``(S point, month)`` of :func:`_every_state_months` on ``points`` of ``s``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        if point_id not in points:
            continue
        p = projection(s, key)
        found += [(point_id, d) for d in _every_state_months(0, p.proj_len(),
                                                             int(p.prem_end_month()))]
    return found


def _restated(root, s, states, points):
    """The twins of ``points`` of ``s`` and a row in force at each of ``states``, ``(S
    point, month)``, built by the generator out of ``s`` into a copy of the product
    directory: ``(folder, table)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=(), derived_refs={})
    table, _ = build_sec_table(spec, s)
    policies = s.Data.model_point_table().loc[list(points), "policy_id"]
    table = table[table["source_policy_id"].isin(policies)]
    return _sec_inputs(root, table), table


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
        model.close()


def test_every_state_s_reaches_is_accepted_in_force(s_model, spliced, tmp_path):
    """Every state ``Medical_JP_S`` reaches is a valid opening state (T5).

    ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in force
    can be, so they must accept each state the S model reaches: a rule exercised only on
    the rows the other tests choose could refuse a state S reaches elsewhere (D6).  So each
    point of S is restated in force by the generator at the edges of its windows, or with
    ``JPLIB_SEC_FULL=1`` at every month of its frame (:func:`_every_state_months`), into
    one table beside its twins: ``Data`` reads it, and no row's ``proj_len()`` refuses it
    (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  The splice's References move every state
    but the 先進医療 flag: the age offset the count, the cohort's share, the lapse ratio and,
    through the mortality it reads, the waived share; the loading the day ledgers; the
    lowered caps the 先進医療 ledger and the 入院一時金 count, which is used up and flagged
    under them.  So the test runs on each set of inputs on which those states differ
    (precised at M9), and asserts which states each moves:

    * S as shipped, its nine points under its own References, the switches off, as T1 and
      the committed rows read it (``s_model``), where the mortality cap takes every count
      to 0 in the terminal age's first month and the months after it hold no policy;
    * the splice's, its points and the variants on the contract's menu of aggregate limits
      under :data:`SPLICED_REFS`, the switches on and the caps lowered;
    * the bound variants', the splice's variants of :data:`BOUND` under
      :data:`SPLICED_REFS` and :data:`BOUND_REFS`, whose ledgers reach their limits.

    ``Medical_JP_SEC`` refuses no state ``Medical_JP_S`` reaches on these inputs, so none is
    set aside.  No state S reaches on them flags the 先進医療 rider exhausted: its ledger
    reaches the cap only where a month's frequency is 1, and theirs is 0.0004 a year.
    """
    s = spliced[0]
    menu = [p for p in s.Data.model_point_table().index if p not in BOUND]
    sets = {"shipped": (s_model, list(S_POINTS), {}),
            "spliced": (s, menu, SPLICED_REFS),
            "bound": (s, sorted(BOUND), {**SPLICED_REFS, **BOUND_REFS})}
    found, states = {}, {}
    for tag, (model, points, refs) in sets.items():
        reached = _states(model, points)
        folder, rows = _restated(tmp_path / tag, model, reached, points)
        assert len(rows) == len(points) + len(reached)
        states[tag] = rows.set_index(["source_policy_id", "source_mth"])
        refused = _refused_in_force(folder, refs)
        if refused:
            found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
    assert not found, found
    shipped, splice, bound = states["shipped"], states["spliced"], states["bound"]
    apart = _states_apart(shipped, splice)
    assert apart == set(STATE) - {"adv_exhausted_init"} | {"policy_count"}, apart
    for table in (shipped, splice, bound):
        assert (table["adv_exhausted_init"] == 0).all()
    count = shipped["policy_count"]
    assert (count == 0.0).any() and (count > 0.0).any()
    assert (splice["lump_exhausted_init"] == 1).any()
    la = bound["limit_agg"]
    assert (bound["agg_days_dis_init"] > la - 1.0).any()
    assert (bound["agg_days_acc_init"] > la - 1.0).any()


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell the projection asks
# first (JPLIB-SEC-PLAN.md §4; USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 9).  Each case
# is the shipped tables with one fault, read from a copy, refused by its Data cell alone,
# naming the file, the column and its lines, the header line 1, and through a projection of
# the first point that reads the table.  The lines are the shipped files': mort_table.csv
# holds M at ages 20 to 116 on lines 2 to 98, then F at 20 to 118 on lines 99 to 197, so M's
# age a is on line a - 18 and F's on line a + 79; lapse_table.csv policy years 1 to 21 on
# lines 2 to 22; incidence_table.csv the band edges 20, 25, ..., 90 on lines 2 to 16; and
# los_table.csv the bands 0, 15, 35 and 65, five stays each, on lines 2 to 6, 7 to 11, 12 to
# 16 and 17 to 21.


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


def _los(band, stay):
    return lambda t: (t["band_start"] == band) & (t["stay_days"] == stay)


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "


def _ages_apart(*faults, first=20):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from {first}, the table's first, to "
            f"its own last, one row an age, none below 0; " + "; ".join(faults))


YEARS = (f"{LAPSE}: the policy years must run from 1, one row a year, without a gap or a "
         f"repeat; ")


def _probs(band):
    """The message of a stay band whose probabilities do not sum to 1, up to the sum, whose
    last digits depend on how the sum is taken, and on the CSV's round trip: the test
    completes it from the file as written (:func:`_band_sum`)."""
    return (f"{LOS}: each band's probabilities must sum to 1, within 1e-12; band_start "
            f"{band} sums to ")


def _band_sum(folder, message):
    """``message`` completed, where it ends at a stay band's sum, with the sum ``Data``
    takes of that band's probabilities as the copy's file holds them, Python's ``sum``
    over them in the file's order, so that the message is asserted whole on any Python."""
    if not message.endswith(" sums to "):
        return message
    band = int(message.split("band_start ")[-1].split()[0])
    table = pd.read_csv(folder.parent / LOS)
    probs = pd.to_numeric(table["prob"])[table["band_start"] == band]
    return message + repr(sum(float(p) for p in probs))


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every table is read by every point.  A value no point reads is refused too: the
# female rate at 118, which only a female point issued at 20 would reach in force.  A band's
# probabilities summing to 1 to half the tolerance are read, and to twice it refused.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _mort("M", 50)),
     "mort_age_first", RATE + "[32]", 1),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 35)),
     "mort_age_first", RATE + "[17]", 1),
    ("an infinite mortality rate", MORT,
     _written("mort_rate", float("inf"), _mort("F", 118)), "mort_age_first",
     RATE + "[197]", 1),
    ("a negative mortality rate", MORT, _written("mort_rate", -0.001, _mort("F", 40)),
     "mort_age_first", RATE + "[119]", 1),
    ("a mortality rate past 1", MORT, _written("mort_rate", 1.5, _mort("M", 60)),
     "mort_age_first", RATE + "[42]", 1),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", float("nan"), _mort("F", 20)),
        _written("mort_rate", float("nan"), _mort("M", 20))),
     "mort_age_first", RATE + "[2, 99]", 1),
    ("an age not whole", MORT, _written("age", 35.5, _mort("M", 35)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [17]", 1),
    ("an age written as text", MORT, _written("age", "x", _mort("F", 20)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [99]", 1),
    # numpy casts a number past int64 to the least int64, without a word: each table
    # refuses a key of 2**53 or more in size, which an int64 key cannot hold whole.
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _mort("M", 35)), "mort_age_first",
     f"{MORT}: age must be below 2**53 in size; it is not on line [17]", 1),
    # A whole age far past the rest is named at once, its span found from the ages each sex
    # holds rather than counted out, which at 10**15 would not end: the age it left, and
    # the ages between the sex's terminal age and it.
    ("an age far past the table", MORT, _written("age", 10 ** 15, _mort("M", 60)),
     "mort_age_first", _ages_apart("no line holds sex M, age 60",
                                   "no line holds sex M, ages 117 to 999999999999999"), 1),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 21)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [100]", 1),
    ("an age missing", MORT, _dropped(_mort("M", 50)), "mort_age_first",
     _ages_apart("no line holds sex M, age 50"), 1),
    ("an age twice", MORT, _repeated(_mort("F", 40)), "mort_age_first",
     _ages_apart("sex F, age 40 repeats on lines [119, 198]"), 1),
    ("a sex missing", MORT, _dropped(lambda t: t["sex"] == "F"), "mort_age_first",
     _ages_apart("no line holds sex F"), 1),
    ("a sex starting later", MORT, _dropped(_mort("F", 20)), "mort_age_first",
     _ages_apart("no line holds sex F, age 20"), 1),
    ("a blank lapse rate", LAPSE, _written("lapse_rate", float("nan"),
                                           _key_is("policy_year", 3)),
     "lapse_last_year", LAPSE_RATE + "[4]", 1),
    ("a lapse rate past 1", LAPSE, _written("lapse_rate", 1.5, _key_is("policy_year", 5)),
     "lapse_last_year", LAPSE_RATE + "[6]", 1),
    ("a negative lapse rate", LAPSE,
     _written("lapse_rate", -0.1, _key_is("policy_year", 1)),
     "lapse_last_year", LAPSE_RATE + "[2]", 1),
    ("a text lapse rate", LAPSE, _written("lapse_rate", "high", _key_is("policy_year", 21)),
     "lapse_last_year", LAPSE_RATE + "[22]", 1),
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
     YEARS + "policy_year 4 repeats on lines [5, 23]", 1),
    ("no policy year 1", LAPSE, _dropped(_key_is("policy_year", 1)), "lapse_last_year",
     YEARS + "no line holds policy_year 1", 1),
    ("a band edge not whole", INC, _written("age_start", 40.5, _key_is("age_start", 40)),
     "inc_age_first",
     f"{INC}: age_start must be a whole number; it is not on line [6]", 1),
    ("a band edge written as text", INC,
     _written("age_start", "x", _key_is("age_start", 20)),
     "inc_age_first",
     f"{INC}: age_start must be a whole number; it is not on line [2]", 1),
    ("a band edge of 2**53", INC,
     _written("age_start", 2.0 ** 53, _key_is("age_start", 90)),
     "inc_age_first",
     f"{INC}: age_start must be below 2**53 in size; it is not on line [16]", 1),
    ("a band edge twice", INC, _repeated(_key_is("age_start", 45)), "inc_age_first",
     f"{INC}: each age_start must have one row; age_start 45 is on lines [7, 17]", 1),
    ("a blank prevalence", INC, _written("juryoritsu_per_100k", float("nan"),
                                         _key_is("age_start", 40)),
     "inc_age_first",
     f"{INC}: juryoritsu_per_100k must be a number, zero or more; it is not on line "
     f"[6]", 1),
    ("a negative sex factor", INC, _written("inc_factor_f", -0.8, _key_is("age_start", 35)),
     "inc_age_first",
     f"{INC}: inc_factor_f must be a number, zero or more; it is not on line [5]", 1),
    ("an infinite sex factor", INC, _written("inc_factor_m", float("inf"),
                                             _key_is("age_start", 25)),
     "inc_age_first",
     f"{INC}: inc_factor_m must be a number, zero or more; it is not on line [3]", 1),
    ("a mean stay of 0", INC, _written("alos_days", 0.0, _key_is("age_start", 50)),
     "inc_age_first", f"{INC}: alos_days must be a number above 0; it is not on line [8]",
     1),
    ("a text mean stay", INC, _written("alos_days", "long", _key_is("age_start", 85)),
     "inc_age_first", f"{INC}: alos_days must be a number above 0; it is not on line [15]",
     1),
    ("a band start not whole", LOS, _written("band_start", 35.5, _los(35, 2)),
     "los_age_first", f"{LOS}: band_start must be a whole number; it is not on line [12]",
     1),
    ("a stay written as text", LOS, _written("stay_days", "two", _los(0, 2)),
     "los_age_first", f"{LOS}: stay_days must be a whole number; it is not on line [2]", 1),
    ("a stay of 2**53 days", LOS, _written("stay_days", 2.0 ** 53, _los(65, 160)),
     "los_age_first",
     f"{LOS}: stay_days must be below 2**53 in size; it is not on line [21]", 1),
    ("a band start of 2**53", LOS, _written("band_start", 2.0 ** 53, _los(65, 160)),
     "los_age_first",
     f"{LOS}: band_start must be below 2**53 in size; it is not on line [21]", 1),
    ("a band and stay twice", LOS, _repeated(_los(15, 8)), "los_age_first",
     f"{LOS}: each band_start and stay_days must have one row; band_start 15, stay_days 8 "
     f"is on lines [8, 22]", 1),
    ("a stay of 0 days", LOS, _written("stay_days", 0, _los(35, 2)), "los_age_first",
     f"{LOS}: stay_days must be above 0; it is not on line [12]", 1),
    ("a blank probability", LOS, _written("prob", float("nan"), _los(65, 45)),
     "los_age_first", f"{LOS}: prob must be a number from 0 to 1; it is not on line [20]",
     1),
    ("a probability past 1", LOS, _written("prob", 1.25, _los(0, 2)), "los_age_first",
     f"{LOS}: prob must be a number from 0 to 1; it is not on line [2]", 1),
    ("a band summing twice the tolerance past 1", LOS,
     _written("prob", 0.050 + 2e-12, _los(35, 160)), "los_age_first", _probs(35), 1),
]


@pytest.mark.parametrize("case, file, edit, cell, message, point", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(
        tmp_path, case, file, edit, cell, message, point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``Medical_JP_S`` reads a blank rate as NaN, which its cap would keep and every flow
    carry; an infinite one, which the cap reads as certain death; a key that is not whole,
    gapped or repeated, as a ``KeyError`` only where a projection reaches it, or as a wrong
    row; a mean stay of 0 as a division by zero; and a band's probabilities off 1 as
    expected stays scaled without a word.  Here the cell the projection asks first refuses
    each, naming the file, the column and its lines (:data:`UNREADABLE`), and so does a
    projection of a point that reads the table.
    """
    folder = _sec_inputs(tmp_path, _committed(), {file: edit})
    message = _band_sum(folder, message)
    model = mx.read_model(folder, name=_name("edited"))
    try:
        _refused(model.Data.cells[cell], message)
        _refused(_point(model, point).result_cf, message)
    finally:
        model.close()


# los_prob_tol not a finite number, as (case, value): at infinity no band could fail the
# sum's rule, and at NaN or minus infinity every band would, so each is refused by name
# before the sums are compared (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4
# and Term's pool*).
LOS_PROB_TOLS = [("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf)]


def test_a_band_s_probabilities_are_held_to_1_within_the_tolerance(tmp_path):
    """A band's probabilities summing to 1 within ``Data.los_prob_tol`` are read (T5).

    The tolerance is pinned from both sides: a band off 1 by twice the tolerance is refused
    in :data:`UNREADABLE`, and one off by half of it is read here, its projection the
    shipped table's but for that band's expected stays, each the probabilities weighted as
    written.  And the tolerance is a finite number (:data:`LOS_PROB_TOLS`): each value
    not finite is refused by name, which every point reads alike; the compiled refusal
    test asks the same of the compiled ``Data``.
    """
    edit = {LOS: _written("prob", 0.050 + 5e-13, _los(35, 160))}
    model = _read_edited(tmp_path, lambda t: t, edits=edit)
    try:
        assert model.Data.los_prob_tol == 1e-12
        assert model.Data.los_age_first() == 0
        assert _point(model, 1).check_day_limits()
        for _, value in LOS_PROB_TOLS:
            model.Data.los_prob_tol = value
            _refused(model.Data.los_age_first,
                     f"los_prob_tol must be a finite number, not {float(value)}")
        model.Data.los_prob_tol = 1e-12
        assert model.Data.los_age_first() == 0
    finally:
        model.close()


def test_a_read_below_a_table_is_refused_naming_its_point(tmp_path):
    """A read below the first age of the mortality, incidence or length-of-stay table is
    refused by the one cell that reads it, naming the point and the age.

    ``Medical_JP_S``'s lookups raise ``KeyError``, or an empty ``max``, naming no point.
    Each table is cut to start above 20, so that the point issued at 20, point 9, has no
    rate, no 受療率 band or no stay band at its first attained age; every other point,
    issued older, reads on.  Above the tables every read takes the last row, as in
    ``Medical_JP_S``: the terminal age's rate, the 90+ band and the 65+ band.
    """
    cuts = ((MORT, _dropped(lambda t: t["age"] < 21),
             "point_id 9: mort_table.csv has no rate at attained age 20"),
            (INC, _dropped(_key_is("age_start", 20)),
             "point_id 9: incidence_table.csv has no band at attained age 20"),
            (LOS, _dropped(lambda t: t["band_start"] < 35),
             "point_id 9: los_table.csv has no band at attained age 20"))
    for file, edit, message in cuts:
        model = _read_edited(tmp_path / file.split(".")[0], lambda t: t,
                             edits={file: edit})
        try:
            _refused(_point(model, 9).result_cf, message)
            assert len(_point(model, 1).result_cf()) == 924
        finally:
            model.close()


# The committed rows the float-key test projects, as (row_kind, S point, source_mth): the
# point issued at 20, whose frame reads the first row of every table and runs past the lapse
# table's last year; the F80 point, which reads the last bands; the 定期 point; a point in
# force, its duration read as a float; and the point issued 13 months on.
FLOAT_ROWS = (("twin", 9, 0), ("twin", 8, 0), ("twin", 6, 0), ("derived", 1, 60),
              ("future", 7, -13))


def test_a_key_written_as_a_float_reads_as_medical_jp_s_reads_it(sec_model, tmp_path):
    """A key written ``35.0`` is the key 35, in every table and in every extent.

    ``Medical_JP_S``'s lookups match a float key to the int the projection asks, so a table
    written by a tool that writes every number with a decimal point reads the same.  Each
    assumption table's keys and the model point table's ``duration_mth`` are written as
    floats, and the rows of :data:`FLOAT_ROWS`, which between them read every table at its
    first and last keys, project what the committed tables project, exactly.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    edits = {MORT: as_float("age"), LAPSE: as_float("policy_year"),
             INC: as_float("age_start"), LOS: as_float("band_start", "stay_days")}
    model = _read_edited(tmp_path, as_float("duration_mth"), edits=edits)
    try:
        for point_id in [_label(_committed(), *row) for row in FLOAT_ROWS]:
            for report in REPORTS:
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
    finally:
        model.close()


# ---------------------------------------------------------------------------
# T6 -- regeneration


def test_the_committed_sec_inputs_are_what_s_generates(s_model):
    """``model_point_table_sec.csv`` is what Medical_JP_S and its table generate today.

    Every row and column, the text cells and the nine opening-state columns included, the
    rows read under References of their own among them: an edit to an S row the table
    copies or derives from, or to an S formula a row's state is read from, fails here until
    ``python tools/gen_sec_points.py Medical_JP_SEC`` regenerates it, in the same commit.
    Text and integers compare exactly, and a float by its value, to 1e-12, because the text
    the writer picks for a computed float depends on the platform's parser (§5).
    """
    assert check_generated(SEC, s_model=s_model) == []


# ---------------------------------------------------------------------------
# The product's own facts


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On a twin of S's new business the two coincide, and its policies enter as new business
    at ``t = 0``.  The anchor cell valued at 60 is in policy year 6, at attained age 45 at
    ``t = 0``, has 864 months of cover left, and is on the books from ``t = 0`` with no new
    business.  The point issued 13 months on has nothing in force and nothing to do before
    ``t = 13``, and a frame of 577 months.  The 定期 point in its last covered month has a
    one-month frame, its survivors leaving at its close by maturity, and nothing is carried
    into ``t = 1``, as S carries nothing into its ``pols_if(480)``.  A timing the model
    does not know is refused rather than answered with another count.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 923)] == [0, 1, 923]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len()) == (924, 924)
    old = _row(sec_model, "derived", 1, 60)
    assert (old.duration_mth(0), old.policy_year(0), old.age(0)) == (60, 6, 45)
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0)) == (864, 0, 0.0)
    assert old.is_active(863) and not old.is_active(864)
    assert old.pols_if(0) == old.pols_if_init() == old.policy_count()
    fut = _row(sec_model, "future", 7, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 577)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 6, 479)
    assert (last.proj_len(), last.age(0), last.expiry_age()) == (1, 74, 75.0)
    assert last.pols_maturity(0) > 0.0
    assert last.pols_if_at(1, _code(last, "BEF_NB")) == 0.0 and last.pols_if(1) == 0.0
    _refused(lambda: old.pols_if_at(0, "BEF_NOTHING"), "invalid timing")


# The rows read under References of their own that the default run compares with S, by
# (S point, source_mth): the 入院一時金 point at 450, both rooms binding and its count used
# up and flagged.  The other four, the 災害 room's, the 先進医療 room's, the 疾病 room's
# and the count used up at 200, whose paths the K14 tests, T2 and C2 hold too, are compared
# on the full grid.
UNDER_CORE = frozenset({(3, 450)})


@pytest.mark.parametrize("grid", GRIDS)
def test_the_committed_rows_continue_their_s_points(sec_model, s_model, grid):
    """Each committed row in force, or issued later, is its S point from its month on.

    T6 compares a float to 1e-12, which pins a small count only to that much of itself, so
    each committed row is compared with its S point frame by frame and cell by cell
    (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the seven derived rows from their
    months, and the row issued 13 months on from S's issue month, at the shipped
    assumptions; and each of the five rows read under References of their own, its
    ``source_refs``, from its month with those References set in both models, as
    ``CI_UK_SEC``'s row under a review change of its own is compared (UKLIB-SEC-PLAN.md
    §6.2, *Record — M3*).  All to 1e-9 relative with no absolute floor but on the
    residuals, every cell but those expense inflation moves (:func:`_continues_s`), which
    the inflation test holds.  The default run compares every row but four of those read
    under References of their own (:data:`UNDER_CORE`), and ``JPLIB_SEC_FULL=1`` those
    four.
    """
    table = sec_model.Data.model_point_table()
    s_table = s_model.Data.model_point_table()
    found, under = [], 0
    for point_id in table.index:
        kind, month = table.at[point_id, "row_kind"], int(table.at[point_id, "source_mth"])
        if kind == "twin":
            continue
        policy = table.at[point_id, "source_policy_id"]
        s_point = int(s_table.index[s_table["policy_id"] == policy][0])
        refs = table.at[point_id, "source_refs"]
        core = not isinstance(refs, str) or (s_point, month) in UNDER_CORE
        if core != (grid == "core"):
            continue
        if isinstance(refs, str):
            under += 1
            settings = dict(SPEC.derived_refs[(s_point, month)])
            assert refs == ", ".join(f"{k} {v!r}" for k, v in settings.items())
            sec = mx.read_model(model_path(SEC), name=_name("under"))
            s = mx.read_model(model_path(TWIN), name=_name("under_s"))
            try:
                for model in (sec, s):
                    for ref, value in settings.items():
                        setattr(model.Projection, ref, value)
                sp = _point(s, s_point)
                _sweep_s(sp)
                found += [f"point {point_id}: {line}" for line in _continues_s(
                    sp, _point(sec, point_id), month)]
            finally:
                sec.close()
                s.close()
            continue
        found += [f"point {point_id}: {line}" for line in _continues_s(
            _point(s_model, s_point), _point(sec_model, point_id), month)]
    assert len(SPEC.derived_refs) == 5 and UNDER_CORE <= set(SPEC.derived_refs)
    assert under == (len(UNDER_CORE) if grid == "core" else 5 - len(UNDER_CORE))
    assert not found, found[:20]


# The point the K14 tests open: the anchor cell valued at 60, policy year 6, attained age
# 45, its 疾病 ledger 3.2596 days and its 災害 ledger 0.2834 of 1,095, ¥300 of 先進医療
# reimbursements paid, 28.52% of its cohort lapsed and 71.00% in force.  At age 45 its
# incidence is 318 / 100,000 x 365 / 20.2 = 0.0574604 a year, a twelfth of it a month,
# 0.00478837, and a hospitalization's paid days on the 35-64 stay row under its 60-day
# limit are 0.300 x 2 + 0.325 x 8 + 0.225 x 20 + 0.100 x 45 + 0.050 x 60 = 15.2.
K14_ROW = (1, 60)


def test_the_lapse_ratio_and_the_cohort_s_share_are_read_from_the_model_point(
        sec_model, s_model, tmp_path):
    """The issued cohort's lapsed share and its share in force are history, read and not
    recomputed (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.6).

    ``Medical_JP_S`` divides each month's lapses by its count at issue, which a point
    counted from its valuation date would read as its count then, the cohort as though
    whole, and load nothing: the selective-lapse loading on incidence reads the lapses of
    the *original* block.  So the anchor cell valued at 60 opens with S's lapsed share
    there, 0.285183, and S's share in force, 0.710016, its count over its count at issue,
    and its share goes on as S's count does.  With the loading switched on at 0.3, the
    lapsed share, the loading, the incidence it loads and the hospital claim are S's from
    month 60, month by month, and the incidence at ``t = 0`` is loaded by ``1 + 0.3 x
    (0.285183 - 0.2) = 1.025555``.  The day ledgers are not compared: S's under the loading
    have run loaded since month 35, and the committed row's were read at the shipped
    References; T2 compares a row restated under the loading in every cell.  The figures
    worked by hand:

    * written 0.5, as though half the cohort had lapsed, the loading at ``t = 0`` is
      ``1 + 0.3 x (0.5 - 0.2) = 1.09``, and the incidence ``0.0574604 x 1.09``; written
      0.1, below the reference, it is 1;
    * the share in force written 1.0, as though the cohort were whole, the lapsed share
      grows by the month's whole lapses, ``1.0 x (1 - q(0)) w(0)``, where the committed
      row adds ``0.710016 x (1 - q(0)) w(0)``; ``q(0) = 0.000129821`` and ``w(0) =
      0.00382964``, the 4.5% of lapse year 6 a twelfth compounded.

    The share is its own chain, which holds no count, so the same row counting 2.5 policies
    loads the same incidence, bit for bit.
    """
    row = _label(_committed(), "derived", *K14_ROW)
    p, s = _point(sec_model, row), _point(s_model, 1)
    assert p.lapse_cum_init() == pytest.approx(s.lapse_cum(60), rel=1e-15)
    assert p.lapse_cum_init() == pytest.approx(0.285183, abs=1e-6)
    assert p.cohort_frac_init() == pytest.approx(s.pols_if(60) / s.pols_if_init(),
                                                 rel=1e-15)
    assert p.cohort_frac(10) == pytest.approx(s.pols_if(70), rel=1e-12)
    on = mx.read_model(model_path(SEC), name=_name("loaded"))
    s_on = mx.read_model(model_path(TWIN), name=_name("loaded_s"))
    try:
        for model in (on, s_on):
            model.Projection.sel_lapse_lambda = 0.3
        mine, theirs = _point(on, row), _point(s_on, 1)
        for t in range(mine.proj_len()):
            for cell in ("lapse_cum", "sel_lapse_factor", "inc_rate"):
                assert mine.cells[cell](t) == pytest.approx(
                    theirs.cells[cell](60 + t), rel=1e-12), (cell, t)
            assert mine.claims(t, _code(mine, "HOSP")) == pytest.approx(
                theirs.claims(60 + t, "HOSP"), rel=1e-12), t
        assert mine.sel_lapse_factor(0) == pytest.approx(
            1.0 + 0.3 * (mine.lapse_cum_init() - 0.2), rel=1e-15)
        assert mine.sel_lapse_factor(0) == pytest.approx(1.025555, abs=1e-6)
    finally:
        on.close()
        s_on.close()
    for written, factor in ((0.5, 1.09), (0.1, 1.0)):
        model = _read_edited(tmp_path / f"lapse{written}",
                             _set("lapse_cum_init", [row], written))
        try:
            model.Projection.sel_lapse_lambda = 0.3
            q = _point(model, row)
            assert q.sel_lapse_factor(0) == pytest.approx(factor, rel=1e-15), written
            assert q.inc_rate(0) == pytest.approx(0.05746039603960396 * factor, rel=1e-15)
        finally:
            model.close()
    model = _read_edited(tmp_path / "whole", _set("cohort_frac_init", [row], 1.0))
    try:
        q = _point(model, row)
        step = (1.0 - q.mort_rate_mth(0)) * q.lapse_rate_mth(0)
        w0 = p.lapse_cum_init()
        assert q.lapse_cum(1) == pytest.approx(w0 + 1.0 * step, rel=1e-15)
        assert p.lapse_cum(1) == pytest.approx(w0 + p.cohort_frac_init() * step, rel=1e-15)
        assert p.cohort_frac_init() == pytest.approx(0.710016, abs=1e-6)
        assert (q.mort_rate_mth(0), q.lapse_rate_mth(0)) == pytest.approx(
            (0.000129821, 0.00382964), rel=1e-5)
    finally:
        model.close()


def test_the_day_ledgers_are_read_from_the_model_point(sec_model, tmp_path):
    """Each limb's 通算 ledger is history, and binds its room from ``t = 0``
    (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.6, §9 item 10).

    At the shipped References no ledger binds, so a model that dropped the two columns and
    opened each ledger at 0 would move no cash flow on any committed row.  But the days a
    policy has spent against each limb are a fact of the contract.  So the anchor cell
    valued at 60 is projected with ledgers no S run gives it, 1,090 days on the 疾病 limb, 5
    days of room, and 1,094 on the 災害 limb, 1 day; the figures worked by hand:

    * a hospitalization's paid days, 15.2, are capped by each limb's room: 5.0 on the 疾病
      limb and 1.0 on the 災害, and its benefit days scale with them, 15.2 x 5.0 / 15.2 and
      15.2 x 1.0 / 15.2, the floor being off;
    * so the hospital claim at ``t = 0`` is ``pols_if(0) x 5,000 x i(0) x (0.92 x 5.0 + 0.08
      x 1.0) = 4.68`` days' worth a hospitalization, where the committed row pays 15.2,
      4.68 / 15.2 = 30.79% of it;
    * the ledgers then grow by the room's share of a month's incidence, ``1,090 + i(0) x
      0.92 x 5.0`` and ``1,094 + i(0) x 0.08 x 1.0``, and the rooms shrink geometrically
      toward the limit, never reaching it, every check closing.
    """
    row = _label(_committed(), "derived", *K14_ROW)
    model = _read_edited(tmp_path, _then(_set("agg_days_dis_init", [row], 1090.0),
                                         _set("agg_days_acc_init", [row], 1094.0)))
    try:
        q, p = _point(model, row), _point(sec_model, row)
        i0 = 0.004788366336633663
        assert q.inc_rate_mth(0) == pytest.approx(i0, rel=1e-15)
        assert q.d_pay(0) == p.d_pay(0) == pytest.approx(15.2, rel=1e-15)
        assert (q.room_dis(0), q.room_acc(0)) == (5.0, 1.0)
        assert (q.d_pay_dis(0), q.d_pay_acc(0)) == (5.0, 1.0)
        assert q.d_ben_dis(0) == pytest.approx(5.0, rel=1e-14)
        assert q.d_ben_acc(0) == pytest.approx(1.0, rel=1e-14)
        hosp = q.pols_if(0) * 5000.0 * i0 * (0.92 * 5.0 + 0.08 * 1.0)
        assert q.claims(0, _code(q, "HOSP")) == pytest.approx(hosp, rel=1e-14)
        hosp_p = p.claims(0, _code(p, "HOSP"))
        assert q.claims(0, _code(q, "HOSP")) / hosp_p == pytest.approx(4.68 / 15.2, rel=1e-14)
        assert q.agg_days_dis(1) == pytest.approx(1090.0 + i0 * 0.92 * 5.0, rel=1e-15)
        assert q.agg_days_acc(1) == pytest.approx(1094.0 + i0 * 0.08 * 1.0, rel=1e-15)
        assert 0.0 < q.room_dis(12) < q.room_dis(1) < 5.0
        assert all(q.agg_days_dis(t) < 1095.0 for t in range(0, q.proj_len(), 60))
        assert q.check_agg_days() and q.check_day_limits() and q.check_net_cf()
        assert q.claims(0, _code(q, "SURGERY")) == p.claims(0, _code(p, "SURGERY"))
    finally:
        model.close()


def test_both_limbs_exhausted_end_cover_at_the_close_of_month_0(tmp_path):
    """Both limbs at their limit is ``Medical_JP_S``'s last month of cover (§6.6).

    Cover ceases when both the 疾病 and 災害 limits are exhausted [S9].  An expected-value
    ledger reaches its limit only in a month whose incidence times its limb's share is 1,
    which no S run here reaches, so no S run reaches the termination; an opening state
    does, and ``Data`` reads it as S's timing reads it: month 0 is the last month of cover,
    and the policies leave at its close.  [S9], read strictly, would have ended cover with
    the stay that reached the second limit, before the valuation instant; the model keeps
    S's month, which the twin identity and the splice need.  The anchor cell valued at
    60 is projected with both ledgers at 1,095: ``term_rate(0)`` is 1; month 0's premium is
    paid, and its surgery claims, but no hospital day, each room being 0; every policy
    surviving month 0's deaths and lapses terminates at its close, ``pols_term(0)``, and
    nothing is in force from ``t = 1``, every check closing.  On the 65歳払済 point valued at
    240, which holds the 三大疾病 特則, both ledgers at its 1,000-day limit still pay month
    0's exempt days, outside the 通算 count, ``0.3 x`` the uncapped benefit days.
    """
    anchor = _label(_committed(), "derived", *K14_ROW)
    special = _label(_committed(), "derived", 4, 240)
    model = _read_edited(tmp_path, _then(
        _set("agg_days_dis_init", [anchor], 1095.0),
        _set("agg_days_acc_init", [anchor], 1095.0),
        _set("agg_days_dis_init", [special], 1000.0),
        _set("agg_days_acc_init", [special], 1000.0)))
    try:
        q = _point(model, anchor)
        assert q.term_rate(0) == 1.0 and q.premiums(0) > 0.0
        assert q.claims(0, _code(q, "HOSP")) == 0.0 and q.claims(0, _code(q, "SURGERY")) > 0.0
        survivors = (q.pols_if(0) * (1.0 - q.mort_rate_mth(0))
                     * (1.0 - q.lapse_rate_mth(0)))
        assert q.pols_term(0) == pytest.approx(survivors, rel=1e-15)
        assert all(q.pols_if(t) == 0.0 for t in range(1, q.proj_len()))
        assert q.check_pols_roll_fwd() and q.check_agg_days() and q.check_net_cf()
        r = _point(model, special)
        assert r.term_rate(0) == 1.0 and r.d_pay_dis(0) == 0.0
        free = 0.3 * r.d_ben_raw(0)
        assert r.d_ben_dis(0) == r.d_ben_acc(0) == pytest.approx(free, rel=1e-15)
        assert r.claims(0, _code(r, "HOSP")) == pytest.approx(
            r.pols_if(0) * r.daily_amount() * r.inc_rate_mth(0) * free, rel=1e-14)
        assert r.pols_if(1) == 0.0
    finally:
        model.close()


def test_the_advanced_medicine_ledger_and_its_flag_are_read_from_the_model_point(
        sec_model, tmp_path):
    """The 先進医療 reimbursements paid are history, and an exhausted rider stays closed
    (UKLIB-SEC-PLAN.md K14 and §6.2, *Record — M3*; JPLIB-SEC-PLAN.md §6.6).

    ``Medical_JP_S`` rebuilds the ledger from today's frequency and severity; at the
    shipped References it reaches ¥4,620 of ¥20,000,000 by the terminal age.  The anchor
    cell valued at 60 is projected with ¥19,900,000 paid, ¥100,000 of room: the
    reimbursement at ``t = 0`` is the room, ¥100,000, not the ¥150,000 severity, the claim
    per policy ``0.0004 / 12 x (100,000 + min(10,000, 500,000))``, and the ledger grows by
    the month's frequency times the room.  And the rider terminates at the cap [S1][S5]: a
    point that reached it before the valuation date, its ledger ¥20,000,000 and its flag
    set, is projected under a cap raised to ¥25,000,000 at the valuation date, and pays
    nothing in any month; with the flag clear, ``Medical_JP_S``'s ``max(0, cap - V)`` would
    reopen it, paying the full ¥150,000 severity again.
    """
    row = _label(_committed(), "derived", *K14_ROW)
    f = 0.0004 / 12.0
    model = _read_edited(tmp_path / "room", _set("adv_paid_init", [row], 19900000.0))
    try:
        q = _point(model, row)
        assert q.adv_pay_pp(0) == 100000.0
        assert q.adv_claim_pp(0) == pytest.approx(f * 110000.0, rel=1e-15)
        assert q.adv_paid(1) == pytest.approx(19900000.0 + f * 100000.0, rel=1e-15)
        assert q.check_adv_ledger()
    finally:
        model.close()
    for flag, paid in ((1, 0.0), (0, 150000.0)):
        model = _read_edited(tmp_path / f"flag{flag}", _then(
            _set("adv_paid_init", [row], 20000000.0),
            _set("adv_exhausted_init", [row], flag)))
        try:
            model.Projection.adv_cap = 25000000.0
            q = _point(model, row)
            assert q.adv_exhausted_init() is bool(flag)
            assert q.adv_pay_pp(0) == paid, flag
            if flag:
                assert all(q.adv_pay_pp(t) == 0.0 for t in range(q.proj_len()))
                assert q.adv_paid(q.proj_len() - 1) == 20000000.0
                assert q.check_adv_ledger()
        finally:
            model.close()
    assert _point(sec_model, row).adv_pay_pp(0) == 150000.0


def test_the_lump_count_and_its_flag_are_read_from_the_model_point(sec_model, tmp_path):
    """The 入院一時金 payments made are history, and a count used up stays used up
    (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.6).

    The 入院一時金 point valued at 120, attained age 65, incidence 1,117 / 100,000 x 365 /
    35.5 = 0.114845 a year, ``i(0) = 0.00957054`` a month, is projected with 49.995
    payments made of its 50: the payments at ``t = 0`` are the room, 0.005, not the month's
    incidence, the lump sum ``pols_if(0) x 100,000 x 0.005``, and the count is exactly 50
    at ``t = 1``, after which nothing is paid.  And the committed row read from S under a
    count limit of 2, its two payments made and flagged used up, pays nothing at the shipped
    limit of 50 in any month, where with the flag clear it would pay the month's incidence
    again, 48 of room left.
    """
    row = _label(_committed(), "derived", 3, 120)
    model = _read_edited(tmp_path / "room", _set("lump_count_init", [row], 49.995))
    try:
        q = _point(model, row)
        assert q.inc_rate_mth(0) == pytest.approx(0.009570539906103286, rel=1e-15)
        assert q.lump_claims_pp(0) == pytest.approx(0.005, rel=1e-12)
        assert q.claims(0, _code(q, "LUMP")) == pytest.approx(q.pols_if(0) * 100000.0 * 0.005,
                                                    rel=1e-12)
        assert q.lump_count(1) == 50.0 and q.lump_claims_pp(1) == 0.0
        assert q.check_lump_ledger()
    finally:
        model.close()
    used = _under(_committed(), 3, 200)
    p = _point(sec_model, used)
    assert (p.lump_count_init(), p.lump_exhausted_init()) == (2.0, True)
    assert all(p.lump_claims_pp(t) == 0.0 for t in range(p.proj_len()))
    model = _read_edited(tmp_path / "clear", _set("lump_exhausted_init", [used], 0))
    try:
        q = _point(model, used)
        assert q.lump_claims_pp(0) == q.inc_rate_mth(0) > 0.0
    finally:
        model.close()


def test_the_waived_share_is_read_from_the_model_point(sec_model, s_model, tmp_path):
    """The waived share entering the valuation month is the point's (K14; D6).

    The waiver point valued at 60 opens with S's waived share there, 0.026051, and its chain
    goes on as S's from month 60.  Written 0.1, which no incidence gives in five years, the
    share is 0.1 at ``t = 0``, the premium is collected from the other 90%, and the chain
    goes on from it: ``u(1) = 0.1 + 0.9 x 0.25 x q(0) / 12``.  And a share waived needs no
    特則: the anchor cell, which holds none, valued at 60 with 0.1 waived by the base
    contract's disability waiver, pays 90% of its premium in every month, its share
    unmoved, ``Medical_JP_S`` giving that waiver no incidence.
    """
    p, s = _row(sec_model, "derived", 7, 60), _point(s_model, 7)
    assert p.waived(0) == pytest.approx(s.waived(60), rel=1e-12)
    assert p.waived(10) == pytest.approx(s.waived(70), rel=1e-12)
    row = _label(_committed(), "derived", 7, 60)
    anchor = _label(_committed(), "derived", *K14_ROW)
    model = _read_edited(tmp_path, _then(_set("waived_init", [row], 0.1),
                                         _set("waived_init", [anchor], 0.1)))
    try:
        q = _point(model, row)
        assert q.waived(0) == 0.1
        assert q.premiums(0) == pytest.approx(0.9 * q.premium_mth_pp() * q.pols_if(0),
                                              rel=1e-15)
        inc = 0.25 * q.mort_rate(0) / 12.0
        assert q.waiver_inc_mth(0) == pytest.approx(inc, rel=1e-15)
        assert q.waived(1) == pytest.approx(0.1 + 0.9 * inc, rel=1e-15)
        a = _point(model, anchor)
        assert not a.waiver_3dis()
        for t in (0, 12, 300):
            assert a.waived(t) == 0.1, t
            assert a.premiums(t) == pytest.approx(0.9 * a.premium_mth_pp() * a.pols_if(t),
                                                  rel=1e-15), t
        assert a.check_waiver_roll_fwd()
    finally:
        model.close()


def test_expense_inflation_runs_on_the_valuation_clock(sec_model, s_model):
    """Maintenance is in valuation-date yen, for every point alike (D7).

    At the shipped 1%, the factor at ``t`` is ``1.01^(t // 12)`` on every point, whatever
    its duration, stepping on the valuation date's anniversaries.  So the anchor cell
    valued at 60 pays S's month-``60 + t`` maintenance deflated by the inflation S had
    applied by then, ``1.01^((60 + t) // 12 - t // 12)``, and the point issued 13 months on
    pays S's maintenance a year of inflation earlier than S's issue month would.
    Acquisition is not inflated on either.  This is the only test that sees inflation run
    on the policy clock: the splice sets the rate to 0, and on a point issued at ``t = 0``
    the clocks agree.
    """
    assert sec_model.Projection.inflation_rate == INFLATION
    p, s = _row(sec_model, "derived", 1, 60), _point(s_model, 1)
    fut = _row(sec_model, "future", 7, -13)
    for t in (0, 11, 12, 30):
        assert p.expense_maint_pp(t) == fut.expense_maint_pp(t) == pytest.approx(
            250.0 * (1 + INFLATION) ** (t // 12), rel=1e-15)
    for t in range(p.proj_len()):
        assert p.expenses(t) == pytest.approx(
            s.expenses(60 + t) * (1 + INFLATION) ** (t // 12 - (60 + t) // 12),
            rel=1e-12), t
    s7 = _point(s_model, 7)
    acq = s7.expense_acq
    for t in range(13, fut.proj_len()):
        if fut.pols_if(t) == 0.0:
            continue
        issued = acq if t == 13 else 0.0
        maint = (fut.expenses(t) - issued) / fut.pols_if(t)
        want = (s7.expenses(t - 13) - issued) / s7.pols_if(t - 13)
        assert maint == pytest.approx(
            want * (1 + INFLATION) ** (t // 12 - (t - 13) // 12), rel=1e-12), t


def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model):
    """¥20,000 and 1.5 times the annualized premium per policy issued, in the issue month.

    On every committed point, what ``expenses(t)`` holds beyond its maintenance part is
    ``20,000 * policy_count()`` in the issue month, ``t = -duration_mth``, and 0 in every
    other month, to 1e-9, and the commission beyond its renewal part is ``1.5 x 12 P x
    policy_count()`` there and 0 elsewhere: the twins of S's new business bear both at
    ``t = 0``, the point issued 13 months on at ``t = 13``, and the points already in force
    never, though on the valuation clock their row 0 is ``t = 0``.  ``Medical_JP_S`` charges
    both at ``t = 0`` on the count in force there, which on a point issued at the valuation
    date is the issued count, so the twins agree with S at any count.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        ts = range(p.proj_len())
        issue = -table.at[point_id, "duration_mth"]
        acq = [p.expenses(t) - p.expense_maint_pp(t) * p.pols_if(t) for t in ts]
        assert acq == pytest.approx([p.expense_acq * p.policy_count() if t == issue
                                     else 0.0 for t in ts], abs=1e-9), point_id
        renew = [p.comm_renewal_rate * p.premiums(t) if p.duration_mth(t) >= 12 else 0.0
                 for t in ts]
        init = [p.commissions(t) - renew[t] for t in ts]
        want = p.comm_init_rate * 12.0 * p.premium_mth_pp() * p.policy_count()
        assert init == pytest.approx([want if t == issue else 0.0 for t in ts],
                                     abs=1e-9), point_id
        assert (issue in ts) == (sum(acq) > 0.0), point_id


def test_renewal_commission_runs_on_the_policy_clock(sec_model):
    """Renewal commission starts at policy month 12, wherever the frame opens.

    ``Medical_JP_S`` tests ``t >= 12``, which is the policy's twelfth month only on a point
    issued at ``t = 0``.  On the anchor cell valued at 60, renewal commission is paid from
    ``t = 0``; on the point issued 13 months on, from ``t = 25``, its first anniversary,
    and not at ``t = 13 .. 24``, though they are past the valuation date's twelfth month.
    """
    old, fut = _row(sec_model, "derived", 1, 60), _row(sec_model, "future", 7, -13)
    assert old.commissions(0) == pytest.approx(0.03 * old.premiums(0), rel=1e-12)
    assert fut.commissions(13) == pytest.approx(
        fut.comm_init_rate * 12.0 * fut.premium_mth_pp() * fut.policy_count(), rel=1e-15)
    assert all(fut.commissions(t) == 0.0 for t in range(14, 25))
    assert fut.premiums(25) > 0.0
    assert fut.commissions(25) == pytest.approx(0.03 * fut.premiums(25), rel=1e-12)


def test_the_premium_end_runs_on_the_policy_clock(sec_model, tmp_path):
    """The 65歳払済 premium end, its surrender value and the waiver's close fall at policy
    month 240, wherever the frame opens (§6.6).

    ``Medical_JP_S`` stops premiums, starts the surrender value and closes the waiver's
    incidence where ``t >= prem_end_month()``, its own policy months.  The 65歳払済 point
    valued at 240, the month of its 契約応当日 at age 65, pays no premium in any month of its
    frame, holds a surrender value of 10 x ¥5,000 = ¥50,000 from ``t = 0``, and pays it on
    every month's lapses, where on the valuation clock ``t = 0`` is no premium end.  The
    65歳払済 twin issued at the valuation date pays its last premium at ``t = 239``; and with
    the 特定三疾病 waiver switched on, its incidence runs to ``t = 239`` and is 0 from 240,
    on the twin and on the point valued at 240 alike.
    """
    end = _row(sec_model, "derived", 4, 240)
    assert end.prem_end_month() == 240.0 and end.duration_mth_init() == 240
    assert all(end.premiums(t) == 0.0 for t in range(end.proj_len()))
    assert end.cv_pp(0) == 50000.0
    assert end.claims(0, _code(end, "LAPSE")) == pytest.approx(end.pols_lapse(0) * 50000.0,
                                                               rel=1e-15)
    twin = _row(sec_model, "twin", 4, 0)
    assert twin.premiums(239) > 0.0 and twin.premiums(240) == 0.0
    assert twin.cv_pp(239) == 0.0 and twin.cv_pp(240) == 50000.0
    rows = [_label(_committed(), "twin", 4, 0), _label(_committed(), "derived", 4, 240)]
    model = _read_edited(tmp_path, _set("waiver_3dis", rows, True))
    try:
        on, at = _point(model, rows[0]), _point(model, rows[1])
        assert on.waiver_inc_mth(239) > 0.0 and on.waiver_inc_mth(240) == 0.0
        assert all(at.waiver_inc_mth(t) == 0.0 for t in range(at.proj_len()))
    finally:
        model.close()


def test_the_teiki_cover_ends_at_its_final_renewal(sec_model, s_model):
    """The 定期 point's cover runs out at its final renewal, on the policy clock (§6.6).

    The 定期 point renews every ten years from 35, to its final expiry at 75, the last
    renewal completing by 80: 480 months from issue, renewals at 120, 240 and 360 not
    repriced.  Valued in its last covered month, 479, its frame is one month, its premium
    S's, and its survivors of month 0's deaths and lapses leave at its close by maturity,
    S's ``pols_maturity(479)``, nothing being carried into ``t = 1``; the roll-forward
    closes on them.  Valued at 120, on a renewal, nothing happens at ``t = 0`` that a
    month between renewals does not do: the premium is level.
    """
    last, s = _row(sec_model, "derived", 6, 479), _point(s_model, 6)
    assert (last.end_mth(), last.proj_len()) == (480, 1)
    assert last.premiums(0) == pytest.approx(
        last.premium_mth_pp() * last.pols_if(0), rel=1e-15)
    assert last.pols_maturity(0) == pytest.approx(s.pols_maturity(479), rel=1e-12)
    assert last.pols_maturity(0) == pytest.approx(
        last.pols_if(0) * (1.0 - last.mort_rate_mth(0)) * (1.0 - last.lapse_rate_mth(0)),
        rel=1e-15)
    assert last.check_pols_roll_fwd()
    twin = _row(sec_model, "twin", 6, 0)
    assert [twin.premiums(t) / twin.pols_if(t) for t in (119, 120, 121)] == pytest.approx(
        [1300.0] * 3, rel=1e-15)


# ---------------------------------------------------------------------------
# The cap on mortality
#
# mort_rate caps the annual rate at 1 with its bound second, as Medical_JP_S does since M0.
# The shipped table's rate is 1 at each sex's terminal age, and mort_be_factor of 1.25 takes
# the product there to 1.25: so the cap binds on every 終身 point as shipped, in the first
# month of its terminal age, 12 (omega - x), month 912 on the anchor cell, and every policy
# then in force dies in that month.  No variant table is needed.
CAP_MTH = 912


def test_the_mortality_cap_binds_at_the_terminal_age_in_both_models(sec_model, s_model,
                                                                     tmp_path):
    """Where the annual mortality product passes 1, both models' rate is 1.

    On the anchor cell, ``Medical_JP_S``'s product of the factor and the table rate is
    1.25 from month :data:`CAP_MTH`, the first of its terminal age, 116, to the end of its
    frame, and below 1 before.  Both models cap it: ``mort_rate`` and the monthly rate,
    ``1 - (1 - q)^(1/12)``, are 1.0 in every one of those months, the float, not the int
    1, which compares equal to it, and S's are floats below 1 in every month before.  So
    every policy in force at the start of the capped month dies in it, none is in force
    after it, and every report holds finite floats alone.

    Three rows of the point: its twin, issued at the valuation date; the committed row
    valued at the capped month, opened with S's count and state there; and a row restated
    in the month before the cap, built from S by the generator.  Each is compared with S in
    every cell, the capped months included, as T1 and the splice compare them, to 1e-9
    relative with no absolute floor, but for the residuals, which keep the floor of 1e-9
    (USLIB-SEC-PLAN.md §5.1, step 6); and on each the rate is 1.0 from its first capped
    month, every policy in force there dies in it, and the count is 0.0 after it.
    """
    sp = _point(s_model, 1)
    end = sp.proj_len()
    product = [sp.mort_be_factor * sp.mort_rate_base(t) for t in range(end)]
    cap = next(t for t in range(end) if product[t] > 1)
    assert (cap, sp.age(cap), product[cap]) == (CAP_MTH, 116, 1.25)
    after = range(cap, end)
    for rate in (sp.mort_rate, sp.mort_rate_mth):
        assert all(type(rate(t)) is float and rate(t) < 1.0 for t in range(cap))
        assert [(type(rate(t)), rate(t)) for t in after] == [(float, 1.0)] * len(after)
    spec = dataclasses.replace(SPEC, derived=((1, cap - 1),), future=(), derived_refs={})
    rows, _ = build_sec_table(spec, s_model)
    model = mx.read_model(_sec_inputs(tmp_path, rows), name=_name("capped"))
    try:
        cases = ((_row(sec_model, "twin", 1, 0), 0, cap, TWIN_EXEMPT_DEFAULT | SPEC.exempt),
                 (_row(sec_model, "derived", 1, cap), cap, 0, SPLICE_EXEMPT),
                 (_row(model, "derived", 1, cap - 1), cap - 1, 1, SPLICE_EXEMPT))
        for p, month, first, exempt in cases:
            keep = exempt | INFLATION_CELLS if month else exempt
            assert _mismatches(sp, p, t_offset=month, exempt=keep | RESIDUALS,
                               atol=0.0) == [], month
            assert _mismatches(sp, p, t_offset=month,
                               exempt=keep | (set(sp.cells) - RESIDUALS)) == [], month
            capped, later = range(first, p.proj_len()), range(first + 1, p.proj_len())
            for rate in (p.mort_rate, p.mort_rate_mth):
                assert [(type(rate(t)), rate(t)) for t in capped] == (
                    [(float, 1.0)] * len(capped)), month
            assert p.pols_if(first) > 0.0 and p.pols_death(first) == p.pols_if(first), month
            assert [p.pols_if(t) for t in later] == [0.0] * len(later), month
            for report in REPORTS:
                frame = p.cells[report]()
                assert (frame.dtypes == "float64").all(), (month, report)
                assert np.isfinite(frame.to_numpy(dtype=float)).all(), (month, report)
    finally:
        model.close()


# A NaN sent to each bound written with its bound second, as (the bound, the Reference that
# feeds it, set to NaN on a model read for the test before it computes anything, the S
# point whose twin reads it, and the calls that must give the float NaN).  The mortality cap
# reads mort_be_factor; the selective-lapse loading's max reads sel_lapse_ref, at the
# shipped loading of 0, since 0 x NaN is NaN; each limb's room reads its ledger, which a NaN
# limb share makes NaN a month on; the 先進医療 reimbursement's min reads the severity, its
# value, with the room its bound, and the top-up's min the top-up rate; the 入院一時金
# payments' min reads the month's incidence, NaN through the loading; and each limb's paid
# days' min reads the days a hospitalization consumes, NaN through the 特則's share.  A bound
# written first would turn each NaN into the bound.  A NaN in a bound that is not a literal
# is lost wherever the min takes it second, which proj_len() refuses: adv_cap,
# adv_topup_cap, lump_max_count and each limb's inputs.  This form runs compiled unchanged,
# since a compiled ItemSpace takes the References when it is made (USLIB-SEC-PLAN.md §5.1,
# step 6, precised at M12).
NAN_BOUNDS = [
    ("the mortality cap, min(q, 1.0)", "mort_be_factor", 1,
     [("mort_rate", (0,)), ("mort_rate_mth", (923,)), ("pols_if", (1,))]),
    ("the loading's max, max(w_cum - w_ref, 0.0)", "sel_lapse_ref", 1,
     [("sel_lapse_factor", (0,)), ("inc_rate", (0,)), ("agg_days_dis", (1,))]),
    ("the 疾病 room's max, max(LA - A_dis, 0.0)", "s_dis", 1,
     [("agg_days_dis", (1,)), ("room_dis", (1,))]),
    ("the 災害 room's max, max(LA - A_acc, 0.0)", "s_acc", 1,
     [("agg_days_acc", (1,)), ("room_acc", (1,))]),
    ("the reimbursement's min(S_adv, room)", "adv_sev", 1,
     [("adv_pay_pp", (0,)), ("adv_claim_pp", (0,))]),
    ("the top-up's min(rate pay, cap)", "adv_topup_rate", 1, [("adv_claim_pp", (0,))]),
    ("the lump sum's min(i, room)", "sel_lapse_ref", 3, [("lump_claims_pp", (0,))]),
    ("the paid days' min(d_pay, room)", "share_3dis", 4,
     [("d_pay_dis", (0,)), ("d_pay_acc", (0,))]),
]


@pytest.mark.parametrize("bound, ref, s_point, calls", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_bound_stays_nan(bound, ref, s_point, calls):
    """A NaN that reaches a bound written second stays NaN, and is not read as the bound.

    ``min`` keeps its first argument unless a later one compares smaller, and ``max`` unless
    a later one compares larger, in modelx and compiled alike, and no comparison with NaN
    holds, so with its bound first each would turn a NaN into the bound.  Each is written
    with its bound second (:data:`NAN_BOUNDS`): the mortality cap as ``Medical_JP_S`` writes
    it since M0, and the loading's and each room's ``max``, which ``Medical_JP_S`` writes
    bound first, here value first, equal in value to S's, a zero's sign apart.  The
    Reference that feeds it is set to NaN on a model read for the test, and every call must
    give the float NaN.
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


# The seven checks, each with its residual.
CHECKS = (("check_pols_roll_fwd", "check_pols_roll_fwd_resid"),
          ("check_agg_days", "check_agg_days_resid"),
          ("check_day_limits", "check_day_limits_resid"),
          ("check_adv_ledger", "check_adv_ledger_resid"),
          ("check_lump_ledger", "check_lump_ledger_resid"),
          ("check_waiver_roll_fwd", "check_waiver_roll_fwd_resid"),
          ("check_net_cf", "check_net_cf_resid"))

# Inputs the frame accepts that make a residual NaN, as (case, the References, the S point
# whose twin is read, the checks whose residual is then NaN in some month of their own): a
# NaN and an infinite expense inflation, which no refusal reads.  From the valuation date's
# first anniversary each makes the maintenance expense NaN or infinite, Python's power and
# C's alike from a base that is not a finite number, and so the cash flow statement's
# residual NaN, inf - inf where the expense is infinite; every other check holds.  Before
# it the power is 1, NaN to the power 0 among them.  Term's NAN_INPUTS holds the NaN since
# its pool step.  expense_maint_pp calls Python's own power only where its own is infinite
# from a finite base (OVERFLOWS): from these it carries the NaN or the infinity on, as E
# did, where without the finite-base half it would raise the float Python's power returns,
# which is no exception (USLIB-SEC-PLAN.md, *Record -- M22*).
NAN_INPUTS = [
    ("a NaN expense inflation", {"inflation_rate": math.nan}, 1, ("check_net_cf",)),
    ("an infinite expense inflation", {"inflation_rate": math.inf}, 1, ("check_net_cf",)),
]


def test_no_check_passes_a_residual_that_is_not_a_number():
    """No check passes a residual that is NaN (USLIB-SEC-PLAN.md §7.1, *Precised at M3*,
    item 11; UKLIB-SEC-PLAN.md §6.2, CI's *Carried*).

    A check is ``abs(resid) <= tolerance`` over the frame, and no comparison with NaN
    holds, so a NaN residual would fail it; and the frame comes first.  With ``share_3dis``
    NaN, set on a model read for the test before it computes anything, the 65歳払済 twin's
    days per hospitalization are NaN, and so are the residuals that read them, the
    ledgers', the day limits' and the cash flow's, each ``max`` in them written value first
    so that the NaN reaches it; and each of the seven checks, asking ``proj_len()`` for the
    frame, is refused the Reference, by name, before it compares one.  On the shipped
    References each residual is a number and each check the bool True.

    And two inputs the frame accepts make a residual NaN (:data:`NAN_INPUTS`), a NaN and an
    infinite expense inflation, each set on a model read for the test: on the twin of S's
    anchor cell the cash flow statement's residual is NaN in some month of the frame
    (:func:`_check_args`) and its check the bool False, and every other check, whose
    residual the input does not reach, stays the bool True.
    """
    for share, closes in ((math.nan, False), (0.3, True)):
        model = mx.read_model(model_path(SEC), name=_name("nan_check"))
        try:
            model.Projection.share_3dis = share
            p = _row(model, "twin", 4, 0)
            for resid in ("check_agg_days_resid", "check_day_limits_resid",
                          "check_net_cf_resid"):
                assert math.isnan(p.cells[resid](0)) != closes, (share, resid)
            for check, _ in CHECKS:
                if closes:
                    assert p.cells[check]() is True, check
                else:
                    _refused(p.cells[check], "point_id 4: share_3dis must be a number "
                                             "from 0 to 1, not nan")
        finally:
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
            model.close()


def _check_args(p, check):
    """The arguments ``check`` reads its residual at on ``p``: every check of this model
    runs over the frame, ``t = 0 … proj_len() - 1``."""
    return [(t,) for t in range(p.proj_len())]


def _nan_at_the_first_month(t):
    """A residual NaN at ``t = 0``, the first month of a check over the frame, and 0 at
    every other: one of the formulas a test puts in place of a residual's, each read in the
    Space's namespace."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_last_month(t):
    """A residual NaN in the frame's last month, ``proj_len() - 1``, and 0 elsewhere."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


@pytest.mark.parametrize("check, resid", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid):
    """Each check returns False where its residual is NaN at one index of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*; M10's review, its finding 6).

    A check is ``abs(resid) <= tolerance`` over the frame, which no NaN passes; but no
    input the frame accepts gives every residual a NaN, so the residual's formula is
    replaced, on a model read for the test, by one that is NaN at one index and 0 at every
    other: the first of the check's own range, then its last (:func:`_check_args`), as
    ``IncomeTerm_JP_SEC``'s and ``WholeLife_JP_SEC``'s tests do.  On every committed point
    the residual is NaN at that index and at no other of the range, and the check is the
    bool False each time, where with its own formula it is True.  A check that asked
    whether any residual was past its tolerance, ``not abs(r) > tol``, would pass NaN, and
    a loop that stopped a month short, or started a month late, would pass the month it
    skips, on every point whose frame is longer than a month: NaN in every month, the
    module's first form, held those two through the one-month row alone.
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


def _outside_cover_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, departs from OUTSIDE_COVER.

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each of its four timings, and
    ``claims`` at each kind and its total, ``ALL``, in every month before issue and at ``t =
    proj_len()``, the first month after cover, which the count's look-ahead reads, against
    :data:`OUTSIDE_COVER`; the counts carried, ``pols_if``, ``"BEF_NB"`` and ``"BEF_DECR"``,
    and the cohort's share, 0 there too, and every ledger 0 before issue.  Then whether any
    of :data:`IN_COVER_ONLY` was evaluated at a month outside cover on the way, which only a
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
    for t in range(p.t_entry()):
        for name in ("lapse_cum", "agg_days_dis", "agg_days_acc", "adv_paid",
                     "lump_count", "waived"):
            ask(name, (t,), 0.0)
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [(name, (t,), 0.0) for name in ("pols_if", "cohort_frac")]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        for name, args, want in calls:
            ask(name, args, want)
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    return faults


def test_every_guarded_cell_holds_its_outside_cover_value(spliced):
    """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

    On every committed point, in every month before issue and in the first month after
    cover, ``t = proj_len()``, which the count's look-ahead reads, on a model that evaluates
    nothing else; the counts carried, the cohort's share and the ledgers are 0 before
    issue, and the counts 0 at ``t = proj_len()`` too, as ``Medical_JP_S``'s
    ``pols_if(proj_len())`` is.  So afterwards none of :data:`IN_COVER_ONLY` may hold a
    value from outside cover: ``is_active``'s docstring promises that outside cover no
    cell evaluates a rate, and no table is read at an attained age or a policy year the
    policy does not have.

    The committed table's one point issued after the valuation date is the waiver point, so
    the same scan runs on the splice's future rows, the core's or, with
    ``JPLIB_SEC_FULL=1``, all of them: the 定期 point, the 65歳払済 point and a variant whose
    aggregate limit binds among them.  Each row is made afresh first and released after.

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
        f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))


def test_the_points_sum_row_by_row_into_a_block(spliced):
    """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

    S point 1's twin, the point restated at month 12 and the point issued 12 months on,
    summed as ``run_sec.py --block`` sums them, are indexed 0..935 and equal S's frame added
    to itself moved 12 months earlier and 12 months later.  A model whose frames sat on the
    policy clock would fail it.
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
    assert list(block.index) == list(range(936))
    assert frame_mismatches(expected, block) == []


# The labels an extract carries in the test below: the committed points' in reverse, from
# 122 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(122, 100, -1))

# The rows of the extract the test projects, as (row_kind, S point, source_mth), a row of
# each kind: two twins, the 定期 one among them; three rows in force, the 定期 point in its
# last month and the anchor cell at its mortality cap among them; and the point issued 13
# months on.  And the row read under a count limit of 2, its count used up and flagged.
EXTRACT_ROWS = (("twin", 8, 0), ("twin", 6, 0), ("derived", 7, 60), ("derived", 6, 479),
                ("derived", 1, 912), ("future", 7, -13))


def _extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    return extract


def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs`` record how the
    generator made each shipped row, and an administration extract carries none of them.
    Read without them, and with every label changed, a row of each kind
    (:data:`EXTRACT_ROWS`) projects what the committed table projects, in every report, to
    1e-12, and ``run_sec.py``, run beside that extract, prints the point without saying
    where it came from.  On every shipped row
    in force ``source_mth`` equals ``duration_mth``, so a formula that read the one for the
    other would pass every test that leaves ``duration_mth`` as generated.  And a refusal
    names the extract's label.
    """
    extract = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth", "source_refs")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    folder = _sec_inputs(tmp_path / "extract", extract)
    model = mx.read_model(folder, name=_name("extract"))
    try:
        table = model.Data.model_point_table()
        assert not set(generated_columns(SPEC)) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        committed = _committed()
        rows = [*(_label(committed, *row) for row in EXTRACT_ROWS),
                _under(committed, 3, 200)]
        keys, base_keys = point_keys(model), point_keys(sec_model)
        for at in [list(committed.index).index(label) for label in rows]:
            mine, base = projection(model, keys[at]), projection(sec_model, base_keys[at])
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (keys[at], report)
            _release(model, keys[at])
    finally:
        model.close()
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "MED-JP-0001-M60"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 1, 60).pols_if(0)
    assert out.splitlines()[:2] == [
        f"model point {label}: MED-JP-0001-M60 - M40 shushin (whole of life), 5,000 "
        f"JPY/day, 60-day and 1,095-day limits, premiums for life, advanced medicine",
        f"at the valuation date: in force 60 months: policy year 6, attained age 45, "
        f"{count:.6f} in force"]
    last = extract.index[extract["policy_id"] == "MED-JP-0006-M479"][0]
    moved = _set("duration_mth", [last], 481)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved), name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 481 is at or past the end of cover, "
                 f"policy month 480")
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
    return {TABLE: (_committed(), MALFORMED)}


def _page_folder(tmp_path, tables, drop):
    """A copy of the product directory whose own tables are the committed ones of
    ``tables`` without the columns ``drop`` names, ``{file: [column]}``, ``run_sec.py``
    beside the model; its SEC folder."""
    reduced = {file: table.drop(columns=drop.get(file, []))
               for file, (table, _) in tables.items()}
    folder = _sec_inputs(tmp_path, reduced[TABLE])
    shutil.copy(model_path(SEC).parent / "run_sec.py", folder.parent / "run_sec.py")
    return folder


@pytest.mark.parametrize("grid", GRIDS)
def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path, grid):
    """``model-sec.md`` names each column of the model's own tables that no cell or check
    reads, and no other, and says truly which of them ``run_sec.py``'s report reads.

    The columns ``Data`` accepts a table without are its committed columns less those the
    module's malformed cases hold it refused without, by name, :data:`MALFORMED`'s for the
    model point table, each case's edit taking its column out of the committed file.  They
    are the columns the page names, table by table, in the file's order, and each count word
    of a list numbers the names after it there.  No formula of the model, the checks' among
    them, names one of them as a string constant, and ``run_sec.py`` names, of them, those
    the page says its report reads and no other, the page saying of each once whether the
    report reads it.  Read on the committed tables without every column the page names, the
    model answers every ``Data`` cell that takes no argument and projects its first point in
    force.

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


# The committed points whose frames the default run's block sums, beside a copy of the
# table holding them alone: point 10, restated in force at S's month 60, and point 17, to be
# issued 13 months on, two frames of two lengths and two standings.  The full grid sums the
# committed table's 22 (JPLIB-SEC-PLAN.md §7, *Record — M19*, the Close's second part, the
# first finding of its review).
BLOCK_POINTS = (10, 17)


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    return (f"in force {d} months: policy year {p.policy_year(0)}, attained age "
            f"{p.age(0)}, {p.pols_if(0):.6f} in force")


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_a_point_and_the_block(sec_model, tmp_path, grid):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell, the runner's default, with its lines at the valuation
    date, each asserted whole, so that a longer number cannot pass for the one asserted,
    and its first twelve rows of cash flows, counts and ledgers.  Point 6, the 定期 point;
    point 10, restated in force at S's month 60, with its ledgers at ``t = 0``; and point
    17, to be issued 13 months on: each with the lines that say where its row came from and
    where it stands, which only the committed table's generator columns can say.  And the
    block: a line for each of the 22 points, in table order, its first twelve rows, which
    must be the committed points' frames summed row by row, as this test sums them, and
    those frames summed into projection years, each year's count the one in force in its
    first month.  Nothing else runs the runner on the committed table.  The default run
    takes point 10 and the block of :data:`BLOCK_POINTS`, run beside a copy of the table
    holding them alone, and the full grid the anchor cell, points 6 and 17 and the
    committed table's block, its 22 points.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    p = _row(sec_model, "derived", 1, 60)
    points = {
        "6": ["model point 6: MED-JP-0006 (S's MED-JP-0006) - M35 teiki (10-year "
              "renewable) to age 75, 5,000 JPY/day, 60-day and 1,095-day limits, premiums "
              "for life",
              "at the valuation date: issued at the valuation date, t = 0"],
        "10": ["model point 10: MED-JP-0001-M60 (S's MED-JP-0001 at its month 60) - M40 "
               "shushin (whole of life), 5,000 JPY/day, 60-day and 1,095-day limits, "
               "premiums for life, advanced medicine",
               f"at the valuation date: in force 60 months: policy year 6, attained age "
               f"45, {p.pols_if(0):.6f} in force",
               "proj_len = 864 months from the valuation date (t = 0..863); cover ends at "
               "policy month 924",
               f"ledgers at t = 0, per surviving policy: disease "
               f"{p.agg_days_dis_init():,.4f} and accident {p.agg_days_acc_init():,.4f} "
               f"days of 1,095; advanced medicine 300.00 JPY; lump sums 0.0000; waived "
               f"0.000000"],
        "17": ["model point 17: MED-JP-0007-F13 (S's MED-JP-0007, issued 13 months on) - "
               "M70 shushin (whole of life), 15,000 JPY/day, 120-day and 1,095-day "
               "limits, premiums for life, five-day minimum, advanced medicine, lump sum, "
               "3-disease waiver",
               "at the valuation date: to be issued at t = 13, 13 months after the "
               "valuation date"]}
    for point_id, lines in points.items():
        if (point_id == "10") == (grid == "core"):
            assert _run_sec(runner, point_id).splitlines()[:len(lines)] == lines, point_id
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
    keys = dict(zip(table.index, point_keys(sec_model)))
    points = [projection(sec_model, keys[label]) for label in labels]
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
    first twelve rows of cash flows, counts and ledgers."""
    out = _run_sec(runner)
    assert out.splitlines()[:3] == [
        "model point 1: MED-JP-0001 (S's MED-JP-0001) - M40 shushin (whole of life), 5,000 "
        "JPY/day, 60-day and 1,095-day limits, premiums for life, advanced medicine",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 924 months from the valuation date (t = 0..923); cover ends at policy "
        "month 924"]
    anchor = _row(sec_model, "twin", 1, 0)
    assert anchor.result_cf().head(12).round(2).to_string() in out
    assert anchor.result_pols().head(12).round(6).to_string() in out
    assert anchor.result_days().head(12).round(4).to_string() in out


# run_sec.py run as though it sat at /m/products/medical, in a products/ folder whose
# parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/medical/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Carried into Phase 1*; UKLIB-SEC-PLAN.md
    §6.1, *Record — M1*), so that the C step changed nothing in it.  ``--cython`` builds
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


def _padded(line):
    """``line`` with a NUL after each wide character, so that a character's index is its
    column on the page.

    docutils reads a table's columns on the page, where a wide character, 特則 or 疾病,
    takes two, and pads each such character before it slices a row by its rule's spans;
    the symbol map's first column holds some.
    """
    return "".join(ch + "\0" if unicodedata.east_asian_width(ch) in "WF" else ch
                   for ch in line)


def _mapped_cells(doc):
    """The names in the Cells column of the symbol map in ``doc``, the Projection docstring.

    The map is an RST simple table whose header row starts ``Notes symbol``.  The runs of
    ``=`` in the border under the header give the column spans, on the page
    (:func:`_padded`).  A name is an identifier outside the parentheses of the column,
    ``mort_rate_at_age`` of ``mort_rate_at_age(x)``; a cell of two names, ``room_dis(t),
    room_acc(t)``, maps both.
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


# What only Medical_JP_S's docstrings may say: a reference into its Spaces, which the SEC
# pages would link to the wrong model; its clock, t counting policy months from issue and
# t = 0 the first policy month; and its frame's reads at policy months passed as t.
STALE = re.compile(r"~\.Medical_JP_S\.|``t = 0`` is the first policy month"
                   r"|``t`` is the policy month|``t`` counts \*\*policy months\*\*"
                   r"|``t >= 12``|``t == 0``|t // 12 \+ 1")


def test_the_docstrings_describe_the_valuation_clock(sec_model, s_model):
    """The docstrings say what this model is, and none says what only Medical_JP_S is.

    Whitespace is collapsed first, as ``test_model_conventions_jp`` collapses it, so that a
    phrase split across a line break still matches.  The Projection docstring names the
    valuation date, BasicTerm_SE, the policy clock, the SEC table and the product's 通算
    limit.  The symbol map in it maps every cell running in force adds, which are exactly
    the cells ``Medical_JP_S`` lacks, and names nothing the model lacks: every name in it is
    a cell or a Reference.  No row of a simple table in any docstring puts text between two
    of its columns (:func:`_table_overruns`), which would drop the table from the rendered
    page.  And no docstring says what :data:`STALE` matches.
    """
    flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
    for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, "通算"):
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
    assert not stale, f"docstrings that describe Medical_JP_S: {stale}"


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
    ``model_point_file`` changed, to ``model_point_table_sec.csv``: an edit to a table
    reaches both models, and the two can never drift apart.
    """
    assert sec_model.Data.input_dir() == s_model.Data.input_dir()
    files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
    assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
        **files, "model_point_file": TABLE}


def test_the_core_grid_reaches_every_branch(spliced, splice_records):
    """What the default run's T2 and T3 cases reach, which the full grid only multiplies.

    The default run thins the splice to a core (the module docstring), and this test is
    what keeps the thinning from costing a branch.  First, statically, over S's table with
    the variants, each property below holds of some core case: both chassis, both sexes,
    both premium periods, both per-hospitalization limits, each aggregate limit, the
    contract's two and the variants' two, each rider and 特則 and surgery after the limit
    unpaid; and each kind of valuation month: the first months, an anniversary, the lapse
    ratio's crossing, a 定期 renewal, the premium end, a stay band's edge, the mortality
    cap's month and a month after it, and the last covered month.  And of some core future
    case: issued off the valuation anniversaries and on them, more than a year on, each
    chassis, the waiver, the 65歳払済 period and an aggregate limit off the menu.

    Then, on the splice's models, of some core row, each of :data:`AT_VALUATION` and
    :data:`IN_FRAME`, what no column of the table shows: every opening-state column in use,
    a room binding and the premium end at ``t = 0``; and every branch and both sides of
    every ``min`` and ``max`` the full grid reaches: the lapse table's last year, the
    loading's argument either side of 0, each band's edge, the floor, the 特則's days, each
    room binding and not, the riders' rooms binding and not, the waiver's incidence and its
    close, the surrender value, the mortality cap, a 定期 maturity and a 終身 frame's end.

    Each core row's branches were recorded by the T2 or T3 case that compared it
    (:func:`_settle`), and a row no case has recorded is evaluated here.  With
    ``JPLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach nothing
    the core does not.
    """
    s_table = _s_table_with_variants()

    def at(p, column):
        return s_table.at[p, column]

    def cap(p):
        return COVER[p] - 12 if at(p, "chassis") == "shushin" else None

    splices = {
        **{f"the {c} chassis": (lambda k, p, d, c=c: at(p, "chassis") == c)
           for c in ("shushin", "teiki")},
        **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
        **{f"the {w} premium period": (lambda k, p, d, w=w: at(p, "prem_period") == w)
           for w in ("whole_life", "to_65")},
        **{f"a {n}-day limit": (lambda k, p, d, n=n: at(p, "limit_per_hosp") == n)
           for n in (60, 120)},
        **{f"an aggregate limit of {n}": (lambda k, p, d, n=n: at(p, "limit_agg") == n)
           for n in (1000, 1095, 30, 5)},
        **{f"the {m}": (lambda k, p, d, m=m: bool(at(p, m)))
           for m in ("min_days_5", "adv_rider", "lump_rider", "tokusoku_3dis",
                     "waiver_3dis")},
        "surgery after the limit unpaid": lambda k, p, d: not bool(
            at(p, "surg_after_limit")),
        "in the second month": lambda k, p, d: d == 1,
        "on an anniversary": lambda k, p, d: d % 12 == 0,
        "at the lapse ratio's crossing": lambda k, p, d: 34 <= d <= 37,
        "on a 定期 renewal": lambda k, p, d: at(p, "chassis") == "teiki" and d % 120 == 0,
        "at the premium end": lambda k, p, d: (
            at(p, "prem_period") == "to_65" and d == 12 * (65 - int(at(p, "issue_age")))),
        "on a stay band's edge": lambda k, p, d: (
            d % 12 == 0 and int(at(p, "issue_age")) + d // 12 in (35, 65)),
        "in the mortality cap's month": lambda k, p, d: d == cap(p),
        "after the mortality cap": lambda k, p, d: cap(p) is not None and d > cap(p),
        "in the last covered month": lambda k, p, d: d == COVER[p] - 1,
    }
    futures = {
        "issued off the anniversaries": lambda p, k: k % 12 != 0,
        "issued on them": lambda p, k: k % 12 == 0,
        "issued more than a year on": lambda p, k: k > 12,
        **{f"the {c} chassis": (lambda p, k, c=c: at(p, "chassis") == c)
           for c in ("shushin", "teiki")},
        "the waiver": lambda p, k: bool(at(p, "waiver_3dis")),
        "the 65歳払済 period": lambda p, k: at(p, "prem_period") == "to_65",
        "an aggregate limit off the menu": lambda p, k: p in BOUND,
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
# The C step's representation (JPLIB-SEC-PLAN.md §6.6, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8); a timing and a
# kind are int codes, and the claims total is a code of its own (R9, R12); and every sum
# Medical_JP_S takes with Python's sum is written out as the loop sum runs.  These tests
# hold the representation in modelx, with no compiler, in seconds: the compiled section
# after the fingerprint holds the compiled model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_jp.py's SUM_COMPENSATES reads
# it.  The four stay sums and the claims total sum their terms as Medical_JP_S's sum()
# does, written out, so they are S's bits only where sum() compensates.  Python 3.11's
# sum() adds left to right, and there S's totals part from these in many months: the
# tests below hold the rest and skip the bits there, with this reason.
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
    """``terms`` summed as Python's ``sum`` sums floats from Python 3.12, on any Python:
    from the int 0, each addition's rounding error carried, Neumaier's way, and added back
    at the end where it is finite and not 0 (CPython's ``builtin_sum_impl``)."""
    total, c, first = 0, 0.0, True
    for x in terms:
        if first:
            total, first = total + x, False
            continue
        t = total + x
        if abs(total) >= abs(x):
            c += (total - t) + x
        else:
            c += (x - t) + total
        total = t
    if c and math.isfinite(c):
        total += c
    return total


def _plain(terms):
    """``terms`` added left to right from ``0``, as Python 3.11's ``sum`` adds them."""
    total = 0
    for x in terms:
        total = total + x
    return total


# A row on which the kinds' order shows, as (the References, the S point whose twin it
# is, the month): under a 先進医療 severity of 1e-23, finite and 0 or more, which the frame
# accepts, the 先進医療 claim is about 1e-32 of the others, and in month 655 of S point 3's
# twin a compensated sum of the five kinds in reverse parts from one in S's order by an ulp,
# as in its months 665 and 674 (M10's review, its point 4).
TOTAL_ORDER = ({"adv_sev": 1e-23}, 3, 655)


def test_the_all_total_is_s_total_bit_for_bit(sec_model, s_model, tmp_path):
    """``claims(t, ALL)`` is ``Medical_JP_S``'s ``claims(t)``, its ``sum``, to the last bit.

    S totals its five kinds with Python's ``sum``, which compensates from Python 3.12, and
    up to four kinds are non-zero together, the hospital, surgery, 先進医療 and 入院一時金
    claims, where a total written left to right parts from ``sum``'s in the last bit; so
    the total here is the compensated loop written out (``Projection.claims``,
    UKLIB-SEC-PLAN.md §6.2, *Record -- M4*).  In every month of every committed point's
    frame and the month after it, the kinds non-zero together are counted: none, two,
    three and four each occur, and never five, no committed point holding both the
    入院一時金 rider and a surrender value; the total is compared by ``float.hex`` with
    :func:`_neumaier` of the row's own five kinds, which is ``sum``'s on any Python; and a
    plain left-to-right total of the same kinds must part from it in some month, so that
    the comparison can fail.  The loop's branches are held too: a kind larger than the
    total before it, which takes the ``else`` with an error to carry, in some month; and
    the final test of the carried error, which keeps an infinite or a NaN total from
    turning into another, by ``repr``, against S's on a twin under an infinite 入院一時金
    amount and under a NaN 先進医療 severity, two inputs the frame refuses on every point,
    read here past it.  And one row on which the kinds' order shows (:data:`TOTAL_ORDER`),
    where the shipped rows cannot show it, their kinds within a ratio of 2.2e-4 of each
    other: there a compensated sum in reverse parts from one in S's order, and the total
    must be :func:`_neumaier` of the kinds in S's order, which a loop over them in another
    order fails.

    Then, on every twin of S's new business, whose kinds are S's to the last bit, the total
    is compared with S's ``claims(t)`` itself.  T1 compares the totals to 1e-9; this
    compares their bits.  On Python 3.11 (:data:`SUM_COMPENSATES`) S's ``sum`` adds left to
    right, and there the twins' bits skip, naming Python 3.11 (:data:`SUM_311`), the rest
    held.
    """
    total = _code(sec_model.Projection, "ALL")
    kinds = [_code(sec_model.Projection, kind) for kind in KINDS if kind != "ALL"]
    found, counts, plain_apart, larger = [], dict.fromkeys(range(6), 0), 0, 0
    for key, point_id in zip(point_keys(sec_model), _committed().index):
        p = projection(sec_model, key)
        for t in range(p.proj_len() + 1):
            values = [p.claims(t, kind) for kind in kinds]
            counts[sum(v != 0.0 for v in values)] += 1
            want = _neumaier(values)
            plain_apart += float(_plain(values)) != want
            running = 0.0
            for v in values:
                larger += running != 0.0 and abs(v) > abs(running)
                running += v
            if p.claims(t, total).hex() != float(want).hex():
                found.append(f"point {point_id}, t = {t}: {p.claims(t, total)!r}, the "
                             f"kinds' compensated sum {want!r}")
    assert counts[5] == 0 and all(counts[n] > 0 for n in (0, 2, 3, 4)), counts
    assert plain_apart and larger, (plain_apart, larger)
    assert not found, found[:10]
    refs, s_point, month = TOTAL_ORDER
    model = mx.read_model(model_path(SEC), name=_name("total_order"))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        p = _row(model, "twin", s_point, 0)
        values = [p.claims(month, kind) for kind in kinds]
        want = float(_neumaier(values)).hex()
        assert float(_neumaier(values[::-1])).hex() != want, values
        assert p.claims(month, total).hex() == want, (p.claims(month, total), want)
    finally:
        model.close()
    for ref, value, s_point in (("lump_amount", math.inf, 3), ("adv_sev", math.nan, 6)):
        outcomes = []
        for twin in (TWIN, SEC):
            model = mx.read_model(model_path(twin), name=_name("total_branch"))
            try:
                setattr(model.Projection, ref, value)
                proj = (_point(model, s_point) if twin == TWIN
                        else _row(model, "twin", s_point, 0))
                outcomes.append(repr(proj.claims(0) if twin == TWIN
                                     else proj.claims(0, _code(proj, "ALL"))))
            finally:
                model.close()
        assert outcomes[0] == outcomes[1] and outcomes[0] in ("inf", "nan"), (ref, outcomes)
    _hold_the_sums_bits()
    bits = []
    table = _committed()
    for point_id in table.index[table["row_kind"] == "twin"]:
        s, p = _point(s_model, point_id), _point(sec_model, point_id)
        for t in range(p.proj_len()):
            if p.claims(t, total).hex() != s.claims(t).hex():
                bits.append(f"point {point_id}, t = {t}: {p.claims(t, total)!r}, S "
                            f"{s.claims(t)!r}")
    assert not bits, bits[:10]


# The four stay sums Medical_JP_S takes with sum(), each over a band's stays.
STAY_SUMS = ("d_raw", "d_pay_capped", "d_ben_capped", "d_ben_raw")

# A length-of-stay table reshaped, which the stay arrays and sums are held to S on beside
# the shipped one: the 0-14 band holds four stays, its 160-day stay's probability moved to
# its 45-day one; the 15-34 band lists its stays longest first; and the 65+ band holds six,
# a 300-day stay taken out of its 160-day one.  So the widest band holds six, two bands
# hold fewer than the width, and one holds its stays out of order.
def _reshaped_los(table):
    table = table.copy()
    young = (table["band_start"] == 0)
    table.loc[young & (table["stay_days"] == 45), "prob"] = 0.030
    table = table[~(young & (table["stay_days"] == 160))]
    order = table[table["band_start"] == 15].iloc[::-1]
    table = pd.concat([table[table["band_start"] != 15], order])
    old = (table["band_start"] == 65) & (table["stay_days"] == 160)
    table.loc[old, "prob"] = 0.110
    extra = table[old].assign(stay_days=300, prob=0.010)
    return pd.concat([table, extra], ignore_index=True)


def _twins(tmp_path, points, edits=None, tag="twins"):
    """S and SEC read on copies of their inputs holding the rows ``points`` names, as
    ``(s, sec)``.

    ``points`` is ``{label: (S point, changes)}``: S's row of each S point, with
    ``changes`` made, goes into S's table under ``label``, and the committed twin of the S
    point, with the same changes, into SEC's, its ``source_policy_id`` the row's
    ``policy_id``.  A twin opens on its issue values whatever the columns it shares with S
    hold, so this is the row the generator makes of the changed S row, as T6 holds of every
    committed twin, read without projecting S to find each row's first month.  ``edits``
    changes the other inputs of both, as :func:`jp_sec_support.temp_inputs` takes them.
    """
    s_table, committed = _s_table(), _committed()
    s_rows, sec_rows = [], []
    for label, (base, changes) in points.items():
        index = pd.Index([label], name="point_id")
        s_rows.append(s_table.loc[[base]].assign(**changes).set_axis(index))
        sec_rows.append(committed.loc[[base]].assign(**changes).set_axis(index))
    sec_table = pd.concat(sec_rows)
    sec_table["source_policy_id"] = sec_table["policy_id"]
    s = mx.read_model(temp_inputs(tmp_path / tag / "s", model_path(TWIN),
                                  model_points=pd.concat(s_rows), edits=edits),
                      name=_name(f"{tag}_s"))
    try:
        sec = mx.read_model(_sec_inputs(tmp_path / tag / "sec", sec_table, edits),
                            name=_name(tag))
    except BaseException:
        s.close()
        raise
    return s, sec


def _stay_arrays_apart(tag, sec, s, label):
    """Where ``sec``'s stay arrays part from S's ``los_days`` and ``los_probs``, a line a
    band: each band's row, to the band's own count of stays, against S's tuples at the
    band's first age, read on S's point ``label``, the days exactly and each probability by
    ``float.hex``, and the padding past it 0 and NaN."""
    data, sp = sec.Data, _point(s, label)
    days, probs, held = data.los_stay_days(), data.los_prob(), data.los_stay_count()
    found = []
    for b, edge in enumerate(data.los_band_start()):
        n = held[b]
        want_days, want_probs = sp.los_days(int(edge)), sp.los_probs(int(edge))
        if (tuple(int(d) for d in days[b, :n]) != want_days
                or [float(p).hex() for p in probs[b, :n]] != [p.hex() for p in want_probs]
                or (days[b, n:] != 0).any() or not np.isnan(probs[b, n:]).all()):
            found.append(f"{tag}: band {edge}: {days[b]} {probs[b]}, S {want_days} "
                         f"{want_probs}")
    return found


def _stay_rows(sec, s, labels):
    """``[(sum, point, t, SEC's value, S's)]`` for every stay sum, in every month of each
    of ``labels``' frames, SEC's twin of each S point against S's own."""
    rows = []
    for label in labels:
        p, sp = _point(sec, label), _point(s, label)
        for t in range(p.proj_len()):
            for cell in STAY_SUMS:
                rows.append((cell, label, t, p.cells[cell](t), sp.cells[cell](t)))
    return rows


def _stay_terms_apart(s, labels):
    """How many of S's stay sums on ``labels`` a plain left-to-right sum of the same terms
    parts from: the terms S's own ``los_days`` and ``los_probs`` give, in S's order."""
    apart = 0
    for label in labels:
        sp = _point(s, label)
        f, limit = sp.min_days_floor(), sp.limit_per_hosp()
        for t in range(sp.proj_len()):
            b = sp.los_band(t)
            pairs = list(zip(sp.los_days(b), sp.los_probs(b)))
            for cell, terms in (("d_raw", [p * g for g, p in pairs]),
                                ("d_pay_capped", [p * min(g, limit) for g, p in pairs]),
                                ("d_ben_capped", [p * max(f, min(g, limit))
                                                  for g, p in pairs]),
                                ("d_ben_raw", [p * max(f, g) for g, p in pairs])):
                apart += _plain(terms) != sp.cells[cell](t)
    return apart


def test_the_stay_tables_and_sums_are_s_bit_for_bit(sec_model, s_model, tmp_path):
    """The stay arrays hold ``Medical_JP_S``'s ``los_days`` and ``los_probs`` band by band,
    and the four stay sums are S's floats to the last bit.

    S's ``los_days(band)`` and ``los_probs(band)`` return tuples, which no compiled cell can
    return, so T1 exempts them (the spec's ``exempt``), and ``Data.los_stay_days`` and
    ``Data.los_prob`` replace them, which T1 reaches only through the sums.  So each band's
    row, to the band's own count of stays, is held to S's tuple, the days exactly and each
    probability by ``float.hex``, the padding past it 0 and NaN; and each of
    :data:`STAY_SUMS`, which S takes with ``sum`` over a band's stays and the model writes
    out as the loop ``sum`` runs, is held to S's in every month of the frame, first to
    1e-12, then by ``float.hex``.  All on the shipped table, the committed twins, swept
    with the module, and the point issued at 20 with the five-day floor, whose 15-34 band a
    plain sum rounds apart from ``sum``; and again on a table reshaped
    (:func:`_reshaped_los`), its bands of four and six stays and one out of order, on three
    twins (UKLIB-SEC-PLAN.md §6.2, *Record -- M4*: a cell T1 exempts is held to S on the
    shipped table and on a reshaped one), each read as :func:`_twins` reads it.  A
    plain sum of S's own terms must part from S's on some value, so that the comparison can
    fail.  On Python 3.11 (:data:`SUM_COMPENSATES`) S's sums are plain and these are not,
    and the bits skip, naming Python 3.11 (:data:`SUM_311`), the rest held.
    """
    cases = (("shipped", None, {12: (9, {"min_days_5": True, "policy_id": "MED-JP-9112"})}),
             ("reshaped", _reshaped_los, {p: (p, {}) for p in (1, 3, 9)}))
    rows = [("shipped", *row) for row in _stay_rows(sec_model, s_model, S_POINTS)]
    apart = _stay_terms_apart(s_model, S_POINTS)
    arrays = _stay_arrays_apart("shipped", sec_model, s_model, 1)
    widths = {"shipped": sec_model.Data.los_stay_max()}
    for tag, edit, points in cases:
        s, sec = _twins(tmp_path, points, {LOS: edit} if edit else None, tag)
        try:
            if edit:
                arrays += _stay_arrays_apart(tag, sec, s, 1)
                widths[tag] = sec.Data.los_stay_max()
            rows += [(tag, *row) for row in _stay_rows(sec, s, list(points))]
            apart += _stay_terms_apart(s, list(points))
        finally:
            sec.close()
            s.close()
    assert not arrays, arrays
    assert widths == {"shipped": 5, "reshaped": 6}, widths
    assert {row[0] for row in rows} == {"shipped", "reshaped"}
    assert all(mine == pytest.approx(want, rel=1e-12, abs=0.0)
               for *_, mine, want in rows), "a stay sum parts from S's by more than 1e-12"
    _hold_the_sums_bits()
    bits = [f"{tag}, {cell}, point {label}, t = {t}: {mine!r}, S {want!r}"
            for tag, cell, label, t, mine, want in rows if mine.hex() != float(want).hex()]
    assert not bits, f"{len(bits)} sums apart, first: {bits[:10]}"
    assert apart, "a plain sum of S's terms is S's on every value, so nothing can fail"


def test_the_incidence_bands_are_read_in_any_row_order(tmp_path):
    """The incidence band is the largest edge at or below the attained age, whatever order
    the table's rows are in, as ``Medical_JP_S`` takes it (M10's review, its finding 3).

    ``Medical_JP_S``'s band is ``max`` over the table's keys at or below the age, and this
    model's position, :func:`Projection.inc_band_index`, a scan of ``Data``'s edges that
    keeps the largest it meets, in any order; ``Data`` holds the edges in the file's order.
    With the table's rows in descending order, twins read as :func:`_twins` reads them, the
    anchor cell from 40 and the point issued at 20, which between them reach every band,
    hold ``inc_band`` and ``inc_rate_base`` to S's in every month of their frames, ``Data``'s
    edges in the file's order: a scan that kept the last edge it met at or below the age
    would read the anchor's band at 20, not 40.
    """
    def descending(table):
        return table.iloc[::-1].reset_index(drop=True)

    s, sec = _twins(tmp_path, {p: (p, {}) for p in (1, 9)}, {INC: descending}, "inc_order")
    try:
        edges = list(sec.Data.inc_age_start())
        assert edges == sorted(edges, reverse=True), edges
        found = []
        for label in (1, 9):
            p, sp = _point(sec, label), _point(s, label)
            for t in range(p.proj_len()):
                for cell in ("inc_band", "inc_rate_base"):
                    mine, want = p.cells[cell](t), sp.cells[cell](t)
                    if mine != want:
                        found.append(f"point {label}, t = {t}: {cell} {mine!r}, S {want!r}")
        assert not found, found[:10]
    finally:
        sec.close()
        s.close()


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each chassis, sex, premium period and premium mode, which stays a label;
# each flag both ways; and the issue age, which Medical_JP_S reads with int, written with
# a fraction above .5, so that a decode that rounded would part, on each chassis.
DECODED = [
    (1, {"chassis": "shushin"}), (6, {"chassis": "teiki"}),
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    (1, {"prem_period": "whole_life"}), (4, {"prem_period": "to_65"}),
    (1, {"prem_mode": "monthly"}), (2, {"prem_mode": "semiannual"}),
    (3, {"prem_mode": "annual"}),
    *[(p, {flag: value}) for flag in ("min_days_5", "adv_rider", "lump_rider",
                                      "tokusoku_3dis", "waiver_3dis", "surg_after_limit")
      for p, value in ((1, True), (3, False))],
    (1, {"issue_age": 30.7}), (6, {"issue_age": 40.6}), (4, {"issue_age": 44.9}),
]

# The cells each decoded point is compared on, Medical_JP_S's own, which read the text or
# the number themselves, and the decodes here, each against S's reading of the text.
DECODING_CELLS = ("chassis", "sex", "prem_period_type", "prem_mode", "issue_age",
                  "daily_amount", "limit_per_hosp", "limit_agg", "premium_mth_pp",
                  "surg_mult_ih", "surg_mult_op", "min_days_5", "adv_rider", "lump_rider",
                  "tokusoku_3dis", "waiver_3dis", "surg_after_limit", "omega_age",
                  "proj_len", "prem_end_month", "share_free", "min_days_floor")
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex()),
           "is_teiki": lambda s: s.chassis() == "teiki",
           "is_short_pay": lambda s: s.prem_period_type() == "to_65"}


def test_every_decode_is_medical_jp_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``Medical_JP_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin
    into a copy of SEC's, as :func:`_twins` reads them.  On each pair every cell of
    :data:`DECODING_CELLS` agrees exactly, in value and in type, the labels among them;
    each decode of :data:`DECODES` is S's comparison of the text, as an int or a bool;
    the issue age S reads with ``int`` is S's ``int`` of its column, a fraction truncated;
    and the sex's row of the mortality table holds S's rate for that sex at every age of
    the table, at the age less the table's first, and the sex's row of the incidence
    factors S's column of that sex at every band, so that the rates are S's at every age a
    frame reads.  T1 and the splice see these through the cells that use them, at the
    values their points carry; this sees every value, on its own.
    """
    points = {i: (base, {**changes, "policy_id": f"MED-JP-8{i:03d}"})
              for i, (base, changes) in enumerate(DECODED, start=1)}
    s, sec = _twins(tmp_path, points, tag="decoded")
    found = []
    try:
        rates = s.Data.mort_table()["mort_rate"]
        factors = s.Data.incidence_table()
        array, inc = sec.Data.mort_table_array(), sec.Data.inc_factor()
        for label, (base, changes) in zip(points, DECODED):
            case = f"S point {base} with {changes}"
            sp, p = _point(s, label), _point(sec, label)
            for cell in DECODING_CELLS:
                want, got = sp.cells[cell](), p.cells[cell]()
                if got != want or type(got) is not type(want):
                    if not (cell == "prem_end_month" and got == want):
                        found.append(f"{case}: {cell}() is {got!r}, S {want!r}")
            for cell, read in DECODES.items():
                want, got = read(sp), p.cells[cell]()
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S's text gives {want!r}")
            row, first = p.sex_code(), sec.Data.mort_age_first()
            for a in range(first, sp.omega_age() + 1):
                if array[row, a - first] != rates.loc[(sp.sex(), a)]:
                    found.append(f"{case}: row {row} at age {a} is "
                                 f"{array[row, a - first]!r}")
            column = "inc_factor_m" if sp.sex() == "M" else "inc_factor_f"
            if list(inc[row]) != [float(v) for v in factors[column]]:
                found.append(f"{case}: the incidence factors' row {row} is {inc[row]}")
    finally:
        sec.close()
        s.close()
    assert not found, found[:20]


# A point holding a band of the stay table narrower than its width, which the padding test
# reads beside the extract: the reshaped table's 0-14 band, four stays of six, which no age
# of a point reads, and the 15-34 band, five, which the point issued at 20 reads.
def test_every_padded_array_holds_its_padding_and_no_reader_reads_it(sec_model, tmp_path):
    """The padding is NaN, or 0 in an int array, and each array's readers refuse a key
    outside it, by name, at both ends, or read inside it alone.

    ``Data`` tables the mortality rates from the table's first age, 20 as shipped, and pads
    nothing below it (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`),
    to the table's last age, and the lapse rates from policy year 0, and pads what no file
    holds with NaN, as its docstring says, so that a read past a check, were one lost,
    would make every number after it NaN rather than another key's value: M's ages past
    its own terminal age, 117 and 118, and year 0.  Inside, nothing is NaN.  The stay
    arrays are as wide as the widest band, so on the reshaped table
    (:func:`_reshaped_los`) a band of fewer stays holds 0 days and NaN probability past its
    own, which the stay sums never read: on the point issued at 20, whose 15-34 band holds
    five stays of six, each sum is ``Medical_JP_S``'s on the same table.

    And on the extract labelled otherwise than by position (:func:`_extract`), where a
    label read as ``idx + 1`` would name another point, each reader refuses a key below its
    table before it reads it, naming the point and the key: an attained age below the
    mortality table's first, and on tables cut above 20, the first band of the incidence
    table and of the stay table; while above each table every read takes its last row, as
    in ``Medical_JP_S``: an age past the sex's terminal age reads the terminal rate, never
    the padding.
    """
    data = sec_model.Data
    mort, last = data.mort_table_array(), data.mort_age_last()
    first = data.mort_age_first()
    assert (first, list(last)) == (20, [116, 118])
    assert mort.shape == (2, int(last.max()) - first + 1) == (2, 99)
    assert np.isnan(mort[0, 117 - first:]).all()
    assert not np.isnan(mort[0, :117 - first]).any() and not np.isnan(mort[1]).any()
    lapse = data.lapse_table_array()
    assert lapse.shape == (data.lapse_last_year() + 1,) and np.isnan(lapse[0])
    assert not np.isnan(lapse[1:]).any()
    extract = _extract()
    folder = _sec_inputs(tmp_path / "extract", extract)
    model = mx.read_model(folder, name=_name("padded"))
    try:
        male = extract.index[extract["policy_id"] == "MED-JP-0001"][0]
        p = _point(model, male)
        assert p.point_id() == male != point_keys(model)[0] + 1
        _refused(lambda: p.mort_rate_at_age(19),
                 f"point_id {male}: mort_table.csv has no rate at attained age 19")
        assert p.mort_rate_at_age(117) == p.mort_rate_at_age(116) == mort[0, 116 - first]
        assert p.mort_rate_at_age(10 ** 6) == mort[0, 116 - first]
    finally:
        model.close()
    young = extract.index[extract["policy_id"] == "MED-JP-0009"][0]
    cuts = ((INC, _dropped(_key_is("age_start", 20)), "inc_band_index",
             f"point_id {young}: incidence_table.csv has no band at attained age 20"),
            (LOS, _dropped(lambda t: t["band_start"] < 35), "los_band_index",
             f"point_id {young}: los_table.csv has no band at attained age 20"))
    for file, edit, cell, message in cuts:
        model = mx.read_model(_sec_inputs(tmp_path / cell, extract, {file: edit}),
                              name=_name("padded_cut"))
        try:
            _refused(lambda: _point(model, young).cells[cell](0), message)
        finally:
            model.close()
    s = mx.read_model(temp_inputs(tmp_path / "reshaped_s", model_path(TWIN),
                                  edits={LOS: _reshaped_los}), name=_name("padded_s"))
    model = mx.read_model(_sec_inputs(tmp_path / "reshaped", _committed(),
                                      {LOS: _reshaped_los}), name=_name("padded_los"))
    try:
        days, probs, held = (model.Data.los_stay_days(), model.Data.los_prob(),
                             model.Data.los_stay_count())
        assert days.shape == probs.shape == (4, 6) and list(held) == [4, 5, 6, 5]
        for b in range(4):
            assert (days[b, held[b]:] == 0).all() and np.isnan(probs[b, held[b]:]).all()
            assert not np.isnan(probs[b, :held[b]]).any()
        p, sp = _row(model, "twin", 9, 0), _point(s, 9)
        assert p.los_band_index(0) == 3 and held[3] < days.shape[1]
        for cell in STAY_SUMS:
            assert p.cells[cell](0) == sp.cells[cell](0), cell
    finally:
        model.close()
        s.close()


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
        message = (f"point_id {p.point_id()}: mort_table.csv's terminal age for sex M, "
                   f"{116 + MOVED_AGES}, is above omega_age_max, 118")
        _refused(p.result_cf, message)
    finally:
        model.close()


# Data's readers and checks, each a DataFrame or a path, which only the label accessors,
# the reports and Data's own cells read.  Every other Data cell is a vector, an int or a
# float in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "mort_table", "lapse_table",
           "incidence_table", "los_table")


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
    each vector is of R5's kind, int64 for ages, months, flags, codes, stay lengths and
    keys, float64 for counts, amounts, rates, factors, shares and probabilities, as the
    table states it: a month held as a float64 reads the same numbers, and compiled reads a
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
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points,
    ``[sex, age]`` the two sexes by the mortality table's ages, its first to its last,
    ``[sex]``, ``[policy year]``, ``[band]`` the incidence table's bands and
    ``[sex, band]`` the two sexes by them, ``[stay band]`` the stay table's bands and
    ``[stay band, stay]`` them by the widest band's stays, and ``scalar`` a number, and
    the vector must have that shape.  The From column must name only columns of the table
    the vector reads, the model point table, the incidence table or the stay table, or
    their values, and only files ``Data`` reads; and where it names one column alone, as
    read or ``0/1``, on a vector by point or by band, the vector must be that column,
    element by element.  And the *Codes* table must list exactly the timings and the
    kinds, each with the value the model's Reference of that name holds and the cell it is
    a code of.  A table the docutils build renders without a fault can still say what the
    model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    inc, los = data.incidence_table().reset_index(), data.los_table().reset_index()
    ages = int(data.mort_age_last().max()) - data.mort_age_first() + 1
    shapes = {"[point]": (len(table),), "[sex, age]": (2, ages),
              "[sex]": (2,), "[policy year]": (data.lapse_last_year() + 1,),
              "[band]": (data.inc_band_count(),), "[sex, band]": (2, data.inc_band_count()),
              "[stay band]": (data.los_band_count(),),
              "[stay band, stay]": (data.los_band_count(), data.los_stay_max()),
              "scalar": ()}
    sources = {"[point]": table, "[band]": inc, "[sex, band]": inc, "[stay band]": los,
               "[stay band, stay]": los}
    files = {data.model_point_file, data.mort_table_file, data.lapse_table_file,
             data.incidence_table_file, data.los_table_file}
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
        if alone and shape in ("[point]", "[band]"):
            cells = pd.to_numeric(source_table[alone.group(1)], errors="coerce")
            if not np.array_equal(value, cells.to_numpy(dtype=dtype)):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
    proj_source = (model_path(SEC) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    codes = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = sec_model.Projection.refs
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
    assert {"point_id", "sex_code", "is_teiki", "is_short_pay", "issue_age",
            "limit_per_hosp", "duration_mth_init", "omega_age", "adv_exhausted_init",
            "lump_exhausted_init"} <= set(names)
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
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References, and holds each size to the comment's
    derivation from them: ``t`` to ``12 * (omega_age_max + 1 - issue_age_min) +
    future_horizon_mth + 2``, the longest cover issued at the horizon, its month after,
    where C4's full sweep evaluates every cell of ``t``, and the month after that, which
    four residuals read there; and ``x`` to ``omega_age_max + 2``, the attained ages of
    cover and the age-basis offset's next.  So ``t`` is 1,310, as JPLIB-SEC-PLAN.md §6.6's
    C list has it, where M9's record carried 1,308, the frame's months to the month after
    it, which the count's look-ahead reads, without the residuals' month after that.  The
    two 2-D caches of ``t`` share one inner width, the kinds' 6, the wider, since gcc
    refuses two widths of one outer size and MSVC, which builds the Windows leg, accepts
    them (UKLIB-SEC-PLAN.md §6.3, *Record -- M8*); and the codes are dense from 0, ints, as
    the caches index them.  No cell takes a band or a stay, so neither has a size.  A
    change to a bound or a size is derived again in the comment and here.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (omega_age_max + 1 - issue_age_min) + future_horizon_mth + 2",
                    "omega_age_max + 2"):
        assert formula in comment, formula
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names in (TIMINGS, KINDS):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    years = proj["omega_age_max"] + 1 - proj["issue_age_min"]
    t = 12 * years + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS), len(KINDS))
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     "x": proj["omega_age_max"] + 2}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).add(size[1])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width, sizes["x"]) == (1310, 6, 120)


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: a cold ``net_cf`` in the last month of
    the longest cover, a female 終身 point issued at 20 and covered to her terminal age,
    needs the limit the comment states in the export, and the reports and checks the
    sample runs in ascending ``t`` less, from a script's top level (measured at M10).  The
    limit is four times the first, rounded up to the thousand.  No build can tell a lower
    limit above the reports' need: a limit of 1,000 builds the same model.  So this holds
    the limit, read from the sample's code, to the value derived from its comment's need,
    and holds the call before the import of the export.  A change to the need is measured
    again and written in the comment.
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
# which Data.point_id refuses when a refusal first names a point, here the 定期 point in its
# last month moved past its cover; a timing and a kind no cell takes, each refused by the
# cell, as Medical_JP_S's are, ValueError and its message.
NOT_HELD_POINT = 14
NOT_HELD = [
    ("a label with a fraction",
     lambda t: _set("duration_mth", [NOT_HELD_POINT], 480)(t).rename(
         index={NOT_HELD_POINT: 14.5}),
     "result_cf", (), "model_point_table_sec.csv: point_id must be a whole number; [14.5] "
     "is not"),
    ("a label of 2**53", lambda t: _set("duration_mth", [NOT_HELD_POINT], 480)(t).rename(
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
    names a point: here the 定期 point in its last covered month, the table's fourteenth
    row, moved past its cover, a refusal of ``proj_len()``'s, which meets the label's own
    first.  A projection that names no point reads no label, and runs.  And a timing or a
    kind no cell takes is refused by the cell, as ``Medical_JP_S``'s are (:data:`NOT_HELD`),
    on point 1: compiled, a code past a cache raises ``IndexError`` instead, which the
    compiled refusal test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[0]).result_cf()) == 924
    finally:
        model.close()


# A power an input the model accepts pushes past the largest float, as (case, the
# References, the S point and the call that meets it): expense inflation of 1e20 a year,
# past it at t = 192, (1e20)^16.  Python's float power raises OverflowError past the
# largest float, where C's pow gives an infinity, so the cell calls Python's own power where
# its is infinite from a finite base, and raises the platform's message in both engines
# (USLIB-SEC-PLAN.md, *Record -- M22*).  No other power of the model can leave the floats:
# each decrement's monthly rate raises a number from 0 to 1 to the power 1/12.
OVERFLOWS = [
    ("expense inflation past the largest float", {"inflation_rate": 1e20}, 1,
     "expense_maint_pp", (192,)),
]

# A power from a base already infinite, which no refusal reads, given as OVERFLOWS gives
# each: expense inflation at infinity, (1 + inf)^16 at t = 192, infinite in Python's power
# as in C's, so no overflow.  The cell calls Python's own power only from a finite base,
# the finite-base half of M22's test, and returns E's values, the infinity Medical_JP_S's
# power gives; without that half it would raise the float Python's power returns, which is
# no exception, a TypeError in both engines.
INFINITE_BASES = [
    ("expense inflation at infinity", {"inflation_rate": math.inf}, 1, "expense_maint_pp",
     (192,)),
]


@pytest.mark.parametrize("case, refs, s_point, cell, args", OVERFLOWS + INFINITE_BASES,
                         ids=[c[0] for c in OVERFLOWS + INFINITE_BASES])
def test_a_power_past_the_largest_float_raises_python_s_overflow(case, refs, s_point, cell,
                                                                 args):
    """Each power an accepted input pushes past the largest float raises what
    ``Medical_JP_S`` raises: Python's ``OverflowError``, on the twin of the S point,
    through the same call (:data:`OVERFLOWS`), and through its report.  The compiled
    refusal test holds the compiled model, whose C power gives an infinity there, to the
    same.

    A power from an infinite base passes no float (:data:`INFINITE_BASES`): there the call
    and the report each return E's values, ``Medical_JP_S``'s on the twin, the infinity its
    power gives and a report whose every column is S's to T1's 1e-9, each infinity and NaN
    in S's place.  The compiled NaN-input test holds the compiled model to E's values from
    an infinite base and from a NaN one (:data:`NAN_INPUTS`).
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
        sec.close()
        s.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (JPLIB-SEC-PLAN.md J2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M9 committed it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of
    the column's own magnitude (``jp_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    Medical_JP_SEC --check`` runs the same comparison from the command line.
    """
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# Medical_JP_SEC's fingerprint, frozen from the model as M9 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Medical_JP_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 924, "months": (0, 230, 461, 692, 923),
        "result_cf": {
            "pols_if": (206.57458469886933, 1.0, (
                1.0, 0.3532226589225701, 0.1391897418787333, 0.006161272437392857, 0.0)),
            "premiums": (433806.6278676257, 2100.0, (
                2100.0, 741.7675837373972, 292.2984579453399, 12.938672118525, 0.0)),
            "claims_hosp": (175600.4690081114, 367.62428259056054, (
                295.2524752475248, 247.7894839260691, 284.8824791421959, 38.92290756240036,
                0.0)),
            "claims_surgery": (71887.21403794468, 165.35135124088632, (
                150.53991336633663, 126.34003292283126, 93.95060482349014,
                12.836278025897991, 0.0)),
            "claims_advanced": (1136.1602158437813, 5.5, (
                5.5, 1.9427246240741356, 0.765543580333033, 0.033886998405660715, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (80545.51767845405, 20250.0, (
                20250.0, 106.68286393595491, 50.78780481588855, 2.715993504802367, 0.0)),
            "claim_expenses": (5565.46173196991, 12.801394934778296, (
                11.654702970297029, 9.781163839186936, 7.273595212141172,
                0.9937763632953283, 0.0)),
            "commissions": (50090.2248347548, 37800.0, (
                37800.0, 22.253027512121914, 8.768953738360198, 0.38816016355575, 0.0)),
            "net_cf": (48981.580360547036, 56412.94709158415, (
                -56412.94709158415, 226.97828697715894, -154.1305233670691,
                -42.95233049983246, 0.0)),
        },
        "result_pols": {
            "pols_if": (206.57458469886933, 1.0, (
                1.0, 0.3532226589225701, 0.1391897418787333, 0.006161272437392857, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.20047948614304012, 0.0005888899800141941, (
                7.920115808890404e-05, 0.0001831885174370574, 0.0004719419984097394,
                0.00013184528272307863, 0.0)),
            "pols_lapse": (0.7995205138569594, 0.00782780032252608, (
                0.00782780032252608, 0.0013520151423159971, 0.0003516563663010893,
                1.5284890950674905e-05, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (206.57458469886933, 1.0, (
                1.0, 0.3532226589225701, 0.1391897418787333, 0.006161272437392857, 0.0)),
            "mort_rate": (141.66264270000002, 1.0, (
                0.0009500000000000001, 0.006205725, 0.0399374, 0.22862123750000002, 1.0)),
            "lapse_rate": (32.52000000000001, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate": (309.9271142100125, 0.6451760563380281, (
                0.04661881188118812, 0.11076485148514852, 0.2090267605633803,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    2: {"rows": 1068, "months": (0, 266, 533, 800, 1067),
        "result_cf": {
            "pols_if": (237.2421351654963, 1.0, (
                1.0, 0.3303386445109699, 0.15326025763275344, 0.019281618625375287, 0.0)),
            "premiums": (403311.62978134374, 1700.0, (
                1700.0, 561.5756956686488, 260.54243797568085, 32.77875166313799, 0.0)),
            "claims_hosp": (158352.92274948713, 456.7721527777778, (
                456.7721527777778, 133.37112057563795, 185.40037272179381,
                97.44696953884572, 0.0)),
            "claims_surgery": (73298.71295093256, 389.0092509920636, (
                389.0092509920636, 68.00172266192064, 61.14267611037881, 32.13676655004487,
                0.0)),
            "claims_advanced": (1304.8317434102296, 5.5, (
                5.5, 1.8168625448103344, 0.842931416980144, 0.10604890243956408, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (92595.47305539649, 20250.0, (
                20250.0, 102.79443747785643, 59.362202541353405, 9.295958301365113, 0.0)),
            "claim_expenses": (5674.739067168973, 30.116845238095244, (
                30.116845238095244, 5.26464949640676, 4.733626537577714, 2.4880077329066994,
                0.0)),
            "commissions": (42113.09635598076, 30600.0, (
                30600.0, 16.847270870059464, 7.816273139270425, 0.9833625498941396, 0.0)),
            "net_cf": (29971.853858967632, 50031.398249007936, (
                -50031.398249007936, 233.47963204195713, -58.75564449167345,
                -109.67836191235813, 0.0)),
        },
        "result_pols": {
            "pols_if": (237.2421351654963, 1.0, (
                1.0, 0.3303386445109699, 0.15326025763275344, 0.019281618625375287, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.12023884960683492, 0.00043936712705452014, (
                2.2919555629163924e-05, 3.823315431796881e-05, 0.0001365022140655334,
                0.00023951016032827332, 0.0)),
            "pols_lapse": (0.8797611503931645, 0.007828240918567682, (
                0.007828240918567682, 0.0008373275999593683, 0.0003881761639196128,
                4.827267066884529e-05, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (237.2421351654963, 1.0, (
                1.0, 0.3303386445109699, 0.15326025763275344, 0.019281618625375287, 0.0)),
            "mort_rate": (106.56725145, 1.0, (
                0.000275, 0.0013879875, 0.010635675, 0.139286625, 1.0)),
            "lapse_rate": (36.84, 0.09, (
                0.09, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate": (269.65604519991234, 0.5161408450704225, (
                0.12046738095238096, 0.06374851485148515, 0.12354478873239438,
                0.5161408450704225, 0.5161408450704225)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    3: {"rows": 744, "months": (0, 185, 371, 557, 743),
        "result_cf": {
            "pols_if": (167.02268249086242, 1.0, (
                1.0, 0.38454159705888974, 0.11087616306760724, 0.0028694645615237454, 0.0)),
            "premiums": (1469799.6059195895, 8800.0, (
                8800.0, 3383.9660541182297, 975.7102349949437, 25.25128814140896, 0.0)),
            "claims_hosp": (613213.2608896275, 1763.0072194719473, (
                1763.0072194719473, 1547.4777199900143, 1310.9413508253551,
                48.24204864313976, 0.0)),
            "claims_surgery": (179733.54898818448, 715.3563325082508, (
                715.3563325082508, 383.52901598729164, 324.90551547478424,
                11.956375982869622, 0.0)),
            "claims_advanced": (918.6247536997435, 5.5, (
                5.5, 2.1149787838238936, 0.6098188968718398, 0.0157820550883806, 0.0)),
            "claims_lump": (231914.25675894774, 923.0404290429043, (
                923.0404290429043, 494.87614966102154, 419.2329231932699,
                15.427581913380159, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (66930.72645280855, 20250.0, (
                20250.0, 111.61021405844254, 37.361079031737205, 1.1337676686291203, 0.0)),
            "claim_expenses": (6957.427702768432, 27.691212871287128, (
                27.691212871287128, 14.846284489830644, 12.576987695798099,
                0.46282745740140474, 0.0)),
            "commissions": (199464.61351272516, 158400.0, (
                158400.0, 101.51898162354689, 29.27130704984831, 0.7575386442422688, 0.0)),
            "net_cf": (170667.14686082766, 173284.59519389438, (
                -173284.59519389438, 727.9927095242582, -1159.1887471727212,
                -52.74463422334175, 0.0)),
        },
        "result_pols": {
            "pols_if": (167.02268249086242, 1.0, (
                1.0, 0.38454159705888974, 0.11087616306760724, 0.0028694645615237454, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.310314373952035, 0.0009593721454494826, (
                0.0003490202460462166, 0.0005557345799998551, 0.0008566583669678026,
                8.262268558618003e-05, 0.0)),
            "pols_lapse": (0.6896856260479641, 0.007825688065289124, (
                0.007825688065289124, 0.0014705287766010055, 0.000278904792886355,
                7.0647796345775606e-06, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (167.02268249086242, 1.0, (
                1.0, 0.38454159705888974, 0.11087616306760724, 0.0028694645615237454, 0.0)),
            "mort_rate": (141.28927994999998, 1.0, (
                0.0041802125, 0.0172050625, 0.088875, 0.2957326625, 1.0)),
            "lapse_rate": (27.120000000000005, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate": (298.90122312090364, 0.6451760563380281, (
                0.11076485148514852, 0.15443098591549298, 0.45373098591549293,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    4: {"rows": 864, "months": (0, 215, 431, 647, 863),
        "result_cf": {
            "pols_if": (194.80131793261268, 1.0, (
                1.0, 0.3662971502952143, 0.13435710692601016, 0.004931515337132499, 0.0)),
            "premiums": (551144.0279070716, 3950.0, (
                3950.0, 1446.8737436660965, 0.0, 0.0, 0.0)),
            "claims_hosp": (219643.19254326168, 496.57691533281536, (
                399.8285891089109, 385.94399057865365, 460.46810915073644,
                35.926646341751095, 0.0)),
            "claims_surgery": (78357.61938782615, 209.37772154176326, (
                185.54919554455446, 179.10574413081235, 131.68368435122537,
                10.274225429836568, 0.0)),
            "claims_advanced": (1071.4072486293696, 5.5, (
                5.5, 2.014634326623679, 0.7389640880930559, 0.027123334354228746, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (6982.082429835777, 41.33784828697267, (
                0.0, 0.0, 16.956595574030512, 0.6106921062903591, 0.0)),
            "expenses": (76312.95707686218, 20250.0, (
                20250.0, 108.45183457347513, 47.58266199094345, 2.0890710334007774, 0.0)),
            "claim_expenses": (6066.396339702669, 16.20988811936232, (
                14.36509900990099, 13.866251158514507, 10.194865885256156,
                0.7954239042454117, 0.0)),
            "commissions": (86272.93278795778, 71100.0, (
                71100.0, 43.40621230998289, 0.0, 0.0, 0.0)),
            "net_cf": (76437.44009299613, 88005.24288366336, (
                -88005.24288366336, 714.0850765880343, -667.6248810402851,
                -49.72318214987844, 0.0)),
        },
        "result_pols": {
            "pols_if": (194.80131793261268, 1.0, (
                1.0, 0.3662971502952143, 0.13435710692601016, 0.004931515337132499, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.2322725915417702, 0.0006897871070514817, (
                0.00012982077879009069, 0.0002495744940383502, 0.0005798256424972045,
                0.0001135240532012404, 0.0)),
            "pols_lapse": (0.7677274084582297, 0.007827404050857655, (
                0.007827404050857655, 0.001401831542301274, 0.00033913191148061023,
                1.2213842125807181e-05, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (194.80131793261268, 1.0, (
                1.0, 0.3662971502952143, 0.13435710692601016, 0.004931515337132499, 0.0)),
            "mort_rate": (141.59251335, 1.0, (
                0.0015567375, 0.0081455625, 0.050575, 0.24381603750000003, 1.0)),
            "lapse_rate": (30.72000000000001, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate": (307.1299854971412, 0.6451760563380281, (
                0.05746039603960396, 0.15142079207920792, 0.3035154929577465,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 948, "months": (0, 236, 473, 710, 947),
        "result_cf": {
            "pols_if": (221.34922593507937, 1.0, (
                1.0, 0.35474070664061524, 0.16615341156437624, 0.016075002047472507, 0.0)),
            "premiums": (520170.6809474364, 2350.0, (
                2350.0, 833.6406606054459, 390.46051717628416, 37.77625481156039, 0.0)),
            "claims_hosp": (285568.4052703978, 668.8289058345125, (
                377.9231683168318, 318.5336456741988, 435.28905084405756,
                129.98578721356262, 0.0)),
            "claims_surgery": (46584.40656611019, 95.38212701683345, (
                84.1292618370748, 70.90859393509471, 56.80802566454511, 16.963982718461644,
                0.0)),
            "claims_advanced": (1217.4207426429364, 5.5, (
                5.5, 1.9510738865233839, 0.9138437636040693, 0.08841251126109878, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (86056.85092390304, 20250.0, (
                20250.0, 107.1413556947976, 61.23262096291029, 7.228565135904532, 0.0)),
            "claim_expenses": (5438.292876785694, 10.672801688848605, (
                9.323762376237624, 7.858560337356877, 6.946101875171132, 2.0742412853228074,
                0.0)),
            "commissions": (57094.80837727408, 42300.0, (
                42300.0, 25.009219818163377, 11.713815515288525, 1.1332876443468116, 0.0)),
            "net_cf": (38210.49619032271, 60676.876192530144, (
                -60676.876192530144, 302.2382112593111, -182.44294144929253,
                -119.69802169729911, 0.0)),
        },
        "result_pols": {
            "pols_if": (221.34922593507937, 1.0, (
                1.0, 0.35474070664061524, 0.16615341156437624, 0.016075002047472507, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.16140449686511477, 0.0005980745205256937, (
                4.480270507123407e-05, 7.143849119713187e-05, 0.0002899393932998311,
                0.0002460013231843277, 0.0)),
            "pols_lapse": (0.8385955031348855, 0.007828069608075434, (
                0.007828069608075434, 0.0013582566858653833, 0.0004204719652134273,
                4.012728634452667e-05, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (221.34922593507937, 1.0, (
                1.0, 0.35474070664061524, 0.16615341156437624, 0.016075002047472507, 0.0)),
            "mort_rate": (106.52180505000001, 1.0, (
                0.0005375, 0.0024139125, 0.0207403125, 0.168945425, 1.0)),
            "lapse_rate": (33.24000000000001, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate": (260.3290716497002, 0.5161408450704225, (
                0.037295049504950495, 0.08861188118811882, 0.16722140845070424,
                0.5161408450704225, 0.5161408450704225)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    6: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (199.65866736992118, 1.0, (
                1.0, 0.5640023263645773, 0.3470655259839569, 0.2391590396312369,
                0.14869813029493373)),
            "premiums": (259556.26758089758, 1300.0, (
                1300.0, 733.2030242739504, 451.185183779144, 310.906751520608,
                193.30756938341383)),
            "claims_hosp": (106394.31736919389, 289.96744115780933, (
                276.9422442244225, 166.52308290450372, 175.15555204787873,
                229.35312435447565, 224.85190555544614)),
            "claims_surgery": (22063.638830524847, 63.872116452766164, (
                63.76959570957096, 38.34413093195809, 40.331870537340485,
                52.811574686885834, 33.4885816784707)),
            "claims_advanced": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (77569.58100511073, 20250.0, (
                20250.0, 154.21025952616412, 104.8232420829026, 79.78966637599558,
                54.79981521002546)),
            "claim_expenses": (3782.338085232831, 10.949505677617058, (
                10.931930693069306, 6.573279588335673, 6.91403494925837, 9.053412803466143,
                5.740899716309262)),
            "commissions": (30738.462677734373, 23400.0, (
                23400.0, 21.996090728218512, 13.53555551337432, 9.32720254561824,
                5.799227081502415)),
            "net_cf": (19007.92961310091, 42701.643770627066, (
                -42701.643770627066, 345.5561805947703, 110.42492864838947,
                -69.42822924583345, -131.37285985834012)),
        },
        "result_pols": {
            "pols_if": (199.65866736992118, 1.0, (
                1.0, 0.5640023263645773, 0.3470655259839569, 0.2391590396312369,
                0.14869813029493373)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06859089493943435, 0.0003355687919255803, (
                5.8165479118965635e-05, 6.632784570388265e-05, 0.00010972011678498472,
                0.0001939068038375515, 0.0003187169885231202)),
            "pols_lapse": (0.7834058407801789, 0.007827964998663246, (
                0.007827964998663246, 0.0021596735583691348, 0.0013287168789046697,
                0.0006057882287293988, 0.0003761490260243172)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.1480032642803863, 0.1480032642803863, (
                0.0, 0.0, 0.0, 0.0, 0.1480032642803863)),
            "pols_payer": (199.65866736992118, 1.0, (
                1.0, 0.5640023263645773, 0.3470655259839569, 0.2391590396312369,
                0.14869813029493373)),
            "mort_rate": (3.2663286, 0.0254195375, (
                0.0006977624999999999, 0.0014103124999999999, 0.00378705, 0.0096861625,
                0.0254195375)),
            "lapse_rate": (19.200000000000006, 0.09, (
                0.09, 0.045, 0.045, 0.03, 0.03)),
            "inc_rate": (45.53734095663087, 0.15443098591549298, (
                0.043727722772277225, 0.04661881188118812, 0.07968564356435644,
                0.15142079207920792, 0.15443098591549298)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    7: {"rows": 564, "months": (0, 140, 281, 422, 563),
        "result_cf": {
            "pols_if": (115.51348819466635, 1.0, (
                1.0, 0.35901523213506625, 0.053835206140637484, 0.0010110396650969, 0.0)),
            "premiums": (2371086.7691891706, 22000.0, (
                22000.0, 7193.40028403727, 775.1686226658682, 6.714338963260486, 0.0)),
            "claims_hosp": (1108699.5216687405, 6036.321161971832, (
                6036.321161971832, 4259.235306223334, 1357.6334073826117, 25.49672089930675,
                0.0)),
            "claims_surgery": (274781.6211363204, 1496.0501760563384, (
                1496.0501760563384, 1055.6147624953899, 336.47773927775, 6.319142531807717,
                0.0)),
            "claims_advanced": (635.3241850706648, 5.5, (
                5.5, 1.9745837767428644, 0.29609363377350617, 0.00556071815803295, 0.0)),
            "claims_lump": (236371.2869989853, 1286.9248826291082, (
                1286.9248826291082, 908.0557096734535, 289.4432165830107, 5.435821532737822,
                0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (51106.54730778641, 20250.0, (
                20250.0, 100.13548261594853, 16.919907561293442, 0.3580603940082997, 0.0)),
            "claim_expenses": (7091.138609969558, 38.607746478873246, (
                38.607746478873246, 27.241671290203602, 8.683296497490321,
                0.16307464598213461, 0.0)),
            "commissions": (459618.3935542301, 396000.0, (
                396000.0, 215.80200852111807, 23.255058679976045, 0.20143016889781457,
                0.0)),
            "net_cf": (232782.9357280677, 403113.40396713617, (
                -403113.40396713617, 625.3407594410788, -1257.5400969500374,
                -31.265471927638085, 0.0)),
        },
        "result_pols": {
            "pols_if": (115.51348819466635, 1.0, (
                1.0, 0.35901523213506625, 0.053835206140637484, 0.0010110396650969, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4749922355592791, 0.0018957955637845675, (
                0.0014451871637563007, 0.0017393036763683094, 0.0008654692378659156,
                3.981732571414894e-05, 0.0)),
            "pols_lapse": (0.5250077644407208, 0.007817106809891766, (
                0.007817106809891766, 0.0013682392643146885, 0.00013428085811066512,
                2.4620958451794682e-06, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (107.77667132678047, 1.0, (
                1.0, 0.32697274018351224, 0.0352349373939031, 0.00030519722560274937, 0.0)),
            "mort_rate": (139.71060765, 1.0, (
                0.0172050625, 0.0566115, 0.1767396, 0.38254455, 1.0)),
            "lapse_rate": (21.72, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate": (276.2792957746479, 0.6451760563380281, (
                0.15443098591549298, 0.3035154929577465, 0.6451760563380281,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (225.4712362814103, 0.9451728191594506, (
                0.0, 0.08925106536844434, 0.34550380838411954, 0.6981352600310704,
                0.9451728191594506)),
        },
    },
    8: {"rows": 468, "months": (0, 116, 233, 350, 467),
        "result_cf": {
            "pols_if": (98.3130014887222, 1.0, (
                1.0, 0.3612939398789032, 0.06275377588117464, 0.00339558357232905, 0.0)),
            "premiums": (442408.50669924985, 4500.0, (
                4500.0, 1625.8227294550643, 282.3919914652859, 15.280126075480725, 0.0)),
            "claims_hosp": (201995.076395371, 1461.1235830985916, (
                1461.1235830985916, 789.16025020108, 194.90554275902295, 10.546266736229217,
                0.0)),
            "claims_surgery": (65037.88292746677, 470.44901408450704, (
                470.44901408450704, 254.09189609714872, 62.75521214717191,
                3.3956612881502464, 0.0)),
            "claims_advanced": (540.7215081879721, 5.5, (
                5.5, 1.9871166693339675, 0.3451457673464605, 0.018675709647809773, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (46159.30884817225, 20250.0, (
                20250.0, 98.78546528891633, 18.953349579043625, 1.1328548601202832, 0.0)),
            "claim_expenses": (8391.98489386668, 60.7030985915493, (
                60.7030985915493, 32.78605110930951, 8.097446728667343, 0.43814984363228987,
                0.0)),
            "commissions": (92736.88908433943, 81000.0, (
                81000.0, 48.77468188365193, 8.471759743958577, 0.45840378226442174, 0.0)),
            "net_cf": (27546.64304184573, 98747.77569577465, (
                -98747.77569577465, 400.2372682056238, -11.136465259924952,
                -0.7098861445635435, 0.0)),
        },
        "result_pols": {
            "pols_if": (98.3130014887222, 1.0, (
                1.0, 0.3612939398789032, 0.06275377588117464, 0.00339558357232905, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.5381165841714902, 0.0028535088362497117, (
                0.001999978523441026, 0.0025883557694051833, 0.0009603427642492258,
                0.00010800582605673265, 0.0)),
            "pols_lapse": (0.46188341582850956, 0.007812763669925777, (
                0.007812763669925777, 0.0013737143350934919, 0.00023664678958956216,
                8.334169408567981e-06, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (98.3130014887222, 1.0, (
                1.0, 0.3612939398789032, 0.06275377588117464, 0.00339558357232905, 0.0)),
            "mort_rate": (104.27291820000002, 1.0, (
                0.0237375, 0.0826617, 0.168945425, 0.32151648749999995, 1.0)),
            "lapse_rate": (18.840000000000003, 0.09, (
                0.09, 0.045, 0.045, 0.03, 0.03)),
            "inc_rate": (215.96484507042254, 0.5161408450704225, (
                0.2428123943661972, 0.36298478873239437, 0.5161408450704225,
                0.5161408450704225, 0.5161408450704225)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    9: {"rows": 1164, "months": (0, 290, 581, 872, 1163),
        "result_cf": {
            "pols_if": (240.2646647454334, 1.0, (
                1.0, 0.31002131058188287, 0.1294561608162585, 0.011607074189177334, 0.0)),
            "premiums": (264291.13121997676, 1100.0, (
                1100.0, 341.02344164007116, 142.40177689788433, 12.767781608095067, 0.0)),
            "claims_hosp": (74391.9170371372, 118.48682854610803, (
                108.34416666666667, 54.92073559726954, 87.3470573993963, 43.995562312103544,
                0.0)),
            "claims_surgery": (37927.533528140084, 92.27113095238096, (
                92.27113095238096, 28.002348742028875, 28.80594446150304,
                14.509174805055423, 0.0)),
            "claims_advanced": (1321.4556560998838, 5.5, (
                5.5, 1.7051172082003558, 0.7120088844894217, 0.06383890804047533, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (94046.08152171908, 20250.0, (
                20250.0, 98.41119995727266, 52.178149596156715, 5.94020839704003, 0.0)),
            "claim_expenses": (4893.87529395356, 11.905952380952382, (
                11.905952380952382, 3.613206289294048, 3.7168960595487794,
                1.8721515877490866, 0.0)),
            "commissions": (27349.44248775223, 19800.0, (
                19800.0, 10.230703249202135, 4.27205330693653, 0.383033448242852, 0.0)),
            "net_cf": (24360.825695174713, 39168.02125, (
                -39168.02125, 144.14013059680357, -34.630332810146456, -53.99618785013635,
                0.0)),
        },
        "result_pols": {
            "pols_if": (240.2646647454334, 1.0, (
                1.0, 0.31002131058188287, 0.1294561608162585, 0.011607074189177334, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.11279529290656432, 0.00031633613174647616, (
                4.653586721414804e-05, 3.645915041828822e-05, 0.0001537006681383433,
                0.00017394281170642398, 0.0)),
            "pols_lapse": (0.8872047070934359, 0.007828056040153656, (
                0.007828056040153656, 0.0007858266679317059, 0.0003277880223641655,
                2.898354385027037e-05, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (240.2646647454334, 1.0, (
                1.0, 0.31002131058188287, 0.1294561608162585, 0.011607074189177334, 0.0)),
            "mort_rate": (141.80959454999999, 1.0, (
                0.0005582875, 0.0014103124999999999, 0.0141546875, 0.16572505, 1.0)),
            "lapse_rate": (39.72, 0.09, (
                0.09, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate": (324.18906329063486, 0.6451760563380281, (
                0.04762380952380953, 0.04661881188118812, 0.11484647887323943,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 864, "months": (0, 215, 431, 647, 863),
        "result_cf": {
            "pols_if": (156.64821734855397, 0.710015826111163, (
                0.710015826111163, 0.3027275015398935, 0.114704309784262,
                0.004210168526833453, 0.0)),
            "premiums": (328961.25643196335, 1491.0332348334423, (
                1491.0332348334423, 635.7277532337763, 240.87905054695022,
                8.841353906350252, 0.0)),
            "claims_hosp": (160859.58546781357, 367.62428259056054, (
                258.38600689731544, 290.3151744264253, 340.8923231337025,
                26.597103448554574, 0.0)),
            "claims_surgery": (64371.3030223323, 165.35135124088632, (
                131.74286535882854, 148.02253959242077, 112.42193635260404,
                8.771385179842465, 0.0)),
            "claims_advanced": (861.5651954170468, 3.9050870436113962, (
                3.9050870436113962, 1.665001258469414, 0.630873703813441,
                0.02315592689758399, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (45507.50853423539, 177.50395652779073, (
                177.50395652779073, 89.63038039303825, 40.62261034226248,
                1.7834966564775137, 0.0)),
            "claim_expenses": (4983.584750116049, 12.801394934778296, (
                10.1994476406835, 11.459809516832577, 8.703633782137086, 0.6790749816652231,
                0.0)),
            "commissions": (9868.8376929589, 44.730997045003264, (
                44.730997045003264, 19.071832597013287, 7.2263715164085065,
                0.2652406171905075, 0.0)),
            "net_cf": (42508.871769090074, 864.5648743202094, (
                864.5648743202094, 75.56301544957671, -269.61869828397784,
                -29.278102904277613, 0.0)),
        },
        "result_pols": {
            "pols_if": (156.64821734855397, 0.710015826111163, (
                0.710015826111163, 0.3027275015398935, 0.114704309784262,
                0.004210168526833453, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.19567797192257907, 0.0005888899800141941, (
                9.217480749904078e-05, 0.00020626167298168, 0.0004950128924291592,
                9.691856623208698e-05, 0.0)),
            "pols_lapse": (0.5143378541885834, 0.002718754153322739, (
                0.002718754153322739, 0.000766906049780771, 0.0002895261197729036,
                1.0427288610986305e-05, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (156.64821734855397, 0.710015826111163, (
                0.710015826111163, 0.3027275015398935, 0.114704309784262,
                0.004210168526833453, 0.0)),
            "mort_rate": (141.59251335, 1.0, (
                0.0015567375, 0.0081455625, 0.050575, 0.24381603750000003, 1.0)),
            "lapse_rate": (28.620000000000005, 0.045, (
                0.045, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate": (307.1299854971412, 0.6451760563380281, (
                0.05746039603960396, 0.15142079207920792, 0.3035154929577465,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    11: {"rows": 624, "months": (0, 155, 311, 467, 623),
        "result_cf": {
            "pols_if": (80.80885665302395, 0.5305563692921089, (
                0.5305563692921089, 0.23488606276109186, 0.050259490139383724,
                0.0010189031351760637, 0.0)),
            "premiums": (711117.9385466108, 4668.896049770558, (
                4668.896049770558, 2066.9973522976084, 442.28351322657676,
                8.966347589549361, 0.0)),
            "claims_hosp": (437464.0380534732, 1593.8488915287255, (
                1587.8001999145122, 1279.3983120580765, 844.9732401629761,
                17.130016264675344, 0.0)),
            "claims_surgery": (108421.69155466638, 395.02171120395343, (
                393.5225951179236, 317.0878451694945, 209.4193351858991, 4.2455268964257735,
                0.0)),
            "claims_advanced": (444.44871159163176, 2.918060031106599, (
                2.918060031106599, 1.2918733451860052, 0.27642719576661046,
                0.005603967243468351, 0.0)),
            "claims_lump": (139898.95684473083, 509.70543381155284, (
                507.77109047474005, 409.14560667031554, 270.21849701406336,
                5.4780992211945465, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (22173.020709507688, 132.63909232302723, (
                132.63909232302723, 66.16887368708677, 16.113594551999718,
                0.37177921919492657, 0.0)),
            "claim_expenses": (4196.968705341924, 15.291163014346582, (
                15.2331327142422, 12.274368200109466, 8.106554910421899,
                0.16434297663583639, 0.0)),
            "commissions": (21333.538156398317, 140.06688149311674, (
                140.06688149311674, 62.00992056892825, 13.268505396797302,
                0.26899042768648085, 0.0)),
            "net_cf": (-22814.72418909928, 1888.9449977018899, (
                1888.9449977018899, -80.37944740158869, -920.0926411913474,
                -18.698011383507016, 0.0)),
        },
        "result_pols": {
            "pols_if": (80.80885665302395, 0.5305563692921089, (
                0.5305563692921089, 0.23488606276109186, 0.050259490139383724,
                0.0010189031351760637, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.26437787074924596, 0.0009593721454494826, (
                0.00046927632838970407, 0.0007062312478298637, 0.0006552939851280571,
                3.4224482248897076e-05, 0.0)),
            "pols_lapse": (0.26617849854286246, 0.002030044333600371, (
                0.002030044333600371, 0.0005936572572662039, 0.000125749048701329,
                2.496208254177591e-06, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (80.80885665302395, 0.5305563692921089, (
                0.5305563692921089, 0.23488606276109186, 0.050259490139383724,
                0.0010189031351760637, 0.0)),
            "mort_rate": (140.4882867, 1.0, (
                0.010562499999999999, 0.03548965, 0.1457125, 0.3363494, 1.0)),
            "lapse_rate": (20.520000000000003, 0.045, (
                0.045, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate": (283.17008450704225, 0.6451760563380281, (
                0.11484647887323943, 0.2090267605633803, 0.6451760563380281,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    12: {"rows": 504, "months": (0, 125, 251, 377, 503),
        "result_cf": {
            "pols_if": (67.6609623617941, 0.6418921426147196, (
                0.6418921426147196, 0.22831508365627282, 0.029422721104041,
                0.0005234568839463504, 0.0)),
            "premiums": (1329823.6330694675, 13753.742703106498, (
                13753.742703106498, 4276.240708100984, 376.04973984725547,
                3.0748960248817534, 0.0)),
            "claims_hosp": (819846.3073299701, 5244.472878452005, (
                5244.472878452005, 4049.215934713407, 741.9915696541709, 13.200702735556625,
                0.0)),
            "claims_surgery": (203191.84143931142, 1299.7974035178459, (
                1299.7974035178459, 1003.5632713152833, 183.89621569618882,
                3.2716804029601483, 0.0)),
            "claims_advanced": (372.1352929898675, 3.5304067843809577, (
                3.5304067843809577, 1.2557329601095004, 0.1618249660722255,
                0.0028790128617049273, 0.0)),
            "claims_lump": (174788.68080800978, 1118.1052933486847, (
                1118.1052933486847, 863.2802333894908, 158.1902930719904, 2.81434873372916,
                0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (18004.520501773473, 160.47303565367991, (
                160.47303565367991, 63.05047324295726, 8.975327809829421,
                0.1781490502957844, 0.0)),
            "claim_expenses": (5243.660424240295, 33.54315880046054, (
                33.54315880046054, 25.898407001684728, 4.745708792159711,
                0.08443046201187479, 0.0)),
            "commissions": (39894.70899208402, 412.61228109319495, (
                412.61228109319495, 128.28722124302953, 11.281492195417664,
                0.0922468807464526, 0.0)),
            "net_cf": (68481.77828108854, 5481.208245456247, (
                5481.208245456247, -1858.310565764978, -733.1926923385736,
                -16.569541253279993, 0.0)),
        },
        "result_pols": {
            "pols_if": (67.6609623617941, 0.6418921426147196, (
                0.6418921426147196, 0.22831508365627282, 0.029422721104041,
                0.0005234568839463504, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.39140750384380874, 0.0018957955637845675, (
                0.001518693019971141, 0.0017640223228128774, 0.0005451194098587193,
                2.2373977029360252e-05, 0.0)),
            "pols_lapse": (0.25048463877091093, 0.0024524017090657908, (
                0.0024524017090657908, 0.0008676096898715056, 7.320612414576478e-05,
                1.270269528597174e-06, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (60.44652877588488, 0.6251701228684772, (
                0.6251701228684772, 0.19437457764095384, 0.017093169993057065,
                0.0001397680011309888, 0.0)),
            "mort_rate": (138.44386064999998, 1.0, (
                0.028024999999999998, 0.088875, 0.2010135, 0.40796951249999996, 1.0)),
            "lapse_rate": (17.820000000000004, 0.045, (
                0.045, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate": (267.0134366197183, 0.6451760563380281, (
                0.2090267605633803, 0.45373098591549293, 0.6451760563380281,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (224.76008856118, 0.9451728191594506, (
                0.026051136376472953, 0.14865643334549125, 0.41904863480796684,
                0.7329904230559059, 0.9451728191594506)),
        },
    },
    13: {"rows": 624, "months": (0, 155, 311, 467, 623),
        "result_cf": {
            "pols_if": (55.27118428525272, 0.32641933330940553, (
                0.32641933330940553, 0.16888272031577095, 0.03613649663435379,
                0.0007325897977259864, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_hosp": (132360.46783560864, 496.57691533281536, (
                423.3032541285555, 398.6072146867384, 263.25846030263006, 5.336999436724927,
                0.0)),
            "claims_surgery": (37852.163310921285, 142.0100034623365, (
                121.0553586530002, 113.99283814842148, 75.28609104595509,
                1.5262636765541764, 0.0)),
            "claims_advanced": (303.99151356888996, 1.7953063332017305, (
                1.7953063332017305, 0.9288549617367402, 0.19875073148894584,
                0.004029243887492925, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (6982.082429835777, 41.33784828697267, (
                41.33784828697267, 21.341933055494067, 4.520668696167244,
                0.08973849607862405, 0.0)),
            "expenses": (15216.227251884815, 81.60483332735139, (
                81.60483332735139, 47.575319102146906, 11.585649867931972,
                0.2673086906751671, 0.0)),
            "claim_expenses": (2930.4900627810034, 10.994322848697019, (
                9.372027766683885, 8.825251985684243, 5.8286005971062, 0.11816234915258139,
                0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-195645.42240460042, 710.7185335740179, (
                -678.4686284957654, -591.2714119402218, -360.6782212412795,
                -7.342501893072968, 0.0)),
        },
        "result_pols": {
            "pols_if": (55.27118428525272, 0.32641933330940553, (
                0.32641933330940553, 0.16888272031577095, 0.03613649663435379,
                0.0007325897977259864, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.1867776847126904, 0.0006897871070514817, (
                0.0002887174202719182, 0.0005077791883583207, 0.00047115537428694417,
                2.460735045600155e-05, 0.0)),
            "pols_lapse": (0.1396416485967155, 0.0008267569657394535, (
                0.0008267569657394535, 0.0004268386611098813, 9.041337392334489e-05,
                1.794769921572481e-06, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (55.27118428525272, 0.32641933330940553, (
                0.32641933330940553, 0.16888272031577095, 0.03613649663435379,
                0.0007325897977259864, 0.0)),
            "mort_rate": (140.4882867, 1.0, (
                0.010562499999999999, 0.03548965, 0.1457125, 0.3363494, 1.0)),
            "lapse_rate": (18.720000000000002, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate": (283.17008450704225, 0.6451760563380281, (
                0.11484647887323943, 0.2090267605633803, 0.6451760563380281,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    14: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.14869813029493373, 0.14869813029493373, (
                0.14869813029493373,)),
            "premiums": (193.30756938341383, 193.30756938341383, (
                193.30756938341383,)),
            "claims_hosp": (224.85190555544614, 224.85190555544614, (
                224.85190555544614,)),
            "claims_surgery": (33.4885816784707, 33.4885816784707, (
                33.4885816784707,)),
            "claims_advanced": (0.0, 0.0, (
                0.0,)),
            "claims_lump": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "expenses": (37.17453257373343, 37.17453257373343, (
                37.17453257373343,)),
            "claim_expenses": (5.740899716309262, 5.740899716309262, (
                5.740899716309262,)),
            "commissions": (5.799227081502415, 5.799227081502415, (
                5.799227081502415,)),
            "net_cf": (-113.7475772220481, 113.7475772220481, (
                -113.7475772220481,)),
        },
        "result_pols": {
            "pols_if": (0.14869813029493373, 0.14869813029493373, (
                0.14869813029493373,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_death": (0.0003187169885231202, 0.0003187169885231202, (
                0.0003187169885231202,)),
            "pols_lapse": (0.0003761490260243172, 0.0003761490260243172, (
                0.0003761490260243172,)),
            "pols_term": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.1480032642803863, 0.1480032642803863, (
                0.1480032642803863,)),
            "pols_payer": (0.14869813029493373, 0.14869813029493373, (
                0.14869813029493373,)),
            "mort_rate": (0.0254195375, 0.0254195375, (
                0.0254195375,)),
            "lapse_rate": (0.03, 0.03, (
                0.03,)),
            "inc_rate": (0.15443098591549298, 0.15443098591549298, (
                0.15443098591549298,)),
            "waived": (0.0, 0.0, (
                0.0,)),
        },
    },
    15: {"rows": 984, "months": (0, 245, 491, 737, 983),
        "result_cf": {
            "pols_if": (121.82135324059279, 0.4469333141829392, (
                0.4469333141829392, 0.21395152869239853, 0.08806566896170889,
                0.004705428260145958, 0.0)),
            "premiums": (134003.48856465207, 491.6266456012331, (
                491.6266456012331, 235.34668156163838, 96.87223585787979, 5.175971086160554,
                0.0)),
            "claims_hosp": (57758.999856487906, 118.48682854610803, (
                74.26482902908924, 90.05357534240926, 108.14747881198907,
                17.835499183542062, 0.0)),
            "claims_surgery": (23762.137028136567, 53.29342519565445, (
                37.865291116805366, 45.915474269978404, 35.66565790608151,
                5.881919943508551, 0.0)),
            "claims_advanced": (670.0174428232604, 2.4581332280061656, (
                2.4581332280061656, 1.176733407808192, 0.4843611792893989,
                0.02587985543080277, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (36665.052322786454, 111.73332854573479, (
                111.73332854573479, 65.2653810855266, 32.77944517281856, 2.1584548363481777,
                0.0)),
            "claim_expenses": (3066.082197178912, 6.876570992987672, (
                4.885844015071661, 5.924577325158503, 4.602020374978259, 0.7589574120656195,
                0.0)),
            "commissions": (4020.1046569395626, 14.748799368036993, (
                14.748799368036993, 7.060400446849151, 2.9061670757363935,
                0.1552791325848166, 0.0)),
            "net_cf": (8061.095060299416, 245.67042029848898, (
                245.67042029848898, 19.950539683908275, -87.7128946630134,
                -21.640019277319475, 0.0)),
        },
        "result_pols": {
            "pols_if": (121.82135324059279, 0.4469333141829392, (
                0.4469333141829392, 0.21395152869239853, 0.08806566896170889,
                0.004705428260145958, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.10737055188860228, 0.00031633613174647616, (
                2.5996090353677858e-05, 7.467341518618511e-05, 0.00020836010892177805,
                9.366323441203347e-05, 0.0)),
            "pols_lapse": (0.33956276229433713, 0.0017114954896675554, (
                0.0017114954896675554, 0.0005421882255022471, 0.00022272254902267974,
                1.1691048535827303e-05, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (121.82135324059279, 0.4469333141829392, (
                0.4469333141829392, 0.21395152869239853, 0.08806566896170889,
                0.004705428260145958, 0.0)),
            "mort_rate": (141.71018924999998, 1.0, (
                0.0006977624999999999, 0.0041802125, 0.028024999999999998, 0.2143734, 1.0)),
            "lapse_rate": (30.42000000000001, 0.045, (
                0.045, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate": (312.55077757634916, 0.6451760563380281, (
                0.043727722772277225, 0.11076485148514852, 0.2090267605633803,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    16: {"rows": 12, "months": (0, 2, 5, 8, 11),
        "result_cf": {
            "pols_if": (3.846526762475384e-08, 3.846526762475384e-08, (
                3.846526762475384e-08, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (8.077706201198308e-05, 8.077706201198308e-05, (
                8.077706201198308e-05, 0.0, 0.0, 0.0, 0.0)),
            "claims_hosp": (0.0002429985155395623, 0.0002429985155395623, (
                0.0002429985155395623, 0.0, 0.0, 0.0, 0.0)),
            "claims_surgery": (8.013780831623865e-05, 8.013780831623865e-05, (
                8.013780831623865e-05, 0.0, 0.0, 0.0, 0.0)),
            "claims_advanced": (2.1155897193614613e-07, 2.1155897193614613e-07, (
                2.1155897193614613e-07, 0.0, 0.0, 0.0, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (9.616316906188461e-06, 9.616316906188461e-06, (
                9.616316906188461e-06, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (6.204217418031378e-06, 6.204217418031378e-06, (
                6.204217418031378e-06, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (2.423311860359492e-06, 2.423311860359492e-06, (
                2.423311860359492e-06, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-0.00026081466700033333, 0.00026081466700033333, (
                -0.00026081466700033333, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (3.846526762475384e-08, 3.846526762475384e-08, (
                3.846526762475384e-08, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (3.846526762475384e-08, 3.846526762475384e-08, (
                3.846526762475384e-08, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (3.846526762475384e-08, 3.846526762475384e-08, (
                3.846526762475384e-08, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (12.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "lapse_rate": (0.3600000000000001, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate": (7.742112676056336, 0.6451760563380281, (
                0.6451760563380281, 0.6451760563380281, 0.6451760563380281,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    17: {"rows": 577, "months": (0, 144, 288, 432, 576),
        "result_cf": {
            "pols_if": (115.51348819466632, 1.0, (
                0.0, 0.3880266662256797, 0.06017705114430893, 0.0011456521749719964, 0.0)),
            "premiums": (2371086.769189171, 22000.0, (
                0.0, 7856.712373448861, 885.6722331727742, 7.789249757864808, 0.0)),
            "claims_hosp": (1108699.5216687405, 6036.321161971832, (
                0.0, 4603.417149506308, 1517.5640783813371, 28.891422128473227, 0.0)),
            "claims_surgery": (274781.6211363204, 1496.0501760563384, (
                0.0, 1140.9172660273068, 376.11517772482773, 7.160489974277823, 0.0)),
            "claims_advanced": (635.3241850706647, 5.5, (
                0.0, 2.1341466642412383, 0.3309737812936991, 0.00630108696234598, 0.0)),
            "claims_lump": (236371.28699898528, 1286.9248826291082, (
                0.0, 981.4342073353179, 323.5399378278088, 6.159561268195977, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (51442.53902860655, 20252.5, (
                0.0, 109.30953996543982, 19.102221721101536, 0.4097908422009331, 0.0)),
            "claim_expenses": (7091.138609969558, 38.607746478873246, (
                0.0, 29.443026220059533, 9.706198134834263, 0.18478683804587928, 0.0)),
            "commissions": (459618.3935542301, 396000.0, (
                0.0, 235.70137120346584, 26.570166995183225, 0.23367749273594424, 0.0)),
            "net_cf": (232446.9440072475, 403115.90396713617, (
                0.0, 754.355666526722, -1387.2565213936123, -35.25677987302732, 0.0)),
        },
        "result_pols": {
            "pols_if": (115.51348819466632, 1.0, (
                0.0, 0.3880266662256797, 0.06017705114430893, 0.0011456521749719964, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4749922355592791, 0.0018957955637845675, (
                0.0, 0.0016745508756321526, 0.0009018091299874995, 4.1638831264692866e-05,
                0.0)),
            "pols_lapse": (0.525007764440721, 0.007817106809891766, (
                0.0, 0.0014795906803838391, 0.00015026562010323974, 2.798727496622407e-06,
                0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (107.77667132678049, 1.0, (
                0.0, 0.35712328970222096, 0.040257828780580644, 0.0003540568071756731,
                0.0)),
            "mort_rate": (139.71060765, 1.0, (
                0.0, 0.050575, 0.16572505, 0.35870409999999997, 1.0)),
            "lapse_rate": (21.72, 0.09, (
                0.0, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate": (276.27929577464784, 0.6451760563380281, (
                0.0, 0.3035154929577465, 0.6451760563380281, 0.6451760563380281,
                0.6451760563380281)),
            "waived": (225.47123628141028, 0.9451728191594506, (
                0.0, 0.07964240402355513, 0.3310102769236821, 0.690956107874253,
                0.9451728191594506)),
        },
    },
    18: {"rows": 154, "months": (0, 38, 76, 114, 153),
        "result_cf": {
            "pols_if": (0.020901829922263127, 0.0009074663579942957, (
                0.0009074663579942957, 0.0001719625988105214, 1.9855875692529597e-05,
                1.0957935870132477e-06, 0.0)),
            "premiums": (183.9361033159155, 7.9857039503498015, (
                7.9857039503498015, 1.5132708695325885, 0.17473170609426045,
                0.00964298356571658, 0.0)),
            "claims_hosp": (324.31553373526526, 14.084144912827082, (
                14.084144912827082, 2.667531616811697, 0.30787473740950055,
                0.016984467028307058, 0.0)),
            "claims_surgery": (87.0929512883982, 3.7811963644616626, (
                3.7811963644616626, 0.7165272273926107, 0.08273470891828648,
                0.004565911111650204, 0.0)),
            "claims_advanced": (0.11496006457244719, 0.004991064968968626, (
                0.004991064968968626, 0.0009457942934578677, 0.00010920731630891278,
                6.026864728572863e-06, 0.0)),
            "claims_lump": (112.3780016624493, 4.878963050918274, (
                4.878963050918274, 0.9245512611517556, 0.10675446312036965,
                0.005891498208580908, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5.289951728104722, 0.2268665894985739, (
                0.2268665894985739, 0.044293309379269764, 0.005269353038862189,
                0.00029961332700458943, 0.0)),
            "claim_expenses": (3.3713400498734787, 0.1463688915275482, (
                0.1463688915275482, 0.02773653783455267, 0.003202633893611089,
                0.00017674494625742723, 0.0)),
            "commissions": (5.518083099477464, 0.23957111851049404, (
                0.23957111851049404, 0.04539812608597765, 0.0052419511828278136,
                0.0002892895069714974, 0.0)),
            "net_cf": (-354.1447183122253, 15.376398042362801, (
                -15.376398042362801, -2.913713003416733, -0.3364553487855062,
                -0.018570567427783676, 0.0)),
        },
        "result_pols": {
            "pols_if": (0.020901829922263127, 0.0009074663579942957, (
                0.0009074663579942957, 0.0001719625988105214, 1.9855875692529597e-05,
                1.0957935870132477e-06, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0008566508545846692, 3.298194633971996e-05, (
                3.298194633971996e-05, 7.992004099686501e-06, 1.2033190575354995e-06,
                8.945538105049649e-08, 0.0)),
            "pols_lapse": (5.081550340962646e-05, 2.2168604955867235e-06, (
                2.2168604955867235e-06, 4.1567342883167937e-07, 4.72851378420521e-08,
                2.5511162740767715e-09, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (0.020901829922263127, 0.0009074663579942957, (
                0.0009074663579942957, 0.0001719625988105214, 1.9855875692529597e-05,
                1.0957935870132477e-06, 0.0)),
            "mort_rate": (86.69823295, 1.0, (
                0.35870409999999997, 0.435084275, 0.5277283625, 0.640099475, 1.0)),
            "lapse_rate": (4.62, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate": (99.35711267605632, 0.6451760563380281, (
                0.6451760563380281, 0.6451760563380281, 0.6451760563380281,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    19: {"rows": 791, "months": (0, 197, 395, 592, 790),
        "result_cf": {
            "pols_if": (111.59164971199797, 0.5299652655823082, (
                0.5299652655823082, 0.25091095485924736, 0.08535346494352435,
                0.002539768831785902, 0.0)),
            "premiums": (234342.46439519577, 1112.9270577228472, (
                1112.9270577228472, 526.9130052044195, 179.24227638140113,
                5.3335145467503935, 0.0)),
            "claims_hosp": (143464.99255420914, 367.62428259056054, (
                267.46061394631494, 282.15901349717154, 253.66388592402492,
                16.0446057975808, 0.0)),
            "claims_surgery": (55502.34939861951, 165.35135124088632, (
                136.36972092657504, 93.05244062140765, 83.65511131536992, 5.291306167287285,
                0.0)),
            "claims_advanced": (203.47584817802306, 0.9716029869008984, (
                0.9716029869008984, 0.4569925743744187, 0.15443448525492562,
                0.004565258811221336, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (31974.45485225185, 132.49131639557703, (
                132.49131639557703, 73.5532068613419, 29.3389877511074, 1.0339070893273161,
                0.0)),
            "claim_expenses": (4296.956082473768, 12.801394934778296, (
                10.557655813670326, 7.204059919076721, 6.476524746996381,
                0.40964950972546715, 0.0)),
            "commissions": (7030.273931855872, 33.38781173168542, (
                33.38781173168542, 15.807390156132584, 5.377268291442034,
                0.1600054364025118, 0.0)),
            "net_cf": (-8130.03827239239, 531.6883359221235, (
                531.6883359221235, 54.67990157491468, -199.42393613279447,
                -17.61052471238421, 0.0)),
        },
        "result_pols": {
            "pols_if": (111.59164971199797, 0.5299652655823082, (
                0.5299652655823082, 0.25091095485924736, 0.08535346494352435,
                0.002539768831785902, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.18814914827469875, 0.0005888899800141941, (
                0.0001245182370317071, 0.0002700410665863351, 0.0005864012477706957,
                6.781375737275924e-05, 0.0)),
            "pols_lapse": (0.3418161173076092, 0.0020291009178231047, (
                0.0020291009178231047, 0.000635386901080846, 0.00021488862732092653,
                6.266526284857604e-06, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (111.59164971199797, 0.5299652655823082, (
                0.5299652655823082, 0.25091095485924736, 0.08535346494352435,
                0.002539768831785902, 0.0)),
            "mort_rate": (141.44416677499999, 1.0, (
                0.002815825, 0.0128387375, 0.0793982375, 0.2773024, 1.0)),
            "lapse_rate": (25.335000000000004, 0.045, (
                0.045, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate": (302.6464483684283, 0.6451760563380281, (
                0.07968564356435644, 0.11484647887323943, 0.3035154929577465,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    20: {"rows": 544, "months": (0, 135, 271, 407, 543),
        "result_cf": {
            "pols_if": (45.597081929466015, 0.3548184476993611, (
                0.3548184476993611, 0.15553440754480388, 0.024674436931316737,
                0.0004530635877872023, 0.0)),
            "premiums": (401254.320979301, 3122.402339754378, (
                3122.402339754378, 1368.7027863942742, 217.1350449955873,
                3.9869595725273803, 0.0)),
            "claims_hosp": (324336.68929433, 1593.8488915287255, (
                1427.8654030037662, 1230.1384094628652, 414.8318827992662,
                7.617001420243804, 0.0)),
            "claims_surgery": (80384.05315097724, 395.02171120395343, (
                353.8841340991106, 304.8792028569621, 102.81250692978296,
                1.8878081550012626, 0.0)),
            "claims_advanced": (250.78395061206314, 1.9515014623464861, (
                1.9515014623464861, 0.8554392414964214, 0.13570940312224206,
                0.0024918497328296125, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (12293.148210206153, 88.70461192484028, (
                88.70461192484028, 43.38120382877022, 7.678165744708448, 0.157291228094492,
                0.0)),
            "claim_expenses": (3111.640767134602, 15.291163014346582, (
                13.698740674804279, 11.801775594463047, 3.9798389779270815,
                0.07307644470972628, 0.0)),
            "commissions": (12037.629629379027, 93.67207019263134, (
                93.67207019263134, 41.06108359182822, 6.514051349867619,
                0.11960878717582141, 0.0)),
            "net_cf": (-31159.62402333814, 1142.625878396879, (
                1142.625878396879, -263.414328182111, -318.8171102090873,
                -5.870318312430556, 0.0)),
        },
        "result_pols": {
            "pols_if": (45.597081929466015, 0.3548184476993611, (
                0.3548184476993611, 0.15553440754480388, 0.024674436931316737,
                0.0004530635877872023, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.22333128253828838, 0.0009593721454494826, (
                0.0005658020009572312, 0.0008461990743706994, 0.0004257304158857476,
                1.7842801886921993e-05, 0.0)),
            "pols_lapse": (0.13148716516107245, 0.001356661170605422, (
                0.001356661170605422, 0.00039214212845985224, 6.147164983927599e-05,
                1.1033058500094196e-06, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (45.597081929466015, 0.3548184476993611, (
                0.3548184476993611, 0.15553440754480388, 0.024674436931316737,
                0.0004530635877872023, 0.0)),
            "mort_rate": (139.35239850000002, 1.0, (
                0.01896855, 0.0633684875, 0.1884861875, 0.38254455, 1.0)),
            "lapse_rate": (16.92, 0.045, (
                0.045, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate": (273.190676056338, 0.6451760563380281, (
                0.15443098591549298, 0.3035154929577465, 0.6451760563380281,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    21: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (0.01325789737226105, 0.0006109734875761422, (
                0.0006109734875761422, 0.00012107133060599674, 1.434246762159339e-05,
                8.423009840356989e-07, 0.0)),
            "premiums": (116.66949687589724, 5.376566690670051, (
                5.376566690670051, 1.0654277093327713, 0.12621371507002183,
                0.0074122486595141505, 0.0)),
            "claims_hosp": (46.1434214832629, 3.38969656686856, (
                3.38969656686856, 0.2490394346031418, 0.020934558976001515,
                0.0011484241361288923, 0.0)),
            "claims_surgery": (55.242503375220906, 2.5457811296844723, (
                2.5457811296844723, 0.5044754233531692, 0.05976164950956665,
                0.003509667758546577, 0.0)),
            "claims_advanced": (0.07291843554743577, 0.0033603541816687823, (
                0.0033603541816687823, 0.0006658923183329821, 7.888357191876365e-05,
                4.632655412196344e-06, 0.0)),
            "claims_lump": (71.28064951641409, 3.284878877012222, (
                3.284878877012222, 0.6509360301331215, 0.07711180581879568,
                0.004528603559414938, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3.352431580122868, 0.15274337189403556, (
                0.15274337189403556, 0.03087621608779432, 0.0037685194033821247,
                0.00022802281718004675, 0.0)),
            "claim_expenses": (2.138419485492422, 0.09854636631036666, (
                0.09854636631036666, 0.019528080903993644, 0.00231335417456387,
                0.00013585810678244813, 0.0)),
            "commissions": (3.500084906276917, 0.16129700072010153, (
                0.16129700072010153, 0.03196283127998314, 0.0037864114521006546,
                0.0002223674597854245, 0.0)),
            "net_cf": (-65.0609319064403, 4.259736976001375, (
                -4.259736976001375, -0.4220561993467653, -0.04154146783630743,
                -0.0023653278337363724, 0.0)),
        },
        "result_pols": {
            "pols_if": (0.01325789737226105, 0.0006109734875761422, (
                0.0006109734875761422, 0.00012107133060599674, 1.434246762159339e-05,
                8.423009840356989e-07, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0005788314390574303, 2.4061697277917587e-05, (
                2.4061697277917587e-05, 5.6268198855484124e-06, 8.691918144734553e-07,
                6.876144958239353e-08, 0.0)),
            "pols_lapse": (3.214204851871181e-05, 1.487849920439923e-06, (
                1.487849920439923e-06, 2.926574468769272e-07, 3.4155409158678777e-08,
                1.9609603245637287e-09, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (0.01325789737226105, 0.0006109734875761422, (
                0.0006109734875761422, 0.00012107133060599674, 1.434246762159339e-05,
                8.423009840356989e-07, 0.0)),
            "mort_rate": (83.11119195, 1.0, (
                0.38254455, 0.435084275, 0.5277283625, 0.640099475, 1.0)),
            "lapse_rate": (4.32, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate": (92.90535211267604, 0.6451760563380281, (
                0.6451760563380281, 0.6451760563380281, 0.6451760563380281,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    22: {"rows": 294, "months": (0, 73, 146, 219, 293),
        "result_cf": {
            "pols_if": (1.675280164487147, 0.036465393912492726, (
                0.036465393912492726, 0.007605352621696768, 0.0007157240857346779,
                1.6335406454657246e-05, 0.0)),
            "premiums": (14742.465447486891, 320.895466429936, (
                320.895466429936, 66.92710307093155, 6.298371954465165, 0.14375157680098377,
                0.0)),
            "claims_hosp": (36.22538226281045, 2.1544415983082428, (
                2.1544415983082428, 0.036430465550085264, 0.0018265494242004994,
                3.0053620160822152e-05, 0.0)),
            "claims_surgery": (6980.493779862365, 151.9426187823997, (
                151.9426187823997, 31.689694532774695, 2.982251944765343,
                0.06806575136831884, 0.0)),
            "claims_advanced": (9.214040904679306, 0.20055966651871, (
                0.20055966651871, 0.041829439419332225, 0.003936482471540728,
                8.984473550061486e-05, 0.0)),
            "claims_lump": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (430.5244390594104, 9.116348478123182, (
                9.116348478123182, 2.018308765089316, 0.20162395361853871,
                0.00488488879876348, 0.0)),
            "claim_expenses": (270.2126624462851, 5.881649759318698, (
                5.881649759318698, 1.2266978528816008, 0.11544201076511004,
                0.0026348032787736324, 0.0)),
            "commissions": (442.27396342460673, 9.626863992898079, (
                9.626863992898079, 2.0078130921279467, 0.18895115863395495,
                0.004312547304029513, 0.0)),
            "net_cf": (6573.521179526733, 141.97298415236938, (
                141.97298415236938, 29.90632892308858, 2.804339854786477,
                0.06373368769543689, 0.0)),
        },
        "result_pols": {
            "pols_if": (1.675280164487147, 0.036465393912492726, (
                0.036465393912492726, 0.007605352621696768, 0.0007157240857346779,
                1.6335406454657246e-05, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.032300360237167154, 0.0005464678732764145, (
                0.0005464678732764145, 0.00017507609661855536, 2.6013056221633133e-05,
                9.899692264327049e-07, 0.0)),
            "pols_lapse": (0.004165033675325583, 9.105622366621783e-05, (
                9.105622366621783e-05, 1.8836112205322803e-05, 1.748450989314919e-06,
                3.890142937412853e-08, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (1.675280164487147, 0.036465393912492726, (
                0.036465393912492726, 0.007605352621696768, 0.0007157240857346779,
                1.6335406454657246e-05, 0.0)),
            "mort_rate": (121.26410745000001, 1.0, (
                0.16572505, 0.24381603750000003, 0.35870409999999997, 0.5277283625, 1.0)),
            "lapse_rate": (8.82, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate": (189.68176056338027, 0.6451760563380281, (
                0.6451760563380281, 0.6451760563380281, 0.6451760563380281,
                0.6451760563380281, 0.6451760563380281)),
            "waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
}
# END generated fingerprint: Medical_JP_SEC


# ---------------------------------------------------------------------------
# Compiled (JPLIB-SEC-PLAN.md J2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_jp CI job, which sets JPLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_jp.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points, where the mortality cap,
# each room, the 先進医療 room and the 入院一時金 count bind at the shipped References; these
# hold what is Medical's own: the comparison on the splice grid and on its variants with an
# aggregate limit of 30 and 5 days, at the contract's extremes, where both limbs end cover,
# on tables past the contract and on keys written as floats; the refusals; the checks on
# a residual that is not a number; the deepest calls on a 1 MiB stack; a Reference set
# late; and the runner.
#
# Every C4 comparison here passes the model's also, _medical_c4_also, the spec's c4_also,
# which the conventions' C4 passes on the committed points: every cell of a code at every
# code it takes, in every month of the frame and the month after it, the count at AFT_DECR,
# which no swept cell reads, among them (UKLIB-SEC-PLAN.md, M15).
# test_the_c4_comparisons_ask_every_code_on_every_row, which needs no compiler, holds it to
# the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (jp_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _medical_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that (test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _MEDICAL_CODED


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
    """A stand-in for a point, which records what :func:`_medical_c4_also` asks of each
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

    Nothing in a comparison shows what it leaves out: dropped from
    :func:`_medical_c4_also`, a code is simply not compared.  So the cells of a code are
    read from the model, each of a month and one more parameter, a timing or a kind
    (:func:`_coded_cells`); and what each takes is derived in modelx, not read from
    :data:`CODED`: on a fresh read of the committed model, and on every row of the splice
    grid this run selects, the twins, the rows restated in force, the variants of an
    aggregate limit off the menu on their own model, and the future rows among them, each
    such cell is asked every code in the caches' one inner width, 0 to 5, in the row's
    first month on the books, and the codes it takes are those it does not refuse,
    ``invalid timing`` or ``invalid kind`` (:func:`_codes_taken`): the count's four
    timings, whose 4 and 5, inside the width, the cell refuses, and the claims' five kinds
    and their total, ``ALL``.  :data:`CODED` must name exactly the codes each takes, by the
    model's own References, row by row.  Then :func:`_medical_c4_also` is run on a
    stand-in of each of those rows (:class:`_Asked`), one at a time: it must ask each cell
    of a code at every code the cell takes on the row, in every month of the frame and the
    month after it, and no other, so that a code left out on one kind of row fails here,
    where a union over the rows would pass it.  And it must be the spec's ``c4_also``,
    which the conventions' C4 on the committed points passes
    (``jp_sec_support.spec_c4_also``).  Needs no compiler.
    """
    width, found, rows = _inner_width(), [], 0
    fresh = mx.read_model(model_path(SEC), name=_name("codes"))
    try:
        models = (("committed", fresh), ("spliced", spliced[1]), ("bound", spliced[2]))
        for name, model in models:
            table = model.Data.model_point_table()
            for key, label in zip(point_keys(model), table.index):
                bound = name != "committed" and table.at[label, "limit_agg"] < 1000
                if name == "spliced" and bound or name == "bound" and not bound:
                    continue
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
                _medical_c4_also(stand_in)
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
    assert SPEC.c4_also is _medical_c4_also, SPEC.c4_also


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  A Medical row runs at most 1,308 months, half again
# Term's 840, and caches a sixth more cells a month, so ten rows hold about what Term's
# twenty did.  Measured at M10, the medical shard peaks at 2.9 GB by default and on the
# full grid alike, the splice grid's swept models and a chunk's two sweeps, well below a
# CI runner's 7 GB.
C4_CHUNK = 10


def _splice_rows(spliced, bound):
    """The rows of the splice's SEC table this run selects: those of the variants of
    :data:`BOUND`, whose aggregate limit is off the contract's menu, where ``bound``, and
    every other where not."""
    table = pd.read_csv(spliced[1].Data.input_dir() / TABLE, index_col="point_id")
    off_menu = table["limit_agg"] < 1000
    return table[off_menu] if bound else table[~off_menu]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(spliced,
                                                                             sec_build,
                                                                             tmp_path):
    """C4 on the branches: compiled, every cell of the splice grid is modelx's.

    The sample traces the committed points alone, and they leave branches untaken, which
    are typed all the same, because every branch of a cell returns the one type the
    others return (sample_sec.py).  What the compiled model computes on them is held here:
    the splice grid's rows on the contract's menu of aggregate limits, S's points and its
    variants as twins, restated in force at T2's months and issued later, the waiver on
    the 65歳払済 and 定期 points and the five-day floor at the youngest ages among them, under
    the splice's References, every switch that ships off on and the riders' caps lowered
    so that they bind (:data:`SPLICED_REFS`).  The grid is the one this run's ``spliced``
    selects, the core by default and the full grid under ``JPLIB_SEC_FULL=1``, and the
    test carries no ``sec_full`` mark, since a skipped compile test fails the cython_jp
    job.  The grid's SEC table goes beside the build :data:`C4_CHUNK` rows at a time,
    modelx sweeps every point fully, and the compiled model must agree at every argument
    modelx caches, identically on x86-64 and to 1e-12 relative elsewhere, with every raise
    and every ``Data`` array (``jp_sec_support.compiled_mismatches``).  The variants whose
    aggregate limit is off the menu are compared on their own model, below.
    """
    build = sec_build(SEC)
    table = _splice_rows(spliced, bound=False)
    found = []
    for start in range(0, len(table), C4_CHUNK):
        chunk = table.iloc[start:start + C4_CHUNK]
        case = compiled_case(build, tmp_path / f"chunk{start}", model_points=chunk)
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs=SPLICED_REFS, also=_medical_c4_also)]
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_the_bound_variants(
        spliced, sec_build, tmp_path):
    """C4 where each limb's room binds: the splice's variants with an aggregate limit of 30
    and 5 days, on the bound model.

    The committed rows bind each room at the shipped References, which C2 holds; the
    splice binds them under its own, on S's point 1 with an aggregate limit of 30 days, its
    疾病 room binding from month 189 and its 災害 room from 436, and S's point 3 with 5 days,
    both rooms bound from issue on the 120-day limit, the floor and the 入院一時金 rider: a
    point the contract does not issue, whose rows the splice reads on a model of its own,
    the menu moved to 5 and 30 days (:data:`BOUND_REFS`).  Compiled, the menu's two
    References are C ``long long`` s, which an ItemSpace takes when it is made, so they are
    set on the base ``Projection``, beside :data:`SPLICED_REFS`, before any ItemSpace is
    made or any cell computed (``jp_sec_support.run_compiled``).  Every row of the
    variants this run selects, twins, rows in force and issued later, goes beside the
    build, and the compiled model must agree with modelx everywhere, as on the grid.
    """
    build = sec_build(SEC)
    table = _splice_rows(spliced, bound=True)
    assert len(table) and set(table["limit_agg"]) == {5.0, 30.0}, table["limit_agg"]
    found = []
    for start in range(0, len(table), C4_CHUNK):
        chunk = table.iloc[start:start + C4_CHUNK]
        case = compiled_case(build, tmp_path / f"bound{start}", model_points=chunk)
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs={**SPLICED_REFS, **BOUND_REFS}, also=_medical_c4_also)]
    assert not found, _mismatch_lines(found)


# The contract's extremes (product-spec.md, held by proj_len() and Data): each chassis at
# the contract's longest cover, 1,188 months, from the youngest issue age, 20, every rider,
# 特則 and switch on: S point 2, the female 終身 point, to her terminal age, 118; and S point
# 6, the 定期 point, renewing every year to an expiry moved to omega_age_max + 1, 119
# (EXTREME_REFS).  Under the age-basis offset of 0.5, each reads the mortality table at the
# age after its last, 119.
EXTREMES = {
    31: (2, {"issue_age": 20}),
    32: (6, {"issue_age": 20}),
}
EXTREME_REFS = {**SWITCHED_ON, "teiki_expiry_age": 119.0, "teiki_renewal_term": 1.0}
# The same set on S, which holds the 定期 ages and term as ints and counts its frame with
# range() on them, so takes them as it ships them, whole.
EXTREME_S_REFS = {**SWITCHED_ON, "teiki_expiry_age": 119, "teiki_renewal_term": 1}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, built by the generator.

    Each of :data:`EXTREMES` in a copy of S's table, every rider and 特則 on, read with
    :data:`EXTREME_S_REFS` set, its twin issued at the valuation date, the same issued
    ``future_horizon_mth``, 120 months, after it, and the same restated in force in its
    last covered month, opened with S's state there; so ``t`` reaches 1,309 and the
    attained age the mortality table is read at 119, the furthest ``spec_sec.py`` sizes
    for.  S's tables serve: the mortality table runs from 20 to 118.  Returns the rows.
    """
    s_table = _s_table()
    rows = []
    for point_id, (base, changes) in EXTREMES.items():
        row = s_table.loc[[base]].assign(
            **changes, min_days_5=True, adv_rider=True, lump_rider=True,
            tokusoku_3dis=True, waiver_3dis=True, policy_id=f"MED-JP-70{point_id}")
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("extremes_s"))
    try:
        for ref, value in EXTREME_S_REFS.items():
            setattr(s.Projection, ref, value)
        last = {p: s.Projection[p].proj_len() - 1 for p in EXTREMES}
        assert set(last.values()) == {1187}, last
        spec = dataclasses.replace(SPEC, derived=tuple(last.items()),
                                   future=tuple((p, 120) for p in EXTREMES),
                                   derived_refs={})
        sec_rows, _ = build_sec_table(spec, s)
    finally:
        s.close()
    return sec_rows


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest covers, every cell compiled.

    The rows of :func:`_contract_extremes`, each chassis at the contract's longest cover
    from the youngest issue age, issued now and 120 months on and in force in its last
    month, every rider, 特則 and switch on (:data:`EXTREME_REFS`), read every cache as far
    as ``spec_sec.py`` sizes it for: ``t`` to 1,309, the residuals' month after the month
    after the 1,308-month frame; the attained age ``x`` to 119, the age-basis offset's next
    age in the last year; and every timing and kind.  The reach is asserted in modelx
    first.  modelx sweeps every row fully, and the compiled model must agree everywhere.
    A cache one too small for the contract raises ``IndexError`` compiled where modelx
    reads on, and fails here, though the spec check passes it, which holds the caches to
    the spec and not the spec to the contract.
    """
    build = sec_build(SEC)
    rows = _contract_extremes(tmp_path / "rows")
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows)
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        for ref, value in EXTREME_REFS.items():
            setattr(model.Projection, ref, value)
        reach = {"t": set(), "x": set()}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _medical_c4_also(p)
            reach["t"] |= {args[0] for args in _cached_args(p.cells["adv_paid"])}
            reach["t"] |= {args[0] for args in _cached_args(p.cells["pols_if_at"])}
            reach["x"] |= {args[0] for args in _cached_args(p.cells["mort_rate_at_age"])}
        assert (max(reach["t"]), max(reach["x"])) == (1309, 119), (
            max(reach["t"]), max(reach["x"]))
    finally:
        model.close()
    found = compiled_mismatches(build, folder, refs=EXTREME_REFS, also=_medical_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_both_limbs_end_cover(
        sec_build, tmp_path):
    """C4 where ``term_rate`` is 1: both limbs' ledgers at the aggregate limit at the
    valuation date, so that cover ends at the close of month 0.

    No ``Medical_JP_S`` run reaches the termination, an expected ledger reaching its limit
    only in a month whose rate times its limb's share is 1; an opening state reaches it,
    which the termination's K14 test holds in modelx
    (:func:`test_both_limbs_exhausted_end_cover_at_the_close_of_month_0`).  So the rows it
    reads, the waiver point and the point issued at 20 in force, each with both ledgers at
    its limit, the 定期 point among them with one limb at it and the other one float short,
    which ends nothing, go beside the build, and the compiled model must agree with modelx
    everywhere, ``term_rate``'s 1 and ``pols_term`` with it.
    """
    build = sec_build(SEC)
    committed = _committed()
    both = [_label(committed, "derived", 7, 60), _label(committed, "derived", 9, 180)]
    short = _label(committed, "derived", 1, 60)

    def edit(table):
        table = _then(_set("agg_days_dis_init", both, 1095.0),
                      _set("agg_days_acc_init", both, 1095.0),
                      _set("agg_days_dis_init", [short], 1095.0),
                      _set("agg_days_acc_init", [short], math.nextafter(1095.0, 0.0)))(table)
        return table.loc[[*both, short]]

    folder = compiled_case(build, tmp_path / "ended", model_points=edit(committed))
    model = mx.read_model(folder, name=_name("ended"))
    try:
        ended = [projection(model, key) for key in point_keys(model)]
        assert [p.term_rate(0) for p in ended] == [1.0, 1.0, 0.0]
        assert ended[0].pols_term(0) > 0.0 and ended[0].pols_if(1) == 0.0
    finally:
        model.close()
    found = compiled_mismatches(build, folder, also=_medical_c4_also)
    assert not found, _mismatch_lines(found)


def _tables_past_the_contract(table, file):
    """Each assumption table reshaped past what the contract reads, an edit of ``file``:
    the mortality table from age 0, each sex's ages below 20 at its rate at 20; the lapse
    table to policy year 40, every year past 21 at its rate; the incidence table with a band
    from 0, below every issue age, and one from 125, above every attained age, its rows out
    of order, the band from 125 first and the rest descending; and the stay table reshaped
    (:func:`_reshaped_los`), its bands of four and six stays and one out of order."""
    if file == MORT:
        young = []
        for sex in ("M", "F"):
            first = table[(table["sex"] == sex) & (table["age"] == 20)]
            young += [first.assign(age=a) for a in range(20)]
        return pd.concat([*young, table], ignore_index=True)
    if file == LAPSE:
        last = table[table["policy_year"] == 21]
        return pd.concat([table, *(last.assign(policy_year=y) for y in range(22, 41))],
                         ignore_index=True)
    if file == INC:
        low = table[table["age_start"] == 20].assign(age_start=0, age_end=19)
        high = table[table["age_start"] == 90].assign(age_start=125, age_end=150)
        return pd.concat([high, table.iloc[::-1], low], ignore_index=True)
    return _reshaped_los(table)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_tables_past_the_contract(
        sec_build, tmp_path):
    """C4 where the assumption tables' keys lie past what the contract reads: each table's
    lookup reads the table, not a cache (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*).

    The mortality table from age 0 and to the terminal ages, past the ``x`` cache's start
    of reads at 20; the lapse table to policy year 40; the incidence table with a band below
    every issue age and one above every attained age, its rows out of order, which the scan
    of the bands' edges must pass over; and the stay table reshaped, a band of four stays,
    one of six, which widens the arrays, and one out of order
    (:func:`_tables_past_the_contract`).  The incidence and stay bands are a table's keys,
    which no rule of the contract bounds, so the model scans them rather than sizing a cache
    by them.  The committed points go beside the build with those tables, and the compiled
    model must agree with modelx everywhere, every ``Data`` array, its padding among them,
    included.
    """
    build = sec_build(SEC)
    edits = {file: (lambda t, f=file: _tables_past_the_contract(t, f))
             for file in (MORT, LAPSE, INC, LOS)}
    folder = compiled_case(build, tmp_path / "past", edits=edits)
    model = mx.read_model(folder, name=_name("past"))
    try:
        data = model.Data
        assert (data.mort_age_first(), data.lapse_last_year(), data.inc_band_count(),
                data.los_stay_max()) == (0, 40, 17, 6)
    finally:
        model.close()
    found = compiled_mismatches(build, folder, also=_medical_c4_also)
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


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the age, the limits, the amount and the multiples, the premium, the
# flags written 0 and 1, and the exhausted flags.  And the assumption tables' keys.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "daily_amount", "limit_per_hosp",
                 "limit_agg", "premium", "surg_mult_ih", "surg_mult_op", "min_days_5",
                 "adv_rider", "lump_rider", "tokusoku_3dis", "waiver_3dis",
                 "surg_after_limit", "adv_exhausted_init", "lump_exhausted_init")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              LAPSE: lambda t: t.assign(policy_year=t["policy_year"].astype(float)),
              INC: lambda t: t.assign(age_start=t["age_start"].astype(float)),
              LOS: lambda t: t.assign(band_start=t["band_start"].astype(float),
                                      stay_days=t["stay_days"].astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 60.0 as 60, as modelx does.

    The committed table with its labels written ``1.0`` to ``22.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), the flags as ``1.0`` and ``0.0``, and the four
    assumption tables' keys as floats (:data:`FLOAT_KEYS`).  ``Data`` reads each by value,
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
            elif type(got) is not type(want) or got != want:
                apart.append(f"{name}: {got!r}, not {want!r}")
        assert not apart, apart
    finally:
        model.close()
        as_written.close()
    found = compiled_mismatches(build, folder, also=_medical_c4_also)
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
CASE_FILES = {"model_point_file": TABLE, "mort_table_file": MORT, "lapse_table_file": LAPSE,
              "incidence_table_file": INC, "los_table_file": LOS}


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
# the refusal test cannot set compiled: a bound is truncated as it is set, 1,094.5 to 1,094,
# and a NaN or an infinity cannot be set at all, which raises as it is set.  The Projection
# docstring and model-sec.md say to set each bound whole; the refusal test holds what the
# compiled model does with each such value (UNHELD), and compares every other case.
INT_REFERENCES = ("issue_age_min", "issue_age_max", "omega_age_max", "limit_agg_short",
                  "limit_agg_long", "Data.future_horizon_mth")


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


# A timing no cell takes, inside the caches spec_sec.py sizes, which pols_if_at refuses by
# its own formula, ValueError("invalid timing"), in both engines, as (call, arguments), on
# the anchor's twin: the timings 4 and 5, inside the width the kinds' 6 gives every cache of
# t and a code, in the first month and in the cache's last.  Every kind inside its cache is
# a code claims takes.
CODES_IN_CACHE = [("pols_if_at", (0, 4)), ("pols_if_at", (0, 5)), ("pols_if_at", (1309, 5))]

# Projection's idx past the extract's last row, 22, and -1, beside the last row, 21, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(22, "point_id", ()), (22, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (21, "point_id", ()),
             (21, "proj_len", ()), (21, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (call, arguments, what modelx does): a month either side of the t cache; a
# timing and a kind past their codes; and an attained age either side of the x cache.
# modelx answers a month outside cover with zero, refuses a code it does not take and an age
# below the table, and reads an age past the terminal age at it.  None is a number modelx
# refuses to compute.
COMPILED_ONLY = [
    ("net_cf", (1310,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("pols_if_at", (0, 6), ("raised", "ValueError: invalid timing")),
    ("claims", (0, 6), ("raised", "ValueError: invalid kind")),
    ("mort_rate_at_age", (120,), None),
    ("mort_rate_at_age", (-1,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                           f"mort_table.csv has no rate at attained age "
                                           f"-1")),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    edits, the References, [(position, cell, arguments)], the Data cells to read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    so that a refusal naming a point by ``idx + 1`` names another; a case that edits the
    committed table edits it first, by its own labels, and is then relabelled.  A
    position, not a label, since a table ``Data`` refuses has no keys to give: each is the
    row's place in the table written, ``Projection``'s ``idx``, which the test indexes
    ``Projection`` by in modelx too.  A case that sets an int Reference to a value the
    compiled model cannot hold as set is left out (:func:`_held_compiled`), and held by
    itself instead.
    """
    committed = _committed()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def at(point):
        return list(committed.index).index(point)

    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, file, edit, cell, _, point in UNREADABLE:
        cases.append((case, extract(), {file: edit}, {}, [(at(point), "result_cf", ())],
                      (cell,)))
    for case, edit, edits, refs, point, _, _ in NOT_ISSUED:
        if _held_compiled(refs):
            cases.append((case, extract(edit), edits, refs,
                          [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    for case, refs, point, message in LEDGER_CAPS:
        if message is not None:
            cases.append((case, extract(), None, refs, [(at(point), "result_cf", ())], ()))
    for case, refs, reads, outcome in DOMAINS:
        if outcome != "refused" or not _held_compiled(refs):
            continue
        points = _domain_points(committed, refs, reads)
        cases.append((case, extract(), None, refs,
                      [(at(p), "result_cf", ()) for p in points], ()))
    for case, refs, point, _ in OFF_THE_RIDER:
        cases.append((case, extract(), None, refs, [(at(point), "result_cf", ())], ()))
    row = _under(committed, 3, 600)
    model = mx.read_model(model_path(SEC), name=_name("loading_bound"))
    try:
        lam = (12.0 / (model.Data.inc_rate_max() * 0.92) - 1.0) / 0.8
        while _loading_peak(model, math.nextafter(lam, 100.0)) <= 1.0:
            lam = math.nextafter(lam, 100.0)
        while _loading_peak(model, lam) > 1.0:
            lam = math.nextafter(lam, 0.0)
    finally:
        model.close()
    cases.append(("a loading one float past its bound", extract(), None,
                  {"sel_lapse_lambda": math.nextafter(lam, 100.0)},
                  [(at(p), "result_cf", ()) for p in committed.index], ()))
    cases.append(("a loading of 50 on the row whose 疾病 room binds", extract(), None,
                  {"sel_lapse_lambda": 50.0}, [(at(row), "result_cf", ())], ()))
    cases.append(("a loading of 50 written as an int", extract(), None,
                  {"sel_lapse_lambda": 50}, [(at(row), "result_cf", ())], ()))
    moved = _label(committed, "derived", 6, 479)
    cases.append(("past its cover", extract(_set("duration_mth", [moved], 480)), None, {},
                  [(at(moved), "result_cf", ()), (at(moved), "proj_len", ())], ()))
    for file, edit, cell in (
            (MORT, _dropped(lambda t: t["age"] < 21), "mort_rate_at_age"),
            (INC, _dropped(_key_is("age_start", 20)), "inc_band_index"),
            (LOS, _dropped(lambda t: t["band_start"] < 35), "los_band_index")):
        args = (20,) if cell == "mort_rate_at_age" else (0,)
        cases.append((f"a read below the table, {cell}", extract(), {file: edit}, {},
                      [(at(9), "result_cf", ()), (at(9), cell, args)], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), None, {},
                          [(NOT_HELD_POINT - 1, cell, args)], ("point_id",)))
    cases.append(("a timing no cell takes, inside the caches", extract(), None, {},
                  [(0, cell, args) for cell, args in CODES_IN_CACHE], ()))
    for case, refs, s_point, cell, args in OVERFLOWS:
        cases.append((case, extract(), None, refs,
                      [(at(s_point), cell, args), (at(s_point), "result_cf", ())], ()))
    for case, value in LOS_PROB_TOLS:
        cases.append((f"los_prob_tol at {case}", extract(), None,
                      {"Data.los_prob_tol": value}, [(0, "result_cf", ())],
                      ("los_age_first",)))
    future = at(_label(committed, "future", 7, -13))
    for horizon, kind in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), None,
                          {"Data.future_horizon_mth": horizon},
                          [(future, "result_cf", ())], ("model_point_table",)))
    return cases


def _unheld(value):
    """What the compiled model does as an int Reference is set to ``value``, NaN or an
    infinity: the error Python's ``int()`` of it raises."""
    if math.isnan(value):
        return ("raised", "ValueError: cannot convert float NaN to integer")
    return ("raised", "OverflowError: cannot convert float infinity to integer")


# The int References set as the compiled model cannot hold them, as (Reference, value, what
# the compiled model does as it is set): from NOT_ISSUED, 1,094.5, held as 1,094, which
# modelx refuses as not whole, and a limit at NaN and at infinity; the horizon written with
# a fraction, from HORIZONS, held truncated toward 0, 12.5 as 12 and -0.5 as 0, which
# modelx refuses as not whole; and each bound of NONFINITE_DOMAINS and the horizon at NaN
# and at either infinity, which modelx refuses by name, raising as it is set.  The refusal
# test holds it to every value of an int Reference its cases leave out, and to no other.
UNHELD = [("limit_agg_long", 1094.5, ("ok", 1094)),
          ("limit_agg_short", math.nan, _unheld(math.nan)),
          ("limit_agg_long", math.inf, _unheld(math.inf)),
          ("Data.future_horizon_mth", 12.5, ("ok", 12)),
          ("Data.future_horizon_mth", -0.5, ("ok", 0)),
          *[(ref, value, _unheld(value))
            for ref in ("issue_age_min", "issue_age_max", "omega_age_max",
                        "Data.future_horizon_mth")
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
    checks the file; every case of :data:`UNREADABLE`, by a projection and by the ``Data``
    cell that checks the table, so that a compiled ``Data`` cell refuses each value its
    modelx cell refuses; every case of :data:`NOT_ISSUED` the compiled model can hold, by
    ``result_cf`` and ``proj_len``, each bound written as a float among them; every ledger
    past its cap of :data:`LEDGER_CAPS`; every Reference of :data:`DOMAINS` outside its
    domain that the compiled model can hold, by the frame on every point that reads it,
    the three tolerances not finite on every point among them, the bounds not finite held
    by :data:`UNHELD` instead; ``Data``'s ``los_prob_tol`` not finite
    (:data:`LOS_PROB_TOLS`), by a projection and by the ``Data`` cell that reads it, the
    ``Data`` Reference set as a ``Projection`` one is, and ``future_horizon_mth`` below the
    future point, at 0 and below 0 (:data:`HORIZONS`), too; the loading one float past its
    bound on every point and at 50 on the row whose 疾病 room binds; a point past its cover;
    a read below each table, by the one cell that reads it; a label the vectors cannot hold,
    by ``Data.point_id`` (:data:`NOT_HELD`); the timings of :data:`CODES_IN_CACHE`, inside
    the caches, which ``pols_if_at`` refuses by its own formula; and the power of
    :data:`OVERFLOWS` past the largest float: compiled, the cell calls Python's own power
    where C's gives an infinity, so that it raises the platform's ``OverflowError`` as
    modelx does, where it would carry an infinity on.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, a timing and a kind past their codes, and an age past
    the ``x`` cache either side, each raising ``IndexError`` compiled, beside what modelx
    does.  And ``Projection``'s ``idx`` at the table's edges (:data:`IDX_EDGES`): one past
    the last row raises ``IndexError`` in both engines, compared by its type, the words
    being each engine's own, and ``-1`` is the last row in both, its every outcome the last
    row's and modelx's, which a build without bounds checks, or without Python's negative
    indices, would part from.  And the bounds and the horizon of :data:`UNHELD`, set as the
    compiled model cannot hold them, which it truncates or refuses as they are set, as the
    Projection and ``Data`` docstrings say: every value of an int Reference the cases above
    leave out, the horizons of :data:`HORIZONS` among them, and no other.

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the five files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    extract = _committed().rename(index=dict(zip(_committed().index, EXTRACT_LABELS)))
    cases.append(("compiled only", extract, None, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    cases.append((IDX_CASE, extract, None, {}, IDX_EDGES, ()))
    root = tmp_path / "refused"
    compiled_case(build, root / "base")
    jobs, wants = [], []
    for i, (case, table, edits, refs, calls, data) in enumerate(cases):
        folder = temp_inputs(root / f"case{i:03d}", model_path(SEC), model_points=table,
                             model_point_file=TABLE, edits=edits)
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
                if idx == 22:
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
        if idx == -1 and outcomes != edges[21, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[21, cell, args]}")
    assert edges[-1, "point_id", ()][0] == ("ok", EXTRACT_LABELS[-1]), edges
    assert not found, "\n".join(found[:40])
    assert refused == sum(len(calls) + len(data) for *_, calls, data in cases[:plain])
    left_out = {case for case, _, _, refs, *_ in NOT_ISSUED if not _held_compiled(refs)}
    assert left_out == {"the short limit at NaN", "the long limit at infinity",
                        "the long limit at 1,094.5"}, left_out
    unheld = {(ref, repr(value))
              for refs in (*(refs for _, _, _, refs, *_ in NOT_ISSUED),
                           *(refs for _, refs, *_ in DOMAINS),
                           *(refs for _, refs, *_ in LEDGER_CAPS),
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


@pytest.mark.cython
def test_no_compiled_check_passes_a_residual_that_is_not_a_number(sec_build, tmp_path):
    """Compiled, a residual NaN reaches its check, and the frame refuses the input first,
    as in modelx (:func:`test_no_check_passes_a_residual_that_is_not_a_number`).

    With ``share_3dis`` NaN, set on the base ``Projection`` before any ItemSpace is made,
    the 65歳払済 twin's ledger, day-limit and cash-flow residuals are NaN in the compiled
    model as in modelx, each ``max`` in them written value first, and each of the seven
    compiled checks, a ``bint``, asking ``proj_len()`` for the frame, is refused the
    Reference with modelx's words, before it compares one.

    And each input of :data:`NAN_INPUTS`, a NaN and an infinite expense inflation, which
    the frame accepts: on the twin of S's anchor cell the maintenance expense is E's in
    the last month before the valuation date's first anniversary and in that month, the
    shipped ¥250 and then NaN or an infinity, Python's power of the base, in the compiled
    model as in modelx; each residual is NaN in the months modelx's is, the cash flow
    statement's alone in some month; and each compiled check is modelx's bool, the cash
    flow statement's False and every other True.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "nan")
    model = mx.read_model(folder, name=_name("nan_compiled"))
    resids = ("check_agg_days_resid", "check_day_limits_resid", "check_net_cf_resid")
    try:
        model.Projection.share_3dis = math.nan
        key = _row_key(model, "twin", 4, 0)
        p = projection(model, key)
        calls = [(resid, (0,)) for resid in resids] + [(check, ()) for check, _ in CHECKS]
        want = [_did(lambda: p.cells[cell](*args)) for cell, args in calls]
    finally:
        model.close()
    got = run_compiled(folder.parent, build.package.name,
                       {"refs": {"share_3dis": math.nan}, "calls": {key: calls}})
    assert got["exit"] == 0, got["stderr"]
    have = got["values"][key]
    for (cell, args), modelx_did, compiled_did in zip(calls, want, have, strict=True):
        if cell in resids:
            assert modelx_did[0] == compiled_did[0] == "ok", (cell, compiled_did)
            assert math.isnan(modelx_did[1]) and math.isnan(compiled_did[1]), cell
        else:
            assert compiled_did == modelx_did == (
                "raised", "ValueError: point_id 4: share_3dis must be a number from 0 to "
                          "1, not nan"), (cell, compiled_did, modelx_did)
    for case, refs, s_point, failing in NAN_INPUTS:
        model = mx.read_model(folder, name=_name("nan_input_compiled"))
        try:
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            maint, rate = float(model.Projection.expense_maint), refs["inflation_rate"]
            key = _row_key(model, "twin", s_point, 0)
            p = projection(model, key)
            calls = ([("expense_maint_pp", (t,)) for t in (11, 12)]
                     + [(resid, args) for check, resid in CHECKS
                        for args in _check_args(p, check)]
                     + [(check, ()) for check, _ in CHECKS])
            want = [_did(lambda: p.cells[cell](*args)) for cell, args in calls]
        finally:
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
            if cell == "expense_maint_pp":
                e = maint * (1.0 + rate) ** (args[0] // 12)
                assert repr(c) == repr(m) == repr(e), (case, args, m, c, e)
            elif cell in nan:
                assert math.isnan(c) == math.isnan(m), (case, cell, args, m, c)
                nan[cell] = nan[cell] or math.isnan(c)
            else:
                assert type(c) is bool and c == m == (cell not in failing), (case, cell, m,
                                                                            c)
        assert [check for check, resid in CHECKS if nan[resid]] == list(failing), (case,
                                                                                   nan)


@pytest.fixture(scope="module")
def nan_residuals_build(tmp_path_factory):
    """``Medical_JP_SEC`` compiled with each of its seven residuals' formulas replaced by
    one that returns NaN in every month, in a copy of the product directory of its own:
    the compiled form of :func:`test_a_check_fails_a_residual_that_is_not_a_number`'s model.

    The copy is the product directory's, its sample and spec among them, outside the tree,
    built by the library's ``build_sec_cy.py`` in place; the session's own build is the
    committed model's and is left as it is.  Returns the build's directory and package, or
    skips, as every compile test does, where nothing can compile.
    """
    tool = require_cython()
    root = tmp_path_factory.mktemp("nan_residuals")
    product = root / "products" / "medical"
    shutil.copytree(model_path(SEC).parent, product,
                    ignore=shutil.ignore_patterns("__pycache__", "*_nomx*", "build", "*.so",
                                                  "setup.py"))
    source = product / SEC / "Projection" / "__init__.py"
    text = source.read_text(encoding="utf-8")
    tree = ast.parse(text)
    lines = text.splitlines(keepends=True)
    for node in sorted((n for n in tree.body if isinstance(n, ast.FunctionDef)
                        and n.name in {resid for _, resid in CHECKS}),
                       key=lambda n: -n.lineno):
        body = node.body[1:] if isinstance(node.body[0], ast.Expr) else node.body
        start, end = body[0].lineno - 1, node.end_lineno
        lines[start:end] = ['    return float("nan")\n']
    source.write_text("".join(lines), encoding="utf-8")
    package = tool.build(product, model=SEC)
    return product, package


@pytest.mark.cython
def test_a_compiled_check_fails_a_residual_that_is_not_a_number(nan_residuals_build):
    """Each compiled check returns False where its residual is NaN, as modelx's does
    (:func:`test_a_check_fails_a_residual_that_is_not_a_number`).

    A check is ``abs(resid) <= tolerance`` over the frame, which no NaN passes, compiled to
    a C comparison inside a ``bint`` verdict.  No input the frame accepts gives every
    residual a NaN, so the compiled model of :func:`nan_residuals_build`, its residuals'
    formulas each returning NaN, runs every check on every committed point, in a child:
    each residual is NaN and each check the bool False, where the committed model's are
    True, which the conventions' C4 holds.  A check that asked whether any residual was
    past its tolerance, ``not abs(r) > tol``, would pass NaN, in either engine.
    """
    product, package = nan_residuals_build
    keys = list(range(len(_committed())))
    calls = [(resid, (0,)) for _, resid in CHECKS] + [(check, ()) for check, _ in CHECKS]
    got = run_compiled(product, package.name, {"refs": {}, "calls": {
        key: calls for key in keys}})
    assert got["exit"] == 0, got["stderr"]
    assert all(got["compiled"].values()), got["compiled"]
    found = []
    for key in keys:
        for (cell, _), did in zip(calls, got["values"][key], strict=True):
            if cell.endswith("_resid"):
                if not (did[0] == "ok" and math.isnan(did[1])):
                    found.append(f"idx {key}: {cell}(0) is {did}, not NaN")
            elif did != ("ok", False):
                found.append(f"idx {key}: {cell}() is {did}, not False")
    assert not found, found[:20]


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
    """Each chassis at the contract's longest cover, the 定期 point as shipped, and each
    chain head on a row of its own.

    The rows of :func:`_longest_rows`: the female 終身 point from 20 to her terminal age and
    the 定期 point from 20 renewing every year to 119, 1,188 months each, and the 定期 point
    renewing every ten years to 80, as shipped, 720 months, every rider, 特則 and switch on,
    each issued now and 120 months on, each copied once for each of :data:`CHAIN_HEADS`
    under a label of its own, so that each head runs cold on an ItemSpace of its own: the
    count's chain, the cohort's share and the lapse ratio beside it, the two day ledgers,
    the 先進医療 ledger, the 入院一時金 count and the waived share, and ``net_cf`` over
    them.  Returns ``(rows, heads)``, each head ``(label, cell, its timing or None, the
    row's proj_len(), its t_entry(), the References its row is read under)``.
    """
    rows, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for label, months, entry, refs in frames:
        for cell, timing in CHAIN_HEADS:
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, timing, months, entry, refs))
    return pd.concat(copies), heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7, K15).

    On the rows of :func:`_every_shape_rows`: the contract's longest cover, 1,188 months,
    on either chassis, the female 終身 point from 20 to her terminal age and the 定期 point
    from 20 renewing every year to 119 under :data:`TEIKI_LONGEST`, whose chains are the
    deepest, and the 定期 point renewing every ten years to 80, as shipped, every rider,
    特則 and switch on, each issued now and 120 months on.  Each chain head
    of :data:`CHAIN_HEADS`, cold in the last month, on a row of its own, runs its chain one
    cell a month from the end of the frame back to ``t_entry()``, as many cells deep and at
    most :data:`CHAIN_OVERHEAD` more in modelx on a model just read
    (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`), with every switch
    that ships off on (:data:`SWITCHED_ON`).  The frame ends where cover ends on either
    chassis, so the chains are deepest in the frame's last month.  Compiled each runs on the
    C stack, which the interpreter's recursion limit does not count.  1 MiB is the stack
    MSVC gives an executable's main thread unless the executable asks for more: a host that
    embeds Python, where python.exe itself asks for 2,000,000 bytes.  A thread whose stack
    is reserved at 1 MiB stands in for it on every platform
    (``jp_sec_support.run_compiled``), and in one each call runs cold and returns modelx's
    number, identically on x86-64 (``jp_sec_support.exact_here``) and to 1e-12 elsewhere.
    A stack too small kills the child, and the test fails naming the stack.  The thread's
    stack is read back too, from Windows or from glibc, and must be at most 1 MiB and a
    page: a stand-in larger than asked for would stand for nothing.  And the calls run again
    on the child's main thread, which is what ``run_sec.py --cython`` runs on.  The 定期
    rows at the longest cover take References of their own, which a compiled ItemSpace
    takes when it is made, so their calls run in a child of their own, beside the other
    rows', at each size.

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
    folder = compiled_case(build, tmp_path / "longest", model_points=rows)
    groups = {}
    for head in heads:
        groups.setdefault(tuple(sorted(head[5].items())), []).append(head)
    jobs, want = [], {}
    for extra, group in groups.items():
        refs = {**SWITCHED_ON, **dict(extra)}
        model = mx.read_model(folder, name=_name("longest"))
        try:
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            calls = {}
            for label, cell, timing, months, entry, _ in group:
                key = _key(model, label)
                proj = projection(model, key)
                assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
                args = (months - 1,) if timing is None else (months - 1, _code(proj, timing))
                calls[key] = [(cell, args)]
                want[key] = proj.cells[cell](*args)
                _release(model, key)
        finally:
            model.close()
        jobs.append({"refs": refs, "calls": calls})
    assert {cell for _, cell, *_ in heads} == {cell for cell, _ in CHAIN_HEADS}
    assert len(jobs) == 2 and {1188, 1308} <= {head[3] for head in groups[
        tuple(sorted(TEIKI_LONGEST.items()))]}

    def child(timeout, **where):
        """Each job in a child of its own, at one stack; the first that fails, or all
        joined."""
        got = {"exit": 0, "stderr": "", "compiled": {}, "values": {}, "stacks": []}
        for job in jobs:
            try:
                one = run_compiled(folder.parent, build.package.name, job, timeout=timeout,
                                   **where)
            except subprocess.TimeoutExpired:
                return {"exit": f"none, timed out after {timeout} s", "stderr": ""}
            if one["exit"] != 0:
                return one
            got["compiled"].update(one["compiled"])
            got["values"].update(one["values"])
            got["stacks"].append(one["stack"]["reserved"])
        return got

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
        for reserved in got["stacks"]:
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
    ``Projection``, the anchor cell's twin at ``idx`` 0, the anchor cell in force 60
    months, made before, and the 入院一時金 point in force 120 months, made after, so that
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
                 projection(model, 10).expenses(12))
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
    modelx's: point 10's description, the anchor cell in force with its ledgers at the
    valuation date, its first twelve rows of cash flows, counts and ledgers; point 6's, the
    定期 point; and the block's lines for each point, its first twelve rows and its first
    twelve projection years.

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
