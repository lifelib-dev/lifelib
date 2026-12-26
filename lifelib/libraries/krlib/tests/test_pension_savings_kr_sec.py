"""In-force tests for Pension_KR_SEC: the splice, future business, counts, regeneration.

``Pension_KR_SEC`` is ``Pension_KR_S`` taught to run in force at a valuation date
(KRLIB-SEC-PLAN.md, milestone M19, after Term's M1, Immediate's M15 and VA's M17, and after
JPLIB-SEC-PLAN.md's ``Annuity_JP_SEC`` for the two phases and ``FXWholeLife_JP_SEC`` for a
path re-based to each row), and since its C step (M20, after Term's M2, Immediate's M16 and
VA's M18) compiled under modelx-cython, at stage ``"EC"``: int codes for its timings,
instants, kinds and tables, an ``idx`` parameter, and every table an array read by element,
the numbers the E step left unchanged.  It runs on two clocks: ``t`` counts months from the
valuation date, the same month for every model point, and ``duration_mth(t)`` counts the
months since the 계약일, ``duration_mth_init() + t``.  A model point may be a contract already
in force at the valuation date, in its deferral or in payment after its 연금개시일, one issued at
it, or one to be issued after it, as in ``basiclife/BasicTerm_SE``.  Its count is Term's
chassis through the deferral, ``BEF_NB`` carried one cell a month through the month's deaths
and surrenders, and ``Pension_KR_S``'s closed form on the count at the 연금개시일 in payment; a
contract in force opens with the annuitant's survival and the premiums paid, in the deferral
with the 계약자적립액, the loan and the dividends, and in payment with what was struck at its
연금개시일, the 연금연액, its 평가액, the survival to the switch and the vintage struck, history.  Each
point reads its own 공시이율 path on the valuation clock, its own 최저보증이율 ladder and its own
issue vintage.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Pension_KR_S``, and ``test_model_conventions_kr.py``
asserts that cell by cell on the twins of S's nine new-business points (T1), so every
golden of ``test_pension_savings_kr.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is ``BEF_DECR``, which is ``BEF_NB`` plus the month's new business, new
business enters once, and nothing happens before issue.  This module holds the rest of the
plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  each of S's three reports.  The months straddle the product's events (KRLIB-SEC-PLAN.md
  §6.8, *Splice months*): the first anniversary, the ladder's steps, the 계약체결비용's
  end, 납입완료, the last surrender month, the 연금개시일, the 보증지급기간's end, the
  납입유예, the loan's draw, the certain period's last instalment and the terminal year's
  spread.  Fourteen variants of S's points, in a copy of S's tables, add every module on
  the anchor and on three other points, the 해약공제액 at its 별표 14 cap, the certain form
  with a holiday, the floor scenario on the life form, the female ratchet in the money, the
  commencement vintage with a 20-year guarantee, the longest life cover from issue age 0,
  the longest deferral, 0 to 80 with a three-year holiday, the hybrid path on the certain
  form, a female annuitant from issue age 0, younger than the law's setback, and the
  ratchet on the certain form; a fifteenth, the every-module point on twelfths that are not
  exact, is the every-state test's.  The commissions ``Pension_KR_S`` ships at 0 are
  switched on throughout the splice, expense inflation held at 0 in both models, and the
  female revised vintage made heavier than the issue one, so that the ratchet strikes it;
  and a pair of rows on the charges at 0.5 and 0.5 holds the statutory cap at its floor.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there, its path
  re-based to ``-k``.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, none reads beyond ``t + 1``
  but the 연금수령한도's year of instalments (:data:`LOOK_AHEAD`); on the committed points no
  recursion runs backward over the frame; the policy clock is a closed form; each chain,
  called cold, runs one cell a month back to its base, at the longest cover the contract
  issues; and no cell a chain recurses through formats a refusal.
* T4, the count algebra: the count rolls forward through its new business and its
  decrements, ``result_pols`` is S's report with the new business beside it, multiplying
  ``policy_count`` by 2.5 multiplies every flow and every counted cell by 2.5 and moves no
  per-policy value, and the count and cash flow checks close on a million contracts.
* T5, validation: each malformed row of the table is refused as it is read, naming its
  point, a menu member off the contract's menus and a state no contract holds among them;
  each assumption table, malformed or holding a value that is not a number in its range,
  is refused before a value of it is read, naming its lines, and a read beyond a table is
  refused naming the point; each zero divisor the tables and a point decide, where
  ``Pension_KR_S`` divides by zero naming nothing, is refused by name, and a survival to
  the 연금개시일 the projection alone takes to 0 raises ``Pension_KR_S``'s own words; the
  future horizon is a Reference that bounds future business; a point past its frame and
  one the contract does not issue are refused by the frame, each value just past a bound;
  each Reference not a finite number, or not whole, is refused on every point; the edges
  of the interface and of each range are accepted; and so is every state
  ``Pension_KR_S`` reaches.
* T6, regeneration: the committed ``model_point_table_sec.csv``, ``decl_rate_table_sec.csv``
  and ``guar_rate_table_sec.csv`` are what the generator makes of ``Pension_KR_S`` and its
  tables as they stand.
* Then the product's own facts: the two clocks on the shipped points; the acquisition
  expense and the initial commission on new business alone; the premiums' end, the charge
  windows, the 연금개시일 and the guarantee on the policy clock; expense inflation and the
  공시이율 on the valuation clock; the committed rows continuing their S points; each opening
  state read rather than recomputed, each reader held by value, and a table changed at the
  valuation date reaching back over no month already run (UKLIB-SEC-PLAN.md K14); the
  ladder and the issue vintage the point's; the loan at its cap; each floor and cap keeping
  a NaN; each check failing a residual that is not a number; the values outside cover; the
  block; an in-force extract; the runner; the docstrings; and what the default grid reaches.
* The C step's representation: ``Data``'s decodes, vectors and arrays, each held to
  ``Pension_KR_S``'s reading on inputs that move it, each reader refusing a key outside
  its table at both ends; the sums ``Pension_KR_S`` takes with ``sum``, written out as the
  loop ``sum`` runs, to its last bit, and the claims' total; the powers an accepted input
  pushes past the largest float, and the divisors only the projection brings to 0; and the
  spec, the sample and the runner, each held to what its comment derives.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled: C4 on the splice grid, at the contract's extremes, on points counting no
  policy, on keys written as floats, past the largest float, where the compensation shows
  and on tables that move every vector; the arrays held from each row's first age; every
  refusal modelx makes, made compiled, beside those the compiled caches alone make; the
  deepest chains on a 1 MiB stack; a Reference set late; and the runner.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``kr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (KRLIB-SEC-PLAN.md KR6).  T2 and T3 over every S point
and variant at the months of its events run by default on a core of splices and futures,
chosen so that between them they reach every branch, every opening-state column, every kind
of valuation month, each of the contract's boundaries and both sides of every ``min`` and
``max`` the full grid reaches, which ``test_the_core_grid_reaches_every_branch`` asserts.
The other cases, and the rules test's scan of their rows, carry the ``sec_full`` marker and
are skipped, with the reason shown, unless ``KRLIB_SEC_FULL=1`` is set.  So do the other
cases of the tests over the committed points (``GRIDS``), as in Term's module, and the
table cases beyond a case of each kind of fault, so that the default run keeps within KR6's
five minutes.  They are never dropped: one leg of the CI matrix sets it, and
``KRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/krlib/tests/test_pension_savings_kr_sec.py`` runs them alone.  Each
splice row is released once it has been read (``_release``), as ``run_sec.py --block``
releases its points.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest`` reads S under its default name, and reading a model under a name in use
renames the open one.  No test writes inside the library tree: every changed input goes
through ``kr_sec_support.temp_inputs`` into a temporary directory, because a CSV added
beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``kr_registry.point_keys`` and the ItemSpaces from
``kr_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing, an instant, a kind or a table is passed
through ``_code``, which gives the model's int Reference of its name, as at stage ``"EC"``,
and the string S takes elsewhere; a table the model names by its code is read back as S's
key by ``_table_key``; and every comparison with S passes ``kr_sec_support.codes`` and the
spec's ``twin_arg_map``, which maps S's total, ``claims(t, None)``, to ``ALL`` and S's
table keys to their codes.

What Term's, Immediate's and VA's modules hold that this one does not, and why: Term's
부활 pool, waived share, premium of the term under way and renewal decline, Immediate's
pricing at inception and VA's funds, which this product has none of; the caps' bound-second
tests on a Reference, since ``Pension_KR_S``'s one cap, ``mort_rate``'s, is held by
``test_mortality_caps_kr.py`` and here by its NaN case, its factor a table value; a test of
a Reference held where no point refuses it, since every Reference of this model's
``Projection`` is refused on every point when it is not finite; S's "no guarantee" variant
(KRLIB-SEC-PLAN.md §6.8, *Variants*), since ``Data`` holds the 보증지급기간 to the
composite's menu, 10 or 20 years, as a code to its set, and a guarantee of 0 is a point the
contract does not issue; and VA's sets of funds, which this product has none of, and with
them the compiled sums over a set.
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
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, _float_texts, build_sec_table, check_generated, codes,
    fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns, sweep,
    temp_inputs, twin_mismatches)
from kr_sec_support import (
    compiled_case, compiled_mismatches, exact_here, reporting_cells, run_compiled)
from kr_sec_support import _PENSION_CODED, _pension_c4_also

SEC, TWIN = "Pension_KR_SEC", "Pension_KR_S"
TABLE = "model_point_table_sec.csv"
PATHS, LADDERS = "decl_rate_table_sec.csv", "guar_rate_table_sec.csv"
MORT, ANCHOR, LAPSE = "mort_table.csv", "mort_anchor_table.csv", "lapse_table.csv"
PRICING, EXPENSE, TAX = "pricing_table.csv", "expense_table.csv", "tax_table.csv"
SPEC = SEC_SPECS[SEC]

# The terminal age of both shipped vintages, mort_anchor_table.csv's omega_age.
OMEGA = 120

# S's nine new-business points: the worked-example anchor, 남자 보험나이 40, ₩6,000,000 a
# year for twenty years to 60, the 연금개시 at 65 on the 종신연금형 with a ten-year
# guarantee, on the base path (1); the same female (2); with no gap and a 20-year guarantee
# from 45 (3); the 20-year 확정기간연금형 from female 25 to 60 (4); the 10-year certain form
# on the savings vector from 30 (5); the 5년납 certain form from female 50 to 55 on the floor
# scenario, its 100.1% floor binding (6); the commencement vintage (7); the hybrid path
# with the 추가납입 and the front-end 해약공제액 (8); and every other module, the 납입유예 of
# two years, the loan, a 0.2% dividend and the ratchet, with the floor withdrawn (9).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9)

# Nine more S points, in the splice's copy of S's table and never in the committed one, each
# one of S's points changed in its columns alone, to reach what S's own points cannot
# (KRLIB-SEC-PLAN.md §6.8, *Variants*):
#
# 10, S point 1 with every module on: the loan, a 0.2% dividend, the front-end 해약공제액 and
#   a 추가납입 of ₩6,000,000 a year;
# 11, S point 8 with the 해약공제액 at 50%, past its 별표 14 cap, which binds;
# 12, S point 4, the certain form, with a 납입유예 of two years;
# 13, S point 1 on the floor scenario, the 종신연금형 credited at the ladder;
# 14, S point 2 on the ratchet, which the splice's heavier female revised vintage puts in
#   the money: the female ratchet with the 100.1% floor on;
# 15, S point 7, the commencement vintage, with a 20-year guarantee;
# 16, S point 1 from issue age 0 to 55, the longest life cover, 1,452 months;
# 17, S point 1 from issue age 0 to 80 with a three-year 납입유예, the longest deferral, 996
#   months;
# 18, S point 4 on the hybrid path, the certain form;
# 19 to 21, S points 3, 4 and 5 with every module on, as on variant 10: the loan drawn
#   inside the premium term of the point with no gap, whose 연금개시일 is 납입완료, and after
#   the premiums of the two certain forms, each netted with the dividends at its switch;
# 22, S point 2 from issue age 0 to 55 on the ratchet with a 20-year guarantee, a female
#   annuitant younger than the law's setback, its age's floor at 0 (M19's review, finding
#   8);
# 23, S point 4 on the ratchet with the loan, a 0.2% dividend and a one-year 납입유예, the
#   ratchet on the certain form, which reads the issue table in payment as in deferral;
# 24, S point 9 with a 기본보험료 of ₩1,000,000 and a 추가납입 of ₩700,000 a year, whose
#   twelfths are inexact, so that the premiums paid S sums lie off the schedule's product
#   by its rounding, which the every-state test restates (finding 6).
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    10: (1, {"policy_id": "KR-PEN-9010", "loan_on": 1, "par": 1, "div_rate": 0.002,
             "surr_chg_rate": 0.0867, "addl_prem_pp": 6000000}),
    11: (8, {"policy_id": "KR-PEN-9011", "surr_chg_rate": 0.5}),
    12: (4, {"policy_id": "KR-PEN-9012", "holiday_years": 2}),
    13: (1, {"policy_id": "KR-PEN-9013", "rate_scenario": "floor"}),
    14: (2, {"policy_id": "KR-PEN-9014", "mort_vintage": "ratchet"}),
    15: (7, {"policy_id": "KR-PEN-9015", "guar_term_y": 20}),
    16: (1, {"policy_id": "KR-PEN-9016", "issue_age": 0, "defer_gap_y": 35,
             "annuity_start_age": 55}),
    17: (1, {"policy_id": "KR-PEN-9017", "issue_age": 0, "defer_gap_y": 60,
             "annuity_start_age": 80, "holiday_years": 3}),
    18: (4, {"policy_id": "KR-PEN-9018", "rate_scenario": "hybrid"}),
    **{point: (base, {"policy_id": f"KR-PEN-90{point}", "loan_on": 1, "par": 1,
                      "div_rate": 0.002, "surr_chg_rate": 0.0867,
                      "addl_prem_pp": addl})
       for point, base, addl in ((19, 3, 3600000), (20, 4, 1200000), (21, 5, 6000000))},
    22: (2, {"policy_id": "KR-PEN-9022", "issue_age": 0, "defer_gap_y": 35,
             "annuity_start_age": 55, "guar_term_y": 20, "mort_vintage": "ratchet"}),
    23: (4, {"policy_id": "KR-PEN-9023", "mort_vintage": "ratchet", "loan_on": 1, "par": 1,
             "div_rate": 0.002, "holiday_years": 1}),
    24: (9, {"policy_id": "KR-PEN-9024", "premium_pp": 1000000, "addl_prem_pp": 700000}),
}

# The female revised vintage's improvement factor in the splice: heavier than the issue
# vintage's 1.0, so that the ratchet strikes it on a female point.
HEAVY = 1.15


def _commissions_on(table):
    """The expense table with the commissions ``Pension_KR_S`` ships at 0 switched on, 5%
    at issue and 2% on renewal, and expense inflation held at 0 in both models: S inflates
    on the policy clock and this model on the valuation clock (KRLIB-SEC-PLAN.md §6.8,
    *E — inputs*), so the splice holds it at 0, as §6.8's prototype did."""
    table = table.copy()
    table.loc[table["item"] == "comm_init_rate", "value"] = 0.05
    table.loc[table["item"] == "comm_renewal_rate", "value"] = 0.02
    table.loc[table["item"] == "inflation_rate", "value"] = 0.0
    return table


def _law(anchors, table, sex):
    """The [std] law's parameters of ``table`` and ``sex`` in ``anchors``, the anchor
    file as read, ``{item: value}``."""
    rows = anchors[(anchors["table"] == table) & (anchors["sex"] == sex)]
    return {item: float(value) for item, value in zip(rows["item"], rows["value"])}


def _heavy_anchors(anchors):
    """The anchor table with the female revised vintage's improvement factor at
    :data:`HEAVY`."""
    anchors = anchors.copy()
    at = ((anchors["table"] == "annuitant_revised") & (anchors["sex"] == "F")
          & (anchors["item"] == "improve_factor"))
    anchors["value"] = anchors["value"].astype(object)
    anchors.loc[at, "value"] = HEAVY
    return anchors


def _heavy_rates(table):
    """The mortality table with the female revised vintage's rates made by the law at
    :data:`HEAVY`, ``Pension_KR_S``'s ``mort_rate_law``, so that ``check_mort_law``
    holds."""
    anchors = pd.read_csv(model_path(TWIN).parent / ANCHOR)
    law = _law(anchors, "annuitant_revised", "F")
    table = table.copy()
    at = (table["table"] == "annuitant_revised") & (table["sex"] == "F")
    for i in table.index[at]:
        y = max(0.0, float(table.at[i, "age"]) - law["age_setback"])
        q = round(1.0 - math.exp(-(law["law_a"] + law["law_b"] * law["law_c"] ** y)), 8)
        table.at[i, "mort_rate"] = round(q * HEAVY, 8)
    return table


# The splice's tables beside S's: the commissions on and the inflation at 0, and the female
# revised vintage heavier than the issue one, on every row of the splice (T2's rule,
# USLIB-SEC-PLAN.md §5.2).  No shipped point reads the female revised vintage, so no
# shipped point's numbers move but by the commissions.
SPLICE_EDITS = {EXPENSE: _commissions_on, MORT: _heavy_rates, ANCHOR: _heavy_anchors}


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
N_SWITCH = {p: 12 * (int(r["annuity_start_age"]) - int(r["issue_age"])
                     + int(r["holiday_years"])) for p, r in S_ROWS.iterrows()}
COVER = {p: (N_SWITCH[p] + 12 * int(r["payout_term_y"]) if r["payout_form"] == "certain"
             else 12 * (OMEGA - int(r["issue_age"]) + 1)) for p, r in S_ROWS.iterrows()}
GUARANTEE = {p: N_SWITCH[p] + 12 * int(r["guar_term_y"]) for p, r in S_ROWS.iterrows()}

# T2's months for S's points (KRLIB-SEC-PLAN.md §6.8, *Splice months*): every event of their
# frames.  The anchor: its second month; the first anniversary; the ladder's step from 1.25%
# to 1.00% at 60; the 계약체결비용's end at 84; the ladder's last step and the 1.5% lapse at
# 120; 납입완료 at 240; the last surrender month, the 연금개시일 and the first payout month,
# 299 to 301; the guarantee's end, 419 to 421; and the terminal year's spread, 959, 960, 965
# and 971.  The other points at their own events, each named in §6.8.
POINT_MTHS = {
    1: (1, 11, 12, 13, 59, 60, 61, 83, 84, 85, 119, 120, 121, 239, 240, 241, 299, 300, 301,
        419, 420, 421, 959, 960, 965, 971),
    2: (100, 300, 301, 420, 500),
    3: (1, 239, 240, 241, 479, 480, 481, 911),
    4: (239, 240, 241, 419, 420, 421, 600, 659),
    5: (119, 120, 121, 359, 360, 361, 479),
    6: (1, 12, 59, 60, 61, 120, 239),
    7: (150, 299, 300, 301, 500, 971),
    8: (6, 11, 12, 13, 30, 48, 59, 60, 61, 84, 239, 240, 299, 300, 301),
    9: (95, 96, 97, 100, 119, 120, 121, 179, 180, 181, 200, 263, 264, 265, 323, 324, 325,
        443, 444, 445, 971),
}

# Each variant's months, the events it is there for: the draw and the dividends with every
# module on; the charge at its cap and its run-off; the holiday and the switch of the
# certain form deferred by it; the floor credited and struck; the ratchet decided in the
# money and in payment on it; the 20-year guarantee's end; the longest cover's switch and
# its last month; the longest deferral's holiday, switch and last month; the hybrid's 3.5%
# end on the certain form; and on the three other points with every module on, the draw and
# the switch, the loan and the dividends netted there; the female annuitant younger than
# the law's setback, at 1, 12 and its last month below it, 47, and the ratchet decided at
# its switch, 660; and the ratchet on the certain form at its draw, its switch a holiday
# deferred and in payment.  Variant 24 is restated by the every-state test alone.
VARIANT_MTHS = {10: (1, 12, 61, 179, 180, 181, 240, 299, 300, 301),
                11: (1, 12, 24, 48, 60, 61),
                12: (95, 96, 120, 239, 264, 443, 444, 445, 683),
                13: (30, 60, 120, 300, 301),
                14: (120, 299, 300, 301, 420, 971),
                15: (300, 301, 539, 540, 541),
                16: (1, 659, 660, 661, 780, 1451),
                17: (96, 131, 132, 995, 996, 997, 1451),
                18: (30, 59, 60, 61, 420, 421),
                19: (179, 180, 181, 239, 240, 241),
                20: (180, 181, 419, 420, 421),
                21: (180, 181, 359, 360, 361),
                22: (1, 12, 47, 48, 660, 661),
                23: (180, 200, 431, 432, 433, 600)}

# T3's months: issued one month on, which puts the policy anniversaries a month off the
# valuation years, and twelve, which puts them back on; and later, more than a year after
# the valuation date and at the horizon itself (USLIB-SEC-PLAN.md §7.1, *Record — M14*,
# *Splice grid*).
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((8, 13), (9, 25), (16, 120))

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
    ("derived", 1, 84): "the gyeyak chegyeol biyong's end in month 0",
    ("derived", 1, 240): "napip wallyo in month 0",
    ("derived", 1, 299): "the last surrender month, paid CV(300)",
    ("derived", 1, 300): "the yeongeum gaesiil in month 0, B struck from the opening fund",
    ("derived", 1, 301): "in payment inside the guarantee, B and L(n) carried",
    ("derived", 1, 420): "the first month past the guarantee, the ratio from t = 0",
    ("derived", 1, 965): "the terminal year's spread",
    ("derived", 2, 301): "the female life form in payment",
    ("derived", 3, 240): "no gap: napip wallyo and the switch at once",
    ("derived", 3, 481): "past a 20-year guarantee",
    ("derived", 4, 421): "the certain form in payment",
    ("derived", 4, 659): "the certain form's last instalment, the maturity at t = 0",
    ("derived", 5, 361): "the certain form with the yeongeum suryeong hando binding",
    ("derived", 6, 12): "the floor scenario credited at the ladder's 1.25%",
    ("derived", 6, 60): "the 100.1% floor binding at the switch in month 0",
    ("derived", 8, 30): "inside the hybrid's 3.5% and the haeyak gongjeaek's run-off",
    ("derived", 9, 100): "in the napip yuye",
    ("derived", 9, 180): "the loan's draw in month 0",
    ("derived", 9, 200): "the loan and the dividends carried",
    ("derived", 9, 324): "the switch with the loan and dividends netted, no floor",
    ("derived", 9, 325): "in payment on the ratchet, the vintage struck carried",
    ("derived", 11, 12): "the haeyak gongjeaek at its byeolpyo 14 cap",
    ("derived", 12, 444): "the certain form at a switch a holiday deferred",
    ("derived", 14, 300): "the ratchet in the money, decided at t = 0",
    ("derived", 14, 301): "in payment on the revised vintage the ratchet struck",
    ("derived", 15, 540): "the commencement vintage at its 20-year guarantee's end",
    ("derived", 16, 660): "the longest cover at its switch",
    ("derived", 17, 996): "the longest deferral at its switch",
    ("derived", 22, 12): "the law's age at its floor, a female annuitant aged 1",
    ("derived", 23, 600): "the ratchet on the certain form in payment",
}
CORE_FUTURES = {
    (1, 1): "issued a month off the valuation anniversaries",
    (1, 12): "issued on them, a year on",
    (8, 13): "the hybrid path re-based, more than a year on",
    (9, 25): "every module, two years on",
    (16, 120): "the longest cover, issued at the horizon",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("KRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "KRLIB_SEC_FULL=1 (KRLIB-SEC-PLAN.md KR6)"))

# The tests below that would run over every committed point run the core's by default and
# the rest on the full grid (GRIDS), as Term's module's do, so that the default run stays
# within KR6's five minutes: the anchor in force 84 months, its premiums, deaths and
# surrenders on the books; the every-module point carrying its loan and dividends; the
# anchor in payment inside its guarantee; the 10-year certain point in payment, its last
# instalment a maturity; and the every-module point issued 25 months on, its acquisition,
# its holiday and its loan's draw in the frame; each by what it is (CORE_POINTS, below the
# helpers).
CORE_ROWS = (("derived", 1, 84), ("derived", 9, 200), ("derived", 1, 301),
             ("derived", 5, 361), ("future", 9, -25))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# The cells T2 skips beyond T1's, which already drops result_pols as a whole and
# rate_scenario, each with its reason.  proj_len counts from the valuation date on SEC and
# from issue on S, so it differs by d by design; frame_mismatches asserts what it must get
# right, that both frames end at the same instant.  On a row valued after its 연금개시일,
# the five quantities struck there from the deferral's state, which no cell reads after it,
# are NaN, the point carrying no fund to strike them from, where S's are numbers; the
# annuity they struck and its 평가액 are columns, which annuity_amount_pp and
# annuity_fund_net_pp, compared, read.  And the dividends, NaN there, whose compounding past
# the switch S keeps and nothing reads (KRLIB-SEC-PLAN.md §6.8, *Decided* 4).  Each test
# compares result_pols column by column instead.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}
STRUCK = frozenset({"annuity_fund_pp", "min_fund_pp", "annuity_due_factor",
                    "annuity_due_certain_factor", "annuity_due_factor_on", "div_acc_pp"})
FUTURE_EXEMPT = SPLICE_EXEMPT

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals, held at a floor of their own and every other cell at none (_compare).  Each
# floor is a tenth of its check's own tolerance, at least ten times above the largest
# parting of the two models' residuals the full grid measures, so that the two conditions
# do not part (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, as refined), the model
# reading its inputs with the family's default parser:
# - the money residual, check_net_cf_resid, whose check holds it to roll_fwd_tol times the
#   annual premium times the count, 1e-10 of it: MONEY_FLOOR, 1e-11 of the annual premium,
#   prem_pp(), where the full grid's 212 rows part from S by at most 1.7e-17 of it;
# - the count's residual, check_pols_roll_fwd_resid, held by its check to roll_fwd_tol,
#   1e-10, times max(policy_count(), 1): ABSOLUTE_FLOOR, 1e-11, where the rows part by at
#   most 1.1e-19.
# Neither tolerance scales with a month's own amounts, the premium and the count being the
# point's over its frame, so each floor is one figure for the frame, not one a month.  The
# fund's, the surrender value's and the guaranteed instalments' residuals are exact zeros in
# both models, each computing its two sides with the same operations on the same operands,
# and are compared with every other cell, at no floor.  Each floor is held in one place, so
# that a change of the rule is one line here, and a test holds each to the rule and to the
# partings above (test_each_residual_floor_sits_inside_its_check_s_tolerance).
ABSOLUTE_RESIDUALS = frozenset({"check_pols_roll_fwd_resid"})
MONEY_RESIDUALS = frozenset({"check_net_cf_resid"})
RESIDUALS = ABSOLUTE_RESIDUALS | MONEY_RESIDUALS
ABSOLUTE_FLOOR = 1e-11
MONEY_FLOOR = 1e-11


def test_each_residual_floor_sits_inside_its_check_s_tolerance():
    """Each residual's floor is at most a tenth of its check's tolerance and at least ten
    times the largest parting of the two models' residuals its comment records
    (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, as refined and extended; M20's
    review, finding 7).

    ``check_net_cf`` holds the money residual to ``roll_fwd_tol`` times ``max(1, P)``
    times ``max(policy_count(), 1)``, and :data:`MONEY_FLOOR` is a share of the twin's
    annual premium, which counts one contract; ``check_pols_roll_fwd`` holds the count's to
    ``roll_fwd_tol`` times ``max(policy_count(), 1)``, and :data:`ABSOLUTE_FLOOR` is
    absolute: so each floor sits ten times inside ``roll_fwd_tol``, read from the model's
    source, and ten times above the parting the comment above :data:`RESIDUALS` records,
    read from it, so that a residual parting from S's by less than its check can see is
    still compared and no residual the models compute alike is failed.  A floor at or
    above its tolerance would compare nothing the check's bool does not, and a floor
    loosens a comparison, failing nothing: only this holds it.
    """
    source = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    tol = float(re.search(r"^roll_fwd_tol = (\S+)$", source, re.MULTILINE).group(1))
    assert tol == 1e-10, tol
    module = pathlib.Path(__file__).read_text(encoding="utf-8")
    block = module[module.index("# The S cells whose exact value is 0"):
                   module.index("ABSOLUTE_RESIDUALS = frozenset(")]
    comment = " ".join(line.lstrip("# ") for line in block.splitlines())
    money = re.search(r"MONEY_FLOOR, ([\d.e-]+) of the annual premium, prem_pp\(\), where "
                      r"the full grid's [\d,]+ rows part from S by at most ([\d.e-]+) of it",
                      comment)
    count = re.search(r"ABSOLUTE_FLOOR, ([\d.e-]+), where the rows part by at most "
                      r"([\d.e-]+)\.", comment)
    assert money and count, comment
    for name, floor, found in (("MONEY_FLOOR", MONEY_FLOOR, money),
                               ("ABSOLUTE_FLOOR", ABSOLUTE_FLOOR, count)):
        stated, parting = (float(x) for x in found.groups())
        assert floor == stated, (name, floor, stated)
        assert floor * 10.0 <= tol * (1.0 + 1e-12), (name, floor, tol)
        assert floor >= 10.0 * parting, (name, floor, parting)

# The rates and the reads keyed by an attained age or a policy year, none of which may be
# evaluated before issue (R1, D4), though each answers 0 there.
DECREMENT_RATES = ("mort_rate", "mort_rate_mth", "lapse_rate", "lapse_rate_mth")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a
# rate, a probability, a clock or a flag, and must not move when the count does; of
# result_pols' columns, the counts (RESULT_POLS_COUNTED) scale and the rest do not.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at", "pols_death",
    "pols_lapse", "pols_maturity", "premiums", "claims", "expenses", "claim_expenses",
    "commissions", "policy_loans", "net_cf", "check_net_cf_resid",
    "check_pols_roll_fwd_resid", "result_cf", "result_pols"})
RESULT_POLS_COUNTED = ("pols_if", "pols_new_biz", "pols_death", "pols_lapse",
                       "pols_maturity")

# result_pols' columns, in its order: the count, the new business within it, the
# annuitant's survival, the month's decrements, the rates applied, and the per-policy
# amounts.
RESULT_POLS = ["pols_if", "pols_new_biz", "lives_if", "pols_death", "pols_lapse",
               "pols_maturity", "mort_rate_mth", "lapse_rate_mth", "credit_rate",
               "cum_prem_pp", "av_pp", "cv_pp", "loan_pp"]
OUTFLOWS = ("pols_death", "pols_lapse", "pols_maturity")

# The count's four timings, BEF_NB the one running in force adds; the fund's three
# instants; and the kinds, in result_cf's order.
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
INSTANTS = ("BEF_PREM", "AFT_PREM", "AFT_INT")
KINDS = ("ANNUITY", "DEATH", "LAPSE")

# What each cell holds outside cover, before issue and from the month the frame has ended,
# as its docstring says: no flow, no rate read at an age or a policy year the contract does
# not have, no fund, no charge.  The type is part of the value.  The guard test also calls
# pols_if_at at each timing, 0.0 outside cover, the fund at each instant, 0.0, and claims
# at each kind, 0.0; the rates the frame reads, 0 before issue alone (BEFORE_ISSUE); and the
# survival and the premiums paid, 0 before issue and, at t = proj_len(), the state the frame
# closes on, a number (ON_THE_BOOKS; the guard test asserts each side).
OUTSIDE_COVER = {
    "is_active": False, "acq_charge_rate": 0.0, "maint_charge_rate": 0.0,
    "mort_rate_base": 0.0, "mort_rate": 0.0, "mort_rate_mth": 0.0, "lapse_rate": 0.0,
    "lapse_rate_mth": 0.0, "on_holiday": False, "prem_paying": False,
    "prem_to_av_pp": 0.0, "charge_from_av_pp": 0.0, "av_pp": 0.0, "surr_chg_pp": 0.0,
    "cv_pp": 0.0, "cv_pp_net": 0.0, "db_pp": 0.0, "db_pp_net": 0.0, "loan_pp": 0.0,
    "div_credit_pp": 0.0, "annuity_pp": 0.0, "pols_if": 0.0, "pols_new_biz": 0.0,
    "pols_death": 0.0, "pols_lapse": 0.0, "pols_maturity": 0.0, "premiums": 0.0,
    "claim_expenses": 0.0, "expenses": 0.0, "commissions": 0.0, "policy_loans": 0.0,
    "net_cf": 0.0, "tax_credit_pp": 0.0, "surr_tax_pp": 0.0, "pension_tax_rate": 0.0,
    "annuity_tax_pp": 0.0, "annuity_year_no": 0, "annuity_limit_pp": 0.0,
    "check_pols_roll_fwd_resid": 0.0, "check_av_roll_fwd_resid": 0.0,
    "check_cv_floor_resid": 0.0, "check_min_fund_resid": 0.0,
    "check_annuity_total_resid": 0.0, "check_annuity_limit_resid": 0.0,
    "check_mort_law_resid": 0.0, "check_net_cf_resid": 0.0}

# The rates the frame of a ratchet point reads at its 연금개시일, which answer 0 before issue
# without asking is_active (Projection.end_mth), and a path's or a ladder's rate from the
# frame's end on; and the dividends, 0 before issue and S's compounding, or a blank's NaN,
# from it.
BEFORE_ISSUE = {"decl_rate": 0.0, "min_guar_rate": 0.0, "credit_rate": 0.0,
                "credit_rate_mth": 0.0, "div_acc_pp": 0.0}

# The cells on the books, each 0 before issue and a number at the frame's closing time.
ON_THE_BOOKS = ("lives_if", "cum_prem_pp")

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract, keyed by a policy year or an attained age the contract does not have there.
IN_COVER_ONLY = ("policy_year", "age")

# The opening state, in the table's order, and the cells running in force adds to
# Pension_KR_S's, each of which the symbol map must name.
STATE = ("lives_if_init", "cum_prem_pp_init", "av_pp_init", "loan_pp_init",
         "div_acc_pp_init", "annuity_amount_pp_init", "annuity_fund_net_pp_init",
         "surv_to_payout_init", "mort_table_struck")
BASIS = ("mort_table_issue", "guar_ladder", "decl_path_id")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "is_active",
             "end_mth", "switch_mth", "pols_new_biz", "lives_if_base",
             "acq_charge_rate_pm", "maint_charge_rate_pm", *STATE, *BASIS,
             # the C step's (M20): the label read by value, the decodes and the table's row
             "point_id", "sex_code", "is_life_form", "vintage_code", "lapse_basis_code",
             "path_code", "ladder_code", "mort_table_struck_code", "mort_row")

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached; but a point valued in
# its deferral first reads its fund, its premiums paid and its survival at the 연금개시일
# ahead of the month that asks, the annuity's amount read in the first payout month, as
# Pension_KR_S's are: so the limit is the longest deferral on the books plus the cells
# above its chain, S point 4's twin's 420 months from the valuation date.  A backward
# recursion over a frame, through t + 1, opens a chain as long as the frame, 972 months on
# the anchor.
CALL_DEPTH = 440

# The reads beyond t + 1 the model makes, as (reader, cell read): the 연금수령한도's residual,
# which sums the policy year's twelve instalments from its anniversary, t to t + 11, as
# Pension_KR_S's does.  The rules test admits no other.
LOOK_AHEAD = frozenset({("check_annuity_limit_resid", "annuity_pp")})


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
    """The argument that selects timing, instant, kind or table ``label``: the model's int
    Reference of that name where it has one, as at stage ``"EC"``, else the string, as S
    takes it; a table's key, ``annuitant_issue`` or ``annuitant_revised``, is its code's
    name in capitals."""
    name = label.upper() if label.startswith("annuitant_") else label
    value = proj.refs.get(name) if name in proj.refs else None
    return value if isinstance(value, int) and not isinstance(value, bool) else label


def _table_key(proj, table=None):
    """The key ``Pension_KR_S`` names table ``table`` by, by default the point's
    ``mort_table_name()``: the code itself where it is text, as S's is; on this model
    ``ANNUITANT_ISSUE`` the point's own issue table, ``mort_table_issue()``, and
    ``ANNUITANT_REVISED`` ``annuitant_revised`` (USLIB-SEC-PLAN.md R10)."""
    table = proj.mort_table_name() if table is None else table
    if isinstance(table, str):
        return table
    if table == proj.refs["ANNUITANT_ISSUE"]:
        return proj.mort_table_issue()
    assert table == proj.refs["ANNUITANT_REVISED"], table
    return "annuitant_revised"


def _committed():
    """The committed SEC table as the file holds it, unvalidated, indexed by point_id."""
    return pd.read_csv(model_path(SEC).parent / TABLE, index_col="point_id")


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is read,
# not how a flow is made: the anchor in force 84 months, whose frame reads the mortality,
# the lapse bands, the path and the ladder, and the every-module point issued 25 months on,
# whose duration_mth is below 0.  The full grid compares the rest.
KEYED_POINTS = CORE_POINTS[0], CORE_POINTS[4]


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
    """Pension_KR_SEC read from a copy whose SEC table is ``edit(_committed())``."""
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


# The cells of Pension_KR_S no report or check reads, and the codes of its coded cells none
# reaches, which the shared sweep therefore leaves uncached, so that T2 and T3 would compare
# them nowhere (KRLIB-SEC-PLAN.md §6.8, *C*, *Never reached*; §6.9's review, finding 2):
# the policy year, the two premium items no formula reads, the count at BEF_DECR and the
# fund at BEF_PREM.  _sweep_s evaluates each over the frame in cover, a cell of no argument
# once.
STATEMENT_CELLS = (("policy_year", ()), ("prem_freq", None), ("prem_int_rate", None),
                   ("pols_if_at", ("BEF_DECR",)), ("av_pp_at", ("BEF_PREM",)))


def _sweep_s(proj):
    """Evaluate on an S point what the splice compares: the sweep, its three reports and
    its nine checks (:func:`kr_sec_support.sweep`), and the :data:`STATEMENT_CELLS` over
    the frame in cover from ``t = 0``, each code through :func:`_code`; this module's one S
    sweep, so that a test that adds a cell here adds it everywhere."""
    sweep(proj)
    for name, extra in STATEMENT_CELLS:
        if extra is None:
            proj.cells[name]()
            continue
        for t in range(proj.proj_len()):
            proj.cells[name](t, *(_code(proj, code) for code in extra))


def _mismatches(s_proj, sec_proj, **kwargs):
    """:func:`kr_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`kr_sec_support.codes`, which map S's timing, instant
    and kind strings to the int codes the C step will give them, ``{}`` at stage ``"E"``,
    and the spec's ``twin_arg_map``, ``None`` at stage ``"E"``.  Every comparison of a row
    with S goes through here, so each takes the C step's codes and map when they come
    (USLIB-SEC-PLAN.md §7.1, *Record -- M14*, *Carried into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=SPEC.twin_arg_map, **kwargs)


REPORTS = ("result_cf", "result_pols", "result_tax")


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in three passes.

    First the frames, each of S's three reports, ``result_cf`` over ``columns`` or every
    column both hold, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock (:func:`_mismatches`); on a
    row valued after its 연금개시일, the quantities struck there, :data:`STRUCK`, NaN by
    design, are left out.  Both to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md
    §5.2, T2, precised at M11): a floor of 1e-9 passes an error of 1% in any value below
    1e-7, and the anchor's count falls below 1e-7 in its terminal year.  Then the residuals
    alone, each a rounding about 0 whose exact value is 0: :data:`ABSOLUTE_RESIDUALS` at
    the floor :data:`ABSOLUTE_FLOOR`, and :data:`MONEY_RESIDUALS` at :data:`MONEY_FLOOR` of
    the annual premium.  Returns the mismatch lines, empty when the row is S's.
    """
    if month > s_proj.annuitisation_t():
        exempt = exempt | STRUCK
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
    return found + _mismatches(s_proj, sec_proj, t_offset=month,
                               exempt=exempt | (set(s_proj.cells) - MONEY_RESIDUALS),
                               atol=MONEY_FLOOR * s_proj.prem_pp())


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
    pytest still holds the model while the fixture's teardown runs.  The keys are the
    ItemSpaces' own, not the table's, so that a model whose ``Data`` refused its table is
    released too.
    """
    for key in list(model.Projection.itemspaces):
        _release(model, key)


def _freeze():
    """Collect what is garbage, then freeze everything still alive out of the collector.

    Each fixture that sweeps a model calls this once its sweep is done, and the splice's S
    once more for each point it sweeps (:func:`_swept`), so that the collections after it
    no longer scan the objects a swept model holds.  :func:`_collector` undoes the freezes
    as the module ends; a fixture that closes its models before then releases their points
    first (:func:`_release_all`).
    """
    gc.collect()
    gc.freeze()


@pytest.fixture(scope="module", autouse=True)
def _collector():
    """Undo, as the module ends, the freezes its fixtures made (:func:`_freeze`)."""
    yield
    gc.unfreeze()
    gc.collect()


@pytest.fixture(scope="module")
def sec_read():
    """Pension_KR_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(500)`` on the twin of S point 1, and the
    keys that call leaves in ``duration_mth`` are kept.  Then every committed point is swept
    (:func:`kr_sec_support.sweep`: ``result_cf``, the other reports and the checks), in
    table order and each column in ascending ``t``, under a recursion limit lowered to
    :data:`CALL_DEPTH`, and whatever that raises is kept, point by point, rather than
    raised.  So the record says what a cold model does, which the clock and depth test
    asserts (D3, R2), and every test on the committed model reads a model already swept.
    Returns ``(model, record)``.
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
    """Pension_KR_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """Pension_KR_S read in place, as committed, with every point swept.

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
    whose expense, mortality and anchor tables are :data:`SPLICE_EDITS`'.  SEC runs on the
    same assumption tables, and on a model point table and two companions of its own, built
    by the generator from the registered spec with its rows replaced by the cases this run
    selects, the core or the full grid (:func:`_selected`), out of this S model, so each row
    opens with the state of the very run it is compared with, on its own path re-based to
    its month.  No Reference is set: the model's References are the contract's bounds and
    the tolerance, which move no number of a frame it accepts.  Each S point is swept by the
    first case that compares a row of it (:func:`_swept`), and stays swept, frozen out of
    the collector; each SEC row is projected by the case that compares it and released once
    compared (:func:`_settle`).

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
    assert set(companions) == {PATHS, LADDERS}
    sec_folder = _sec_inputs(root / "sec", table, {**SPLICE_EDITS, **companions})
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


def _whole_premium_charged(table):
    """The pricing table with the 계약체결비용 and the 계약관리비용 at 0.5 each, the whole
    기본보험료 charged, as :data:`TABLE_EDGES` reads them."""
    return _then(_written("value", 0.5, _key_is("item", "acq_charge_rate")),
                 _written("value", 0.5, _key_is("item", "maint_charge_rate")))(table)


# The rows of S point 8, the 해약공제액's point, that :func:`capped` restates: inside the
# run-off, where the 해약공제액 its rate gives is above 0.
CAPPED_MTHS = (12, 30)


@pytest.fixture(scope="class")
def capped(tmp_path_factory):
    """S and SEC on the splice's tables with the whole 기본보험료 charged, S point 8 alone
    and its rows at :data:`CAPPED_MTHS`: ``(s, sec, table)``.

    The statutory cap, ``max(0, gross - deduct)``, binds at its floor only where the
    loading outweighs the premium, which the charges at 0.5 and 0.5 make so, and no splice
    row reaches it on the splice's tables; so a pair of rows holds it, compared with S as
    T2 compares a row, as the loan's cap is held, and the reach test reads them beside the
    core.  Scoped to :class:`TestTheSplice`, both models closed as the class ends.
    """
    root = tmp_path_factory.mktemp("capped")
    edits = {**SPLICE_EDITS, PRICING: _whole_premium_charged}
    s = mx.read_model(temp_inputs(root / "s", model_path(TWIN),
                                  model_points=_s_table().loc[[8]], edits=edits),
                      name=_name("s_floored"))
    try:
        spec = dataclasses.replace(SPEC, derived=tuple((8, d) for d in CAPPED_MTHS),
                                   future=())
        table, companions = build_sec_table(spec, s)
        table = table[table["row_kind"] == "derived"]
        sec = mx.read_model(_sec_inputs(root / "sec", table, {**edits, **companions}),
                            name=_name("sec_floored"))
        try:
            yield s, sec, table
        finally:
            _release_all(sec)
            sec.close()
    finally:
        _release_all(s)
        s.close()


# The splice's S points swept so far, as (model name, S point) (_swept).
_SWEPT = set()


def _swept(model, s_point):
    """The ItemSpace of S point ``s_point`` in ``model``, the splice's S, swept.

    The first case to ask for a point sweeps it (:func:`_sweep_s`), and the heap is then
    frozen out of the collector (:func:`_freeze`), so that the point stays swept for every
    case after it and the collections its rows trigger do not scan it.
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


def _in_deferral(x, t):
    """Whether month ``t`` of row ``x`` is in cover before its 연금개시일."""
    return 0 <= x.duration_mth(t) < x.annuitisation_t() and x.is_active(t)


def _in_payout(x, t):
    """Whether month ``t`` of row ``x`` is in cover from its 연금개시일."""
    return x.duration_mth(t) >= x.annuitisation_t() and x.is_active(t)


def _guaranteed(x, t):
    """Whether month ``t`` of row ``x`` is inside its certain period or its
    보증지급기간."""
    years = x.payout_term_y() if x.payout_form() == "certain" else x.guar_term_y()
    return _in_payout(x, t) and x.duration_mth(t) - x.annuitisation_t() < 12 * years


def _at_switch(x, t):
    """Whether month ``t`` of row ``x`` is its 연금개시일."""
    return x.duration_mth(t) == x.annuitisation_t()


def _anniversary_in_payout(x, t):
    """Whether month ``t`` of row ``x`` is an anniversary of its 연금개시일 in cover, where
    the 연금수령한도 is read."""
    return _in_payout(x, t) and (x.duration_mth(t) - x.annuitisation_t()) % 12 == 0


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use and
# each event at t = 0.  Later in the frame, every branch and both sides of each min and max
# the full grid reaches: the credited rate at the 공시이율 and at the floor, the 100.1%
# floor binding and not, and withdrawn, the 해약공제액 running off, at its cap and run off,
# the surrender value at the fund less the charge and at its floor, the ratchet in and out
# of the money, a death and a surrender in the deferral, each payout count's branch, the
# 연금수령한도 binding and disapplied, the withholding's bands, a holiday's charges, the
# paid-up charge, a dividend declared, the loan drawn and below its cap, the terminal year's
# spread, and the acquisition of an issue.
AT_VALUATION = {
    "a fund carried": lambda x: (
        0 < x.duration_mth_init() <= x.annuitisation_t() and x.av_pp_init() > 0.0),
    "the premiums paid carried": lambda x: (
        x.duration_mth_init() > 0 and x.cum_prem_pp_init() > 0.0),
    "a survival below 1 carried": lambda x: (
        x.duration_mth_init() > 0 and x.lives_if_init() < 1.0),
    "a loan carried": lambda x: (
        x.loan_on() and x.duration_mth_init() <= x.annuitisation_t()
        and x.duration_mth_init() > 12 * int(x.pricing_basis("loan_draw_year"))),
    "dividends carried": lambda x: (
        x.par() and 0 < x.duration_mth_init() <= x.annuitisation_t()
        and x.div_acc_pp_init() > 0.0),
    "an annuity in payment carried": lambda x: (
        x.duration_mth_init() > x.annuitisation_t()),
    "the survival to the switch carried": lambda x: (
        x.payout_form() == "life_guar"
        and x.annuitisation_t() < x.duration_mth_init()
        < x.annuitisation_t() + 12 * x.guar_term_y()),
    "a life form valued past its guarantee": lambda x: (
        x.payout_form() == "life_guar"
        and x.duration_mth_init() >= x.annuitisation_t() + 12 * x.guar_term_y()),
    "a vintage struck carried": lambda x: (
        x.mort_vintage() == "ratchet" and x.payout_form() == "life_guar"
        and x.duration_mth_init() > x.annuitisation_t()),
    "the ratchet on the certain form in payment": lambda x: (
        x.mort_vintage() == "ratchet" and x.payout_form() == "certain"
        and x.duration_mth_init() > x.annuitisation_t()),
    "a struck vintage other than the issue table": lambda x: (
        x.mort_vintage() == "ratchet" and x.payout_form() == "life_guar"
        and x.duration_mth_init() > x.annuitisation_t()
        and x.mort_table_struck() != x.mort_table_issue()),
    "a premium at t = 0": lambda x: x.premiums(0) > 0.0,
    "napip wallyo at t = 0": lambda x: (
        x.duration_mth_init() == x.prem_end_t() > 0),
    "the switch at t = 0": lambda x: x.duration_mth_init() == x.annuitisation_t(),
    "the gyeyak chegyeol biyong's end at t = 0": lambda x: (
        x.duration_mth_init() == 12 * int(x.pricing_basis("acq_charge_years"))),
    "the draw at t = 0": lambda x: (
        x.loan_on()
        and x.duration_mth_init() == 12 * int(x.pricing_basis("loan_draw_year"))),
    "a napip yuye at t = 0": lambda x: x.on_holiday(0),
    "an instalment at t = 0": lambda x: x.annuity_pp(0) > 0.0,
    "the frame's last month at t = 0": lambda x: x.proj_len() == 1,
}
IN_FRAME = {
    "the credited rate at the gongsi iyul": lambda x, t: (
        _in_deferral(x, t) and x.credit_rate(t) == x.decl_rate(t) > x.min_guar_rate(t)),
    "the credited rate at the floor": lambda x, t: (
        _in_deferral(x, t) and x.credit_rate(t) == x.min_guar_rate(t) > x.decl_rate(t)),
    "the 100.1% floor binding": lambda x, t: (
        _at_switch(x, t) and x.min_fund_on()
        and x.min_fund_pp() > x.av_pp(t) and x.annuity_fund_pp() == x.min_fund_pp()),
    "the 100.1% floor not binding": lambda x, t: (
        _at_switch(x, t) and x.min_fund_on() and x.av_pp(t) >= x.min_fund_pp()),
    "the 100.1% floor withdrawn": lambda x, t: (
        _at_switch(x, t) and not x.min_fund_on()),
    "the haeyak gongjeaek running off": lambda x, t: (
        _in_deferral(x, t) and 0.0 < x.surr_chg_pp(t) < x.surr_chg_cap_pp()),
    "the haeyak gongjeaek at its cap": lambda x, t: (
        _in_deferral(x, t) and 0.0 < x.surr_chg_pp(t) == x.surr_chg_cap_pp()),
    "the haeyak gongjeaek run off": lambda x, t: (
        _in_deferral(x, t) and x.surr_chg_rate() > 0.0 and x.surr_chg_pp(t) == 0.0),
    "the surrender value at the fund less the charge": lambda x, t: (
        _in_deferral(x, t) and x.cv_pp(t) > 0.0),
    "the surrender value at its floor": lambda x, t: (
        _in_deferral(x, t) and x.av_pp(t) - x.surr_chg_pp(t) < 0.0 == x.cv_pp(t)),
    "the ratchet in the money": lambda x, t: (
        _at_switch(x, t) and x.mort_vintage() == "ratchet"
        and x.payout_form() == "life_guar"
        and _table_key(x) != x.mort_table_issue()),
    "the ratchet out of the money": lambda x, t: (
        _at_switch(x, t) and x.mort_vintage() == "ratchet"
        and x.payout_form() == "life_guar"
        and _table_key(x) == x.mort_table_issue()),
    "the law's age at its floor": lambda x, t: (
        x.is_active(t) and x.age(t) < x.mort_anchor(x.mort_table_name(), "age_setback")),
    "the statutory cap at its floor": lambda x, t: (
        _in_deferral(x, t) and x.surr_chg_rate() > 0.0 and x.surr_chg_cap_pp() == 0.0),
    "a death in the deferral": lambda x, t: (
        _in_deferral(x, t) and x.pols_death(t) > 0.0),
    "a surrender in the deferral": lambda x, t: (
        _in_deferral(x, t) and x.pols_lapse(t) > 0.0),
    "an instalment inside the guarantee": lambda x, t: (
        _guaranteed(x, t) and x.annuity_pp(t) > 0.0),
    "the guarantee's dead leaving": lambda x, t: (
        x.payout_form() == "life_guar" and x.is_active(t)
        and x.duration_mth(t) == x.annuitisation_t() + 12 * x.guar_term_y() - 1
        and x.pols_death(t) > 0.0),
    "a death past the guarantee": lambda x, t: (
        x.payout_form() == "life_guar" and x.is_active(t)
        and x.duration_mth(t) >= x.annuitisation_t() + 12 * x.guar_term_y()
        and x.pols_death(t) > 0.0),
    "the certain form's last instalment": lambda x, t: x.pols_maturity(t) > 0.0,
    "the yeongeum suryeong hando binding": lambda x, t: (
        _anniversary_in_payout(x, t)
        and x.annuity_year_no(t) < x.tax_basis("limit_denominator_base")),
    "the yeongeum suryeong hando disapplied": lambda x, t: (
        _anniversary_in_payout(x, t)
        and x.annuity_year_no(t) >= x.tax_basis("limit_denominator_base")),
    "the withholding under 70": lambda x, t: (
        _in_payout(x, t) and x.payout_form() == "certain" and x.age(t) < 70),
    "the withholding from 70 to 79": lambda x, t: (
        _in_payout(x, t) and x.payout_form() == "certain" and 70 <= x.age(t) < 80),
    "the withholding from 80": lambda x, t: (
        _in_payout(x, t) and x.payout_form() == "certain" and x.age(t) >= 80),
    "a napip yuye's charges from the fund": lambda x, t: (
        x.on_holiday(t) and x.charge_from_av_pp(t) > 0.0),
    "the paid-up charge from the fund": lambda x, t: (
        _in_deferral(x, t) and not x.on_holiday(t) and x.charge_from_av_pp(t) > 0.0),
    "a chuga napip": lambda x, t: x.prem_paying(t) and x.addl_prem_pp() > 0.0,
    "a dividend declared": lambda x, t: x.div_credit_pp(t) > 0.0,
    "the loan drawn": lambda x, t: x.policy_loans(t) > 0.0,
    "the loan below its cap": lambda x, t: (
        _in_deferral(x, t) and x.loan_pp(t) > 0.0 and x.loan_pp(t) < x.cv_pp(t)
        and x.duration_mth(t) > 12 * int(x.pricing_basis("loan_draw_year"))),
    "the terminal year's spread": lambda x, t: (
        x.is_active(t) and x.mort_rate(t) >= 1.0 and x.pols_if(t) > 0.0),
    "a commission at issue": lambda x, t: (
        x.pols_new_biz(t) > 0.0 and x.commissions(t) > 0.0),
    "a renewal commission": lambda x, t: (
        x.pols_new_biz(t) == 0.0 and x.commissions(t) > 0.0),
    "an acquisition expense": lambda x, t: x.pols_new_biz(t) > 0.0,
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


def _pricing_item(item, value):
    """An edit of the pricing table writing ``value`` as ``item``."""
    return lambda t: t.assign(value=t["value"].where(t["item"] != item, value))


# The every-state test's sets beside the splice's tables, as (tag, the tables' edits, the S
# points restated, the side of the 연금개시일 the default run restates them on, what the
# rows must hold): an annuity charge of 1 on the anchor and the 20-year certain form, an
# annuity of 0 struck on a 평가액 above 0, in payment; and a 납입유예 from issue on the
# every-module point, its fund and its dividends below 0, in the deferral.  The full grid
# restates each at every month of _every_state_months, on both sides.
EVERY_STATE_SETS = (
    ("charged", {PRICING: _pricing_item("annuity_charge_rate", 1.0)}, (1, 4),
     lambda d, n: d > n,
     lambda rows: ((rows["annuity_amount_pp_init"] == 0.0)
                   & (rows["annuity_fund_net_pp_init"] > 0.0)).any()),
    ("suspended", {PRICING: _pricing_item("holiday_start_year", 0)}, (9,),
     lambda d, n: d <= n,
     lambda rows: ((rows["av_pp_init"] < 0.0).any()
                   and (rows["div_acc_pp_init"] < 0.0).any())),
)


def _every_state_months(end, switch, paid, guarantee):
    """The S months a point whose S frame runs to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first policy year and the first anniversary; the months either side of 납입완료,
    ``paid``, the 계약체결비용's end at 84 and the loan's draw at 180; the 연금개시일 and the
    months either side of it, ``switch``, between which ``Data``'s rules of a contract in
    payment turn; the guarantee's end and either side, ``guarantee``, where the rule of the
    survival to the switch turns; and the last 13 months of the frame.  With
    ``KRLIB_SEC_FULL=1``, every month of the deferral and of the payout's first year
    besides, and every anniversary of the frame and the month before it, on which the
    policy year, the attained age, the ladder, the lapse band and the charges turn, which
    the default run leaves to the full grid so that it stays near KR6's five minutes
    (KRLIB-SEC-PLAN.md §6.8, *Record — M19*, *Departures* 24).  Each after the twin's
    month, 0, and before ``end``.
    """
    months = {*range(1, 14), *range(end - 13, end)}
    for edge in (paid, 84, 180, switch, guarantee):
        months |= {edge - 1, edge, edge + 1}
    if SEC_FULL:
        months |= {m for a in range(12, end, 12) for m in (a - 1, a)}
        months |= set(range(1, min(switch + 13, end)))
    return sorted(m for m in months if 0 < m < end)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        p = projection(s, key)
        guarantee = p.annuitisation_t() + 12 * p.guar_term_y()
        found += [(point_id, d) for d in _every_state_months(
            p.proj_len(), p.annuitisation_t(), p.prem_end_t(), guarantee)]
    return found


def _restated(root, s, states, edits):
    """The twins of ``s``'s points and a row in force at each of ``states``, ``(S point,
    month)``, built by the generator out of ``s`` into a copy of the product directory on
    the tables ``edits`` gives, with the companions the rows read: ``(folder, table)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=())
    table, companions = build_sec_table(spec, s)
    return _sec_inputs(root, table, {**edits, **companions}), table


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

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each timing, the fund at each
    instant, and ``claims`` at each kind of :data:`KINDS`, in every month before issue and
    at ``t = proj_len()``, the frame's closing time, which the roll-forward reads, against
    :data:`OUTSIDE_COVER`; the cells of :data:`BEFORE_ISSUE` before issue; the cells on
    the books, :data:`ON_THE_BOOKS`, 0.0 before issue and a number at ``t = proj_len()``,
    the state the frame closes on.  Then whether any of :data:`IN_COVER_ONLY` was evaluated
    at a month outside cover on the way, which only a fresh ItemSpace can say.  A cell that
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
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("av_pp_at", (t, _code(p, instant)), 0.0) for instant in INSTANTS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        for name, args, want in calls:
            ask(name, args, want)
    for t in range(p.t_entry()):
        for name, want in BEFORE_ISSUE.items():
            ask(name, (t,), want)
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
        """S point ``s_point`` restated in force at S month ``month``, opened with S's
        state there, reproduces S from ``month`` on (T2).

        Every S cell at every argument S cached from ``month`` on, and S's three reports,
        to 1e-9 relative and the residuals at their floors (:func:`_compare`), on the
        splice's tables: the commissions on, the inflation at 0 and the female revised
        vintage heavier than the issue one.  The row reads its own 공시이율 path, S's
        scenario re-based to ``month``, so the declared rate it is credited is S's rate of
        the same policy month; and ``decl_rate(0)`` is S's ``decl_rate(month)``.
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
            assert sec_proj.decl_rate(0) == s_proj.decl_rate(month)
            assert sec_proj.decl_path_id() == f"{s_proj.rate_scenario()}-M{month}"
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
        """S point ``s_point`` issued ``k`` months after the valuation date is S's
        projection ``k`` months on, its path S's scenario re-based to ``-k`` (T3).

        Its frames hold zeros in the ``k`` months before issue, its contracts enter as new
        business in month ``k``, and no decrement rate is evaluated before it.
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
                assert (before == 0.0).all().all(), report
            assert sec_proj.pols_new_biz(k) == sec_proj.policy_count() == 1.0
            assert sec_proj.decl_path_id() == f"{s_proj.rate_scenario()}-F{k}"
            early = {name: sorted(args[0] for args in _cached_args(sec_proj.cells[name])
                                  if args[0] < k)
                     for name in DECREMENT_RATES}
            assert not any(early.values()), f"rates evaluated before issue: {early}"
        finally:
            del sec_proj
            _settle(splice_records, ("future", s_point, -k), sec, key)

    # ---------------------------------------------------------------------------
    # R1 and R2 on every splice row

    @pytest.mark.parametrize("grid", GRIDS)
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(
            self, spliced, splice_records, grid):
        """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or
        rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        On each row the reports, the checks and the full sweep are run first
        (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument.  A policy month turned into ``t`` by
          subtracting ``duration_mth_init()`` (R1a) goes negative on a point past it: the
          연금개시일 on a point in payment, which the fund, the floor and the factors struck
          there would read.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, but the 연금수령한도's year of instalments (:data:`LOOK_AHEAD`).
        * And no call of the full sweep raised.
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

    def test_the_statutory_cap_at_its_floor_continues_its_s_projection(self, capped):
        """The 해약공제액's statutory cap at its floor, 0, continues S (T2; M19's review,
        finding 8).

        On the charges at 0.5 and 0.5 the 표준해약공제액's loading outweighs the premium,
        ``gross - deduct`` is below 0 and the cap is its floor, 0, which holds the
        해약공제액 at 0 where the run-off of its rate is above 0, so that the surrender
        value is the fund.  S point 8 restated at 12 and at 30 (:func:`capped`) each
        continue S in every cell, as T2 compares a row, the cap 0 in both models.
        """
        s, sec, table = capped
        for point_id, month in zip(table["point_id"], table["source_mth"]):
            p, q = _point(sec, point_id), _point(s, 8)
            assert _compare(q, p, month, SPLICE_EXEMPT) == [], month
            assert p.surr_chg_cap_pp() == 0.0 == q.surr_chg_cap_pp()
            assert p.surr_chg_pp(0) == 0.0 < p.surr_chg_rate()
            assert p.cv_pp(0) == p.av_pp(0)
            del p, q

    def test_every_state_s_reaches_is_accepted_in_force(self, spliced, tmp_path):
        """Every state ``Pension_KR_S`` reaches is a valid opening state (T5).

        Each S point and variant of the splice, restated at the edges of its windows
        (:func:`_every_state_months`), every month of its deferral on the full grid, is
        generated into a table, on the splice's tables, and ``Data`` and ``proj_len()``
        accept every row: no rule refuses a state S reaches, and the 연금개시일 and the
        guarantee's end, where the rules of a contract in payment turn, are read either
        side.  The rows hold the states the rules are about: a fund, a loan and dividends
        carried, a survival to the switch, an annuity and a 평가액 carried, a vintage
        struck, and premiums paid that S sums off the schedule's product, variant 24's
        twelfths being inexact.  And beside the splice's tables, the sets that take S to
        the states the rules turn on (JPLIB-SEC-PLAN.md §4, *Decided at the review of
        M18*; M19's review, finding 6; :data:`EVERY_STATE_SETS`), each restated the same
        way, by default on the side of the 연금개시일 its state lies on, and each holding
        its state: an annuity charge of 1, which strikes an annuity of 0 on a 평가액 above
        0, and a 납입유예 from issue, ``holiday_start_year`` 0, which takes the fund and the
        dividends below 0.
        """
        s = spliced[0]
        reached = _states(s)
        folder, rows = _restated(tmp_path / "every", s, reached, SPLICE_EDITS)
        assert len(rows) == len(s.Data.model_point_table()) + len(reached)
        refused = _refused_in_force(folder)
        assert not refused, f"{len(refused)} refused, first: {refused[:5]}"
        derived = rows[rows["row_kind"] == "derived"]
        assert (derived["av_pp_init"] > 0.0).any()
        assert (derived["loan_pp_init"] > 0.0).any()
        assert (derived["div_acc_pp_init"] > 0.0).any()
        assert derived["surv_to_payout_init"].notna().any()
        assert (derived["annuity_amount_pp_init"] > 0.0).any()
        assert set(derived["mort_table_struck"].dropna()) == {"annuitant_issue",
                                                              "annuitant_revised"}
        assert (derived["cum_prem_pp_init"] > 0.0).all()
        inexact = derived[derived["premium_pp"] == 1000000.0]
        months = inexact["duration_mth"].clip(upper=12 * inexact["premium_term_y"])
        schedule = (inexact["premium_pp"] + inexact["addl_prem_pp"]) / 12.0 * months
        assert (inexact["cum_prem_pp_init"] != schedule).any()
        for tag, edits, points, side, holds in EVERY_STATE_SETS:
            edits = {**SPLICE_EDITS, **edits}
            other = mx.read_model(temp_inputs(tmp_path / tag / "s", model_path(TWIN),
                                              model_points=_s_table().loc[list(points)],
                                              edits=edits), name=_name(f"s_{tag}"))
            try:
                states = [(p, d) for p, d in _states(other)
                          if SEC_FULL or side(d, N_SWITCH[p])]
                folder, rows = _restated(tmp_path / tag / "sec", other, states, edits)
                refused = _refused_in_force(folder)
                assert not refused, f"{tag}: {len(refused)} refused, first: {refused[:5]}"
                assert holds(rows[rows["row_kind"] == "derived"]), tag
            finally:
                _release_all(other)
                other.close()

    # ---------------------------------------------------------------------------
    # Outside cover, on the committed points and the splice's future rows

    @pytest.mark.parametrize("grid", GRIDS)
    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced, grid):
        """Every cell answers for a month outside cover without reading a table there.

        On each committed point of the grid, and on each future row of the splice, a fresh
        ItemSpace is asked every guarded cell in every month before issue and at
        ``t = proj_len()`` (:func:`_outside_cover_faults`): each holds its value of
        :data:`OUTSIDE_COVER`, the rates the frame reads 0 before issue, and the survival
        and the premiums paid 0 before issue and a number at the frame's end, and no clock
        of the contract is evaluated outside cover on the way.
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
    # A block

    def test_the_points_sum_row_by_row_into_a_block(self, spliced):
        """Frames of points valued at one date sum row by row into a block.

        S point 1's twin, the same point in force 12 months and issued 12 months on are one
        block: row ``t`` of each is the same month, so the block's row ``t`` is S's rows
        ``t``, ``t + 12`` and ``t - 12`` summed, as S's frames shifted and summed give it.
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
    # The core's reach

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records, capped):
        """The default run's rows reach what the full grid reaches (KR6).

        Of the table's columns, each case is described by what it is: the contract's
        boundaries and each code, each kind of valuation month, and each of the product's
        events at ``t = 0``; and in the model's own values (:data:`AT_VALUATION`,
        :data:`IN_FRAME`), every opening-state column in use, every branch and both sides
        of every ``min`` and ``max``.  The core must reach each, but the statutory cap's
        floor, which no row on the splice's tables reaches and the pair of rows
        :func:`capped` holds, read beside the core; and on the full grid, whatever the rest
        of the grid reaches the core reaches too.
        """
        s_table = _s_table_with_variants()

        def at(p, column):
            return s_table.at[p, column]

        youngest = int(_s_table()["issue_age"].min())
        boundaries = {
            **{f"sex {x}": (lambda p, x=x: at(p, "sex") == x) for x in ("M", "F")},
            **{f"the {f} form": (lambda p, f=f: at(p, "payout_form") == f)
               for f in ("life_guar", "certain")},
            "issue age 0": lambda p: int(at(p, "issue_age")) == 0,
            "issued below every S point's issue age": lambda p: (
                int(at(p, "issue_age")) < youngest),
            "the latest yeongeum gaesi": lambda p: int(at(p, "annuity_start_age")) == 80,
            "the earliest yeongeum gaesi": lambda p: int(at(p, "annuity_start_age")) == 55,
            "a napip yuye": lambda p: int(at(p, "holiday_years")) > 0,
            "the loan": lambda p: int(at(p, "loan_on")) == 1,
        }
        splices = {
            **{what: (lambda k, p, d, holds=holds: holds(p))
               for what, holds in boundaries.items()},
            **{f"the {v} vintage": (lambda k, p, d, v=v: at(p, "mort_vintage") == v)
               for v in ("issue", "commencement", "ratchet")},
            **{f"the {s} path": (lambda k, p, d, s=s: at(p, "rate_scenario") == s)
               for s in ("base", "floor", "hybrid")},
            **{f"the {b} vector": (lambda k, p, d, b=b: at(p, "lapse_basis") == b)
               for b in ("pension", "savings")},
            "a 20-year guarantee": lambda k, p, d: (
                at(p, "payout_form") == "life_guar" and int(at(p, "guar_term_y")) == 20),
            "the chuga napip": lambda k, p, d: float(at(p, "addl_prem_pp")) > 0.0,
            "a haeyak gongjeaek": lambda k, p, d: float(at(p, "surr_chg_rate")) > 0.0,
            "a baedang point": lambda k, p, d: int(at(p, "par")) == 1,
            "the floor withdrawn": lambda k, p, d: int(at(p, "min_fund_on")) == 0,
            "in the second month": lambda k, p, d: d == 1,
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "off an anniversary": lambda k, p, d: d % 12 not in (0, 11),
            "at napip wallyo": lambda k, p, d: d == 12 * (
                int(at(p, "premium_term_y")) + int(at(p, "holiday_years"))),
            "at the switch": lambda k, p, d: d == N_SWITCH[p],
            "a month past the switch": lambda k, p, d: d == N_SWITCH[p] + 1,
            "the month before the switch": lambda k, p, d: d == N_SWITCH[p] - 1,
            "past the guarantee": lambda k, p, d: (
                at(p, "payout_form") == "life_guar" and d >= GUARANTEE[p]),
            "in the frame's last year": lambda k, p, d: d >= COVER[p] - 12,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            "issued at the horizon": lambda p, k: k == 120,
            "the hybrid path re-based": lambda p, k: at(p, "rate_scenario") == "hybrid",
            "a future with every module": lambda p, k: (
                int(at(p, "loan_on")) == 1 and int(at(p, "holiday_years")) > 0),
        }
        missing = [what for what, holds in splices.items()
                   if not any(holds(*case) for case in CORE_SPLICES)]
        missing += [f"a future {what}" for what, holds in futures.items()
                    if not any(holds(*case) for case in CORE_FUTURES)]
        assert not missing, f"no core case reaches: {missing}"

        reached = set()
        for case in sorted(CORE_GRID):
            reached |= _record_of(spliced, splice_records, case)["branches"]
        sec_capped, capped_rows = capped[1], capped[2]
        for point_id in capped_rows["point_id"]:
            reached |= _branches(_point(sec_capped, point_id))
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
        :func:`_pension_c4_also`, a code is simply not compared.  So the cells of a code
        are read from the model, each of a month and a timing or a kind
        (:func:`_coded_cells`); and what each takes is derived in modelx, not read from
        :data:`CODED`: on a fresh read of the committed model, and on every row of the
        splice grid this run selects, the twins, the rows restated in force and in payment
        and the future rows among them, each such cell is asked every code in the caches'
        one inner width, 0 to 6, in the row's first month on the books, and the codes it
        takes are those it does not refuse, ``invalid timing`` or ``invalid kind``
        (:func:`_codes_taken`): the count's four timings, the fund's three instants, and the
        claims' three kinds and their total.  :data:`CODED` must name exactly the codes
        each takes, by the model's own References, row by row.  Then
        :func:`_pension_c4_also` is run on a stand-in of each of those rows
        (:class:`_Asked`), one at a time: it must ask each cell of a code at every code
        :data:`CODED` names, in every month of the frame and the month after it, and the two
        charge schedules at every policy month of the premium term, and nothing else, so
        that a code left out on one kind of row fails here, where a union over the rows
        would pass it.  And it must be the spec's ``c4_also``, which the conventions' C4 on
        the committed points passes (``kr_sec_support.spec_c4_also``).  Needs no compiler.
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
                    if apart or set(taken) != set(named):
                        found.append(f"{where}: the cells of a code take, and CODED "
                                     f"names, {apart}")
                    stand_in = _Asked(p)
                    _pension_c4_also(stand_in)
                    months = range(p.proj_len() + 1)
                    want = {cell: {(t, code) for t in months for code in codes}
                            for cell, codes in named.items()}
                    for cell in ("acq_charge_rate_pm", "maint_charge_rate_pm"):
                        want[cell] = {(m,) for m in range(12 * p.premium_term_y())}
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
        assert SPEC.c4_also is _pension_c4_also, SPEC.c4_also

    @pytest.mark.cython
    def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(
            self, spliced, sec_build, tmp_path):
        """C4 on the branches: compiled, every cell of the splice grid is modelx's.

        The sample traces the committed points alone, and they leave branches untaken,
        which are typed all the same, because every branch of a cell returns the one type
        the others return (sample_sec.py).  What the compiled model computes on them is
        held here: the splice grid's rows, S's points and its variants as twins, restated in
        force and in payment at T2's months and issued later, on the splice's tables, the
        commissions on: every module on, the 해약공제액 at its 별표 14 cap, the 납입유예, the
        floor scenario, the ratchet in and out of the money, the longest covers, the hybrid
        path, the female annuitant below the law's setback, the 연금개시일, the guarantee's
        end and the terminal year among them; and the capped pair, the statutory cap at its
        floor.  The grid is the one this run's ``spliced`` selects, the core by default and
        the full grid under ``KRLIB_SEC_FULL=1``, and the test carries no ``sec_full``
        mark, since a skipped compile test fails the cython_kr job.  The grid's SEC table
        goes beside the build :data:`C4_CHUNK` rows at a time, with the splice's tables and
        its paths and ladders, modelx sweeps every point fully, and the compiled model must
        agree at every argument modelx caches, identically on x86-64 and to 1e-12 relative
        elsewhere, with every raise and every ``Data`` array
        (``kr_sec_support.compiled_mismatches``).  Each chunk counts its rows, so that a
        chunk read short fails.
        """
        build = sec_build(SEC)
        folder = spliced[1].Data.input_dir()
        table = pd.read_csv(folder / TABLE, index_col="point_id")
        companions = {name: (lambda frame: lambda t: frame)(pd.read_csv(folder / name))
                      for name in (PATHS, LADDERS)}
        found, counted = [], 0
        for start in range(0, len(table), C4_CHUNK):
            chunk = table.iloc[start:start + C4_CHUNK]
            counted += len(chunk)
            case = compiled_case(build, tmp_path / f"chunk{start}", model_points=chunk,
                                 edits={**SPLICE_EDITS, **companions})
            found += [f"rows {start} on: {line}" for line in compiled_mismatches(
                build, case, also=_pension_c4_also)]
        assert counted == len(table) > len(_committed()), counted
        assert not found, _mismatch_lines(found)

    @pytest.mark.cython
    def test_the_compiled_model_computes_what_modelx_computes_at_the_statutory_cap_s_floor(
            self, capped, sec_build, tmp_path):
        """C4 on the capped pair: compiled, the statutory cap at its floor, 0, and the
        해약공제액 under it are modelx's, on the charges at 0.5 and 0.5 (:func:`capped`)."""
        build = sec_build(SEC)
        folder = capped[1].Data.input_dir()
        edits = {**SPLICE_EDITS, PRICING: _whole_premium_charged,
                 **{name: (lambda frame: lambda t: frame)(pd.read_csv(folder / name))
                    for name in (PATHS, LADDERS)}}
        case = compiled_case(build, tmp_path / "capped", model_points=capped[2],
                             edits=edits)
        found = compiled_mismatches(build, case, also=_pension_c4_also)
        assert not found, _mismatch_lines(found)


# ---------------------------------------------------------------------------
# The clocks and the chains


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """``duration_mth(t)`` is ``duration_mth_init() + t``, with no chain behind it, and the
    committed points sweep under a low recursion limit (D3, R2).

    ``duration_mth(500)`` on the anchor's twin leaves only its own key in the cache, where a
    recursion would have filled the months below it; and every committed point sweeps under
    :data:`CALL_DEPTH`, which a backward recursion over a frame of up to 1,452 months could
    not.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 500
    assert record["keys"] == [500]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# The cells beyond its chain a head is allowed, called cold, on a model whose frame is
# already asked: Term's 16 (KRLIB-SEC-PLAN.md §6.1, *Record — M1*).
CHAIN_OVERHEAD = 16

# The longest deferral and the longest cover the contract issues: from issue_age_min, 0, to
# annuity_start_age_max, 80, with the three-year 납입유예 at its maximum, 20년납, the loan
# and the dividends on, a 1,452-month frame whose 연금개시일 falls at 996.
YOUNGEST, LATEST, LONGEST_HOLIDAY = 0, 80, 3

# Each head called cold, (cell, arguments after t, the month it is called at, the month its
# chain runs back from): in the frame's last month, the cash flow and the count, whose
# chain is the deferral's, the payout count being the closed form on the count at the
# 연금개시일 and the survival's ratio read after the survival there, and the survival, a
# chain across the frame; at the 연금개시일, the count, the fund, the premiums paid, the
# loan and the dividends, each read there by the strike, and the cash flow.
CHAIN_HEADS = (("net_cf", (), "last", "switch"),
               ("pols_if_at", ("BEF_NB",), "last", "switch"),
               ("lives_if", (), "last", "last"),
               ("pols_if_at", ("BEF_NB",), "switch", "switch"),
               ("av_pp", (), "switch", "switch"), ("cum_prem_pp", (), "switch", "switch"),
               ("loan_pp", (), "switch", "switch"),
               ("div_acc_pp", (), "switch", "switch"), ("net_cf", (), "switch", "switch"))


def _head_month(p, when):
    """The month a head is called at: the frame's last, or the 연금개시일's."""
    return {"last": p.proj_len() - 1, "switch": p.switch_mth()}[when]


def _head_args(p, month, extra):
    return (month, *(_code(p, a) if isinstance(a, str) else a for a in extra))


def _cold_depth(proj, cell, args):
    """The deepest the call stack runs evaluating ``cell(*args)`` cold."""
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
    """The anchor's twin at the longest deferral and cover, issued now and 120 months on,
    and each row's frame and first month on the books."""
    committed = _committed()
    twin = _label(committed, "twin", 1, 0)
    top = committed.index.max()
    rows = committed.loc[[twin, twin]].assign(
        issue_age=YOUNGEST, defer_gap_y=LATEST - YOUNGEST - 20, annuity_start_age=LATEST,
        holiday_years=LONGEST_HOLIDAY, loan_on=1, par=1, div_rate=0.002,
    ).set_axis([twin, top + 1]).rename_axis("point_id")
    rows = _set("duration_mth", [top + 1], -120)(rows)
    months = 12 * (OMEGA - YOUNGEST + 1)
    return rows, ((twin, months, 0), (top + 1, months + 120, 120))


@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
@pytest.mark.parametrize("grid", GRIDS)
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path, grid):
    """Each chain head, called cold, runs one cell a month back to its base (D5, R2).

    At the longest deferral and cover the contract issues, issued now by default and 120
    months on on the full grid, each head of :data:`CHAIN_HEADS` is called on a model just
    read whose frame alone has been asked, and the stack must run one cell a month back to
    ``t_entry()`` from the month its chain runs back from, and no more than
    :data:`CHAIN_OVERHEAD` deeper: ``Pension_KR_S``'s count runs three cells a month and its
    fund three, and either would show here.  A head in payment runs the deferral's chain,
    the payout count a closed form on the count at the 연금개시일, and the survival across
    the frame its own.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows)
    found = []
    for label, months, entry in frames:
        if (entry == 0) != (grid == "core"):
            continue
        for cell, extra, when, back in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                p = _point(fresh, label)
                assert p.proj_len() == months and p.t_entry() == entry, label
                month = _head_month(p, when)
                args = _head_args(p, month, extra)
                depth, chain = _cold_depth(p, cell, args), _head_month(p, back) - entry
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where one cell a month back to its base {entry} "
                                 f"is {chain} and {CHAIN_OVERHEAD} more are allowed")
                del p
            finally:
                _release_all(fresh)
                fresh.close()
    assert not found, found


TEXT_CALLS = frozenset({"str", "repr", "ascii", "format", "chr", "hex", "oct", "bin"})
TEXT_METHODS = frozenset({"format", "format_map", "join", "hex", "__str__", "__repr__",
                          "__format__", "__mod__", "__add__"})


def _is_text(node):
    """Whether ``node`` makes text: a string constant, an f-string or a text call."""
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
    """Where a cell's formula formats text: an f-string, a text call or method, or a ``+``
    or ``%`` on text, but its docstring and a raise of one string constant, which is not
    formatting (JPLIB-SEC-PLAN.md §4, *Settled by Term's E step*)."""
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
    """The cells on the deepest path of ``cell(*args)``, called cold, outermost first."""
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


# The cells a chain recurses through, which the deepest paths must hold twice or more.
CHAIN_CELLS = frozenset({"pols_if_at", "lives_if", "av_pp", "cum_prem_pp", "loan_pp",
                         "div_acc_pp"})


@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_no_cell_a_chain_recurses_through_formats_a_refusal(tmp_path):
    """No cell held twice or more on a chain's deepest cold path formats text (R2, at E
    the formatted-raise half: JPLIB-SEC-PLAN.md §4, *Settled by Term's E step*).

    A refusal formatted in a chain cell would build its text at every level of a compiled
    stack; each formats its refusals in ``proj_len()``, ``Data`` or a reader, at the
    chain's foot.  The chain cells raise only one string constant, ``"invalid timing"``.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows)
    found, checked = [], set()
    for label, months, entry in frames:
        if entry != 0:
            continue
        for cell, extra, when, back in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("deepest"))
            try:
                p = _point(fresh, label)
                p.proj_len()
                month = _head_month(p, when)
                args = _head_args(p, month, extra)
                stack = _deepest_stack(p, cell, args)
                assert len(stack) > _head_month(p, back) - entry, (label, cell, len(stack))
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


def test_the_count_rolls_forward_through_new_business_and_decrements(sec_model):
    """The count carried into month t + 1 is month t's count less its decrements (T4).

    On every committed point, in every month: ``BEF_DECR`` less the next month's ``BEF_NB``
    is the month's deaths, surrenders and maturities; ``AFT_DECR`` is the next month's
    ``BEF_NB``; the count carried out of the frame is 0.0; and ``result_pols`` holds the
    roll-forward row by row, the new business beside the count.  And the count enters once:
    as new business at ``t_entry()`` on a point not yet in force, and as the count in force
    at ``t = 0``, with no new business, on one in force, where the roll-forward would hold
    of the count doubled.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        end, tol = p.proj_len(), 1e-12 * max(p.policy_count(), 1.0)
        in_force = p.duration_mth_init() > 0
        assert [t for t in range(end) if p.pols_new_biz(t)] == (
            [] if in_force else [p.t_entry()]), point_id
        assert p.pols_if_init() == (p.policy_count() if in_force else 0.0), point_id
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


def test_the_payout_count_is_the_closed_form_on_the_count_at_the_switch(sec_model):
    """From the 연금개시일 the count is ``Pension_KR_S``'s closed form, read at
    ``max(switch_mth(), t_entry())`` (R2), its denominator the survival at the switch, the
    column inside the guarantee, or the survival at the valuation date past it.

    On every committed point, in every payout month: the 확정기간연금형's count is the count
    at the switch to its last instalment; the 종신연금형's is that count times ``max(1, L(t)
    / L_base)`` inside the guarantee and the ratio past it, bit for bit; and
    ``lives_if_base()`` is ``lives_if(switch_mth())``, ``surv_to_payout_init()`` or
    ``lives_if_init()`` as the point is valued at or before the switch, inside the guarantee
    or past it.  Each branch is met.
    """
    table = sec_model.Data.model_point_table()
    seen = set()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        n, d0 = p.annuitisation_t(), p.duration_mth_init()
        base = p.pols_if(max(p.switch_mth(), p.t_entry()))
        if p.payout_form() == "life_guar":
            if d0 <= n:
                assert p.lives_if_base() == p.lives_if(p.switch_mth()), point_id
                seen.add("at or before the switch")
            elif d0 - n < 12 * p.guar_term_y():
                assert p.lives_if_base() == p.surv_to_payout_init(), point_id
                seen.add("inside the guarantee")
            else:
                assert p.lives_if_base() == p.lives_if_init(), point_id
                seen.add("past the guarantee")
        for t in range(p.t_entry() + 1, p.proj_len()):
            if p.duration_mth(t - 1) < n:
                continue
            got = p.pols_if_at(t, _code(p, "BEF_NB"))
            if p.payout_form() == "certain":
                want = base if p.duration_mth(t) < n + 12 * p.payout_term_y() else 0.0
                seen.add("certain")
            else:
                inside = p.duration_mth(t) - n < 12 * p.guar_term_y()
                want = base * max(1.0 if inside else 0.0,
                                  p.lives_if(t) / p.lives_if_base())
                seen.add("inside" if inside else "past")
            assert got == want, (point_id, t, got, want)
    assert seen == {"at or before the switch", "inside the guarantee",
                    "past the guarantee", "certain", "inside", "past"}, seen


COUNT_FACTOR = 2.5

# The flows a difference of others, held to the magnitude of the flows they are made of.
CANCELLING = frozenset({"net_cf"})

# The commissions on, and inflation at 0, so that every counted cell is non-zero somewhere.
LINES_ON = {EXPENSE: _commissions_on}

# The default run scales the every-module point in its deferral alone, its premiums, deaths
# and surrenders, its loan and dividends carried and its annuity to come, so that the run
# stays near KR6's five minutes (KRLIB-SEC-PLAN.md §6.8, *Record — M19*, *Departures* 24):
# the full grid scales the other committed points, the anchor in its deferral, the two
# forms in payment and the future row among them.  Three counted cells are 0 in its frame,
# which opens after its issue and its loan's draw and ends on the 종신연금형, which matures
# no contract: the full grid's points move them.
SCALED_CORE = (CORE_POINTS[1],)
SCALED_CORE_ZERO = frozenset({"pols_new_biz", "policy_loans", "pols_maturity"})


def _scaled(table, factor):
    """The table with each point's count multiplied by ``factor``."""
    return table.assign(policy_count=factor * table["policy_count"])


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_contract_value(tmp_path, grid):
    """Multiplying ``policy_count`` by 2.5 multiplies every flow and every counted cell by
    2.5, and moves no per-policy value (T4).

    The commissions are on, which ``Pension_KR_S`` ships at 0, so that every counted cell is
    non-zero on some point.  On each point of the grid, by default the every-module point
    in its deferral (:data:`SCALED_CORE`) and on the full grid the other committed points,
    every counted cell at every argument it cached, and the counts of ``result_pols`` and
    the whole of ``result_cf``, are 2.5 times the shipped point's to 1e-12 relative,
    ``net_cf`` to the magnitude of its flows, the residuals at their floors scaled by the
    count; ``result_pols``' per-policy columns and ``result_tax`` are the shipped point's
    exactly, and so is every other cell.  Every counted cell is non-zero on some point of
    the full grid, and on the default's point every one but the three its frame holds at 0
    (:data:`SCALED_CORE_ZERO`).
    """
    table = _committed()
    base = mx.read_model(_sec_inputs(tmp_path / "base", table, LINES_ON),
                         name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", _scaled(table, COUNT_FACTOR),
                                       LINES_ON), name=_name("scaled"))
    reports = ("result_cf", "result_pols")
    counted = sorted(COUNTED - set(reports))
    nonzero = set()
    try:
        for key, scaled_key, label in zip(point_keys(base), point_keys(scaled),
                                          table.index):
            if not _on_grid(grid, label, SCALED_CORE):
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
                elif params == ("t", "timing"):
                    for t in range(one.proj_len()):
                        for timing in TIMINGS:
                            one.cells[name](t, _code(one, timing))
            for report in reports:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                columns = (list(b.columns) if report == "result_cf"
                           else list(RESULT_POLS_COUNTED))
                want = COUNT_FACTOR * b[columns]
                scale = want.abs().copy()
                for c in CANCELLING & set(columns):
                    scale[c] = scale[c].max()
                bad = ((d[columns] - want).abs() > 1e-12 * scale).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
                if report == "result_pols":
                    kept = [c for c in b.columns if c not in RESULT_POLS_COUNTED]
                    assert d[kept].equals(b[kept]), (key, report)
            assert many.result_tax().equals(one.result_tax()), key
            for name in counted:
                floor = (MONEY_FLOOR * COUNT_FACTOR * one.prem_pp()
                         if name in MONEY_RESIDUALS
                         else ABSOLUTE_FLOOR * COUNT_FACTOR if name in RESIDUALS
                         else 0.0)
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
        want -= SCALED_CORE_ZERO
        assert not SCALED_CORE_ZERO & nonzero, sorted(SCALED_CORE_ZERO & nonzero)
    assert want <= nonzero, f"0 on every point: {sorted(want - nonzero)}"


MANY = 1e6

CHECK_CELLS = ("check_pols_roll_fwd", "check_av_roll_fwd", "check_cv_floor",
               "check_surr_chg_cap", "check_min_fund", "check_annuity_total",
               "check_annuity_limit", "check_mort_law", "check_net_cf")


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_a_million_contracts(tmp_path, grid):
    """Every check closes on a point counting a million contracts (T4).

    Their residuals round on that many contracts' flows, so the count and cash flow checks
    scale their tolerances by ``max(policy_count(), 1)``; ``Pension_KR_S``'s unscaled
    tolerances fail from a million (KRLIB-SEC-PLAN.md §6.8, *S's own defects*), which the
    residuals here show past them.
    """
    table = _committed()
    many = table.assign(policy_count=MANY)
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
            ts = range(p.proj_len())
            if max(abs(p.check_pols_roll_fwd_resid(t)) for t in ts) > p.roll_fwd_tol:
                past.add("check_pols_roll_fwd_resid")
            if max(abs(p.check_net_cf_resid(t)) for t in ts) > (
                    p.roll_fwd_tol * max(1.0, p.prem_pp())):
                past.add("check_net_cf_resid")
            del p
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    if grid == "core":
        assert past == {"check_pols_roll_fwd_resid", "check_net_cf_resid"}, past


# ---------------------------------------------------------------------------
# T5 -- validation

# The committed rows the cases below edit, each by what it is.
_C = _committed()
ALL = list(_C.index)
T1, T3, T4, T5, T6, T8, T9 = (_label(_C, "twin", p, 0) for p in (1, 3, 4, 5, 6, 8, 9))
D12 = _label(_C, "derived", 1, 12)          # the anchor in force, in its deferral
D100 = _label(_C, "derived", 9, 100)        # the every-module point in its napip yuye
D240 = _label(_C, "derived", 1, 240)        # at its napip wallyo
D300 = _label(_C, "derived", 1, 300)        # at its yeongeum gaesiil
D301 = _label(_C, "derived", 1, 301)        # in payment inside its guarantee
D420 = _label(_C, "derived", 1, 420)        # past its guarantee
D180 = _label(_C, "derived", 9, 180)        # the every-module point at its draw
D200 = _label(_C, "derived", 9, 200)        # its loan and dividends carried
D325 = _label(_C, "derived", 9, 325)        # in payment on the ratchet
F13 = _label(_C, "future", 8, -13)          # the hybrid point issued 13 months on
C30 = _label(_C, "derived", 6, 30)          # the 5년납 certain form in its deferral
R61 = _label(_C, "derived", 6, 61)          # in payment, its pyeonggaaek at its floor
C421 = _label(_C, "derived", 4, 421)        # the 20-year certain form in payment
del _C

_FIRST_PAST_1 = math.nextafter(1.0, 2.0)
_FIRST_BELOW_0 = math.nextafter(0.0, -1.0)
_FIRST_ABOVE_MINUS_1 = math.nextafter(-1.0, 0.0)


def _read_back(x):
    """``x`` as ``Data`` reads it back from a table ``kr_sec_support.temp_inputs`` writes:
    the house writer's text for it (``_float_texts``), read by pandas' default parser,
    which the models read their tables with and which cannot produce every double."""
    text = _float_texts([x])[0]
    return float(pd.read_csv(io.StringIO(f"x\n{text}\n"))["x"].iloc[0])


def _held_below(edge):
    """The largest float below ``edge`` that a table holds as a float below it."""
    x = math.nextafter(edge, -math.inf)
    while not _read_back(x) < edge:
        x = math.nextafter(x, -math.inf)
    return x


def _held_above(edge):
    """The smallest float above ``edge`` that a table holds as a float above it."""
    x = math.nextafter(edge, math.inf)
    while not _read_back(x) > edge:
        x = math.nextafter(x, math.inf)
    return x


def _held_at_most(edge):
    """``edge`` where a table holds it as itself, or the largest float below it held."""
    return edge if _read_back(edge) == edge else _held_below(edge)


def _float_edge(holds, lo, hi):
    """The smallest float in ``(lo, hi]`` at which ``holds``, false at ``lo`` and true at
    ``hi`` and monotone between, is true."""
    while True:
        mid = lo + (hi - lo) / 2
        if not lo < mid < hi:
            return hi
        lo, hi = (lo, mid) if holds(mid) else (mid, hi)


def _held_edge(holds, lo, hi):
    """``(edge, past)``: the smallest float a table holds as itself at which ``holds`` is
    true, and the largest below it so held at which it is false."""
    edge = _float_edge(holds, lo, hi)
    while not (_read_back(edge) == edge and holds(edge)):
        edge = math.nextafter(edge, math.inf)
    past = math.nextafter(edge, -math.inf)
    while not (_read_back(past) == past and not holds(past)):
        past = math.nextafter(past, -math.inf)
    return edge, past


# The pricing items rule 19 reads, as shipped, and the most annuity a 평가액 strikes there,
# in Data's own arithmetic: 12 (1 - c) times it on the certain form and 24/13 (1 - c) on
# the life form, to 1e-12 of it.
_SHIPPED_PRICING = pd.read_csv(model_path(SEC).parent / PRICING, index_col="item")["value"]
_FUND_RATIO = float(_SHIPPED_PRICING["min_fund_ratio"])
_CHARGE = float(_SHIPPED_PRICING["annuity_charge_rate"])


# A 기본보험료 on the 20년납 anchor whose premiums paid, ``P / 12 x 240``, and the float one
# below their 100.1% floor, the 평가액 the edges test writes, are each read as written by
# pandas' default parser, 3.0's and 3.1's alike, in the text the house writer gives them;
# the floor itself 3.0's parser reads an ulp below it, and 3.1's exactly, so no case
# writes it here.
_FLOORED_PREMIUM = 6293000.0


def _strike_most(net, certain):
    """The most annuity ``Data`` admits on a 평가액 of ``net``."""
    return net * ((12.0 if certain else 24.0 / 13.0) * (1.0 - _CHARGE)) * (1.0 + 1e-12)


def _drop(column):
    return lambda table: table.drop(columns=column)


def _at(points, words):
    """The message's tail naming ``points``."""
    return f"{words}; it is not at point_id {points}"


def _number_zero_or_more(column, points):
    return f"{{file}}: {column} must be a number, 0 or more; it is not at point_id {points}"


def _whole(column, points):
    return (f"{{file}}: {column} must be a whole number, 0 or more; it is not at point_id "
            f"{points}")


def _flag(column, points):
    return f"{{file}}: {column} must be 0 or 1; it is not at point_id {points}"


def _lives(points):
    return (f"{{file}}: lives_if_init must be a number from 0 to 1; it is not at point_id "
            f"{points}")


def _blank_but(column, where, points):
    return (f"{{file}}: {column} must be blank but on {where}; it is not at point_id "
            f"{points}")


_NO_DIVIDEND = ("{{file}}: div_acc_pp_init must be 0 on a baedang point whose div_rate is "
                "0, which declares none, or in force one month, whose fund opened at nil; "
                "it is not at point_id {points}")
_PAID_BOUNDS = ("{{file}}: cum_prem_pp_init must lie between the premiums of the months a "
                "napip yuye cannot have suspended and those of every month since issue "
                "within the premium term, to 1e-12; it does not at point_id {points}")
_DEFERRED_SURVIVAL = ("{{file}}: lives_if_init must be above 0 on a contract in force at "
                      "or before its yeongeum gaesiil, on a jongsin yeongeum-hyeong point, "
                      "whose count is divided by the survival to the yeongeum gaesiil, and "
                      "on any point counting contracts, a survival of 0 holding none; it "
                      "is not at point_id {points}")
_FUND_FLOOR = ("{{file}}: annuity_fund_net_pp_init must be at least min_fund_ratio, 1.001, "
               "times cum_prem_pp_init, to 1e-12, on a contract valued after its yeongeum "
               "gaesiil whose floor applies, min_fund_on 1, with no loan and no dividend, "
               "loan_on 0 and par 0; it is not at point_id {points}")
_STRIKE = ("{{file}}: annuity_amount_pp_init must be at most what its "
           "annuity_fund_net_pp_init can strike, 12 times it on a hwakjeong gigan "
           "yeongeum-hyeong point and 24/13 times it on a jongsin yeongeum-hyeong point, "
           "less the annuity_charge_rate, 0.005, to 1e-12; it is not at point_id {points}")
_DEFERRAL = "a contract in force at or before its yeongeum gaesiil"
_PAYOUT = "a contract valued after its yeongeum gaesiil"
_LOANED = "a loan point valued after the draw and at or before its yeongeum gaesiil"
_DECLARED = "a baedang point in force at or before its yeongeum gaesiil"
_GUARANTEED = "a jongsin yeongeum-hyeong point valued inside its bojeung jigeup gigan"
_STRUCK = "a ratchet jongsin yeongeum-hyeong point valued after its yeongeum gaesiil"

# Each malformed table: (case, edit of the committed table, message), the message naming the
# file as {file} and the points as the committed table labels them; the fixture relabels
# both.  The rules of Data.model_point_table, each broken alone, each threshold one float
# past its edge, then rows that each break two rules and are named by the first.
MALFORMED = [
    # 1, the columns
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {c} column", _drop(c), f"{{file}} has no {c} column")
      for c in ("policy_count", "duration_mth", "sex", "issue_age", "premium_term_y",
                "defer_gap_y", "annuity_start_age", "premium_pp", "addl_prem_pp",
                "payout_form", "payout_term_y", "guar_term_y", "mort_vintage",
                "min_fund_on", "surr_chg_rate", "holiday_years", "loan_on", "par",
                "div_rate", "lapse_basis", "decl_path_id", "guar_ladder",
                "mort_table_issue", "lives_if_init", "cum_prem_pp_init", "av_pp_init",
                "loan_pp_init", "div_acc_pp_init", "annuity_amount_pp_init",
                "annuity_fund_net_pp_init", "surv_to_payout_init", "mort_table_struck")],
    # 2, a point_id twice
    ("a point_id twice", lambda t: t.rename(index={D12: D240}),
     f"{{file}}: point_id [{D240}] appears more than once"),
    # 3, the count
    *[(f"a count of {name}", _set("policy_count", [T1], value),
       f"{{file}}: policy_count must be a number, zero or more; it is not at point_id "
       f"[{T1}]")
      for name, value in (("blank", math.nan), ("text", "many"), ("-1", -1.0),
                          ("one float below 0", _FIRST_BELOW_0), ("infinity", math.inf))],
    # 4, the duration
    *[(f"a duration of {name}", _set("duration_mth", [D12], value),
       f"{{file}}: duration_mth must be a whole number of months; it is not at point_id "
       f"[{D12}]")
      for name, value in (("12.5", 12.5), ("text", "twelve"), ("blank", math.nan))],
    ("a duration at 2**53", _set("duration_mth", [D12], 2.0 ** 53),
     f"{{file}}: duration_mth must be below 2**53 months; it is not at point_id [{D12}]"),
    # 5, the horizon
    ("issued a month past the horizon", _set("duration_mth", [F13], -121),
     f"{{file}}: duration_mth must be -120 or more, a contract issued at most 120 months "
     f"after the valuation date; it is not at point_id [{F13}]"),
    # 6, the flags
    *[(f"{c} at {name}", _set(c, [T1], value), _flag(c, f"[{T1}]"))
      for c, name, value in (("min_fund_on", "blank", math.nan), ("loan_on", "2", 2),
                             ("par", "0.5", 0.5), ("loan_on", "text", "no"),
                             ("min_fund_on", "-1", -1))],
    # 7, the codes
    ("a sex X", _set("sex", [T1], "X"),
     f"{{file}}: sex must be M or F; it is not at point_id [{T1}]"),
    ("a payout form not on the menu", _set("payout_form", [T1], "lump_sum"),
     f"{{file}}: payout_form must be life_guar or certain; it is not at point_id [{T1}]"),
    ("a vintage not on the menu", _set("mort_vintage", [T1], "latest"),
     f"{{file}}: mort_vintage must be issue or commencement or ratchet; it is not at "
     f"point_id [{T1}]"),
    ("a lapse basis not on the menu", _set("lapse_basis", [T1], "bank"),
     f"{{file}}: lapse_basis must be pension or savings; it is not at point_id [{T1}]"),
    # 8, the whole numbers
    ("an issue age at a half", _set("issue_age", [T1], 40.5),
     _whole("issue_age", f"[{T1}]")),
    ("a blank premium term", _set("premium_term_y", [T1], math.nan),
     _whole("premium_term_y", f"[{T1}]")),
    ("a gap of -1", _set("defer_gap_y", [T1], -1), _whole("defer_gap_y", f"[{T1}]")),
    ("an annuity start age in text", _set("annuity_start_age", [T1], "sixty-five"),
     _whole("annuity_start_age", f"[{T1}]")),
    ("a certain period at a half", _set("payout_term_y", [T4], 20.5),
     _whole("payout_term_y", f"[{T4}]")),
    ("an infinite guarantee", _set("guar_term_y", [T1], math.inf),
     _whole("guar_term_y", f"[{T1}]")),
    *[(f"{c} at 2**53", _set(c, [p], 2.0 ** 53),
       f"{{file}}: {c} must be below 2**53 in size; it is not at point_id [{p}]")
      for c, p in (("issue_age", T1), ("premium_term_y", T1), ("defer_gap_y", T1),
                   ("annuity_start_age", T1), ("payout_term_y", T4), ("guar_term_y", T1),
                   ("holiday_years", T9))],
    # 9, the annuity start age is the sum
    ("an annuity start age not the sum", _set("annuity_start_age", [T1], 66),
     f"{{file}}: annuity_start_age must be issue_age + premium_term_y + defer_gap_y; it is "
     f"not at point_id [{T1}]"),
    # 10, the menus
    ("a 7-year premium term", _then(_set("premium_term_y", [T1], 7),
                                    _set("defer_gap_y", [T1], 18)),
     f"{{file}}: premium_term_y must be 5, 10, 15 or 20 years, or the whole deferral, "
     f"jeongi nap, defer_gap_y 0, of 5 years or more; it is not at point_id [{T1}]"),
    ("a 4-year jeongi nap", _then(_set("premium_term_y", [T6], 4),
                                  _set("annuity_start_age", [T6], 54)),
     f"{{file}}: premium_term_y must be 5, 10, 15 or 20 years, or the whole deferral, "
     f"jeongi nap, defer_gap_y 0, of 5 years or more; it is not at point_id [{T6}]"),
    *[(f"a {k}-year certain period", _set("payout_term_y", [T4], k),
       f"{{file}}: payout_term_y must be 10, 15 or 20 years on a hwakjeong gigan "
       f"yeongeum-hyeong point; it is not at point_id [{T4}]") for k in (0, 12)],
    *[(f"a {g}-year guarantee", _set("guar_term_y", [T1], g),
       f"{{file}}: guar_term_y must be 10 or 20 years on a jongsin yeongeum-hyeong point; "
       f"it is not at point_id [{T1}]") for g in (0, 15)],
    # 11, the premiums
    *[(f"a premium of {name}", _set("premium_pp", [T1], value),
       f"{{file}}: premium_pp must be a number above 0; it is not at point_id [{T1}]")
      for name, value in (("0", 0.0), ("-1", -1.0), ("blank", math.nan))],
    *[(f"an additional premium of {name}", _set("addl_prem_pp", [T8], value),
       _number_zero_or_more("addl_prem_pp", f"[{T8}]"))
      for name, value in (("-1", -1.0), ("one float below 0", _FIRST_BELOW_0))],
    ("an additional premium a float past its cap",
     _set("addl_prem_pp", [T3], math.nextafter(7200000.0, math.inf)),
     f"{{file}}: addl_prem_pp must be at most addl_prem_cap_ratio, 2.0, times premium_pp; "
     f"it is not at point_id [{T3}]"),
    # point 5 pays 12,000,000 a year, so this addition puts the sum one float past the
    # ceiling, which a float past 6,000,000 would not: the sum would round back to it
    ("a contribution a float past the ceiling",
     _set("addl_prem_pp", [T5], math.nextafter(18000000.0, math.inf) - 12000000.0),
     f"{{file}}: premium_pp + addl_prem_pp must be at most the contribution_ceiling, "
     f"18000000.0; it is not at point_id [{T5}]"),
    # 12, the charge and the dividend
    *[(f"a haeyak gongjeaek of {name}", _set("surr_chg_rate", [T1], value),
       _number_zero_or_more("surr_chg_rate", f"[{T1}]"))
      for name, value in (("-0.01", -0.01), ("one float below 0", _FIRST_BELOW_0))],
    *[(f"a dividend rate of {name}", _set("div_rate", [T9], value),
       _number_zero_or_more("div_rate", f"[{T9}]"))
      for name, value in (("blank", math.nan), ("-1", -1.0),
                          ("one float below 0", _FIRST_BELOW_0))],
    *[(f"a dividend of {name} on a mubaedang point", _set("div_rate", [T1], value),
       f"{{file}}: div_rate must be 0 on a mubaedang point, par 0; it is not at point_id "
       f"[{T1}]") for name, value in (("0.002", 0.002), ("one float", _held_above(0.0)))],
    # 13, the holiday
    ("a holiday past its maximum", _set("holiday_years", [T9], 4),
     f"{{file}}: holiday_years must be at most holiday_max_years, 3; it is not at point_id "
     f"[{T9}]"),
    ("a holiday past the premium term", _set("holiday_years", [T6], 1),
     f"{{file}}: a napip yuye must fall inside the premium term, holiday_start_year, 8, at "
     f"most premium_term_y; it does not at point_id [{T6}]"),
    # 14, the survival
    *[(f"a survival of {name}", _set("lives_if_init", [D12], value), _lives(f"[{D12}]"))
      for name, value in (("1.5", 1.5), ("one float past 1", _FIRST_PAST_1),
                          ("one float below 0", _FIRST_BELOW_0), ("blank", math.nan))],
    *[(f"a survival of {name} on new business", _set("lives_if_init", [T1], value),
       f"{{file}}: lives_if_init must be 1 on a contract not yet in force; it is not at "
       f"point_id [{T1}]") for name, value in (("0.99", 0.99),
                                              ("one float below 1", _held_below(1.0)))],
    ("a survival of 0 in the deferral", _set("lives_if_init", [D12], 0.0),
     _DEFERRED_SURVIVAL.format(points=f"[{D12}]")),
    ("a survival of 0 on the certain form counting contracts",
     _set("lives_if_init", [C30], 0.0), _DEFERRED_SURVIVAL.format(points=f"[{C30}]")),
    ("a dead annuitant past the guarantee", _set("lives_if_init", [D420], 0.0),
     f"{{file}}: lives_if_init must be above 0 on a jongsin yeongeum-hyeong point valued "
     f"past its bojeung jigeup gigan, whose count it divides; it is not at point_id "
     f"[{D420}]"),
    # 15, the premiums paid
    *[(f"premiums paid of {name}", _set("cum_prem_pp_init", [D12], value),
       f"{{file}}: cum_prem_pp_init must be a number, 0 or more, on a contract in force; "
       f"it is not at point_id [{D12}]")
      for name, value in (("blank", math.nan), ("-1", -1.0),
                          ("one float below 0", _FIRST_BELOW_0))],
    ("premiums paid a float past every month's",
     _set("cum_prem_pp_init", [D12], math.nextafter(6000000.0 * (1.0 + 1e-12), math.inf)),
     _PAID_BOUNDS.format(points=f"[{D12}]")),
    ("premiums paid a float below the months a napip yuye cannot suspend",
     _set("cum_prem_pp_init", [D100], math.nextafter(38000000.0 * (1.0 - 1e-12), 0.0)),
     _PAID_BOUNDS.format(points=f"[{D100}]")),
    ("premiums paid on new business", _set("cum_prem_pp_init", [T1], 1.0),
     f"{{file}}: cum_prem_pp_init must be blank on a contract not yet in force, whose "
     f"premiums paid open at nil; it is not at point_id [{T1}]"),
    # 16, the fund
    *[(f"a fund of {name}", _set("av_pp_init", [D12], value),
       f"{{file}}: av_pp_init must be a finite number on a contract in force at or before "
       f"its yeongeum gaesiil; it is not at point_id [{D12}]")
      for name, value in (("blank", math.nan), ("infinity", math.inf))],
    ("a fund in payment", _set("av_pp_init", [D301], 1.0),
     _blank_but("av_pp_init", _DEFERRAL, f"[{D301}]")),
    ("a fund on new business", _set("av_pp_init", [T1], 0.0),
     _blank_but("av_pp_init", _DEFERRAL, f"[{T1}]")),
    # 17, the loan
    *[(f"a loan of {name}", _set("loan_pp_init", [D200], value),
       f"{{file}}: loan_pp_init must be a number, 0 or more, on a loan point valued after "
       f"the draw and at or before its yeongeum gaesiil; it is not at point_id [{D200}]")
      for name, value in (("blank", math.nan), ("-1", -1.0),
                          ("one float below 0", _FIRST_BELOW_0))],
    ("a loan in the draw month", _set("loan_pp_init", [D180], 1.0),
     _blank_but("loan_pp_init", _LOANED, f"[{D180}]")),
    ("a loan with the module off", _set("loan_pp_init", [D12], 0.0),
     _blank_but("loan_pp_init", _LOANED, f"[{D12}]")),
    # 18, the dividends
    ("blank dividends", _set("div_acc_pp_init", [D200], math.nan),
     f"{{file}}: div_acc_pp_init must be a finite number on a baedang point in force at or "
     f"before its yeongeum gaesiil; it is not at point_id [{D200}]"),
    *[(f"dividends of {name} where none is declared",
       _then(_set("div_rate", [D200], 0.0), _set("div_acc_pp_init", [D200], value)),
       _NO_DIVIDEND.format(points=f"[{D200}]"))
      for name, value in (("1,808,976.70", 1808976.70),
                          ("one float past 0", math.nextafter(0.0, 1.0)))],
    # the every-module point restated in force one month, before its draw, every premium
    # paid: its fund opened at nil, so the month's dividend is nil
    *[(f"dividends of {name} in force one month",
       lambda t, value=value: _then(
           _set("duration_mth", [D200], 1), _set("loan_pp_init", [D200], math.nan),
           _set("cum_prem_pp_init", [D200],
                (float(t.at[D200, "premium_pp"]) + float(t.at[D200, "addl_prem_pp"]))
                / 12.0),
           _set("div_acc_pp_init", [D200], value))(t),
       _NO_DIVIDEND.format(points=f"[{D200}]"))
      for name, value in (("1", 1.0), ("one float below 0", _FIRST_BELOW_0))],
    ("dividends on a mubaedang point", _set("div_acc_pp_init", [D12], 0.0),
     _blank_but("div_acc_pp_init", _DECLARED, f"[{D12}]")),
    ("dividends in payment", _set("div_acc_pp_init", [D325], 1.0),
     _blank_but("div_acc_pp_init", _DECLARED, f"[{D325}]")),
    # 19, the annuity and its pyeonggaaek
    *[(f"an annuity of {name}", _set("annuity_amount_pp_init", [D301], value),
       f"{{file}}: annuity_amount_pp_init must be a number, 0 or more, on a contract "
       f"valued after its yeongeum gaesiil; it is not at point_id [{D301}]")
      for name, value in (("blank", math.nan), ("-1", -1.0),
                          ("one float below 0", _FIRST_BELOW_0))],
    *[(f"{name} on a nil pyeonggaaek", edit,
       f"{{file}}: annuity_amount_pp_init must be 0 where annuity_fund_net_pp_init is 0, "
       f"the yeongeon-aek being struck from the pyeonggaaek; it is not at point_id "
       f"[{D301}]")
      for name, edit in (
          ("the annuity struck", _set("annuity_fund_net_pp_init", [D301], 0.0)),
          ("an annuity one float past 0",
           _then(_set("annuity_fund_net_pp_init", [D301], 0.0),
                 _set("annuity_amount_pp_init", [D301], math.nextafter(0.0, 1.0)))))],
    # the 평가액 a float below its 100.1% floor, on the floor point in payment, which holds
    # its floor exactly; the annuity a float past what its 평가액 strikes, on either form
    ("a pyeonggaaek a float below its floor",
     lambda t: _set("annuity_fund_net_pp_init", [R61], _held_below(
         _FUND_RATIO * float(t.at[R61, "cum_prem_pp_init"]) * (1.0 - 1e-12)))(t),
     _FUND_FLOOR.format(points=f"[{R61}]")),
    *[(f"an annuity a float past what its pyeonggaaek strikes, {form}",
       lambda t, p=p, c=c: _set("annuity_amount_pp_init", [p], _held_above(_strike_most(
           float(t.at[p, "annuity_fund_net_pp_init"]), c)))(t),
       _STRIKE.format(points=f"[{p}]"))
      for form, p, c in (("certain", R61, True), ("life", D301, False))],
    ("an annuity at the switch", _set("annuity_amount_pp_init", [D300], 1.0),
     _blank_but("annuity_amount_pp_init", _PAYOUT, f"[{D300}]")),
    *[(f"a pyeonggaaek of {name}", _set("annuity_fund_net_pp_init", [D301], value),
       f"{{file}}: annuity_fund_net_pp_init must be a number, 0 or more, on a contract "
       f"valued after its yeongeum gaesiil; it is not at point_id [{D301}]")
      for name, value in (("blank", math.nan), ("one float below 0", _FIRST_BELOW_0))],
    ("a pyeonggaaek in the deferral", _set("annuity_fund_net_pp_init", [D12], 1.0),
     _blank_but("annuity_fund_net_pp_init", _PAYOUT, f"[{D12}]")),
    # 20, the survival to the switch
    *[(f"a survival to the switch of {name}", _set("surv_to_payout_init", [D301], value),
       f"{{file}}: surv_to_payout_init must be a number above 0, at most 1 and at least "
       f"lives_if_init on a jongsin yeongeum-hyeong point valued inside its bojeung jigeup "
       f"gigan; it is not at point_id [{D301}]")
      for name, value in (("blank", math.nan), ("0", 0.0),
                          ("one float past 1", _FIRST_PAST_1))],
    ("a survival to the switch one float below the survival",
     lambda t: _set("surv_to_payout_init", [D301],
                    math.nextafter(float(t.at[D301, "lives_if_init"]), 0.0))(t),
     f"{{file}}: surv_to_payout_init must be a number above 0, at most 1 and at least "
     f"lives_if_init on a jongsin yeongeum-hyeong point valued inside its bojeung jigeup "
     f"gigan; it is not at point_id [{D301}]"),
    ("a survival to the switch past the guarantee",
     _set("surv_to_payout_init", [D420], 0.9),
     _blank_but("surv_to_payout_init", _GUARANTEED, f"[{D420}]")),
    ("a survival to the switch at it", _set("surv_to_payout_init", [D300], 0.9),
     _blank_but("surv_to_payout_init", _GUARANTEED, f"[{D300}]")),
    # 21, the vintage struck
    ("no vintage struck", _set("mort_table_struck", [D325], math.nan),
     f"{{file}}: mort_table_struck must be set on a ratchet jongsin yeongeum-hyeong point "
     f"valued after its yeongeum gaesiil; it is not at point_id [{D325}]"),
    ("a vintage struck the ratchet does not strike between",
     _set("mort_table_issue", [D325], "annuitant_revised"),
     f"{{file}}: mort_table_struck must be mort_table_issue or annuitant_revised, the two "
     f"the ratchet strikes between; it is not at point_id [{D325}]"),
    ("a vintage struck on the issue vintage",
     _set("mort_table_struck", [D301], "annuitant_issue"),
     _blank_but("mort_table_struck", _STRUCK, f"[{D301}]")),
    # 22, the joins
    ("a path the file lacks", _set("decl_path_id", [T1], "nowhere"),
     f"{{file}}: decl_path_id must be a path of {PATHS}; it is not at point_id [{T1}]"),
    ("a ladder the file lacks", _set("guar_ladder", [T1], "steep"),
     f"{{file}}: guar_ladder must be a ladder of {LADDERS}; it is not at point_id [{T1}]"),
    *[(f"{c} the tables lack", _set(c, [p], "annuitant_x"),
       f"{{file}}: each annuitant table a point reads, mort_table_issue, annuitant_revised "
       f"on a commencement or ratchet point and mort_table_struck where set, must be a "
       f"table of {MORT} and {ANCHOR} for the point's sex; it is not at point_id [{p}]")
      for c, p in (("mort_table_issue", T1),)],
    # the rules' order: each row breaks two rules and is named by the first, one in each
    # stretch of the list (JPLIB-SEC-PLAN.md §4, *Decided at the review of M17*); rules
    # 22 to 24 read the tables as well, and ZERO_DIVISORS holds their stretches
    ("a missing column and a point_id twice",
     _then(_drop("premium_pp"), lambda t: t.rename(index={D12: D240})),
     "{file} has no premium_pp column"),
    ("a point_id twice and a count", _then(lambda t: t.rename(index={D12: D240}),
                                           _set("policy_count", [T1], -1.0)),
     f"{{file}}: point_id [{D240}] appears more than once"),
    ("a duration not whole and past the horizon", _set("duration_mth", [F13], -121.5),
     f"{{file}}: duration_mth must be a whole number of months; it is not at point_id "
     f"[{F13}]"),
    ("past the horizon and a flag", _then(_set("duration_mth", [F13], -121),
                                          _set("loan_on", [F13], 2)),
     f"{{file}}: duration_mth must be -120 or more, a contract issued at most 120 months "
     f"after the valuation date; it is not at point_id [{F13}]"),
    ("a sex and an issue age", _then(_set("sex", [T1], "X"), _set("issue_age", [T1], 40.5)),
     f"{{file}}: sex must be M or F; it is not at point_id [{T1}]"),
    ("a premium term neither the sum nor on the menu", _set("premium_term_y", [T1], 7),
     f"{{file}}: annuity_start_age must be issue_age + premium_term_y + defer_gap_y; it is "
     f"not at point_id [{T1}]"),
    ("a premium term off the menu and a premium",
     _then(_set("premium_term_y", [T1], 7), _set("defer_gap_y", [T1], 18),
           _set("premium_pp", [T1], 0.0)),
     f"{{file}}: premium_term_y must be 5, 10, 15 or 20 years, or the whole deferral, "
     f"jeongi nap, defer_gap_y 0, of 5 years or more; it is not at point_id [{T1}]"),
    ("a dividend on a mubaedang point and a holiday",
     _then(_set("div_rate", [T1], 0.002), _set("holiday_years", [T1], 4)),
     f"{{file}}: div_rate must be 0 on a mubaedang point, par 0; it is not at point_id "
     f"[{T1}]"),
    ("a holiday and a survival", _then(_set("holiday_years", [T9], 4),
                                       _set("lives_if_init", [T9], 1.5)),
     f"{{file}}: holiday_years must be at most holiday_max_years, 3; it is not at point_id "
     f"[{T9}]"),
    ("a blank fund and a loan", _then(_set("av_pp_init", [D200], math.nan),
                                      _set("loan_pp_init", [D200], -1.0)),
     f"{{file}}: av_pp_init must be a finite number on a contract in force at or before "
     f"its yeongeum gaesiil; it is not at point_id [{D200}]"),
    ("a loan and blank dividends", _then(_set("loan_pp_init", [D200], -1.0),
                                         _set("div_acc_pp_init", [D200], math.nan)),
     f"{{file}}: loan_pp_init must be a number, 0 or more, on a loan point valued after "
     f"the draw and at or before its yeongeum gaesiil; it is not at point_id [{D200}]"),
    ("blank dividends and an annuity", _then(_set("div_acc_pp_init", [D200], math.nan),
                                             _set("annuity_amount_pp_init", [D200], 1.0)),
     f"{{file}}: div_acc_pp_init must be a finite number on a baedang point in force at or "
     f"before its yeongeum gaesiil; it is not at point_id [{D200}]"),
    ("a blank survival to the switch and a blank vintage struck",
     _then(_set("surv_to_payout_init", [D325], math.nan),
           _set("mort_table_struck", [D325], math.nan)),
     f"{{file}}: surv_to_payout_init must be a number above 0, at most 1 and at least "
     f"lives_if_init on a jongsin yeongeum-hyeong point valued inside its bojeung jigeup "
     f"gigan; it is not at point_id [{D325}]"),
    ("a count and a duration", _then(_set("policy_count", [D12], -1.0),
                                     _set("duration_mth", [D12], 12.5)),
     f"{{file}}: policy_count must be a number, zero or more; it is not at point_id "
     f"[{D12}]"),
    ("a flag and a sex", _then(_set("loan_on", [T1], 2), _set("sex", [T1], "X")),
     _flag("loan_on", f"[{T1}]")),
    ("an issue age and the sum", _then(_set("issue_age", [T1], 40.5),
                                       _set("annuity_start_age", [T1], 66)),
     _whole("issue_age", f"[{T1}]")),
    ("a premium and a dividend", _then(_set("premium_pp", [T9], 0.0),
                                       _set("div_rate", [T9], -1.0)),
     f"{{file}}: premium_pp must be a number above 0; it is not at point_id [{T9}]"),
    ("premiums paid past every month's and a blank fund",
     _then(_set("cum_prem_pp_init", [D12], 7000000.0), _set("av_pp_init", [D12], math.nan)),
     _PAID_BOUNDS.format(points=f"[{D12}]")),
    ("a survival and the premiums paid", _then(_set("lives_if_init", [D12], 1.5),
                                               _set("cum_prem_pp_init", [D12], -1.0)),
     _lives(f"[{D12}]")),
    ("an annuity and the survival to the switch",
     _then(_set("annuity_amount_pp_init", [D301], math.nan),
           _set("surv_to_payout_init", [D301], math.nan)),
     f"{{file}}: annuity_amount_pp_init must be a number, 0 or more, on a contract valued "
     f"after its yeongeum gaesiil; it is not at point_id [{D301}]"),
    ("a vintage struck and a path", _then(_set("mort_table_struck", [D325], math.nan),
                                         _set("decl_path_id", [D325], "nowhere")),
     f"{{file}}: mort_table_struck must be set on a ratchet jongsin yeongeum-hyeong point "
     f"valued after its yeongeum gaesiil; it is not at point_id [{D325}]"),
]

# The labels the malformed extract and the other extracts are written under: the committed
# rows in their order, each labelled otherwise than by its position plus one
# (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*).
EXTRACT_LABELS = tuple(range(len(ALL) + 110, 110, -1))


def _extract():
    """The committed table as an in-force extract: without the generator's columns, under
    :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    return extract


@pytest.fixture(scope="module")
def malformed(tmp_path_factory):
    """One copy of the product directory holding every malformed table of
    :data:`MALFORMED`, each under a file name of its own, relabelled to
    :data:`EXTRACT_LABELS`; the model read from it, and the file of each case."""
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
    """``message`` with each committed label in a ``point_id [...]`` list relabelled."""
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))

    def named(found):
        labels = [relabel.get(int(n), int(n)) for n in re.findall(r"-?\d+", found.group(1))]
        return "point_id [" + ", ".join(str(n) for n in labels) + "]"
    return re.sub(r"point_id \[([-\d, ]+)\]", named, message)


@pytest.mark.parametrize("case, edit, message", MALFORMED, ids=[c[0] for c in MALFORMED])
def test_a_malformed_in_force_row_is_refused_naming_its_point(malformed, case, edit,
                                                               message):
    """Each malformed table is refused as it is read, naming its fault and its points (T5).

    ``Data.model_point_table`` checks its rules in turn (its docstring), so each case breaks
    one rule, each threshold one float past its edge, or two, and is refused by the first,
    by its whole message, the points named by their labels, which are not their positions.
    """
    model, files = malformed
    model.Data.model_point_file = files[case]
    _refused_exactly(model.Data.model_point_table,
                     _relabelled(message.format(file=files[case])))


# Joins a table edit takes away: a lapse basis the lapse table lacks, and the revised
# vintage a commencement point reads, which the tables lack for its sex.
JOINS = [
    ("a lapse basis the table lacks", {LAPSE: lambda t: t[t["basis"] != "savings"]},
     f"{TABLE}: lapse_basis must be a basis of {LAPSE}; it is not at point_id "),
    ("the revised vintage the tables lack",
     {MORT: lambda t: t[~((t["table"] == "annuitant_revised") & (t["sex"] == "M"))],
      ANCHOR: lambda t: t[~((t["table"] == "annuitant_revised") & (t["sex"] == "M"))]},
     f"{TABLE}: each annuitant table a point reads, mort_table_issue, annuitant_revised on "
     f"a commencement or ratchet point and mort_table_struck where set, must be a table of "
     f"{MORT} and {ANCHOR} for the point's sex; it is not at point_id "),
]


@pytest.mark.parametrize("case, edits, message", JOINS, ids=[c[0] for c in JOINS])
def test_a_join_the_tables_do_not_hold_is_refused_naming_its_points(tmp_path, case, edits,
                                                                    message):
    """A model point naming a basis or a vintage the tables do not hold is refused by
    ``Data``'s last rule, naming every point that reads it, when the table edit takes the
    rows away: the savings points, and the commencement and ratchet points, male."""
    committed = _committed()
    model = mx.read_model(_sec_inputs(tmp_path, committed, edits), name=_name("join"))
    try:
        with pytest.raises(Exception) as excinfo:
            model.Data.model_point_table()
        text = _raised(excinfo.value)
        assert text.startswith(f"ValueError: {message}"), text
        named = [int(n) for n in re.findall(r"\d+", text.rsplit("point_id", 1)[1])]
        if "lapse" in case:
            want = [p for p in committed.index
                    if committed.at[p, "lapse_basis"] == "savings"]
        else:
            want = [p for p in committed.index
                    if committed.at[p, "mort_vintage"] != "issue"
                    and committed.at[p, "sex"] == "M"]
        assert named == want, (named, want)
    finally:
        model.close()


HORIZONS = [(120, None), (25, None), (24, "later"), (0, "no future"), (-1, "negative"),
            (24.0, "later"), (-1.0, "negative"),
            *[(value, "not finite") for value in (math.nan, math.inf, -math.inf)],
            *[(value, "not whole") for value in (24.5, -0.5)], (120.0, None)]


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` bounds how far ahead a point may be issued (D4).

    120 as shipped; lowered to 25 the committed table still reads, at 24 the point issued
    25 months on is refused, at 0 every future point; a negative horizon, one not finite
    and one not whole are refused themselves, a whole float read as its int.
    """
    committed = _committed()
    futures = [_label(committed, "future", p, k) for p, k in ((8, -13), (9, -25))]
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
                _refused_exactly(model.Data.model_point_table,
                                 refusals[kind].format(horizon))
    finally:
        model.close()


# Data.holiday_max_years_max, as (the bound, the pricing table's holiday_max_years or None
# for the shipped 3, the outcome): the shipped 3, and 3.0, read as its int; 2, below the
# shipped table's 3, and 2.0, its other form, each refused printing 2; 3.0 below a table's
# 4, refused printing 3; and the bound itself refused where it is negative, not finite or
# not whole, which the compiled model's int would cut.
HOLIDAY_BOUNDS = [(3, None, None), (3.0, None, None), (2, None, "past"), (2.0, None, "past"),
                  (3.0, 4, "past"), (-1, None, "negative"), (-1.0, None, "negative"),
                  *[(value, None, "not finite") for value in (math.nan, math.inf, -math.inf)],
                  *[(value, None, "not whole") for value in (2.5, -0.5)]]


def test_the_longest_napip_yuye_is_a_reference_the_pricing_table_is_held_to(tmp_path):
    """``Data.holiday_max_years_max`` bounds the pricing table's ``holiday_max_years``, the
    longest 납입유예, which ``spec_sec.py`` sizes the caches from (M20's review, finding 1).

    A 납입유예 lengthens a 확정기간연금형 frame from issue, ``12 (Y - x + h + k)``, and
    ``Pension_KR_S`` bounds ``holiday_max_years`` by nothing, so that past the caches the
    compiled model would raise ``IndexError`` where modelx projects.  3 as shipped, the
    product's three spells of a year (``pricing_table.csv``'s provenance): the shipped table
    is read at 3 and at 3.0, a whole float read as its int; a bound below the table's value
    refuses it by file and line, printing the bound as the compiled model holds it, an int,
    in both of its forms; and a bound that is negative, not finite or not whole is refused
    itself (:data:`HOLIDAY_BOUNDS`).  The pricing table's 4 past the shipped bound is
    :data:`UNREADABLE`'s, and the compiled refusal test runs every case compiled.
    """
    model = mx.read_model(_sec_inputs(tmp_path / "shipped", _committed()),
                          name=_name("holiday_bound"))
    tables = {}
    try:
        assert model.Data.holiday_max_years_max == 3
        assert type(model.Data.holiday_max_years_max) is int
        refusals = {
            "negative": "holiday_max_years_max must be 0 years or more, not {:.0f}",
            "not finite": "holiday_max_years_max must be a finite number of years, not {}",
            "not whole": "holiday_max_years_max must be a whole number of years, not {}"}
        for bound, years, kind in HOLIDAY_BOUNDS:
            if years is not None and years not in tables:
                tables[years] = mx.read_model(
                    _sec_inputs(tmp_path / f"years{years}", _committed(),
                                {PRICING: _pricing_item("holiday_max_years", years)}),
                    name=_name("holiday_years"))
            target = tables[years] if years is not None else model
            target.Data.holiday_max_years_max = bound
            if kind is None:
                assert len(target.Data.pricing_values()) > 0, bound
                assert len(target.Data.model_point_table()) == len(_committed()), bound
            elif kind == "past":
                _refused_exactly(target.Data.pricing_values,
                                 _HOLIDAY_PAST.format(int(bound)))
            else:
                _refused_exactly(target.Data.pricing_values,
                                 refusals[kind].format(float(bound)))
            target.Data.holiday_max_years_max = 3
    finally:
        for other in (model, *tables.values()):
            other.close()


def _run_sec(script, *args, check=True):
    """Run ``script``, a copy of ``run_sec.py``, with ``args``: its ASCII output, or the
    completed process where ``check`` is false.  The runner writes UTF-8 on every platform,
    as the harness's own runs do: a pipe on Windows takes the ANSI code page otherwise,
    which writes a refusal's Korean as backslash escapes no message test finds."""
    done = subprocess.run([sys.executable, str(script), *args], capture_output=True,
                          timeout=600,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if not check:
        return done
    assert done.returncode == 0, done.stderr.decode(errors="replace")
    assert done.stdout.isascii(), "run_sec.py printed a non-ASCII character"
    return done.stdout.decode("ascii").replace("\r\n", "\n")


def test_a_point_past_its_frame_is_refused_by_proj_len(tmp_path):
    """A point whose frame ended at or before the valuation date is refused by
    ``proj_len()``, naming it, and by the runner's block, before any frame prints (R1).

    The anchor restated in its last month, 971, moved to 972, its frame's end.
    """
    moved = _label(_committed(), "derived", 1, 965)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 972))
    message = (f"point_id {moved}: duration_mth 972 is at or past the end of the frame, "
               f"policy month 972")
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


def _omega_of(vintage, sex, age):
    """An edit of the anchor table setting ``vintage``'s terminal age for ``sex`` to
    ``age``."""
    def edit(table):
        table = table.copy()
        at = ((table["table"] == vintage) & (table["sex"] == sex)
              & (table["item"] == "omega_age"))
        table["value"] = table["value"].astype(object)
        table.loc[at, "value"] = age
        return table
    return edit


def _low_omega(age):
    """An edit of the anchor table setting the male issue vintage's terminal age to
    ``age``."""
    return _omega_of("annuitant_issue", "M", age)


# Each point the contract does not issue: (case, edit of the committed table, References
# set, table edits, the point, its refusal, its frame as shipped where a Reference moves).
NOT_ISSUED = [
    ("an issue age below issue_age_min", None, {"issue_age_min": 41}, {}, T1,
     f"point_id {T1}: the issue age, 40, is below issue_age_min, 41", 972),
    ("an issue age below issue_age_min, an int", None, {"issue_age_min": 41.0}, {}, T1,
     f"point_id {T1}: the issue age, 40, is below issue_age_min, 41", 972),
    ("a yeongeum gaesi nai below 55",
     _then(_set("issue_age", [T1], 29), _set("annuity_start_age", [T1], 54)), {}, {}, T1,
     f"point_id {T1}: the yeongeum gaesi nai, 54, is outside annuity_start_age_min to "
     f"annuity_start_age_max, 55 to 80", None),
    ("a yeongeum gaesi nai above 80",
     _then(_set("issue_age", [T1], 56), _set("annuity_start_age", [T1], 81)), {}, {}, T1,
     f"point_id {T1}: the yeongeum gaesi nai, 81, is outside annuity_start_age_min to "
     f"annuity_start_age_max, 55 to 80", None),
    ("annuity_start_age_min raised", None, {"annuity_start_age_min": 56}, {}, T6,
     f"point_id {T6}: the yeongeum gaesi nai, 55, is outside annuity_start_age_min to "
     f"annuity_start_age_max, 56 to 80", 240),
    ("a terminal age above omega_age_max", None, {"omega_age_max": 119}, {}, T1,
     f"point_id {T1}: the terminal age of annuitant_issue, 120, is above omega_age_max, "
     f"119", 972),
    ("the revised vintage's terminal age above omega_age_max", None, {},
     {ANCHOR: _omega_of("annuitant_revised", "M", 121)}, _label(_committed(), "twin", 7, 0),
     f"point_id {_label(_committed(), 'twin', 7, 0)}: the terminal age of "
     f"annuitant_revised, 121, is above omega_age_max, 120", None),
    ("a guarantee a year past the terminal age", None, {}, {ANCHOR: _low_omega(83)}, T3,
     f"point_id {T3}: the bojeung jigeup gigan, 20 years from the yeongeum gaesi nai 65, "
     f"runs past the terminal age, 83", None),
    ("a loan a float past its cap",
     lambda t: _set("loan_pp_init", [D200], _cap_and_a_cent(t))(t), {}, {}, D200, None,
     None),
    # proj_len()'s order: each row breaks two stretches either side of a boundary and is
    # named by the first (JPLIB-SEC-PLAN.md §4, *Decided at the review of M17*)
    ("an issue age and a yeongeum gaesi nai",
     _then(_set("issue_age", [T1], 56), _set("annuity_start_age", [T1], 81)),
     {"issue_age_min": 57}, {}, T1,
     f"point_id {T1}: the issue age, 56, is below issue_age_min, 57", None),
    ("a yeongeum gaesi nai and a terminal age",
     _then(_set("issue_age", [T1], 56), _set("annuity_start_age", [T1], 81)),
     {"omega_age_max": 119}, {}, T1,
     f"point_id {T1}: the yeongeum gaesi nai, 81, is outside annuity_start_age_min to "
     f"annuity_start_age_max, 55 to 80", None),
    ("both terminal ages above omega_age_max on the commencement vintage", None, {},
     {ANCHOR: _then(_omega_of("annuitant_issue", "M", 121),
                    _omega_of("annuitant_revised", "M", 121))},
     _label(_committed(), "twin", 7, 0),
     f"point_id {_label(_committed(), 'twin', 7, 0)}: the terminal age of annuitant_issue, "
     f"121, is above omega_age_max, 120", None),
    ("a terminal age and a guarantee past it", None, {"omega_age_max": 82},
     {ANCHOR: _low_omega(83)}, T3,
     f"point_id {T3}: the terminal age of annuitant_issue, 83, is above omega_age_max, 82",
     None),
    ("a guarantee past the terminal age and a point past its frame", None, {},
     {ANCHOR: _low_omega(83)}, _label(_committed(), "derived", 3, 481),
     f"point_id {_label(_committed(), 'derived', 3, 481)}: the bojeung jigeup gigan, 20 "
     f"years from the yeongeum gaesi nai 65, runs past the terminal age, 83", None),
]


def _cap_and_a_cent(table):
    """The anchor's every-module point's 해약환급금 at its valuation date, the cap its loan
    is held to, plus a cent and one float: the first loan the frame refuses."""
    fund = float(table.at[D200, "av_pp_init"])
    return math.nextafter(fund + 0.01, math.inf)


@pytest.mark.parametrize(
    "case, edit, refs, edits, point, message, frame",
    NOT_ISSUED, ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, edits, point,
                                                                    message, frame):
    """A point the contract does not issue is refused by ``proj_len()``, naming it and the
    bound, just past each bound (T5).

    The issue age below ``issue_age_min``, the 연금개시나이 outside its two bounds, a table's
    terminal age above ``omega_age_max``, a guarantee running past the terminal age, and a
    loan a cent past the 해약환급금 it is capped at; each bound printed as the compiled model
    will hold it, an int, also when it is set as a float.  Where a Reference moves, the
    point projects its whole frame as shipped.  And ``proj_len()``'s order: four rows each
    break two stretches either side of a boundary, the issue age and the 연금개시나이, the
    연금개시나이 and a terminal age, a terminal age and the guarantee, the guarantee and the
    frame, and each is named by the first.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t), edits)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        p = _point(model, point)
        if message is None:
            cap = p.cv_pp(0)
            message = (f"point_id {point}: loan_pp_init, {p.loan_pp_init()}, is above the "
                       f"haeyak hwangeupgeum it is capped at, {cap}")
            assert p.loan_pp_init() > cap + 0.01
        _refused_exactly(p.result_cf, message)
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


_BOUNDS = ("issue_age_min", "annuity_start_age_min", "annuity_start_age_max",
           "omega_age_max")
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
NONFINITE_DOMAINS = [
    *[(f"{ref} at {name}", ref, value, f"{ref} must be a finite number, not {float(value)}")
      for ref in (*_BOUNDS, "roll_fwd_tol") for name, value in _VALUES],
    *[(f"{ref} at {half}", ref, half, f"{ref} must be a whole number, not {half}")
      for ref, half in zip(_BOUNDS, (0.5, 54.5, 80.5, 119.5))],
]

NONFINITE_CORE = frozenset({
    "issue_age_min at NaN", "annuity_start_age_min at infinity",
    "annuity_start_age_max at minus infinity", "omega_age_max at NaN",
    "roll_fwd_tol at infinity", "issue_age_min at 0.5", "omega_age_max at 119.5"})
assert NONFINITE_CORE <= {c[0] for c in NONFINITE_DOMAINS}


@pytest.mark.parametrize(
    "case, ref, value, message",
    [pytest.param(*c, id=c[0], marks=() if c[0] in NONFINITE_CORE else FULL_ONLY)
     for c in NONFINITE_DOMAINS])
def test_a_reference_not_finite_is_refused_on_every_point(tmp_path, case, ref, value,
                                                         message):
    """Each Reference of ``Projection`` set to a value no point can read is refused on every
    point, first, by ``proj_len()``, naming the point (KRLIB-SEC-PLAN.md §4, *Settled by
    Term's E step*): each contract bound not finite or not whole, and the tolerance not
    finite, on every point of an extract whose labels are not its positions, before any
    rule of the point's own; and each check refuses the tolerance too, every check reading
    ``proj_len()`` first."""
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


@pytest.mark.parametrize("grid", GRIDS)
def test_the_edges_of_the_in_force_interface_are_accepted(tmp_path, grid):
    """A zero count, whole numbers in any type, the horizon and each range's edge are read.

    A count of 0 is a point that projects zeros, here in the anchor's last months; ``84.0``
    is a whole number of months, read back as the int the policy clock counts in; a contract
    issued 120 months after the valuation date, the shipped ``future_horizon_mth``, is the
    last one the table admits.  Each range's edge is read, as one float past it is refused
    (:data:`MALFORMED`, :data:`NOT_ISSUED`): a survival of 1, in force a year; the premiums
    paid at the least a 납입유예 can leave, the holiday run from issue, and at the most, every
    month paid; a fund below 0, which a 납입유예 reaches; a loan of 0 after the draw, and
    dividends of 0 where none is declared; a loan at its cap and a cent; an annuity and its
    평가액 of 0, on the every-module point past its guarantee, whose loan nets against its
    fund; a 평가액 at its 100.1% floor, which the floor point in payment holds exactly, and one
    float below it, which the floor's 1e-12 of slack admits, written in a text pandas 3.0's
    and 3.1's parsers both read as itself and read so, on the anchor past its guarantee
    paying ₩6,293,000 a year; and an annuity at the most its 평가액 strikes on either form, on
    the certain form's last instalment and the anchor's last months; a survival to the
    switch equal to the survival, and of 1; a survival of 0 on the 확정기간연금형 in payment, whose
    instalments outlive the annuitant, and in its deferral counting no contract; a survival
    one float above 0 on the anchor in its deferral; the 추가납입 at its 200% cap and the
    contribution at its ceiling; and the 납입유예 at its three years.  And each bound and menu
    term of the contract projects: an issue age of 0 with a 연금개시나이 of 55, a 연금개시나이 of 80,
    the 15년납, the one term of the menu no committed point holds, and the 전기납 of 8 years, off
    the menu of 5, 10, 15 and 20 the other premium terms keep, with a one-year 납입유예 from the
    model-wide year 8, the latest the rule admits.  The default run reads the interface's
    edges, each on the point that carries it, and the full grid projects the contract's,
    each on a twin, over its frame, with every check.
    """
    committed = _committed()
    last = _label(committed, "derived", 1, 965)
    early = _label(committed, "derived", 1, 84)
    first = _label(committed, "derived", 1, 12)
    drawn = _label(committed, "derived", 9, 200)
    capped = _label(committed, "derived", 9, 324)
    nil = _label(committed, "derived", 9, 444)
    level = _label(committed, "derived", 1, 301)
    female = _label(committed, "derived", 2, 301)
    certain = _label(committed, "derived", 4, 659)
    late = _label(committed, "future", 8, -13)
    t2 = _label(committed, "twin", 2, 0)
    holiday = _label(committed, "derived", 9, 100)
    draw = _label(committed, "derived", 9, 180)
    floored = _label(committed, "derived", 6, 61)
    unborn = _label(committed, "derived", 6, 30)
    faint = _label(committed, "derived", 1, 125)
    under = _label(committed, "derived", 1, 420)

    def edit(table):
        table = _set("policy_count", [last], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [late], -120.0)(table)
        cap = float(table.at[capped, "av_pp_init"]) + 0.01
        strikes = {point: _held_at_most(_strike_most(
            float(table.at[point, "annuity_fund_net_pp_init"]), point == certain))
            for point in (certain, last)}
        return _then(
            _set("lives_if_init", [first], 1.0),
            _set("cum_prem_pp_init", [holiday], 38000000.0),
            _set("cum_prem_pp_init", [draw], 90000000.0),
            _set("div_rate", [drawn], 0.0),
            _set("av_pp_init", [early], -1000000.0),
            _set("loan_pp_init", [drawn], 0.0), _set("div_acc_pp_init", [drawn], 0.0),
            _set("loan_pp_init", [capped], cap),
            _set("annuity_amount_pp_init", [nil], 0.0),
            _set("annuity_fund_net_pp_init", [nil], 0.0),
            _set("surv_to_payout_init", [level], float(table.at[level, "lives_if_init"])),
            _set("surv_to_payout_init", [female], 1.0),
            _set("lives_if_init", [certain], 0.0),
            _set("annuity_amount_pp_init", [certain], strikes[certain]),
            _set("annuity_amount_pp_init", [last], strikes[last]),
            _set("policy_count", [unborn], 0.0), _set("lives_if_init", [unborn], 0.0),
            _set("lives_if_init", [faint], math.nextafter(0.0, 1.0)),
            _set("premium_pp", [under], _FLOORED_PREMIUM),
            _set("cum_prem_pp_init", [under], _FLOORED_PREMIUM / 12.0 * 240),
            _set("annuity_fund_net_pp_init", [under], math.nextafter(
                _FUND_RATIO * (_FLOORED_PREMIUM / 12.0 * 240), 0.0)),
            _set("addl_prem_pp", [T3], 7200000.0), _set("addl_prem_pp", [T5], 6000000.0),
            _set("holiday_years", [T4], 3),
            _set("issue_age", [T1], 0), _set("defer_gap_y", [T1], 35),
            _set("annuity_start_age", [T1], 55),
            _set("defer_gap_y", [t2], 20), _set("annuity_start_age", [t2], 80),
            _set("premium_term_y", [T5], 15), _set("defer_gap_y", [T5], 15),
            _set("premium_term_y", [T6], 8), _set("annuity_start_age", [T6], 58),
            _set("holiday_years", [T6], 1))(table)

    model = _read_edited(tmp_path, edit)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, last).result_cf()
        assert len(df) == 7 and (df == 0.0).all().all()
        p = _point(model, early)
        assert p.duration_mth(0) == 84 and type(p.duration_mth(0)) is int
        assert p.av_pp(0) == -1000000.0 and p.cv_pp(0) == 0.0
        p = _point(model, first)
        assert p.lives_if(0) == 1.0
        assert _point(model, holiday).cum_prem_pp(0) == 38000000.0
        assert _point(model, draw).cum_prem_pp(0) == 90000000.0
        p = _point(model, late)
        assert (p.t_entry(), p.proj_len(), p.pols_new_biz(120)) == (120, 1092, 1.0)
        p = _point(model, drawn)
        assert p.loan_pp(0) == 0.0 and p.div_acc_pp(0) == 0.0 == p.div_acc_pp(1)
        p = _point(model, capped)
        assert p.loan_pp(0) == p.cv_pp(0) + 0.01 and p.proj_len() == 648
        p = _point(model, nil)
        assert p.annuity_amount_pp() == 0.0 and p.annuity_pp(0) == 0.0
        assert p.claims(0, _code(p, "ANNUITY")) == 0.0 < p.pols_if(0)
        p = _point(model, level)
        assert p.pols_if(0) == p.policy_count()
        p = _point(model, female)
        assert p.lives_if_base() == 1.0 and p.pols_if(0) == p.policy_count()
        p = _point(model, certain)
        assert p.lives_if(0) == 0.0 and p.pols_if(0) == p.policy_count()
        assert p.annuity_pp(0) == p.annuity_amount_pp() / 12.0
        assert p.annuity_amount_pp() > 11.9 * p.annuity_fund_net_pp()
        p = _point(model, last)
        assert p.annuity_amount_pp() > 1.8 * p.annuity_fund_net_pp()
        p = _point(model, floored)
        assert p.annuity_fund_net_pp() == _FUND_RATIO * p.cum_prem_pp(0)
        df = _point(model, unborn).result_cf()
        assert p.proj_len() > 0 and (df == 0.0).all().all()
        p = _point(model, faint)
        assert p.lives_if(0) == math.nextafter(0.0, 1.0) and p.pols_if(0) > 0.0
        p = _point(model, under)
        floor = _FUND_RATIO * p.cum_prem_pp(0)
        assert floor == _FUND_RATIO * (_FLOORED_PREMIUM / 12.0 * 240)
        assert p.annuity_fund_net_pp() == math.nextafter(floor, 0.0)
        assert floor * (1.0 - 1e-12) <= p.annuity_fund_net_pp() < floor
        for point in (early, first, holiday, draw, drawn, capped, nil, level, female,
                      certain):
            p = _point(model, point)
            assert all(p.cells[check]() for check in CHECK_CELLS), point
        del p
        for point, months in ((T1, 1452), (t2, 972), (T3, 912), (T4, 696), (T5, 480),
                              (T6, 288)):
            p = _point(model, point)
            assert p.proj_len() == months, point
            if grid == "full":
                assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all(), point
                assert all(p.cells[check]() for check in CHECK_CELLS), point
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
# the anchor's twin.  The model point table reads every table but the expense table as it
# checks and joins its rows, so a fault in any of them is refused as the table is read, and
# the expense table is read by the first expense.  The lines are the shipped files':
# mort_table.csv holds annuitant_issue M at ages 0 to 120 on lines 2 to 122, F on lines 123
# to 243, then annuitant_revised M on lines 244 to 364 and F on lines 365 to 485;
# mort_anchor_table.csv the five law items and the terminal age of each table and sex on
# lines 2 to 21, the improvement factors on lines 22 to 25 and the published anchor rates
# after; lapse_table.csv the pension basis on lines 2 to 9, from year 0, 1, 2, 3, 5 and 10
# of the premium-paying segment, then paid_up and in_payment, and the savings basis so on
# lines 10 to 17; decl_rate_table_sec.csv base, floor and hybrid's 0 and 60 on lines 2 to 5,
# then the re-based copies; guar_rate_table_sec.csv the modal ladder's years 0, 5 and 10 on
# lines 2 to 4; and the item tables their items in the order of their docstrings.


def _written(column, value, where):
    """An edit of a table that writes ``value`` into ``column`` on the rows ``where``
    picks."""
    def edit(table):
        cells = table[column].astype(object)
        cells[where(table)] = value
        return table.assign(**{column: cells})
    return edit


def _mort(table, sex, age):
    return lambda t: (t["table"] == table) & (t["sex"] == sex) & (t["age"] == age)


def _item_of(table, sex, item):
    return lambda t: (t["table"] == table) & (t["sex"] == sex) & (t["item"] == item)


def _key_is(column, value):
    return lambda t: t[column] == value


def _keys(**values):
    return lambda t: np.logical_and.reduce([t[c] == v for c, v in values.items()])


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


def _appended(**row):
    return lambda table: pd.concat([table, pd.DataFrame([row])], ignore_index=True)


def _without(column):
    return lambda table: table.drop(columns=column)


def _on_line(file, words, line):
    return f"{file}: {words}; it is not on line [{line}]"


_PAST_1 = math.nextafter(1.0, 2.0)
_PENSION_PP = {"basis": "pension", "segment": "premium_paying"}
_SAVINGS_PP = {"basis": "savings", "segment": "premium_paying"}
_YEARS = "a whole number, 0 or more, below 2**53"


def _law_overflows(c):
    """Whether ``c ** 119``, the male issue table's law at the oldest age ``mort_anchors``'
    rule 6 reads, its setback 0 and its terminal age 120, passes the largest float."""
    try:
        return not math.isfinite(c ** 119.0)
    except OverflowError:
        return True


# The law's domain at its edge (M20's review, finding 6): rule 6 refuses a law whose power
# c ** y passes the largest float at an age a projection reads, reading the overflow
# itself, alike in both engines (M20's Departures 19); on the male issue table the oldest
# power it reads is c ** 119, so the largest law_c a table holds as itself at which it is
# finite, about 389.38, and the smallest past it, one float on.
_LAW_PAST, _LAW_EDGE = _held_edge(_law_overflows, 1.0, 1e10)
_LAW_REFUSED = (f"{ANCHOR}: the law of annuitant_issue M, A + B c**y, yields no rate at "
                f"age 119, which a projection reads; its parameters are outside the law's "
                f"domain")

# The bound of the pricing table's holiday_max_years, Data.holiday_max_years_max, 3, its
# refusal as it prints it.
_HOLIDAY_PAST = (f"{PRICING}: holiday_max_years must be at most holiday_max_years_max, {{}}, "
                 f"the longest napip yuye the caches are sized for (spec_sec.py); it is not "
                 f"on line [24]")

# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every point reads every table, each Data cell checking its whole table, so a
# value no point reads is refused too: the revised female rate at 41, and the anchor
# table's revised items, which no shipped point reads.  Each key read as a whole number is
# refused at a half (KRLIB-SEC-PLAN.md §4, *Decided at the review of M1*), and each range
# one float past its edge, which TABLE_EDGES holds read: the law's domain among them, at
# the law one float past its edge (M20's review, finding 6); and the pricing table's
# holiday_max_years a year past Data.holiday_max_years_max, 3, the longest 납입유예 the
# caches are sized for (M20's review, finding 1).
UNREADABLE = [
    # mort_table.csv
    ("no mort_rate column", MORT, _without("mort_rate"), "mort_rates",
     f"{MORT} has no mort_rate column", 1),
    ("a blank table", MORT, _written("table", math.nan, _mort("annuitant_issue", "M", 30)),
     "mort_rates", _on_line(MORT, "table must be text", 32), 1),
    ("an unknown sex", MORT, _written("sex", "X", _mort("annuitant_issue", "F", 60)),
     "mort_rates", _on_line(MORT, "sex must be M or F", 183), 1),
    ("an age at a half", MORT, _written("age", 60.5, _mort("annuitant_issue", "M", 60)),
     "mort_rates", _on_line(MORT, "age must be a whole number, 0 or more", 62), 1),
    ("a text age", MORT, _written("age", "x40", _mort("annuitant_issue", "F", 40)),
     "mort_rates", _on_line(MORT, "age must be a whole number, 0 or more", 163), 1),
    ("an age below 0", MORT, _written("age", -1, _mort("annuitant_revised", "M", 0)),
     "mort_rates", _on_line(MORT, "age must be a whole number, 0 or more", 244), 1),
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _mort("annuitant_issue", "M", 70)),
     "mort_rates", _on_line(MORT, "age must be below 2**53", 72), 1),
    ("an age twice", MORT, _repeated(_mort("annuitant_issue", "F", 90)), "mort_rates",
     f"{MORT}: each (table, sex, age) must appear once; one appears twice on line "
     f"[213, 486]", 1),
    ("an age missing", MORT, _dropped(_mort("annuitant_issue", "M", 75)), "mort_rates",
     f"{MORT}: the ages of annuitant_issue M must run without a gap from its first, 0; no "
     f"line holds age 75", 1),
    ("a blank mortality rate", MORT,
     _written("mort_rate", math.nan, _mort("annuitant_issue", "M", 50)), "mort_rates",
     _on_line(MORT, "mort_rate must be a number from 0 to 1", 52), 1),
    ("a text mortality rate", MORT,
     _written("mort_rate", "low", _mort("annuitant_issue", "M", 45)), "mort_rates",
     _on_line(MORT, "mort_rate must be a number from 0 to 1", 47), 1),
    ("an infinite mortality rate", MORT,
     _written("mort_rate", math.inf, _mort("annuitant_issue", "F", 80)), "mort_rates",
     _on_line(MORT, "mort_rate must be a number from 0 to 1", 203), 1),
    ("a negative mortality rate", MORT,
     _written("mort_rate", _FIRST_BELOW_0, _mort("annuitant_revised", "F", 41)),
     "mort_rates", _on_line(MORT, "mort_rate must be a number from 0 to 1", 406), 1),
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", _PAST_1, _mort("annuitant_issue", "M", 119)), "mort_rates",
     _on_line(MORT, "mort_rate must be a number from 0 to 1", 121), 1),
    # mort_anchor_table.csv
    ("no value column", ANCHOR, _without("value"), "mort_anchors",
     f"{ANCHOR} has no value column", 1),
    ("an item twice", ANCHOR, _repeated(_item_of("annuitant_issue", "M", "law_a")),
     "mort_anchors", f"{ANCHOR}: each (table, sex, item) must appear once; one appears "
     f"twice on line [2, 36]", 1),
    ("an item missing", ANCHOR, _dropped(_item_of("annuitant_revised", "F", "law_b")),
     "mort_anchors", f"{ANCHOR}: annuitant_revised F must hold law_a, law_b, law_c, "
     f"age_setback, improve_factor, omega_age; it lacks law_b", 1),
    ("a terminal age without rates", ANCHOR,
     _appended(table="annuitant_other", sex="M", item="omega_age", value=120,
               provenance="[std]"), "mort_anchors",
     f"{ANCHOR}: each table and sex given a terminal age must have rates in {MORT}; it has "
     f"none on line [36]", 1),
    ("a blank law parameter", ANCHOR,
     _written("value", math.nan, _item_of("annuitant_issue", "M", "law_a")), "mort_anchors",
     _on_line(ANCHOR, "value must be a finite number on each item a formula reads", 2), 1),
    ("an infinite setback", ANCHOR,
     _written("value", math.inf, _item_of("annuitant_issue", "F", "age_setback")),
     "mort_anchors",
     _on_line(ANCHOR, "value must be a finite number on each item a formula reads", 10), 1),
    ("a text improvement", ANCHOR,
     _written("value", "0.85x", _item_of("annuitant_revised", "M", "improve_factor")),
     "mort_anchors",
     _on_line(ANCHOR, "value must be a finite number on each item a formula reads", 24), 1),
    ("a law_c of 0", ANCHOR,
     _written("value", 0.0, _item_of("annuitant_issue", "M", "law_c")), "mort_anchors",
     _on_line(ANCHOR, "law_c must be above 0", 4), 1),
    ("an improvement one float below 0", ANCHOR,
     _written("value", _FIRST_BELOW_0,
              _item_of("annuitant_revised", "F", "improve_factor")),
     "mort_anchors", _on_line(ANCHOR, "improve_factor must be 0 or more", 25), 1),
    *[(f"a terminal age of {name}", ANCHOR,
       _written("value", value, _item_of(table, sex, "omega_age")), "mort_anchors",
       _on_line(ANCHOR, "omega_age must be a whole number, 1 or more, below 2**53", line),
       1)
      for name, value, table, sex, line in (
          ("119.5", 119.5, "annuitant_issue", "M", 6),
          ("0", 0, "annuitant_issue", "F", 11),
          ("2**53", 2.0 ** 53, "annuitant_revised", "M", 16))],
    ("a terminal age past the rates", ANCHOR,
     _written("value", 122, _item_of("annuitant_issue", "F", "omega_age")), "mort_anchors",
     f"{ANCHOR}: annuitant_issue F has terminal age 122, but {MORT} gives its rates only "
     f"to age 120, short of 121", 1),
    ("a law outside its domain", ANCHOR,
     _written("value", 1e10, _item_of("annuitant_issue", "M", "law_c")), "mort_anchors",
     f"{ANCHOR}: the law of annuitant_issue M, A + B c**y, yields no rate at age 31, which "
     f"a projection reads; its parameters are outside the law's domain", 1),
    ("a law one float past its domain's edge", ANCHOR,
     _written("value", _LAW_PAST, _item_of("annuitant_issue", "M", "law_c")),
     "mort_anchors", _LAW_REFUSED, 1),
    # lapse_table.csv
    ("no lapse_rate column", LAPSE, _without("lapse_rate"), "lapse_rates",
     f"{LAPSE} has no lapse_rate column", 1),
    ("an unknown segment", LAPSE,
     _written("segment", "lapsed", _keys(basis="pension", segment="paid_up")),
     "lapse_rates", _on_line(LAPSE, "segment must be premium_paying, paid_up or in_payment",
                             8), 1),
    *[(f"a policy year of {name}", LAPSE,
       _written("from_year", value, _keys(**basis, from_year=year)), "lapse_rates",
       _on_line(LAPSE, words, line), 1)
      for name, value, basis, year, words, line in (
          ("3.5", 3.5, _PENSION_PP, 3, "from_year must be a whole number, 0 or more", 5),
          ("-1", -1, _PENSION_PP, 0, "from_year must be a whole number, 0 or more", 2),
          ("x5", "x5", _SAVINGS_PP, 5, "from_year must be a whole number, 0 or more", 14),
          ("2**53", 2.0 ** 53, _SAVINGS_PP, 10, "from_year must be below 2**53", 15))],
    ("a policy year twice", LAPSE, _repeated(_keys(**_PENSION_PP, from_year=5)),
     "lapse_rates", f"{LAPSE}: each (basis, segment, from_year) must appear once; one "
     f"appears twice on line [6, 18]", 1),
    ("a segment without its year 0", LAPSE,
     _dropped(_keys(basis="pension", segment="paid_up")), "lapse_rates",
     f"{LAPSE}: basis pension must hold a rate at from_year 0 in each segment; it lacks "
     f"paid_up", 1),
    ("a lapse rate one float past 1", LAPSE,
     _written("lapse_rate", _PAST_1, _keys(**_PENSION_PP, from_year=1)), "lapse_rates",
     _on_line(LAPSE, "lapse_rate must be a number from 0 to 1", 3), 1),
    ("a blank lapse rate", LAPSE,
     _written("lapse_rate", math.nan, _keys(**_SAVINGS_PP, from_year=2)), "lapse_rates",
     _on_line(LAPSE, "lapse_rate must be a number from 0 to 1", 12), 1),
    ("a negative lapse rate", LAPSE,
     _written("lapse_rate", _FIRST_BELOW_0, _keys(basis="savings", segment="in_payment")),
     "lapse_rates", _on_line(LAPSE, "lapse_rate must be a number from 0 to 1", 17), 1),
    # decl_rate_table_sec.csv
    ("no decl_rate column", PATHS, _without("decl_rate"), "decl_paths",
     f"{PATHS} has no decl_rate column", 1),
    ("a blank path", PATHS, _written("decl_path_id", math.nan, _key_is("decl_path_id",
                                                                       "base-M12")),
     "decl_paths", _on_line(PATHS, "decl_path_id must be text", 6), 1),
    *[(f"a month of {name}", PATHS,
       _written("from_mth", value, _keys(decl_path_id=path, from_mth=month)), "decl_paths",
       _on_line(PATHS, words, line), 1)
      for name, value, path, month, words, line in (
          ("60.5", 60.5, "hybrid", 60, "from_mth must be a whole number, 0 or more", 5),
          ("-1", -1, "base", 0, "from_mth must be a whole number, 0 or more", 2),
          ("2**53", 2.0 ** 53, "floor", 0, "from_mth must be below 2**53", 3))],
    ("a path's month twice", PATHS, _repeated(_keys(decl_path_id="hybrid", from_mth=60)),
     "decl_paths", f"{PATHS}: each (decl_path_id, from_mth) must appear once; one appears "
     f"twice on line [5, 34]", 1),
    *[(f"a declared rate of {name}", PATHS,
       _written("decl_rate", value, _keys(decl_path_id=path, from_mth=0)), "decl_paths",
       _on_line(PATHS, "decl_rate must be a number above -1", line), 1)
      for name, value, path, line in (("-1", -1.0, "base", 2), ("blank", math.nan,
                                                                 "hybrid", 4),
                                      ("infinity", math.inf, "floor", 3))],
    # guar_rate_table_sec.csv
    ("no min_guar_rate column", LADDERS, _without("min_guar_rate"), "guar_ladders",
     f"{LADDERS} has no min_guar_rate column", 1),
    ("a blank ladder", LADDERS, _written("guar_ladder", math.nan, _key_is("from_year", 5)),
     "guar_ladders", _on_line(LADDERS, "guar_ladder must be text", 3), 1),
    ("a ladder year at a half", LADDERS,
     _written("from_year", 5.5, _key_is("from_year", 5)), "guar_ladders",
     _on_line(LADDERS, "from_year must be a whole number, 0 or more", 3), 1),
    ("a ladder year of 2**53", LADDERS,
     _written("from_year", 2.0 ** 53, _key_is("from_year", 10)), "guar_ladders",
     _on_line(LADDERS, "from_year must be below 2**53", 4), 1),
    ("a ladder year twice", LADDERS, _repeated(_key_is("from_year", 10)), "guar_ladders",
     f"{LADDERS}: each (guar_ladder, from_year) must appear once; one appears twice on "
     f"line [4, 5]", 1),
    ("a ladder without its year 0", LADDERS, _dropped(_key_is("from_year", 0)),
     "guar_ladders", f"{LADDERS}: ladder modal must hold a floor from year 0; it does not "
     f"on line [2, 3]", 1),
    ("a floor of -1", LADDERS, _written("min_guar_rate", -1.0, _key_is("from_year", 0)),
     "guar_ladders", _on_line(LADDERS, "min_guar_rate must be a number above -1", 2), 1),
    ("a blank floor", LADDERS, _written("min_guar_rate", math.nan, _key_is("from_year", 5)),
     "guar_ladders", _on_line(LADDERS, "min_guar_rate must be a number above -1", 3), 1),
    # pricing_table.csv
    ("no value column in the pricing table", PRICING, _without("value"), "pricing_values",
     f"{PRICING} has no value column", 1),
    ("a pricing item missing", PRICING, _dropped(_key_is("item", "loan_rate")),
     "pricing_values", f"{PRICING}: each item a formula reads must be present; loan_rate "
     f"is not", 1),
    ("a pricing item twice", PRICING, _repeated(_key_is("item", "holiday_max_years")),
     "pricing_values", f"{PRICING}: each item must appear once; one appears twice on line "
     f"[24, 26]", 1),
    ("a holiday maximum past its bound", PRICING,
     _written("value", 4, _key_is("item", "holiday_max_years")), "pricing_values",
     _HOLIDAY_PAST.format(3), 1),
    *[(f"a {name}", PRICING, _written("value", value, _key_is("item", item)),
       "pricing_values", _on_line(PRICING, f"{item} must be {words}", line), 1)
      for name, item, value, words, line in (
          ("quarterly premium", "prem_freq", 4, "12", 2),
          ("yearly annuity", "annuity_freq", 1, "12", 3),
          ("average rate of -1", "avg_decl_rate", -1.0, "a number above -1", 5),
          ("premium interest rate of -1", "prem_int_rate", -1.0, "a number above -1", 4),
          ("loan rate of -1", "loan_rate", -1.0, "a number above -1", 20),
          ("dividend interest rate of -1", "div_int_rate", -1.0, "a number above -1", 25),
          ("acquisition charge one float past 1", "acq_charge_rate", _PAST_1,
           "a number from 0 to 1", 6),
          ("level period of 0", "surr_chg_cap_level_years", 0,
           "a whole number, 1 or more, below 2**53", 19),
          ("run-off of one year", "surr_chg_years", 1,
           "a whole number, 2 or more, below 2**53", 15),
          ("text factor", "mort_be_factor", "1.15x", "a number, 0 or more", 14),
          ("cap ratio one float below 0", "addl_prem_cap_ratio", _FIRST_BELOW_0,
           "a number, 0 or more", 11),
          ("draw share below 0", "loan_draw_frac", -0.5, "a number from 0 to 1", 21),
          ("draw year at a half", "loan_draw_year", 15.5, _YEARS, 22),
          ("holiday start of 2**53", "holiday_start_year", 2.0 ** 53, _YEARS, 23),
          ("run-off of 2**53", "surr_chg_years", 2.0 ** 53,
           "a whole number, 2 or more, below 2**53", 15),
          ("level period of 2**53", "surr_chg_cap_level_years", 2.0 ** 53,
           "a whole number, 1 or more, below 2**53", 19),
          ("charge period of 2**53", "acq_charge_years", 2.0 ** 53, _YEARS, 7),
          ("term cap of 2**53", "surr_chg_cap_term_cap", 2.0 ** 53, _YEARS, 18),
          ("draw year of 2**53", "loan_draw_year", 2.0 ** 53, _YEARS, 22),
          ("holiday maximum of 2**53", "holiday_max_years", 2.0 ** 53, _YEARS, 24))],
    ("charges a float past the premium", PRICING,
     _then(_written("value", 0.5, _key_is("item", "acq_charge_rate")),
           _written("value", _PAST_1 - 0.5, _key_is("item", "maint_charge_rate"))),
     "pricing_values", f"{PRICING}: acq_charge_rate + maint_charge_rate must be at most 1, "
     f"the gibon boheomnyo bearing both; it is {_PAST_1} on line [6, 8]", 1),
    # expense_table.csv
    ("an expense item missing", EXPENSE, _dropped(_key_is("item", "expense_claim")),
     "expense_values", f"{EXPENSE}: each item a formula reads must be present; "
     f"expense_claim is not", 1),
    ("an expense item twice", EXPENSE, _repeated(_key_is("item", "inflation_rate")),
     "expense_values", f"{EXPENSE}: each item must appear once; one appears twice on line "
     f"[6, 9]", 1),
    *[(f"{name}", EXPENSE, _written("value", value, _key_is("item", item)),
       "expense_values", _on_line(EXPENSE, f"{item} must be {words}", line), 1)
      for name, item, value, words, line in (
          ("an acquisition expense one float below 0", "expense_acq", _FIRST_BELOW_0,
           "a number, 0 or more", 2),
          ("an inflation of -1", "inflation_rate", -1.0, "a number above -1", 6),
          ("a blank commission", "comm_init_rate", math.nan, "a number, 0 or more", 7))],
    # tax_table.csv
    ("a tax item missing", TAX, _dropped(_key_is("item", "limit_uplift")), "tax_values",
     f"{TAX}: each item a formula reads must be present; limit_uplift is not", 1),
    ("a tax item twice", TAX, _repeated(_key_is("item", "credit_cap")), "tax_values",
     f"{TAX}: each item must appear once; one appears twice on line [5, 17]", 1),
    *[(f"{name}", TAX, _written("value", value, _key_is("item", item)), "tax_values",
       _on_line(TAX, f"{item} must be {words}", line), 1)
      for name, item, value, words, line in (
          ("a credit rate one float past 1", "credit_rate_low_income", _PAST_1,
           "a number from 0 to 1", 2),
          ("a negative ceiling", "contribution_ceiling", -1.0, "a number, 0 or more", 6),
          ("a minimum age at a half", "min_annuity_age", 55.5, _YEARS, 13),
          ("a minimum age of 2**53", "min_annuity_age", 2.0 ** 53, _YEARS, 13),
          ("a minimum account of 2**53", "min_account_years", 2.0 ** 53, _YEARS, 14),
          ("a limit base of 2**53", "limit_denominator_base", 2.0 ** 53, _YEARS, 15))],
]

# The default run reads each table with a fault of each kind its cell refuses, a column
# missing, a key not text, not whole, past 2**53, repeated, missing or a gap, a code
# unknown, and a value out of its range or not finite, at one case each (KR6), and the
# full grid every case of UNREADABLE.
UNREADABLE_CORE = frozenset({
    "no mort_rate column", "a blank table", "an unknown sex", "an age at a half",
    "an age of 2**53", "an age twice", "an age missing", "a blank mortality rate",
    "a mortality rate one float past 1", "an item twice", "an item missing",
    "a terminal age without rates", "a blank law parameter", "a law_c of 0",
    "a terminal age of 119.5", "a terminal age past the rates", "a law outside its domain",
    "a law one float past its domain's edge", "a holiday maximum past its bound",
    "an unknown segment", "a policy year of 3.5", "a policy year twice",
    "a segment without its year 0", "a lapse rate one float past 1", "a blank path",
    "a month of 60.5", "a path's month twice", "a declared rate of -1",
    "a ladder year at a half", "a ladder without its year 0", "a floor of -1",
    "a pricing item missing", "a quarterly premium", "a level period of 0",
    "a run-off of 2**53", "a level period of 2**53", "a minimum age of 2**53",
    "charges a float past the premium", "an expense item twice",
    "an acquisition expense one float below 0", "a tax item missing",
    "a credit rate one float past 1"})
assert UNREADABLE_CORE <= {c[0] for c in UNREADABLE}
assert len({c[0] for c in UNREADABLE}) == len(UNREADABLE)


@pytest.mark.parametrize(
    "case, file, edit, cell, message, point",
    [pytest.param(*c, id=c[0], marks=() if c[0] in UNREADABLE_CORE else FULL_ONLY)
     for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file,
                                                                  edit, cell, message,
                                                                  point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``Pension_KR_S`` reads a blank rate as NaN, which every flow carries; a mortality or
    lapse rate past 1 as a complex monthly rate; a key that is not whole, gapped or
    repeated as a ``KeyError`` only where a projection reaches it, or as a wrong row; a
    frequency other than 12 as a factor priced at it with ``B / 12`` paid all the same
    (KRLIB-SEC-PLAN.md §6.8, *Decided* 8); and a run-off of one year as a division by
    zero.  Here the cell the projection asks first refuses each, naming the file, the
    column and its lines (:data:`UNREADABLE`), and so does a projection of the anchor's
    twin; and every table but the expense table is refused as the model point table is
    read, which checks and joins its rows against them.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        if file != EXPENSE:
            _refused(model.Data.model_point_table, message)
        _refused(lambda: _point(model, point).result_cf(), message)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The zero divisors the tables and the point decide
#
# Pension_KR_S divides by four numbers its inputs can take to 0, raising a bare
# ZeroDivisionError: the 종신연금형's survival to the 연금개시일, in every payout month's
# count; the certain factor's d^(12); each power (1 + i) ** j of the life factor; and each
# power (1 + avg_decl_rate) ** s of the 표준해약공제액's 주6 deduction, which the C step's
# reading of every ** found (M20).  Where the tables and the point decide each, Data
# refuses it by name, its rules 23 to 25 (JPLIB-SEC-PLAN.md §4, *Decided at the review of
# M18*); each is held at its edge, read (TABLE_EDGES), and one float past it, refused
# (ZERO_DIVISORS).  The edges, each a value a table holds as itself: the male issue rate the
# anchor's deferral reads at 50, the largest at which mort_be_factor times it is below 1;
# the smallest credited rate above 0 at which the certain factor's d^(12) is above 0; the
# smallest above -1 at which the last power of every committed life factor, (1 + i) ** 55
# at the 연금개시나이 of 65 and a terminal age of 120, is above 0; and the smallest
# 평균공시이율 above -1 at which the deduction's last power on a 25-year 전기납 point with the
# 계약체결비용 over 25 years, (1 + avg_decl_rate) ** 24, is above 0.

_MORT_FACTOR = float(_SHIPPED_PRICING["mort_be_factor"])


def _d12(i):
    """The certain factor's divisor at a credited rate ``i`` above 0, as both models form
    it, ``f (1 - (1 - d) ** (1 / f))``, ``f`` 12."""
    return 12 * (1.0 - (1.0 - i / (1.0 + i)) ** (1.0 / 12))


def _last_power():
    """The largest ``omega - annuity_age_eff()`` among the committed life points valued at
    or before their 연금개시일, the last power their factors divide by."""
    c = _committed()
    n = 12 * (c["annuity_start_age"] - c["issue_age"] + c["holiday_years"])
    life = (c["payout_form"] == "life_guar") & (c["duration_mth"] <= n)
    return int((OMEGA - (c["issue_age"] + n // 12))[life].max())


_LAST_POWER = _last_power()
_MORT_PAST, _MORT_EDGE = _held_edge(lambda r: _MORT_FACTOR * r >= 1.0, 0.5, 1.0)
_CERTAIN_EDGE, _CERTAIN_PAST = _held_edge(lambda i: _d12(i) > 0.0, 5e-324, 1e-10)
_LIFE_EDGE, _LIFE_PAST = _held_edge(lambda i: (1.0 + i) ** _LAST_POWER > 0.0,
                                    math.nextafter(-1.0, 0.0), 0.0)
# The 주6 deduction's last power on the anchor's twin made 전기납, 25 years, with the
# 계약체결비용 over 25 years: (1 + avg_decl_rate) ** 24, the smallest rate above -1 a table
# holds at which it is above 0, and the largest below it (Data's rule 25, M20).
_DEDUCTION_EDGE, _DEDUCTION_PAST = _held_edge(lambda i: (1.0 + i) ** 24 > 0.0,
                                              math.nextafter(-1.0, 0.0), 0.0)
_WHOLE_TERM = _then(_set("premium_term_y", [T1], 25), _set("defer_gap_y", [T1], 0))


def _deduction_at(rate):
    """The pricing table with the 계약체결비용 over 25 years and the 평균공시이율 at ``rate``."""
    return _then(_pricing_item("acq_charge_years", 25), _pricing_item("avg_decl_rate", rate))


def _all_paths(rate):
    return lambda t: t.assign(decl_rate=rate)


def _all_ladders(rate):
    return lambda t: t.assign(min_guar_rate=rate)


def _floor_paths(floor, other):
    """Every path at ``other`` but the floor scenario's, which only the 5년납 certain form
    reads, at ``floor``."""
    return lambda t: t.assign(decl_rate=[floor if path.startswith("floor") else other
                                         for path in t["decl_path_id"]])


def _struck_at_nil(table):
    """The model point table, as the file holds it, with every annuity in payment at 0:
    what ``Pension_KR_S`` strikes under an annuity charge of 1, the whole annuity, which
    rule 19 holds a 평가액 to strike at most."""
    struck = table["annuity_amount_pp_init"]
    return table.assign(annuity_amount_pp_init=struck.where(struck.isna(), 0.0))


def _issue_rate_at(age, rate):
    return _written("mort_rate", rate, _mort("annuitant_issue", "M", age))


def _issue_rate_at_50(rate):
    return _issue_rate_at(50, rate)


def _switch_of(c):
    return 12 * (c["annuity_start_age"] - c["issue_age"] + c["holiday_years"])


def _deferred(c):
    """The committed points valued at or before their 연금개시일."""
    return c["duration_mth"] <= _switch_of(c)


def _reading(age):
    """The male 종신연금형 points on the issue vintage whose deferral reads ``age``, from
    the attained age at the valuation date to the one before the 연금나이."""
    def reads(c):
        n = _switch_of(c)
        first = c["issue_age"] + c["duration_mth"].clip(lower=0) // 12
        return ((c["payout_form"] == "life_guar") & (c["mort_vintage"] == "issue")
                & (c["sex"] == "M") & _deferred(c) & (first <= age)
                & (age < c["issue_age"] + n // 12))
    return reads


_reading_50 = _reading(50)


def _certain_deferred(c):
    return (c["payout_form"] == "certain") & _deferred(c)


def _life_deferred(c):
    return (c["payout_form"] == "life_guar") & _deferred(c)


def _life_to_the_last_power(c):
    n = _switch_of(c)
    return _life_deferred(c) & (OMEGA - (c["issue_age"] + n // 12) == _LAST_POWER)


_SURVIVAL_TO_0 = (f"{TABLE}: mort_be_factor, {_MORT_FACTOR}, times the rate of the table a "
                  f"jongsin yeongeum-hyeong point's deferral reads must be below 1 at "
                  f"every age it reads, the survival to the yeongeum gaesiil, which its "
                  f"count is divided by from there, falling to 0 otherwise; it is not at "
                  f"point_id ")
_CERTAIN_TO_0 = (f"{TABLE}: the credited rate at the yeongeum gaesiil, the greater of the "
                 f"decl_path_id's gongsi iyul and the guar_ladder's floor there, must "
                 f"leave the hwakjeong gigan yeongeum-hyeong factor's d^(12), which it "
                 f"divides by, above 0 where the rate is above 0; it does not at point_id ")
_LIFE_TO_0 = (f"{TABLE}: the credited rate at the yeongeum gaesiil, the greater of the "
              f"decl_path_id's gongsi iyul and the guar_ladder's floor there, must leave "
              f"(1 + i) ** j, which the jongsin yeongeum-hyeong factor divides by, above 0 "
              f"at every year j to the terminal age of each table it reads; it does not at "
              f"point_id ")
_DEDUCTION_TO_0 = (f"{TABLE}: avg_decl_rate, {_DEDUCTION_PAST}, must leave (1 + "
                   f"avg_decl_rate) ** s, which the pyojun haeyak gongjeaek's acquisition "
                   f"deduction divides by, above 0 at every year s of the acq_charge_years "
                   f"within the premium term; it does not at point_id ")

# Each zero divisor the tables decide, as (case, the tables' edits, an edit of the model
# point table or None, the committed points it names, the message up to them, the point a
# projection meets it on): a male issue rate of 1 at 50 and the first one past the edge,
# where mort_be_factor times it is 1, and a rate of 1 at 64, the last age the deferral
# reads; every path at a rate above 0 that leaves d^(12) at
# 0, the ladder at 0; every path and the ladder one float above -1, and at the first rate
# past the life edge, which the points to the last power alone fail; and rows holding the
# order, each breaking two and named by the first: the joins before the survival, the
# survival before the credited rate, and inside rule 24 the certain factor before the life
# one, the floor scenario's paths, which only the certain form reads, at a rate leaving
# d^(12) at 0 and every other path and the ladder one float above -1; and rule 24 before
# rule 25, the deduction's discount a float past its edge on the anchor's twin made a
# 25-year 전기납 beside every path and the ladder one float above -1 (M20's review,
# finding 5).
ZERO_DIVISORS = [
    ("a mortality rate of 1 before the switch", {MORT: _issue_rate_at_50(1.0)}, None,
     _reading_50, _SURVIVAL_TO_0, 1),
    ("a mortality rate a float past the factor's edge before the switch",
     {MORT: _issue_rate_at_50(_MORT_PAST)}, None, _reading_50, _SURVIVAL_TO_0, 1),
    ("a mortality rate of 1 at the last age the deferral reads",
     {MORT: _issue_rate_at(64, 1.0)}, None, _reading(64), _SURVIVAL_TO_0, 1),
    ("a credited rate leaving the certain factor's d^(12) at 0",
     {PATHS: _all_paths(_CERTAIN_PAST), LADDERS: _all_ladders(0.0)}, None,
     _certain_deferred, _CERTAIN_TO_0, 4),
    ("a credited rate one float above -1 on the life form",
     {PATHS: _all_paths(_FIRST_ABOVE_MINUS_1), LADDERS: _all_ladders(_FIRST_ABOVE_MINUS_1)},
     None, _life_deferred, _LIFE_TO_0, 1),
    ("a credited rate a float past the life factor's edge",
     {PATHS: _all_paths(_LIFE_PAST), LADDERS: _all_ladders(_LIFE_PAST)}, None,
     _life_to_the_last_power, _LIFE_TO_0, 1),
    ("a path the file lacks beside a mortality rate of 1", {MORT: _issue_rate_at_50(1.0)},
     _set("decl_path_id", [T1], "nowhere"), lambda c: c.index == T1,
     f"{TABLE}: decl_path_id must be a path of {PATHS}; it is not at point_id ", 1),
    ("a mortality rate of 1 beside powers that underflow",
     {MORT: _issue_rate_at_50(1.0), PATHS: _all_paths(_FIRST_ABOVE_MINUS_1),
      LADDERS: _all_ladders(_FIRST_ABOVE_MINUS_1)}, None, _reading_50, _SURVIVAL_TO_0, 1),
    ("the certain factor's divisor beside the life factor's powers",
     {PATHS: _floor_paths(_CERTAIN_PAST, _FIRST_ABOVE_MINUS_1),
      LADDERS: _all_ladders(_FIRST_ABOVE_MINUS_1)}, None,
     lambda c: _certain_deferred(c) & c["decl_path_id"].str.startswith("floor"),
     _CERTAIN_TO_0, 6),
    ("the deduction's discount a float past its edge",
     {PRICING: _deduction_at(_DEDUCTION_PAST)}, _WHOLE_TERM, lambda c: c.index == T1,
     _DEDUCTION_TO_0, 1),
    ("the life factor's powers beside the deduction's discount",
     {PRICING: _deduction_at(_DEDUCTION_PAST), PATHS: _all_paths(_FIRST_ABOVE_MINUS_1),
      LADDERS: _all_ladders(_FIRST_ABOVE_MINUS_1)}, _WHOLE_TERM, _life_deferred,
     _LIFE_TO_0, 1),
]
ZERO_DIVISORS_CORE = frozenset({"a mortality rate a float past the factor's edge before "
                                "the switch",
                                "the deduction's discount a float past its edge",
                                "the life factor's powers beside the deduction's discount",
                                "a mortality rate of 1 at the last age the deferral reads",
                                "a credited rate leaving the certain factor's d^(12) at 0",
                                "a credited rate a float past the life factor's edge"})
assert ZERO_DIVISORS_CORE <= {c[0] for c in ZERO_DIVISORS}


@pytest.mark.parametrize(
    "case, edits, edit, named, message, point",
    [pytest.param(*c, id=c[0], marks=() if c[0] in ZERO_DIVISORS_CORE else FULL_ONLY)
     for c in ZERO_DIVISORS])
def test_a_zero_divisor_the_tables_decide_is_refused_naming_its_points(
        tmp_path, case, edits, edit, named, message, point):
    """A table or a point at which ``Pension_KR_S`` divides by zero, naming nothing, is
    refused by ``Data`` by name, every point it reaches named, and through a projection
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*; :data:`ZERO_DIVISORS`): the
    deferral's mortality on the 종신연금형 taking the survival to the 연금개시일 to 0, and
    a credited rate there leaving the certain factor's d^(12) at 0 or a power of the life
    factor at 0.  Each is held one float past its edge, as :data:`TABLE_EDGES` reads it.
    """
    committed = _committed()
    model = _read_edited(tmp_path, edit or (lambda t: t), edits=edits)
    try:
        want = list(committed.index[named(committed)])
        assert want
        _refused_exactly(model.Data.model_point_table, f"{message}{want}")
        _refused(lambda: _point(model, point).result_cf(), f"{message}{want}")
    finally:
        _release_all(model)
        model.close()


def test_a_survival_the_projection_takes_to_0_by_the_switch_raises_s_own_words(tmp_path):
    """Where the projection alone decides that the survival to the 연금개시일 is 0, the
    payout count divides by it and raises ``Pension_KR_S``'s own words, as both models do
    in every payout month (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*).

    * The survival's underflow: the anchor in force 12 months, its survival one float above
      0, which ``Data`` admits, on a table whose male issue rate at 50 is at the factor's
      edge, below 1: the month's survival there, about 0.047, takes it to 0.
    * The ratchet: S point 9 on a male issue rate of 1 at 50, which ``Data`` does not
      refuse on a ``ratchet`` point, the projection deciding its table at the 연금개시일:
      the ratchet keeps the issue vintage, whose survival ends at 50, and S and this
      model each raise ``ZeroDivisionError: float division by zero``, naming nothing.
    """
    words = "ZeroDivisionError: float division by zero"
    model = _read_edited(tmp_path / "underflow",
                         _set("lives_if_init", [D12], math.nextafter(0.0, 1.0)),
                         edits={MORT: _issue_rate_at_50(_MORT_EDGE)})
    try:
        model.Data.model_point_table()
        with pytest.raises(Exception) as excinfo:
            _point(model, D12).result_cf()
        assert _raised(excinfo.value) == words, _raised(excinfo.value)
    finally:
        _release_all(model)
        model.close()
    committed = _committed()
    nine = _label(committed, "twin", 9, 0)
    folders = (
        _sec_inputs(tmp_path / "sec", committed.loc[[nine]],
                    {MORT: _issue_rate_at_50(1.0)}),
        temp_inputs(tmp_path / "s", model_path(TWIN), model_points=_s_table().loc[[9]],
                    edits={MORT: _issue_rate_at_50(1.0)}))
    for folder, point in zip(folders, (nine, 9)):
        model = mx.read_model(folder, name=_name("ratchet"))
        try:
            p = projection(model, _key(model, point))
            assert p.mort_vintage() == "ratchet"
            with pytest.raises(Exception) as excinfo:
                p.result_cf()
            assert _raised(excinfo.value) == words, (folder, _raised(excinfo.value))
            del p
        finally:
            _release_all(model)
            model.close()


# A table's value at either edge of its range, as (case, the file, its edit, the Data cell
# that reads it, the point that projects on it, the checks the edit fails by design): each
# refused one float past the edge (:data:`UNREADABLE`, :data:`ZERO_DIVISORS`); a case
# editing two files gives a tuple of each.  A rate moved off the [std] law fails
# check_mort_law, which re-derives it, and nothing else.  The male issue rate at 60 of 0 is
# read by the anchor from its 연금개시 on; the rate at 50, in the anchor's deferral, at the
# largest at which mort_be_factor times it is below 1, which leaves its annuitant's survival
# above 0 at the switch, and the rate of 1 at the 연금개시나이, 65, which the deferral does not
# read, the guarantee holding the count through it; the credited rate at the switch at its
# two factors' edges, every path and ladder at it: the smallest above 0 at which the certain
# factor's d^(12) is above 0, on point 4, and 0, at which it divides by nothing, and the
# smallest above -1 at which every life factor's last power is above 0, on the anchor; the
# female rate of 1 at 70, inside point 2's guarantee; a lapse rate of 1 in the first policy
# year; the charges taking the whole 기본보험료; a declared rate one float above -1; the draw of
# the whole 해약환급금 on the every-module point; a run-off of two years and a level period of
# one on the hybrid point, whose 해약공제액 they shape; a tax item no formula reads, blank; the
# ladder's floor and a loan rate one float above -1, on the floor scenario's point and the
# every-module one; the 계약체결비용 over 0 years; an annuity charge of 1, the whole annuity,
# every annuity in payment at 0, as Pension_KR_S strikes it there; and the law at its
# domain's edge, the largest law_c at which the male issue table's c ** 119 is finite,
# which the anchor projects on, the law off the file's rates (M20's review, finding 6).
TABLE_EDGES = [
    ("a mortality rate of 0", MORT,
     _written("mort_rate", 0.0, _mort("annuitant_issue", "M", 60)), "mort_rates", 1,
     {"check_mort_law"}),
    ("a mortality rate at the factor's edge before the switch", MORT,
     _written("mort_rate", _MORT_EDGE, _mort("annuitant_issue", "M", 50)),
     "model_point_table", 1, {"check_mort_law"}),
    ("a mortality rate of 1 at the yeongeum gaesi nai", MORT,
     _written("mort_rate", 1.0, _mort("annuitant_issue", "M", 65)), "model_point_table",
     1, {"check_mort_law"}),
    ("the certain factor's divisor at its edge", (PATHS, LADDERS),
     (_all_paths(_CERTAIN_EDGE), _all_ladders(0.0)), "model_point_table", 4, set()),
    ("a credited rate of 0 at the switch", (PATHS, LADDERS),
     (_all_paths(0.0), _all_ladders(0.0)), "model_point_table", 4, set()),
    ("the life factor's powers at their edge", (PATHS, LADDERS),
     (_all_paths(_LIFE_EDGE), _all_ladders(_LIFE_EDGE)), "model_point_table", 1, set()),
    ("a mortality rate of 1 inside the guarantee", MORT,
     _written("mort_rate", 1.0, _mort("annuitant_issue", "F", 70)), "mort_rates", 2,
     {"check_mort_law"}),
    ("a lapse rate of 1", LAPSE, _written("lapse_rate", 1.0, _keys(**_PENSION_PP,
                                                                   from_year=0)),
     "lapse_rates", 1, set()),
    ("charges taking the whole premium", PRICING,
     _then(_written("value", 0.5, _key_is("item", "acq_charge_rate")),
           _written("value", 0.5, _key_is("item", "maint_charge_rate"))),
     "pricing_values", 1, set()),
    ("a declared rate one float above -1", PATHS,
     _written("decl_rate", math.nextafter(-1.0, 0.0), _keys(decl_path_id="base",
                                                            from_mth=0)),
     "decl_paths", 1, set()),
    ("a draw of the whole haeyak hwangeupgeum", PRICING,
     _written("value", 1.0, _key_is("item", "loan_draw_frac")), "pricing_values", 9,
     set()),
    ("a run-off of two years and a level period of one", PRICING,
     _then(_written("value", 2, _key_is("item", "surr_chg_years")),
           _written("value", 1, _key_is("item", "surr_chg_cap_level_years"))),
     "pricing_values", 8, set()),
    ("a tax item no formula reads, blank", TAX,
     _written("value", math.nan, _key_is("item", "credit_rate_high_income")), "tax_values",
     1, set()),
    ("a guarantee ending at the terminal age", ANCHOR, _low_omega(84), "mort_anchors", 3,
     set()),
    ("a ladder's floor one float above -1", LADDERS,
     _written("min_guar_rate", math.nextafter(-1.0, 0.0), _key_is("from_year", 0)),
     "guar_ladders", 6, set()),
    ("a loan rate one float above -1", PRICING,
     _written("value", math.nextafter(-1.0, 0.0), _key_is("item", "loan_rate")),
     "pricing_values", 9, set()),
    ("a count of years at 0", PRICING,
     _written("value", 0, _key_is("item", "acq_charge_years")), "pricing_values", 1,
     set()),
    ("an annuity charge of 1", (PRICING, TABLE),
     (_written("value", 1.0, _key_is("item", "annuity_charge_rate")), _struck_at_nil),
     "pricing_values", 1, set()),
    ("the deduction's discount at its edge", (PRICING, TABLE),
     (_deduction_at(_DEDUCTION_EDGE), _WHOLE_TERM), "pricing_values", 1, set()),
    ("the law at its domain's edge", ANCHOR,
     _written("value", _LAW_EDGE, _item_of("annuitant_issue", "M", "law_c")),
     "mort_anchors", 1, {"check_mort_law"}),
]

# The default run reads the edges a refusal of its own turns on: a probability at 0, at
# the factor's edge in the deferral and at 1 at the 연금개시나이, which the deferral does
# not read; a share at 1; a guarantee ending at the terminal age, the frame's last month;
# and a credited rate of 0 at the certain form's switch, at which its factor divides by
# nothing; and the full grid every case of TABLE_EDGES.
TABLE_EDGES_CORE = frozenset({"a mortality rate of 0",
                              "a mortality rate at the factor's edge before the switch",
                              "a mortality rate of 1 at the yeongeum gaesi nai",
                              "a credited rate of 0 at the switch",
                              "a draw of the whole haeyak hwangeupgeum",
                              "a guarantee ending at the terminal age",
                              "the law at its domain's edge"})
assert TABLE_EDGES_CORE <= {c[0] for c in TABLE_EDGES}


@pytest.mark.parametrize(
    "case, file, edit, cell, point, failing",
    [pytest.param(*c, id=c[0], marks=() if c[0] in TABLE_EDGES_CORE else FULL_ONLY)
     for c in TABLE_EDGES])
def test_a_table_rate_at_the_edge_of_its_range_is_read(tmp_path, case, file, edit, cell,
                                                       point, failing):
    """A value at the edge of its range is read, and a point projects on it (§4, *Settled
    by Medical's E step*).

    Each range :data:`UNREADABLE` refuses one float past its edge is held at the edge too:
    the cell that checks the table reads a copy of it holding the edge's value, and the
    point of :data:`TABLE_EDGES` that reads it projects on it, every number finite and
    every check closing but the one the edit departs from by design.
    """
    edits = dict(zip(file, edit)) if isinstance(file, tuple) else {file: edit}
    model = _read_edited(tmp_path, lambda t: t, edits=edits)
    try:
        model.Data.cells[cell]()
        p = _point(model, point)
        assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all()
        assert {check for check in CHECK_CELLS if not p.cells[check]()} == failing
        del p
    finally:
        _release_all(model)
        model.close()


def test_a_read_beyond_a_table_is_refused_naming_its_point(tmp_path):
    """A read below the mortality table's first age or before a path's first month is
    refused by the cell that reads it, naming the point.

    ``Pension_KR_S``'s lookups raise ``KeyError`` below the mortality table's ages and an
    empty ``max()`` before a scenario's first year, naming nothing.  ``Data`` holds each
    table's ages without a gap to its terminal age less one, from whatever first age, and
    the ladder from year 0, so a read above the ages or before the ladder cannot be met;
    but a table may start above an issue age, and a path, as a re-based one does, at any
    month.  Here each raises ``ValueError`` naming the point: the male issue vintage cut to
    ages 41 and over leaves the anchor's twin, issued at 40, without its first rate; and the
    base path starting at month 6 leaves it without its 공시이율 in month 0.
    """
    cut = {MORT: _dropped(lambda t: (t["table"] == "annuitant_issue") & (t["sex"] == "M")
                          & (t["age"] < 41))}
    model = _read_edited(tmp_path / "cut", lambda t: t, edits=cut)
    try:
        _refused_exactly(_point(model, T1).result_cf,
                         f"point_id {T1}: mort_table.csv gives no rate for annuitant_issue "
                         f"M at age 40, below its first age, 41")
    finally:
        _release_all(model)
        model.close()
    late = {PATHS: _written("from_mth", 6, _keys(decl_path_id="base", from_mth=0))}
    model = _read_edited(tmp_path / "late", lambda t: t, edits=late)
    try:
        _refused_exactly(_point(model, T1).result_cf,
                         f"point_id {T1}: decl_path_id base holds no gongsi iyul at or "
                         f"before month 0")
    finally:
        _release_all(model)
        model.close()


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_pension_kr_s_reads_it(sec_model, tmp_path,
                                                                 grid):
    """A key written ``60.0`` is the key 60, in every table and in every extent.

    ``Pension_KR_S``'s lookups match a float key to the int the projection asks, so a table
    written by a tool that writes every number with a decimal point reads the same.  The
    mortality table's ages, the lapse table's and the ladder's policy years, the paths'
    months, the anchor table's terminal ages, and the model point table's ``duration_mth``,
    ``issue_age``, ``premium_term_y``, ``defer_gap_y``, ``annuity_start_age``,
    ``payout_term_y``, ``guar_term_y``, ``holiday_years`` and flags are written as floats,
    and every committed point projects what the committed tables project, exactly, in each
    of its three reports: :data:`KEYED_POINTS` by default, and the others with the full
    grid.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    def omega_as_float(table):
        return table.assign(value=table["value"].astype(float))

    edits = {MORT: as_float("age"), LAPSE: as_float("from_year"),
             LADDERS: as_float("from_year"), PATHS: as_float("from_mth"),
             ANCHOR: omega_as_float}
    model = _read_edited(
        tmp_path, as_float("duration_mth", "issue_age", "premium_term_y", "defer_gap_y",
                           "annuity_start_age", "payout_term_y", "guar_term_y",
                           "holiday_years", "min_fund_on", "loan_on", "par"),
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


def _nan_of_table_age(table, x):
    """NaN at every age of every table, in place of ``mort_rate_at_age``."""
    return float("nan")


def _nan_setbacks():
    """NaN for the law's ``age_setback`` on every table and sex, in place of ``Data``'s
    ``law_setback``, read in ``Data``'s namespace."""
    return np.full(len(omega_age_array()), np.nan)                   # noqa: F821


def _nan_after_the_draw(t):
    """A 해약환급금 of ₩100,000,000 to the loan's draw, policy month 180, and NaN after it,
    in place of ``cv_pp`` on a twin, whose ``t`` is its policy month: the loan drawn on a
    number, and its cap NaN from the month after."""
    return float("nan") if t > 180 else 1.0e8


# A NaN sent to each floor and cap, as (the bound, the cell whose formula is replaced by
# one that returns NaN, the formula, the S point whose twin reads it, and the calls that
# must give the float NaN).  No input the frame accepts makes any of them NaN, Data and
# proj_len() refusing a NaN in every table and Reference, so the formula is replaced
# (KRLIB-SEC-PLAN.md §4, *Settled by Immediate's E step*): the declared rate and the floor,
# against each other in the credited rate; the table rate under the best-estimate factor's
# cap; the 해약공제액 under its cap, and the cap itself, against it and in the surrender
# value; the fund, in the surrender value's floor, the death benefit's and the fund struck
# at the 연금개시일; the surrender value, as the loan's cap, NaN from the month after a draw
# made on a number; the 100.1% floor, against the fund; the dividends, in the 평가액's
# floor; the survival in the factor's guarantee; the survival in the payout count's max and
# in the run-off's floor; and the contribution under the 세액공제's cap.  And each floor and
# cap of a value written value first gets a NaN of its own (JPLIB-SEC-PLAN.md §4, *Decided
# at the review of M5*): the 해약공제액's run-off, ``max(0, r)``, through a NaN
# ``surr_chg_years``; the statutory cap's floor, ``max(0, gross - deduct)``, through a NaN
# ``avg_decl_rate``; the law's age, ``max(0, x - setback)``, through a NaN
# ``age_setback``; and the 세액공제's cap itself, through a NaN ``credit_cap``.  The three
# items are ``Data``'s since the C step, an int and two floats read by element, so each is
# made NaN there, a cell named ``Data.<cell>``.  A bound written first, or a comparison
# that skipped the NaN, would turn each NaN into the bound: a blank fund read as a
# surrender value of 0, a blank rate as the floor, a blank survival as the guarantee.
NAN_BOUNDS = [
    ("the credited rate's, max(decl_rate, floor)", "decl_rate", _nan_of_t, 1,
     [("credit_rate", (0,)), ("av_pp", (1,)), ("annuity_due_factor", ()),
      ("annuity_amount_pp", ())]),
    ("the credited rate's floor", "min_guar_rate", _nan_of_t, 6,
     [("credit_rate", (0,)), ("av_pp", (1,)), ("annuity_due_certain_factor", ())]),
    ("the mortality rate's cap, min(f q, 1)", "mort_rate_base", _nan_of_t, 1,
     [("mort_rate", (0,)), ("mort_rate_mth", (0,)), ("pols_death", (0,))]),
    ("the 해약공제액's cap, min(raw, cap)", "surr_chg_rate", _nan_value, 8,
     [("surr_chg_pp", (0,)), ("cv_pp", (0,)), ("check_surr_chg_cap_resid", (0,))]),
    ("the cap against the 해약공제액", "surr_chg_cap_pp", _nan_value, 8,
     [("surr_chg_pp", (0,)), ("cv_pp", (0,))]),
    ("the fund's floors and its strike", "av_pp", _nan_of_t, 1,
     [("cv_pp", (1,)), ("cv_pp_net", (1,)), ("db_pp", (1,)), ("db_pp_net", (1,)),
      ("check_cv_floor_resid", (1,)), ("annuity_fund_pp", ()),
      ("annuity_fund_net_pp", ()), ("annuity_amount_pp", ())]),
    ("the loan's cap, min(grown, cap)", "cv_pp", _nan_after_the_draw, 9,
     [("loan_pp", (181,)), ("cv_pp_net", (181,)), ("db_pp_net", (181,))]),
    ("the 100.1% floor, max(AV, G)", "min_fund_pp", _nan_value, 1,
     [("annuity_fund_pp", ()), ("annuity_fund_net_pp", ()), ("annuity_amount_pp", ())]),
    ("the 평가액's floor, max(0, F + div - loan)", "div_acc_pp", _nan_of_t, 9,
     [("annuity_fund_net_pp", ()), ("annuity_amount_pp", ())]),
    ("the factor's guarantee, max(1{j < g}, jp_x)", "mort_rate_at_age", _nan_of_table_age,
     1, [("annuity_due_factor", ()), ("annuity_amount_pp", ())]),
    ("the payout count's max(1{guarantee}, L(t) / L(n))", "lives_if", _nan_of_t, 1,
     [("pols_if", (301,)), ("pols_if", (421,)), ("pols_death", (421,)),
      ("check_pols_roll_fwd_resid", (421,))]),
    ("the 세액공제's cap, min(contribution, cap)", "addl_prem_pp", _nan_value, 1,
     [("tax_credit_pp", (0,))]),
    ("the 해약공제액's run-off, max(0, r)", "Data.surr_chg_years", _nan_value, 8,
     [("surr_chg_pp", (0,)), ("cv_pp", (0,))]),
    ("the statutory cap's floor, max(0, gross - deduct)", "avg_decl_rate", _nan_value, 8,
     [("surr_chg_cap_pp", ()), ("surr_chg_pp", (0,))]),
    ("the law's age, max(0, x - setback)", "Data.law_setback", _nan_setbacks, 1,
     [("check_mort_law_resid", (0,))]),
    ("the 세액공제's cap itself", "Data.credit_cap", _nan_value, 1,
     [("tax_credit_pp", (0,))]),
]


@pytest.mark.parametrize("bound, cell, formula, s_point, calls", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_floor_or_a_cap_stays_nan(bound, cell, formula, s_point,
                                                       calls):
    """A NaN that reaches a floor or a cap stays NaN, and is not read as the bound.

    ``max`` keeps its first argument unless a later one compares greater, and ``min``
    unless a later one compares less, in modelx and compiled alike, and no comparison with
    NaN holds, so each would keep or drop a NaN by the order of its operands.
    ``Pension_KR_S``'s floors are written ``max(0.0, v)``, the bound first, and its credited
    rate ``max(decl, floor)``, which loses a NaN floor, so this model writes each to keep a
    NaN of either operand, ``v if v != v else max(0.0, v)``, and otherwise
    ``Pension_KR_S``'s own (KRLIB-SEC-PLAN.md §4, *Settled by Immediate's E step*).  The
    cell that feeds each, of ``Projection`` or, named ``Data.<cell>``, of ``Data``, has its
    formula replaced by NaN on a model read for the test (:data:`NAN_BOUNDS`), and every
    call must give the float NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        space = model.Data if cell.startswith("Data.") else model.Projection
        space.cells[cell.removeprefix("Data.")].formula = formula
        p = _row(model, "twin", s_point, 0)
        lost = [f"{name}{args} = {value!r}" for name, args in calls
                for value in [p.cells[name](*args)]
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


@pytest.mark.parametrize("grid", GRIDS)
@pytest.mark.parametrize("check, resid", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, grid):
    """Each check returns False where its residual is NaN at one month of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    A check is ``abs(resid) <= tolerance`` or ``resid >= -tolerance`` over the frame, which
    no NaN passes, as ``Pension_KR_S``'s is; but no input the frame accepts gives a
    residual NaN, Data and ``proj_len()`` refusing a NaN in every table and Reference, so
    each residual's formula is replaced, on a model read for the test, by one that is NaN
    at one month and 0 at every other: the first of the frame, ``t = 0``, then its last,
    ``proj_len() - 1``.  On every committed point the residual is NaN at that month and at
    no other of the frame, and the check is the bool False each time, where with its own
    formula it is True.  A check that asked whether any residual was past its tolerance,
    ``not abs(r) > tol``, would pass NaN, and a loop that stopped a month short, or started
    one late, would pass the month it skips.  Every check reads its residual over the frame
    alone, the closing time ``t = proj_len()`` reading nothing
    (``check_pols_roll_fwd_resid`` reads the count carried into it).  The default run takes
    :data:`CORE_POINTS`, and the full grid the other committed points.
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


# ---------------------------------------------------------------------------
# The product's own facts on the committed model


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from the 계약일 (D3, D4).

    On a twin of S's new business the two coincide, and its contracts enter as new business
    at ``t = 0``.  The anchor in force 84 months is in policy year 8, at 보험나이 47 at
    ``t = 0``, has 888 months of its frame left, its 연금개시일 216 months on, and is on the
    books from ``t = 0`` with no new business.  The anchor valued at policy month 301 has
    its 연금개시일 a month before the valuation date, ``switch_mth() = -1``, and its
    instalment from ``t = 0``.  The hybrid point issued 13 months on has nothing on the
    books and nothing to do before ``t = 13``, and a frame of 985 months.  The anchor in its
    last months, at 보험나이 120, has a seven-month frame and nothing carried past it.  A
    timing or a kind the model does not know is refused rather than answered with another.
    """
    bef_nb = _code(sec_model.Projection, "BEF_NB")
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 971)] == [0, 1, 971]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len(), twin.annuitisation_t(), twin.switch_mth()) == (
        972, 972, 300, 300)
    old = _row(sec_model, "derived", 1, 84)
    assert (old.duration_mth(0), old.policy_year(0), old.age(0)) == (84, 8, 47)
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0), old.switch_mth()) == (
        888, 0, 0.0, 216)
    assert old.is_active(887) and not old.is_active(888)
    assert old.pols_if_init() == old.policy_count() == old.pols_if(0) == old.pols_if_at(
        0, bef_nb)
    paid = _row(sec_model, "derived", 1, 301)
    assert (paid.switch_mth(), paid.t_entry(), paid.proj_len()) == (-1, 0, 671)
    assert paid.annuity_pp(0) == paid.annuity_amount_pp() / 12.0 > 0.0
    fut = _row(sec_model, "future", 8, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len(), fut.switch_mth()) == (
        -13, 13, 985, 313)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 1, 965)
    assert (last.proj_len(), last.age(0), last.policy_year(0)) == (7, 120, 81)
    assert last.pols_if(6) > 0.0 == last.pols_if_at(7, bef_nb) == last.pols_if(7)
    for cell in ("pols_if_at", "av_pp_at"):
        _refused(lambda: old.cells[cell](0, "BEF_NOTHING"), "invalid timing")
    _refused(lambda: old.claims(0, "NOTHING"), "invalid kind")


def test_what_a_point_in_payment_cannot_strike_again_is_nan(sec_model):
    """On a point valued after its 연금개시일 the quantities struck there are NaN, and so are
    the dividends, so that no cell can read one as a number (KRLIB-SEC-PLAN.md §6.8,
    *Decided* 3 and 4).

    Such a point carries the 연금연액 and the 평가액 struck at its 연금개시일, a month or more
    before the valuation date, and no fund, floor or factor to strike them from again: the
    fund at its floor, the floor, both factors and the dividends carried into ``t = 0`` are
    NaN on every committed row valued after its 연금개시일, and a number on every other, the
    annuity and its 평가액 numbers on both.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        struck = [p.annuity_fund_pp(), p.min_fund_pp(), p.annuity_due_factor(),
                  p.annuity_due_certain_factor(), p.div_acc_pp(0)]
        paying = p.duration_mth_init() > p.annuitisation_t()
        assert [math.isnan(v) for v in struck] == [paying] * len(struck), point_id
        assert not math.isnan(p.annuity_amount_pp() + p.annuity_fund_net_pp()), point_id
        del p


def test_expense_inflation_and_the_gongsi_iyul_fall_on_the_valuation_clock(sec_model):
    """Expense inflation steps on the valuation date's anniversaries, and each point's
    공시이율 path is read by the month from the valuation date (D7).

    ``Pension_KR_S`` inflates its expenses and reads its scenario by the policy year from
    issue.  Here both are the valuation date's: on the anchor in force 125 months, whose
    policy anniversaries fall at ``t = 7, 19, ...``, the inflation factor is 1 through
    ``t = 11`` and 1.02 from ``t = 12``, where its maintenance expense steps; and the hybrid
    point restated at policy month 30 reads its path re-based to it, ``hybrid-M30``, the
    3.5% 확정이율 to ``t = 29`` and the base rate from ``t = 30``, policy month 60, as S's
    point does on its policy clock; the hybrid point issued 13 months on reads none before
    its issue, 0, then 3.5% from ``t = 13`` to 72 and the base rate from 73.
    """
    old = _row(sec_model, "derived", 1, 125)
    assert [old.inflation_factor(t) for t in (0, 7, 11, 12, 23, 24)] == [
        1.0, 1.0, 1.0, 1.02, 1.02, 1.02 ** 2]
    maint = [old.expenses(t) / old.pols_if(t) for t in (6, 7, 11, 12)]
    assert maint[0] == maint[1] == maint[2] < maint[3]
    hybrid = _row(sec_model, "derived", 8, 30)
    assert hybrid.decl_path_id() == "hybrid-M30"
    assert [hybrid.decl_rate(t) for t in (0, 29, 30, 100)] == [0.035, 0.035, 0.0215, 0.0215]
    fut = _row(sec_model, "future", 8, -13)
    assert fut.decl_path_id() == "hybrid-F13"
    assert [fut.decl_rate(t) for t in (0, 12, 13, 72, 73)] == [0.0, 0.0, 0.035, 0.035,
                                                                0.0215]


def test_the_premiums_and_acquisition_fall_on_the_policy_clock(sec_model, tmp_path):
    """The 기본보험료 and the 추가납입 before 납입완료 outside the 납입유예, and the
    acquisition expense and the initial commission in the month of issue, on the contracts
    issued.

    On every committed point, ``premiums(t)`` is the monthly instalment times
    ``pols_if(t)``, nonzero in the policy months before ``prem_end_t()`` outside the
    납입유예 alone; and what ``expenses(t)`` holds beyond the maintenance expense on the
    contracts in force is the 200,000-won acquisition expense on the contracts issued, in
    the month of issue, ``t = -duration_mth``, and 0 in every other: the twins bear it at
    ``t = 0``, the points issued later in their month of issue, and the points already in
    force never, though on the valuation clock their row 0 is ``t = 0``.
    ``Pension_KR_S`` charges it at ``t == 0`` on its count, which on a point issued at the
    valuation date is the count issued, so the twins agree with S.  And with the
    commissions ``Pension_KR_S`` ships at 0 switched on (:func:`_commissions_on`), the
    initial commission, 5% of the annual premium, falls on the same contracts in the same
    month alone, and the renewal commission, 2% of the premiums, from policy month 12 to
    the premium term's end: on :data:`KEYED_POINTS` and the twin of S's anchor.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        ts = range(p.proj_len())
        issue = -int(table.at[point_id, "duration_mth"])
        paying = [0 <= p.duration_mth(t) < p.prem_end_t() and not p.on_holiday(t)
                  for t in ts]
        assert [p.premiums(t) > 0.0 for t in ts] == paying, point_id
        instalment = p.prem_mth_pp() + p.addl_prem_mth_pp()
        assert all(p.premiums(t) == instalment * p.pols_if(t)
                   for t in ts if paying[t]), point_id
        acq = [p.expenses(t) - p.expense_basis(
            "expense_maint_defer" if p.duration_mth(t) < p.annuitisation_t()
            else "expense_maint_payout") / 12.0 * p.inflation_factor(t) * p.pols_if(t)
            for t in ts]
        assert acq == pytest.approx(
            [200000.0 * p.policy_count() if t == issue else 0.0 for t in ts],
            abs=1e-9), point_id
        assert not any(p.commissions(t) for t in ts), point_id
        del p
    model = _read_edited(tmp_path, lambda t: t, edits={EXPENSE: _commissions_on})
    try:
        for point_id in (T1, *KEYED_POINTS):
            p = _point(model, point_id)
            ts = range(p.proj_len())
            issue = -int(table.at[point_id, "duration_mth"])
            renewal = [0.02 * p.premiums(t) if 12 <= p.duration_mth(t) < p.prem_end_t()
                       else 0.0 for t in ts]
            assert [p.commissions(t) - renewal[t] for t in ts] == pytest.approx(
                [0.05 * p.prem_pp() * p.policy_count() if t == issue else 0.0
                 for t in ts], abs=1e-9), point_id
            assert any(renewal), point_id
            del p
    finally:
        _release_all(model)
        model.close()


def test_the_contract_s_events_fall_on_the_policy_clock(sec_model):
    """The charge windows, the ladder's steps, 납입완료, the 납입유예, the loan's draw, the
    연금개시일, the 보증지급기간's end and the certain form's last instalment fall on the
    policy clock, wherever the frame opens (R1a).

    ``Pension_KR_S`` reads each at a ``t`` that is a policy month only on a point issued at
    ``t = 0``.  On the anchor in force 12 months, the 계약체결비용 runs to policy month 83,
    ``t = 71``, and stops, and the 최저보증이율 steps from 1.25% to 1.00% at 60, ``t = 48``,
    and to 0.50% at 120, ``t = 108``.  On the anchor in force 84 months, the premiums end
    and the 계약관리비용 drops to its paid-up rate, taken from the fund, at 240, ``t =
    156``, and the fund is converted at 300, ``t = 216``, where the first instalment falls.
    On the anchor valued at 301, no death is counted until policy month 419, ``t = 118``,
    the guarantee's last, after which the count runs off.  On the every-module point in
    force 100 months, the 납입유예 runs to policy month 119, ``t = 19``, the charges taken
    from the fund, and the loan is drawn at 180, ``t = 80``.  And on the certain form valued
    at 421, the last instalment falls at 659, ``t = 238``, the frame's last month, where the
    count matures.
    """
    young = _row(sec_model, "derived", 1, 12)
    assert young.acq_charge_rate(71) > 0.0 == young.acq_charge_rate(72)
    assert [young.min_guar_rate(t) for t in (47, 48, 107, 108)] == [
        0.0125, 0.01, 0.01, 0.005]
    old = _row(sec_model, "derived", 1, 84)
    assert old.premiums(155) > 0.0 == old.premiums(156)
    assert old.charge_from_av_pp(155) == 0.0 < old.charge_from_av_pp(156)
    assert old.maint_charge_rate(155) == 0.03 and old.maint_charge_rate(156) == 0.0067
    assert old.av_pp(216) > 0.0 == old.av_pp(217)
    annuity = _code(old, "ANNUITY")
    assert old.claims(215, annuity) == 0.0 < old.claims(216, annuity)
    paid = _row(sec_model, "derived", 1, 301)
    assert [paid.pols_death(t) for t in (0, 117)] == [0.0, 0.0] and paid.pols_death(118) > 0
    assert paid.pols_if(118) == paid.pols_if(0) > paid.pols_if(119)
    holiday = _row(sec_model, "derived", 9, 100)
    assert [holiday.premiums(t) > 0.0 for t in (0, 19, 20)] == [False, False, True]
    assert holiday.charge_from_av_pp(19) > 0.0 == holiday.charge_from_av_pp(20)
    assert [t for t in range(holiday.proj_len()) if holiday.policy_loans(t)] == [80]
    certain = _row(sec_model, "derived", 4, 421)
    assert certain.proj_len() == 239
    assert certain.pols_maturity(238) == certain.pols_if(238) > 0.0
    assert not any(certain.pols_maturity(t) for t in range(238))


HEADER = ("Pension_KR_SEC - yeongeum jeochuk boheom (tax-qualified pension savings), KRW, "
          "monthly grid, boheom nai, t = 0 the valuation date")


def _product_line(p):
    """``run_sec.py``'s account of point ``p``'s product, stated here."""
    form = (f"jongsin yeongeum-hyeong with a {p.guar_term_y()}-year bojeung jigeup gigan"
            if p.payout_form() == "life_guar"
            else f"hwakjeong gigan yeongeum-hyeong over {p.payout_term_y()} years")
    text = (f"{p.sex()}{p.issue_age()} gibon boheomnyo {p.prem_pp():,.0f} KRW a year, "
            f"{p.premium_term_y()}-nyeonnap, yeongeum gaesi nai {p.annuity_start_age()}, "
            f"{form}, gongsi iyul path '{p.decl_path_id()}', ladder '{p.guar_ladder()}', "
            f"vintage {p.mort_vintage()} on {p.mort_table_issue()}")
    if p.addl_prem_pp() > 0.0:
        text += f", chuga napip {p.addl_prem_pp():,.0f} KRW a year"
    if p.holiday_years() > 0:
        text += f", napip yuye {p.holiday_years()} years"
    if p.loan_on():
        text += ", boheom gyeyak daechul"
    if p.par():
        text += f", baedang at {p.div_rate():.3%}"
    return text


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d, n = p.duration_mth_init(), p.annuitisation_t()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    if d < n:
        return (f"in force {d} months, before the yeongeum gaesiil: policy year "
                f"{p.policy_year(0)}, boheom nai {p.age(0)}, {p.pols_if(0):.6f} contracts "
                f"in force")
    if d == n:
        return (f"in force {d} months, at the yeongeum gaesiil in month 0: boheom nai "
                f"{p.age(0)}, {p.pols_if(0):.6f} contracts in force")
    return (f"in payment since policy month {n}, in force {d} months: boheom nai "
            f"{p.age(0)}, {p.pols_if(0):.6f} contracts with an obligation open")


def _frame_line(p):
    """``run_sec.py``'s line on the frame of point ``p``."""
    return (f"proj_len = {p.proj_len()} months from the valuation date (t = "
            f"0..{p.proj_len() - 1}); the frame ends at policy month {p.end_mth()}; the "
            f"yeongeum gaesiil falls at policy month {p.annuitisation_t()}")


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path, grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made each
    shipped row, and an administration extract carries none of them.  Read without them,
    and with every label changed, every point projects what the committed table projects,
    in each of its three reports, to 1e-12: :data:`CORE_POINTS` by default and the others
    with the full grid.  ``run_sec.py``, run beside that extract, prints the point without
    saying where it came from, and the state it carries into ``t = 0``, each line whole.
    On every shipped row in force ``source_mth`` equals ``duration_mth``, so a formula that
    read the one for the other would pass every test that leaves ``duration_mth`` as
    generated.  And a refusal names the extract's label.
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
    label = extract.index[extract["policy_id"] == "KR-PEN-0001-M84"][0]
    out = _run_sec(runner, str(label))
    early = _row(sec_model, "derived", 1, 84)
    lines = [HEADER, f"model point {label}: KR-PEN-0001-M84 - {_product_line(early)}",
             f"at the valuation date: {_standing(early)}", _frame_line(early),
             *_carried(early)]
    assert out.splitlines()[:len(lines)] == lines
    last = extract.index[extract["policy_id"] == "KR-PEN-0001-M965"][0]
    moved = _set("duration_mth", [last], 972)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved), name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 972 is at or past the end of the frame, "
                 f"policy month 972")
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
    named by ``{file}`` or by its own name, whatever the message says after it; its edit,
    applied to the ``committed`` file, must take out that column and no other; and no
    column is held twice.  A row of the rules' order that takes a column out beside a
    second fault holds none: its edit changes more than the column.
    """
    refused = []
    for case, edit, message in cases:
        found = re.fullmatch(r"(?:\{file\}|" + re.escape(file) + r") has no (\w+) column"
                             r"(?:, .*)?", message)
        if found is not None:
            edited = edit(committed.copy())
            gone = set(_columns(committed)) - set(_columns(edited))
            assert gone == {found.group(1)}, (case, gone)
            alone = (committed.reset_index(drop=True)
                     if found.group(1) in committed.index.names
                     else committed.drop(columns=found.group(1)))
            if edited.equals(alone):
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


def _carried(p):
    """``run_sec.py``'s lines on what point ``p``, in force, carries into ``t = 0``."""
    d, n = p.duration_mth_init(), p.annuitisation_t()
    lines = ["carried into t = 0, per policy:",
             "  {:<28} {:>18.12f}".format("annuitant's survival", p.lives_if_init()),
             "  {:<28} {:>18,.2f} KRW".format("premiums paid", p.cum_prem_pp_init())]
    if d <= n:
        lines.append("  {:<28} {:>18,.2f} KRW".format("gyeyakja jeongnibaek",
                                                       p.av_pp_init()))
        if p.loan_on() and d > 12 * int(p.pricing_basis("loan_draw_year")):
            lines.append("  {:<28} {:>18,.2f} KRW".format("boheom gyeyak daechul",
                                                           p.loan_pp_init()))
        if p.par():
            lines.append("  {:<28} {:>18,.2f} KRW".format("gyeyakja baedang",
                                                           p.div_acc_pp_init()))
        return lines
    lines += ["  {:<28} {:>18,.2f} KRW a year, struck at the yeongeum gaesiil".format(
                  "yeongeum yeonaek", p.annuity_amount_pp_init()),
              "  {:<28} {:>18,.2f} KRW".format("pyeonggaaek", p.annuity_fund_net_pp_init())]
    if p.payout_form() == "life_guar" and d - n < 12 * p.guar_term_y():
        lines.append("  {:<28} {:>18.12f}".format("survival to the switch",
                                                   p.surv_to_payout_init()))
    if p.mort_vintage() == "ratchet" and p.payout_form() == "life_guar":
        lines.append("  {:<28} {:>18}".format("vintage struck", p.mort_table_struck()))
    return lines


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_a_point_and_the_block(sec_model, grid):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page: the product
    romanized "yeongeum jeochuk boheom", the age basis "boheom nai", the account, the
    annuity, its 평가액, the loan and the dividends romanized, amounts in KRW, as ``run.py``
    prints ``Pension_KR_S``.  The numbers are the model's.  By default, the anchor, the
    runner's default, with its lines at the valuation date, each asserted whole, so that a
    longer number cannot pass for the one asserted, and its first twelve rows of cash flows
    and of the account.  On the full grid, the every-module point in force 200 months, its
    fund, its loan and its dividends carried; the ratchet in payment since 324, valued at
    325, its annuity, its 평가액, its survival to the switch and the vintage struck carried;
    and the hybrid point to be issued 13 months on: each with the lines that say where its
    row came from and where it stands, which only the committed table's generator columns
    can say; and the block: a line for each of the 39 points, in table order, its first
    twelve rows, which must be the committed points' frames summed row by row, as this test
    sums them, and those frames summed into projection years, each year's count that in
    force in its first month.  Nothing else runs the runner on the committed table;
    ``test_the_runner_sums_the_block_as_groupby_does`` holds the block's sum by default.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    if grid == "core":
        out = _run_sec(runner)
        anchor = _row(sec_model, "twin", 1, 0)
        assert out.splitlines()[:4] == [
            HEADER,
            f"model point 1: KR-PEN-0001 (S's KR-PEN-0001) - {_product_line(anchor)}",
            "at the valuation date: issued at the valuation date, t = 0",
            _frame_line(anchor)]
        assert anchor.result_cf().head(12).round(2).to_string() in out
        assert anchor.result_pols()[["pols_if", "pols_new_biz", "lives_if", "credit_rate",
                                     "cum_prem_pp", "av_pp", "loan_pp"]].head(12).round(
            6).to_string() in out
        return
    table = sec_model.Data.model_point_table()
    for kind, s_point, month, origin in (
            ("derived", 9, 200, "S's KR-PEN-0009 at its month 200"),
            ("derived", 9, 325, "S's KR-PEN-0009 at its month 325"),
            ("future", 8, -13, "S's KR-PEN-0008, issued 13 months on")):
        p = _row(sec_model, kind, s_point, month)
        label = _label(table, kind, s_point, month)
        lines = [HEADER,
                 f"model point {label}: {table.at[label, 'policy_id']} ({origin}) - "
                 f"{_product_line(p)}",
                 f"at the valuation date: {_standing(p)}", _frame_line(p),
                 *(_carried(p) if p.duration_mth_init() > 0 else [])]
        assert _run_sec(runner, str(label)).splitlines()[:len(lines)] == lines, label
    out = _run_sec(runner, "--block")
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


# run_sec.py run as though it sat at /m/products/pension_savings, in a products/ folder
# whose parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/pension_savings/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library, and at
    stage ``"E"`` inside one, saying the model has no ``sample_sec.py``.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (KRLIB-SEC-PLAN.md §6.1, *Record — M1*), so that the C step changes nothing in it.
    ``--cython`` builds with the ``build_sec_cy.py`` the library carries at its root,
    beside ``products/``, so that lifelib and every ``lifelib.create()`` copy of the
    library build as the source repository does; at stage ``"E"`` the tool stops there,
    the model having no ``sample_sec.py`` until its C step brings one, and the runner exits
    nonzero, naming the tool.  A product directory taken out of its library has no tool
    above it, wherever it is put: beside a copy of the model and its inputs, and in a
    ``products/`` folder whose parent carries no tool.  Each must exit nonzero having
    printed nothing, and say why.  None needs modelx-cython, since none gets as far as
    building.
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


@pytest.mark.docutils
def test_the_docstrings_parse_as_rst(sec_model):
    """Every docstring of the model parses as reStructuredText, without a warning.

    The docs build reads each docstring through docutils, which reports a malformed table, a
    bad indentation or an unclosed inline markup and drops what it cannot read; a raw-text
    test sees none of it.  Each docstring, dedented as autodoc dedents it and its Sphinx
    roles read as plain interpreted text, which docutils alone does not know, is parsed
    here, and any warning or error is a fault.  docutils comes with the docs build, not with
    the models' requirements, so the test is skipped where it is absent, and fails there
    under ``KRLIB_REQUIRE_DOCUTILS=1``.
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


def test_c4_s_also_reaches_each_code_and_each_charge_month(sec_model):
    """What C4 will compare beyond the full sweep, the spec's ``c4_also``, runs on every
    committed point of the default run and reaches what it says (USLIB-SEC-PLAN.md §5.3,
    C4; UKLIB-SEC-PLAN.md, M15).

    No swept cell reads the count at every timing, the fund at every instant or the claims
    of every kind, in every month and the month after the frame, nor the two charge
    schedules at every policy month of the premium term, which the 표준해약공제액 sums from
    issue whatever the valuation date.  ``c4_also`` asks each, so that the C step's
    comparison of the compiled model holds them too; here it runs on :data:`CORE_POINTS`
    without raising, and leaves each of those cells cached at every argument it names.
    """
    for point_id in CORE_POINTS:
        p = _point(sec_model, point_id)
        SPEC.c4_also(p)
        end = p.proj_len()
        cached = {name: set(_cached_args(p.cells[name]))
                  for name in ("pols_if_at", "av_pp_at", "claims", "acq_charge_rate_pm",
                               "maint_charge_rate_pm")}
        for t in range(end + 1):
            where = (point_id, t)
            assert {(t, _code(p, c)) for c in TIMINGS} <= cached["pols_if_at"], where
            assert {(t, _code(p, c)) for c in INSTANTS} <= cached["av_pp_at"], where
            assert {(t, _code(p, c)) for c in KINDS} <= cached["claims"], where
        months = {(m,) for m in range(12 * p.premium_term_y())}
        assert months <= cached["acq_charge_rate_pm"], point_id
        assert months <= cached["maint_charge_rate_pm"], point_id
        del p


# ---------------------------------------------------------------------------
# Beside S: T6, result_pols, the committed rows, the basis per point and K14's history
# tests.  Every test that reads S as shipped, swept, is in this class, whose fixture it is,
# so that S is closed as it ends (s_model).

# Expense inflation at 0, in both models: S inflates on the policy clock and this model on
# the valuation clock (KRLIB-SEC-PLAN.md §6.8, *E — inputs*), so a committed row is S's
# point from its month at the shipped tables in every cell but the expenses, and in every
# cell at an inflation of 0.
NO_INFLATION = {EXPENSE: _written("value", 0.0, _key_is("item", "inflation_rate"))}

# The tables the K14 tests set at the valuation date: both annuitant vintages 15% lighter,
# made by the [std] law at an improvement factor 0.85 times the shipped one so that
# check_mort_law holds, as a revision of the 연금사망률 would make them; and every 공시이율
# path raised to 3.00%, a declared rate S reads from the policy year and this model from the
# valuation date.
LIGHTER = 0.85
DECLARED = 0.03


def _lighter_anchors(anchors):
    """The anchor table with every improvement factor :data:`LIGHTER` times the shipped."""
    anchors = anchors.copy()
    at = anchors["item"] == "improve_factor"
    anchors["value"] = anchors["value"].astype(object)
    anchors.loc[at, "value"] = [float(v) * LIGHTER for v in anchors.loc[at, "value"]]
    return anchors


def _lighter_rates(table):
    """The mortality table made by the [std] law at the factors of
    :func:`_lighter_anchors`, ``Pension_KR_S``'s ``mort_rate_law``, every vintage and sex,
    so that ``check_mort_law`` holds; the terminal age's rate of 1 kept."""
    anchors = pd.read_csv(model_path(TWIN).parent / ANCHOR)
    table = table.copy()
    for (vintage, sex), rows in table.groupby(["table", "sex"]):
        law = _law(anchors, vintage, sex)
        for i in rows.index:
            y = max(0.0, float(table.at[i, "age"]) - law["age_setback"])
            q = round(1.0 - math.exp(-(law["law_a"] + law["law_b"] * law["law_c"] ** y)),
                      8)
            table.at[i, "mort_rate"] = round(q * law["improve_factor"] * LIGHTER, 8)
    return table


REVISED = {MORT: _lighter_rates, ANCHOR: _lighter_anchors}
REVISED_PATHS = {PATHS: lambda t: t.assign(decl_rate=DECLARED)}
S_REVISED_PATHS = {"decl_rate_table.csv": lambda t: t.assign(decl_rate=DECLARED)}


def _mapped_cells(doc):
    """The names in the Cells column of the symbol map in ``doc``, the Projection docstring.

    The map is an RST simple table whose header row starts ``Notes symbol``.  The runs of
    ``=`` in the border under the header give the column spans.  A name is an identifier
    outside the parentheses of the column, ``pols_if_at`` of ``pols_if_at(t, timing)``.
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


# What only Pension_KR_S's docstrings may say: a reference into its Spaces, which the SEC
# pages would link to the wrong model; its clock, t counting completed policy months since
# issue; and its frame's reads at policy months passed as t.
STALE = re.compile(r"~\.Pension_KR_S\.|completed policy (?:\*\*)?months(?:\*\*)? since "
                   r"issue|``t = n``|``t < n_prem``|``t >= n``|``t == 0``")


class TestBesideS:
    """T6, ``result_pols``, the committed rows against S, the basis per point and K14's
    history tests: the tests that read ``s_model``."""

    # ---------------------------------------------------------------------------
    # T6 -- regeneration

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv``, ``decl_rate_table_sec.csv`` and
        ``guar_rate_table_sec.csv`` are what Pension_KR_S and its tables generate today.

        Every row and column, the text cells, the opening-state columns, the paths
        re-based to each row and the ladder, each with S's ``provenance``, included: an
        edit to an S row the table copies or derives from, to the scenario or ladder table,
        or to an S formula a row's state is read from, fails here until ``python
        tools/gen_sec_points.py Pension_KR_SEC`` regenerates them, in the same commit.  Text
        and integers compare exactly, and a float by its value, to 1e-12, because the text
        the writer picks for a computed float depends on the platform's parser (§5).
        """
        assert check_generated(SEC, s_model=s_model) == []

    def test_the_generator_counts_as_s_counts(self, s_model, tmp_path):
        """Generated from S counting 2 contracts on a point, the counts are twice S's at 1,
        and the state per contract the same.

        S counts 1.0 on every shipped point, so a generator that wrote a count read per
        contract, or a state scaled by the count, would match every committed row.  Here
        S's points 9 and 1 count 2.0, in a copy of S's table, and their rows restated at
        200 and 301, in the deferral and in payment, are generated from it and from the
        committed S: the ``policy_count`` is twice the committed S's, and the survival, the
        premiums paid, the fund, the loan, the dividends, the annuity, its 평가액 and the
        survival to the switch the same, bit for bit, a count of 2 scaling S's numbers
        exactly.
        """
        table = _s_table().loc[[1, 9]].assign(pols_if_init=2.0)
        twice = mx.read_model(temp_inputs(tmp_path, model_path(TWIN), model_points=table),
                              name=_name("issued_twice"))
        try:
            spec = dataclasses.replace(SPEC, derived=((9, 200), (1, 301)), future=())
            rows = {}
            for key, s in (("one", s_model), ("two", twice)):
                built, companions = build_sec_table(spec, s)
                assert set(companions) == {PATHS, LADDERS}
                rows[key] = built[built["row_kind"] == "derived"].set_index("source_mth")
        finally:
            _release_all(twice)
            twice.close()
        one, two = rows["one"], rows["two"]
        for month in (200, 301):
            assert two.at[month, "policy_count"] == 2.0 * one.at[month, "policy_count"]
            for column in STATE:
                a, b = one.at[month, column], two.at[month, column]
                assert a == b or (pd.isna(a) and pd.isna(b)), (month, column)
        assert one.at[200, "loan_pp_init"] > 0.0 and one.at[200, "div_acc_pp_init"] > 0.0
        assert one.at[301, "annuity_amount_pp_init"] > 0.0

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
    def test_the_committed_rows_continue_their_s_points(self, tmp_path, grid):
        """Each committed row in force, or issued later, is its S point from its month on.

        T6 compares a float to 1e-12, which pins a small count only to that much of
        itself, so each committed row is compared with its S point frame by frame and cell
        by cell (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11), at the shipped
        assumptions with expense inflation at 0 in both models (:data:`NO_INFLATION`),
        which S charges on the policy clock and this model on the valuation clock: the
        twenty-eight rows in force from their months, as the splice compares them, the
        quantities struck at the 연금개시일 left out on the rows valued after it, and the
        two issued later from S's month of issue, all to 1e-9 relative with no absolute
        floor but on the residuals (:func:`_compare`): :data:`CORE_POINTS` by default, and
        the others with the full grid.
        """
        sec = _read_edited(tmp_path / "sec", lambda t: t, edits=NO_INFLATION)
        s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=NO_INFLATION),
                          name=_name("s_flat"))
        try:
            table = _committed()
            s_table = s.Data.model_point_table()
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
                    _point(s, s_point), _point(sec, point_id), month, exempt)]
                _release(sec, _key(sec, point_id))
            assert not found, found[:20]
        finally:
            for model in (sec, s):
                _release_all(model)
                model.close()

    # ---------------------------------------------------------------------------
    # The basis per point and the loan at its cap

    def test_each_point_reads_its_own_ladder(self, tmp_path):
        """Two points of one block, on two 최저보증이율 ladders, each continue S on its
        ladder (KRLIB-SEC-PLAN.md §6.8, *Decided* 2; §9 item 11).

        ``Pension_KR_S`` reads one ladder for its whole block; a block in force holds
        contracts sold under several.  Here a second ladder, ``alt``, 2.00% to ten years and
        1.50% after, stands beside the modal one in the ladder companion, and the 5년납
        point on the floor scenario, whose credited rate is the floor throughout, is
        restated twice in one table: at policy month 30 on ``alt``, generated from S run
        with ``alt`` as its ladder, and at 60 on ``modal``, generated from S as shipped.
        Each continues its S in every cell, at an expense inflation of 0
        (:data:`NO_INFLATION`), the one block reading both ladders.
        """
        alt = pd.DataFrame({"from_year": [0, 10], "min_guar_rate": [0.02, 0.015],
                            "provenance": "a ladder of the test's own"})
        six = _s_table().loc[[6]]
        s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=six,
                                      edits=NO_INFLATION), name=_name("s_modal"))
        s_alt = mx.read_model(temp_inputs(
            tmp_path / "s_alt", model_path(TWIN), model_points=six,
            edits={**NO_INFLATION, "guar_rate_table.csv": alt}), name=_name("s_alt"))
        try:
            built = {}
            for tag, model, month in (("modal", s, 60), ("alt", s_alt, 30)):
                spec = dataclasses.replace(SPEC, derived=((6, month),), future=())
                table, companions = build_sec_table(spec, model)
                built[tag] = (table[table["row_kind"] == "derived"], companions)
            (modal, by_modal), (other, by_alt) = built["modal"], built["alt"]
            other = other.assign(point_id=modal["point_id"].max() + 1, guar_ladder="alt")
            table = pd.concat([modal, other], ignore_index=True)
            ladders = pd.concat([by_modal[LADDERS], by_alt[LADDERS].assign(
                guar_ladder="alt")], ignore_index=True)
            paths = pd.concat([by_modal[PATHS], by_alt[PATHS]], ignore_index=True
                              ).drop_duplicates(["decl_path_id", "from_mth"])
            sec = mx.read_model(_sec_inputs(tmp_path / "sec", table,
                                            {**NO_INFLATION, LADDERS: ladders,
                                             PATHS: paths}), name=_name("sec_ladders"))
            try:
                on_modal, on_alt = table["point_id"]
                p, q = _point(sec, on_alt), _point(sec, on_modal)
                assert (p.guar_ladder(), q.guar_ladder()) == ("alt", "modal")
                assert p.credit_rate(0) == 0.02 and q.credit_rate(0) == 0.01
                assert _compare(_point(s_alt, 6), p, 30, SPLICE_EXEMPT) == []
                assert _compare(_point(s, 6), q, 60, SPLICE_EXEMPT) == []
                del p, q
            finally:
                _release_all(sec)
                sec.close()
        finally:
            for model in (s_alt, s):
                _release_all(model)
                model.close()

    def test_each_point_reads_its_own_issue_vintage(self, sec_model, tmp_path):
        """A point filed on another 연금사망률 strikes on it, in the deferral and at the
        switch (KRLIB-SEC-PLAN.md §6.8, *Decided* 2; §9 item 11).

        ``Pension_KR_S`` strikes the ``issue`` vintage on ``annuitant_issue`` for its whole
        block.  Here the anchor's twin, filed on ``annuitant_revised``, is S point 7, the
        anchor on the ``commencement`` vintage, which ``Pension_KR_S`` strikes on
        ``annuitant_revised``: the same 연금연액, and the same frame in every report, the
        deferral's deaths and the payout's read on the vintage filed.  So the issue vintage
        is the point's, and a row of a block in force may carry any table the anchor table
        holds for its sex.
        """
        model = _read_edited(tmp_path, _set("mort_table_issue", [T1], "annuitant_revised"))
        try:
            filed, seven = _point(model, T1), _row(sec_model, "twin", 7, 0)
            assert _table_key(filed) == "annuitant_revised" == _table_key(seven)
            assert filed.annuity_amount_pp() == seven.annuity_amount_pp()
            assert filed.annuity_amount_pp() != _row(sec_model, "twin", 1, 0
                                                     ).annuity_amount_pp()
            for report in REPORTS:
                assert frame_mismatches(seven.cells[report](), filed.cells[report](),
                                        rtol=0, atol=0) == [], report
            del filed, seven
        finally:
            _release_all(model)
            model.close()

    def test_the_loan_at_its_cap_continues_s(self, tmp_path):
        """The 보험계약대출 at its cap, the 해약환급금, continues S's from the valuation date.

        At the shipped basis the loan is half the 해약환급금 at its draw and never reaches
        its cap, so no case of the splice holds the cap's branch.  Here the whole
        해약환급금 is drawn, ``loan_draw_frac`` 1, at policy year 21, a year before the
        every-module point's 납입완료: the premiums keep the fund ahead of the loan for a
        year, and from 납입완료 the loan's 4.00% outgrows the fund and the cap binds.  The
        point restated at 255, below its cap, and at 290, at it, each continue S in every
        cell to its 연금개시일 and after, on the splice's tables (:data:`SPLICE_EDITS`), and
        between them reach both sides of the cap.
        """
        pricing = _then(_written("value", 1.0, _key_is("item", "loan_draw_frac")),
                        _written("value", 21, _key_is("item", "loan_draw_year")))
        edits = {**SPLICE_EDITS, PRICING: pricing}
        s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                      model_points=_s_table().loc[[9]], edits=edits),
                          name=_name("s_capped"))
        try:
            spec = dataclasses.replace(SPEC, derived=((9, 255), (9, 290)), future=())
            table, companions = build_sec_table(spec, s)
            table = table[table["row_kind"] == "derived"]
            sec = mx.read_model(_sec_inputs(tmp_path / "sec", table,
                                            {**edits, **companions}),
                                name=_name("sec_capped"))
            try:
                sides = set()
                for point_id, month in zip(table["point_id"], table["source_mth"]):
                    p = _point(sec, point_id)
                    assert _compare(_point(s, 9), p, month, SPLICE_EXEMPT) == [], month
                    for t in range(p.switch_mth()):
                        if p.loan_pp(t) > 0.0:
                            sides.add("at" if p.loan_pp(t) == p.cv_pp(t) else "below")
                    del p
                assert sides == {"at", "below"}, sides
            finally:
                _release_all(sec)
                sec.close()
        finally:
            _release_all(s)
            s.close()

    # ---------------------------------------------------------------------------
    # K14 -- history, read and not recomputed

    def test_what_was_struck_at_the_yeongeum_gaesiil_is_read_from_the_model_point(
            self, tmp_path):
        """The 연금연액, its 평가액, the survival to the switch and the vintage struck are
        history, read and not recomputed (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md §6.8).

        ``Pension_KR_S`` strikes the annuity from today's ``mort_table.csv`` and the
        공시이율 of its 연금개시일, so a model that dropped a column and did the same would
        pass every test at the shipped tables.  With both annuitant vintages made
        :data:`LIGHTER` and every path at :data:`DECLARED` at the valuation date
        (:data:`REVISED`), the anchor valued at 301 pays the annuity it carries in every
        instalment, to the count its carried survival to the switch runs off past the
        guarantee, where ``Pension_KR_S`` read on the revised tables strikes another; the
        5년납 certain form valued at 61 holds its 연금수령한도 to the 평가액 it carries; and
        the ratchet valued at 325 keeps the vintage it struck.  The anchor at its
        연금개시일, valued at 300, strikes at the revised tables from the fund it carries, its
        factor the one ``Pension_KR_S`` strikes at on them.  The revisions reach the
        payout's deaths from the valuation date on, and reach back over no month already
        run: the opening state is the shipped tables'.
        """
        edits = {**REVISED, **REVISED_PATHS}
        model = _read_edited(tmp_path / "sec", lambda t: t, edits=edits)
        s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                      edits={**REVISED, **S_REVISED_PATHS}),
                          name=_name("revised_s"))
        shipped = mx.read_model(model_path(SEC), name=_name("shipped"))
        committed = _committed()
        try:
            paying = _row(model, "derived", 1, 301)
            row = committed.loc[_label(committed, "derived", 1, 301)]
            carried = row["annuity_amount_pp_init"]
            assert paying.annuity_amount_pp() == carried
            assert paying.annuity_fund_net_pp() == row["annuity_fund_net_pp_init"]
            assert paying.lives_if_base() == row["surv_to_payout_init"]
            ts = range(paying.proj_len())
            assert all(paying.annuity_pp(t) == carried / 12.0 for t in ts)
            past = 12 * paying.guar_term_y() - 1
            assert paying.pols_if(past + 10) == pytest.approx(
                paying.pols_if(0) * paying.lives_if(past + 10) / row["surv_to_payout_init"],
                rel=1e-15)
            restruck = _point(s, 1)
            assert restruck.annuity_amount_pp() != carried
            before = _row(shipped, "derived", 1, 301)
            assert paying.pols_if(0) == before.pols_if(0)
            assert paying.pols_death(past + 10) != before.pols_death(past + 10)
            certain = _row(model, "derived", 6, 61)
            net = committed.loc[_label(committed, "derived", 6, 61),
                                "annuity_fund_net_pp_init"]
            assert certain.annuity_fund_net_pp() == net
            assert certain.annuity_limit_pp(0) == net / (11 - 1) * 1.2
            ratchet = _row(model, "derived", 9, 325)
            assert _table_key(ratchet) == "annuitant_issue" == committed.loc[
                _label(committed, "derived", 9, 325), "mort_table_struck"]
            striking = _row(model, "derived", 1, 300)
            assert striking.credit_rate(0) == DECLARED == restruck.credit_rate(300)
            assert striking.annuity_due_factor() == pytest.approx(
                restruck.annuity_due_factor(), rel=1e-15)
            assert striking.annuity_fund_pp() == max(
                striking.av_pp_init(), 1.001 * striking.cum_prem_pp_init())
            assert all(each.cells[check]() for each in (paying, certain, ratchet, striking)
                       for check in CHECK_CELLS)
            del paying, restruck, before, certain, ratchet, striking
        finally:
            for each in (shipped, s, model):
                _release_all(each)
                each.close()

    def test_each_opening_state_is_read_by_value(self, tmp_path):
        """Each opening-state column is read as the table holds it, at ``t_entry()``, by
        every cell that reads it (D6; KRLIB-SEC-PLAN.md §4, *Decided at the review of M1*'s
        lesson, each reader of a history column held).

        The shipped columns are what S reaches, so a reader that recomputed one from S's
        formulas, or read another column, would pass on them.  Written with values no
        formula gives:

        * on the anchor in force 84 months, a survival of 0.5 and a fund of 20,000,000 won:
          the survival rolls on from 0.5 and the fund from 20,000,000;
        * on the every-module point in force 200 months, its 100.1% floor switched on,
          premiums paid of 95,000,000 won, a 납입유예 taken later than the model-wide year
          puts it, inside the range ``Data`` holds them to, a loan of 1,000,000 and
          dividends of 500,000: the premiums paid roll on from 95,000,000, which the 100.1%
          floor at the switch reads, the loan and the dividends at their rates, and the
          평가액 at the switch nets them;
        * on the 5년납 certain form valued at 61, an annuity of 1,200,000 won a year and a
          평가액 of 40,000,000, above the 100.1% floor of its premiums paid, which ``Data``
          holds it to: each instalment is 100,000, and the 연금수령한도 is the 평가액's;
        * on the anchor valued at 301, a survival to the switch of 0.99, which the count
          past the guarantee divides by; and on the anchor valued at 420, past it, a
          survival of 0.5, which it divides by there;
        * on the ratchet valued at 325, the revised vintage struck: the payout's deaths run
          on it.
        """
        committed = _committed()
        early = _label(committed, "derived", 1, 84)
        drawn = _label(committed, "derived", 9, 200)
        certain = _label(committed, "derived", 6, 61)
        level = _label(committed, "derived", 1, 301)
        past = _label(committed, "derived", 1, 420)
        ratchet = _label(committed, "derived", 9, 325)
        edit = _then(_set("lives_if_init", [early], 0.5),
                     _set("av_pp_init", [early], 20000000.0),
                     _set("min_fund_on", [drawn], 1),
                     _set("cum_prem_pp_init", [drawn], 95000000.0),
                     _set("loan_pp_init", [drawn], 1000000.0),
                     _set("div_acc_pp_init", [drawn], 500000.0),
                     _set("annuity_amount_pp_init", [certain], 1200000.0),
                     _set("annuity_fund_net_pp_init", [certain], 40000000.0),
                     _set("surv_to_payout_init", [level], 0.99),
                     _set("lives_if_init", [past], 0.5),
                     _set("mort_table_struck", [ratchet], "annuitant_revised"))
        model = _read_edited(tmp_path, edit)
        shipped = mx.read_model(model_path(SEC), name=_name("shipped"))
        try:
            p = _point(model, early)
            assert p.lives_if(0) == 0.5
            assert p.lives_if(1) == 0.5 * (1.0 - p.mort_rate_mth(0))
            assert p.av_pp(0) == 20000000.0
            assert p.av_pp(1) == (20000000.0 + p.prem_to_av_pp(0) - p.charge_from_av_pp(0)
                                  ) * (1.0 + p.credit_rate_mth(0))
            q = _point(model, drawn)
            assert q.cum_prem_pp(0) == 95000000.0
            assert q.cum_prem_pp(1) == 95000000.0 + q.prem_mth_pp() + q.addl_prem_mth_pp()
            assert q.cum_prem_pp(q.switch_mth()) == 95000000.0 + 64 * q.prem_mth_pp()
            assert q.min_fund_pp() == 1.001 * q.cum_prem_pp(q.switch_mth())
            monthly = (1.0 + q.pricing_basis("loan_rate")) ** (1.0 / 12.0) - 1.0
            assert q.loan_pp(0) == 1000000.0 and q.loan_pp(1) == 1000000.0 * (1.0 + monthly)
            gain = (1.0 + q.pricing_basis("div_int_rate")) ** (1.0 / 12.0) - 1.0
            assert q.div_acc_pp(0) == 500000.0
            assert q.div_acc_pp(1) == (500000.0 + q.div_credit_pp(0)) * (1.0 + gain)
            n = q.switch_mth()
            assert q.annuity_fund_net_pp() == (q.annuity_fund_pp() + q.div_acc_pp(n)
                                               - q.loan_pp(n))
            r = _point(model, certain)
            assert r.annuity_pp(0) == 100000.0 and r.annuity_amount_pp() == 1200000.0
            assert r.annuity_limit_pp(0) == 40000000.0 / (11 - 1) * 1.2
            v = _point(model, level)
            assert v.lives_if_base() == 0.99
            beyond = 12 * v.guar_term_y() + 10
            assert v.pols_if(beyond) == v.pols_if(0) * (v.lives_if(beyond) / 0.99)
            w = _point(model, past)
            assert w.lives_if_base() == 0.5 == w.lives_if(0)
            assert w.pols_if(1) == w.pols_if(0) * (w.lives_if(1) / 0.5)
            x, y = _point(model, ratchet), _row(shipped, "derived", 9, 325)
            assert (_table_key(x), _table_key(y)) == (
                "annuitant_revised", "annuitant_issue")
            assert x.mort_rate_base(0) != y.mort_rate_base(0)
            assert x.annuity_amount_pp() == y.annuity_amount_pp()
            assert all(each.cells[check]() for each in (p, q, r, v, w, x)
                       for check in CHECK_CELLS if check != "check_min_fund")
            del p, q, r, v, w, x, y
        finally:
            for each in (shipped, model):
                _release_all(each)
                each.close()

    # ---------------------------------------------------------------------------
    # The docstrings and the shared tables

    def test_the_docstrings_describe_the_valuation_clock(self, sec_model, s_model):
        """The docstrings say what this model is, and none says what only Pension_KR_S is.

        Whitespace is collapsed first, as ``test_model_conventions_kr`` collapses it, so
        that a phrase split across a line break still matches.  The Projection docstring
        names the valuation date, BasicTerm_SE, the policy clock, the SEC table and the
        history the opening state carries.  The symbol map in it maps every cell running in
        force adds, which are exactly the cells ``Pension_KR_S`` lacks, and names nothing
        the model lacks: every name in it is a cell or a Reference.  No row of a simple
        table in any docstring puts text between two of its columns
        (:func:`_table_overruns`), which would drop the table from the rendered page.  And
        no docstring says what :data:`STALE` matches.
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
        assert not stale, f"docstrings that describe Pension_KR_S: {stale}"

    def test_the_sec_model_reads_the_s_tables_in_place(self, sec_model, s_model):
        """One copy of each assumption table serves both models (D1).

        The two ``input_dir()`` s are one directory, and SEC's filename References are S's
        with the three files of its own changed: ``model_point_file`` to
        ``model_point_table_sec.csv``, ``decl_rate_file`` to ``decl_rate_table_sec.csv``
        and ``guar_rate_file`` to ``guar_rate_table_sec.csv``: an edit to a table reaches
        both models, and the two can never drift apart.
        """
        assert sec_model.Data.input_dir() == s_model.Data.input_dir()
        files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE, "decl_rate_file": PATHS,
            "guar_rate_file": LADDERS}


# ---------------------------------------------------------------------------
# The C step's representation (KRLIB-SEC-PLAN.md §6.8, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array or a vector indexed by integers (USLIB-SEC-PLAN.md R5-R8); a
# timing, an instant, a kind and a table are int codes, and the claims total is a code of
# its own (R9, R10); and every sum Pension_KR_S takes with Python's sum is written out as
# the loop sum runs (R12).  These tests hold the representation in modelx, with no
# compiler, in seconds: the compiled section after the fingerprint holds the compiled
# model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_kr.py's SUM_COMPENSATES reads
# it.  The 표준해약공제액's loading and 주6 deduction and the 연금수령한도's twelve
# instalments sum as Pension_KR_S's sum() does, written out, so they are S's bits only
# where sum() compensates.  Python 3.11's sum() adds left to right, and there S's sums part
# from these: the bit test holds the rest and skips the bits there, with this reason.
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


def _variant_twins(tmp_path, table, edits=None):
    """S on ``table``, a table of S points, read from a copy on ``edits``, and SEC on the
    twins the generator builds of it, each S point's issued at the valuation date under its
    own ``point_id``, its path and its ladder in the companions beside it: ``(s, sec)``,
    both for the caller to release and close."""
    edits = dict(edits or {})
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table,
                                  edits=edits), name=_name("twins_s"))
    spec = dataclasses.replace(SPEC, derived=(), future=())
    twins, companions = build_sec_table(spec, s)
    assert set(companions) == {PATHS, LADDERS}
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins, {**edits, **companions}),
                        name=_name("twins"))
    return s, sec


def _cap_terms(x):
    """The terms of the 표준해약공제액's two sums on point ``x``, S's or SEC's, in S's order,
    as S's generators form them: ``(loading, deduction)``, the loading at each policy month
    of the premium term from issue, S's ``acq_charge_rate(s)`` and ``maint_charge_rate(s)``
    or SEC's ``_pm`` cells, and the 주6 deduction's acquisition amount at each year of the
    계약체결비용 discounted at the 평균공시이율."""
    m = x.premium_term_y()
    pm = "_pm" if "acq_charge_rate_pm" in x.cells else ""
    acq_rate = x.cells["acq_charge_rate" + pm]
    maint_rate = x.cells["maint_charge_rate" + pm]
    loading = [x.prem_mth_pp() * (acq_rate(s) + maint_rate(s)) for s in range(12 * m)]
    years = int(min(m, x.pricing_basis("acq_charge_years")))
    i = x.avg_decl_rate()
    acq = x.prem_pp() * x.pricing_basis("acq_charge_rate")
    return loading, [acq / (1.0 + i) ** s for s in range(years)]


def _cap_value(x, loading, deduction):
    """``surr_chg_cap_pp()`` of point ``x`` from its two totals, as both models form it,
    the floor keeping a NaN as this model's does."""
    m = x.premium_term_y()
    level = min(m, x.pricing_basis("surr_chg_cap_level_years"))
    coeff = x.pricing_basis("surr_chg_cap_rate_par" if x.par() else "surr_chg_cap_rate")
    gross = coeff * (x.prem_pp() - loading / level) * min(
        m, x.pricing_basis("surr_chg_cap_term_cap"))
    v = gross - deduction
    return v if v != v else max(0.0, v)


def _limit_months(x):
    """The months of point ``x``, S's or SEC's, at which ``check_annuity_limit_resid``
    sums: each anniversary of the 연금개시일 in payment, on the policy clock, in the
    frame."""
    n = x.annuitisation_t()
    if "duration_mth" in x.cells:
        return [t for t in range(x.proj_len()) if x.is_active(t)
                and x.duration_mth(t) >= n and x.duration_mth(t) % 12 == n % 12]
    return [t for t in range(x.proj_len()) if t >= n and t % 12 == n % 12]


def _instalments(x, t):
    """The instalments ``check_annuity_limit_resid(t)`` sums on point ``x``, in S's order:
    the payment year's twelve, to the frame's end."""
    return [x.annuity_pp(u) for u in range(t, min(t + 12, x.proj_len()))]


# A row of the test's own making on which a plain total parts from sum's in the loading,
# which it does on none of S's points nor the variants (JPLIB-SEC-PLAN.md §4, *Decided at
# the review of M5*): the anchor at a 기본보험료 of ₩6,000,001 a year, whose twelfths, at the
# two charges' 4.5% and 3%, round apart in the loading's last bits (M20's search: the
# anchor's premiums 6,000,001 to 6,000,399, most of which part).
LOADING_TWIN = 25
LOADING_PREMIUM = 6000001


def _sum_table():
    """S's nine points and :data:`LOADING_TWIN`, the anchor at :data:`LOADING_PREMIUM`."""
    loading = _s_table().loc[[1]].assign(policy_id="KR-PEN-9025",
                                         premium_pp=LOADING_PREMIUM)
    loading.index = pd.Index([LOADING_TWIN], name="point_id")
    return pd.concat([_s_table(), loading])


# The twins the bits test reads: S's nine points, on which a plain total parts from sum's
# in the deduction, on points 3 and 6, and in the instalments, at anniversaries in payment
# (KRLIB-SEC-PLAN.md §6.8, *C*, *Sums*); and LOADING_TWIN, on which one parts in the
# loading.  T1 holds S's nine twins at rtol 0 besides.
SUM_TWINS = (*S_POINTS, LOADING_TWIN)

# The 주6 deduction's order shows on an accepted row of the test's own making (M20's
# review, finding 2), as WholeLife's claims total's does on its (M4's review, finding 1):
# S point 1's twin at a 기본보험료 of ₩2,808,280 a year, on a pricing table whose
# 평균공시이율 is 3,859,670,642,563,481.5, a rate above -1, which Data accepts, and whose
# 별표 14 coefficient is 0.0025, every other value shipped.  The deduction is a geometric
# series over the 계약체결비용's seven years, the acquisition amount over (1 + i) ** s, and
# at a discount near 2**52 its second and third terms add to an odd multiple of half an
# ulp of the first, beside a rounding tie, so that the compensated sum in S's order,
# 0x1.4918666666667p+15, parts from the same terms reversed, 0x1.4918666666668p+15, where
# the C step's 60,000 draws, the 평균공시이율 at most 2, met neither that rate nor that
# structure; and the coefficient brings the gross amount within a factor of two of the
# deduction, so that the cap keeps the last bit, 0x1.1ab1602752545p+15 in S's order and
# ...544p+15 with the deduction reversed.  The loading's two runs of equal terms showed
# their order on none of the review's 200,000 draws, and a payment year's instalments
# are equal.
ORDER_ROW = 26
ORDER_PREMIUM = 2808280.0
ORDER_EDITS = {PRICING: _then(_pricing_item("avg_decl_rate", 3859670642563481.5),
                              _pricing_item("surr_chg_cap_rate", 0.0025))}


def _order_table():
    """S point 1 at :data:`ORDER_PREMIUM`, under the label :data:`ORDER_ROW`."""
    row = _s_table().loc[[1]].assign(policy_id="KR-PEN-9026", premium_pp=ORDER_PREMIUM)
    row.index = pd.Index([ORDER_ROW], name="point_id")
    return row

# The sums Pension_KR_S takes with sum(), each named for what it totals.
SUM_NAMES = ("loading", "deduction", "instalments")


def test_the_sums_are_s_sums_bit_for_bit(tmp_path):
    """The sums ``Pension_KR_S`` takes with ``sum`` are S's floats to the last bit.

    S sums the 표준해약공제액's loading over the premium term's policy months and its 주6
    deduction over the 계약체결비용's years, in ``surr_chg_cap_pp``, and the payment
    year's twelve instalments, in ``check_annuity_limit_resid``, with Python's ``sum``,
    which compensates from Python 3.12, Neumaier's improvement of Kahan's summation; a
    compiled cell cannot call it, so each sum here is that loop written out over S's terms
    in S's order.  Nothing else sees the loops bit for bit: T1 compares S's twins, T2 and
    T3 to 1e-9, the fingerprint covers the reports alone, and C4 compares two engines that
    run the same loop; and a plain sum leaves every check closing.  So, on the twins of
    :data:`SUM_TWINS` (:func:`_variant_twins`), on S's tables: the cap on every twin, and
    the limit's residual at every anniversary of the 연금개시일 in the frame.

    First, what rests on no ``sum``: each agrees with S's to 1e-12 relative, and each is
    what the twin's own terms give (:func:`_cap_terms`, :func:`_instalments`), added as
    ``sum`` adds floats from 3.12, written out in this test (:func:`_compensated`), on any
    Python, so that the loop's order is S's and its compensation ``sum``'s.  Then, where
    ``sum()`` adds left to right, on Python 3.11 (:data:`SUM_COMPENSATES`), S's sums are
    plain and these are not, and the bits skip, naming Python 3.11 (:data:`SUM_311`).
    Elsewhere every bit must agree with S's, and each of S's three sums must part from a
    plain sum of the same terms on some twin, so that the comparison can fail
    (KRLIB-SEC-PLAN.md §6.8, *C*, *Sums*): the deduction on S's points 3 and 6, the
    instalments at anniversaries in payment, and the loading on :data:`LOADING_TWIN`.

    And the deduction's order, on :data:`ORDER_ROW`, on its own pricing table
    (:data:`ORDER_EDITS`): first, on any Python, the row is accepted, every check closing,
    its deduction's terms are S's, its cap is its terms added as ``sum`` adds them from
    Python 3.12 (:func:`_compensated`), and the same terms reversed give another deduction
    and another cap, so that the row keeps its power; then, past the guard, the cap is S's
    by ``float.hex``.  A loop summing the deduction from its last year down, or in any
    order but S's, parts there.
    """
    rows, apart_plainly = [], dict.fromkeys(SUM_NAMES, 0)
    order_s, order_sec = _variant_twins(tmp_path / "order", _order_table(), ORDER_EDITS)
    s, sec = _variant_twins(tmp_path, _sum_table())
    try:
        op, osp = _point(order_sec, ORDER_ROW), _point(order_s, ORDER_ROW)
        assert all(op.cells[check]() for check in CHECK_CELLS), ORDER_ROW
        o_loading, o_deduction = _cap_terms(op)
        assert o_deduction == _cap_terms(osp)[1] and len(o_deduction) == 7, o_deduction
        forward = _compensated(o_deduction)
        backward = _compensated(list(reversed(o_deduction)))
        assert forward.hex() != backward.hex(), (forward.hex(), backward.hex())
        order_cap = op.surr_chg_cap_pp()
        written = _cap_value(op, _compensated(o_loading), forward)
        reversed_cap = _cap_value(op, _compensated(o_loading), backward)
        assert order_cap.hex() == written.hex() != reversed_cap.hex(), (
            order_cap.hex(), written.hex(), reversed_cap.hex())
        order_s_cap = osp.surr_chg_cap_pp()
        del op, osp
        table = sec.Data.model_point_table()
        for key, label in zip(point_keys(sec), table.index):
            p, sp = projection(sec, key), _point(s, label)
            loading, deduction = _cap_terms(p)
            s_loading, s_deduction = _cap_terms(sp)
            want = sp.surr_chg_cap_pp()
            rows.append(("surr_chg_cap_pp", label, None, p.surr_chg_cap_pp(), want,
                         _cap_value(p, _compensated(loading), _compensated(deduction))))
            plain = {"loading": _cap_value(sp, _plain(s_loading), _compensated(s_deduction)),
                     "deduction": _cap_value(sp, _compensated(s_loading),
                                             _plain(s_deduction))}
            for name, value in plain.items():
                apart_plainly[name] += float(value).hex() != float(want).hex()
            for t in _limit_months(sp):
                want = sp.check_annuity_limit_resid(t)
                rows.append(("check_annuity_limit_resid", label, t,
                             p.check_annuity_limit_resid(t), want,
                             p.annuity_limit_pp(t) - _compensated(_instalments(p, t))))
                plain = sp.annuity_limit_pp(t) - _plain(_instalments(sp, t))
                apart_plainly["instalments"] += float(plain).hex() != float(want).hex()
            del p, sp
            _release(sec, key)
        assert {row[1] for row in rows} == set(SUM_TWINS), {row[1] for row in rows}
        found = [f"{name}, point {label}, t = {t}: {mine!r}, S {want!r}"
                 for name, label, t, mine, want, _ in rows
                 if not mine == pytest.approx(want, rel=1e-12, abs=0)]
        assert not found, f"a sum parts from S's: {found[:10]}"
        found = [f"{name}, point {label}, t = {t}: {mine!r}, its terms {written!r}"
                 for name, label, t, mine, _, written in rows
                 if float(mine).hex() != float(written).hex()]
        assert not found, f"a sum is not its terms added as sum() adds them: {found[:10]}"
        _hold_the_sums_bits()
        found = [f"{name}, point {label}, t = {t}: {mine!r}, S {want!r}"
                 for name, label, t, mine, want, _ in rows
                 if float(mine).hex() != float(want).hex()]
        assert not found, f"{len(found)} sums apart: {found[:10]}"
        assert all(apart_plainly.values()), apart_plainly
        assert order_cap.hex() == order_s_cap.hex(), (order_cap.hex(), order_s_cap.hex())
    finally:
        for model in (sec, s, order_sec, order_s):
            _release_all(model)
            model.close()


# The 주6 deduction past the largest float: the anchor's twin on a pricing table whose
# 계약체결비용 takes 90% of the 기본보험료 for 20 years, at a 평균공시이율 one float above -1,
# every value inside its domain, so that the deduction's discount, (1 + i) ** s, falls
# below 1e-303 at s = 19 and its term, the acquisition amount over it, passes the largest
# float, the year's total with it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*: a
# total's compensation is held at an infinite total; Term's C step's review, finding 3).
# The sum's carried error is NaN there, which CPython's sum leaves out as not finite, and a
# loop that added it back would give NaN where S gives an infinity, and the cap, S's
# max(0, gross - deduct), NaN where S's is 0.
DEDUCTION_PAST = {PRICING: _then(_pricing_item("acq_charge_rate", 0.9),
                                 _pricing_item("acq_charge_years", 20),
                                 _pricing_item("avg_decl_rate", _FIRST_ABOVE_MINUS_1))}


def test_the_cap_is_s_cap_at_an_infinite_total(tmp_path):
    """Where the 주6 deduction passes the largest float, ``surr_chg_cap_pp()`` is
    ``Pension_KR_S``'s, its compensation's finite guard keeping the total an infinity.

    On S point 1 and its twin on the tables of :data:`DEDUCTION_PAST`, the deduction's terms
    reach an infinity, which the terms added with the carried error put back whatever it
    is turn to NaN (:func:`_unguarded`), so that the case is the one it names; and the cap
    and the 해약공제액 it caps, in the first month, are S's, by ``float.hex`` and by
    ``repr``, 0.0, the floor of a gross amount less an infinity.  On any Python: ``sum``
    gives the infinity whether it adds left to right or compensates.  The compiled section
    holds the compiled loop on the same row.
    """
    s, sec = _variant_twins(tmp_path, _s_table().loc[[1]], DEDUCTION_PAST)
    try:
        sp, p = _point(s, 1), _point(sec, 1)
        _, terms = _cap_terms(p)
        assert math.isinf(_compensated(terms)) and math.isnan(_unguarded(terms)), terms
        apart = []
        for name, args in (("surr_chg_cap_pp", ()), ("surr_chg_pp", (0,)),
                           ("check_surr_chg_cap_resid", (0,))):
            want, have = sp.cells[name](*args), p.cells[name](*args)
            if (float(want).hex(), repr(want)) != (float(have).hex(), repr(have)):
                apart.append(f"{name}{args}: {have!r}, S {want!r}")
        assert p.surr_chg_cap_pp() == 0.0 and not apart, apart
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# The 표준해약공제액's loading past the largest float (M20's review, finding 3): the anchor's
# twin at a 기본보험료 of 1e308 a year, on a tax table whose contribution_ceiling is the
# largest float and a pricing table whose two charges take 0.5 of the premium each, the
# edges TABLE_EDGES reads, every value inside its domain: the loading's monthly terms reach
# an infinity, the sum with them, and the cap, S's max(0, gross - deduct), is 0.0.
LOADING_PAST = {TAX: _written("value", sys.float_info.max,
                              _key_is("item", "contribution_ceiling")),
                PRICING: _then(_pricing_item("acq_charge_rate", 0.5),
                               _pricing_item("maint_charge_rate", 0.5))}
LOADING_PAST_PREMIUM = 1e308


def _instalments_past(table):
    """The model point table with :data:`C421`, the 20-year 확정기간연금형 in payment at 421,
    paying the largest float a year on a 평가액 of a 11.9th of it, which strikes it (rule
    19): a payment year's twelve instalments add to an infinity (M20's review, finding
    3)."""
    return _then(_set("annuity_amount_pp_init", [C421], sys.float_info.max),
                 _set("annuity_fund_net_pp_init", [C421], sys.float_info.max / 11.9))(table)


def test_the_loading_and_the_instalments_are_s_at_an_infinite_total(tmp_path):
    """Where the 표준해약공제액's loading or a payment year's instalments pass the largest
    float, the cap and the limit's residual are ``Pension_KR_S``'s, each compensated sum's
    finite guard keeping the total an infinity (JPLIB-SEC-PLAN.md §4, *Decided at the
    review of M8*; M20's review, finding 3).

    On S point 1's twin at :data:`LOADING_PAST_PREMIUM` on :data:`LOADING_PAST`'s tables,
    the loading's terms reach an infinity, which the terms added with the carried error put
    back whatever it is turn to NaN (:func:`_unguarded`), so that the case is the one it
    names: the cap, the 해약공제액 it caps and the cap's residual in the first month are S's,
    by ``float.hex`` and by ``repr``, the cap 0.0.  And on the committed point
    :func:`_instalments_past` strikes, at each anniversary of its payment in the frame, the
    twelve instalments add to an infinity, the unguarded loop to NaN, and the residual,
    the limit less them, is their terms added as ``sum`` adds them on this interpreter,
    ``-inf``.  On any Python: ``sum`` gives the infinity whether it adds left to right or
    compensates.  The compiled section holds the compiled loops on the same rows.
    """
    s, sec = _variant_twins(tmp_path / "loading",
                            _s_table().loc[[1]].assign(premium_pp=LOADING_PAST_PREMIUM),
                            LOADING_PAST)
    try:
        sp, p = _point(s, 1), _point(sec, 1)
        loading, deduction = _cap_terms(p)
        assert math.isinf(_compensated(loading)) and math.isnan(_unguarded(loading)), (
            _compensated(loading), _unguarded(loading))
        assert math.isnan(_cap_value(p, _unguarded(loading), _compensated(deduction)))
        apart = []
        for name, args in (("surr_chg_cap_pp", ()), ("surr_chg_pp", (0,)),
                           ("check_surr_chg_cap_resid", (0,))):
            want, have = sp.cells[name](*args), p.cells[name](*args)
            if (float(want).hex(), repr(want)) != (float(have).hex(), repr(have)):
                apart.append(f"{name}{args}: {have!r}, S {want!r}")
        assert p.surr_chg_cap_pp() == 0.0 and not apart, apart
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    model = _read_edited(tmp_path / "instalments", _instalments_past)
    try:
        p = _point(model, C421)
        months, apart = [], []
        for t in _limit_months(p):
            terms = _instalments(p, t)
            if not math.isinf(_compensated(terms)):
                continue
            months.append(t)
            if not math.isnan(_unguarded(terms)):
                apart.append(f"t = {t}: unguarded {_unguarded(terms)!r}, not NaN")
            want = p.annuity_limit_pp(t) - sum(terms)
            have = p.check_annuity_limit_resid(t)
            if (float(want).hex(), repr(want)) != (float(have).hex(), repr(have)):
                apart.append(f"t = {t}: {have!r}, its terms {want!r}")
        assert months and not apart, (months, apart)
        assert p.check_annuity_limit_resid(months[0]) == -math.inf, months
        del p
    finally:
        _release_all(model)
        model.close()


# The twins the all-total test reads beside the committed points: the anchor, the
# 확정기간연금형 point with its maturity, the every-module point, and the variants at the
# longest cover, with every module on and with the 해약공제액 at its cap, each kind of
# month the claims meet.
ALL_TWINS = (1, 4, 9, 10, 11, 16)


def test_the_all_total_is_s_total_bit_for_bit(sec_model, tmp_path):
    """``claims(t, ALL)`` is ``Pension_KR_S``'s ``claims(t)`` to the last bit, and no order
    of its kinds can show.

    S totals its three kinds with ``sum``, ``ANNUITY``, ``DEATH`` then ``LAPSE``, and here
    it is a chain of ``+`` from ``0.0`` in S's order, a code of its own, ``ALL``, for S's
    ``kind=None`` (``Projection.claims``, USLIB-SEC-PLAN.md R9, R12).  At most two kinds
    are non-zero in a month (KRLIB-SEC-PLAN.md §6.8, *C*, *Sums*): the death and the
    surrender claims in the deferral and the instalment from the 연금개시일, a death in
    payment paying nothing; and the sum of two floats is their one rounded addition,
    whether ``sum`` compensates or not, in either order.  And the death claim, the second
    term, is never a negative zero, the death benefit at ``t + 1`` a floor at ``0.0``
    times the month's deaths, a floor at ``0.0`` in payment, so no start's sign can show,
    ``sum``'s int 0 or this chain's ``0.0`` alike, adding it turning any -0.0 before it to
    0.0: neither the order nor the start is a choice a row could tell.  The instalment, the
    first term, is -0.0 on an accepted row, an annuity in payment written -0.0, which
    ``Data`` reads as a number, 0 or more (M20's review, finding 10), so the premise is the
    death claim's, not the instalment's.  So, in every month of every committed point's
    frame and the month after it, and of the twins of :data:`ALL_TWINS`
    (:func:`_variant_twins`): the kinds non-zero together are counted, the annuity never
    beside the death or the surrender claim and the death claim never -0.0, which are
    asserted, and two in some month, so that the count is no vacuous one; the total is
    compared by ``float.hex`` with the row's own three kinds added in S's order, written
    out here; and on every twin with S's ``claims(t)`` itself, by ``float.hex``.  And on
    the committed table with the anchor at 301 and the 20-year certain form at 659 paying
    an annuity of -0.0 (:func:`_negative_annuities`), the instalment is -0.0 in every month
    of their frames, the death claim never, and the total 0.0 from either start.  T1
    compares the totals to 1e-9; this compares their bits, on any Python.
    """
    total = _code(sec_model.Projection, "ALL")
    kinds = [_code(sec_model.Projection, kind) for kind in KINDS]
    assert kinds == list(range(3)) and total == 3, (kinds, total)
    found, counts = [], dict.fromkeys(range(4), 0)
    s, sec = _variant_twins(tmp_path, _s_table_with_variants().loc[list(ALL_TWINS)],
                            SPLICE_EDITS)
    try:
        for model in (sec_model, sec):
            table = model.Data.model_point_table()
            for key, label in zip(point_keys(model), table.index):
                p = projection(model, key)
                sp = _point(s, label) if model is sec else None
                for t in range(p.proj_len() + 1):
                    annuity, death, lapse = (p.claims(t, kind) for kind in kinds)
                    counts[sum(v != 0.0 for v in (annuity, death, lapse))] += 1
                    if annuity != 0.0 and (death != 0.0 or lapse != 0.0):
                        found.append(f"{model.name} point {label}, t = {t}: the kinds "
                                     f"{(annuity, death, lapse)}")
                    if math.copysign(1.0, death) < 0.0:
                        found.append(f"{model.name} point {label}, t = {t}: the death "
                                     f"claim {death!r}, a negative zero")
                    chain = ((0.0 + annuity) + death) + lapse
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
        assert counts[3] == 0 and counts[2] > 0 and counts[1] > 0, counts
        assert not found, found[:10]
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    model = _read_edited(tmp_path / "negative", _negative_annuities)
    try:
        for label in NEGATIVE_ANNUITIES:
            p = _point(model, label)
            assert p.proj_len() > 0, label
            for t in range(p.proj_len() + 1):
                annuity, death, lapse = (p.claims(t, kind) for kind in kinds)
                if t < p.proj_len():
                    assert annuity == 0.0 and math.copysign(1.0, annuity) < 0.0, (
                        label, t, annuity)
                assert math.copysign(1.0, death) > 0.0, (label, t, death)
                for start in (0.0, -0.0):
                    chain = ((start + annuity) + death) + lapse
                    assert p.claims(t, total).hex() == chain.hex() == "0x0.0p+0", (
                        label, t, start)
            del p
    finally:
        _release_all(model)
        model.close()


# The committed points paying an annuity of -0.0 in the all-total test: the anchor in
# payment at 301 and the 20-year certain form at its last instalment, 659 (M20's review,
# finding 10).
NEGATIVE_ANNUITIES = (D301, _label(_committed(), "derived", 4, 659))


def _negative_annuities(table):
    """The model point table with each point of :data:`NEGATIVE_ANNUITIES` paying an
    annuity of -0.0 a year, which ``Data`` reads as a number, 0 or more."""
    return _set("annuity_amount_pp_init", list(NEGATIVE_ANNUITIES), -0.0)(table)


# The death claim past the largest float: S point 1 and its twin at a count of 1e306, which
# Data accepts, every other column as committed, so that the deaths times the death
# benefit pass the largest float in the deferral (Term's C step's review, finding 3;
# JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*: a total is held at an infinite
# total).
INFINITE_COUNT = 1e306


def test_the_all_total_is_s_total_at_an_infinite_total(tmp_path):
    """Where the death claim passes the largest float, ``claims(t, ALL)`` is
    ``Pension_KR_S``'s ``claims(t)``, an infinity, in every month of the frame.

    On the twin of S point 1 at :data:`INFINITE_COUNT`, and on S's point at the same count,
    the total is compared with S's ``claims(t)`` in every month by ``float.hex`` and by
    ``repr``, and the death claim must be infinite in some month, so that the case is the
    one it names.  The total adds no carried error, being a chain of ``+``, and S's ``sum``
    leaves its NaN out as not finite, so that an infinite kind and the others give the
    infinity in either engine.  The compiled section holds the compiled chain on the same
    row.
    """
    table = _s_table().loc[[1]].assign(pols_if_init=INFINITE_COUNT)
    s, sec = _variant_twins(tmp_path, table)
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
# is read by; each payout form, the anchor's 종신연금형 and point 4's 확정기간연금형; each
# vintage, the anchor's issue, point 7's commencement and point 9's ratchet; each 해지
# basis, the anchor's pension and point 5's savings; each scenario, the anchor's base,
# point 6's floor and point 8's hybrid, which the generator turns into paths of their own;
# each flag on and off; and the numbers Pension_KR_S reads with int, the ages, the terms
# and the holiday, written as floats, which Data reads by value: a fraction Data refuses
# (its rules), so the decodes meet none.  The savings point comes first: Data numbers a
# point's basis by its place among the lapse table's bases, sorted, pension then savings,
# and a table whose first row is on pension, as S's and the committed one are, gives the
# same numbers as a decode that numbered the bases by their first appearance in the model
# point table, which this order tells apart, each point's lapse rate then read from the
# other basis in every month (M20's review, finding 4).
DECODED = [
    (5, {"lapse_basis": "savings"}),
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    (1, {"payout_form": "life_guar"}), (4, {"payout_form": "certain"}),
    (1, {"mort_vintage": "issue"}), (7, {"mort_vintage": "commencement"}),
    (9, {"mort_vintage": "ratchet"}),
    (1, {"lapse_basis": "pension"}),
    (1, {"rate_scenario": "base"}), (6, {"rate_scenario": "floor"}),
    (8, {"rate_scenario": "hybrid"}),
    (1, {"min_fund_on": 0, "loan_on": 1, "par": 1, "div_rate": 0.002}),
    (9, {"issue_age": 40.0, "premium_term_y": 20.0, "defer_gap_y": 5.0,
         "annuity_start_age": 65.0, "payout_term_y": 10.0, "guar_term_y": 10.0,
         "holiday_years": 2.0}),
]

# The cells each decoded point is compared on, Pension_KR_S's own, which read the text or
# the number themselves, and their decodes here, each against S's reading of the text.
# The cells of a table are compared at each of its codes and every age the mortality
# table holds, and of a month at every month of the frame.
DECODING_CELLS = ("sex", "payout_form", "mort_vintage", "lapse_basis", "issue_age",
                  "premium_term_y", "defer_gap_y", "annuity_start_age", "prem_pp",
                  "addl_prem_pp", "payout_term_y", "guar_term_y", "min_fund_on",
                  "surr_chg_rate", "holiday_years", "loan_on", "par", "div_rate")
TABLE_CELLS = ("mort_rate_at_age", "mort_rate_law")
MONTH_CELLS = ("decl_rate", "min_guar_rate", "credit_rate", "lapse_rate")


def _sorted_keys(file, column):
    """The values of ``column`` of the product's ``file``, sorted, as ``Data`` numbers
    them."""
    return sorted(set(pd.read_csv(model_path(SEC).parent / file)[column]))


DECODES = {
    "sex_code": lambda s, p: ("M", "F").index(s.sex()),
    "is_life_form": lambda s, p: s.payout_form() == "life_guar",
    "vintage_code": lambda s, p: ("issue", "commencement", "ratchet").index(
        s.mort_vintage()),
    "lapse_basis_code": lambda s, p: _sorted_keys(LAPSE, "basis").index(s.lapse_basis()),
    "path_code": lambda s, p: sorted(set(p.data.decl_paths().index.get_level_values(
        "decl_path_id"))).index(p.decl_path_id()),
    "ladder_code": lambda s, p: sorted(set(p.data.guar_ladders().index.get_level_values(
        "guar_ladder"))).index(p.guar_ladder()),
    "mort_table_struck_code": lambda s, p: -1,
    "mort_row": lambda s, p: 2 * _sorted_keys(MORT, "table").index(
        p.mort_table_issue()) + ("M", "F").index(s.sex()),
}


def test_every_decode_is_pension_kr_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``Pension_KR_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin,
    generated from it, into a copy of SEC's, the first on the ``savings`` basis, so that a
    basis numbered by its first appearance in the table, not its place among the lapse
    table's, would part.  On each pair every cell of
    :data:`DECODING_CELLS` agrees exactly, in value and in type, the labels, the flags and
    the numbers S reads with ``int`` among them, written as floats; each decode of
    :data:`DECODES` is S's reading of the text, as an int: the sex's row, M 0 and F 1, the
    form's flag, the vintage's code, the basis's, the path's and the ladder's numbers their
    places among the file's keys in their sorted order, the vintage struck -1 on a twin,
    which strikes none, and the issue table's row of the mortality arrays; the table the
    annuity is struck on is S's key (:func:`_table_key`); the cells of
    :data:`TABLE_CELLS` are S's at both tables, by code, at every age the mortality table
    holds, the terminal age and ``omega_age`` with them; and the cells of
    :data:`MONTH_CELLS` S's in every month of the frame.  T1 and the splice see these
    through the cells that use them, at the values their points carry; this sees every
    value, on its own.
    """
    s_table = _s_table()
    rows = []
    for i, (base, changes) in enumerate(DECODED, start=1):
        row = s_table.loc[[base]].assign(**changes, policy_id=f"KR-PEN-8{i:03d}")
        row.index = pd.Index([i], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    s, sec = _variant_twins(tmp_path, table)
    found = []
    try:
        for (base, changes), key, label in zip(DECODED, point_keys(sec), table.index):
            case = f"S point {base} with {changes}"
            sp, p = _point(s, label), projection(sec, key)
            for cell in DECODING_CELLS:
                want, got = sp.cells[cell](), p.cells[cell]()
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S {want!r}")
            for cell, read in DECODES.items():
                want = read(sp, p)
                got = (p.mort_row(_code(p, "ANNUITANT_ISSUE")) if cell == "mort_row"
                       else p.cells[cell]())
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S's text gives {want!r}")
            if _table_key(p) != sp.mort_table_name():
                found.append(f"{case}: mort_table_name() is {_table_key(p)!r}, S "
                             f"{sp.mort_table_name()!r}")
            for name in ("annuitant_issue", "annuitant_revised"):
                code = _code(p, name)
                omega = sp.omega_age(name)
                if p.omega_age(code) != omega or type(p.omega_age(code)) is not int:
                    found.append(f"{case}: omega_age({name}) is {p.omega_age(code)!r}, S "
                                 f"{omega!r}")
                for cell in TABLE_CELLS:
                    for age in range(0, omega + 1):
                        if cell == "mort_rate_law" and age >= omega:
                            continue
                        want, got = sp.cells[cell](name, age), p.cells[cell](code, age)
                        if got != want or type(got) is not type(want):
                            found.append(f"{case}: {cell}({name}, {age}) is {got!r}, S "
                                         f"{want!r}")
            for cell in MONTH_CELLS:
                for t in range(sp.proj_len()):
                    want, got = sp.cells[cell](t), p.cells[cell](t)
                    if got != want or type(got) is not type(want):
                        found.append(f"{case}: {cell}({t}) is {got!r}, S {want!r}")
            del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    assert not found, found[:20]


def test_each_reader_refuses_a_key_outside_its_table_at_both_ends(sec_model, tmp_path):
    """Each table is held whole, and its one reader refuses a key outside it, by name, at
    both ends.

    ``Data`` holds the mortality table by row, a table and a sex, from each row's first
    age, 0 as shipped, to its last, 120, the terminal age, padding nothing on the shipped
    table (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`), so nothing
    in it is NaN; the anchor table's terminal age and the law's five parameters by the same
    rows; the paths by month of the valuation clock to ``read_last_mth``, each NaN before
    its first month alone, ``Data.decl_path_first()``, the future points' paths starting
    later (``base-F25``, ``hybrid-F13``); and the lapse steps and the ladders' floors line by
    line.  None holds a value no file gives: the paths' NaN no formula reads, their reader
    refusing a month before a path's first.

    And on the extract labelled otherwise than by position (:func:`_extract`), where a
    label read as ``idx + 1`` would name another point, each reader refuses a key outside
    its table before it reads it, at both ends, naming the point and the key: an attained
    age below the first of each table's row, which would otherwise read the array held from
    its first age at a negative index, the terminal age and past it reading the certain
    death without a rate, as ``Pension_KR_S``'s ``mort_rate_at_age`` does; a table code
    neither table's, ``invalid table``, in each cell of a table; and a month of the
    valuation clock before the path's first, -1, in the 공시이율's reader, the months past
    ``read_last_mth`` reading its last, at which every path is held flat.  The ladder and
    the lapse steps run from year 0 and on from their last, ``Data`` refusing a ladder or a
    lapse table that leaves a year uncovered, so no other end is reached.
    """
    data = sec_model.Data
    tables = _sorted_keys(MORT, "table")
    rows = 2 * len(tables)
    assert data.mort_age_first().tolist() == [0] * rows, data.mort_age_first()
    array = data.mort_rate_array()
    assert array.shape == (rows, OMEGA + 1) and not np.isnan(array).any(), array.shape
    assert data.omega_age_array().tolist() == [OMEGA] * rows
    for name in ("law_a", "law_b", "law_c", "law_setback", "law_improve"):
        held = data.cells[name]()
        assert held.shape == (rows,) and not np.isnan(held).any(), name
    paths = sorted(set(data.decl_paths().index.get_level_values("decl_path_id")))
    held = data.decl_path_array()
    assert held.shape == (len(paths), data.read_last_mth + 1)
    first = data.decl_path_first()
    assert first.tolist() == [int(data.decl_paths().loc[path].index.min()) for path in paths]
    before = np.arange(held.shape[1])[None, :] < first[:, None]
    assert (np.isnan(held) == before).all() and first.max() > 0, first
    for name, file in (("lapse_step", LAPSE), ("ladder_line", LADDERS)):
        lines = pd.read_csv(model_path(SEC).parent / file)
        if name == "lapse_step":
            lines = lines[lines["segment"] == "premium_paying"]
        assert data.cells[f"{name}_count"]() == len(lines), name
    extract = _extract()
    anchor = extract.index[extract["policy_id"] == "KR-PEN-0001-M84"][0]
    model = mx.read_model(_sec_inputs(tmp_path / "extract", extract), name=_name("ends"))
    try:
        p = _point(model, anchor)
        position = list(extract.index).index(anchor)
        assert p.point_id() == anchor != point_keys(model)[position] + 1
        assert p.duration_mth_init() == 84 and p.sex() == "M"
        for name in ("annuitant_issue", "annuitant_revised"):
            code = _code(p, name)
            _refused_exactly(lambda: p.mort_rate_at_age(code, -1),
                             f"point_id {anchor}: mort_table.csv gives no rate for {name} "
                             f"M at age -1, below its first age, 0")
            assert p.mort_rate_at_age(code, 0) > 0.0
            assert p.mort_rate_at_age(code, OMEGA - 1) < 1.0
            assert p.mort_rate_at_age(code, OMEGA) == 1.0 == p.mort_rate_at_age(code,
                                                                               OMEGA + 1)
        for cell, args in (("mort_row", (2,)), ("omega_age", (2,)), ("mort_row", (-1,)),
                           ("mort_rate_at_age", (2, 60)), ("mort_rate_law", (2, 60)),
                           ("mort_anchor", (2, "law_a")),
                           ("annuity_due_factor_on", (2,))):
            _refused_exactly(lambda: p.cells[cell](*args), "invalid table")
        _refused_exactly(lambda: p.decl_rate(-1),
                         f"point_id {anchor}: decl_path_id {p.decl_path_id()} holds no "
                         f"gongsi iyul at or before month -1")
        last = model.Data.read_last_mth
        assert p.decl_rate(last + 1) == p.decl_rate(last) == p.decl_rate(10 * last)
        del p
    finally:
        _release_all(model)
        model.close()


# The mortality table moved whole by MOVED_AGES, every age that far past any a frame reads
# and no gap in it, so that every frame refuses it by name before a rate of it is read: its
# array, asked directly, is held from the table's first age (KRLIB-SEC-PLAN.md §4,
# *Decided at M2*, after JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
MOVED_AGES = 2 ** 40


def _moved_mortality(table):
    """*mort_table.csv* with every age moved by :data:`MOVED_AGES`."""
    return table.assign(age=table["age"] + MOVED_AGES)


# The refusal of the first point's frame on the table moved: the anchor's twin, issued at
# 40, male, on the issue table, its first rate read below the moved table's first age.
MOVED_REFUSAL = (f"point_id {{}}: mort_table.csv gives no rate for annuitant_issue M at age "
                 f"40, below its first age, {MOVED_AGES}")


def test_the_mortality_array_is_held_from_the_table_s_first_age(sec_model, tmp_path):
    """``Data.mort_rate_array()`` holds the table's ages alone, from each row's first, and
    pads nothing below it (KRLIB-SEC-PLAN.md §4, *Decided at M2*).

    Asked directly on the table moved whole by ``2**40`` (:data:`MOVED_AGES`), it is the
    shipped table's array, every rate in its place, where an array padded from age 0 asked
    for 16 TiB and raised an unnamed ``MemoryError``; ``Data.mort_age_first()`` is the
    shipped first ages moved; and the first point's frame is refused by name, by the
    mortality reader, at the anchor's issue age below the table's first, its whole message
    held: the anchor table's check holds a table's ages from its first to the terminal age
    less one, which on a table moved past the terminal age is no age.  The compiled
    model's array and the first point's frame are held alike
    (:func:`test_the_compiled_mortality_array_is_held_from_the_table_s_first_age`).
    """
    shipped = sec_model.Data
    model = mx.read_model(temp_inputs(tmp_path, model_path(SEC),
                                      edits={MORT: _moved_mortality}),
                          name=_name("moved_mortality"))
    try:
        data = model.Data
        assert (data.mort_age_first() == shipped.mort_age_first() + MOVED_AGES).all()
        np.testing.assert_array_equal(data.mort_rate_array(), shipped.mort_rate_array())
        p = projection(model, point_keys(model)[0])
        _refused_exactly(p.result_cf, MOVED_REFUSAL.format(p.point_id()))
        del p
    finally:
        _release_all(model)
        model.close()


# Data's readers and checks, each a DataFrame or a path, which only the label accessors,
# the reports, the engine cells and Data's own cells read.  Every other Data cell is a
# vector, an int or a float in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "mort_table", "mort_rates",
           "mort_anchor_table", "mort_anchors", "lapse_table", "lapse_rates",
           "decl_rate_table", "decl_paths", "guar_rate_table", "guar_ladders",
           "pricing_table", "pricing_values", "expense_table", "expense_values",
           "tax_table", "tax_values")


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


# The codes of the Projection docstring's *Codes* table, in its order, each with the cell
# it is a code of.
CODE_CELLS = {**dict.fromkeys(TIMINGS + INSTANTS, None), **dict.fromkeys(KINDS, "claims"),
              "ALL": "claims", "ANNUITANT_ISSUE": "mort_row",
              "ANNUITANT_REVISED": "mort_row", "ISSUE": "vintage_code",
              "COMMENCEMENT": "vintage_code", "RATCHET": "vintage_code"}


def test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code(sec_model):
    """The ``Data`` docstring's table of its vectors states each vector's shape and source,
    and the ``Projection`` docstring's *Codes* table each code's value, as the model holds
    them.

    The dtype column is held by the dtype test.  The Shape column must name, for every
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points,
    ``[row]`` the mortality table's tables by the two sexes, ``[row, age]`` those by the
    widest row's ages, ``[basis]`` the lapse table's bases, ``[step]`` its premium-paying
    steps, ``[path]`` and ``[path, month]`` the paths and those by the months to
    ``read_last_mth``, ``[line]`` the ladders' lines, and ``scalar`` an int or a float, and
    the vector must have that shape.  The From column must name only files ``Data`` reads
    and only columns or values of the table the vector reads; and where it names one column
    alone, as read, or ``0.0 where blank``, the vector must be that column, element by
    element, and where it names an item of the pricing, expense or tax table alone, the
    item's value.  And the *Codes* table must list exactly the timings, the instants, the
    kinds, the total, the tables and the vintages, each with the value the model's
    Reference of that name holds and the cell it is a code of.  A table the docutils build
    renders without a fault can still say what the model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    tables = {MORT: data.mort_table(), ANCHOR: data.mort_anchor_table(),
              LAPSE: data.lapse_table(), PATHS: data.decl_rate_table(),
              LADDERS: data.guar_rate_table(), PRICING: data.pricing_table(),
              EXPENSE: data.expense_table(), TAX: data.tax_table()}
    items = {PRICING: data.pricing_values(), EXPENSE: data.expense_values(),
             TAX: data.tax_values()}
    n = len(table)
    mort_rows = 2 * len(set(tables[MORT]["table"]))
    paths = len(set(tables[PATHS]["decl_path_id"]))
    shapes = {"[point]": (n,), "[row]": (mort_rows,),
              "[row, age]": (mort_rows, data.mort_rate_array().shape[1]),
              "[basis]": (len(set(tables[LAPSE]["basis"])),),
              "[step]": (data.lapse_step_count(),), "[path]": (paths,),
              "[path, month]": (paths, data.read_last_mth + 1),
              "[line]": (data.ladder_line_count(),), "scalar": ()}
    files = {data.model_point_file, data.mort_table_file, data.mort_anchor_file,
             data.lapse_table_file, data.decl_rate_file, data.guar_rate_file,
             data.pricing_table_file, data.expense_table_file, data.tax_table_file}
    found = []
    for name, (dtype, shape, came) in rows.items():
        value = data.cells[name]()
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
        sources = set(named) or {TABLE}
        if shape == "[point]":
            sources.add(TABLE)
        if shape in ("[step]",):
            sources.add(LAPSE)
        if shape in ("[line]",):
            sources.add(LADDERS)
        known = set()
        for source_file in sources:
            frame = table if source_file == TABLE else tables[source_file]
            known |= set(frame.columns) | {
                v for c in frame.columns if not pd.api.types.is_numeric_dtype(frame[c])
                for v in frame[c].dropna().unique() if isinstance(v, str)}
            if source_file in items:
                known |= set(items[source_file].index)
        known |= {"read_last_mth"}
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"``(\w+)``(, 0\.0 where blank)?", came)
        if alone and shape == "[point]":
            cells = pd.to_numeric(table[alone.group(1)], errors="coerce")
            if not np.array_equal(value, cells.fillna(0.0).to_numpy(dtype=dtype)):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
        item = re.fullmatch(r"\*(\w+_table\.csv)\*'s ``(\w+)``", came)
        if item and item.group(1) in items and shape == "scalar":
            if value != items[item.group(1)].at[item.group(2), "value"]:
                found.append(f"{name}: From {came!r}, and the value is not that item's")
    proj_source = (model_path(SEC) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    codes = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = _references("Projection")
    assert [c[0] for c in codes] == list(CODE_CELLS), [c[0] for c in codes]
    for code, value, meaning in codes:
        cell = CODE_CELLS[code] or ("pols_if_at" if code in TIMINGS else "av_pp_at")
        if int(value) != refs[code] or not meaning.startswith(f":func:`{cell}`"):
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
    or a ``bool``.
    """
    space = sec_model.Projection
    reporting = reporting_cells(SEC, space)
    names = sorted(name for name, cell in space.cells.items()
                   if not cell.parameters and name not in reporting)
    assert {"point_id", "sex_code", "is_life_form", "vintage_code", "lapse_basis_code",
            "path_code", "ladder_code", "mort_table_struck_code", "issue_age",
            "premium_term_y", "defer_gap_y", "annuity_start_age", "prem_pp",
            "addl_prem_pp", "payout_term_y", "guar_term_y", "min_fund_on",
            "surr_chg_rate", "holiday_years", "loan_on", "par", "div_rate",
            "policy_count", "duration_mth_init", "lives_if_init", "cum_prem_pp_init",
            "av_pp_init", "loan_pp_init", "div_acc_pp_init", "annuity_amount_pp_init",
            "annuity_fund_net_pp_init", "surv_to_payout_init", "mort_table_name",
            "proj_len"} <= set(names), sorted(names)
    found = []
    for key in point_keys(sec_model):
        proj = projection(sec_model, key)
        for name in names:
            value = proj.cells[name]()
            if type(value) not in (int, float, bool):
                found.append(f"{key}: {name} {type(value).__name__}")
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
# model's source; every other cell with a parameter takes t alone, but the engine cells,
# of an item's name, which no size names.
SIZED_CELLS = {
    "m": {"acq_charge_rate_pm", "maint_charge_rate_pm"},
    "table": {"omega_age", "mort_row", "annuity_due_factor_on"},
    ("t", "timing"): {"pols_if_at", "av_pp_at"},
    ("t", "kind"): {"claims"},
    ("table", "x"): {"mort_rate_at_age", "mort_rate_law"},
}
ENGINE_KEYS = {"item": {"pricing_basis", "expense_basis", "tax_basis"},
               ("table", "item"): {"mort_anchor"}}


def test_the_spec_sizes_each_cache_as_its_comment_derives():
    """``spec_sec.py`` gives each cache the size its comment derives from the contract.

    The spec check, C3, holds the compiled caches to the spec, and C4 at the contract's
    extremes holds the spec to the largest argument a projection reads; neither sees a
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References, and holds each size to the comment's
    derivation from them: ``t`` to ``12 * (omega_age_max - issue_age_min + 1) +
    future_horizon_mth + 2``, and ``Data``'s ``read_last_mth``, the paths' last month, to
    the cache's last element, one less; ``m`` to ``12 * (omega_age_max - issue_age_min +
    1)``; ``table`` to the two table codes; and ``(table, x)`` to the two by
    ``omega_age_max - issue_age_min + 1``; and the 확정기간연금형's frame, which a 납입유예
    lengthens, to at most ``annuity_start_age_max + holiday_max_years_max - issue_age_min +
    20`` years from issue, the longest certain period on ``Data``'s menu 20, inside the
    life form's, ``Data.holiday_max_years_max`` bounding the pricing table's longest
    납입유예 (M20's review, finding 1).  The caches of ``t`` and a code share one inner
    width, 7, since gcc refuses two widths of one outer size and MSVC, which builds the
    Windows leg, accepts them (UKLIB-SEC-PLAN.md §6.3, *Record -- M8*); and the codes are
    dense from 0, ints, the timings and the instants one numbering of 7, the kinds and the
    total of 4, the tables of 2 and the vintages of 3, as the caches and the cells index
    them.  A change to a bound or a size is derived again in the comment and here.  And
    each cell takes the parameters the comment sizes it by, read from the model's source
    (:data:`SIZED_CELLS`), and ``t`` every other cell with a parameter but the engine
    cells, so that a cell renamed off its cache is held here as well as by C3 on a build.
    The return types the spec gives are the four labels' that return their column as
    read, ``object``.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (omega_age_max - issue_age_min + 1) + future_horizon_mth + 2",
                    "which is 12 * (omega_age_max - issue_age_min + 1).",
                    "which is omega_age_max - issue_age_min + 1.",
                    "ANNUITANT_REVISED = 1, the codes, 2.",
                    "annuity_start_age_max + holiday_max_years_max - issue_age_min + 20 "
                    "years from issue",
                    "80 + 3 - 0 + 20 = 103 years, 1,236 months"):
        assert formula in comment, formula
    spec = ast.literal_eval(source)["spaces"]["Projection"]
    sizes = spec["cells_param_size"]
    assert spec["cells"] == {name: {"return_type": "object"} for name in (
        "decl_path_id", "guar_ladder", "mort_table_issue", "mort_table_struck")}, (
        spec["cells"])
    proj, data = _references("Projection"), _references("Data")
    for names in ((*TIMINGS, *INSTANTS), (*KINDS, "ALL"),
                  ("ANNUITANT_ISSUE", "ANNUITANT_REVISED"),
                  ("ISSUE", "COMMENCEMENT", "RATCHET")):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    youngest, oldest = proj["issue_age_min"], proj["omega_age_max"]
    assert all(type(proj[n]) is int for n in ("issue_age_min", "omega_age_max",
                                              "annuity_start_age_min",
                                              "annuity_start_age_max"))
    months = 12 * (oldest - youngest + 1)
    assert type(data["holiday_max_years_max"]) is int, data["holiday_max_years_max"]
    certain = proj["annuity_start_age_max"] + data["holiday_max_years_max"] - youngest + 20
    assert ((proj["annuity_start_age_max"], data["holiday_max_years_max"], youngest, certain)
            == (80, 3, 0, 103)), certain
    assert 12 * certain <= months, (certain, months)
    t = months + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS) + len(INSTANTS), len(KINDS) + 1)
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     "m": months, "table": 2,
                     ("table", "x"): (2, oldest - youngest + 1)}, sizes
    assert data["read_last_mth"] == t - 1, (data["read_last_mth"], t)
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).update(size[1:])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width) == (1574, 7)
    source = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    taking = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and node.args.args:
            params = tuple(a.arg for a in node.args.args)
            key = params[0] if len(params) == 1 else params
            taking.setdefault(key, set()).add(node.name)
    assert {key: names for key, names in taking.items()
            if key != "t" and key not in ENGINE_KEYS} == SIZED_CELLS, taking
    assert {key: taking[key] for key in ENGINE_KEYS} == ENGINE_KEYS, taking
    assert set(taking) - set(ENGINE_KEYS) == set(sizes), (set(taking), set(sizes))
    for key in ("m", "table"):
        assert all(name in comment for name in SIZED_CELLS[key]), SIZED_CELLS[key]


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: the deepest call the contract allows,
    at the closing time of the longest frame, from issue age 0 to the terminal age, 1,452
    months, needs the limit the comment states in the export, every cell the last month
    and the closing time read bisected, and the reports and checks the sample runs in
    ascending ``t`` less, from a script's top level (measured at M20).  The limit is four
    times the first, rounded up to the thousand.  No build can tell a lower limit above the
    reports' need: a limit of 1,000 builds the same model.  So this holds the limit, read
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


# What the C step's Data cannot hold, or a cell cannot take, as (case, the table's edit, the
# call, its arguments, the message): a point_id that is not a whole number below 2**53,
# which Data.point_id refuses when a refusal first names a point, here a point past its
# frame; a timing, an instant and a kind no cell takes, inside the caches' width, each
# refused by the cell, as Pension_KR_S's are, ValueError and its message: an instant, 4,
# which the count refuses, a timing, 0, which the fund refuses, and a code past the total,
# 4, which the claims refuse.  The point moved past its frame is the anchor in its terminal
# year, valued at 965, moved to policy month 972, the end of its frame.
NOT_HELD_POINT = _label(_committed(), "derived", 1, 965)


def _past_its_frame(table):
    """The committed table with :data:`NOT_HELD_POINT` moved to the end of its frame."""
    return _set("duration_mth", [NOT_HELD_POINT], 972)(table)


NOT_HELD = [
    ("a label with a fraction",
     lambda t: _past_its_frame(t).rename(index={NOT_HELD_POINT: NOT_HELD_POINT + 0.5}),
     "result_cf", (), f"{TABLE}: point_id must be a whole number; "
                      f"[{NOT_HELD_POINT + 0.5}] is not"),
    ("a label of 2**53", lambda t: _past_its_frame(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"{TABLE}: point_id must be below 2**53 in size; [{2 ** 53}] is not"),
    ("an instant the count does not take", None, "pols_if_at", (0, 4), "invalid timing"),
    ("a timing the fund does not take", None, "av_pp_at", (0, 0), "invalid timing"),
    ("a code past the claims' total", None, "claims", (0, 4), "invalid kind"),
]


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole
    number, or is ``2**53`` or more in size, naming every such label, when a refusal first
    names a point: here the anchor in its terminal year moved past its frame, a refusal of
    ``proj_len()``'s, which meets the label's own first.  A projection that names no point
    reads no label, and runs.  And a timing, an instant or a kind no cell takes is refused
    by the cell, as ``Pension_KR_S``'s are (:data:`NOT_HELD`), on point 1: an instant the
    count does not take, a timing the fund does not take, and the code 4, past the total,
    each inside the caches' width of 7; compiled, a code past a cache raises
    ``IndexError`` instead, which the compiled refusal test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        keys = point_keys(model)
        position = list(_committed().index).index(NOT_HELD_POINT)
        p = projection(model, keys[position] if edit is not None else keys[0])
        _refused_exactly(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[0]).result_cf()) == 972
        del p
    finally:
        _release_all(model)
        model.close()


def _expense_item(item, value):
    """An edit of the expense table writing ``value`` as ``item``."""
    return lambda t: t.assign(value=t["value"].where(t["item"] != item, value))


def _s_paths(rate):
    """An edit of ``Pension_KR_S``'s scenario table crediting ``rate`` on every scenario."""
    return lambda t: t.assign(decl_rate=rate)


# A power an input the model accepts pushes past the largest float, as (case, the tables'
# edits, S's and SEC's alike but the paths, the S point, the cell and its arguments, the
# report that meets it): the expense inflation, any rate above -1 being one, 1e300,
# taken to the second valuation year's power; a 공시이율 of 1e30 a year, every rate above
# -1 being one, which the life factor discounts by to the eleventh year's power past it;
# and a 평균공시이율 of 1e300, which the 주6 deduction discounts by to the second year's power
# past it.  Python's float power raises OverflowError past the largest float, where C's pow
# gives an infinity, so each calls Python's own power where its power is infinite from a
# finite base, and raises the platform's message in both engines (USLIB-SEC-PLAN.md,
# *Record -- M22*).  No other power of the model can pass the largest float at an accepted
# input: the certain factor's (1 + i) ** (-k) is taken at a rate above 0 alone, below 1;
# its (1 - d) ** (1 / f) has d from 0 to 1; the law's c ** y is held by Data at every age a
# projection reads (mort_anchors' rule 6); and the monthly rates take a twelfth root of
# 1 + r, r above -1, or of 1 - q, q from 0 to 1.
OVERFLOWS = [
    ("the expense inflation past the largest float",
     {EXPENSE: _expense_item("inflation_rate", 1e300)}, 1, "inflation_factor", (24,),
     "result_cf"),
    ("the life factor's discount past the largest float",
     {PATHS: _all_paths(1e30), "decl_rate_table.csv": _s_paths(1e30)}, 1,
     "annuity_due_factor", (), "result_cf"),
    ("the deduction's discount past the largest float",
     {PRICING: _pricing_item("avg_decl_rate", 1e300)}, 1, "surr_chg_cap_pp", (),
     "result_cf"),
]


@pytest.mark.parametrize("case, edits, s_point, cell, args, report", OVERFLOWS,
                         ids=[c[0] for c in OVERFLOWS])
def test_a_power_past_the_largest_float_raises_python_s_overflow(tmp_path, case, edits,
                                                                 s_point, cell, args,
                                                                 report):
    """Each power an accepted input pushes past the largest float raises what
    ``Pension_KR_S`` raises: Python's ``OverflowError``, on the twin of the S point,
    through the same call, and its report does what S's does (:data:`OVERFLOWS`), S and
    this model each read on the same tables, each on its own paths.  The compiled refusal
    test holds the compiled model, whose C power gives an infinity there, to the same.
    """
    s_edits = {f: e for f, e in edits.items() if f != PATHS}
    sec_edits = {f: e for f, e in edits.items() if f != "decl_rate_table.csv"}
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=s_edits),
                      name=_name("overflow_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _committed(), sec_edits),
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


def _infinite_rate(*args):
    """A rate of infinity: the formula a test puts in place of a rate's, read in the
    Space's namespace, S's and this model's alike."""
    return float("inf")


def _nan_rate(*args):
    """A rate of NaN, in place of a rate's."""
    return float("nan")


def _infinite_inflation(item):
    """``Pension_KR_S``'s ``expense_basis`` with ``inflation_rate`` at infinity and the
    table's value for every other item, read in S's namespace."""
    if item == "inflation_rate":
        return float("inf")
    return float(data.expense_table().loc[item, "value"])           # noqa: F821


def _nan_inflation(item):
    """The same with ``inflation_rate`` at NaN."""
    if item == "inflation_rate":
        return float("nan")
    return float(data.expense_table().loc[item, "value"])           # noqa: F821


# The powers of M22's form, from a base that is not finite, which no accepted input gives,
# Data refusing a rate that is not finite: so each rate is replaced, as (case, the S
# point, the cell asked, its arguments, the replaced cell in S, its formula, the replaced
# cell in SEC, its space, its formula): an infinite rate, whose powers are infinite past
# the first; a rate of NaN, whose powers are NaN past the first.  Python's power of a base
# that is not finite raises nothing, so each cell must return what Python's arithmetic
# gives, and not raise: M22's finite-base half (JPLIB-SEC-PLAN.md §4, *Decided at the
# reviews of M10, M4 and Term's pool*), without which it would raise the float Python's
# power returns, which is no exception, a TypeError.  The deduction at a NaN rate is left
# out: its floor keeps the NaN where S's max(0, v) drops it (§4, *Settled by Immediate's E
# step*).
INFINITE_BASES = [
    ("the inflation from a base of infinity", 1, "inflation_factor", (24,),
     "expense_basis", _infinite_inflation, "Data", "inflation_rate", _infinite_rate),
    ("the inflation from a base of NaN", 1, "inflation_factor", (24,),
     "expense_basis", _nan_inflation, "Data", "inflation_rate", _nan_rate),
    ("the life factor from a base of infinity", 1, "annuity_due_factor", (),
     "credit_rate", _infinite_rate, "Projection", "credit_rate", _infinite_rate),
    ("the life factor from a base of NaN", 1, "annuity_due_factor", (),
     "credit_rate", _nan_rate, "Projection", "credit_rate", _nan_rate),
    ("the deduction from a base of infinity", 1, "surr_chg_cap_pp", (),
     "avg_decl_rate", _infinite_rate, "Projection", "avg_decl_rate", _infinite_rate),
]


@pytest.mark.parametrize("case, s_point, cell, args, s_cell, s_formula, space, sec_cell, "
                         "sec_formula", INFINITE_BASES, ids=[c[0] for c in INFINITE_BASES])
def test_a_power_from_a_base_not_finite_returns_what_s_returns(
        case, s_point, cell, args, s_cell, s_formula, space, sec_cell, sec_formula):
    """Each power written in M22's form returns ``Pension_KR_S``'s value from a base that
    is not finite, and raises nothing (:data:`INFINITE_BASES`).

    No accepted input gives such a base, so the rate is replaced, in both models, each read
    afresh, and the cell on the twin is S's on its S point, by ``repr``, where without
    M22's finite-base half the cell would raise.
    """
    s = mx.read_model(model_path(TWIN), name=_name("infinite_s"))
    sec = mx.read_model(model_path(SEC), name=_name("infinite"))
    try:
        s.Projection.cells[s_cell].formula = s_formula
        target = sec.Data if space == "Data" else sec.Projection
        target.cells[sec_cell].formula = sec_formula
        values = []
        for proj in (_point(s, s_point), _row(sec, "twin", s_point, 0)):
            try:
                values.append(("ok", repr(proj.cells[cell](*args))))
            except Exception as err:            # the outcome compared
                values.append(("raised", _raised(err)))
        assert values[0] == values[1] and values[0][0] == "ok", values
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# Tables on which every vector's element differs from every other the reader could take in
# its place, each reachable value distinct (Term's C step's review, finding 5: an array is
# held on inputs that move it): the shipped anchor table gives every table and sex the
# same law_a, law_b and law_c, every table the same setback by sex and every sex the same
# improvement by table; and the lapse table gives both bases an in-payment rate of 0.  So
# each row's five parameters of the law here are its own, and each basis's in-payment rate.
# The terminal age stays 120 on every row, the frame bounding it: NOT_ISSUED's terminal
# ages above omega_age_max, on one table and sex alone, hold the row it is read at.  The
# mortality rates, the lapse steps, the paid-up rates, the ladder's floors and the paths
# differ already.
LAW_APART = {("annuitant_issue", "M"): (5.6e-4, 2.3e-6, 1.109, 0.0, 1.0),
             ("annuitant_issue", "F"): (5.5e-4, 2.4e-6, 1.108, 4.0, 0.99),
             ("annuitant_revised", "M"): (5.4e-4, 2.2e-6, 1.107, 1.0, 0.85),
             ("annuitant_revised", "F"): (5.3e-4, 2.1e-6, 1.106, 3.0, 0.84)}
LAW_ITEMS = ("law_a", "law_b", "law_c", "age_setback", "improve_factor")
IN_PAYMENT_APART = {"pension": 0.001, "savings": 0.002}


def _laws_apart(table):
    """*mort_anchor_table.csv* with each table and sex's law of :data:`LAW_APART`."""
    table = table.copy()
    for (vintage, sex), values in LAW_APART.items():
        for item, value in zip(LAW_ITEMS, values):
            at = ((table["table"] == vintage) & (table["sex"] == sex)
                  & (table["item"] == item))
            table.loc[at, "value"] = value
    return table


def _in_payment_apart(table):
    """*lapse_table.csv* with each basis's in-payment rate of :data:`IN_PAYMENT_APART`."""
    table = table.copy()
    for basis, rate in IN_PAYMENT_APART.items():
        at = (table["basis"] == basis) & (table["segment"] == "in_payment")
        table.loc[at, "lapse_rate"] = rate
    return table


APART_EDITS = {ANCHOR: _laws_apart, LAPSE: _in_payment_apart}

# The twins that between them read each table and sex, each lapse basis, each form and
# each vintage: the anchor, male on the issue table; its female twin, point 2; point 5,
# the certain form on the savings basis; point 7, the commencement vintage, male on the
# revised table; and variant 14, the female ratchet, on whichever table it strikes, and
# reading the revised one to decide.
APART_TWINS = (1, 2, 5, 7, 14)


def test_each_table_vector_is_s_reading_on_tables_that_move_it(tmp_path):
    """Each mortality, law, lapse and ladder vector is the file's, element by element, on
    tables whose values differ wherever a reader could take one for another, and the twins
    are ``Pension_KR_S``'s there.

    On the tables of :data:`APART_EDITS`: each row of the mortality arrays, ``2 table +
    sex``, the tables in their sorted order, holds its table and sex's rates from its
    first age and the law's five parameters; each premium-paying lapse step holds its
    basis's number, its start and its rate, the bases in their sorted order, and each
    basis its paid-up and in-payment rates; and each ladder line its ladder's number, its
    start and its floor.  And on S's points, the twins of five that read each table and
    sex, each basis, each form and each vintage between them (:data:`APART_TWINS`) are S's
    points in every cell T1 compares, to 1e-9 relative, its residuals at their floors
    (:func:`_compare`), the law's rate at every age the check reads among them.  So a
    vector filled in another table's, sex's or basis's order, which the shipped tables
    cannot tell, fails here.
    """
    table = _s_table_with_variants().loc[list(APART_TWINS)]
    s, sec = _variant_twins(tmp_path, table, APART_EDITS)
    try:
        data = sec.Data
        tables = _sorted_keys(MORT, "table")
        rates = data.mort_rates()
        for (vintage, sex), values in LAW_APART.items():
            row = 2 * tables.index(vintage) + ("M", "F").index(sex)
            held = [data.cells[name]()[row] for name in ("law_a", "law_b", "law_c",
                                                         "law_setback", "law_improve")]
            assert held == list(values), (vintage, sex, held)
            first = data.mort_age_first()[row]
            ages = rates.loc[(vintage, sex)]["mort_rate"]
            assert first == ages.index.min()
            assert data.mort_rate_array()[row, :len(ages)].tolist() == ages.tolist()
        lapse = data.lapse_table()
        bases = sorted(set(lapse["basis"]))
        steps = lapse[lapse["segment"] == "premium_paying"].sort_values(["basis",
                                                                         "from_year"])
        assert [(bases[b], f, r) for b, f, r in zip(
            data.lapse_step_basis().tolist(), data.lapse_step_from().tolist(),
            data.lapse_step_rate().tolist())] == list(zip(
            steps["basis"], steps["from_year"], steps["lapse_rate"]))
        for name, segment in (("lapse_paid_up", "paid_up"),
                              ("lapse_in_payment", "in_payment")):
            want = [float(lapse[(lapse["basis"] == b) & (lapse["segment"] == segment)
                                ]["lapse_rate"].iloc[0]) for b in bases]
            assert data.cells[name]().tolist() == want, name
        assert data.lapse_in_payment().tolist() == [IN_PAYMENT_APART[b] for b in bases]
        lines = data.guar_rate_table().sort_values(["guar_ladder", "from_year"])
        ladders = sorted(set(lines["guar_ladder"]))
        assert [(ladders[c], f, r) for c, f, r in zip(
            data.ladder_line_ladder().tolist(), data.ladder_line_from().tolist(),
            data.ladder_line_rate().tolist())] == list(zip(
            lines["guar_ladder"], lines["from_year"], lines["min_guar_rate"]))
        found, seen = [], set()
        for key, label in zip(point_keys(sec), data.model_point_table().index):
            sp, p = _point(s, label), projection(sec, key)
            sweep(sp)
            seen.add((p.sex(), _table_key(p), p.lapse_basis(), p.payout_form(),
                      p.mort_vintage()))
            found += [f"twin {label}: {line}" for line in _compare(sp, p, 0, FUTURE_EXEMPT)]
            del sp, p
            _release(sec, key)
        assert not found, found[:10]
        assert {x[0] for x in seen} == {"M", "F"} and {x[2] for x in seen} == set(bases)
        assert {(x[0], x[1]) for x in seen} >= {("M", "annuitant_issue"),
                                               ("F", "annuitant_issue"),
                                               ("M", "annuitant_revised")}, seen
        assert {x[3] for x in seen} == {"life_guar", "certain"}
        assert {x[4] for x in seen} == {"issue", "commencement", "ratchet"}
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# Data.read_last_mth set where Data.decl_path_last refuses it, as (the value, the refusal's
# kind): below 0, in both of its forms, as an int and as a float, which the compiled model
# holds as set; and not finite or not whole, which modelx refuses by name and the compiled
# model's int cannot hold as set, raising as NaN or an infinity is set and truncating a
# fraction, as UNHELD holds (the Close, M20's review, Decided 5).
READ_LAST = [(-1, "negative"), (-1.0, "negative"),
             *[(value, "not finite") for value in (math.nan, math.inf, -math.inf)],
             *[(value, "not whole") for value in (2.5, -0.5)]]

# Data.decl_path_last's three refusals of read_last_mth, by kind, each message as it prints
# the value; the modelx test refuses each value of READ_LAST by its whole message.
READ_LAST_REFUSALS = {
    "negative": "read_last_mth must be 0 months or more, not {:.0f}",
    "not finite": "read_last_mth must be a finite number of months, not {}",
    "not whole": "read_last_mth must be a whole number of months, not {}"}

# READ_LAST's shape, held where it is defined (the Close's review, finding 3): each kind of
# decl_path_last's three refusals; the negative one as an int and as a float, the bound
# written as a float, as HORIZONS and HOLIDAY_BOUNDS write theirs, so that both forms are
# refused compiled; NaN and both infinities; and a fraction above 0 and one between -1 and
# 0, each held compiled as UNHELD records it as set.  A fraction below -1 is no case here:
# modelx refuses -1.5 as not whole and the compiled model, truncating it to -1, as below 0,
# and UNHELD records each value as set, not what the model then does with it.
assert {kind for _, kind in READ_LAST} == set(READ_LAST_REFUSALS), READ_LAST
assert {type(value) for value, kind in READ_LAST if kind == "negative"} == {int, float}
assert all(value < 0 and value % 1 == 0 for value, kind in READ_LAST if kind == "negative")
assert sorted(repr(value) for value, kind in READ_LAST
              if kind == "not finite") == ["-inf", "inf", "nan"], READ_LAST
assert any(value > 0 for value, kind in READ_LAST if kind == "not whole"), READ_LAST
assert any(-1 < value < 0 for value, kind in READ_LAST if kind == "not whole"), READ_LAST
assert all(math.isfinite(value) and value % 1 for value, kind in READ_LAST
           if kind == "not whole"), READ_LAST


def test_read_last_takes_each_refusal_of_decl_path_last():
    """:data:`READ_LAST`'s kinds are ``Data.decl_path_last``'s three refusals, read from
    the model's code (the Close's review, finding 3).

    ``decl_path_last`` refuses a ``read_last_mth`` that is not finite, not whole or below 0,
    in three ``if`` statements that raise.  The fixed text of each message is
    :data:`READ_LAST_REFUSALS`' for its kind, before the value it prints, and there are no
    others; so a refusal added, dropped or reworded in the model leaves a kind of
    :data:`READ_LAST` without its refusal here, before the modelx test sets a value.
    """
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    function = next(node for node in ast.parse(source).body
                    if isinstance(node, ast.FunctionDef) and node.name == "decl_path_last")
    texts = []
    for node in ast.walk(function):
        if isinstance(node, ast.Raise):
            message = node.exc.args[0]
            assert isinstance(message, ast.JoinedStr), ast.unparse(node)
            texts.append("".join(part.value for part in message.values
                                 if isinstance(part, ast.Constant)))
    assert sorted(texts) == sorted(template.split("{")[0]
                                   for template in READ_LAST_REFUSALS.values()), texts


# A frame that reads a path past read_last_mth, where the path moves: read_last_mth set at
# 59 on the committed model, below the hybrid path's move at month 60 of the anchor's
# hybrid point issued 13 months on, whose frame reads it.  proj_len() refuses the point by
# name, the path and the months with it; every point whose path is flat past 59 projects.
def test_a_frame_reading_a_path_past_read_last_mth_is_refused(tmp_path):
    """A path is held to ``read_last_mth``, and a frame that reads it past a move there is
    refused by name (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*, FXWholeLife's
    form).

    ``Data`` holds each path by month of the valuation clock to ``read_last_mth``, 1,573 as
    shipped, the last month a frame of the contract reads, each month past it reading the
    last; so a path that moves past it would be read flat, a number no frame of the
    shipped References meets.  Set lower, at 59, below the move at month 60 of the hybrid
    path the committed point issued 13 months on reads (:data:`F13`), ``proj_len()``
    refuses that point, naming the path, the month it moves at and the months its frame
    reads, where ``Pension_KR_S`` would read on; the anchor's twin, on the base path, flat
    from month 0, projects as shipped.  And ``Data.decl_path_last`` refuses a
    ``read_last_mth`` that is not a whole number, 0 or more, each value of
    :data:`READ_LAST` by its whole message.
    """
    model = _read_edited(tmp_path, lambda t: t)
    try:
        shipped = _point(model, T1).result_cf()
        p = _point(model, F13)
        months, path = p.proj_len(), p.decl_path_id()
        model.Data.read_last_mth = 59
        moved = int(model.Data.decl_path_beyond()[p.path_code()])
        assert 59 < moved <= months, (moved, months)
        _refused_exactly(p.result_cf,
                         f"point_id {F13}: decl_rate_table_sec.csv's path {path} moves at "
                         f"month {moved}, past read_last_mth, 59, the last month the paths "
                         f"are held to, and the frame reads it to month {months}")
        assert frame_mismatches(shipped, _point(model, T1).result_cf(), rtol=0,
                                atol=0) == []
        del p
        for value, kind in READ_LAST:
            model.Data.read_last_mth = value
            _refused_exactly(model.Data.decl_path_last,
                             READ_LAST_REFUSALS[kind].format(float(value)))
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (KRLIB-SEC-PLAN.md KR2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M19 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-10 relative, floored at 1e-10 of
    the column's own magnitude (``kr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    Pension_KR_SEC --check`` runs the same comparison from the command line.  Until the
    freeze, the block below is empty, and the test says so.
    """
    if not FINGERPRINT:
        pytest.fail("Pension_KR_SEC's fingerprint is not frozen: run python "
                    "tools/gen_sec_fingerprint.py Pension_KR_SEC in a commit of its own")
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# Pension_KR_SEC's fingerprint, frozen from the model as M19 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Pension_KR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 972, "months": (0, 242, 485, 728, 971),
        "result_cf": {
            "pols_if": (465.293670771203, 1.0, (
                1.0, 0.6471903826027963, 0.5571338302735758, 0.2679996317604627,
                0.00010430402943182478)),
            "premiums": (94113902.7011846, 500000.0, (
                500000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (134873106.95987695, 343630.79713120736, (
                0.0, 0.0, 314008.7325428546, 151048.49161597574, 58.787268518440406)),
            "claims_death": (2399485.4336559204, 21562.8425848832, (
                32.161526254960144, 15376.926155468771, 0.0, 0.0, 0.0)),
            "claims_lapse": (21424943.77621238, 117941.15900688215, (
                1624.3833314573867, 78588.7017173594, 0.0, 0.0, 0.0)),
            "expenses": (1863197.1962389157, 202500.0, (
                202500.0, 2404.2271593271507, 2050.2893253095353, 1465.525071794453,
                0.8475465820509159)),
            "claim_expenses": (750.8769513395894, 4.0828358816997214, (
                2.017040715958096, 3.1798678002280005, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-66447581.541750915, 492470.5725800014, (
                295841.4381015717, -96373.03489995554, -316059.0218681641,
                -152514.0166877702, -59.63481510049132)),
        },
        "result_pols": {
            "pols_if": (465.293670771203, 1.0, (
                1.0, 0.6471903826027963, 0.5571338302735758, 0.2679996317604627,
                0.00010430402943182478)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (672.8737813563957, 1.0, (
                1.0, 0.976533906220737, 0.8824931885585229, 0.42450814636164813,
                0.00016521630981840375)),
            "pols_death": (0.6347203720032336, 0.025899280104667688, (
                6.723469053193654e-05, 0.00010599559334093336, 0.0005169189838615251,
                0.0018721182171613782, 0.00010430402943182478)),
            "pols_lapse": (0.3652796279967655, 0.0033958248663317, (
                0.0033958248663317, 0.0005417243982447409, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.24376818831124, 1.0, (
                6.723469053193654e-05, 0.00016377807240375297, 0.0009278183369473281,
                0.006985525333984999, 1.0)),
            "lapse_rate_mth": (0.4595302388404616, 0.003396053198917559, (
                0.003396053198917559, 0.0008371773591205889, 0.0, 0.0, 0.0)),
            "credit_rate": (20.898, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (102180000000.0, 120000000.0, (
                0.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (25253013267.00811, 160294805.5909678, (
                0.0, 144817785.01315108, 0.0, 0.0, 0.0)),
            "cv_pp": (25253013267.00811, 160294805.5909678, (
                0.0, 144817785.01315108, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    2: {"rows": 972, "months": (0, 242, 485, 728, 971),
        "result_cf": {
            "pols_if": (493.74673502968363, 1.0, (
                1.0, 0.6495748283736913, 0.576174189370432, 0.35377127558534904,
                0.0008754237449644145)),
            "premiums": (94218053.04492073, 500000.0, (
                500000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (140640721.79261097, 322774.72682570847, (
                0.0, 0.0, 303086.05931041384, 186095.01048900041, 460.50090056610446)),
            "claims_death": (1908130.4609093575, 16124.91494841608, (
                29.898086792681266, 11905.480052586325, 0.0, 0.0, 0.0)),
            "claims_lapse": (21475523.56841391, 118366.82522349923, (
                1624.391018218213, 78881.19998852916, 0.0, 0.0, 0.0)),
            "expenses": (2019751.396612, 202500.0, (
                202500.0, 2413.0850617874335, 2120.359105468416, 1934.5574120580604,
                7.113458673960087)),
            "claim_expenses": (620.2382054820021, 3.0512850483914513, (
                1.8750869567574213, 2.46199092606112, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-71826694.41183099, 492477.5443593177, (
                295843.8358080323, -93202.22709382899, -305206.4184158823,
                -188029.56790105847, -467.6143592400646)),
        },
        "result_pols": {
            "pols_if": (493.74673502968363, 1.0, (
                1.0, 0.6495748283736913, 0.576174189370432, 0.35377127558534904,
                0.0008754237449644145)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (718.4691811813394, 1.0, (
                1.0, 0.9801317534777655, 0.9126528850221748, 0.5603693835257257,
                0.001386660529399428)),
            "pols_death": (0.6342774462581053, 0.018649833184488318, (
                6.250289855858071e-05, 8.206636420203733e-05, 0.0003638453200939251,
                0.0016392253780015964, 0.0008754237449644145)),
            "pols_lapse": (0.3657225537418952, 0.0033958409357489677, (
                0.0033958409357489677, 0.0005437406352670414, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (7.16361941859938, 1.0, (
                6.250289855858071e-05, 0.0001263385842821263, 0.0006314849342548001,
                0.004633573981633776, 1.0)),
            "lapse_rate_mth": (0.4595302388404616, 0.003396053198917559, (
                0.003396053198917559, 0.0008371773591205889, 0.0, 0.0, 0.0)),
            "credit_rate": (20.898, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (102180000000.0, 120000000.0, (
                0.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (25253013267.00811, 160294805.5909678, (
                0.0, 144817785.01315108, 0.0, 0.0, 0.0)),
            "cv_pp": (25253013267.00811, 160294805.5909678, (
                0.0, 144817785.01315108, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    3: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (447.0927710861097, 1.0, (
                1.0, 0.656330376357688, 0.6438347215244813, 0.2526319129077773,
                0.00011014520517875213)),
            "premiums": (56343804.38074864, 300000.0, (
                300000.0, 196899.1129073064, 0.0, 0.0, 0.0)),
            "claims_annuity": (77274385.82968299, 191884.89450444994, (
                0.0, 0.0, 191884.89450444994, 75293.00041784553, 32.82706006574421)),
            "claims_death": (1052370.8445903454, 12305.177666735919, (
                22.011328228571234, 10885.228005477707, 0.0, 0.0, 0.0)),
            "claims_lapse": (9935949.694602953, 70256.94249235913, (
                974.620780585261, 67154.28615028787, 0.0, 0.0, 0.0)),
            "expenses": (1696534.8628615297, 202500.0, (
                202500.0, 2343.503493007978, 2232.695509800276, 1276.2818077733195,
                0.8106385037344093)),
            "claim_expenses": (692.097821993305, 4.333366254635843, (
                2.3007689838983048, 4.016365785473733, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-33616128.94881118, 294476.53814713407, (
                96501.06712220225, 116512.07889274739, -194117.59001425022,
                -76569.28222561885, -33.63769856947862)),
        },
        "result_pols": {
            "pols_if": (447.0927710861097, 1.0, (
                1.0, 0.656330376357688, 0.6438347215244813, 0.2526319129077773,
                0.00011014520517875213)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (615.5993643547046, 1.0, (
                1.0, 0.9726118554562924, 0.8590121732545887, 0.38055375804367164,
                0.0001659179605569737)),
            "pols_death": (0.6669046489242582, 0.09187602590740596, (
                7.669229946327683e-05, 0.0001338788595157911, 0.0, 0.001956060583693131,
                0.00011014520517875213)),
            "pols_lapse": (0.33309535107574184, 0.0033957927477886343, (
                0.0033957927477886343, 0.0008259394508661986, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.239530469410203, 1.0, (
                7.669229946327683e-05, 0.00020398089794160246, 0.0011288378741501903,
                0.007742729575131779, 1.0)),
            "lapse_rate_mth": (0.4092995972932263, 0.003396053198917559, (
                0.003396053198917559, 0.0012586770182638762, 0.0, 0.0, 0.0)),
            "credit_rate": (19.607999999999997, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (56988000000.0, 72000000.0, (
                0.0, 68100000.0, 72000000.0, 72000000.0, 72000000.0)),
            "av_pp": (9669188830.632467, 86587174.54010986, (
                0.0, 80871546.00556555, 0.0, 0.0, 0.0)),
            "cv_pp": (9669188830.632467, 86587174.54010986, (
                0.0, 80871546.00556555, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    4: {"rows": 660, "months": (0, 164, 329, 494, 659),
        "result_cf": {
            "pols_if": (430.34952348319587, 1.0, (
                1.0, 0.7236973780272842, 0.603371458191929, 0.5539645551162523,
                0.5539645551162523)),
            "premiums": (18875726.287534744, 100000.0, (
                100000.0, 72369.73780272841, 0.0, 0.0, 0.0)),
            "claims_annuity": (26753681.39411751, 111473.67247548964, (
                0.0, 0.0, 0.0, 111473.67247548964, 111473.67247548964)),
            "claims_death": (472092.55418898514, 2614.406327041196, (
                5.283382763153941, 811.5647544389931, 1737.3169041971084, 0.0, 0.0)),
            "claims_lapse": (6411401.756102117, 23804.893783246127, (
                324.88056809336746, 16806.09880430447, 17066.52523815514, 0.0, 0.0)),
            "expenses": (1767611.6116932794, 202500.0, (
                202500.0, 2340.449316645306, 2574.71645594757, 2079.3987068868514,
                2689.923954585882)),
            "claim_expenses": (620.7317192452147, 2.0031553554452715, (
                1.65676188169539, 1.3195395922570017, 1.5424831200561877, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-16529681.7602864, 114163.59643007553, (
                -102831.82071273822, 52410.30538774739, -21380.101081419874,
                -113553.07118237649, -114163.59643007553)),
        },
        "result_pols": {
            "pols_if": (430.34952348319587, 1.0, (
                1.0, 0.7236973780272842, 0.603371458191929, 0.5539645551162523,
                0.5539645551162523)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (641.6710426187839, 1.0, (
                1.0, 0.9906363585355267, 0.9792303688204764, 0.9595025896290318,
                0.9065977211083015)),
            "pols_death": (0.020691057308173822, 6.677184518150905e-05, (
                5.5225396056513e-05, 4.398465307523339e-05, 5.141610400187293e-05, 0.0,
                0.0)),
            "pols_lapse": (0.4253443875755736, 0.0033958656505346197, (
                0.0033958656505346197, 0.0009108458954287852, 0.0005050858795396934, 0.0,
                0.0)),
            "pols_maturity": (0.5539645551162523, 0.5539645551162523, (
                0.0, 0.0, 0.0, 0.0, 0.5539645551162523)),
            "mort_rate_mth": (0.09861823659274371, 0.0005746661852908952, (
                5.5225396056513e-05, 6.0777687484692144e-05, 8.52146771342932e-05,
                0.00018917332695067568, 0.0005746661852908952)),
            "lapse_rate_mth": (0.5599915219349323, 0.003396053198917559, (
                0.003396053198917559, 0.0012586770182638762, 0.0008371773591205889, 0.0,
                0.0)),
            "credit_rate": (14.189999999999996, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (12948000000.0, 24000000.0, (
                0.0, 16400000.0, 24000000.0, 24000000.0, 24000000.0)),
            "av_pp": (9336046373.182138, 39568543.37715612, (
                0.0, 18321410.268888783, 33730178.731983945, 0.0, 0.0)),
            "cv_pp": (9336046373.182138, 39568543.37715612, (
                0.0, 18321410.268888783, 33730178.731983945, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (250.77054570385394, 1.0, (
                1.0, 0.5895237139474452, 0.4764731158935857, 0.38383446143929506,
                0.3831301997647555)),
            "premiums": (89767933.56276214, 1000000.0, (
                1000000.0, 589523.7139474452, 0.0, 0.0, 0.0)),
            "claims_annuity": (82212879.95945404, 685107.3329954506, (
                0.0, 0.0, 0.0, 0.0, 685107.3329954506)),
            "claims_death": (2079018.2941000452, 11425.168061233937, (
                55.711725429059946, 4984.370558715139, 6673.186237286451, 11412.77881365117,
                0.0)),
            "claims_lapse": (49714508.356984645, 256991.78177218648, (
                6624.132375645827, 256991.78177218648, 126549.13395668654,
                125522.70322335507, 0.0)),
            "expenses": (1015599.8169424146, 202500.0, (
                202500.0, 1761.338523913042, 1735.3283966072709, 1704.075975750342,
                1382.2984924987948)),
            "claim_expenses": (491.1458592010583, 1.7968179295430449, (
                1.7470069308256342, 1.1648218299146171, 1.2678211719413328,
                1.7608838700286336, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-45254564.010578215, 977255.3307856197, (
                790818.4088919943, 325785.05827080057, -134958.9164117522,
                -138641.31889662662, -686489.6314879494)),
        },
        "result_pols": {
            "pols_if": (250.77054570385394, 1.0, (
                1.0, 0.5895237139474452, 0.4764731158935857, 0.38383446143929506,
                0.3831301997647555)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (470.39824234832577, 1.0, (
                1.0, 0.9927088120250149, 0.9836587938016832, 0.9698158653248463,
                0.9427737936149635)),
            "pols_death": (0.016371528640035275, 5.989393098476816e-05, (
                5.823356436085447e-05, 3.8827394330487235e-05, 4.226070573137776e-05,
                5.869612900095445e-05, 0.0)),
            "pols_lapse": (0.6004982715952096, 0.0069239793968179746, (
                0.0069239793968179746, 0.0020019220346922596, 0.0008014246149495956,
                0.0006455655455386418, 0.0)),
            "pols_maturity": (0.3831301997647555, 0.3831301997647555, (
                0.0, 0.0, 0.0, 0.0, 0.3831301997647555)),
            "mort_rate_mth": (0.0592575486674809, 0.00033358715375286785, (
                5.823356436085447e-05, 6.586231123850705e-05, 8.86948378023833e-05,
                0.00015292042507297765, 0.00033358715375286785)),
            "lapse_rate_mth": (0.9270054975689979, 0.006924382628299419, (
                0.006924382628299419, 0.003396053198917559, 0.001682142552739574,
                0.001682142552739574, 0.0)),
            "credit_rate": (10.32, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (50340000000.0, 120000000.0, (
                0.0, 119000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (45681218011.05808, 194438355.78093383, (
                0.0, 127175161.10501198, 157632257.61072057, 194100684.51687375, 0.0)),
            "cv_pp": (45681218011.05808, 194438355.78093383, (
                0.0, 127175161.10501198, 157632257.61072057, 194100684.51687375, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    6: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (207.97221699904242, 1.0, (
                1.0, 0.8517389030159374, 0.8498651173068339, 0.8498651173068339,
                0.8498651173068339)),
            "premiums": (27498247.941906154, 500000.0, (
                500000.0, 425869.45150796865, 0.0, 0.0, 0.0)),
            "claims_annuity": (27324714.55134461, 151803.9697296923, (
                0.0, 0.0, 151803.9697296923, 151803.9697296923, 151803.9697296923)),
            "claims_death": (70138.57333155205, 2331.3809371200937, (
                37.87849442763421, 2331.3809371200937, 0.0, 0.0, 0.0)),
            "claims_lapse": (1881074.0342613508, 53083.53925891443, (
                1623.1663467914586, 53083.53925891443, 0.0, 0.0, 0.0)),
            "expenses": (667454.3711821397, 202500.0, (
                202500.0, 2304.873951368929, 1692.779143374543, 1868.9649562571735,
                2063.4883300570737)),
            "claim_expenses": (140.8079130218208, 2.4229752961436346, (
                2.3773383782732527, 2.36498127237095, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2445274.3961265273, 492456.5443808331, (
                295836.5778204026, 368147.29237929283, -153496.74887306683,
                -153672.93468594947, -153867.45805974936)),
        },
        "result_pols": {
            "pols_if": (207.97221699904242, 1.0, (
                1.0, 0.8517389030159374, 0.8498651173068339, 0.8498651173068339,
                0.8498651173068339)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (236.9020992972042, 1.0, (
                1.0, 0.9949716121895146, 0.9886053034305797, 0.9801381784807286,
                0.9681927948847795)),
            "pols_death": (0.0046935971007273595, 8.076584320478782e-05, (
                7.924461260910842e-05, 7.883270907903166e-05, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.14544128559243846, 0.003395784079997411, (
                0.003395784079997411, 0.0017949530000243778, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.8498651173068339, 0.8498651173068339, (
                0.0, 0.0, 0.0, 0.0, 0.8498651173068339)),
            "mort_rate_mth": (0.032560206047656415, 0.0002386139858809866, (
                7.924461260910842e-05, 9.255501750582429e-05, 0.00011915864562883627,
                0.00016377807240375297, 0.0002386139858809866)),
            "lapse_rate_mth": (0.1573298019371867, 0.003396053198917559, (
                0.003396053198917559, 0.002107593231860272, 0.0, 0.0, 0.0)),
            "credit_rate": (1.9500000000000002, 0.0125, (
                0.0125, 0.0125, 0.01, 0.005, 0.005)),
            "cum_prem_pp": (6285000000.0, 30000000.0, (
                0.0, 29500000.0, 30000000.0, 30000000.0, 30000000.0)),
            "av_pp": (892818811.1276258, 29573776.727409292, (
                0.0, 29065677.49905312, 0.0, 0.0, 0.0)),
            "cv_pp": (892818811.1276258, 29573776.727409292, (
                0.0, 29065677.49905312, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    7: {"rows": 972, "months": (0, 242, 485, 728, 971),
        "result_cf": {
            "pols_if": (478.05161262115604, 1.0, (
                1.0, 0.6495009488444299, 0.5677032469439796, 0.30546333152641514,
                0.00030564885384441824)),
            "premiums": (94243909.12377025, 500000.0, (
                500000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (137610718.5215372, 335168.02987263195, (
                0.0, 0.0, 310457.23576988064, 167047.31220976711, 167.14876793743983)),
            "claims_death": (2045856.926003111, 18420.606983878915, (
                27.335688889126946, 13115.254596263741, 0.0, 0.0, 0.0)),
            "claims_lapse": (21477486.93216161, 118356.40575236673, (
                1624.3997202578103, 78871.21448925804, 0.0, 0.0, 0.0)),
            "expenses": (1930686.8571020723, 202500.0, (
                202500.0, 2412.8106090521283, 2089.1854773587415, 1670.3909924247332,
                2.483620650081769)),
            "claim_expenses": (639.7210312822964, 3.48659669944532, (
                1.7143837344979485, 2.712165966123154, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-68821479.83406505, 492485.43703459913, (
                295846.55020711856, -94401.99186054003, -312546.4212472394,
                -168717.70320219186, -169.6323885875216)),
        },
        "result_pols": {
            "pols_if": (478.05161262115604, 1.0, (
                1.0, 0.6495009488444299, 0.5677032469439796, 0.30546333152641514,
                0.00030564885384441824)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (693.3213948866807, 1.0, (
                1.0, 0.9800202779873413, 0.8992350155879236, 0.48385018962873844,
                0.0004841440547165629)),
            "pols_death": (0.6342135306014042, 0.02219400758707679, (
                5.714612448326495e-05, 9.040553220410514e-05, 0.00044737291406815594,
                0.0018030606775278901, 0.00030564885384441824)),
            "pols_lapse": (0.3657864693985955, 0.003395859127638702, (
                0.003395859127638702, 0.000543671803635196, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (8.195755129285697, 1.0, (
                5.714612448326495e-05, 0.0001391923019742336, 0.0007880400833998324,
                0.005902707433058874, 1.0)),
            "lapse_rate_mth": (0.4595302388404616, 0.003396053198917559, (
                0.003396053198917559, 0.0008371773591205889, 0.0, 0.0, 0.0)),
            "credit_rate": (20.898, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (102180000000.0, 120000000.0, (
                0.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (25253013267.00811, 160294805.5909678, (
                0.0, 144817785.01315108, 0.0, 0.0, 0.0)),
            "cv_pp": (25253013267.00811, 160294805.5909678, (
                0.0, 144817785.01315108, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    8: {"rows": 972, "months": (0, 242, 485, 728, 971),
        "result_cf": {
            "pols_if": (465.293670771203, 1.0, (
                1.0, 0.6471903826027963, 0.5571338302735758, 0.2679996317604627,
                0.00010430402943182478)),
            "premiums": (188227805.4023692, 1000000.0, (
                1000000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (274905341.6211932, 700406.0617141408, (
                0.0, 0.0, 640028.8377534836, 307874.84714360896, 119.82325090091051)),
            "claims_death": (4903704.537317114, 43950.5008873619, (
                65.23631379699917, 31322.041111430586, 0.0, 0.0, 0.0)),
            "claims_lapse": (43871226.1088288, 240231.82918007334, (
                1528.3846872182132, 160081.31411944373, 0.0, 0.0, 0.0)),
            "expenses": (1863197.1962389157, 202500.0, (
                202500.0, 2404.2271593271507, 2050.2893253095353, 1465.525071794453,
                0.8475465820509159)),
            "claim_expenses": (750.8769513395894, 4.0828358816997214, (
                2.017040715958096, 3.1798678002280005, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-137316414.93816012, 989097.3798869638, (
                795904.3619582689, -193810.76225800172, -642079.1270787931,
                -309340.3722154034, -120.67079748296142)),
        },
        "result_pols": {
            "pols_if": (465.293670771203, 1.0, (
                1.0, 0.6471903826027963, 0.5571338302735758, 0.2679996317604627,
                0.00010430402943182478)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (672.8737813563957, 1.0, (
                1.0, 0.976533906220737, 0.8824931885585229, 0.42450814636164813,
                0.00016521630981840375)),
            "pols_death": (0.6347203720032336, 0.025899280104667688, (
                6.723469053193654e-05, 0.00010599559334093336, 0.0005169189838615251,
                0.0018721182171613782, 0.00010430402943182478)),
            "pols_lapse": (0.3652796279967655, 0.0033958248663317, (
                0.0033958248663317, 0.0005417243982447409, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.24376818831124, 1.0, (
                6.723469053193654e-05, 0.00016377807240375297, 0.0009278183369473281,
                0.006985525333984999, 1.0)),
            "lapse_rate_mth": (0.4595302388404616, 0.003396053198917559, (
                0.003396053198917559, 0.0008371773591205889, 0.0, 0.0, 0.0)),
            "credit_rate": (21.708000000000002, 0.035, (
                0.035, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (204360000000.0, 240000000.0, (
                0.0, 240000000.0, 240000000.0, 240000000.0, 240000000.0)),
            "av_pp": (51662480565.61148, 326721162.4641879, (
                0.0, 294983220.5638795, 0.0, 0.0, 0.0)),
            "cv_pp": (51644013465.61148, 326721162.4641879, (
                0.0, 294983220.5638795, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    9: {"rows": 972, "months": (0, 242, 485, 728, 971),
        "result_cf": {
            "pols_if": (458.25074932869364, 1.0, (
                1.0, 0.646644459594532, 0.5405451704771805, 0.26001994272479517,
                0.00010119837695549227)),
            "premiums": (92381987.99019685, 500000.0, (
                500000.0, 323322.229797266, 0.0, 0.0, 0.0)),
            "claims_annuity": (77721488.39991733, 209399.6214537531, (
                0.0, 0.0, 192494.44708588033, 92596.13782494188, 36.037923714755195)),
            "claims_death": (1826569.8248614436, 14103.193784178067, (
                32.161526254960144, 8147.488538048332, 0.0, 0.0, 0.0)),
            "claims_lapse": (16758897.407461554, 78154.4367675071, (
                1624.3833314573867, 62605.31019521181, 0.0, 0.0, 0.0)),
            "expenses": (1854727.5096172385, 202500.0, (
                202500.0, 2402.1991271458132, 1989.2419606484457, 1421.8890627817746,
                0.8223108825703505)),
            "claim_expenses": (855.8285254645773, 4.626009729139812, (
                2.017040715958096, 3.177185493688769, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (31190894.804440673, 31190894.804440673, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-36971445.78462686, 30884180.92634787, (
                295841.4381015717, 250164.05475136638, -194483.68904652877,
                -94018.02688772365, -36.860234597325544)),
        },
        "result_pols": {
            "pols_if": (458.25074932869364, 1.0, (
                1.0, 0.646644459594532, 0.5405451704771805, 0.26001994272479517,
                0.00010119837695549227)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (672.8737813563957, 1.0, (
                1.0, 0.976533906220737, 0.8824931885585229, 0.42450814636164813,
                0.00016521630981840375)),
            "pols_death": (0.616544341063241, 0.029748770004070946, (
                6.723469053193654e-05, 0.00010590618312295897, 0.0005015277211171121,
                0.0018163758972454258, 0.00010119837695549227)),
            "pols_lapse": (0.38345565893675815, 0.0033958248663317, (
                0.0033958248663317, 0.0008137832186005121, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.24376818831124, 1.0, (
                6.723469053193654e-05, 0.00016377807240375297, 0.0009278183369473281,
                0.006985525333984999, 1.0)),
            "lapse_rate_mth": (0.48973848727879465, 0.003396053198917559, (
                0.003396053198917559, 0.0012586770182638762, 0.0, 0.0, 0.0)),
            "credit_rate": (20.898, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (100452000000.0, 120000000.0, (
                0.0, 109000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (26923189435.992577, 162892867.42093006, (
                0.0, 130564954.31292287, 0.0, 0.0, 0.0)),
            "cv_pp": (26923189435.992577, 162892867.42093006, (
                0.0, 130564954.31292287, 0.0, 0.0, 0.0)),
            "loan_pp": (8192364044.0504465, 70824713.46981397, (
                0.0, 54173929.84469275, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 960, "months": (0, 239, 479, 719, 959),
        "result_cf": {
            "pols_if": (453.51961473477496, 0.95922574272, (
                0.95922574272, 0.6413841852639164, 0.5540395015805146, 0.2624224189418723,
                0.00010430402943182478)),
            "premiums": (88226874.68297058, 479612.87136000005, (
                479612.87136000005, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (134873106.95987695, 343630.79713120736, (
                0.0, 0.0, 312264.7238717208, 147905.09332794254, 58.787268518440406)),
            "claims_death": (2397023.8053673473, 21562.8425848832, (
                414.5254535242826, 15480.852329557278, 0.0, 0.0, 0.0)),
            "claims_lapse": (21300614.230142206, 117941.15900688215, (
                17871.538132007798, 79119.84968630268, 0.0, 0.0, 0.0)),
            "expenses": (1601727.5060272994, 2434.2625193644767, (
                2398.0643568, 2335.9391174377824, 1998.9235207502952, 1406.8889478849842,
                0.8309280216185451)),
            "claim_expenses": (727.1282009221419, 4.0828358816997214, (
                1.978596000565929, 3.1513399659832744, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-71946324.94664413, 458926.7648216674, (
                458926.7648216674, -96939.79247326373, -314263.6473924711,
                -149311.98227582753, -59.61819654005895)),
        },
        "result_pols": {
            "pols_if": (453.51961473477496, 0.95922574272, (
                0.95922574272, 0.6413841852639164, 0.5540395015805146, 0.2624224189418723,
                0.00010430402943182478)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (660.8782178516105, 0.9991934819999998, (
                0.9991934819999998, 0.9750954352708058, 0.8775918096682, 0.4156739093146347,
                0.00016521630981840375)),
            "pols_death": (0.6339287469893187, 0.025899280104667688, (
                6.59532000188643e-05, 0.00010504466553277581, 0.000514048008959489,
                0.001833158455724071, 0.00010430402943182478)),
            "pols_lapse": (0.32529699573068027, 0.002843456581601748, (
                0.002843456581601748, 0.0005368643773852757, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.242961372024858, 1.0, (
                6.875670353867491e-05, 0.00016377807240375297, 0.0009278183369473281,
                0.006985525333984999, 1.0)),
            "lapse_rate_mth": (0.4187776004534509, 0.0029645285516241016, (
                0.0029645285516241016, 0.0008371773591205889, 0.0, 0.0, 0.0)),
            "credit_rate": (20.64, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (102147000000.0, 120000000.0, (
                6000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (25221254888.353863, 160294805.5909678, (
                5796513.758151042, 147116332.79466912, 0.0, 0.0, 0.0)),
            "cv_pp": (25221254888.353863, 160294805.5909678, (
                5796513.758151042, 147116332.79466912, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    11: {"rows": 888, "months": (0, 221, 443, 665, 887),
        "result_cf": {
            "pols_if": (390.26834616830047, 0.8154145906334779, (
                0.8154145906334779, 0.609691140291914, 0.5320592533221549,
                0.2273683439135268, 0.00010430402943182478)),
            "premiums": (56601240.399733365, 407707.29531673895, (
                407707.29531673895, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (134873106.95987695, 343630.79713120736, (
                0.0, 343630.79713120736, 299876.33616028767, 128148.10663641841,
                58.787268518440406)),
            "claims_death": (2283520.034573163, 21562.8425848832, (
                2934.754827139909, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (18271900.655845493, 117941.15900688215, (
                60143.29445969948, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1274892.1806308206, 2161.555453924116, (
                2038.5364765836946, 1451.3151388373756, 1808.90156159782,
                1126.1291361371523, 0.7378403038538573)),
            "claim_expenses": (587.699679316356, 4.0828358816997214, (
                2.00775860463512, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-100102767.13087238, 345365.25306836097, (
                342588.70179471123, -345082.11227004474, -301685.2377218855,
                -129274.23577255556, -59.525108822294264)),
        },
        "result_pols": {
            "pols_if": (390.26834616830047, 0.8154145906334779, (
                0.8154145906334779, 0.609691140291914, 0.5320592533221549,
                0.2273683439135268, 0.00010430402943182478)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (589.1187820322477, 0.9939094384555003, (
                0.9939094384555003, 0.9645916766894753, 0.8427753646476152,
                0.3601486822277354, 0.00016521630981840375)),
            "pols_death": (0.6292811296024592, 0.025899280104667688, (
                6.692528682117067e-05, 0.0, 0.0006629821573771455, 0.0019514816819605485,
                0.00010430402943182478)),
            "pols_lapse": (0.1861334610310178, 0.0013715310031564769, (
                0.0013715310031564769, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.237659226465336, 1.0, (
                8.207516469527221e-05, 0.0002386139858809866, 0.001246068277616641,
                0.008582908457576255, 1.0)),
            "lapse_rate_mth": (0.26182901563752514, 0.001682142552739574, (
                0.001682142552739574, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (19.092, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (100437000000.0, 120000000.0, (
                42000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (23501636735.122837, 160294805.5909678, (
                43288545.09024365, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (23501636735.122837, 160294805.5909678, (
                43288545.09024365, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    12: {"rows": 847, "months": (0, 211, 423, 634, 846),
        "result_cf": {
            "pols_if": (357.98742605198674, 0.7599529087310204, (
                0.7599529087310204, 0.609691140291914, 0.5163641578521568,
                0.2080023429276709, 0.00010430402943182478)),
            "premiums": (40460780.341576494, 379976.4543655102, (
                379976.4543655102, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (134873106.95987695, 343630.79713120736, (
                0.0, 343630.79713120736, 291030.35200374643, 117233.14672273623,
                58.787268518440406)),
            "claims_death": (2129162.2880935236, 21562.8425848832, (
                4768.929970195597, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (15378867.428895531, 117941.15900688215, (
                64847.77542596286, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1114274.6290453218, 2026.1357803937763, (
                1899.882271827551, 1422.8579792523292, 1721.1188077631268,
                970.7913725660251, 0.6952833976504675)),
            "claim_expenses": (504.2783009676069, 4.0828358816997214, (
                2.1101236431360504, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-113035135.24263577, 345265.2136990749, (
                308457.7565738811, -345053.6551104597, -292751.4708115096,
                -118203.93809530225, -59.48255191609088)),
        },
        "result_pols": {
            "pols_if": (357.98742605198674, 0.7599529087310204, (
                0.7599529087310204, 0.609691140291914, 0.5163641578521568,
                0.2080023429276709, 0.00010430402943182478)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (548.4370865068864, 0.9904024250232163, (
                0.9904024250232163, 0.9567606879299486, 0.817914524947309,
                0.32947317298565004, 0.00016521630981840375)),
            "pols_death": (0.6265004169908341, 0.025899280104667688, (
                7.033745477120168e-05, 0.0, 0.0007850132973155066, 0.0019791884722117348,
                0.00010430402943182478)),
            "pols_lapse": (0.13345249174018567, 0.0009564467290446766, (
                0.0009564467290446766, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.234124635222223, 1.0, (
                9.255501750582429e-05, 0.0003060437450949083, 0.0015202706953576506,
                0.009515222013147917, 1.0)),
            "lapse_rate_mth": (0.1949784986475811, 0.0012586770182638762, (
                0.0012586770182638762, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (18.2105, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (98305000000.0, 120000000.0, (
                62500000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (21254597183.505173, 160294805.5909678, (
                67195636.11646776, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (21254597183.505173, 160294805.5909678, (
                67195636.11646776, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    13: {"rows": 732, "months": (0, 182, 365, 548, 731),
        "result_cf": {
            "pols_if": (277.0658653688338, 0.648487769934442, (
                0.648487769934442, 0.5831210820967898, 0.4611264347954437,
                0.15294741918918545, 0.00010430402943182478)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (134873106.95987695, 343630.79713120736, (
                0.0, 328655.5257617701, 259897.5676293448, 86203.39070365488,
                58.787268518440406)),
            "claims_death": (1097236.4869873547, 21562.8425848832, (
                15353.933164024671, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (4811521.551011647, 81886.16679561028, (
                78471.18867685179, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (739652.8522813879, 1670.952670647524, (
                1621.219424836105, 1308.0070030056252, 1392.1111823383453,
                621.4391817672392, 0.5703745531939826)),
            "claim_expenses": (215.58402563851956, 4.0828358816997214, (
                3.1862423081181404, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-141521733.43418297, 344971.5879839453, (
                -95449.52750802068, -329963.53276477574, -261289.67881168314,
                -86824.82988542212, -59.35764307163439)),
        },
        "result_pols": {
            "pols_if": (277.0658653688338, 0.648487769934442, (
                0.648487769934442, 0.5831210820967898, 0.4611264347954437,
                0.15294741918918545, 0.00010430402943182478)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (435.24492965857473, 0.9768538545009556, (
                0.9768538545009556, 0.9236566783291584, 0.7304186456805719,
                0.24226684560832168, 0.00016521630981840375)),
            "pols_death": (0.6168772744798646, 0.025899280104667688, (
                0.00010620807693727134, 0.00033509996781133644, 0.0011594426048661122,
                0.0017892075393470264, 0.00010430402943182478)),
            "pols_lapse": (0.03161049545457738, 0.0005428103636583486, (
                0.0005428103636583486, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.220351184962684, 1.0, (
                0.00016377807240375297, 0.0005746661852908952, 0.0025143702841073923,
                0.011698187186368392, 1.0)),
            "lapse_rate_mth": (0.05023064154723533, 0.0008371773591205889, (
                0.0008371773591205889, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (15.737999999999998, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (87840000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (9282010506.85419, 160294805.5909678, (
                144311957.5668498, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (9282010506.85419, 160294805.5909678, (
                144311957.5668498, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    14: {"rows": 673, "months": (0, 168, 336, 504, 672),
        "result_cf": {
            "pols_if": (239.9105944109815, 0.6103365074889301, (
                0.6103365074889301, 0.5658438323744401, 0.42355075737704373,
                0.12639233435446015, 0.00010430402943182478)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (134873106.95987695, 343630.79713120736, (
                0.0, 318917.81644966925, 238719.36914371865, 71236.55853798742,
                58.787268518440406)),
            "claims_death": (21562.8425848832, 21562.8425848832, (
                21562.8425848832, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (81886.16679561028, 81886.16679561028, (
                81886.16679561028, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (583443.2898691377, 1525.8412687223251, (
                1525.8412687223251, 1244.364866713636, 1229.020201894556, 483.9234844062528,
                0.5269379220901774)),
            "claim_expenses": (4.035597255703876, 4.035597255703876, (
                4.035597255703876, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-135560003.29472384, 344869.4806277675, (
                -104978.8862464715, -320162.1813163829, -239948.3893456132,
                -71720.48202239368, -59.31420644053058)),
        },
        "result_pols": {
            "pols_if": (239.9105944109815, 0.6103365074889301, (
                0.6103365074889301, 0.5658438323744401, 0.42355075737704373,
                0.12639233435446015, 0.00010430402943182478)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (377.90826583636056, 0.9659562257906211, (
                0.9659562257906211, 0.8962897255998454, 0.6708992311784457,
                0.20020391527660694, 0.00016521630981840375)),
            "pols_death": (0.6098256602004375, 0.025899280104667688, (
                0.00013451990852346253, 0.0004325174109969243, 0.0013047066255470474,
                0.0016396655061778065, 0.00010430402943182478)),
            "pols_lapse": (0.0005108472884926993, 0.0005108472884926993, (
                0.0005108472884926993, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.20913372645417, 1.0, (
                0.00022040285461033537, 0.0007643759395273841, 0.0030804020600194715,
                0.0129728239813931, 1.0)),
            "lapse_rate_mth": (0.0008371773591205889, 0.0008371773591205889, (
                0.0008371773591205889, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (14.469499999999996, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (80760000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (320309061.8216375, 160294805.5909678, (
                160014256.23066968, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (320309061.8216375, 160294805.5909678, (
                160014256.23066968, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    15: {"rows": 672, "months": (0, 167, 335, 503, 671),
        "result_cf": {
            "pols_if": (239.30025790349254, 0.609691140291914, (
                0.609691140291914, 0.5658438323744401, 0.42355075737704373,
                0.12639233435446015, 0.00010430402943182478)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (134873106.95987695, 343630.79713120736, (
                343630.79713120736, 318917.81644966925, 238719.36914371865,
                71236.55853798742, 58.787268518440406)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (580966.4758776836, 1296.4789073231652, (
                1016.1519004865233, 1219.965555601604, 1204.92176656329, 474.4347886335812,
                0.5166058059707621)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-135454073.43575463, 344845.1927160702, (
                -344646.94903169386, -320137.7820052708, -239924.29091028194,
                -71710.993326621, -59.30387432441117)),
        },
        "result_pols": {
            "pols_if": (239.30025790349254, 0.609691140291914, (
                0.609691140291914, 0.5658438323744401, 0.42355075737704373,
                0.12639233435446015, 0.00010430402943182478)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (376.9423096105699, 0.9657433262810282, (
                0.9657433262810282, 0.8962897255998454, 0.6708992311784457,
                0.20020391527660694, 0.00016521630981840375)),
            "pols_death": (0.609691140291914, 0.025899280104667688, (
                0.0, 0.0004325174109969243, 0.0013047066255470474, 0.0016396655061778065,
                0.00010430402943182478)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.20891332359956, 1.0, (
                0.0002386139858809866, 0.0007643759395273841, 0.0030804020600194715,
                0.0129728239813931, 1.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (14.447999999999997, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (80640000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (160294805.5909678, 160294805.5909678, (
                160294805.5909678, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (160294805.5909678, 160294805.5909678, (
                160294805.5909678, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    16: {"rows": 671, "months": (0, 167, 335, 502, 670),
        "result_cf": {
            "pols_if": (238.69056676320065, 0.609691140291914, (
                0.609691140291914, 0.5654113149634432, 0.4222460507514967,
                0.12639233435446015, 0.00010430402943182478)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (134529476.16274574, 343630.79713120736, (
                343630.79713120736, 318674.04334408854, 237984.01750724178,
                71236.55853798742, 58.787268518440406)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (579003.3925417323, 1294.300581935329, (
                1016.1519004865233, 1219.0330432838502, 1201.210123071406,
                474.4347886335812, 0.5166058059707621)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-135108479.55528748, 344845.1927160702, (
                -344646.94903169386, -319893.0763873724, -239185.2276303132,
                -71710.993326621, -59.30387432441117)),
        },
        "result_pols": {
            "pols_if": (238.69056676320065, 0.609691140291914, (
                0.609691140291914, 0.5654113149634432, 0.4222460507514967,
                0.12639233435446015, 0.00010430402943182478)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (375.9765662842889, 0.9655128864166064, (
                0.9655128864166064, 0.8956046232987513, 0.6688325918046581,
                0.20020391527660694, 0.00016521630981840375)),
            "pols_death": (0.6096911402919141, 0.025899280104667688, (
                0.0, 0.00047600454321805596, 0.0014400958050154178, 0.0016396655061778065,
                0.00010430402943182478)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.208674709613678, 1.0, (
                0.0002386139858809866, 0.000841873041130814, 0.0034105607440314545,
                0.0129728239813931, 1.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (14.426499999999997, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (80520000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    17: {"rows": 552, "months": (0, 137, 275, 413, 551),
        "result_cf": {
            "pols_if": (166.13732106846285, 0.5837918601872463, (
                0.5837918601872463, 0.5089341030879393, 0.3291581461527761,
                0.07904831626664569, 0.00010430402943182477)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (93637411.30413207, 329033.58605277474, (
                329033.58605277474, 286842.6650379589, 185518.3201293585, 44552.78113042887,
                58.7872685184404)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (367062.8108662205, 1063.5642674465573, (
                972.9864336454104, 1054.6593140756988, 848.1196707041133,
                258.31356512618044, 0.42379669463374897)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-94004474.1149983, 330006.57248642016, (
                -330006.57248642016, -287897.3243520346, -186366.43980006262,
                -44811.09469555505, -59.21106521307415)),
        },
        "result_pols": {
            "pols_if": (166.13732106846285, 0.5837918601872463, (
                0.5837918601872463, 0.5089341030879393, 0.3291581461527761,
                0.07904831626664569, 0.00010430402943182477)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (263.15948923131236, 0.9247191826390683, (
                0.9247191826390683, 0.8061454088682888, 0.5213824868537207,
                0.12521156835527267, 0.00016521630981840375)),
            "pols_death": (0.5837918601872463, 0.0020374289403975454, (
                0.0003354854412976893, 0.0008551038287085699, 0.001689705059946367,
                0.0013994620199577479, 0.00010430402943182477)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.165513682194327, 1.0, (
                0.0005746661852908952, 0.001680185751987029, 0.005133414073738463,
                0.01770388144937951, 1.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (11.867999999999999, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (66240000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    18: {"rows": 7, "months": (0, 1, 3, 4, 6),
        "result_cf": {
            "pols_if": (0.0029205128240910923, 0.0007301282060227731, (
                0.0007301282060227731, 0.0006258241765909483, 0.00041721611772729887,
                0.00031291208829547416, 0.00010430402943182474)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1646.0435185163308, 411.51087962908264, (
                411.51087962908264, 352.72361111064225, 235.14907407376148,
                176.36180555532113, 58.787268518440385)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4.867521373485154, 1.2168803433712885, (
                1.2168803433712885, 1.0430402943182473, 0.6953601962121648,
                0.5215201471591236, 0.17384004905304123)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1650.9110398898158, 412.72775997245395, (
                -412.72775997245395, -353.7666514049605, -235.84443426997365,
                -176.88332570248025, -58.961108567493426)),
        },
        "result_pols": {
            "pols_if": (0.0029205128240910923, 0.0007301282060227731, (
                0.0007301282060227731, 0.0006258241765909483, 0.00041721611772729887,
                0.00031291208829547416, 0.00010430402943182474)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (0.004626056674915304, 0.001156514168728826, (
                0.001156514168728826, 0.0009912978589104223, 0.0006608652392736149,
                0.0004956489294552112, 0.00016521630981840375)),
            "pols_death": (0.0007301282060227731, 0.00010430402943182481, (
                0.00010430402943182476, 0.00010430402943182465, 0.0001043040294318247,
                0.00010430402943182468, 0.00010430402943182474)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (2.5928571428571425, 1.0, (
                0.14285714285714285, 0.16666666666666666, 0.25, 0.3333333333333333, 1.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (0.15049999999999997, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (840000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    19: {"rows": 671, "months": (0, 167, 335, 502, 670),
        "result_cf": {
            "pols_if": (266.7479315567918, 0.6136028394087053, (
                0.6136028394087053, 0.581997659086101, 0.4784165297232663,
                0.21524427595000445, 0.0008754237449644145)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (140317947.06578526, 322774.72682570847, (
                322774.72682570847, 306149.3907129611, 251662.402408596, 113225.37626701606,
                460.50090056610446)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (673412.9403005296, 1396.6868235348654, (
                1022.6713990145089, 1254.7933845039477, 1361.0045079770182,
                807.9554277282401, 4.335872658005829)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-140991360.00608578, 323996.9138148133, (
                -323797.398224723, -307404.184097465, -253023.40691657303,
                -114033.33169474431, -464.8367732241103)),
        },
        "result_pols": {
            "pols_if": (266.7479315567918, 0.6136028394087053, (
                0.6136028394087053, 0.581997659086101, 0.4784165297232663,
                0.21524427595000445, 0.0008754237449644145)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (420.994466763575, 0.9717685235985072, (
                0.9717685235985072, 0.9218771899891361, 0.7578059450586053,
                0.34094430652113783, 0.001386660529399428)),
            "pols_death": (0.6136028394087052, 0.018649833184488318, (
                0.0, 0.00033445437459522775, 0.0010871562581654115, 0.0018474219164961725,
                0.0008754237449644145)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (7.13498326717218, 1.0, (
                0.00017581996168736236, 0.0005746661852908952, 0.002272405300866698,
                0.008582908457576255, 1.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (14.426499999999997, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (80520000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    20: {"rows": 672, "months": (0, 167, 335, 503, 671),
        "result_cf": {
            "pols_if": (259.28008981694745, 0.6438347215244813, (
                0.6438347215244813, 0.6438347215244813, 0.44727020930100414,
                0.13347048696323696, 0.00011014520517875213)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (77274385.829683, 191884.89450444994, (
                191884.89450444994, 191884.89450444994, 133301.9081721628,
                39778.79641184348, 32.82706006574421)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (628414.3613097701, 1563.2426926303142, (
                1073.057869207469, 1388.1147744674045, 1272.3991194338682,
                501.00381953258807, 0.5455364745268665)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-77902800.19099276, 193448.13719708024, (
                -192957.9523736574, -193273.00927891734, -134574.30729159666,
                -40279.80023137607, -33.37259654027108)),
        },
        "result_pols": {
            "pols_if": (259.28008981694745, 0.6438347215244813, (
                0.6438347215244813, 0.6438347215244813, 0.44727020930100414,
                0.13347048696323696, 0.00011014520517875213)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (378.5431312862702, 0.9698447041589074, (
                0.9698447041589074, 0.9000961436746167, 0.6737484471037972,
                0.20105415351987008, 0.0001659179605569737)),
            "pols_death": (0.6438347215244813, 0.09187602590740596, (
                0.0, 0.0, 0.0013777720741161015, 0.0017314891340849126,
                0.00011014520517875213)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.20891332359956, 1.0, (
                0.0002386139858809866, 0.0007643759395273841, 0.0030804020600194715,
                0.0129728239813931, 1.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (14.447999999999997, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (48384000000.0, 72000000.0, (
                72000000.0, 72000000.0, 72000000.0, 72000000.0, 72000000.0)),
            "av_pp": (86587174.54010986, 86587174.54010986, (
                86587174.54010986, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (86587174.54010986, 86587174.54010986, (
                86587174.54010986, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    21: {"rows": 431, "months": (0, 107, 215, 322, 430),
        "result_cf": {
            "pols_if": (104.20779795545491, 0.5511195689870808, (
                0.5511195689870808, 0.4279819711562607, 0.22604209311394194,
                0.045561333327458806, 0.00011014520517875213)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (31057508.47030571, 164252.58970815354, (
                164252.58970815354, 127553.34970234739, 67368.3194470035,
                13578.844611425766, 32.82706006574421)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (211091.96527797508, 919.8059640512753, (
                918.532614978468, 835.7484856751233, 527.5225020984873, 127.07193417381889,
                0.36713040852141515)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-31268600.43558369, 165171.122323132, (
                -165171.122323132, -128389.09818802252, -67895.84194910199,
                -13705.916545599584, -33.194190474265625)),
        },
        "result_pols": {
            "pols_if": (104.20779795545491, 0.5511195689870808, (
                0.5511195689870808, 0.4279819711562607, 0.22604209311394194,
                0.045561333327458806, 0.00011014520517875213)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (156.97410779563933, 0.8301826190343728, (
                0.8301826190343728, 0.6446934816105702, 0.34050000659247665,
                0.06863161672521643, 0.0001659179605569737)),
            "pols_death": (0.5511195689870808, 0.0021515278930225312, (
                0.0008378509303691439, 0.0016163897389824267, 0.0021508407002958085,
                0.0009930325510403362, 0.00011014520517875213)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.053487398775413, 1.0, (
                0.0015202706953576506, 0.0037767706303504234, 0.009515222013147917,
                0.021795511204714013, 1.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (9.2665, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (31032000000.0, 72000000.0, (
                72000000.0, 72000000.0, 72000000.0, 72000000.0, 72000000.0)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    22: {"rows": 239, "months": (0, 59, 119, 178, 238),
        "result_cf": {
            "pols_if": (132.3975286727843, 0.5539645551162523, (
                0.5539645551162523, 0.5539645551162523, 0.5539645551162523,
                0.5539645551162523, 0.5539645551162523)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (26642207.721642014, 111473.67247548964, (
                111473.67247548964, 111473.67247548964, 111473.67247548964,
                111473.67247548964, 111473.67247548964)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (267852.5967679209, 1345.03625512958, (
                923.2742585270872, 999.3817499298734, 1103.3982051659964,
                1218.2407766091117, 1345.03625512958)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-26910060.31840995, 112818.70873061923, (
                -112396.94673401673, -112473.05422541952, -112577.07068065564,
                -112691.91325209875, -112818.70873061923)),
        },
        "result_pols": {
            "pols_if": (132.3975286727843, 0.5539645551162523, (
                0.5539645551162523, 0.5539645551162523, 0.5539645551162523,
                0.5539645551162523, 0.5539645551162523)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (226.1526914118473, 0.9701234256176624, (
                0.9701234256176624, 0.961893196221013, 0.9500990539066998,
                0.932997167683415, 0.9065977211083015)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.5539645551162523, 0.5539645551162523, (
                0.0, 0.0, 0.0, 0.0, 0.5539645551162523)),
            "mort_rate_mth": (0.06828742433573132, 0.0005746661852908952, (
                0.0001263385842821263, 0.00017581996168736236, 0.000258810463067638,
                0.000364133168535008, 0.0005746661852908952)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (5.1385000000000005, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (5736000000.0, 24000000.0, (
                24000000.0, 24000000.0, 24000000.0, 24000000.0, 24000000.0)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    23: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.5539645551162523, 0.5539645551162523, (
                0.5539645551162523,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_annuity": (111473.67247548964, 111473.67247548964, (
                111473.67247548964,)),
            "claims_death": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "expenses": (923.2742585270872, 923.2742585270872, (
                923.2742585270872,)),
            "claim_expenses": (0.0, 0.0, (
                0.0,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "policy_loans": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-112396.94673401673, 112396.94673401673, (
                -112396.94673401673,)),
        },
        "result_pols": {
            "pols_if": (0.5539645551162523, 0.5539645551162523, (
                0.5539645551162523,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "lives_if": (0.9065977211083016, 0.9065977211083016, (
                0.9065977211083016,)),
            "pols_death": (0.0, 0.0, (
                0.0,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.5539645551162523, 0.5539645551162523, (
                0.5539645551162523,)),
            "mort_rate_mth": (0.0005746661852908952, 0.0005746661852908952, (
                0.0005746661852908952,)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0,)),
            "credit_rate": (0.0215, 0.0215, (
                0.0215,)),
            "cum_prem_pp": (24000000.0, 24000000.0, (
                24000000.0,)),
            "av_pp": (0.0, 0.0, (
                0.0,)),
            "cv_pp": (0.0, 0.0, (
                0.0,)),
            "loan_pp": (0.0, 0.0, (
                0.0,)),
        },
    },
    24: {"rows": 355, "months": (0, 88, 177, 265, 354),
        "result_cf": {
            "pols_if": (158.07545598653462, 0.5823625952106222, (
                0.5823625952106222, 0.4989113256517168, 0.4257676129507518,
                0.3831301997647555, 0.3831301997647555)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (82212879.95945406, 685107.3329954506, (
                0.0, 0.0, 0.0, 685107.3329954506, 685107.3329954506)),
            "claims_death": (1733744.3405695474, 11425.168061233937, (
                5078.5849807607265, 6181.667429519234, 8935.015628633992, 0.0, 0.0)),
            "claims_lapse": (29716391.441728007, 127052.41084264194, (
                127052.41084264194, 126683.78326779554, 126119.0824059914, 0.0, 0.0)),
            "expenses": (458142.32397535874, 1455.9064880265555, (
                1455.9064880265555, 1432.7307230100741, 1404.4783082212243,
                987.1858334943568, 1133.9662182413763)),
            "claim_expenses": (320.4740187502148, 1.7968179295430449, (
                1.1746490659908482, 1.2284468766360372, 1.5220167633550246, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-114121478.53974575, 686241.299213692, (
                -133588.0769604952, -134299.4098672015, -136460.09835961, -686094.518828945,
                -686241.299213692)),
        },
        "result_pols": {
            "pols_if": (158.07545598653462, 0.5823625952106222, (
                0.5823625952106222, 0.4989113256517168, 0.4257676129507518,
                0.3831301997647555, 0.3831301997647555)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (345.8640169019083, 0.9923097744286344, (
                0.9923097744286344, 0.985869136739284, 0.97733128885052, 0.9646280837377567,
                0.9427737936149635)),
            "pols_death": (0.010682467291673827, 5.989393098476816e-05, (
                3.915496886636161e-05, 4.094822922120124e-05, 5.073389211183415e-05, 0.0,
                0.0)),
            "pols_lapse": (0.1885499281541929, 0.0009795510382883579, (
                0.0009795510382883579, 0.0008391710901636315, 0.000716116477684025, 0.0,
                0.0)),
            "pols_maturity": (0.3831301997647555, 0.3831301997647555, (
                0.0, 0.0, 0.0, 0.0, 0.3831301997647555)),
            "mort_rate_mth": (0.05153783965105507, 0.00033358715375286785, (
                6.723469053193654e-05, 8.207516469527221e-05, 0.00011915864562883627,
                0.00018917332695067568, 0.00033358715375286785)),
            "lapse_rate_mth": (0.39530349989379987, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574, 0.0,
                0.0)),
            "credit_rate": (7.6324999999999985, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (42600000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (37694187548.404884, 194438355.78093383, (
                129481717.0082025, 150702325.87339523, 175810100.50050223, 0.0, 0.0)),
            "cv_pp": (37694187548.404884, 194438355.78093383, (
                129481717.0082025, 150702325.87339523, 175810100.50050223, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    25: {"rows": 119, "months": (0, 29, 59, 88, 118),
        "result_cf": {
            "pols_if": (45.59249377200591, 0.3831301997647555, (
                0.3831301997647555, 0.3831301997647555, 0.3831301997647555,
                0.3831301997647555, 0.3831301997647555)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (81527772.62645856, 685107.3329954506, (
                685107.3329954506, 685107.3329954506, 685107.3329954506, 685107.3329954506,
                685107.3329954506)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (83140.24912236867, 763.1267575894013, (
                638.5503329412592, 664.347766392086, 691.1874161543262, 733.4936155223004,
                763.1267575894013)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-81610912.87558097, 685870.45975304, (
                -685745.8833283918, -685771.6807618426, -685798.5204116049,
                -685840.8266109729, -685870.45975304)),
        },
        "result_pols": {
            "pols_if": (45.59249377200591, 0.3831301997647555, (
                0.3831301997647555, 0.3831301997647555, 0.3831301997647555,
                0.3831301997647555, 0.3831301997647555)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (113.97618073577107, 0.9695087503865192, (
                0.9695087503865192, 0.9646280837377565, 0.9586387678299348,
                0.9515937953633259, 0.9427737936149634)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.3831301997647555, 0.3831301997647555, (
                0.0, 0.0, 0.0, 0.0, 0.3831301997647555)),
            "mort_rate_mth": (0.028293231682753772, 0.00033358715375286785, (
                0.00016377807240375297, 0.00018917332695067568, 0.0002386139858809866,
                0.00028120701820633087, 0.00033358715375286785)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (2.5585000000000004, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (14280000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    26: {"rows": 210, "months": (0, 52, 104, 156, 209),
        "result_cf": {
            "pols_if": (179.36933326813977, 0.9101680727619448, (
                0.9101680727619448, 0.8498651173068338, 0.8498651173068338,
                0.8498651173068338, 0.8498651173068338)),
            "premiums": (13196806.076454854, 455084.03638097236, (
                455084.03638097236, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (27324714.551344603, 151803.96972969227, (
                0.0, 151803.96972969227, 151803.96972969227, 151803.96972969227,
                151803.96972969227)),
            "claims_death": (52714.102514236976, 2331.380937120093, (
                1167.3015495166997, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (1272149.792392042, 53083.539258914425, (
                34723.05605263827, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (375902.0377987126, 2275.420181904862, (
                2275.420181904862, 1533.2022243918157, 1659.5873954652382,
                1832.3185845658563, 1983.3605632997628)),
            "claim_expenses": (70.86097113613883, 2.422975296143634, (
                2.32679035375053, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-15828745.268565886, 416915.9318065588, (
                416915.9318065588, -153337.17195408407, -153463.5571251575,
                -153636.28831425813, -153787.33029299203)),
        },
        "result_pols": {
            "pols_if": (179.36933326813977, 0.9101680727619448, (
                0.9101680727619448, 0.8498651173068338, 0.8498651173068338,
                0.8498651173068338, 0.8498651173068338)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (206.93702450356923, 0.9975557667377992, (
                0.9975557667377992, 0.992715072426848, 0.9867248457774527,
                0.978944309837594, 0.9681927948847795)),
            "pols_death": (0.002362032371204628, 8.07658432047878e-05, (
                7.7559678458351e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.057940923083906214, 0.0023071236936582124, (
                0.0023071236936582124, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.8498651173068338, 0.8498651173068338, (
                0.0, 0.0, 0.0, 0.0, 0.8498651173068338)),
            "mort_rate_mth": (0.030113080657198088, 0.0002386139858809866, (
                8.52146771342932e-05, 0.00010158256872061511, 0.00013430032344374787,
                0.00017581996168736236, 0.0002386139858809866)),
            "lapse_rate_mth": (0.06579252924766665, 0.002535048613836688, (
                0.002535048613836688, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (1.5749999999999997, 0.0125, (
                0.0125, 0.01, 0.005, 0.005, 0.005)),
            "cum_prem_pp": (6067500000.0, 30000000.0, (
                15000000.0, 30000000.0, 30000000.0, 30000000.0, 30000000.0)),
            "av_pp": (682867016.298147, 29573776.727409292, (
                14557293.796433954, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (682867016.298147, 29573776.727409292, (
                14557293.796433954, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    27: {"rows": 180, "months": (0, 44, 89, 134, 179),
        "result_cf": {
            "pols_if": (152.9757211152301, 0.8498651173068339, (
                0.8498651173068339, 0.8498651173068339, 0.8498651173068339,
                0.8498651173068339, 0.8498651173068339)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (27324714.551344607, 151803.9697296923, (
                151803.9697296923, 151803.9697296923, 151803.9697296923, 151803.9697296923,
                151803.9697296923)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (293941.43592255615, 1868.9649562571735, (
                1416.4418621780565, 1503.1394356782512, 1627.0464661423905,
                1761.1674207668748, 1868.9649562571735)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-27618655.98726717, 153672.93468594947, (
                -153220.41159187036, -153307.10916537055, -153431.0161958347,
                -153565.13715045917, -153672.93468594947)),
        },
        "result_pols": {
            "pols_if": (152.9757211152301, 0.8498651173068339, (
                0.8498651173068339, 0.8498651173068339, 0.8498651173068339,
                0.8498651173068339, 0.8498651173068339)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (177.04850995131727, 0.9948795225745306, (
                0.9948795225745306, 0.9903483521788604, 0.9846954741861079,
                0.9775421011933881, 0.9681927948847795)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.8498651173068339, 0.8498651173068339, (
                0.0, 0.0, 0.0, 0.0, 0.8498651173068339)),
            "mort_rate_mth": (0.027426794330693838, 0.0002386139858809866, (
                9.683555754491646e-05, 0.00011268452001356177, 0.0001431294945481998,
                0.00018917332695067568, 0.0002386139858809866)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (1.2000000000000002, 0.01, (
                0.01, 0.01, 0.005, 0.005, 0.005)),
            "cum_prem_pp": (5400000000.0, 30000000.0, (
                30000000.0, 30000000.0, 30000000.0, 30000000.0, 30000000.0)),
            "av_pp": (29573776.727409292, 29573776.727409292, (
                29573776.727409292, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (29573776.727409292, 29573776.727409292, (
                29573776.727409292, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    28: {"rows": 179, "months": (0, 44, 89, 133, 178),
        "result_cf": {
            "pols_if": (152.12585599792328, 0.8498651173068339, (
                0.8498651173068339, 0.8498651173068339, 0.8498651173068339,
                0.8498651173068339, 0.8498651173068339)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (27172910.581614915, 151803.9697296923, (
                151803.9697296923, 151803.9697296923, 151803.9697296923, 151803.9697296923,
                151803.9697296923)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (292072.47096629895, 1868.9649562571735, (
                1416.4418621780565, 1503.1394356782512, 1627.0464661423905,
                1761.1674207668748, 1868.9649562571735)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-27464983.05258122, 153672.93468594947, (
                -153220.41159187036, -153307.10916537055, -153431.0161958347,
                -153565.13715045917, -153672.93468594947)),
        },
        "result_pols": {
            "pols_if": (152.12585599792328, 0.8498651173068339, (
                0.8498651173068339, 0.8498651173068339, 0.8498651173068339,
                0.8498651173068339, 0.8498651173068339)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (176.05363042874268, 0.994783182861272, (
                0.994783182861272, 0.9902367552501488, 0.9845545352206037,
                0.977542101193388, 0.9681927948847794)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.8498651173068339, 0.8498651173068339, (
                0.0, 0.0, 0.0, 0.0, 0.8498651173068339)),
            "mort_rate_mth": (0.02732995877314892, 0.0002386139858809866, (
                9.683555754491646e-05, 0.00011268452001356177, 0.0001431294945481998,
                0.00018917332695067568, 0.0002386139858809866)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (1.1900000000000002, 0.01, (
                0.01, 0.01, 0.005, 0.005, 0.005)),
            "cum_prem_pp": (5370000000.0, 30000000.0, (
                30000000.0, 30000000.0, 30000000.0, 30000000.0, 30000000.0)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    29: {"rows": 671, "months": (0, 167, 335, 502, 670),
        "result_cf": {
            "pols_if": (251.02257818820937, 0.6128894962253276, (
                0.6128894962253276, 0.5748589911155932, 0.4487234251573724,
                0.16224698813214994, 0.00030564885384441824)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (137275550.4916646, 335168.02987263195, (
                335168.02987263195, 314370.46432256995, 245391.29368991908,
                88727.2562181883, 167.14876793743983)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (619170.5138726307, 1339.9578357104797, (
                1021.4824937088795, 1239.4023374718527, 1276.5332435886605,
                609.0212346663204, 1.5138434569063506)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-137894721.00553724, 336388.7960098412, (
                -336189.51236634084, -315609.8666600418, -246667.82693350775,
                -89336.27745285461, -168.6626113943462)),
        },
        "result_pols": {
            "pols_if": (251.02257818820937, 0.6128894962253276, (
                0.6128894962253276, 0.5748589911155932, 0.4487234251573724,
                0.16224698813214994, 0.00030564885384441824)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (395.81381564123524, 0.970612620149459, (
                0.970612620149459, 0.9105696270356175, 0.7107724297653596,
                0.2569972493331619, 0.0004841440547165629)),
            "pols_death": (0.6128894962253276, 0.02219400758707679, (
                0.0, 0.0004110780659162261, 0.0012971387003579138, 0.0017691255335647582,
                0.00030564885384441824)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (8.165928988203671, 1.0, (
                0.00020278221898584192, 0.0007150937399769131, 0.0028907309661914127,
                0.010903903696035555, 1.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (14.426499999999997, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (80520000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    30: {"rows": 942, "months": (0, 235, 470, 705, 941),
        "result_cf": {
            "pols_if": (436.68568142028573, 0.9105254659748903, (
                0.9105254659748903, 0.6323482246578861, 0.5490110064484505,
                0.2545829898746444, 0.00010430402943182478)),
            "premiums": (159619816.05145198, 910525.4659748903, (
                910525.4659748903, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (274905341.6211932, 700406.0617141408, (
                0.0, 0.0, 630697.4326052476, 292461.96563088807, 119.82325090091051)),
            "claims_death": (4873612.38392188, 43950.5008873619, (
                2014.7264160880186, 36810.71508852643, 0.0, 0.0, 0.0)),
            "claims_lapse": (42654370.35738774, 240231.82918007334, (
                71772.21413936054, 162873.2124607279, 0.0, 0.0, 0.0)),
            "expenses": (1513821.3551234785, 2371.4307992893573, (
                2276.3136649372254, 2303.0298965243173, 1980.7811732014525,
                1338.098532572134, 0.814635315312299)),
            "claim_expenses": (692.12564052691, 4.0828358816997214, (
                1.9242497626855817, 3.588702523496568, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-164328021.79181483, 834460.2875047418, (
                834460.2875047418, -201990.54614830215, -632678.213778449,
                -293800.0641634602, -120.63788621622281)),
        },
        "result_pols": {
            "pols_if": (436.68568142028573, 0.9105254659748903, (
                0.9105254659748903, 0.6323482246578861, 0.5490110064484505,
                0.2545829898746444, 0.00010430402943182478)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (642.9032678867416, 0.9979474742380244, (
                0.9979474742380244, 0.9726967228969282, 0.8696267347407498,
                0.40325634933516047, 0.00016521630981840375)),
            "pols_death": (0.6327619949761443, 0.025899280104667688, (
                6.414165875618606e-05, 0.0001196234174498856, 0.0005617108751868605,
                0.0019711672450278828, 0.00010430402943182478)),
            "pols_lapse": (0.2777634709987451, 0.0023080637181595305, (
                0.0023080637181595305, 0.0005292874707469722, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.241713623609979, 1.0, (
                7.044466206940214e-05, 0.00018917332695067568, 0.0010231322661827802,
                0.007742729575131779, 1.0)),
            "lapse_rate_mth": (0.36799296615094157, 0.002535048613836688, (
                0.002535048613836688, 0.0008371773591205889, 0.0, 0.0, 0.0)),
            "credit_rate": (20.658, 0.035, (
                0.035, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (203925000000.0, 240000000.0, (
                30000000.0, 240000000.0, 240000000.0, 240000000.0, 240000000.0)),
            "av_pp": (51228877931.63714, 326721162.4641879, (
                30353157.08178642, 307179989.25575906, 0.0, 0.0, 0.0)),
            "cv_pp": (51223838494.13714, 326721162.4641879, (
                30028032.08178642, 307179989.25575906, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    31: {"rows": 911, "months": (0, 227, 455, 682, 910),
        "result_cf": {
            "pols_if": (409.42500244242547, 0.8491307340906212, (
                0.8491307340906212, 0.6174807927538014, 0.5394068767397338,
                0.2392344399975225, 0.00010430402943182478)),
            "premiums": (132359137.07359171, 849130.7340906212, (
                849130.7340906212, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (274905341.6211932, 700406.0617141408, (
                0.0, 0.0, 619664.3205573125, 274829.7307794665, 119.82325090091051)),
            "claims_death": (4778715.060742282, 43950.5008873619, (
                4271.8447506755965, 43611.289860196746, 0.0, 0.0, 0.0)),
            "claims_lapse": (39875394.73936239, 240231.82918007334, (
                93689.98953732576, 165616.4460509195, 0.0, 0.0, 0.0)),
            "expenses": (1372543.7040613014, 2246.504335800623, (
                2122.826835226553, 2204.7865630025985, 1870.559743656821,
                1208.5985497530392, 0.7676490521295533)),
            "claim_expenses": (632.5325977832327, 4.0828358816997214, (
                1.9536536562705, 4.0828358816997214, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-188573490.58436525, 749044.119313737, (
                749044.119313737, -211436.60531000054, -621534.8803009692,
                -276038.32932921953, -120.59089995304006)),
        },
        "result_pols": {
            "pols_if": (409.42500244242547, 0.8491307340906212, (
                0.8491307340906212, 0.6174807927538014, 0.5394068767397338,
                0.2392344399975225, 0.00010430402943182478)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (612.0002840834882, 0.9956947303662564, (
                0.9956947303662564, 0.9683012203178067, 0.854413910479453,
                0.3789444336251422, 0.00016521630981840375)),
            "pols_death": (0.6307755602180217, 0.025899280104667688, (
                6.512178854235e-05, 0.0001360945293899907, 0.0006721377978337051,
                0.0018523275739588951, 0.00010430402943182478)),
            "pols_lapse": (0.2183551738725984, 0.0014282493965212084, (
                0.0014282493965212084, 0.0005168270041266096, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.239453777110741, 1.0, (
                7.669229946327683e-05, 0.00022040285461033537, 0.001246068277616641,
                0.007742729575131779, 1.0)),
            "lapse_rate_mth": (0.30051829435053534, 0.001682142552739574, (
                0.001682142552739574, 0.0008371773591205889, 0.0, 0.0, 0.0)),
            "credit_rate": (19.5865, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (202530000000.0, 240000000.0, (
                61000000.0, 240000000.0, 240000000.0, 240000000.0, 240000000.0)),
            "av_pp": (49782306301.502716, 326721162.4641879, (
                64514099.15604942, 319884316.3046632, 0.0, 0.0, 0.0)),
            "cv_pp": (49782306301.502716, 326721162.4641879, (
                64514099.15604942, 319884316.3046632, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    32: {"rows": 872, "months": (0, 217, 435, 653, 871),
        "result_cf": {
            "pols_if": (370.35000809176086, 0.79269134812183, (
                0.79269134812183, 0.5925468801755405, 0.5106281006697693,
                0.21312189355238303, 0.00010119837695549227)),
            "premiums": (50024029.176650554, 382553.8524965402, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (77721488.39991733, 209399.6214537531, (
                0.0, 0.0, 181840.62918954517, 75895.19489193863, 36.037923714755195)),
            "claims_death": (1659607.3674993927, 14103.193784178067, (
                3409.701300672394, 14069.028487433514, 0.0, 0.0, 0.0)),
            "claims_lapse": (12571053.979114588, 78154.4367675071, (
                67301.96117907138, 45497.47964155713, 0.0, 0.0, 0.0)),
            "expenses": (1203057.0941357303, 2118.0780741605554, (
                1981.7283703045748, 2115.7571453093583, 1736.0396665030858,
                1034.8706996117312, 0.7018344203986365)),
            "claim_expenses": (660.6487314184201, 4.626009729139812, (
                2.0264681189204805, 4.600719973425474, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (31190894.804440673, 31190894.804440673, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-74322733.1171886, 30883793.64654786, (
                -72695.41731816727, -61686.86599427342, -183576.66885604826,
                -76930.06559155036, -36.73975813515383)),
        },
        "result_pols": {
            "pols_if": (370.35000809176086, 0.79269134812183, (
                0.79269134812183, 0.5925468801755405, 0.5106281006697693,
                0.21312189355238303, 0.00010119837695549227)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (573.2260350041205, 0.9925925709428522, (
                0.9925925709428522, 0.9617361703112275, 0.8336506278094119,
                0.34794246561603953, 0.00016521630981840375)),
            "pols_death": (0.6100383479283691, 0.029748770004070946, (
                6.754893729734935e-05, 0.00015335733244751582, 0.0007026657801439962,
                0.0018292057026654263, 0.00010119837695549227)),
            "pols_lapse": (0.18265300019346029, 0.001333306220922409, (
                0.001333306220922409, 0.0004959384450139229, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.236333465780454, 1.0, (
                8.52146771342932e-05, 0.000258810463067638, 0.0013760812991340243,
                0.008582908457576255, 1.0)),
            "lapse_rate_mth": (0.265122983232025, 0.001682142552739574, (
                0.001682142552739574, 0.0008371773591205889, 0.0, 0.0, 0.0)),
            "credit_rate": (18.748, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (97980000000.0, 120000000.0, (
                48000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (24414122945.60592, 162892867.42093006, (
                50403096.226437554, 160907386.20561105, 0.0, 0.0, 0.0)),
            "cv_pp": (24414122945.60592, 162892867.42093006, (
                50403096.226437554, 160907386.20561105, 0.0, 0.0, 0.0)),
            "loan_pp": (8192364044.050447, 70824713.46981397, (
                0.0, 69222728.19073561, 0.0, 0.0, 0.0)),
        },
    },
    33: {"rows": 792, "months": (0, 197, 395, 593, 791),
        "result_cf": {
            "pols_if": (310.64304177901727, 0.7050876037662894, (
                0.7050876037662894, 0.588016723547755, 0.4781230449759931,
                0.1756064633774514, 0.00010119837695549227)),
            "premiums": (27965690.264628943, 352543.8018831447, (
                352543.8018831447, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (77721488.39991733, 209399.6214537531, (
                0.0, 209399.6214537531, 170265.19929948507, 62535.51214361728,
                36.037923714755195)),
            "claims_death": (1275745.4836092973, 14103.193784178067, (
                3758.506653453142, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (7385496.107157147, 69837.76720867598, (
                39696.5089142361, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (915967.7308035757, 1852.018648261059, (
                1762.7190094157236, 1345.3682540676277, 1501.7371437937556,
                772.3206775403612, 0.6109890983796297)),
            "claim_expenses": (484.90999959394964, 4.626009729139812, (
                2.5205185174341778, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (31190894.804440673, 31190894.804440673, (
                31190894.804440673, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-90524387.17129867, 30883571.25765315, (
                -30883571.25765315, -210744.98970782073, -171766.93644327883,
                -63307.83282115764, -36.64891281313482)),
        },
        "result_pols": {
            "pols_if": (310.64304177901727, 0.7050876037662894, (
                0.7050876037662894, 0.588016723547755, 0.4781230449759931,
                0.1756064633774514, 0.00010119837695549227)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (494.1103831054535, 0.9848090623074408, (
                0.9848090623074408, 0.9434238705366579, 0.7805829254041716,
                0.2866948337742938, 0.00016521630981840375)),
            "pols_death": (0.6041803902008867, 0.029748770004070946, (
                8.40172839144726e-05, 0.0, 0.0008881335690182901, 0.0018526246452311712,
                0.00010119837695549227)),
            "pols_lapse": (0.10090721356540241, 0.0008873718120989745, (
                0.0008873718120989745, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.228461354638394, 1.0, (
                0.00011915864562883627, 0.0003980063030868397, 0.0018575418573745228,
                0.01054986593089735, 1.0)),
            "lapse_rate_mth": (0.15595951108140094, 0.0012586770182638762, (
                0.0012586770182638762, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (17.027999999999995, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (93255000000.0, 120000000.0, (
                78000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (19217775649.07101, 162892867.42093006, (
                88473814.141198, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (19217775649.07101, 162892867.42093006, (
                88473814.141198, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (8192364044.0504465, 70824713.46981397, (
                44236907.070599, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    34: {"rows": 772, "months": (0, 192, 385, 578, 771),
        "result_cf": {
            "pols_if": (296.72447537997465, 0.6858726011922802, (
                0.6858726011922802, 0.588016723547755, 0.46848385403183024,
                0.1665367384562106, 0.00010119837695549227)),
            "premiums": (21006407.065107662, 342936.3005961401, (
                342936.3005961401, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (77721488.39991733, 209399.6214537531, (
                0.0, 209399.6214537531, 166832.57084863077, 59305.677193109696,
                36.037923714755195)),
            "claims_death": (1191587.1009305217, 14103.193784178067, (
                4751.640833725997, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (6518634.147209597, 69837.76720867598, (
                47333.32692474997, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (852358.981647238, 1799.8486941222534, (
                1714.6815029807005, 1345.3682540676277, 1471.4613994449414,
                718.0704402628778, 0.599008919980029)),
            "claim_expenses": (433.9651889209217, 4.626009729139812, (
                2.599565202975963, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-65278095.52978594, 289134.05176948046, (
                289134.05176948046, -210744.98970782073, -168304.0322480757,
                -60023.74763337257, -36.636932634735224)),
        },
        "result_pols": {
            "pols_if": (296.72447537997465, 0.6858726011922802, (
                0.6858726011922802, 0.588016723547755, 0.46848385403183024,
                0.1665367384562106, 0.00010119837695549227)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (474.43667974868595, 0.9824083093150344, (
                0.9824083093150344, 0.9375252929888308, 0.764845997546821,
                0.2718876152433637, 0.00016521630981840375)),
            "pols_death": (0.6024822298451191, 0.029748770004070946, (
                8.66521734325321e-05, 0.0, 0.0009623799776353748, 0.0017569402632819364,
                0.00010119837695549227)),
            "pols_lapse": (0.08339037134716087, 0.0008631830134783058, (
                0.0008631830134783058, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.22602074221659, 1.0, (
                0.0001263385842821263, 0.0004355723393956179, 0.0020542436401020936,
                0.01054986593089735, 1.0)),
            "lapse_rate_mth": (0.1307859707161234, 0.0012586770182638762, (
                0.0012586770182638762, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (16.598, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (91600000000.0, 120000000.0, (
                88000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (17324850593.990223, 162892867.42093006, (
                101549546.76311024, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (17324850593.990223, 162892867.42093006, (
                101549546.76311024, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (7279562002.179476, 70824713.46981397, (
                47225183.42834439, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    35: {"rows": 648, "months": (0, 161, 323, 485, 647),
        "result_cf": {
            "pols_if": (218.25032271258252, 0.588016723547755, (
                0.588016723547755, 0.5405451704771805, 0.3945637158161615,
                0.1125777363136894, 0.00010119837695549227)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (77721488.39991733, 209399.6214537531, (
                209399.6214537531, 192494.44708588033, 140508.74647373942,
                40090.24645757798, 36.037923714755195)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (519410.0768685286, 1209.0313801015177, (
                980.0278725795918, 1165.4213609817643, 1100.4501155226642,
                414.29351170100074, 0.481760734427127)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-78240898.47678587, 210570.8454813157, (
                -210379.64932633267, -193659.8684468621, -141609.19658926208,
                -40504.53996927898, -36.51968444918232)),
        },
        "result_pols": {
            "pols_if": (218.25032271258252, 0.588016723547755, (
                0.588016723547755, 0.5405451704771805, 0.3945637158161615,
                0.1125777363136894, 0.00010119837695549227)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (353.82924152637725, 0.9599951708592694, (
                0.9599951708592694, 0.8824931885585229, 0.6441640970591241,
                0.18379423387034494, 0.00016521630981840375)),
            "pols_death": (0.588016723547755, 0.029748770004070946, (
                0.0, 0.0005015277211171121, 0.0013456835201817174, 0.00161975349337945,
                0.00010119837695549227)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.202944230212175, 1.0, (
                0.00028120701820633087, 0.0009278183369473281, 0.0034105607440314545,
                0.014387866965686169, 1.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (13.931999999999995, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (77760000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (162892867.42093006, 162892867.42093006, (
                162892867.42093006, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (162892867.42093006, 162892867.42093006, (
                162892867.42093006, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (70824713.46981397, 70824713.46981397, (
                70824713.46981397, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    36: {"rows": 647, "months": (0, 161, 323, 484, 646),
        "result_cf": {
            "pols_if": (217.6623059890348, 0.588016723547755, (
                0.588016723547755, 0.5400436427560634, 0.3932180322959798,
                0.1125777363136894, 0.00010119837695549227)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (77512088.77846357, 209399.6214537531, (
                209399.6214537531, 192315.84720811347, 140029.53285882305,
                40090.24645757798, 36.037923714755195)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (517584.3208719771, 1206.999982802966, (
                980.0278725795918, 1164.3400616727752, 1096.696963557898,
                414.29351170100074, 0.481760734427127)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-78029673.09933557, 210570.8454813157, (
                -210379.64932633267, -193480.18726978626, -141126.22982238093,
                -40504.53996927898, -36.51968444918232)),
        },
        "result_pols": {
            "pols_if": (217.6623059890348, 0.588016723547755, (
                0.588016723547755, 0.5400436427560634, 0.3932180322959798,
                0.1125777363136894, 0.00010119837695549227)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (352.8692463555181, 0.9597252134797797, (
                0.9597252134797797, 0.8816743951959471, 0.6419671362769799,
                0.18379423387034494, 0.00016521630981840375)),
            "pols_death": (0.588016723547755, 0.029748770004070946, (
                0.0, 0.000501062394500984, 0.0014850943156996532, 0.00161975349337945,
                0.00010119837695549227)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.20266302319397, 1.0, (
                0.00028120701820633087, 0.0009278183369473281, 0.0037767706303504234,
                0.014387866965686169, 1.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (13.910499999999995, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (77640000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    37: {"rows": 528, "months": (0, 131, 263, 395, 527),
        "result_cf": {
            "pols_if": (147.68831588685194, 0.5582679535436841, (
                0.5582679535436841, 0.4781230449759931, 0.2983952110508704,
                0.0689000683488858, 0.00010119837695549227)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (52593533.82546696, 198805.7370826034, (
                198805.7370826034, 170265.19929948507, 106262.018979109, 24536.118876596338,
                36.037923714755195)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (320458.96940992604, 991.8268371619923, (
                930.4465892394735, 971.3822064943968, 753.7792976168693, 216.40829267002934,
                0.3952115994338999)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-52913992.79487689, 199736.18367184285, (
                -199736.18367184285, -171236.58150597947, -107015.79827672587,
                -24752.527169266366, -36.433135314189094)),
        },
        "result_pols": {
            "pols_if": (147.68831588685194, 0.5582679535436841, (
                0.5582679535436841, 0.4781230449759931, 0.2983952110508704,
                0.0689000683488858, 0.00010119837695549227)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (241.11571043132366, 0.9114273761023372, (
                0.9114273761023372, 0.7805829254041716, 0.48715954860611005,
                0.11248614237998318, 0.00016521630981840375)),
            "pols_death": (0.5582679535436841, 0.001976764493697214, (
                0.0003877149943106728, 0.0008881335690182901, 0.0016972442124000842,
                0.0012197986419028167, 0.00010119837695549227)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.151039868759776, 1.0, (
                0.0006944962393947707, 0.0018575418573745228, 0.005687907009039539,
                0.01770388144937951, 1.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "credit_rate": (11.352, 0.0215, (
                0.0215, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (63360000000.0, 120000000.0, (
                120000000.0, 120000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    38: {"rows": 985, "months": (0, 246, 492, 738, 984),
        "result_cf": {
            "pols_if": (465.293670771203, 1.0, (
                0.0, 0.6549310468605144, 0.5601972498624694, 0.27369537600235627,
                0.00010430402943182478)),
            "premiums": (188227805.4023692, 1000000.0, (
                0.0, 654931.0468605144, 0.0, 0.0, 0.0)),
            "claims_annuity": (274905341.6211932, 700406.0617141408, (
                0.0, 0.0, 643548.0584011835, 314418.0516111786, 119.82325090091051)),
            "claims_death": (4903704.537317114, 43950.5008873619, (
                0.0, 28544.609620847823, 0.0, 0.0, 0.0)),
            "claims_lapse": (43871226.1088288, 240231.82918007334, (
                0.0, 234912.69995478957, 0.0, 0.0, 0.0)),
            "expenses": (1899248.7006117003, 202550.0, (
                0.0, 2432.982709069398, 2102.7941701452987, 1526.6050240048655,
                0.8817874639657729)),
            "claim_expenses": (750.8769513395894, 4.0828358816997214, (
                0.0, 3.004570022382003, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-137352466.44253296, 989047.5530399416, (
                0.0, 389037.75000578526, -645650.8525713288, -315944.6566351835,
                -120.70503836487629)),
        },
        "result_pols": {
            "pols_if": (465.293670771203, 1.0, (
                0.0, 0.6549310468605144, 0.5601972498624694, 0.27369537600235627,
                0.00010430402943182478)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (672.8737813563957, 1.0, (
                0.0, 0.9779001607561189, 0.8873456078050224, 0.4335301357367581,
                0.00016521630981840375)),
            "pols_death": (0.6347203720032336, 0.025899280104667688, (
                0.0, 0.0001001523340794001, 0.00047161496237480005, 0.001911905982859008,
                0.00010430402943182478)),
            "pols_lapse": (0.3652796279967655, 0.0033958248663317, (
                0.0, 0.0008242205977896, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.24376818831124, 1.0, (
                0.0, 0.00015292042507297765, 0.000841873041130814, 0.006985525333984999,
                1.0)),
            "lapse_rate_mth": (0.4595302388404616, 0.003396053198917559, (
                0.0, 0.0012586770182638762, 0.0, 0.0, 0.0)),
            "credit_rate": (21.708000000000002, 0.035, (
                0.0, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (204360000000.0, 240000000.0, (
                0.0, 233000000.0, 240000000.0, 240000000.0, 240000000.0)),
            "av_pp": (51662480565.61148, 326721162.4641879, (
                0.0, 283532139.10576147, 0.0, 0.0, 0.0)),
            "cv_pp": (51644013465.61148, 326721162.4641879, (
                0.0, 283532139.10576147, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    39: {"rows": 997, "months": (0, 249, 498, 747, 996),
        "result_cf": {
            "pols_if": (458.2507493286936, 1.0, (
                0.0, 0.6632834372730053, 0.5462709202837951, 0.2711896959075649,
                0.00010119837695549227)),
            "premiums": (92381987.99019685, 500000.0, (
                0.0, 331641.7186365027, 0.0, 0.0, 0.0)),
            "claims_annuity": (77721488.39991733, 209399.6214537531, (
                0.0, 0.0, 194533.45345088656, 96573.81736114963, 36.037923714755195)),
            "claims_death": (1826569.8248614436, 14103.193784178067, (
                0.0, 6390.466289662391, 0.0, 0.0, 0.0)),
            "claims_lapse": (16758897.407461554, 78154.4367675071, (
                0.0, 56189.5492844016, 0.0, 0.0, 0.0)),
            "expenses": (1924407.4354646802, 202601.0, (
                0.0, 2464.010741028487, 2050.5193604122132, 1542.8815402121431,
                0.8726428870707166)),
            "claim_expenses": (855.8285254645773, 4.626009729139812, (
                0.0, 2.8480626935723348, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (31190894.804440673, 31190894.804440673, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-37041125.710474305, 30884276.77081112, (
                0.0, 266594.8442587167, -196583.97281129877, -98116.69890136177,
                -36.91056660182591)),
        },
        "result_pols": {
            "pols_if": (458.2507493286936, 1.0, (
                0.0, 0.6632834372730053, 0.5462709202837951, 0.2711896959075649,
                0.00010119837695549227)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (672.8737813563957, 1.0, (
                0.0, 0.9792087026751928, 0.8918410386175052, 0.44274386770381174,
                0.00016521630981840375)),
            "pols_death": (0.616544341063241, 0.029748770004070946, (
                0.0, 9.493542311907783e-05, 0.00045989076094066217, 0.0018944024910779733,
                0.00010119837695549227)),
            "pols_lapse": (0.38345565893675815, 0.0033958248663317, (
                0.0, 0.000834740126055302, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (9.243768188311241, 1.0, (
                0.0, 0.0001431294945481998, 0.000841873041130814, 0.006985525333984999,
                1.0)),
            "lapse_rate_mth": (0.48973848727879465, 0.003396053198917559, (
                0.0, 0.0012586770182638762, 0.0, 0.0, 0.0)),
            "credit_rate": (20.898, 0.0215, (
                0.0, 0.0215, 0.0215, 0.0215, 0.0215)),
            "cum_prem_pp": (100452000000.0, 120000000.0, (
                0.0, 100000000.0, 120000000.0, 120000000.0, 120000000.0)),
            "av_pp": (26923189435.992577, 162892867.42093006, (
                0.0, 117864818.01289898, 0.0, 0.0, 0.0)),
            "cv_pp": (26923189435.992577, 162892867.42093006, (
                0.0, 117864818.01289898, 0.0, 0.0, 0.0)),
            "loan_pp": (8192364044.0504465, 70824713.46981397, (
                0.0, 51078758.39609737, 0.0, 0.0, 0.0)),
        },
    },
}
# END generated fingerprint: Pension_KR_SEC


# ---------------------------------------------------------------------------
# Compiled (KRLIB-SEC-PLAN.md KR2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_kr CI job, which sets KRLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_kr.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is
# Pension's own: the comparison on the splice grid (TestTheSplice, whose fixture builds
# it), at the contract's extremes, on points counting no policy, on keys written as floats,
# at a deduction and a claims total past the largest float, where the compensation shows
# and on tables that move every vector; the mortality array; the refusals; the deepest
# calls on a 1 MiB stack; a Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _pension_c4_also, the spec's c4_also,
# which the conventions' C4 passes on the committed points: every cell of a code at every
# code it takes, in every month of the frame and the month after it, the count at
# AFT_DECR and the fund at AFT_INT, which no swept cell reads outside the checks, among
# them, and the two charge schedules at every policy month of the premium term.
# TestTheSplice.test_the_c4_comparisons_ask_every_code_on_every_row, which needs no
# compiler, holds it to the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (kr_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _pension_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that (TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _PENSION_CODED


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


def _refused_code(parameter):
    """What a cell of a code refuses a code it does not take with, by its parameter's name:
    ``invalid timing``, the count's and the fund's, and ``invalid kind``, the claims'."""
    return f"ValueError: invalid {parameter}"


def _codes_taken(proj, width):
    """``({cell: codes}, lines)``: the codes each cell of :func:`_coded_cells` takes on
    point ``proj``, in modelx, and a line for each other raise.

    Each such cell is asked every code of the caches' inner width, ``width``, in the
    point's first month on the books, and the codes it takes are those it does not refuse
    by its parameter's message (:func:`_refused_code`).  A refused call caches nothing.
    Each reads its code before anything else, so the month asked is any.
    """
    taken, lines, t = {}, [], proj.t_entry()
    for cell, parameter in sorted(_coded_cells(proj).items()):
        codes = set()
        for code in range(width):
            try:
                proj.cells[cell](t, code)
            except Exception as err:            # a code the cell does not take
                if _raised(err) != _refused_code(parameter):
                    lines.append(f"{cell}{(t, code)} raised {_raised(err)}")
                continue
            codes.add(code)
        taken[cell] = codes
    return taken, lines


class _Asked:
    """A stand-in for a point, which records what :func:`_pension_c4_also` asks of each
    cell of a code and of each charge schedule, the arguments of each call, over the
    point's frame; its References and premium term are the point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.term = proj.premium_term_y()
        self.cells = {name: self._cell(name)
                      for name in (*_coded_cells(proj), "acq_charge_rate_pm",
                                   "maint_charge_rate_pm")}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months

    def premium_term_y(self):
        return self.term


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  A Pension row runs at most 1,572 months, and each month
# holds the count's four timings, the fund's three instants and the claims' four codes
# besides the cells Term's months hold, so a chunk holds ten, where Term's twenty of up to
# 972 months peaked at 1.2 GB here (KRLIB-SEC-PLAN.md §6.1, *Record — M2*).
C4_CHUNK = 10

# The contract's extremes (product-spec.md, held by proj_len() and Data), as (the S point
# it changes, its changes): the longest deferral, variant 17's, from issue_age_min, 0, to
# annuity_start_age_max, 80, with the three-year 납입유예, 전기납, and the loan and the
# dividends on, a cover to the terminal age, 120, 1,452 months, as long as any; the
# earliest 연금개시나이, variant 16's, from 0 to annuity_start_age_min, 55, its payout the
# longest, 65 years; and variant 22's, the female ratchet from 0 to 55 with a 20-year
# guarantee, which reads both tables to the terminal age.
EXTREMES = {
    31: (1, {"issue_age": 0, "premium_term_y": 80, "defer_gap_y": 0,
             "annuity_start_age": 80, "holiday_years": 3, "loan_on": 1, "par": 1,
             "div_rate": 0.002}),
    32: (1, {"issue_age": 0, "defer_gap_y": 35, "annuity_start_age": 55}),
    33: (2, {"issue_age": 0, "defer_gap_y": 35, "annuity_start_age": 55,
             "guar_term_y": 20, "mort_vintage": "ratchet"}),
}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, built by the generator.

    Each of :data:`EXTREMES` in a copy of S's table, its twin issued at the valuation date,
    the same issued ``future_horizon_mth``, 120 months, after it, and the same restated in
    payment in its last month, opened with S's state there; so ``t`` reaches 1,573, the
    policy month ``m`` 1,451, the attained age ``x`` 120, at both tables' codes, the
    furthest ``spec_sec.py`` sizes for.  S's tables serve.  Returns ``(rows,
    companions)``.
    """
    s_table = _s_table()
    rows = []
    for point_id, (base, changes) in EXTREMES.items():
        row = s_table.loc[[base]].assign(**changes, policy_id=f"KR-PEN-70{point_id}")
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("extremes_s"))
    try:
        last = {p: s.Projection[p].proj_len() - 1 for p in EXTREMES}
        spec = dataclasses.replace(SPEC, derived=tuple(last.items()),
                                   future=tuple((p, 120) for p in EXTREMES))
        sec_rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    return sec_rows, companions


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest covers, every cell compiled.

    The rows of :func:`_contract_extremes`, the longest deferral, from 0 to 80, the longest
    payout, from 0 with the 연금개시 at 55, and the female ratchet over both tables, issued
    now and 120 months on and in payment in their last month, read every cache as far as
    ``spec_sec.py`` sizes it for: ``t`` to 1,573, the roll-forward's month after the month
    after the 1,572-month frame; ``m`` to 1,451, the charge rates read at the frame's last
    policy month; ``x`` to 120, the terminal age the life factor reads its certain death
    at; ``table`` to 1, the revised table; and every timing, instant and kind.  modelx
    sweeps every row fully, with the also, and the compiled model must agree everywhere.  A
    cache one too small for the contract raises ``IndexError`` compiled where modelx reads
    on, and fails here, though the spec check passes it, which holds the caches to the spec
    and not the spec to the contract.
    """
    build = sec_build(SEC)
    rows, companions = _contract_extremes(tmp_path / "rows")
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows,
                           edits=companions)
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        reach = {}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _pension_c4_also(p)
            for name, cells, at in (("t", ("pols_if_at",), 0),
                                    ("m", ("acq_charge_rate_pm",), 0),
                                    ("table", ("omega_age",), 0),
                                    ("x", ("mort_rate_at_age",), 1)):
                for cell in cells:
                    reach.setdefault(name, set()).update(
                        args[at] for args in _cached_args(p.cells[cell]))
            del p
        assert {name: max(args) for name, args in reach.items()} == {
            "t": 1573, "m": 1451, "table": 1, "x": 120}, reach
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, also=_pension_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_counting_no_policy(sec_build,
                                                                            tmp_path):
    """C4 on points counting no policy: compiled, a point whose contracts are all gone
    projects modelx's zeros, in its deferral and in payment.

    The anchor in force 84 months and in payment 301 months, inside its 보증지급기간,
    ``policy_count`` 0 on both, which ``Data`` accepts.  modelx sweeps both fully, and the
    compiled model must agree everywhere: no ratio to the count, which is 0.
    """
    build = sec_build(SEC)
    committed = _committed()
    labels = [_label(committed, "derived", 1, 84), D301]
    rows = committed.loc[labels].assign(policy_count=0.0)
    folder = compiled_case(build, tmp_path / "none", model_points=rows)
    model = mx.read_model(folder, name=_name("none"))
    try:
        paying = _point(model, D301)
        assert paying.pols_if(0) == 0.0 and paying.annuity_pp(0) > 0.0
        del paying
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, also=_pension_c4_also)
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the ages, the terms, the holiday, the flags and the month.  And the assumption
# tables' keys: the mortality table's ages, the lapse table's and the ladder's years, the
# paths' months and the anchor table's terminal ages; the pricing, expense and tax tables
# are keyed by text.
FLOAT_COLUMNS = ("issue_age", "premium_term_y", "defer_gap_y", "annuity_start_age",
                 "payout_term_y", "guar_term_y", "holiday_years", "min_fund_on", "loan_on",
                 "par", "duration_mth")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              LAPSE: lambda t: t.assign(from_year=t["from_year"].astype(float)),
              LADDERS: lambda t: t.assign(from_year=t["from_year"].astype(float)),
              PATHS: lambda t: t.assign(from_mth=t["from_mth"].astype(float)),
              ANCHOR: lambda t: t.assign(value=t["value"].astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 60.0 as 60, as modelx does.

    The committed table with its labels written ``1.0`` to ``39.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), and the assumption tables' keys as floats
    (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first, in seconds, modelx's
    ``Data`` on the floats is held to its ``Data`` on the same rows as written: every array
    of the same dtype and values, and every count and item of the same type, so that a key
    read as a float fails here, naming its cell, and not in the compiled sweep.  Then
    modelx sweeps every point, and the compiled model must agree everywhere, every ``Data``
    array included, in dtype and shape.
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
    found = compiled_mismatches(build, folder, also=_pension_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_past_the_largest_float(
        sec_build, tmp_path):
    """C4 where a sum and the claims total pass the largest float: compiled, the cap, the
    limit's residual and the claims total are modelx's, no sum's carried error, NaN, added
    back.

    The twin of S point 1 on the tables of :data:`DEDUCTION_PAST`, whose 주6 deduction sums
    to an infinity (:func:`test_the_cap_is_s_cap_at_an_infinite_total`); the same at
    :data:`LOADING_PAST_PREMIUM` on :data:`LOADING_PAST`'s tables, whose loading does, and
    the committed point :func:`_instalments_past` strikes, whose payment years' instalments
    do (:func:`test_the_loading_and_the_instalments_are_s_at_an_infinite_total`); and the
    twin of S point 1 at :data:`INFINITE_COUNT`, whose death claim passes it
    (:func:`test_the_all_total_is_s_total_at_an_infinite_total`), go beside the build, each
    with its own tables.  modelx sweeps each row fully, the cap, the residual and the total
    in every month among it, and the compiled model must agree everywhere, NaN with NaN, so
    that a compiled loop whose finite guard compiled otherwise than modelx runs it parts
    here (Term's C step's review, finding 3; M20's review, finding 3).
    """
    build = sec_build(SEC)
    committed = _committed()
    twin = committed.loc[[T1]]
    for case, table, edits in (("deduction", twin, DEDUCTION_PAST),
                               ("loading", twin.assign(premium_pp=LOADING_PAST_PREMIUM),
                                LOADING_PAST),
                               ("instalments", _instalments_past(committed).loc[[C421]], {}),
                               ("counted", twin.assign(policy_count=INFINITE_COUNT), {})):
        folder = compiled_case(build, tmp_path / case, model_points=table, edits=edits)
        found = compiled_mismatches(build, folder, also=_pension_c4_also)
        assert not found, f"{case}: {_mismatch_lines(found)}"


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_the_compensation_shows(
        sec_build, tmp_path):
    """C4 where a compensated total parts from a plain one: compiled, the 주6 deduction,
    the loading and the payment year's instalments are modelx's, summed as ``sum`` sums
    them.

    The twins of S points 3 and 6, whose deductions a plain total parts from, of the anchor,
    whose instalments one parts from in payment, and of :data:`LOADING_TWIN`, whose loading
    one parts from (:func:`test_the_sums_are_s_sums_bit_for_bit`), built by the generator
    from S, go beside the build; and, on its own pricing table, :data:`ORDER_ROW`, whose
    deduction's order shows, the deduction reversed giving another cap.  modelx sweeps
    them fully, and the compiled model must agree everywhere, so that a compiled loop that
    added otherwise than modelx's, in another order among them, parts here.
    """
    build = sec_build(SEC)
    spec = dataclasses.replace(SPEC, derived=(), future=())
    for case, table, edits in (("compensated", _sum_table().loc[[1, 3, 6, LOADING_TWIN]],
                                {}),
                               ("order", _order_table(), ORDER_EDITS)):
        s = mx.read_model(temp_inputs(tmp_path / case / "s", model_path(TWIN),
                                      model_points=table, edits=edits),
                          name=_name(f"{case}_s"))
        try:
            rows, companions = build_sec_table(spec, s)
        finally:
            _release_all(s)
            s.close()
        folder = compiled_case(build, tmp_path / case / "sec", model_points=rows,
                               edits={**edits, **companions})
        found = compiled_mismatches(build, folder, also=_pension_c4_also)
        assert not found, f"{case}: {_mismatch_lines(found)}"


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_tables_that_move_every_vector(
        sec_build, tmp_path):
    """C4 on tables whose values differ wherever a reader could take one for another:
    compiled, every vector is read as modelx reads it.

    The twins of :data:`APART_TWINS`, built by the generator from S on
    :data:`APART_EDITS`' tables, go beside the build with those tables, each table and sex,
    basis, form and vintage among them (:func:`test_each_table_vector_is_s_reading_on_
    tables_that_move_it`).  modelx sweeps them fully, and the compiled model must agree
    everywhere.
    """
    build = sec_build(SEC)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table_with_variants().loc[
                                      list(APART_TWINS)], edits=APART_EDITS),
                      name=_name("apart_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=(), future=())
        rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    folder = compiled_case(build, tmp_path / "apart", model_points=rows,
                           edits={**APART_EDITS, **companions})
    found = compiled_mismatches(build, folder, also=_pension_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_mortality_array_is_held_from_the_table_s_first_age(sec_build,
                                                                         tmp_path):
    """Compiled, ``Data.mort_rate_array()`` asked directly on the table moved whole by
    ``2**40`` is modelx's, the shipped table's array, and ``Data.mort_age_first()`` the
    shipped first ages moved, where an array padded from age 0 raised ``MemoryError``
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
                        "data": ["mort_age_first", "mort_rate_array"]})
    assert got["exit"] == 0, got["stderr"]
    assert all(got["compiled"].values()), got["compiled"]
    model = mx.read_model(model_path(SEC), name=_name("shipped_mortality"))
    try:
        shipped = model.Data
        kind, first = got["data"]["mort_age_first"]
        assert kind == "ok", first
        np.testing.assert_array_equal(first, shipped.mort_age_first() + MOVED_AGES)
        kind, array = got["data"]["mort_rate_array"]
        assert kind == "ok", array
        np.testing.assert_array_equal(array, shipped.mort_rate_array())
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
    assert want[1] == ("raised", "ValueError: " + MOVED_REFUSAL.format(_committed().index[0])
                       ), want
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
              "mort_anchor_file": ANCHOR, "lapse_table_file": LAPSE,
              "decl_rate_file": PATHS, "guar_rate_file": LADDERS,
              "pricing_table_file": PRICING, "expense_table_file": EXPENSE,
              "tax_table_file": TAX}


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
# the refusal test cannot set compiled: a bound is truncated as it is set, 54.5 to 54, and
# a NaN or an infinity cannot be set at all, which raises as it is set.  The Projection
# and Data docstrings and model-sec.md say to set each whole; the refusal test holds what
# the compiled model does with each such value (UNHELD), and compares every other case.
INT_REFERENCES = (*_BOUNDS, "Data.future_horizon_mth", "Data.read_last_mth",
                  "Data.holiday_max_years_max")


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
# engines, as (call, arguments), on the anchor's twin: an instant, 4 and 6, which the count
# refuses, in the frame's first month and in the cache's last, and the count's timings, 0
# to 3, which the fund refuses, ValueError("invalid timing"); and the codes past the
# claims' total, 4 to 6, which the claims refuse, ValueError("invalid kind").  Every other
# code inside the width is one the cell takes.  The tables' cache holds the two codes, each
# one a cell takes.
CODES_IN_CACHE = [("pols_if_at", (0, 4)), ("pols_if_at", (0, 6)), ("pols_if_at", (1573, 5)),
                  *[("av_pp_at", (0, code)) for code in range(4)],
                  *[("claims", (0, code)) for code in range(4, 7)]]

# Projection's idx past the extract's last row, 39, and -1, beside the last row, 38, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(39, "point_id", ()), (39, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (38, "point_id", ()),
             (38, "proj_len", ()), (38, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (call, arguments, what modelx does), on the extract's first row, the anchor's
# twin: a month either side of the t cache, the count at the month past it; a code past
# the codes' width in the count, the fund and the claims; a policy month past the m cache
# in each charge schedule; a table code past the table cache, in each cell of a table; and
# an attained age past the x cache, in each mortality reader.  And each cell inside its
# cache that reads past another's (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*;
# Term's C step's review, finding 7; WholeLife's M4, every cell called at its cache's last
# argument): the roll-forward's residual at 1,573, the t cache's last month, which reads
# the count at 1,574, past it; and the claims of a death or a surrender there, their total,
# net_cf and the ledger's residual, which read the benefits at 1,574.  modelx answers a
# month outside cover with zero, the residuals there among them, refuses a code and a table
# it does not hold, and answers an age at or past the terminal age with the certain death,
# and the law at any age.  None is a number modelx computes.
COMPILED_ONLY = [
    ("net_cf", (1574,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("pols_if_at", (1574, 0), ("ok", 0.0)),
    ("check_pols_roll_fwd_resid", (1573,), ("ok", 0.0)),
    ("claims", (1573, 1), ("ok", 0.0)), ("claims", (1573, 2), ("ok", 0.0)),
    ("claims", (1573, 3), ("ok", 0.0)), ("net_cf", (1573,), ("ok", 0.0)),
    ("check_net_cf_resid", (1573,), ("ok", 0.0)),
    ("pols_if_at", (0, 7), ("raised", "ValueError: invalid timing")),
    ("av_pp_at", (0, 7), ("raised", "ValueError: invalid timing")),
    ("claims", (0, 7), ("raised", "ValueError: invalid kind")),
    ("acq_charge_rate_pm", (1452,), ("ok", 0.0)), ("maint_charge_rate_pm", (1452,), None),
    ("omega_age", (2,), ("raised", "ValueError: invalid table")),
    ("mort_row", (2,), ("raised", "ValueError: invalid table")),
    ("annuity_due_factor_on", (2,), ("raised", "ValueError: invalid table")),
    ("mort_rate_at_age", (2, 60), ("raised", "ValueError: invalid table")),
    ("mort_rate_law", (2, 60), ("raised", "ValueError: invalid table")),
    ("mort_rate_at_age", (0, 121), ("ok", 1.0)), ("mort_rate_law", (0, 121), None),
]

# The point the extract's refusals are read on: the anchor paid up in force at 300, and
# the future point issued 13 months on.
PAID, FUTURE = D300, F13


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

    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, ref, value, _ in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            calls = [(at(p), "result_cf", ()) for p in (T1, PAID, D301, FUTURE)]
            if ref.endswith("_tol"):
                calls += [(at(T1), check, ()) for check in CHECK_CELLS]
            cases.append((case, extract(), None, {ref: value}, calls, ()))
    for case, file, edit, cell, _, point in UNREADABLE:
        cases.append((case, extract(), {file: edit}, {}, [(at(T1), "result_cf", ())],
                      (cell,)))
    for case, edits, _ in JOINS:
        cases.append((case, extract(), edits, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, refs, edits, point, _, _ in NOT_ISSUED:
        if _held_compiled(refs):
            cases.append((case, extract(edit), edits, refs,
                          [(at(point), cell, ()) for cell in ("result_cf", "proj_len")],
                          ()))
    for case, edits, edit, _, _, point in ZERO_DIVISORS:
        cases.append((case, extract(edit), edits, {}, [(at(T1), "result_cf", ())],
                      ("model_point_table",)))
    moved = _label(committed, "derived", 1, 965)
    cases.append(("past its frame", extract(_set("duration_mth", [moved], 972)), None, {},
                  [(at(moved), "result_cf", ()), (at(moved), "proj_len", ())], ()))
    cut = {MORT: _dropped(lambda t: (t["sex"] == "M") & (t["age"] < 41))}
    cases.append(("an age below the mortality table's first", extract(), cut, {},
                  [(at(T1), "result_cf", ()),
                   *[(at(T1), "mort_rate_at_age", (code, age))
                     for code in (0, 1) for age in (0, 40)]], ()))
    late = {PATHS: _written("from_mth", 6, _keys(decl_path_id="base", from_mth=0))}
    cases.append(("a path starting after month 0", extract(), late, {},
                  [(at(T1), "result_cf", ()), (at(T1), "decl_rate", (0,))], ()))
    cases.append(("the survival to the switch underflowing to 0",
                  extract(_set("lives_if_init", [D12], math.nextafter(0.0, 1.0))),
                  {MORT: _issue_rate_at_50(_MORT_EDGE)}, {},
                  [(at(D12), "result_cf", ())], ()))
    nine = _label(committed, "twin", 9, 0)
    cases.append(("the ratchet's survival to the switch at 0",
                  committed.loc[[nine]].rename(index=relabel),
                  {MORT: _issue_rate_at_50(1.0)}, {}, [(0, "result_cf", ())], ()))
    cases.append(("the certain factor's divisor at 0 on a life point",
                  committed.loc[[T1]].rename(index=relabel),
                  {PATHS: _all_paths(_CERTAIN_PAST), LADDERS: _all_ladders(0.0)}, {},
                  [(0, "annuity_due_certain_factor", ())], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), None, {},
                          [(at(NOT_HELD_POINT), cell, args)], ("point_id",)))
    cases.append(("a code no cell takes, inside the caches", extract(), None, {},
                  [(0, cell, args) for cell, args in CODES_IN_CACHE], ()))
    for case, edits, s_point, cell, args, report in OVERFLOWS:
        sec_edits = {f: e for f, e in edits.items() if f != "decl_rate_table.csv"}
        cases.append((case, extract(), sec_edits, {},
                      [(at(_label(committed, "twin", s_point, 0)), cell, args),
                       (at(_label(committed, "twin", s_point, 0)), report, ())], ()))
    for horizon, kind in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), None,
                          {"Data.future_horizon_mth": horizon},
                          [(at(FUTURE), "result_cf", ())], ("model_point_table",)))
    for bound, years, kind in HOLIDAY_BOUNDS:
        refs = {"Data.holiday_max_years_max": bound}
        if kind is not None and _held_compiled(refs):
            edits = ({PRICING: _pricing_item("holiday_max_years", years)}
                     if years is not None else None)
            cases.append((f"holiday_max_years_max at {bound!r} beside "
                          f"{years if years is not None else 3}", extract(), edits, refs,
                          [(at(T1), "result_cf", ())], ("pricing_values",)))
    cases.append(("read_last_mth at 59", extract(), None, {"Data.read_last_mth": 59},
                  [(at(F13), "result_cf", ()), (at(F13), "proj_len", ())], ()))
    for last, kind in READ_LAST:
        if _held_compiled({"Data.read_last_mth": last}):
            cases.append((f"read_last_mth at {last!r}", extract(), None,
                          {"Data.read_last_mth": last}, [(0, "result_cf", ())],
                          ("model_point_table", "decl_path_last")))
    return cases


def _accepted_cases():
    """The edges the compiled model must accept as modelx does, beside the refusals, in
    the refusal cases' form: the law at its domain's edge, :data:`TABLE_EDGES`' case, at
    which both engines read the table and project the anchor's twin, the law's rate at the
    oldest age the check reads 1.0 and ``check_mort_law`` False, the law off the file's
    rates (M20's review, finding 6); and ``Data.holiday_max_years_max`` written as the
    float 3.0, a whole float the compiled int holds as 3, at which the shipped tables are
    read and the anchor's twin projects."""
    committed = _committed()
    extract = committed.rename(index=dict(zip(committed.index, EXTRACT_LABELS)))
    anchor = list(committed.index).index(T1)
    calls = [(anchor, "proj_len", ()), (anchor, "check_mort_law", ()),
             (anchor, "net_cf", (0,)), (anchor, "mort_rate_law", (0, 119)),
             (anchor, "mort_rate_law", (0, 118))]
    law = {ANCHOR: _written("value", _LAW_EDGE, _item_of("annuitant_issue", "M", "law_c"))}
    return [("the law at its domain's edge", extract, law, {}, calls, ()),
            ("holiday_max_years_max at 3.0", extract, None,
             {"Data.holiday_max_years_max": 3.0}, calls[:3], ())]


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
    the mortality and path readers and the table's row among them, names that row's label,
    the References held alike on every point among them.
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
                kept = {ref: (model.Data if ref.startswith("Data.") else model.Projection)
                        for ref in refs}
                kept = {ref: getattr(space, ref.removeprefix("Data."))
                        for ref, space in kept.items()}
                for ref, value in refs.items():
                    _set_reference(model, ref, value)
                for idx, cell, args in calls:
                    did, text = _did(lambda: model.Projection[idx].cells[cell](*args))
                    if did == "raised" and NAMED.search(text):
                        named.append((case, idx, list(table.index), text))
                for ref, value in kept.items():
                    _set_reference(model, ref, value)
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
# what the compiled model does as it is set): each bound of NONFINITE_DOMAINS, Data's
# horizon, the longest 납입유예, holiday_max_years_max, and the paths' last month,
# read_last_mth, at NaN and at either infinity, which modelx refuses by name and a C long
# long cannot hold, so that each raises as it is set, before anything computes; and each
# bound at a value that is not whole, the horizon at 24.5 and -0.5, the longest 납입유예 at
# 2.5 and -0.5 and the paths' last month at 2.5 and -0.5 (READ_LAST), which modelx refuses
# by name and the compiled model truncates toward 0 as it is set, 24.5 to 24 and -0.5 to 0.
# The refusal test holds it to every value of an int Reference its cases leave out, and to
# no other.
UNHELD = [
    *[(ref, value, ("raised", "ValueError: cannot convert float NaN to integer"
                    if math.isnan(value) else
                    "OverflowError: cannot convert float infinity to integer"))
      for ref in (*_BOUNDS, "Data.future_horizon_mth")
      for value in (math.nan, math.inf, -math.inf)],
    *[(ref, half, ("ok", int(half)))
      for ref, half in zip(_BOUNDS, (0.5, 54.5, 80.5, 119.5))],
    ("Data.future_horizon_mth", 24.5, ("ok", 24)),
    ("Data.future_horizon_mth", -0.5, ("ok", 0)),
    *[("Data.holiday_max_years_max", value,
       ("raised", "ValueError: cannot convert float NaN to integer" if math.isnan(value)
        else "OverflowError: cannot convert float infinity to integer"))
      for value in (math.nan, math.inf, -math.inf)],
    ("Data.holiday_max_years_max", 2.5, ("ok", 2)),
    ("Data.holiday_max_years_max", -0.5, ("ok", 0)),
    *[("Data.read_last_mth", value,
       ("raised", "ValueError: cannot convert float NaN to integer" if math.isnan(value)
        else "OverflowError: cannot convert float infinity to integer"))
      for value in (math.nan, math.inf, -math.inf)],
    ("Data.read_last_mth", 2.5, ("ok", 2)),
    ("Data.read_last_mth", -0.5, ("ok", 0)),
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
    the anchor's twin, of the anchor at its 연금개시일 and in payment and of the point
    issued later, and under a tolerance by each check of the anchor's twin, the bounds not
    finite or not whole held by :data:`UNHELD` instead; every case of :data:`UNREADABLE`, by
    a projection and by the ``Data`` cell that checks the table, so that a compiled ``Data``
    cell refuses each value its modelx cell refuses; every join of :data:`JOINS`; every
    case of :data:`NOT_ISSUED`, by ``result_cf`` and ``proj_len``, each bound written as a
    float or an int among them; every zero divisor of :data:`ZERO_DIVISORS` the tables
    decide; a point past its frame; an age below the mortality table's first, by a report
    and by the reader at both tables' codes; a path starting after month 0, by a report
    and by its reader; the survival to the switch the projection takes to 0, underflowing
    and on the ratchet, each raising ``Pension_KR_S``'s own ``ZeroDivisionError``, and the
    certain factor's divisor at 0 on a life point, which ``Data`` holds only on the certain
    form and C4's full sweep asks on every point, raising it too, where a compiled
    division words it otherwise; a label the vectors cannot hold, by ``Data.point_id``
    (:data:`NOT_HELD`); the codes of :data:`CODES_IN_CACHE`, inside the caches, which the
    count, the fund and the claims refuse by their own formulas; ``Data``'s
    ``future_horizon_mth`` below the future point, at 0 and below 0 (:data:`HORIZONS`), by
    a projection and by the ``Data`` cell that reads it, a ``Data`` Reference set as a
    ``Projection`` one is; ``read_last_mth`` below the hybrid path's move, by the frame
    that reads it, and below 0, in both of its forms, by the table (:data:`READ_LAST`);
    and ``Data``'s ``holiday_max_years_max``
    below the pricing table's ``holiday_max_years``, in both of its forms, and negative
    (:data:`HOLIDAY_BOUNDS`), by a projection and by the reader that holds the table to it.

    And each power of :data:`OVERFLOWS` past the largest float: compiled, each calls
    Python's own power where C's gives an infinity, so that it raises the platform's
    ``OverflowError`` as modelx does, where it would carry an infinity on.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, a code past its cache, a policy month past the ``m``
    cache, a table past the ``table`` cache, an age past the ``x`` cache, the
    roll-forward's residual and the claims, the cash flow and the ledger in the ``t``
    cache's last month, which read the month after, past it, each raising ``IndexError``
    compiled, beside what modelx does.  And ``Projection``'s ``idx`` at the table's edges
    (:data:`IDX_EDGES`): one past the last row raises ``IndexError`` in both engines,
    compared by its type, the words being each engine's own, and ``-1`` is the last row in
    both, its every outcome the last row's and modelx's, which a build without bounds
    checks, or without Python's negative indices, would part from.

    And the int References of :data:`UNHELD`, set as the compiled model cannot hold them:
    NaN and the infinities, on which it raises as each is set, and a bound or the horizon
    that is not whole, which it truncates, as the Projection and ``Data`` docstrings say:
    every value of an int Reference the cases above leave out, the horizons of
    :data:`HORIZONS`, the holiday bounds of :data:`HOLIDAY_BOUNDS` and the paths' last
    months of :data:`READ_LAST` among them, and no other.

    And the edges both engines accept (:func:`_accepted_cases`): the law at its domain's
    edge, the anchor's twin projected and its law's rate read at the oldest age the check
    reads, and the holiday bound written as a whole float; at each, every call returns in
    modelx and compiled alike.

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the nine files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    extract = _extract()
    assert len(extract) == 39
    cases.append(("compiled only", extract, None, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    cases.append((IDX_CASE, extract, None, {}, IDX_EDGES, ()))
    accepted = _accepted_cases()
    cases += accepted
    accepted = {case for case, *_ in accepted}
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
                          errors="replace",
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                          timeout=1800)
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
            if case in accepted:
                if modelx_did[0] != "ok" or compiled_did != modelx_did:
                    found.append(f"{where}: compiled {compiled_did}, modelx {modelx_did}, "
                                 f"where both must accept")
                continue
            if case == IDX_CASE:
                edges[idx, cell, args] = (modelx_did, compiled_did)
                if idx == 39:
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
        if idx == -1 and outcomes != edges[38, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[38, cell, args]}")
    assert edges[-1, "point_id", ()][0] == ("ok", EXTRACT_LABELS[-1]), edges
    assert not found, "\n".join(found[:40])
    assert refused == sum(len(calls) + len(data) for *_, calls, data in cases[:plain])
    unheld = {(ref, repr(value))
              for refs in (*({ref: value} for _, ref, value, _ in NONFINITE_DOMAINS),
                           *(refs for _, _, refs, *_ in NOT_ISSUED),
                           *({"Data.future_horizon_mth": horizon}
                             for horizon, kind in HORIZONS if kind is not None),
                           *({"Data.holiday_max_years_max": bound}
                             for bound, _, kind in HOLIDAY_BOUNDS if kind is not None),
                           *({"Data.read_last_mth": last} for last, _ in READ_LAST))
              for ref, value in refs.items() if not _held_compiled({ref: value})}
    assert unheld == {(ref, repr(value)) for ref, value, _ in UNHELD}, unheld
    done = subprocess.run([sys.executable, "-P", "-c", UNHELD_CHILD, str(root / "base"),
                           build.package.name,
                           pickle.dumps([(ref, value) for ref, value, _ in UNHELD]).hex()],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace",
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                          timeout=300)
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
# arguments after t, the month it is called at): at the frame's closing time the
# dividends, the survival and the premiums paid, whose chains run the frame's length,
# 1,452 months, which measured 270, 252 and 234 KiB here at the C step (M20) on the issue
# vintage, and the dividends 276 KiB on the ratchet one, the deepest of the contract, the
# chain's first month comparing the two vintages' annuity factors at its foot (M20's
# review, finding 9); in the frame's last month the count's head and the claims' total,
# net_cf and the two residuals over it, which read the count's chain over the deferral,
# 996 months, before the payout's closed form, 260 and 254 KiB; and the fund, the loan
# and the dividends at the 연금개시일, which the strike reads, and net_cf there, 192, 178,
# 192 and 254 KiB (KRLIB-SEC-PLAN.md §6.8, *C*, *The stack*: the survival estimated at 314
# to 342 KiB against §8's K22 rule of 320, measured at 252).  Each runs on the longest
# cover on both vintages a chain's foot reads otherwise, issue and ratchet
# (:data:`STACK_VINTAGES`).
STACK_HEADS = (("div_acc_pp", (), "closing"), ("lives_if", (), "closing"),
               ("cum_prem_pp", (), "closing"), ("pols_if_at", ("BEF_NB",), "last"),
               ("claims", ("ALL",), "last"), ("net_cf", (), "last"),
               ("check_net_cf_resid", (), "last"),
               ("check_pols_roll_fwd_resid", (), "last"), ("av_pp", (), "switch"),
               ("loan_pp", (), "switch"), ("div_acc_pp", (), "switch"),
               ("net_cf", (), "switch"))
STACK_VINTAGES = ("issue", "ratchet")


def _stack_month(p, when):
    """The month a stack head is called at on ``p``: the frame's closing time,
    ``proj_len()``, or :func:`_head_month`'s."""
    return p.proj_len() if when == "closing" else _head_month(p, when)


def _stack_rows():
    """The longest cover, and each stack head on a row of its own.

    The rows of :func:`_longest_rows`, from issue age 0 to the 연금개시 at 80 with the
    three-year 납입유예, the loan and the dividends on, now and 120 months on, each on each
    vintage of :data:`STACK_VINTAGES`, the issue table's and the ratchet's, copied once for
    each of :data:`STACK_HEADS` under a label of its own, so that each head runs cold on an
    ItemSpace of its own.  Returns ``(rows, heads)``, each head ``(label, cell, its
    arguments after t, when, the row's proj_len(), its t_entry(), its vintage)``.
    """
    rows, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for vintage in STACK_VINTAGES:
        for label, months, entry in frames:
            for cell, extra, when in STACK_HEADS:
                top += 1
                row = rows.loc[[label]].assign(mort_vintage=vintage)
                row.index = pd.Index([top], name="point_id")
                copies.append(row)
                heads.append((top, cell, extra, when, months, entry, vintage))
    return pd.concat(copies), heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_stack_rows`: the longest cover, from issue age 0 to the 연금개시
    at 80 with the three-year 납입유예, projected to the terminal age, 1,452 months, the
    loan and the dividends on, issued now and 120 months on, each on the issue vintage and
    on the ratchet, whose chains' first month compares the two vintages' annuity factors at
    their foot, the dividends at the closing time there the deepest cold call the contract
    allows, 276 KiB with gcc (M20's review, finding 9).  Each chain head of
    :data:`STACK_HEADS`, cold, on a row of its own, runs its chain one cell a month back to
    its base, as many cells deep and at most :data:`CHAIN_OVERHEAD` more in modelx on a
    model just read (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`):
    the dividends', the survival's and the premiums paid's at the closing time, which run
    the frame's length; the count's, the claims' total, the cash flow and the residuals in
    the last month, which run the deferral's, 996 months; and the fund's, the loan's and the
    dividends' over the deferral, and the cash flow at the 연금개시일 over them.  Compiled each runs on the C stack, which
    the interpreter's recursion limit does not count.  1 MiB is the stack MSVC gives an
    executable's main thread unless the executable asks for more: a host that embeds
    Python, where python.exe itself asks for 2,000,000 bytes.  A thread whose stack is
    reserved at 1 MiB stands in for it on every platform (``kr_sec_support.run_compiled``),
    and in one each call runs cold and returns modelx's number, identically on x86-64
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
        for label, cell, extra, when, months, entry, vintage in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
            assert proj.mort_vintage() == vintage, (label, vintage)
            args = _head_args(proj, _stack_month(proj, when), extra)
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            del proj
    finally:
        _release_all(model)
        model.close()
    assert set(STACK_VINTAGES) == {"issue", "ratchet"}, STACK_VINTAGES
    assert ({(cell, when, vintage) for _, cell, _, when, _, _, vintage in heads}
            == {(cell, when, vintage) for cell, _, when in STACK_HEADS
                for vintage in STACK_VINTAGES}), heads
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
# check_pols_roll_fwd(), before roll_fwd_tol is set to -1 and after.  The tolerance is the
# one Projection Reference that moves a value of a frame it accepts, the bounds refusing or
# accepting a point and the codes naming what they name; at -1 no residual is within it.
# The positions are the anchor in force 84 months and the anchor at its 연금개시일.
STALE_CHILD = """\
import json, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
before, after = (int(a) for a in sys.argv[3:5])
p = model.Projection
early = p[before]
values = [p.check_pols_roll_fwd(), early.check_pols_roll_fwd()]
p.roll_fwd_tol = -1.0
values += [p.check_pols_roll_fwd(), early.check_pols_roll_fwd(),
           p[after].check_pols_roll_fwd()]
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
    imported.  This holds the compiled model to what they say, on ``roll_fwd_tol``, which
    at -1 fails every check of the count's roll-forward, no residual's magnitude being
    below it: the base ``Projection``, the anchor's twin at ``idx`` 0, the anchor in force
    84 months, made before, and the anchor at its 연금개시일, made after, so that a
    modelx-cython that began to clear caches would be seen here, and the advice changed
    with it.
    """
    build = sec_build(SEC)
    committed = _committed()
    before, after = (list(committed.index).index(label)
                     for label in (_label(committed, "derived", 1, 84), D300))
    folder = compiled_case(build, tmp_path / "stale")
    child = tmp_path / "stale_child.py"
    child.write_text(STALE_CHILD, encoding="utf-8")
    done = subprocess.run([sys.executable, "-P", str(child), str(folder.parent),
                           build.package.name, str(before), str(after)],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace",
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                          timeout=300)
    assert done.returncode == 0, done.stderr
    base, early, base_after, early_after, late = json.loads(done.stdout.splitlines()[-1])
    model = mx.read_model(folder, name=_name("stale"))
    try:
        p = model.Projection
        keys = point_keys(model)
        was = (p.check_pols_roll_fwd(),
               projection(model, keys[before]).check_pols_roll_fwd())
        p.roll_fwd_tol = -1.0
        fresh = (p.check_pols_roll_fwd(),
                 projection(model, keys[before]).check_pols_roll_fwd(),
                 projection(model, keys[after]).check_pols_roll_fwd())
    finally:
        _release_all(model)
        model.close()
    assert was == (True, True) and fresh == (False, False, False), (was, fresh)
    assert (base, early) == was, (base, early, was)
    assert (base_after, early_after) == (base, early), "the compiled model cleared a cache"
    assert late is False, late


@pytest.mark.cython
def test_run_sec_prints_the_compiled_model_as_it_prints_modelx(sec_build, tmp_path):
    """``run_sec.py --cython`` prints, for a point and for the block, what modelx prints.

    Each run in an interpreter of its own, as a user runs it.  With ``--build`` it runs the
    session's build, so nothing is built in the tree, and it checks for itself that the
    package it imported is compiled.  Line for line, the compiled model's output is
    modelx's: point 11's description, the anchor in force 84 months; point 17's, the anchor
    in payment inside its guarantee; and the block's lines for each point, its first twelve
    rows and its first twelve projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("11",), ("17",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "11", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
