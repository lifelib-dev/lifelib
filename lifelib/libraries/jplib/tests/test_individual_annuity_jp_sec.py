"""In-force tests for Annuity_JP_SEC: the splice, future business, counts, regeneration.

``Annuity_JP_SEC`` is ``Annuity_JP_S`` taught to run in force at a valuation date
(JPLIB-SEC-PLAN.md, milestone M17, after UKLIB-SEC-PLAN.md's and USLIB-SEC-PLAN.md's Phase
1), and represented so that it compiles under modelx-cython (milestone M18, the C step,
after their Phase 2).  It runs on two clocks: ``t`` counts months from the valuation date,
the same month for every model point, and ``duration_mth(t)`` counts the months the policy
has been in force, ``duration_mth_init() + t``.  A model point may be a policy already in
force at the valuation date, in its deferral or its payout, one issued at it, or one to be
issued after it, as in ``basiclife/BasicTerm_SE``.  A policy in force opens with seven
columns of state beside its count, each measured at the valuation instant: the annuitant's
survival; the 保険料積立金 at the anniversary on or before the valuation date, before its
premium, or on a point past the switch the fund there, ``av_pp(n_y)``, before the loan and
the APL are taken from it; the 自動振替貸付 balance, the 契約者貸付 and the declared
dividends accumulated, each at that anniversary, where a formula reads them; the 基本年金額
struck at the switch, on a point past it; and the survival at the switch, on a life-form
point inside its guarantee.  Three more columns hold the basis the contract was issued on:
the deferral and payout 予定利率 and the 契約者貸付's rate.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Annuity_JP_S``, and ``test_model_conventions_jp.py``
asserts that cell by cell on the twins of S's nine new-business points (T1), so every
golden of ``test_individual_annuity_jp.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``.  The months straddle the product's events (JPLIB-SEC-PLAN.md §6.9): the
  first months, the first cash value, the second premium and renewal commission; the
  surrender charge run off; the crossover; the last premium and the 払込満了; the lapse at
  0 before the switch; the switch, the instalments after it and the last; the guarantee's
  end on the life form and the mortality cap at ω; the APL engaging and failing; the loan's
  draw, its first year and its cap; the dividends.  The 契約者貸付, a declared dividend, a
  new-business rate above the rate at issue and a partial commutation, each a column that
  ships off on most points, are switched on on every point, and six variants of S's points,
  in a copy of S's table, add the life form with the APL in its payout, a guarantee of five
  years and one of none, the female life form, the dynamic lapse at its cap and five
  instalments off the 税制適格特約.  A seventh, on a pricing table that draws the loan
  whole, read by a pair of models of its own, holds the loan at its cap in the 据置期間.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to
  ``t_entry()``, the count's share in payout from the switch, or by anniversary back to
  ``d_0``, at the longest cover of each payout form; and no cell a chain recurses through
  formats a refusal.
* T4, the count algebra: the count rolls forward through new business and decrements,
  ``result_pols`` is S's report with the new business beside it, multiplying
  ``policy_count`` by 2.5 with every module that ships off switched on multiplies every
  flow and every counted cell by 2.5 and moves no per-policy value, and the checks whose
  tolerances scale with the count close on ten million policies.
* T5, validation: each malformed row of the table is refused as it is read, naming its
  point, by the first rule it breaks, and a label not a whole number below ``2**53``
  naming every label at fault; each assumption table, malformed, holding a value that is
  not a number in its range, or anchors outside the domain of the graduation check's
  Makeham law, is refused before a value of it is read, naming its lines, and a read below
  the mortality table is refused naming the point; each table reads the same with its keys
  written as floats, or its rows in any order; the future horizon is a Reference that bounds
  future business; a point past its cover, one the contract does not issue, a state S would
  have lapsed or capped, a row after every policy has left and a Reference outside its
  domain are refused by the frame, each value one float past a bound, the bounds'
  References refused when not whole; the edges of the interface, of each range ``Data``
  holds, of the graduation check's domain and of each bound are accepted; and so is every
  state ``Annuity_JP_S`` reaches, on each set of inputs on which those states differ, but
  the rows its policies have all left, after the APL's lapse and a commutation of every
  policy, which are refused by name; the states S's defects take out of range, each
  refused by the first rule it breaks, those an ``expense_loading`` of 1 takes below 0
  among them; and each zero divisor the tables and the point's columns decide, refused
  by name on exactly the inputs on which S divides by 0, each edge where S runs accepted.
* T6, regeneration: the committed ``model_point_table_sec.csv`` is what the generator makes
  of ``Annuity_JP_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; each opening column and each rate of the basis read rather
  than recomputed, read from S under a pricing table of its own, projected at the shipped
  one and asserted by value, each reader held, and worked by hand where it departs from what
  the tables give (UKLIB-SEC-PLAN.md K14); the anniversary recursions at their edges, at
  the valuation anniversary, at the switch and at the guarantee's end, and the commutation
  at the switch; a guarantee whose annuitant has died paying on; expense inflation on the
  valuation clock; acquisition and the initial commission on new business, renewal
  commission and the premium on the policy clock; the claims' total in S's order; S's own
  defects, kept in both models; the mortality cap, the lives left at the frame's end at a
  best-estimate factor below 1, a NaN that reaches a bound, and each check failing a
  residual that is NaN; the values outside cover; the block; an in-force extract; the
  runner; the docstrings; the shared input tables; the names the product has no use for;
  and what the default grid reaches.
* The C step's representation, in modelx: the claims' total, a code of its own, is S's
  ``sum()`` of its four kinds to the last bit on every Python, no month paying three; each
  decode is S's reading of its text, on every value a column can hold; each padded array
  holds NaN where no file holds a key, and its readers read inside what the file holds,
  each mortality table from its own first age; each ``Data`` vector is the int64 or
  float64 its docstring states, and the docstring's tables give each vector's shape and
  source and each code; each parameterless cell returns a Python number; the spec's sizes
  and the sample's recursion limit are what their comments derive; the runner rebuilds
  exactly when a source is newer; what the vectors cannot hold, or a cell cannot take, is
  refused; what Python's arithmetic raises is raised in its words; and the 基本年金額
  takes S's whole part of its quotient.  The graduated rate is S's at every age, in
  :class:`TestAgainstS`, on the shipped tables and on death-cover tables flat at a half
  of its fifth decimal, and refused by name where S raised without one.
* C4's also: the spec's ``c4_also``, which C4 passes, asks the count at every timing and
  the claims at every kind and their total in every month, and the fund at every timing
  of every anniversary, which the full sweep leaves partly unasked (UKLIB-SEC-PLAN.md,
  M15); a test of the splice's class, which needs no compiler, holds it to the codes each
  cell takes in modelx, row by row, and runs it on one committed row of each kind, and on
  every committed row with ``JPLIB_SEC_FULL=1``.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen below its test, in a commit of its own, before its C step changed
  anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid, bit
  for bit, the 契約者貸付 at its cap in the 据置期間 among it, at the contract's extremes,
  on histories of their own, at the edges of the References' domains and of the tables'
  ranges, on keys written as floats, on tables past the contract, on the mortality table
  moved whole and where the loops and the readers show their edges, each with the
  model's ``also``, the moved table's first frame refused in modelx's words; each
  two-dimensional cache through a pickle; the Python the formulas call; the graduated
  rate at a half of its fifth decimal, against S; the refusals, message for message;
  every state S reaches, read or refused as modelx reads or refuses it; every check
  failing a residual that is not a number, and a NaN sent to a bound; the deepest cold
  call of each chain on a 1 MiB stack and on the main thread; a Reference set late; and
  the runner.  ``test_compiled_conventions_jp.py`` holds C3, C4 on the committed points,
  with the same ``also``, and the release.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``jp_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (JPLIB-SEC-PLAN.md J6).  T2 and T3 over every S point
at every month, run by default on a core, chosen so that between them they reach every
branch, every opening-state column, every kind of valuation month and both sides of every
``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``JPLIB_SEC_FULL=1`` is set.  So do the tests that project committed rows one at a
time beyond a core of them (:data:`GRIDS`), and the Reference edges beyond a core of every
kind (:func:`_domain_params`).  The other cases are never dropped: one leg of the CI matrix
sets it, and ``JPLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/jplib/tests/test_individual_annuity_jp_sec.py`` runs them alone.

**What the module holds** (JPLIB-SEC-PLAN.md J6).  The splice's models are read for the
class of tests that read them (``TestTheSplice``), first, and closed as it ends, before the
committed model is swept; the cold chains' calls (``TestTheColdChains``), the malformed
tables' model (``TestMalformed``) and the extract's folder (``TestOnTheExtract``) are each
made for the class that reads them and dropped as it ends.  The committed model, swept
once, serves every test before the last two classes.  S as shipped, swept once, is read for
each class that reads it (``s_model``): the splice's every-state test, and
``TestAgainstS``, which holds every other test that reads S and runs after every other
test but ``TestHistory``.  ``TestAgainstS`` releases the committed model's points as it
opens and after each of its tests, so that S's sweep never stands beside the committed
sweep.  Each splice row is released once it has been read (``_release``), as ``run_sec.py
--block`` releases its points.  The splice's S points are swept as the cases first need
them (``_swept``), so the default run sweeps only the core's.  Each swept model is frozen
out of the collector (``_freeze``), and a class's fixture releases its models' points as it
closes them (``_release_all``), so that their memory serves the tests after it.  The
compiled tests, marked ``cython``, which ``-m "not cython"`` leaves out, read neither the
committed sweep nor ``s_model``: each reads a build (``sec_build``, ``nan_build``) and
models of its own, closed as it ends, and compares :data:`C4_CHUNK` rows at a time
(:func:`_chunked_mismatches`); and they run after the fingerprint and before
``TestAgainstS`` and ``TestHistory``, so that in a run of the whole module no build stands
beside the committed sweep and S's at once.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest.individual_annuity`` reads S under its default name, and reading a model under a
name in use renames the open one.  No test writes inside the library tree: every changed
input goes through ``jp_sec_support.temp_inputs`` into a temporary directory, because a CSV
added beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``jp_registry.point_keys`` and the ItemSpaces from
``jp_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing or a kind is passed through ``_code``,
which gives the model's int Reference of its name where the model has one, as at stage
``"EC"`` it does, and the string at stage ``"E"``; every comparison with S passes
``jp_sec_support.codes`` and the splice's argument map, the spec's ``twin_arg_map`` within
it, which turns S's ``claims(t, None)``, its total, into ``claims(t, ALL)``, and S's
mortality tables, named by their file keys, into their codes (:func:`_arg_map`).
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

from jp_registry import meta, model_path, point_keys, projection
from jp_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated, codes,
    compiled_case, compiled_mismatches, exact_here, fingerprint_mismatches,
    frame_mismatches, full_sweep, generated_columns, reporting_cells, require_cython,
    run_compiled, spec_c4_also, sweep, temp_inputs, twin_mismatches)
from jp_sec_support import (
    _C_FORMULA, _ANNUITY_CODED, _ANNUITY_FUND_TIMINGS, _annuity_c4_also, _default_reads,
    _float_texts)

SEC, TWIN = "Annuity_JP_SEC", "Annuity_JP_S"
TABLE = "model_point_table_sec.csv"
MORT, ANCHOR, LAPSE = "mort_table.csv", "mort_anchor_table.csv", "lapse_table.csv"
PRICING, EXPENSE = "pricing_table.csv", "expense_table.csv"
COMMUTE = "commute_factor_table.csv"
SPEC = SEC_SPECS[SEC]

# S's nine new-business points, each with the 年払 premium and a 10-year 確定年金 but where
# said, every module off but where said: the anchor cell, M30, 30 premiums, a 5-year
# 据置期間, the annuity from 65 (1); F35, 25 premiums, 15 instalments (2); M45, 15 premiums,
# no 据置期間 (3); M50, ten premiums, a 10-year 据置期間, the 保証期間付終身年金 with a
# 10-year guarantee (4); F55, ten premiums, every policy commuting at the switch (5); M40,
# a 0.70 death-benefit ratio, off the 税制適格特約 (6); the anchor cell with the 自動振替貸付
# (7); its female twin with the 契約者貸付, a declared dividend of 0.2% and a new-business
# rate of 1.5% (8); and the anchor cell on the life form (9).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9)

# T2's months (JPLIB-SEC-PLAN.md §6.9, *Splice months*): 1; 11 to 13, the first cash
# value at u = 12, the second premium, renewal commission and the lapse's second year;
# 24 and 36; 119 to 121, the surrender charge run off and the lapse at 3%; 148 to 150, the
# crossover at u = 149; 239 to 241 and 252, the 契約者貸付's draw at anniversary 20 and its
# first year, which the splice switches on on every point; 347 to 349, the last premium of
# 30; 359 to 361, the 払込満了, where the death benefit stops growing and the lapse falls
# to 1%; 407 to 409, the lapse at 0 from the year before the switch; 419 to 421, the switch
# at n = 420; 431 and 432, an instalment after the first; 527 and 528, the last of ten; and
# 539, the certain form's last month.  Then each point's own (:data:`POINT_MTHS`), its last
# month, cover's end less 1, and none at or past its cover.  Not the months after point
# 7's APL lapses every policy, at 96, nor after point 5's policies all commute, at 120,
# which owe nothing: Data refuses their count of 0 (MALFORMED), and proj_len() their state
# (test_a_state_after_every_policy_has_left_is_refused_by_proj_len).
# T3's: issued one month on, which puts the policy anniversaries a month off the valuation
# years, and twelve, which puts them back on; and later, more than a year after the
# valuation date (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Splice grid*).
SPLICE_MTHS = (1, 11, 12, 13, 24, 36, 119, 120, 121, 148, 149, 150, 239, 240, 241, 252,
               347, 348, 349, 359, 360, 361, 407, 408, 409, 419, 420, 421, 431, 432, 527,
               528, 539)
END_MTHS = (1,)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((8, 13), (9, 25))

# Each point's own months, where its events fall apart from the anchor's: point 2's last
# premium at 288, its 払込満了 at 300 and its switch at 360; point 3's last premium at 168
# and its switch, with no 据置期間, at 180, and its second instalment at 192; point 4's last
# premium at 108, its switch at 240, where the loan's draw meets no cash value, 245, inside
# its guarantee and off its anniversaries, its guarantee's end at 360 and its first month
# of age 122, 864, where the payout mortality's cap binds; point 5's last premium at 108
# and its switch at 120, its every policy commuting at t = 0; point 6's last premium at
# 228, its draw in its 据置期間 at 240 and its switch at 300; point 7's APL engaging at 24
# and failing at 96; and point 9's guarantee's end at 540, its death benefit net of the
# loan at 0 from anniversary 67, the loan's cap binding from anniversary 73, and its first
# month of age 122, 1,104.
POINT_MTHS = {2: (287, 288, 289, 299, 300, 301),
              3: (167, 168, 169, 179, 180, 181, 191, 192),
              4: (107, 108, 109, 245, 864),
              5: (107, 108, 109, 119, 120),
              6: (227, 228, 229, 299, 300, 301),
              7: (23, 24, 25, 95, 96),
              9: (539, 540, 541, 803, 804, 805, 875, 876, 877, 1103, 1104)}

# The months after which a point's policies have all left, by S point: point 7's APL
# lapses every policy in month 96, and point 5's commute at 120.  No row of the splice is
# restated past them.
EVERY_POLICY_LEFT = {5: 120, 7: 96}

# Six more S points, in the splice's copy of S's table and never in the committed one, each
# one of S's points changed in its columns alone, to reach what S's own points cannot
# (JPLIB-SEC-PLAN.md §6.9, *Splice months*, the variants):
#
# 10, S point 4 with the 自動振替貸付, seven premiums and no 据置期間, its annuity from 57,
#   off the 税制適格特約 (seven premiums are too few for it): the life form with the APL in
#   its payout, the advances engaged from anniversary 2 and the balance carried past the
#   switch at 84, where it is taken from the fund, and on, compounding, against the death
#   benefit; the loan switched on draws nothing, the switch coming first;
# 11, S point 9 with a guarantee of five years, off the rider: the guarantee's end at 480;
# 12, S point 9 with no guarantee, off the rider: the commuted paid as deaths at the switch
#   and given no lump sum, the roll-forward failing in both models (S's own defect, kept);
# 13, S point 4 female: the life form on the female tables, to her terminal age, 126;
# 14, S point 8 at a new-business rate of 10%: the dynamic lapse at its cap of 2;
# 15, S point 1 at five instalments, off the rider: the certain form's shortest payout.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    10: (4, {"policy_id": "JP-ANN-9010", "apl_on": 1, "premium_term_y": 7,
             "defer_gap_y": 0, "annuity_start_age": 57, "tax_rider": 0}),
    11: (9, {"policy_id": "JP-ANN-9011", "guar_term_y": 5, "tax_rider": 0}),
    12: (9, {"policy_id": "JP-ANN-9012", "guar_term_y": 0, "tax_rider": 0}),
    13: (4, {"policy_id": "JP-ANN-9013", "sex": "F"}),
    14: (8, {"policy_id": "JP-ANN-9014", "rate_new": 0.10}),
    15: (1, {"policy_id": "JP-ANN-9015", "payout_term_y": 5, "tax_rider": 0}),
}
VARIANT_MTHS = {10: (23, 24, 25, 35, 36, 37, 83, 84, 85, 203, 204, 205, 864),
                11: (419, 420, 421, 479, 480, 481, 1104),
                12: (419, 420, 421, 431),
                13: (239, 240, 241, 359, 360, 361, 912),
                14: (1, 12, 13, 119, 120, 121, 239, 240, 241),
                15: (419, 420, 421, 467, 468, 469, 479),
                16: (239, 240, 241, 252, 253, 264, 288, 299, 300, 301, 419)}

# What the splice switches on in every row of its copy of S's table, the variants' among
# them, in both models alike, before the variants' own columns: the 契約者貸付, a declared
# dividend of 0.2%, a new-business rate of 1.5%, half a point above the rate at issue, so
# that the dynamic lapse loads every lapse by 1.1, and a partial commutation of 30% where
# none ships, point 5 keeping its 100%.  Each ships off on all points but one, and each
# hides some of the state from any comparison: the loan its balance, the dividend the
# accumulation, the dynamic lapse the count, and the commutation the payout's count and
# its lump sum (UKLIB-SEC-PLAN.md §6.2, *Record — M3*).  The identity does not depend on the
# values, only on both models having the same ones.  The 自動振替貸付 is not switched on:
# it lapses every point's whole in force at anniversary 8, so that no payout would be left;
# it is point 7's and variant 10's.
SWITCHED_ON = {"loan_on": 1, "div_rate": 0.002, "rate_new": 0.015}
SWITCHED_COMMUTATION = 0.3


def _s_table():
    """S's committed table, indexed by point_id."""
    return pd.read_csv(model_path(TWIN).parent / "model_point_table.csv",
                       index_col="point_id")


def _switched_on(table):
    """``table`` with :data:`SWITCHED_ON` written into every row, and the commutation at
    :data:`SWITCHED_COMMUTATION` where it is 0."""
    commute = table["commute_rate"].where(table["commute_rate"] != 0.0,
                                          SWITCHED_COMMUTATION)
    return table.assign(**SWITCHED_ON, commute_rate=commute)


def _with(table, variants):
    """``table`` with ``variants`` appended, each under its own point_id, each a row of
    ``table`` with its columns changed."""
    rows = []
    for point_id, (base, changes) in variants.items():
        row = table.loc[[base]].assign(**changes)
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    return pd.concat([table, *rows])


def _s_table_with_variants():
    """S's committed table, every module switched on, with the :data:`VARIANTS` appended,
    under their own point_ids: the splice's S table."""
    return _with(_switched_on(_s_table()), VARIANTS)


def _zero_inflation(table):
    """The expense table with ``inflation_rate`` at 0, every other item as it is."""
    return table.assign(value=table["value"].where(table["item"] != "inflation_rate", 0.0))


# What the splice changes in both models' inputs, S and SEC alike, before either evaluates
# anything.  Expense inflation is the one input Annuity reads on the valuation clock (D7):
# S inflates from issue and SEC from the valuation date, so at the shipped 1% the expenses
# of a point opened at d differ by 1.01^(d // 12), by design, and at 0 both factors are 1.
# It is an item of the expense table, not a Reference, so the splice writes it into both
# copies.  The clock itself is then asserted on its own, at the shipped rate.  There is no
# scenario table and no mortality improvement, so no input table moves with d.
SPLICED_EDITS = {EXPENSE: _zero_inflation}

# One more S point on a pricing table of its own, which reaches what no point reaches on
# the shipped one: the 契約者貸付 at its cap in the 据置期間, the deferral branch of
# loan_pp's cap, which no derived row of S's points binds, the largest loan in any
# 据置期間 being 0.55 of the cash value (JPLIB-SEC-PLAN.md §4, *Decided at the review of
# M13*: a path no derived row can bind is held by a T2 variant, and at C by C4 bit for bit
# on it).  A pricing edit is the whole model's, so the variant runs in a pair of models of
# its own (spliced_drawn), S on a table that holds it alone:
#
# 16, S point 6, every module switched on, on a pricing table that draws the loan whole,
#   loan_draw_frac 1.0: drawn at anniversary 20, its 払込満了, at the cash value, the loan
#   compounds at the loan rate past the fund's growth, and stands at its cap, the cash
#   value, at anniversaries 21 to 24, and below its payout cap, av_pp(n_y), from the
#   switch at 25.
#
# Each is (the S point it changes, the columns it changes); PRICED_PRICING is the pricing
# table's items it changes, each the variant's.
PRICED_VARIANTS = {16: (6, {"policy_id": "JP-ANN-9016"})}
PRICED_PRICING = {"loan_draw_frac": 1.0}


def _pricing_with(items):
    """An edit of the pricing table that writes each of ``items``' values into its row."""
    def edit(table):
        values = table["value"].astype(object)
        for item, value in items.items():
            values = values.where(table["item"] != item, value)
        return table.assign(value=values)
    return edit


PRICED_EDITS = {**SPLICED_EDITS, PRICING: _pricing_with(PRICED_PRICING)}


def _priced_table():
    """The priced variants' S table: each a row of S's table, every module switched on,
    its columns changed, under its own point_id, and no other row."""
    return _with(_switched_on(_s_table()), PRICED_VARIANTS).loc[list(PRICED_VARIANTS)]


_SHIPPED = {}


def _cover_of(row):
    """The months of cover from issue of an S row: Annuity_JP_S's proj_len(), on its
    columns and the payout table's terminal ages as shipped, 122 male and 126 female."""
    years = int(row["annuity_start_age"]) - int(row["issue_age"])
    if row["payout_form"] == "certain":
        return 12 * (years + int(row["payout_term_y"]))
    omega = 122 if row["sex"] == "M" else 126
    return 12 * (omega - int(row["issue_age"])) + 1


COVER = {p: _cover_of(row)
         for p, row in pd.concat([_s_table_with_variants(), _priced_table()]).iterrows()}


def _owing(p, d):
    """Whether S point ``p`` restated at month ``d`` still holds a policy: inside its cover
    and not past the month its every policy left (:data:`EVERY_POLICY_LEFT`)."""
    return 0 < d < COVER[p] and d <= EVERY_POLICY_LEFT.get(p, d)


# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own last one, then each variant at its months.  T3's cases, as
# (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS
                 for d in sorted({*SPLICE_MTHS, *POINT_MTHS.get(p, ()),
                                  *(COVER[p] - e for e in END_MTHS)})
                 if _owing(p, d))
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with JPLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 13): "a month past the first anniversary: renewal commission on",
    ("derived", 1, 121): "the surrender charge run off, the lapse at 3%",
    ("derived", 1, 241): "a month past the loan's draw, the dividends carried",
    ("derived", 1, 360): "the 払込満了: the death benefit grown to the whole premium",
    ("derived", 1, 420): "the switch: B struck and the commutation in month 0",
    ("derived", 1, 431): "in payout, B carried, an instalment at t = 1",
    ("derived", 2, 300): "the female certain point at its 払込満了, on an anniversary",
    ("derived", 3, 168): "no 据置期間: the last premium in month 0",
    ("derived", 4, 245): "the life form inside its guarantee, its survival at n carried",
    ("derived", 4, 864): "the life form's last month: every life dies in month 0",
    ("derived", 5, 120): "every policy commuting at the switch, in month 0",
    ("derived", 6, 240): "the draw in the 据置期間, on the anniversary",
    ("derived", 7, 25): "the APL engaged, no balance yet",
    ("derived", 7, 96): "the APL failing: every policy lapses in month 0",
    ("derived", 8, 12): "the first dividend credited at t = 0",
    ("derived", 9, 541): "the life form a month past its guarantee",
    ("derived", 9, 876): "the loan at its cap from t = 0",
    ("derived", 10, 36): "the APL balance carried on the life form",
    ("derived", 10, 85): "the life form in payout with the APL balance taken from F",
    ("derived", 11, 479): "a five-year guarantee ending at t = 1",
    ("derived", 12, 420): "no guarantee: the commuted paid as deaths at t = 0",
    ("derived", 13, 360): "the female life form at its guarantee's end",
    ("derived", 14, 13): "the dynamic lapse at its cap",
    ("derived", 15, 468): "five instalments: the last at t = 0",
    ("derived", 16, 252): "the loan drawn whole, at its cap in the 据置期間 at t = 0",
}
CORE_FUTURES = {
    (1, 12): "the anchor cell issued a year on, on the valuation anniversaries",
    (5, 1): "cover ending at the loan's draw, 240 months from issue, a month on",
    (8, 13): "the loan and the dividend, more than a year on, off the anniversaries",
    (10, 1): "the APL on the life form, issued a month on",
}

# The splice's future rows whose outside-cover values the default run scans: the loan
# point issued 13 months on, the longest wait before issue of the core's, and point 5
# issued a month on, whose cover ends at the loan's draw, so that the month after cover is
# the draw's month on the policy clock; the full grid scans every other (J6).
GUARD_FUTURES_CORE = frozenset({(5, 1), (8, 13)})

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)
assert GUARD_FUTURES_CORE <= set(CORE_FUTURES)

SEC_FULL = os.environ.get("JPLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6)"))

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  Both tests compare result_pols column by column instead.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}
FUTURE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}

# S's verdicts that a row valued after the month deciding them cannot share, by S point and
# check, at that month: variant 12's roll-forward, which S's second defect fails at its
# switch, 420.  A row valued after the switch holds no month that fails, so its verdict is
# True where S's is False.  T2 compares its residual month by month from d on, as on every
# row, and asserts S's residual past S's tolerance at that month and the row's verdict
# True; every row that holds the month compares the verdict with S's.
DECIDED_BEFORE = {(12, "check_pols_roll_fwd"): 420}

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1%, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf")
INFLATION_CELLS = frozenset({"inflation_factor", "expenses", "net_cf", "result_cf",
                             "check_net_cf_resid"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_lives_roll_fwd_resid",
                       "check_fund_resid", "check_cv_cap_resid",
                       "check_annuity_total_resid", "check_net_cf_resid",
                       "check_mort_graduation_resid"})

# The anniversary cells a row in force holds at its opening values below d_0, the
# anniversary on or before the valuation date, where S holds its history: the fund, at its
# three timings, the module balances and the values read from them.  And the monthly
# readings between anniversaries that read them, below 12 d_0.  A comparison with S skips
# those keys (_arg_map); every key from d_0 on is compared.
HELD_BELOW_D0 = frozenset({"av_pp", "av_pp_at", "apl_bal", "loan_pp", "div_acc_pp",
                           "div_credit_pp", "cv_pp", "db_pp_net", "cv_pp_net",
                           "apl_engaged", "check_fund_resid"})
HELD_BELOW_12D0 = frozenset({"av_at_m", "cv_at_m", "db_net_at_m", "cv_net_at_m"})

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which may be evaluated before issue (R1, D4).
DECREMENT_RATES = ("mort_rate_base", "mort_rate", "mort_rate_mth", "lapse_rate_base",
                   "lapse_rate", "lapse_rate_mth")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a rate,
# a share, a clock or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_death", "pols_lapse", "pols_commute", "pols_maturity", "premiums", "claims",
    "claim_expenses", "expenses", "commissions", "policy_loans", "net_cf",
    "check_pols_roll_fwd_resid", "check_net_cf_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the
# annuitant's survival, the month's deaths, lapses, commutations and maturities, then S's
# rates and the fund, death benefit and cash value, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "lives_if", "pols_death", "pols_lapse",
               "pols_commute", "pols_maturity", "mort_rate", "mort_rate_mth", "lapse_rate",
               "lapse_rate_mth", "av_at_m", "db_at_m", "cv_at_m"]
OUTFLOWS = ("pols_death", "pols_lapse", "pols_commute", "pols_maturity")
PER_POLICY = {"result_cf": (), "result_pols": ("lives_if", *RESULT_POLS[7:])}

# S's three timings and BEF_NB, the one running in force adds; and the kinds, in
# result_cf's order.
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("ANNUITY", "DEATH", "LAPSE", "COMMUTATION")

# What each cell holds outside cover, before issue and from the month cover has ended, as
# its docstring says: no flow, no rate read at an age or a policy year the policy does not
# have.  The type is part of the value.  A count is a float in every branch and a flag a
# bool, because the C step types a cell by the values it returns (USLIB-SEC-PLAN.md F3).
# The guard test also calls pols_if_at at each timing and claims at each kind and at None,
# all 0.0, the count and its share 0 before issue and at t = proj_len(), where every life
# has left by then: the certain form's at its maturity, and the life form's at the payout
# table's terminal age, whose rate is 1 at the shipped best-estimate factor, S's
# pols_if(proj_len()) being 0 there.
OUTSIDE_COVER = {
    "is_active": False, "mort_rate_base": 0.0, "mort_rate": 0.0, "lapse_rate_base": 0.0,
    "lapse_rate": 0.0, "premiums": 0.0, "expenses": 0.0, "commissions": 0.0,
    "check_mort_graduation_resid": 0.0, "pols_death": 0.0, "pols_lapse": 0.0,
    "pols_commute": 0.0, "pols_maturity": 0.0, "policy_loans": 0.0, "claim_expenses": 0.0,
    "net_cf": 0.0, "pols_new_biz": 0.0}

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract and the rates, each keyed by a policy year or an attained age the policy does
# not have there.  The reads that guard themselves are held by their values in
# OUTSIDE_COVER instead.
IN_COVER_ONLY = ("age", "policy_year", "duration", "mort_rate_mth", "lapse_rate_mth",
                 "lapse_dyn_factor", "mort_table_name", "mort_be_factor")

# The cells of an elapsed policy month u, and of an anniversary s, which no month reads
# outside cover, as claims' docstring says of the death and the lapse claims: so none may
# hold a month or an anniversary before issue, below 0, nor a month past the end of the
# last month in cover, above end_mth(), which that month's claims read.
BY_POLICY_MONTH = ("av_at_m", "db_at_m", "db_net_at_m", "surr_charge_at_m", "cv_at_m",
                   "cv_net_at_m")
BY_ANNIVERSARY = ("prem_to_av_pp", "av_pp", "av_pp_at", "db_pp", "db_pp_net",
                  "surr_charge_pp", "cv_pp", "cv_pp_net", "apl_engaged", "apl_bal", "loan_pp",
                  "div_credit_pp", "div_acc_pp", "mort_rate_pricing", "check_fund_resid")

# The opening state, in the table's order, the basis fixed at issue before it, and the
# cells running in force and compiling add to Annuity_JP_S's, each of which the symbol map
# must name: from stage EC the label and the decodes, the sex's row and the life form's
# flag.
BASIS = ("int_rate_defer", "int_rate_payout", "loan_rate")
STATE = ("lives_if_init", "av_pp_prev_anniv_init", "apl_bal_init", "loan_pp_init",
         "div_acc_pp_init", "annuity_amount_pp_init", "surv_to_payout_init")
NEW_CELLS = (*STATE, "policy_count", "duration_mth_init", "duration_mth", "duration_init",
             "t_entry", "is_active", "end_mth", "pols_new_biz", "pols_if_frac",
             "loan_rate", "point_id", "sex_code", "is_life_form")

INFLATION = 0.01        # the shipped inflation_rate, which the inflation test reads

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached.  But two chains are
# first read ahead of the month that asks: the fund recurses by anniversary from d_0 to
# the switch, three cells a year, and a cell of month 0 reads it, the 年金原資 at the
# switch, which the commutation's claim asks in month 0 on a point in deferral; and on the
# life form the annuitant's survival L, which no deferral month reads, is first read at the
# switch by the count of the first payout month, max(1, L(t) / L(n)), a chain of one cell
# a month from n back to t_entry(), by design, as Annuity_JP_S's lives_if(n) is.  The
# payout table's annuity-due factor loops over its ages in one cell.  The committed
# points' sweep needs a limit of 424, for the life-form anchor's survival from its switch,
# month 420, and the three cells above it, passing under 424 and failing under 423,
# measured at M17.  A backward recursion over the frame, through t + 1, opens a chain as
# long as the frame, which fails under this limit on the 14 committed frames longer than
# 440 months, the shortest 444.
CALL_DEPTH = 440

# The reads beyond t + 1 the model makes, as (reader, cell read): none.  The count in
# payout reads the count at the switch, and its annuitant's survival there, both behind it;
# the fund, the balances and the values read from them are keyed by an anniversary or an
# elapsed policy month, not by t, so no monthly chain runs through them, and the 年金原資
# a point in deferral asks in month 0, for the commutation's claim, is a cell of no month
# (R2 admits it; V holds no count).  The rules test admits no other read.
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
    the S policy is the twin's; a variant's S policy is its own, which the S table that
    holds it names (:data:`VARIANTS`, :data:`PRICED_VARIANTS`).
    """
    policy = _policy_of(s_point)
    hit = table.index[(table["row_kind"] == kind) & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month)].tolist()
    assert len(hit) == 1, f"{kind} rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


def _policy_of(s_point):
    """The S ``policy_id`` of S point ``s_point``, a variant's among them."""
    for variants in (VARIANTS, PRICED_VARIANTS):
        if s_point in variants:
            return variants[s_point][1]["policy_id"]
    return _s_table().at[s_point, "policy_id"]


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


def _release_all(model):
    """Release every ItemSpace ``model`` holds (:func:`_release`), as a class's fixture
    does as it closes its model, so that each point's caches are freed though they are
    frozen (:func:`_freeze`) and though pytest still holds the model while the fixture's
    teardown runs.

    A test does the same as it closes a model it read, so that what the model's points hold
    is freed then, and not at the collector's next full pass, however many tests later that
    comes (JPLIB-SEC-PLAN.md §7, *Record — M19*, the Close's second part, the third finding
    of its review).  The keys are the ItemSpaces' own, not the table's, so that a model
    whose ``Data`` refused its table is released too.
    """
    for key in list(model.Projection.itemspaces):
        _release(model, key)


def _freeze():
    """Collect what is garbage, then freeze everything still alive out of the collector,
    so that the collections after it no longer scan the objects a swept model holds, as
    uslib's SEC modules freeze theirs.  :func:`_collector` undoes the freezes as the
    module ends."""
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
    """A copy of the product directory whose SEC table is ``table``, other inputs changed
    by ``edits``, as :func:`jp_sec_support.temp_inputs` takes them; its SEC folder.
    ``table`` is indexed by ``point_id``, or holds it as a column on a default index, as
    the generator writes it."""
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, edits=None):
    """Annuity_JP_SEC read from a copy whose SEC table is ``edit(_committed())``."""
    folder = _sec_inputs(tmp_path, edit(_committed()), edits)
    return mx.read_model(folder, name=_name("edited"))


# The labels an extract gives the committed rows, in their order: no row's position plus
# one, so that a refusal naming a point by ``idx + 1`` names another.
EXTRACT_LABELS = tuple(range(140, 110, -1))
assert len(EXTRACT_LABELS) == len(_committed())


def _extract_label(point):
    """The label committed point ``point`` takes in an extract labelled
    :data:`EXTRACT_LABELS`, otherwise than by position."""
    return dict(zip(_committed().index, EXTRACT_LABELS))[point]


def _read_extract(tmp_path, edit=None, edits=None):
    """Annuity_JP_SEC read from a copy whose SEC table is ``edit(_committed())``, edited
    by its own labels and then labelled :data:`EXTRACT_LABELS`, so that a refusal naming a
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


def _relabelled(message):
    """``message`` with each committed label it names after ``point_id`` written as the
    extract's, :data:`EXTRACT_LABELS`, a label it does not hold left as it is."""
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))

    def named(found):
        labels = [relabel.get(int(n), int(n)) for n in re.findall(r"-?\d+", found.group(1))]
        return "point_id [" + ", ".join(str(n) for n in labels) + "]"
    return re.sub(r"point_id \[([-\d, ]+)\]", named, message)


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
    printed ``55.0`` where the compiled model will print ``55`` among them, fails
    (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*).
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
    """Evaluate on an S point what the splice compares: the sweep, and the cells it leaves.

    :func:`jp_sec_support.sweep` reaches ``Annuity_JP_S``'s ``pols_if_at`` at
    ``"BEF_DECR"`` nowhere, nor at the other timings past the switch, nor its two
    anniversary values net of the module balances, ``cv_pp_net`` and ``db_pp_net``, nor
    ``tax_rider()``, which no formula calls; a cell a model never evaluates is compared
    nowhere.  Each is evaluated here, ``pols_if_at`` at S's three timings over the frame,
    and the two net values at every anniversary of it, so the splice, the future comparison
    and the scaling test see them too.  The timing is passed through :func:`_code`, so the
    same sweep serves both models.
    """
    sweep(proj)
    timings = [_code(proj, timing) for timing in ("BEF_DECR", "BEF_LAPSE", "AFT_DECR")]
    for t in range(proj.proj_len()):
        for timing in timings:
            proj.pols_if_at(t, timing)
    first = proj.duration_init() if "duration_init" in proj.cells else 0
    for s in range(first, proj.proj_years()):
        proj.cv_pp_net(s)
        proj.db_pp_net(s)
    proj.tax_rider()


def _arg_map(s_proj, month):
    """The argument map of a comparison with S point ``s_proj`` from S month ``month`` on.

    Only the parameter named ``t`` moves onto SEC's clock in
    :func:`jp_sec_support.twin_mismatches`.  A row in force holds its anniversary values at
    the opening state below ``d_0``, the anniversary on or before the valuation date, where
    S holds their history (:data:`HELD_BELOW_D0`), and so the monthly readings that
    interpolate or net them below ``12 d_0`` (:data:`HELD_BELOW_12D0`): those keys are
    skipped, and every key from ``d_0`` on is compared.  On a row valued after the switch,
    S's 年金原資, ``annuity_fund_pp()``, and its accumulated dividends at the switch are
    history the 基本年金額's column holds, which SEC refuses to rebuild: skipped too, and
    B, the commutation and every instalment compared.  Every other cell takes the spec's
    ``twin_arg_map``, ``None`` at stage ``"E"``.
    """
    d0 = max(month, 0) // 12
    payout = month > s_proj.annuitisation_t()

    def arg_map(name, args):
        if name in HELD_BELOW_D0 and args[0] < d0:
            return None
        if name in HELD_BELOW_12D0 and args[0] < 12 * d0:
            return None
        if payout and (name == "annuity_fund_pp"
                       or (name == "div_acc_pp" and args[0] <= d0)):
            return None
        return args if SPEC.twin_arg_map is None else SPEC.twin_arg_map(name, args)
    return arg_map


def _mismatches(s_proj, sec_proj, month, **kwargs):
    """:func:`jp_sec_support.twin_mismatches` of an S point and an SEC row from S month
    ``month`` on, the one place this module calls it, with the SEC Space's
    :func:`jp_sec_support.codes`, ``{}`` at stage ``"E"``, and the splice's argument map
    (:func:`_arg_map`), the spec's ``twin_arg_map`` within it (USLIB-SEC-PLAN.md §7.1,
    *Record -- M14*, *Carried into Phase 1*)."""
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=_arg_map(s_proj, month), t_offset=month, **kwargs)


REPORTS = ("result_cf", "result_pols")


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in two passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock (:func:`_mismatches`).  Both
    to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11):
    a floor of 1e-9 passes an error of 1% in any value below 1e-7, and the counts late in
    a long frame fall below 1e-8.  Then the cells of :data:`RESIDUALS` alone, at the floor
    of 1e-9: their exact value is 0, and the computed one moves by an ulp of what it closes
    when an opening state comes back from the CSV one ulp off.  Returns the mismatch lines,
    empty when the row is S's.
    """
    found = []
    for report in REPORTS:
        keep = columns if report == "result_cf" else None
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, month, exempt=exempt | RESIDUALS, atol=0.0)
    found += _mismatches(s_proj, sec_proj, month,
                         exempt=exempt | (set(s_proj.cells) - RESIDUALS))
    return found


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
    rows ``core`` names, as (row_kind, S point, source_mth) (:func:`_label`), and on the
    full grid every other row, so that the two grids together project every row once."""
    rows = {_label(table, *row) for row in core}
    return [label for label in table.index if (label in rows) == (grid == "core")]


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
    """Annuity_JP_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(500)`` on the twin of S point 1, and for
    ``pols_if_frac(12)`` on the life-form anchor valued past its guarantee, at 541, and
    the keys each call leaves in its cell are kept.  Then every committed point is swept
    (:func:`jp_sec_support.sweep`: ``result_cf``, the other reports and the checks), in
    table order and each column in ascending ``t``, under a recursion limit lowered to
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
    payout = _row(model, "derived", 9, 541)
    record["pols_if_frac(12)"] = payout.pols_if_frac(12)
    record["payout keys"] = list(payout.cells["pols_if_frac"].keys())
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
    _release_all(model)
    model.close()


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """Annuity_JP_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """Annuity_JP_S read in place, as committed, with every point swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it.  The swept model is then frozen out of the collector (:func:`_freeze`).
    Scoped to a class, so that S's sweep and the committed model's never stand together:
    the every-state test of :class:`TestTheSplice` reads one, and :class:`TestAgainstS`,
    which holds every other test that reads S as shipped, another, each closed as its class
    ends, its points released first (:func:`_release_all`).
    """
    model = mx.read_model(model_path(TWIN), name=_name("s"))
    for key in point_keys(model):
        _sweep_s(projection(model, key))
    _freeze()
    yield model
    _release_all(model)
    model.close()


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, expense inflation at 0 in each: ``(s, sec)``.

    S is read from a copy of the product directory whose table has every module switched
    on and the variants appended (:func:`_s_table_with_variants`), and SEC from a second
    copy, on a model point table built by the generator from the registered spec with its
    rows replaced by the cases this run selects (:func:`_selected`), out of this S model,
    so each row opens with the state of the very run it is compared with, but the priced
    variants', which :func:`spliced_drawn` reads.  Both copies carry
    :data:`SPLICED_EDITS`.  Each S point is swept by the first case that compares a
    row of it (:func:`_swept`), and stays swept, frozen out of the collector, so the
    default run sweeps only the points its core reads; each SEC row is projected by the
    case that compares it and released once compared, and collected (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its
    models are closed before the committed model is swept, their points released first
    (:func:`_release_all`).
    """
    root = tmp_path_factory.mktemp("spliced")
    models = []
    try:
        s_folder = temp_inputs(root / "s", model_path(TWIN),
                               model_points=_s_table_with_variants(), edits=SPLICED_EDITS)
        s = mx.read_model(s_folder, name=_name("s_splice"))
        models.append(s)
        derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)
                   if p not in PRICED_VARIANTS]
        futures = list(_selected(FUTURES, CORE_FUTURES))
        spec = dataclasses.replace(SPEC, derived=tuple(derived), future=tuple(futures),
                                   derived_refs={})
        table, companions = build_sec_table(spec, s)
        assert companions == {}
        sec_folder = _sec_inputs(root / "sec", table, SPLICED_EDITS)
        models.append(mx.read_model(sec_folder, name=_name("sec_splice")))
        _freeze()
        yield tuple(models)
    finally:
        for model in reversed(models):
            _release_all(model)
            model.close()


@pytest.fixture(scope="class")
def spliced_drawn(tmp_path_factory):
    """S and SEC on the splice's inputs and the priced variants' pricing table, read as
    :func:`spliced` reads its pair: ``(s, sec)`` (:data:`PRICED_VARIANTS`).

    A pricing edit is the whole model's, so the priced variants run in a pair of their
    own: S on a table of the variants alone, every module switched on
    (:func:`_priced_table`), and SEC on the generator's table out of that S, the variants'
    twins and the rows of theirs this run selects (:func:`_selected`).  Both copies carry
    :data:`PRICED_EDITS`, :data:`SPLICED_EDITS` and the pricing edit.  A row's case reads
    it through :func:`_pair`, so that a case of another point never reads it, and the
    every-state test reads its S, whose states the splice's do not repeat.  Scoped to
    :class:`TestTheSplice`, as :func:`spliced` is, and closed as it ends.
    """
    root = tmp_path_factory.mktemp("spliced_drawn")
    models = []
    try:
        s_folder = temp_inputs(root / "s", model_path(TWIN), model_points=_priced_table(),
                               edits=PRICED_EDITS)
        s = mx.read_model(s_folder, name=_name("s_drawn"))
        models.append(s)
        derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)
                   if p in PRICED_VARIANTS]
        spec = dataclasses.replace(SPEC, derived=tuple(derived), future=(),
                                   derived_refs={})
        table, companions = build_sec_table(spec, s)
        assert companions == {}
        sec_folder = _sec_inputs(root / "sec", table, PRICED_EDITS)
        models.append(mx.read_model(sec_folder, name=_name("sec_drawn")))
        _freeze()
        yield tuple(models)
    finally:
        for model in reversed(models):
            _release_all(model)
            model.close()


def _pair(request, s_point):
    """The splice's pair of models, ``(s, sec)``, that holds S point ``s_point``:
    :func:`spliced_drawn`'s for a priced variant, :func:`spliced`'s for every other."""
    return request.getfixturevalue("spliced_drawn" if s_point in PRICED_VARIANTS
                                   else "spliced")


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
    "ahead": [...], "raised": [...]}``: every cached call with a negative argument, an
    anniversary or an elapsed policy month among them; every precedent keyed by a month
    before ``t_entry()`` of a call keyed by a month at or after it; every precedent keyed
    by a month beyond ``t + 1`` of a call keyed by ``t``, but :data:`LOOK_AHEAD`'s, which
    is empty; and every call the full sweep found raising, a blank state's reader and the
    年金原資 of a row in payout among what it calls, each NaN there.  A precedent is a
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


def _anniv(x, t):
    """The anniversary opening the policy year of month ``t``, ``duration(t)``."""
    return x.duration_mth(t) // 12


def _loan_cap(x, s):
    """The 契約者貸付's cap at anniversary ``s``: the cash value in deferral, and from the
    switch ``av_pp(n_y)``, the fund at the switch before the balances are taken from it."""
    return x.cv_pp(s) if s < x.annuitisation_y() else x.av_pp(x.annuitisation_y())


def _loan_by_cap(x, t, payout, at_cap):
    """Whether, at the anniversary opening month ``t``'s policy year, past the draw, the
    loan stands on its cap's payout branch or its 据置期間 one, as ``payout`` says, and at
    its cap or below it, as ``at_cap`` says: the two sides of ``loan_pp``'s ``min`` on
    each branch of its cap, which only an anniversary past the draw reads."""
    if not (x.loan_on() and x.is_active(t)):
        return False
    s = _anniv(x, t)
    if s <= x.pricing_basis("loan_draw_year") or (s >= x.annuitisation_y()) != payout:
        return False
    loan, cap = x.loan_pp(s), _loan_cap(x, s)
    return loan > 0.0 and (loan == cap if at_cap else loan < cap)


def _payout(x, t):
    """Whether month ``t`` is in payout, its policy month at or after the switch."""
    return x.duration_mth(t) >= x.annuitisation_t()


def _guaranteed(x, t):
    """Whether month ``t`` is in the life form's guarantee, from the switch."""
    u, n = x.duration_mth(t), x.annuitisation_t()
    return x.payout_form() == "life_guar" and n <= u < n + 12 * x.guar_term_y()


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use and
# each kind of valuation instant: in deferral between anniversaries and on one, a premium
# due in month 0, at the switch and in payout, an instalment due in month 0 after the
# first, the fund, the APL balance, the loan and the dividends carried, the APL engaged
# with no balance yet, B and the survival at the switch read, past the guarantee, and
# each policy leaving in month 0: every life dying at ω, every policy lapsing as its APL
# fails, every policy commuting; the loan at its cap, on each branch of the cap, and the
# dynamic lapse at its cap.  Later in the frame, every branch and both sides of each min
# and max the full grid reaches: a premium paid and one the APL carries, the APL failing,
# the APL balance taken from the 年金原資, the loan drawn, below its cap and at it on each
# branch of the cap, the 据置期間's and payout's, a dividend credited, the death
# benefit net of the balances at 0 and above, a surrender paid and one at no value, the
# lapse at 0 before the switch, the switch and its commutation, an instalment, the certain
# form's maturity, the guarantee in payout and past it, a death benefit paid in payout
# after the guarantee (S's defect, kept), the mortality capped at 1 with lives, and the
# dynamic lapse below its cap and at it.
AT_VALUATION = {
    "in deferral between anniversaries at t = 0": lambda x: (
        0 < x.duration_mth_init() < x.annuitisation_t() and x.duration_mth_init() % 12),
    "on an anniversary in deferral at t = 0": lambda x: (
        0 < x.duration_mth_init() < x.annuitisation_t()
        and x.duration_mth_init() % 12 == 0),
    "a premium due at t = 0": lambda x: x.duration_mth_init() > 0 and x.premiums(0) > 0.0,
    "at the switch at t = 0": lambda x: x.duration_mth_init() == x.annuitisation_t(),
    "in payout at t = 0": lambda x: x.duration_mth_init() > x.annuitisation_t(),
    "an instalment after the first at t = 0": lambda x: (
        x.duration_mth_init() > x.annuitisation_t() and x.annuity_pp(0) > 0.0),
    "the fund carried at d_0": lambda x: x.av_pp_prev_anniv_init() > 0.0,
    "an APL balance carried": lambda x: x.apl_on() and x.apl_bal_init() > 0.0,
    "the APL engaged with no balance yet at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.apl_on() and x.apl_bal_init() == 0.0
        and x.apl_engaged(x.duration_init())),
    "a loan carried": lambda x: x.loan_pp_init() > 0.0,
    "dividends carried": lambda x: x.div_acc_pp_init() > 0.0,
    "B read from the row": lambda x: x.annuity_amount_pp_init() > 0.0,
    "the survival at the switch read": lambda x: x.surv_to_payout_init() > 0.0,
    "past the guarantee at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.payout_form() == "life_guar"
        and not _guaranteed(x, 0) and _payout(x, 0)),
    "every life dying in month 0": lambda x: (
        x.duration_mth_init() > 0 and x.mort_rate(0) == 1.0),
    "every policy lapsing in month 0": lambda x: (
        x.duration_mth_init() > 0 and x.lapse_rate(0) == 1.0),
    "every policy commuting in month 0": lambda x: (
        x.duration_mth_init() == x.annuitisation_t() and x.commute_rate() == 1.0),
    "the loan at its cap in the 据置期間 at t = 0": lambda x: (
        x.loan_pp_init() > 0.0 and x.duration_init() < x.annuitisation_y()
        and x.duration_init() > x.pricing_basis("loan_draw_year")
        and x.loan_pp_init() == _loan_cap(x, x.duration_init())),
    "the loan at its cap in payout at t = 0": lambda x: (
        x.loan_pp_init() > 0.0 and x.duration_init() >= x.annuitisation_y()
        and x.loan_pp_init() == _loan_cap(x, x.duration_init())),
    "the dynamic lapse at its cap at t = 0": lambda x: (
        x.duration_mth_init() > 0
        and x.lapse_dyn_factor(0) == x.pricing_basis("lapse_dyn_cap")),
}
IN_FRAME = {
    "a premium paid": lambda x, t: x.premiums(t) > 0.0,
    "a premium the APL carries": lambda x, t: (
        x.apl_on() and x.is_active(t) and x.duration_mth(t) % 12 == 0
        and _anniv(x, t) < x.premium_term_y() and x.apl_engaged(_anniv(x, t))),
    "the APL failing": lambda x, t: (
        x.apl_on() and x.is_active(t) and _anniv(x, t) < x.premium_term_y()
        and x.apl_bal(_anniv(x, t)) > x.cv_pp(_anniv(x, t))),
    "the APL balance taken from the 年金原資": lambda x, t: (
        x.apl_on() and x.duration_mth(t) == x.annuitisation_t()
        and x.apl_bal(x.annuitisation_y()) > 0.0),
    "the loan drawn": lambda x, t: x.policy_loans(t) > 0.0,
    "the loan below its cap in the 据置期間": lambda x, t: _loan_by_cap(x, t, False, False),
    "the loan at its cap in the 据置期間": lambda x, t: _loan_by_cap(x, t, False, True),
    "the loan below its cap in payout": lambda x, t: _loan_by_cap(x, t, True, False),
    "the loan at its cap in payout": lambda x, t: _loan_by_cap(x, t, True, True),
    "a dividend credited": lambda x, t: (
        x.is_active(t) and x.duration_mth(t) % 12 == 0
        and x.div_credit_pp(_anniv(x, t)) > 0.0),
    "the death benefit net of the balances at 0": lambda x, t: (
        x.pols_death(t) > 0.0 and x.db_at_m(x.duration_mth(t) + 1) > 0.0
        and x.db_net_at_m(x.duration_mth(t) + 1) == 0.0),
    "the death benefit net of the balances above 0": lambda x, t: (
        x.claims(t, _code(x, "DEATH")) > 0.0),
    "a surrender paid": lambda x, t: x.claims(t, _code(x, "LAPSE")) > 0.0,
    "a surrender at no value": lambda x, t: (
        x.pols_lapse(t) > 0.0 and x.cv_net_at_m(x.duration_mth(t) + 1) == 0.0),
    "the lapse at 0 before the switch": lambda x, t: (
        x.is_active(t) and not _payout(x, t) and x.lapse_rate(t) == 0.0),
    "the switch": lambda x, t: x.duration_mth(t) == x.annuitisation_t(),
    "a commutation paid": lambda x, t: x.claims(t, _code(x, "COMMUTATION")) > 0.0,
    "an instalment paid": lambda x, t: x.claims(t, _code(x, "ANNUITY")) > 0.0,
    "the certain form's maturity": lambda x, t: x.pols_maturity(t) > 0.0,
    "inside the guarantee in payout": lambda x, t: _guaranteed(x, t) and x.pols_if(t) > 0,
    "past the guarantee in payout": lambda x, t: (
        x.payout_form() == "life_guar" and _payout(x, t) and not _guaranteed(x, t)
        and x.pols_if(t) > 0.0),
    "a death benefit paid past the guarantee, S's defect": lambda x, t: (
        x.payout_form() == "life_guar" and _payout(x, t) and not _guaranteed(x, t)
        and x.claims(t, _code(x, "DEATH")) > 0.0),
    "the mortality capped at 1 with lives": lambda x, t: (
        x.is_active(t) and x.mort_rate(t) == 1.0 and x.pols_if(t) > 0.0),
    "the dynamic lapse below its cap": lambda x, t: (
        x.is_active(t) and 1.0 < x.lapse_dyn_factor(t) < x.pricing_basis("lapse_dyn_cap")),
    "the dynamic lapse at its cap": lambda x, t: (
        x.is_active(t) and x.lapse_dyn_factor(t) == x.pricing_basis("lapse_dyn_cap")),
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
    :func:`_rule_breaches`'s, with the row's :func:`_branches` and the kinds of claims it
    pays together, with each month whose total is apart from them (:func:`_kinds_paid`),
    and a row that raises is recorded as raising, which the rules test reports.
    """
    try:
        proj = projection(model, key)
        record = _rule_breaches(proj)
        record["branches"] = _branches(proj)
        record["paid"], record["apart"] = _kinds_paid(proj)
        record["failed"] = None
    except Exception as err:                    # recorded, and reported by the rules test
        record = {"negative": [], "early": [], "ahead": [], "raised": [],
                  "branches": set(), "paid": set(), "apart": [], "failed": _raised(err)}
    finally:
        _release(model, key, collect=True)
    records[case] = record
    return record


def _record_of(request, records, case):
    """The record of ``case``, from the case that compared its row or, failing it, now,
    on the pair of models that holds its S point (:func:`_pair`)."""
    if case not in records:
        sec = _pair(request, case[1])[1]
        _settle(records, case, sec, _row_key(sec, *case))
    return records[case]


# ---------------------------------------------------------------------------
# What the splice's other tests read


# The count's share and the annuitant's survival, each 0 before issue, which the guard
# test asks there; and the count and its share at t = proj_len() too, at the shipped
# mort_be_factor_payout alone, at which the terminal age's rate is 1: below 1, lives are
# left at the frame's end in both models (S's defect, LEFT_AT_END).
BEFORE_ISSUE = ("pols_if_frac", "lives_if")
CARRIED = ("pols_if", "pols_if_frac")


def _outside_cover_faults(p, where):
    """Where ``p``, an ItemSpace, departs from OUTSIDE_COVER.

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each of its four timings, and
    ``claims`` at each kind and their total, ``ALL``, in every month before issue and at
    ``t = proj_len()``, the first month after cover, which the count's look-ahead reads,
    against :data:`OUTSIDE_COVER`; :data:`CARRIED`, the count and its share, 0 there too,
    the certain form's matured and every life on the life form having died in the terminal
    age, whose rate is 1 on the shipped table at the shipped best-estimate factor alone
    (below 1, lives are left at the frame's end, :data:`LEFT_AT_END`); and
    :data:`BEFORE_ISSUE` 0 before issue.  Then whether any of :data:`IN_COVER_ONLY` was
    evaluated at a month outside cover, and any of :data:`BY_POLICY_MONTH` and
    :data:`BY_ANNIVERSARY` at a policy month or an anniversary the policy does not have,
    by these calls or by whatever the ItemSpace evaluated before them: on a swept point its
    reports and its checks.  A cell that raises is reported as a fault too, so the scan
    goes on.
    """
    faults = []

    def ask(name, args, want):
        try:
            got = p.cells[name](*args)
        except Exception as err:            # reported, so the scan goes on
            faults.append(f"{where}: {name}{args} raised {_raised(err)}")
            return None
        if got != want or type(got) is not type(want):
            faults.append(f"{where}: {name}{args} = {got!r}, not {want!r}")
        return got

    end = p.proj_len()
    for t in range(p.t_entry()):
        for name in BEFORE_ISSUE:
            ask(name, (t,), 0.0)
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [(name, (t,), 0.0) for name in CARRIED]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in (*KINDS, "ALL")]
        for name, args, want in calls:
            ask(name, args, want)
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    last = p.end_mth()
    held = {name: sorted(u for u in p.cells[name].keys() if not 0 <= u <= last)
            for name in BY_POLICY_MONTH}
    held.update({name: sorted(s for s in (k[0] if isinstance(k, tuple) else k
                                          for k in p.cells[name].keys()) if s < 0)
                 for name in BY_ANNIVERSARY})
    held = {name: keys for name, keys in held.items() if keys}
    if held:
        faults.append(f"{where}: evaluated at a policy month it does not have: {held}")
    return faults


def _every_state_months(p):
    """The S months S point ``p``, an ItemSpace of S, is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month to 25,
    through which the first premium's year, the first cash value and the second premium
    run; each anniversary and the month before it and after it to the switch, every fifth
    past it; the last premium, the 払込満了, the switch and the guarantee's end, each with
    the months either side; and the last 13 months.  With ``JPLIB_SEC_FULL=1``, every
    month.  Never a month after every policy has left, past the APL's lapse or a
    commutation of every policy, which :func:`_states` sets aside.
    """
    end, n, paid = p.proj_len(), p.annuitisation_t(), 12 * p.premium_term_y()
    if SEC_FULL:
        months = set(range(1, end))
    else:
        guarantee = n + 12 * p.guar_term_y() if p.payout_form() == "life_guar" else n
        events = (paid - 12, paid, n, guarantee)
        months = {*range(1, 26), *range(end - 13, end),
                  *(at + e for at in events for e in (-1, 0, 1)),
                  *(a + e for a in range(12, end, 12) if a <= n or a % 60 == 0
                    for e in (-1, 0, 1))}
    return sorted(d for d in months if 0 < d < end)


def _left(p, d):
    """Whether every policy of S point ``p`` has left by its month ``d``: its count 0."""
    return p.pols_if(d) == 0.0


def _states(s, points):
    """Each ``(S point, month)`` of :func:`_every_state_months` on ``points`` of ``s``
    whose count is above 0, and each that every policy has left, set aside: ``(reached,
    aside)``."""
    labels = s.Data.model_point_table().index
    reached, aside = [], []
    for key, point_id in zip(point_keys(s), labels):
        if point_id not in points:
            continue
        p = projection(s, key)
        for d in _every_state_months(p):
            (aside if _left(p, d) else reached).append((point_id, d))
    return reached, aside


def _restated(root, s, states, points, edits=None):
    """The twins of ``points`` of ``s`` and a row in force at each of ``states``, ``(S
    point, month)``, built by the generator out of ``s`` into a copy of the product
    directory whose other inputs ``edits`` changes: ``(folder, table)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=(), derived_refs={})
    table, _ = build_sec_table(spec, s)
    policies = s.Data.model_point_table().loc[list(points), "policy_id"]
    table = table[table["source_policy_id"].isin(policies)]
    return _sec_inputs(root, table, edits), table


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


def _refusals(model):
    """What ``Data`` and ``proj_len()`` refuse of the table ``model`` reads: ``Data``'s
    refusal of the table, or each row's ``proj_len()``'s, each by the line that names it.
    Each row is released once asked (:func:`_release`)."""
    try:
        model.Data.model_point_table()
    except Exception as err:                    # reported, with the rows' states
        return [f"Data: {_raised(err)}"]
    refused = []
    for key in point_keys(model):
        try:
            projection(model, key).proj_len()
        except Exception as err:                # reported, so every row is asked
            refused.append(_raised(err))
        _release(model, key)
    return refused


def _refused_in_force(folder):
    """What ``Data`` and ``proj_len()`` refuse of the table in ``folder``
    (:func:`_refusals`), on a model read for it and closed."""
    model = mx.read_model(folder, name=_name("every"))
    try:
        return _refusals(model)
    finally:
        _release_all(model)
        model.close()


_LEFT = ("policy_count must be above 0 on a policy in force, duration_mth above 0: a "
         "point whose policies have all lapsed, commuted or died owes nothing")


# ---------------------------------------------------------------------------
# The splice: T2, T3 and what their rows show
#
# Every test that reads the splice's models is in this class, whose fixtures they are, so
# that the two models are closed before the committed model is swept (spliced).


class TestTheSplice:
    """T2 and T3 on the splice's grid, and the tests that read its models or its rows'
    records: the rules, the guards on its future rows, the block, the core's reach, the
    kinds of claims its rows pay together, the codes C4's also asks of them, and every
    state S reaches."""

    # ---------------------------------------------------------------------------
    # T2 -- the splice

    @pytest.mark.parametrize(
        "kind, s_point, month",
        [_case(case, CORE_SPLICES, _case_id(*case)) for case in SPLICES])
    def test_an_in_force_point_continues_its_s_projection(self, request, splice_records,
                                                          kind, s_point, month):
        """Opened with S's state at month d, the point is S from d on, in every cell of S's.

        This is the test that says the opening state is complete: a state column the SEC row
        did not carry, or carried from the wrong instant, would make SEC part from S here,
        and nowhere else, because on a point issued at ``t = 0`` the two clocks coincide and
        the opening state is the issue value.  For the same reason it is the test that
        catches a policy month passed as ``t`` (R1a) and a recursion based at the wrong
        month.  A priced variant's row is compared on the pair of models read on its
        pricing table (:func:`_pair`).  The frame comparisons read SEC row ``t`` against S
        row ``t + d`` in every
        column of ``result_cf`` and ``result_pols`` both reports hold, and fail frames that
        end apart.  The cell comparison then evaluates every cell of S's but
        :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month
        ``d`` on, moved onto SEC's clock: the count at every timing, the annuitant's
        survival, the fund at every anniversary from ``d_0`` and its three timings, the
        balances of the APL, the loan and the dividends, the values net of them, the
        基本年金額, its factors and the commuted value, and every instalment, among them;
        each anniversary value below ``d_0``, and S's 年金原資 on a row valued after the
        switch, is history the row holds at its opening value (:func:`_arg_map`).  Each
        compares to 1e-9 relative with no absolute floor, but the residuals, which keep the
        floor of 1e-9 (:func:`_compare`).  An S cell this model lacked would fail it.  A
        check is a verdict on its frame, and the row's frame is S's from ``d`` on: where S
        decides a verdict at a month before ``d`` (:data:`DECIDED_BEFORE`), S's residual
        is asserted past S's tolerance at that month, and the row's verdict True.

        The months straddle the product's events (:data:`SPLICE_MTHS`,
        :data:`POINT_MTHS`): a balance based at the wrong anniversary moves the next
        anniversary's value and every value read from it; a count carried wrong at the
        switch moves every instalment after it; and a basis read from today's pricing table
        rather than the row would move nothing here, the splice's rows being issued on
        today's, which :class:`TestHistory` holds.  The row is then recorded for the rules
        test and released (:func:`_settle`).
        """
        s, sec = _pair(request, s_point)
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        decided = {name: at for (point, name), at in DECIDED_BEFORE.items()
                   if point == s_point and at < month}
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT | set(decided)) == []
            for name, at in decided.items():
                assert abs(s_proj.cells[f"{name}_resid"](at)) > s_proj.roll_fwd_tol, name
                assert (s_proj.cells[name](), sec_proj.cells[name]()) == (False, True), name
        finally:
            _settle(splice_records, (kind, s_point, month), sec, key)

    # ---------------------------------------------------------------------------
    # T3 -- future new business

    @pytest.mark.parametrize(
        "s_point, k",
        [_case(case, CORE_FUTURES, _case_id("future", case[0], -case[1]))
         for case in FUTURES])
    def test_future_new_business_is_the_s_projection_k_months_on(
            self, spliced, splice_records, s_point, k):
        """Issued k months after the valuation date, the point is S's projection k months
        on.

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of cover, in
        ``result_cf`` and every column of ``result_pols`` S's has, and every cell of S's
        but :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own frame,
        moved ``k`` later.  Each compares as the splice compares, with no absolute floor
        but on the residuals (:func:`_compare`).  Before issue every column of
        ``result_cf`` and ``result_pols`` is an exact zero, and the policies arrive in
        month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate or read keyed by an attained age or a policy year has been evaluated
        at a month before issue.  A recursion based at ``t == 0`` rather than at
        ``t_entry()``, or a decrement count that evaluates its rate before asking whether
        the month is in cover, still gives the right numbers.  This is the only test that
        sees the first, and the guard test sees the second too.  The pre-issue rows are
        asserted present before they are asserted zero, in both reports: a frame that opened
        at issue would have none, and its zeros would hold of nothing.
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

    @pytest.mark.parametrize("grid", GRIDS)
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(
            self, request, splice_records, grid):
        """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or
        rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names, the variants among
        them, and points issued later, and on each the reports, the checks and the full
        sweep are run first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument, an anniversary ``s`` or an elapsed policy
          month ``u`` among them.  modelx evaluates one without complaint, and a compiled
          cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A policy month
          turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes negative on
          a point in force past it, and a death benefit read at ``duration_mth(t) + 1``
          goes negative before issue.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion
          based at ``t == 0`` reads the pre-issue zeros, so no number shows it and no
          argument goes negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`).
        * And no call of the full sweep raised: a blank state's reader and the 年金原資 of
          a row in payout, which the full sweep calls where no formula does, are NaN there.

        Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a
        row no case has scanned is scanned here.  The core case covers the core's rows, the
        full case every other row of the full grid, with ``JPLIB_SEC_FULL=1``.  The
        new-business twins in the splice's table are no case's, and are left out: on them
        the clocks coincide, and T1 compares them with S cell by cell.
        """
        cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
        negative, early, ahead, raised, failed = [], [], [], [], []
        for case in cases:
            record, where = _record_of(request, splice_records, case), _case_id(*case)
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
    # Outside cover and the block, on the splice's rows

    @pytest.mark.parametrize("grid", GRIDS)
    def test_the_splice_s_future_rows_hold_their_outside_cover_values(self, spliced, grid):
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate,
        on the splice's rows issued after the valuation date
        (:func:`_outside_cover_faults`).

        The committed table's one point issued after the valuation date is the loan point
        issued 13 months on, which
        :func:`test_every_guarded_cell_holds_its_outside_cover_value` scans, so the same
        scan runs on the splice's future rows, every module switched on: by default that
        point and point 5 issued a month on, whose cover ends at the loan's draw, so that
        the draw's month is the month after cover (:data:`GUARD_FUTURES_CORE`), and with
        ``JPLIB_SEC_FULL=1`` every other, the life form issued 25 months on and the
        variants, the APL in payout among them.  Each row is made afresh, on a model that
        evaluates nothing else of it, and released after.
        """
        sec = spliced[1]
        futures = [case for case in _selected(FUTURES, CORE_FUTURES)
                   if (case in GUARD_FUTURES_CORE) == (grid == "core")]
        faults = []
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

        S point 1's twin, the point restated at month 13 and the point issued 12 months on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..551 and equal S's frame
        added to itself moved 13 months earlier and 12 months later.  A model whose frames
        sat on the policy clock would fail it.
        """
        s, sec = spliced
        cases = (("derived", 1, 13), ("future", 1, -12))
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
        expected = pd.concat([sdf, sdf.set_axis(sdf.index - 13).loc[0:],
                              sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
        assert list(block.index) == list(range(552))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # The core grid's reach

    def test_the_core_grid_reaches_every_branch(self, request, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: both sexes, both
        payout forms, each certain period and each guarantee, the 税制適格特約 on and off,
        the APL, a death-benefit ratio below 1, every policy commuting and a share of them,
        a 据置期間 and none; and each kind of valuation month: on an anniversary and a
        month off one, inside the premium term, inside the 据置期間, at the switch, in
        payout inside the guarantee and past it, and the last covered month.  And of some
        core future case: issued off the valuation anniversaries and on them, more than a
        year on, both sexes, both payout forms and the APL.

        Then, on the splice's models, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use and each kind of valuation instant, and every branch and both sides of every
        ``min`` and ``max`` the full grid reaches, the loan's on each branch of its cap,
        the 据置期間's, which the priced variant alone binds, and payout's.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``JPLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = pd.concat([_s_table_with_variants(), _priced_table()])

        def at(p, column):
            return s_table.at[p, column]

        def life(p):
            return at(p, "payout_form") == "life_guar"

        def n(p):
            return 12 * (int(at(p, "annuity_start_age")) - int(at(p, "issue_age")))

        def paid(p):
            return 12 * int(at(p, "premium_term_y"))

        def guarantee_end(p):
            return n(p) + 12 * int(at(p, "guar_term_y"))

        splices = {
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "the certain form": lambda k, p, d: not life(p),
            "the life form": lambda k, p, d: life(p),
            **{f"{y} instalments": (lambda k, p, d, y=y: not life(p)
                                    and int(at(p, "payout_term_y")) == y)
               for y in (5, 10, 15)},
            **{f"a guarantee of {g} years": (lambda k, p, d, g=g: life(p)
                                             and int(at(p, "guar_term_y")) == g)
               for g in (0, 5, 10)},
            "the 税制適格特約": lambda k, p, d: bool(at(p, "tax_rider")),
            "no 税制適格特約": lambda k, p, d: not bool(at(p, "tax_rider")),
            "the APL": lambda k, p, d: bool(at(p, "apl_on")),
            "a death-benefit ratio below 1": lambda k, p, d: at(p, "db_ratio") < 1.0,
            "every policy commuting": lambda k, p, d: at(p, "commute_rate") == 1.0,
            "a share commuting": lambda k, p, d: 0.0 < at(p, "commute_rate") < 1.0,
            "a 据置期間": lambda k, p, d: int(at(p, "defer_gap_y")) > 0,
            "no 据置期間": lambda k, p, d: int(at(p, "defer_gap_y")) == 0,
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "a month off one": lambda k, p, d: d % 12 != 0,
            "inside the premium term": lambda k, p, d: d < paid(p),
            "inside the 据置期間": lambda k, p, d: paid(p) <= d < n(p),
            "at the switch": lambda k, p, d: d == n(p),
            "in payout": lambda k, p, d: d > n(p),
            "inside the guarantee": lambda k, p, d: life(p) and n(p) < d < guarantee_end(p),
            "past the guarantee": lambda k, p, d: life(p) and d >= guarantee_end(p),
            "in the last covered month": lambda k, p, d: d == COVER[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            **{f"sex {x}": (lambda p, k, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "the certain form": lambda p, k: not life(p),
            "the life form": lambda p, k: life(p),
            "the APL": lambda p, k: bool(at(p, "apl_on")),
        }
        missing = [what for what, holds in splices.items()
                   if not any(holds(*case) for case in CORE_SPLICES)]
        missing += [what for what, holds in futures.items()
                    if not any(holds(*case) for case in CORE_FUTURES)]
        assert not missing, f"no core case reaches: {missing}"

        reached = set()
        for case in sorted(CORE_GRID):
            reached |= _record_of(request, splice_records, case)["branches"]
        missing = [what for what in (*AT_VALUATION, *IN_FRAME) if what not in reached]
        assert not missing, f"no core row reaches: {missing}"
        if SEC_FULL:
            beyond = set()
            for case in GRID:
                if case not in CORE_GRID:
                    beyond |= _record_of(request, splice_records, case)["branches"]
            assert beyond <= reached, (
                f"the full grid alone reaches: {sorted(beyond - reached)}")

    # ---------------------------------------------------------------------------
    # The C step's claims' total and C4's also, on the splice's rows

    @pytest.mark.parametrize("grid", GRIDS)
    def test_no_month_of_a_splice_row_pays_three_kinds(self, request, splice_records,
                                                        grid):
        """No month of a row T2 and T3 compare pays more than two kinds of claims, and each
        month's total, ``ALL``, is the four kinds added left to right from 0.0 and their
        ``sum()``, by ``float.hex`` (JPLIB-SEC-PLAN.md §6.9, *C*).

        So the C step's total, added left to right, is ``Annuity_JP_S``'s ``sum()`` on
        every Python on the splice's rows too, which switch on the commutation of 30% on
        every point, the loan, the dividend and the dynamic lapse, and add the variants,
        the life form with no guarantee among them, whose commuted value is 0
        (:func:`test_the_all_total_is_s_sum_bit_for_bit_and_no_month_pays_three_kinds`).
        Each row was scanned by the case that compared it (:func:`_settle`,
        :func:`_kinds_paid`), and a row no case has scanned is scanned here; the core's
        rows must pay each pair of :data:`PAIRS`, the commutation beside the instalment
        among them, so that the scan meets two kinds at once, and no three.
        """
        cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
        together, apart, failed = set(), [], []
        for case in cases:
            record, where = _record_of(request, splice_records, case), _case_id(*case)
            together |= record["paid"]
            apart += [f"{where}, t = {t}" for t in record["apart"]]
            if record["failed"]:
                failed.append(f"{where}: {record['failed']}")
        assert cases and not failed, failed[:10]
        assert not apart, f"totals apart from the kinds: {apart[:10]}"
        pairs = {kinds for kinds in together if len(kinds) > 1}
        assert pairs <= PAIRS, f"a month pays three kinds or more: {pairs - PAIRS}"
        if grid == "core":
            assert pairs == PAIRS, pairs

    def test_the_c4_comparisons_ask_every_code_on_every_row(self, spliced, spliced_drawn):
        """C4's ``also`` asks every code its cells take, in every month and at every
        anniversary of every row.

        Nothing in a comparison shows what it leaves out: dropped from
        :func:`_annuity_c4_also`, a code is simply not compared, and no formula reads the
        count at ``AFT_DECR``, only at ``BEF_NB``, the roll-forward's look-ahead,
        ``BEF_DECR``, the report, and ``BEF_LAPSE``, nor a kind in the month after the
        frame, nor the fund at a timing past the switch.  So the cells of a code are read
        from the model, each of a month or an anniversary and a timing or a kind
        (:func:`_coded_cells`), the count, the claims and the fund; and what each takes is
        derived in modelx, not read from :data:`CODED`: on a fresh read of the committed
        model, and on every row of the splice grid this run selects, on each of its two
        SEC models, the twins, the rows restated in force and the future rows among them,
        each such cell is asked every code in the caches' one inner width, 0 to 6, at the
        row's first month on the books or its first anniversary the also asks, and the
        codes it takes are those it does not refuse, ``invalid timing`` or ``invalid
        kind`` (:func:`_codes_taken`): the count's four timings, whose 4 to 6, inside the
        width, the count refuses; the fund's three, 4 to 6, whose 0 to 3 the fund
        refuses; and the claims' four kinds and their total, ``ALL``, whose 5 and 6 the
        claims refuse.  :data:`CODED` must name exactly the codes each takes, by the
        model's own References, row by row.

        Then :func:`_annuity_c4_also` is run on a stand-in of each of those rows
        (:class:`_Asked`), one at a time, which records what the also itself asks: it must
        ask each cell of a code at every code the cell takes on the row, in every month of
        the frame and the month after it, or at every anniversary from ``d_0`` to the end
        of cover, and no other, so that a code left out, or one too many, on one kind of
        row fails here, where a union over the rows would pass it.  On one committed row of
        each kind, :data:`ALSO_CORE`, the also is run on the row itself too, and raises
        nothing, and with ``JPLIB_SEC_FULL=1`` on every committed row (J6).  And it must be
        the spec's ``c4_also``, which the conventions' C4 on the committed points passes
        (``jp_sec_support.spec_c4_also``).  Needs no compiler.
        """
        width, found, rows = _inner_width(), [], 0
        fresh = mx.read_model(model_path(SEC), name=_name("codes"))
        try:
            table = fresh.Data.model_point_table()
            assert sorted(kind for kind, *_ in ALSO_CORE) == sorted(set(table["row_kind"]))
            also = set(table.index) if SEC_FULL else {_label(table, *row)
                                                      for row in ALSO_CORE}
            for name, model in (("committed", fresh), ("spliced", spliced[1]),
                                ("drawn", spliced_drawn[1])):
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
                    _annuity_c4_also(stand_in)
                    params = _coded_cells(p)
                    want = {cell: {(k, code) for k in _keys_asked(p, params[cell][0])
                                   for code in codes_}
                            for cell, codes_ in taken.items()}
                    if stand_in.asked != want:
                        apart = {cell: sorted(stand_in.asked.get(cell, set())
                                              ^ want.get(cell, set()))[:4]
                                 for cell in {*want, *stand_in.asked}
                                 if stand_in.asked.get(cell) != want.get(cell)}
                        found.append(f"{where}: asked or missed {apart}")
                    if name == "committed" and label in also:
                        try:
                            _annuity_c4_also(p)
                        except Exception as err:    # reported with the row
                            found.append(f"{where}: the also raised {_raised(err)}")
                    rows += 1
                    if name != "committed":
                        _release(model, key)
        finally:
            _release_all(fresh)
            fresh.close()
        assert rows > len(_committed()) and not found, (rows, found[:10])
        assert SPEC.c4_also is _annuity_c4_also, SPEC.c4_also
        assert spec_c4_also(SEC) is _annuity_c4_also

    # ---------------------------------------------------------------------------
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, s_model, spliced,
                                                         spliced_drawn, tmp_path):
        """Every state ``Annuity_JP_S`` reaches is a valid opening state (T5), but a row
        every policy has left, which is refused.

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in
        force can be, so they must accept each state the S model reaches: a rule exercised
        only on the rows the other tests choose could refuse a state S reaches elsewhere
        (D6).  So each point of S is restated in force by the generator at the edges of its
        windows, or with ``JPLIB_SEC_FULL=1`` at every month of its frame
        (:func:`_every_state_months`), into one table beside its twins: ``Data`` reads it,
        and no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2, T5, precised at
        M10).  Every module the splice switches on moves the states, the loan its balance
        and the 基本年金額 it nets, the dividend its accumulation and the 基本年金額 it adds
        to, the dynamic lapse and the commutation the count; so the test runs on each set of
        inputs on which those states differ (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E
        step*), and asserts which states each moves:

        * S as shipped, its nine points, the modules off, as T1 and the committed rows
          read it (``s_model``);
        * the splice's, its points and the six variants with every module switched on, the
          life form's APL in payout among them, and the guarantee of none, whose commuted
          S pays as deaths;
        * the priced variant's, S point 6 on the pricing table that draws the loan whole
          (``spliced_drawn``), the loan at its cap in the 据置期間, which no state of the
          splice's repeats.

        A month every policy has left is set aside: past point 7's APL lapse, from 97, and
        past point 5's commutation of every policy, from 121, S's count is 0 and the row
        owes nothing; the priced variant's policies never all leave.  ``Data`` refuses
        each, naming every point restated there, by its rule that a policy in force counts
        above 0 policies.
        """
        s, drawn = spliced[0], spliced_drawn[0]
        sets = {"shipped": (s_model, list(S_POINTS), None),
                "spliced": (s, list(s.Data.model_point_table().index), SPLICED_EDITS),
                "drawn": (drawn, list(drawn.Data.model_point_table().index), PRICED_EDITS)}
        leaving = {"shipped": {5, 7}, "spliced": {5, 7}, "drawn": set()}
        found, states, aside = {}, {}, {}
        for tag, (model, points, edits) in sets.items():
            reached, left = _states(model, points)
            assert {p for p, _ in left} == leaving[tag], tag
            folder, rows = _restated(tmp_path / tag, model, reached, points, edits)
            assert len(rows) == len(points) + len(reached)
            states[tag] = rows.set_index(["source_policy_id", "source_mth"])
            refused = _refused_in_force(folder)
            if refused:
                found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
            if not left:
                continue
            folder, rows = _restated(tmp_path / f"{tag}_left", model, left, points, edits)
            labels = rows.loc[rows["row_kind"] == "derived", "point_id"].tolist()
            policies = set(rows.loc[rows["row_kind"] == "derived", "source_policy_id"])
            assert policies == {_policy_of(p) for p in leaving[tag]}, tag
            aside[tag] = (_refused_in_force(folder), labels)
        assert not found, found
        assert set(aside) == {"shipped", "spliced"}
        for tag, (refused, labels) in aside.items():
            assert refused == [f"Data: ValueError: {TABLE}: {_LEFT}; it is not at "
                               f"point_id {labels}"], tag
        shipped, splice = states["shipped"], states["spliced"]
        assert _states_apart(shipped, splice) == {
            "policy_count", "loan_pp_init", "div_acc_pp_init", "annuity_amount_pp_init"}
        for column in STATE:
            assert splice[column].notna().any(), column
        # The priced variant against the splice's point 6, its S point, at the months they
        # share: the loan drawn whole moves its balance and the 基本年金額 it nets.
        priced = states["drawn"].rename(index={_policy_of(16): _policy_of(6)}, level=0)
        assert _states_apart(splice, priced) == {"loan_pp_init", "annuity_amount_pp_init"}


# ---------------------------------------------------------------------------
# T5 -- the states S's defects take out of range

# The inputs on which Annuity_JP_S takes a state out of the range a policy in force can
# have, or projects what its contract does not issue, each one of S's points changed in its
# columns alone (model-sec.md, S's own defects; JPLIB-SEC-PLAN.md §6.9, *S's own defects
# met*): as (S point, the columns it changes, the S months it is restated at, the rule of
# Data's that refuses it).  S reads each without a word; the generator restates each from
# S's own run; and Data refuses the restated table by the first of its rules the row
# breaks, naming the row.
#
# commute, point 1 commuting 150% of its policies at the switch, which drives S's count
#   below 0 with every check passing: a row in deferral breaks the commutation's range
#   first; a row in payout its count's, the count below 0;
# guarantee, point 9 guaranteed for 60 years from 65, past ω, of which S pays 58 of 60
#   instalments while its check passes;
# rider, point 1 at five instalments, the 税制適格特約 claimed where its conditions fail,
#   which S's tax_rider() would refuse but no formula calls;
# flag, point 7 with its apl_on blank, which S's bool reads as True;
# text, point 8 with its loan_on written "off", which S's bool reads as True;
# rate, point 8 with its rate_new blank, which S's max(0.0, ·) loses;
# whole, point 1 at an issue age of 30.6, which S's int reads as 30.
_RANGE = "{} must be a number from 0 to 1"
DEFECT_SETS = {
    "commute": (1, {"commute_rate": 1.5}, (300,), _RANGE.format("commute_rate")),
    "commute_paid": (1, {"commute_rate": 1.5}, (421,),
                     "policy_count must be a number, zero or more"),
    "guarantee": (9, {"guar_term_y": 60}, (430, 1000),
                  "annuity_start_age + guar_term_y must be at most the payout table's "
                  "terminal age for the sex, a guarantee that ends inside the frame"),
    "rider": (1, {"payout_term_y": 5}, (125, 425),
              "the zeisei tekikaku tokuyaku, where claimed, needs a premium_term_y of 10 or "
              "more, an annuity_start_age of 60 or more, and a payout_term_y on the certain "
              "form, or a guar_term_y on the life form, of 10 or more"),
    "flag": (7, {"apl_on": float("nan")}, (50,), "apl_on must be True or False, or 0 or 1"),
    "text": (8, {"loan_on": "off"}, (241,), "loan_on must be True or False, or 0 or 1"),
    "rate": (8, {"rate_new": float("nan")}, (125,), "rate_new must be a finite number"),
    "whole": (1, {"issue_age": 30.6}, (125,), "issue_age must be a whole number"),
}


@pytest.mark.parametrize("tag", sorted(DEFECT_SETS))
def test_a_state_s_s_defects_take_out_of_range_is_refused_by_the_first_rule_it_breaks(
        tmp_path, tag):
    """What S reads without a word, restated in force, is refused by name (T5, D6).

    Each set of :data:`DEFECT_SETS` changes one of S's points in its columns alone, and S
    projects it: no rule of S's refuses it, and each state the generator writes from S's
    run is the state S reached.  The SEC table of those rows, the point's twin among them,
    is refused by ``Data``, naming every row of the point, by the first of its rules the
    row breaks, which the set names: the commutation's range before the count it drives
    below 0, which only a row in payout carries.  So no state S's defects reach is read by
    this model, and none is refused by a rule other than the one that names its cause.
    """
    s_point, changes, months, message = DEFECT_SETS[tag]
    table = _s_table().loc[[s_point]]
    for column, value in changes.items():
        table = table.assign(**{column: table[column].astype(object)})
        table.loc[s_point, column] = value
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table)
    s = mx.read_model(s_folder, name=_name("defect_s"))
    try:
        proj = _point(s, s_point)
        sweep(proj)
        spec = dataclasses.replace(SEC_SPECS[SEC], derived=tuple((s_point, d) for d in months),
                                   future=(), derived_refs={})
        rows, _ = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    if tag == "commute_paid":
        assert (rows.loc[rows["row_kind"] == "derived", "policy_count"] < 0.0).all()
    folder = _sec_inputs(tmp_path / "sec", rows)
    model = mx.read_model(folder, name=_name("defect"))
    try:
        labels = rows["point_id"].tolist()
        if tag == "commute_paid":
            labels = rows.loc[rows["row_kind"] == "derived", "point_id"].tolist()
        _refused(model.Data.model_point_table,
                 f"{TABLE}: {message}; it is not at point_id {labels}")
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# D3's closed-form clock and R2's recursions on the committed points, and D5's chains


def test_every_guarded_cell_holds_its_outside_cover_value(sec_model):
    """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

    On every committed point, in every month before issue and in the first month after
    cover, ``t = proj_len()``, which the count's look-ahead reads, the count and its share
    are 0 before issue and at ``t = proj_len()``, as ``Annuity_JP_S``'s
    ``pols_if(proj_len())`` is, and the annuitant's survival is 0 before issue
    (:func:`_outside_cover_faults`).  So afterwards none of :data:`IN_COVER_ONLY` may hold
    a value from outside cover: ``is_active``'s docstring promises that outside cover no
    cell evaluates a rate, and no table is read at an attained age or a policy year the
    policy does not have.  Nor may :data:`BY_POLICY_MONTH` and :data:`BY_ANNIVERSARY` hold
    a policy month or an anniversary before issue, or a month past cover: ``claims``'
    docstring promises that a death or a lapse outside cover reads no value at a policy
    month the policy does not have.  The scan runs on the committed model as swept, so it
    holds the reports and the checks to these promises too, and asks only what the sweep
    did not; the splice's future rows are scanned afresh
    (:meth:`TestTheSplice.test_the_splice_s_future_rows_hold_their_outside_cover_values`).

    Several of these guards change no number the frame shows: once the counts are zero
    outside cover, every cash flow is too, and an unguarded value multiplies a zero
    count.  They are held here because they are what the docstrings promise a caller,
    and because the C step needs them: a table read at an age or a policy year the
    policy does not have would wrap round in a compiled model rather than fail
    (USLIB-SEC-PLAN.md F4, R1).
    """
    table = sec_model.Data.model_point_table()
    faults = []
    for key, point_id in zip(point_keys(sec_model), table.index):
        faults += _outside_cover_faults(projection(sec_model, key), f"point {point_id}")
    assert not faults, (
        f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))


# The payout best-estimate factors below 1, its domain's accepted edge and a half, at which
# the terminal age's rate is below 1, so that lives are left at the frame's end in both
# models (model-sec.md, S's own defects).
LEFT_AT_END = (0.0, 0.5)


def _payout_factor(factor):
    """The pricing table with ``mort_be_factor_payout`` at ``factor``."""
    def edit(table):
        return table.assign(value=table["value"].where(
            table["item"] != "mort_be_factor_payout", factor))
    return edit


@pytest.mark.parametrize("factor", LEFT_AT_END)
def test_the_lives_left_at_the_frame_s_end_are_s_below_the_shipped_factor(tmp_path, factor):
    """At a payout ``mort_be_factor`` below 1 the frame leaves lives in force at its end,
    as ``Annuity_JP_S`` does (``model-sec.md``, S's own defects).

    At the shipped factor, 1.10, the payout table's rate at its terminal age is 1, which
    takes every life in its first month, so the life form's frame ends empty
    (:data:`CARRIED`).  Below 1, which the factor's domain accepts, the rate is below 1 and
    the last month's survivors are carried out of the frame, with no cash flow after it:
    S keeps them, and so does this model, which keeps every formula of S's.  On S point 9,
    the life form, and its twin, each read with the pricing table at the factor and the
    expense table at no inflation: the last month's count, deaths and annuitant's survival,
    its ``"AFT_DECR"`` count, and the count and the survival at ``t = proj_len()``, what
    leaves the frame, are S's bit for bit, the count above 0 at 0.5 and the whole of the
    payout's count at 0, where no life dies; and the row restated at S month 1,104, the
    terminal age's first month, read from S at the factor by the generator, continues S as
    the splice compares it (:func:`_compare`).  Every check closes on S and on both rows
    that closes on S as shipped.
    """
    edits = {**SPLICED_EDITS, PRICING: _payout_factor(factor)}
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN),
                           model_points=_s_table().loc[[9]], edits=edits)
    s = mx.read_model(s_folder, name=_name("s_end"))
    try:
        s_proj = projection(s, _key(s, 9))
        _sweep_s(s_proj)
        spec = dataclasses.replace(SPEC, derived=((9, 1104),), future=(), derived_refs={})
        table, _ = build_sec_table(spec, s)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", table, edits),
                            name=_name("sec_end"))
        try:
            twin, row = _row(sec, "twin", 9, 0), _row(sec, "derived", 9, 1104)
            end = s_proj.proj_len()
            last = end - 1
            assert twin.proj_len() == end == 1105
            for name, t in (("pols_if", last), ("pols_death", last), ("lives_if", last),
                            ("pols_if", end), ("lives_if", end)):
                assert twin.cells[name](t) == s_proj.cells[name](t), (name, t)
            aft = (twin.pols_if_at(last, _code(twin, "AFT_DECR")),
                   s_proj.pols_if_at(last, _code(s_proj, "AFT_DECR")))
            assert aft[0] == aft[1] == s_proj.pols_if(end) > 0.0
            if factor == 0.0:
                assert s_proj.pols_if(end) == s_proj.pols_if(s_proj.annuitisation_t() + 120)
            assert _compare(s_proj, row, 1104, SPLICE_EXEMPT) == []
            for p in (s_proj, twin, row):
                assert (p.check_pols_roll_fwd(), p.check_lives_roll_fwd(),
                        p.check_net_cf(), p.check_annuity_total()) == (True,) * 4
        finally:
            _release_all(sec)
            sec.close()
    finally:
        _release_all(s)
        s.close()


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """D3 and R2's recursions, on the committed model as it was first swept, cold.

    Both need a model on which nothing had been evaluated yet, which is what the fixture
    held when it made the record asserted here:

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(500)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate
      it at all 501 months from 0.
    * R2: the count's share in payout is the closed form on the share at ``max(n,
      t_entry)``.  On the life-form anchor valued past its guarantee, whose share at the
      valuation date is 1, ``pols_if_frac(12)``, called first, evaluates ``pols_if_frac``
      at 12 alone, the survivors' ratio times 1, where a share read back a month at a time
      would evaluate it at every month from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``.
      A forward recursion, through ``t - 1``, finds the month before already cached and
      stays shallow, but for the fund's chain by anniversary, which a cell of month 0
      opens, the life form's survival, which its first payout month opens at the switch,
      and the payout factor's loop, which :data:`CALL_DEPTH` allows.  A backward
      recursion over the frame, through ``t + 1``, keeps every step within the look-ahead
      but opens a chain as long as the frame, which a compiled model would run on the C
      stack (F7), and fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 500
    assert record["keys"] == [500]
    assert 0.0 < record["pols_if_frac(12)"] < 1.0
    assert record["payout keys"] == [12]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5), or three cells an anniversary back to d_0, the fund's own recursion
# through its timings: the cells above the chain and those below it, the first month's
# rates and Data's first reads of its tables.  Measured at M18 on a model just read, at
# the longest cover with every module on, on either form, issued now or 120 months on: a
# cold net_cf in the last month runs 11 cells beyond its chain on the certain form, whose
# first reads are the lapse table's, and 10 on the life form, the count before new
# business 8, the count's share and the APL's balance 6, the annuitant's survival and the
# dividends 5, the loan 3 and the fund 2; at M17, before the C step, net_cf 10 on either
# form, the APL's balance 7, the dividends 6, the loan 4 and the fund 3.  Term's 16, as
# for uslib's and uklib's Term (USLIB-SEC-PLAN.md D5).  Any chain of two cells a month
# runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# Each chain of the model and the cell that heads it, called cold, each on an ItemSpace
# made afresh: (cell, the timing it takes, or None, and where it is called: "month", the
# frame's last month; "switch", the anniversary of the switch; "year", the last
# anniversary of the frame).  The count, its share recursing through the deferral and
# then reading the annuitant's survival, which recurses to t_entry() on its own; net_cf
# over them, which reaches the 年金原資 and so the fund's chain through the instalment; the
# fund at the switch, three cells a year, av_pp through av_pp_at's two timings, as S
# recurses; and the APL, the loan and the dividends, one cell a year, each reading the
# fund's.
CHAIN_HEADS = (("net_cf", None, "month"), ("pols_if_at", "BEF_NB", "month"),
               ("pols_if_frac", None, "month"), ("lives_if", None, "month"),
               ("av_pp", None, "switch"), ("apl_bal", None, "year"),
               ("loan_pp", None, "year"), ("div_acc_pp", None, "year"))

# The contract's longest covers (held by Data's terminal-age rules and proj_len()):
# issued at issue_age_min, 20, a female point, the life form to the payout table's terminal
# age, 126, 1,273 months, with the APL over seven premiums and a 据置期間 of 33 years, so
# that its balance runs through the payout too; and the certain form with the longest
# deferral, to a start at the deferral table's terminal age, 113, and 13 instalments, 1,272
# months, its fund's chain 93 years.  Every other module is switched on in both
# (SWITCHED_ON), and neither claims the 税制適格特約 where it fails.
YOUNGEST = 20
LONGEST = {"life": {"premium_term_y": 7, "defer_gap_y": 33, "annuity_start_age": 60,
                    "payout_form": "life_guar", "guar_term_y": 10, "apl_on": 1,
                    "tax_rider": 0},
           "certain": {"premium_term_y": 30, "defer_gap_y": 63, "annuity_start_age": 113,
                       "payout_form": "certain", "payout_term_y": 13, "tax_rider": 1}}


def _longest_rows():
    """The longest covers, every module on, issued now and 120 months on, and each row's
    frame and ``t_entry()``.

    S point 8's twin, the female anchor cell, issued at 20 on each form of :data:`LONGEST`
    and every module switched on, and issued now and 120 months on, the shipped
    ``future_horizon_mth``: frames of 1,273 and 1,393 months on the life form and 1,272
    and 1,392 on the certain, whose chains stop at ``t_entry()``.  The shipped tables
    serve each.  Returns ``(rows, frames)``.
    """
    committed = _committed()
    twin = _label(committed, "twin", 8, 0)
    top = committed.index.max()
    rows, frames = [], []
    for i, (form, columns) in enumerate(LONGEST.items()):
        now, later = top + 1 + 2 * i, top + 2 + 2 * i
        pair = committed.loc[[twin, twin]].assign(
            issue_age=YOUNGEST, **columns, **SWITCHED_ON,
            commute_rate=SWITCHED_COMMUTATION).set_axis([now, later])
        rows.append(_set("duration_mth", [later], -120)(pair))
        months = 1273 if form == "life" else 1272
        frames += [(now, months, 0), (later, months + 120, 120)]
    return pd.concat(rows).rename_axis("point_id"), tuple(frames)


# The rows of _longest_rows() the default run calls cold, by months to issue: the rows
# issued 120 months on, the longest frames and the deepest chains; with JPLIB_SEC_FULL=1
# the rows issued now too (J6, as M10 keeps it).
COLD_CORE = frozenset({120})


def _cold_frames():
    """The frames of :func:`_longest_rows` this run calls cold, as it gives them:
    :data:`COLD_CORE`'s by default, and every one with ``JPLIB_SEC_FULL=1`` (J6)."""
    _, frames = _longest_rows()
    return tuple(f for f in frames if SEC_FULL or f[2] in COLD_CORE)


def _deepest_stack(proj, cell, args):
    """The cells on modelx's stack where ``cell(*args)`` on ``proj`` runs deepest, from the
    call down, each by name, as many as the call runs deep; and the cells the stack held
    twice or more at any point of the call, each by name: ``(deepest, recursed)``.

    A chain's deepest path runs through the chain that recurses deepest, and a chain that
    calls another first finds it cached when it recurses through itself.
    """
    mx.start_stacktrace(maxlen=None)
    try:
        proj.cells[cell](*args)
        trace = mx.get_stacktrace(summarize=False)
    finally:
        mx.stop_stacktrace()
    stack, deepest, recursed = [], [], set()
    for event, *rest in trace:
        if event == "ENTER":
            text = next(x for x in rest if isinstance(x, str))
            name = re.search(r"\.(\w+)\(", text).group(1)
            if name in stack:
                recursed.add(name)
            stack.append(name)
            if len(stack) > len(deepest):
                deepest = list(stack)
        else:
            stack.pop()
    return deepest, recursed


def _chain_length(p, cell, args):
    """The length of the chain ``cell(*args)`` heads on ``p``, called cold.

    The annuitant's survival runs one cell a month back to ``t_entry()``.  The count's
    share, and the count and ``net_cf`` over it, run one cell a month back to
    ``t_entry()`` through the deferral; in payout the share is a closed form on the share
    at the switch, month ``tn`` on the valuation clock, so its chain runs from ``tn`` back
    to ``t_entry()``, and on the life form the survival's too, read first as the ratio's
    denominator, then from ``t`` back to ``tn``: the longer of the two.  A point valued in
    payout reads no share of the switch, and on the life form the survival runs from ``t``
    back to ``t_entry()``.  The fund at the switch runs three cells a year back to ``d_0``;
    the APL's balance, on a point with the APL, and the dividends one a year back to
    ``d_0``; and the loan, whose cap from the switch is the 年金原資, read first, the longer
    of the fund's chain to the switch and its own, one a year back to its draw.
    ``net_cf`` reaches the fund's chain through the instalment, shorter than the count's on
    every row it is called on.
    """
    s, d0, n = args[0], p.duration_init(), p.annuitisation_y()
    if cell == "av_pp":
        return 3 * (min(s, n) - d0)
    if cell == "apl_bal":
        return s - d0 if p.apl_on() else 0
    if cell == "div_acc_pp":
        return s - d0
    if cell == "loan_pp":
        return max(3 * (n - d0), s - int(p.pricing_basis("loan_draw_year")))
    entry, life = p.t_entry(), p.payout_form() == "life_guar"
    tn = p.annuitisation_t() - p.duration_mth_init()
    if cell == "lives_if" or s <= tn:
        return s - entry
    if tn < 0:
        return s - entry if life else 0
    return max(tn - entry, s - tn) if life else tn - entry


@pytest.fixture(scope="class")
def cold_calls(tmp_path_factory):
    """Each of :data:`CHAIN_HEADS` called cold in the last month, or at the last
    anniversary, of each row of :func:`_longest_rows` this run calls
    (:func:`_cold_frames`), under modelx's stack trace: ``{(label, cell): (proj_len,
    t_entry, args, chain, stack, recursed)}``, ``chain`` its length
    (:func:`_chain_length`), ``stack`` the cells on the call's deepest path, from the call
    down, and ``recursed`` the cells the stack held twice or more at any point of the call
    (:func:`_deepest_stack`).

    One model is read for each row, and each call is made on an ItemSpace of its own, made
    afresh and released once called (:func:`_release`), so that nothing of the row is
    cached as the call starts and its chain runs its whole length; the first call on each
    model pays Data's first reads of its tables too, which :data:`CHAIN_OVERHEAD` allows,
    and the model is closed once its row's calls are made.  Scoped to
    :class:`TestTheColdChains`, whose two tests read the same calls, which are made once
    and dropped as the class ends.
    """
    rows, _ = _longest_rows()
    folder = _sec_inputs(tmp_path_factory.mktemp("cold"), rows)
    calls = {}
    limit = mx.get_recursion()
    mx.set_recursion(5000)
    with warnings.catch_warnings():
        # modelx warns as its stack trace starts and stops, which is all this does with it.
        warnings.filterwarnings("ignore", "call stack trace", UserWarning)
        try:
            for label, _, _ in _cold_frames():
                model = mx.read_model(folder, name=_name("cold"))
                try:
                    key = _key(model, label)
                    for cell, timing, where in CHAIN_HEADS:
                        p = projection(model, key)
                        last = {"month": p.proj_len() - 1, "switch": p.annuitisation_y(),
                                "year": p.proj_years() - 1}[where]
                        args = (last,) if timing is None else (last, _code(p, timing))
                        calls[label, cell] = (p.proj_len(), p.t_entry(), args,
                                              _chain_length(p, cell, args),
                                              *_deepest_stack(p, cell, args))
                        del p
                        _release(model, key, collect=True)
                finally:
                    _release_all(model)
                    model.close()
        finally:
            mx.set_recursion(limit)
    return calls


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
    the first, and no ``+`` or ``%`` with text either side (:func:`_is_text`).  A ``+`` on
    numbers, ``duration_mth_init() + t``, builds none.  This is uklib's form whole
    (UKLIB-SEC-PLAN.md, M10): at stage E this model's timings and kinds were strings,
    ``"BEF_NB"`` and ``"DEATH"``, which its chain cells compared, and the half that
    refuses every other string constant waited for the C step, which made them int codes.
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


# The cells the chains recurse through: the count's share, the annuitant's survival, the
# fund and its timings, and the three balances.  Each must be among those the test below
# checks.
CHAIN_CELLS = frozenset({"pols_if_frac", "lives_if", "av_pp", "av_pp_at", "apl_bal",
                         "loan_pp", "div_acc_pp"})


class TestTheColdChains:
    """The chains called cold (:func:`cold_calls`): how deep each runs, and that no cell
    one recurses through formats a refusal."""

    def test_every_chain_runs_one_cell_a_month_from_a_cold_start(self, cold_calls):
        """Called cold, each chain runs one cell a month back to ``t_entry()``, or three an
        anniversary back to ``d_0``, no more (D5); the count's share in payout runs its
        chain from the switch, a closed form on the share there.

        No number shows how deep a chain runs, and a compiled model runs it on the C stack,
        so a chain of two cells a month, which gives the same numbers, needs twice the stack
        on every platform (F7).  On an ItemSpace made afresh nothing is cached, so modelx's
        stack trace counts how deep a call runs, against its chain's length
        (:func:`_chain_length`) and :data:`CHAIN_OVERHEAD` more: each of
        :data:`CHAIN_HEADS` in the last month of the frame, or at the last anniversary,
        each on an ItemSpace of its own, at the longest cover of each payout form, issued
        at 20 with every module on, now and 120 months on (:func:`_longest_rows`,
        :func:`cold_calls`), each row's frame asserted first, as uslib's §7.5 *Record —
        M5* and uklib's M1 ask: by default the rows issued 120 months on, the longest
        frames (:data:`COLD_CORE`).  The fund's chain is three cells a year, ``av_pp``
        through ``av_pp_at``'s two timings, :mod:`~.Annuity_JP_S`'s own recursion.
        """
        found = []
        for label, months, entry in _cold_frames():
            for cell, _, _ in CHAIN_HEADS:
                frame, first, args, chain, stack, _ = cold_calls[label, cell]
                assert (frame, first) == (months, entry), label
                depth = len(stack)
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where its chain is {chain} and "
                                 f"{CHAIN_OVERHEAD} more are allowed")
        assert not found, found

    def test_no_cell_a_chain_recurses_through_formats_a_refusal(self, cold_calls,
                                                                sec_model):
        """No cell a cold call's deepest path holds more than once formats a refusal
        (JPLIB-SEC-PLAN.md §0, after UKLIB-SEC-PLAN.md's M10).

        A compiled cell's C frame holds the code that formats each of its messages, whether
        a run reaches it or not, and a chain holds a frame of each cell it recurses through
        at each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
        recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB
        of C stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So
        every refusal of this model whose message is formatted sits in a cell no chain
        recurses through: ``proj_len()``, which every report reads first, and
        ``mort_rate_at_age``, which names an age below its table, held once at a chain's
        foot.  At the longest covers, each of :data:`CHAIN_HEADS` is called cold
        (:func:`cold_calls`).  A cell the stack held twice or more at any point of the call
        is one a chain recurses through, on the deepest path or on a chain that runs once
        the deepest is cached; none of them may raise other than one exception on one
        string constant, nor build text or hold any other string constant anywhere in its
        formula (:func:`_text_faults`): the frame holds a message's code whether or not
        its branch runs.
        :data:`CHAIN_CELLS` must be among the cells checked, or the test would check less
        than it says.
        """
        found, checked = [], set()
        for label, _, _ in _cold_frames():
            for cell, _, _ in CHAIN_HEADS:
                _, _, args, chain, stack, recursed = cold_calls[label, cell]
                assert len(stack) >= chain, (label, cell, len(stack))
                checked |= recursed
                for name in sorted(recursed):
                    faults = _text_faults(sec_model.Projection.cells[name])
                    if faults:
                        found.append(f"point {label}: {cell}{args}: {name}, which the call "
                                     f"recurses through, formats text: {faults}")
        assert CHAIN_CELLS <= checked, sorted(checked)
        assert not found, found


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_count_rolls_forward_through_new_business_and_decrements(sec_model):
    """The count leaves month t by its deaths, lapses, commutations and maturities, and by
    nothing else.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the four outflows of month ``t``, to 1e-12 of a
    policy: on the life form the guarantee's deaths fall in its last month, and the
    certain form's last instalment matures the contract.  The count carried into the next
    month is exactly the end-of-month count, ``pols_if_at(t, "AFT_DECR")``, in every month,
    the last among them, where at the shipped References it is 0: the certain form has
    matured, and on the life form the mortality cap binds at the terminal age, every life
    dying in its first month.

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
            out = (p.pols_death(t) + p.pols_lapse(t) + p.pols_commute(t)
                   + p.pols_maturity(t))
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out, abs=1e-12), (point_id, t)
            assert p.pols_if_at(t, aft) == p.pols_if_at(t + 1, bef_nb), (point_id, t)
        assert p.pols_if_at(last, aft) == 0.0 and p.pols_if_at(last + 1, bef_nb) == 0.0
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        carried = (pols["pols_if"] - pols[list(OUTFLOWS)].sum(axis=1)).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id


# What T4 multiplies policy_count by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The rows T4 scales by default, as (row_kind, S point, source_mth), between them nonzero
# in every counted cell with every module switched on that needs no state the row lacks:
# the anchor cell at 125, in its premium term, its loan drawn at t = 115, its switch, its
# commutation and its ten instalments and its maturity all in the frame, nonzero in every
# one but pols_new_biz, as every row in force before its draw is; and the loan point issued
# 13 months on, nonzero in every one but pols_if_init, as every row issued at or after the
# valuation date is, a twin among them.  Every other row, the twins among them, is scaled
# on the full grid (J6).
COUNT_CORE = (("derived", 1, 125), ("future", 8, -13))

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 where the instalments overtake the premiums.
CANCELLING = frozenset({"net_cf"})


def _switched(table):
    """The committed ``table`` with every module that ships off switched on where the row
    needs no state it lacks: a declared dividend, the new-business rate above the rate at
    issue and a partial commutation on every row, and the 契約者貸付 on every row valued at
    or before its draw, the loan point's rows keeping theirs."""
    loan = table["loan_on"].astype(bool) | (table["duration_mth"] <= 12 * 20)
    commute = table["commute_rate"].where(table["commute_rate"] != 0.0,
                                          SWITCHED_COMMUTATION)
    return table.assign(div_rate=SWITCHED_ON["div_rate"], rate_new=SWITCHED_ON["rate_new"],
                        commute_rate=commute, loan_on=loan.astype(int))


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path, grid):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same per
    policy.

    The committed table with every module that ships off switched on (:func:`_switched`),
    and a copy of it with every count multiplied by :data:`COUNT_FACTOR`, are read side by
    side: the modules are columns, so that every flow is nonzero on some point, the loan is
    drawn, the dividends add to the 基本年金額 and a share commutes.  On every point
    ``result_cf`` and the counts of ``result_pols`` are 2.5 times the switched table's,
    element by element, to 1e-12 relative: a scaled count is a computed float, which may
    come back from the CSV within two ulps (``jp_sec_support``'s module docstring).  The
    per-policy columns, :data:`PER_POLICY`, are the switched table's exactly: the
    annuitant's survival, the four rates and the three values.  So is every other cell of
    :data:`COUNTED`, at every argument the sweep of the switched table's point cached,
    :data:`CANCELLING`'s to 1e-12 of its largest magnitude on the point, where it crosses
    0: the count at each timing and the claims of each kind, which no report shows, and the
    residuals, a rounding about 0 on that many policies, to the residuals' floor of 1e-9;
    and the count in force at the valuation date, ``pols_if_init()``, which no formula of
    this model reads, asked once.
    And every cell outside :data:`COUNTED` (the share, the survival, the fund and the
    balances, the 基本年金額 and its factors, every rate, both clocks, the flags) agrees bit
    for bit at every argument that sweep cached.  So a flow that dropped the count, or read
    it as whole policies, which a table of counts of 1 hides from every comparison with S
    and a count doubled hides here, fails.  Each counted cell but the residuals is nonzero
    on some point of the core.  The default run scales the core's rows and
    ``JPLIB_SEC_FULL=1`` every other (:data:`GRIDS`).
    """
    table = _switched(_committed())
    rows = _rows_of(table, COUNT_CORE, grid)
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled"))
    counted = sorted(COUNTED - set(REPORTS))
    nonzero = set()
    try:
        for key, scaled_key, label in zip(point_keys(base), point_keys(scaled),
                                          table.index):
            if label not in rows:
                continue
            one, many = projection(base, key), projection(scaled, scaled_key)
            _sweep_s(one)
            one.pols_if_init()          # which no formula reads, asked so that it is held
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
            for name in counted:
                floor = 1e-9 if name in RESIDUALS else 0.0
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
            _release(base, key)
            _release(scaled, scaled_key)
    finally:
        _release_all(scaled)
        scaled.close()
        _release_all(base)
        base.close()
    if grid == "core":
        want = set(counted) - RESIDUALS
        assert want <= nonzero, f"0 on every point: {sorted(want - nonzero)}"


# The rows the ten-million-policy test projects by default, as (row_kind, S point,
# source_mth), a row of each kind: the life-form anchor's twin, its frame the longest of
# the table's; the anchor cell at 420, its switch and its commutation in month 0; and the
# loan point issued 13 months on.  On the core each scaled residual's largest exceeds its
# unscaled tolerance.  Every other row runs on the full grid (J6).
TEN_MILLION_CORE = (("twin", 9, 0), ("derived", 1, 420), ("future", 8, -13))


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_ten_million_policies(tmp_path, grid):
    """The checks whose residuals count policies scale their tolerances with the count,
    and close at 1e7.

    A residual is rounding on that many policies, so ``check_pols_roll_fwd`` holds its
    residual to ``roll_fwd_tol``, 1e-10, times ``max(policy_count(), 1)``, and
    ``check_net_cf`` to ``roll_fwd_tol`` times ``max(premium_pp(), 1)`` times the same,
    where ``Annuity_JP_S``'s tolerances are a policy's: at the counts the other tests use,
    one policy or less, the two are one.  The other checks are per policy, and do not
    move.  So the committed points are projected from a copy where each counts ten million
    policies, the core's rows by default and every other with ``JPLIB_SEC_FULL=1``
    (:data:`TEN_MILLION_CORE`, :data:`GRIDS`): every check closes on each, and on some
    point of the core the largest residual of each of the two exceeds its unscaled
    tolerance, so the scaling is what closes it (USLIB-SEC-PLAN.md §5.2, T4, precised at
    M10).
    """
    table = _committed()
    rows = _rows_of(table, TEN_MILLION_CORE, grid)
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e7)),
                          name=_name("ten_million"))
    checks = ("check_pols_roll_fwd", "check_lives_roll_fwd", "check_fund", "check_cv_cap",
              "check_annuity_total", "check_net_cf", "check_mort_graduation")
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if point_id not in rows:
                continue
            p = projection(model, key)
            assert p.policy_count() == 1e7
            for check in checks:
                assert getattr(p, check)() is True, (point_id, check)
            n, tol = p.proj_len(), p.roll_fwd_tol
            worst = {
                "check_pols_roll_fwd_resid": max(
                    abs(p.check_pols_roll_fwd_resid(t)) for t in range(n)) - tol,
                "check_net_cf_resid": max(
                    abs(p.check_net_cf_resid(t)) for t in range(n))
                - tol * max(p.premium_pp(), 1.0)}
            past |= {check for check, over in worst.items() if over > 0.0}
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    if grid == "core":
        assert past == {"check_pols_roll_fwd_resid", "check_net_cf_resid"}, past


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 9 the twins of S's points; 10 to 14 the anchor
# cell at 125, 360, 420, 431 and 527; 15, point 2 at 200; 16, point 3 at 168; 17 to 19, the
# life-form point 4 at 245, inside its guarantee, 365, past it, and 864, its last month;
# 20, point 5 at its switch, 120; 21, point 6 at 250; 22 to 24, the APL point at 30, 50 and
# 96; 25 and 26, the loan point at 241 and 425; 27 to 29, the life-form anchor at 430, 541
# and 1,104; and 30, the loan point issued 13 months on.  A {file} in a message is the
# file's name: every case is read by one model, from a file of its own, labelled otherwise
# than by position (the malformed fixture).  Each range is held one float past its edge,
# ``math.nextafter``, which pandas' default parser reads back exactly here.

ALL_POINTS = list(range(1, 31))
assert ALL_POINTS == list(_committed().index)

# The float next below 0 and next above 1, the first values outside a share's range or a
# domain from 0 (the parser reads each back exactly).
_BELOW = math.nextafter(0.0, -1.0)
_ABOVE = math.nextafter(1.0, 2.0)


def _drop(column):
    return lambda table: table.drop(columns=column)


def _rule(what, points):
    return f"{{file}}: {what}; it is not at point_id {points}"


def _flag(column, points):
    return _rule(f"{column} must be True or False, or 0 or 1", points)


def _present(column, domain, what, points):
    return _rule(f"{column} must be {domain} {what}", points)


def _blank(column, what, points):
    return _rule(f"{column} must be blank but {what}, where no formula reads it", points)


_FINITE = "a finite number, 0 or more"
_APL = ("on a point with apl_on valued at its first anniversary or later, duration_mth 12 "
        "or more")
_LOAN = ("on a point with loan_on valued after the draw, duration_mth above 12 "
         "loan_draw_year, 240")
_DIV = ("on a point valued at its first anniversary or later, duration_mth 12 or more, "
        "and at or before the switch, 12 (annuity_start_age - issue_age)")
_AMOUNT = ("on a point valued after the switch, duration_mth above 12 (annuity_start_age "
           "- issue_age)")
_SURV = ("on a life-form point valued after the switch inside its guarantee, duration_mth "
         "above 12 (annuity_start_age - issue_age) and below that plus 12 guar_term_y")
_RIDER = ("the zeisei tekikaku tokuyaku, where claimed, needs a premium_term_y of 10 or "
          "more, an annuity_start_age of 60 or more, and a payout_term_y on the certain "
          "form, or a guar_term_y on the life form, of 10 or more")
_SUM_AGE = "annuity_start_age must be issue_age + premium_term_y + defer_gap_y"

MALFORMED = [
    # A table without a column a formula or a check reads is refused by name, point_id
    # first; the generator's three columns, which no formula reads, are not required.
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *BASIS, *STATE, "policy_id", "sex",
                     "issue_age", "premium_term_y", "defer_gap_y", "annuity_start_age",
                     "premium_pp", "payout_form", "payout_term_y", "guar_term_y",
                     "db_ratio", "tax_rider", "apl_on", "loan_on", "commute_rate",
                     "div_rate", "rate_new")],
    # A label is read by its value, as the family's compiled models read it: each that is
    # not a whole number below 2**53 in size is named, as the file writes it.
    ("a point_id with a fraction", lambda t: t.rename(index={12: 12.5}),
     "{file}: point_id must be a whole number; [12.5] is not"),
    ("two point_ids with fractions", lambda t: t.rename(index={12: 12.5, 20: 20.25}),
     "{file}: point_id must be a whole number; [12.5, 20.25] is not"),
    ("a text point_id", lambda t: t.rename(index={13: "p13"}),
     "{file}: point_id must be a whole number; ['p13'] is not"),
    ("a blank point_id", lambda t: t.rename(index={14: float("nan")}),
     "{file}: point_id must be a whole number; [nan] is not"),
    ("a point_id of 2**53", lambda t: t.rename(index={15: 2 ** 53}),
     f"{{file}}: point_id must be below 2**53 in size; [{2 ** 53}] is not"),
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[10]].assign(policy_id="JP-ANN-9099")]),
     "{file}: point_id [10] appears more than once"),
    ("a blank policy_id", _set("policy_id", [5], float("nan")),
     _rule("policy_id must be text", [5])),
    ("policy_ids written as numbers",
     lambda t: t.assign(policy_id=range(1001, 1001 + len(t))),
     _rule("policy_id must be text", ALL_POINTS)),
    ("a negative count", _set("policy_count", [10], _BELOW),
     _rule("policy_count must be a number, zero or more", [10])),
    ("a blank count", _set("policy_count", [11], float("nan")),
     _rule("policy_count must be a number, zero or more", [11])),
    ("two bad counts", _set("policy_count", [10, 12], -1.0),
     _rule("policy_count must be a number, zero or more", [10, 12])),
    ("a text count", _set("policy_count", [13], "abc"),
     _rule("policy_count must be a number, zero or more", [13])),
    ("an infinite count", _set("policy_count", [13], float("inf")),
     _rule("policy_count must be a number, zero or more", [13])),
    ("a fractional duration", _set("duration_mth", [10], 125.5),
     _rule("duration_mth must be a whole number of months", [10])),
    ("a blank duration", _set("duration_mth", [30], float("nan")),
     _rule("duration_mth must be a whole number of months", [30])),
    ("a text duration", _set("duration_mth", [12], "x2"),
     _rule("duration_mth must be a whole number of months", [12])),
    # numpy casts a float past int64 to the least int64, a policy issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [10], 1e19),
     _rule("duration_mth must be below 2**53 months", [10])),
    ("durations of 2**53 months at two points", _set("duration_mth", [10, 12], 2.0 ** 53),
     _rule("duration_mth must be below 2**53 months", [10, 12])),
    # Every policy of the point has left: past point 7's APL lapse, or point 5's
    # commutation of every policy, S's count is 0, and the row owes nothing.
    ("a count of 0 in force", _set("policy_count", [24, 26], 0.0), _rule(_LEFT, [24, 26])),
    ("issued beyond the horizon", _set("duration_mth", [30], -121),
     _rule("duration_mth must be -120 or more, a policy issued at most 120 months after "
           "the valuation date", [30])),
    # Annuity_JP_S reads each flag with bool(), which reads a blank, NaN, as True and any
    # text, "0" and "False" among it, as True too.  A blank or a number leaves the column's
    # other cells numbers as read; a text cell makes the whole column text as it is read,
    # every cell of which bool() would misread, so every point is named.
    ("a blank flag", _set("apl_on", [7], float("nan")), _flag("apl_on", [7])),
    ("a flag written yes", _set("tax_rider", [3], "yes"), _flag("tax_rider", ALL_POINTS)),
    ("a flag of 2", _set("loan_on", [4], 2), _flag("loan_on", [4])),
    # A row breaking two rules is refused by the first, so that the rules' order is held.
    ("a flag of 2 and an unknown sex",
     _then(_set("loan_on", [4], 2), _set("sex", [4], "X")), _flag("loan_on", [4])),
    ("a flag of a half", _set("apl_on", [1], 0.5), _flag("apl_on", [1])),
    ("an unknown sex", _set("sex", [2], "X"), _rule("sex must be M or F", [2])),
    ("an unknown payout form", _set("payout_form", [3], "joint"),
     _rule("payout_form must be certain or life_guar", [3])),
    ("a fractional issue age", _set("issue_age", [1], 30.5),
     _rule("issue_age must be a whole number", [1])),
    ("a blank issue age", _set("issue_age", [2], float("nan")),
     _rule("issue_age must be a whole number", [2])),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53),
     _rule("issue_age must be below 2**53 in size", [1])),
    ("a text premium term", _set("premium_term_y", [2], "ten"),
     _rule("premium_term_y must be a whole number", [2])),
    ("a premium term of 2**53", _set("premium_term_y", [2], 2.0 ** 53),
     _rule("premium_term_y must be below 2**53 in size", [2])),
    ("a 据置期間 of 2**53", _set("defer_gap_y", [3], 2.0 ** 53),
     _rule("defer_gap_y must be below 2**53 in size", [3])),
    ("a start age of 2**53", _set("annuity_start_age", [5], 2.0 ** 53),
     _rule("annuity_start_age must be below 2**53 in size", [5])),
    ("a fractional guarantee", _set("guar_term_y", [4], 9.5),
     _rule("guar_term_y must be a whole number", [4])),
    ("a guarantee of 2**53", _set("guar_term_y", [9], 2.0 ** 53),
     _rule("guar_term_y must be below 2**53 in size", [9])),
    ("a payout term of 2**53", _set("payout_term_y", [1], 2.0 ** 53),
     _rule("payout_term_y must be below 2**53 in size", [1])),
    ("a start age that is not the sum", _set("annuity_start_age", [1], 66),
     _rule(_SUM_AGE, [1])),
    ("a negative premium term",
     _then(_set("premium_term_y", [3], -1), _set("defer_gap_y", [3], 16)),
     _rule("premium_term_y must be 0 or more", [3])),
    ("a negative 据置期間",
     _then(_set("defer_gap_y", [1], -1), _set("premium_term_y", [1], 36)),
     _rule("defer_gap_y, the sueoki kikan, must be 0 or more", [1])),
    ("no instalment", _set("payout_term_y", [2], 0),
     _rule("payout_term_y must be 1 or more", [2])),
    ("a negative guarantee", _set("guar_term_y", [4], -1),
     _rule("guar_term_y must be 0 or more", [4])),
    ("a premium of 0", _set("premium_pp", [1], 0.0),
     _rule("premium_pp must be a number above 0", [1])),
    ("a blank premium", _set("premium_pp", [2], float("nan")),
     _rule("premium_pp must be a number above 0", [2])),
    ("an infinite premium", _set("premium_pp", [3], float("inf")),
     _rule("premium_pp must be a number above 0", [3])),
    ("a death-benefit ratio past 1", _set("db_ratio", [6], _ABOVE),
     _rule("db_ratio must be a number from 0 to 1", [6])),
    ("a blank death-benefit ratio", _set("db_ratio", [1], float("nan")),
     _rule("db_ratio must be a number from 0 to 1", [1])),
    ("a commutation past 1", _set("commute_rate", [5], _ABOVE),
     _rule("commute_rate must be a number from 0 to 1", [5])),
    ("a negative commutation", _set("commute_rate", [1], _BELOW),
     _rule("commute_rate must be a number from 0 to 1", [1])),
    ("a negative dividend", _set("div_rate", [8], _BELOW),
     _rule("div_rate must be a number, 0 or more", [8])),
    ("a blank dividend", _set("div_rate", [2], float("nan")),
     _rule("div_rate must be a number, 0 or more", [2])),
    ("an infinite dividend", _set("div_rate", [2], float("inf")),
     _rule("div_rate must be a number, 0 or more", [2])),
    ("a blank new-business rate", _set("rate_new", [3], float("nan")),
     _rule("rate_new must be a finite number", [3])),
    ("an infinite new-business rate", _set("rate_new", [1], -float("inf")),
     _rule("rate_new must be a finite number", [1])),
    ("the rider at five instalments", _set("payout_term_y", [1], 5), _rule(_RIDER, [1])),
    ("the rider at nine premiums",
     _then(_set("premium_term_y", [5], 9), _set("defer_gap_y", [5], 1)),
     _rule(_RIDER, [5])),
    ("the rider on a guarantee of five years", _set("guar_term_y", [9], 5),
     _rule(_RIDER, [9])),
    ("the rider from 59",
     _then(_set("premium_term_y", [3], 14), _set("annuity_start_age", [3], 59)),
     _rule(_RIDER, [3])),
    ("a guarantee past the payout table's terminal age", _set("guar_term_y", [9], 58),
     _rule("annuity_start_age + guar_term_y must be at most the payout table's terminal "
           "age for the sex, a guarantee that ends inside the frame", [9])),
    ("a certain period past the payout table's terminal age", _set("payout_term_y", [1], 58),
     _rule("annuity_start_age + payout_term_y must be at most the payout table's terminal "
           "age for the sex, so that the certain form's cover is no longer than the life "
           "form's", [1])),
    # It reads the deferral table's rate of 1 at 109 too, the fund's rule after it.
    ("a start past the deferral table's terminal age",
     _then(_set("defer_gap_y", [1], 50), _set("annuity_start_age", [1], 110)),
     _rule("annuity_start_age must be at most the death_cover_2018 table's terminal age "
           "for the sex, past which the fund's recursion divides by 0", [1])),
    ("a negative deferral rate", _set("int_rate_defer", [1], _BELOW),
     _rule(f"int_rate_defer must be {_FINITE}", [1])),
    ("a blank payout rate", _set("int_rate_payout", [2], float("nan")),
     _rule(f"int_rate_payout must be {_FINITE}", [2])),
    ("an infinite loan rate", _set("loan_rate", [8], float("inf")),
     _rule(f"loan_rate must be {_FINITE}", [8])),
    ("a survival past 1", _set("lives_if_init", [10], _ABOVE),
     _rule("lives_if_init must be a number from 0 to 1", [10])),
    ("a negative survival", _set("lives_if_init", [11], _BELOW),
     _rule("lives_if_init must be a number from 0 to 1", [11])),
    ("a blank survival", _set("lives_if_init", [12], float("nan")),
     _rule("lives_if_init must be a number from 0 to 1", [12])),
    ("a survival below 1 on new business", _set("lives_if_init", [1, 30], 0.9),
     _rule("lives_if_init must be 1 on a policy not yet in force, duration_mth 0 or less",
           [1, 30])),
    ("an annuitant dead in deferral and past the guarantee",
     _set("lives_if_init", [10, 12, 18], 0.0),
     _rule("lives_if_init must be above 0 on a point valued at or before the switch, 12 "
           "(annuity_start_age - issue_age), and on a life-form point valued at or after "
           "its guarantee's end, where an annuitant who has died leaves no contract",
           [10, 12, 18])),
    ("an annuitant dead at the guarantee's end",
     _then(_set("duration_mth", [28], 540), _set("lives_if_init", [28], 0.0)),
     _rule("lives_if_init must be above 0 on a point valued at or before the switch, 12 "
           "(annuity_start_age - issue_age), and on a life-form point valued at or after "
           "its guarantee's end, where an annuitant who has died leaves no contract",
           [28])),
    ("an infinite fund", _set("av_pp_prev_anniv_init", [10], float("inf")),
     _rule("av_pp_prev_anniv_init must be a finite number", [10])),
    ("a blank fund", _set("av_pp_prev_anniv_init", [11], float("nan")),
     _rule("av_pp_prev_anniv_init must be a finite number", [11])),
    ("a fund at the issue anniversary", _set("av_pp_prev_anniv_init", [1, 30], 1.0),
     _rule("av_pp_prev_anniv_init must be 0 at the issue anniversary, duration_mth below "
           "12", [1, 30])),
    ("a fund in the first policy year",
     _then(_set("duration_mth", [1], 11), _set("av_pp_prev_anniv_init", [1], 1.0)),
     _rule("av_pp_prev_anniv_init must be 0 at the issue anniversary, duration_mth below "
           "12", [1])),
    ("a blank APL balance", _set("apl_bal_init", [22], float("nan")),
     _present("apl_bal_init", _FINITE, _APL, [22])),
    ("a negative APL balance", _set("apl_bal_init", [23], _BELOW),
     _present("apl_bal_init", _FINITE, _APL, [23])),
    ("an APL balance without the APL", _set("apl_bal_init", [10], 0.0),
     _blank("apl_bal_init", _APL, [10])),
    ("a blank loan", _set("loan_pp_init", [25], float("nan")),
     _present("loan_pp_init", _FINITE, _LOAN, [25])),
    ("a negative loan", _set("loan_pp_init", [26], _BELOW),
     _present("loan_pp_init", _FINITE, _LOAN, [26])),
    ("a loan before its draw", _set("loan_pp_init", [30], 0.0),
     _blank("loan_pp_init", _LOAN, [30])),
    ("blank dividends", _set("div_acc_pp_init", [10], float("nan")),
     _present("div_acc_pp_init", _FINITE, _DIV, [10])),
    ("negative dividends", _set("div_acc_pp_init", [11], _BELOW),
     _present("div_acc_pp_init", _FINITE, _DIV, [11])),
    ("dividends in payout", _set("div_acc_pp_init", [13], 0.0),
     _blank("div_acc_pp_init", _DIV, [13])),
    ("dividends in payout and a blank 基本年金額",
     _then(_set("div_acc_pp_init", [13], 0.0),
           _set("annuity_amount_pp_init", [13], float("nan"))),
     _blank("div_acc_pp_init", _DIV, [13])),
    ("a blank 基本年金額", _set("annuity_amount_pp_init", [13], float("nan")),
     _present("annuity_amount_pp_init", _FINITE, _AMOUNT, [13])),
    ("an infinite 基本年金額", _set("annuity_amount_pp_init", [14], float("inf")),
     _present("annuity_amount_pp_init", _FINITE, _AMOUNT, [14])),
    ("a 基本年金額 at the switch", _set("annuity_amount_pp_init", [12], 1.0),
     _blank("annuity_amount_pp_init", _AMOUNT, [12])),
    ("a blank survival to the switch", _set("surv_to_payout_init", [17], float("nan")),
     _present("surv_to_payout_init", "a number above 0 and at most 1", _SURV, [17])),
    ("a survival to the switch of 0", _set("surv_to_payout_init", [27], 0.0),
     _present("surv_to_payout_init", "a number above 0 and at most 1", _SURV, [27])),
    ("a survival to the switch past 1", _set("surv_to_payout_init", [27], _ABOVE),
     _present("surv_to_payout_init", "a number above 0 and at most 1", _SURV, [27])),
    ("a survival to the switch past the guarantee", _set("surv_to_payout_init", [18], 0.9),
     _blank("surv_to_payout_init", _SURV, [18])),
    ("a survival rising after the switch", _set("lives_if_init", [17], 1.0),
     _rule("lives_if_init must be at most surv_to_payout_init, survival only falling",
           [17])),
]


# The cases the default run asks of a kind it asks in another case too; the full grid asks
# every one (J6).
MALFORMED_FULL = frozenset({"two point_ids with fractions", "a text point_id",
                            "a blank point_id"})
assert MALFORMED_FULL <= {case[0] for case in MALFORMED}


@pytest.fixture(scope="class")
def malformed(tmp_path_factory):
    """One model, and beside it every table of :data:`MALFORMED`, each a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points ``Data.model_point_file`` at its own file, which clears what was read
    from it, and reads it afresh.  Each table is edited by its committed labels and then
    relabelled as an extract is, :data:`EXTRACT_LABELS`, no row's position plus one, so
    that a refusal naming a row by its position names another (:func:`_relabelled`).
    Returns ``(model, {case: filename})``.  Scoped to :class:`TestMalformed`, which holds
    the test that reads it, so that the model is closed as the class ends; its cases ask
    ``Data`` alone, so it holds no point to release.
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
    _release_all(model)
    model.close()


class TestMalformed:
    """Each malformed table, refused as it is read (:func:`malformed`)."""

    @pytest.mark.parametrize(
        "case, edit, message",
        [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[0] in MALFORMED_FULL else ())
         for c in MALFORMED])
    def test_a_malformed_in_force_row_is_refused_naming_its_point(self, malformed, case,
                                                                  edit, message):
        """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5).

        Each table is relabelled off its positions (:func:`malformed`), and each message
        names the rows at fault by the labels the file gives them, a label that is not a
        whole number below ``2**53`` named as the file writes it.  Every state S's defects
        take out of range, and every state S should never reach, is among them by the rule
        that names it: a blank or text flag, a blank ``rate_new``, ``div_rate`` or
        ``db_ratio``, a whole number written otherwise, a ``commute_rate`` past 1, a
        guarantee past ω and the rider claimed where its conditions fail.  A row breaking
        two rules is refused by the first, the flags' before the sex's and each state
        column's before the next one's, and the fund's rule at ``d_0 = 0`` holds on every
        month of the first policy year.  The full grid asks the cases of
        :data:`MALFORMED_FULL` too.
        """
        model, files = malformed
        model.Data.model_point_file = files[case]
        _refused(model.Data.model_point_table,
                 _relabelled(message.format(file=files[case])))


# ---------------------------------------------------------------------------
# T5 -- the states an expense_loading of 1 takes below 0

# The every-state set on the pricing table (JPLIB-SEC-PLAN.md §4, *Decided at the review of
# M13*, its first item): S's nine points with every module the splice switches on, the
# dividend and the loan among them, at an expense_loading of 1, which Data accepts.  No net
# premium reaches the fund, which the death benefit's cost takes below 0 from the first
# anniversary, and S carries it on: the loan drawn at anniversary 20 is half a cash value
# below 0, the dividend declared on the fund accumulates below 0, and the 基本年金額 struck
# from a 年金原資 floored at 0 and that dividend is below 0, -¥700 on point 1, or 0 where
# the quotient is above -1, on point 5.  Restated in force by the generator, a state is
# refused by the first rule it breaks, each a state S's arithmetic reaches and a policy in
# force cannot have:
#
# loan, a loan below 0, after the draw, refused by rule 19;
# dividend, without the loan's rows, an accumulated dividend below 0, from the second
#   anniversary to the switch, refused by rule 20;
# amount, without the dividend's rows, a 基本年金額 below 0 on a point in payout before the
#   loan's draw, points 3 and 4, whose switch comes at or before it, refused by rule 21;
# read, the rest: the twins and the rows of the first two policy years, whose fund is below
#   0 from the first anniversary, accepted, each frame continuing S's and striking S's
#   基本年金額 below 0 at the switch; held against S, frames and cells, on each point's
#   latest such row by default, and on the full grid every row's frames too;
# left, past point 5's commutation of every policy, refused as every such state is.
LOADED_EDITS = {**SPLICED_EDITS, PRICING: _pricing_with({"expense_loading": 1.0})}
LOADED_REFUSED = {
    "loan": ("loan_pp_init", _LOAN),
    "dividend": ("div_acc_pp_init", _DIV),
    "amount": ("annuity_amount_pp_init", _AMOUNT),
}


def _loaded_s(root):
    """S read on the loaded set's inputs, every module switched on (:data:`LOADED_EDITS`)."""
    return mx.read_model(temp_inputs(root, model_path(TWIN),
                                     model_points=_switched_on(_s_table()),
                                     edits=LOADED_EDITS), name=_name("loaded_s"))


def _loaded_tables(root, s):
    """The loaded set's tables, restated by the generator out of ``s`` (:func:`_loaded_s`),
    as ``{stage: (folder, table, the labels refused)}`` in :data:`LOADED_REFUSED`'s order,
    then ``"read"`` and ``"left"``: each stage's table the one before less the rows it
    refuses, the derived rows whose column is below 0, beside the twins; ``"read"`` none
    refused, and ``"left"`` the months every policy has left, all its derived rows."""
    points = list(_s_table().index)
    reached, left = _states(s, points)
    folder, table = _restated(root / "loan", s, reached, points, LOADED_EDITS)
    stages = {}
    for stage, (column, _) in LOADED_REFUSED.items():
        if stage != "loan":
            folder = _sec_inputs(root / stage, table, LOADED_EDITS)
        below = (table["row_kind"] == "derived") & (table[column] < 0.0)
        stages[stage] = (folder, table, table.loc[below, "point_id"].tolist())
        table = table[~below]
    stages["read"] = (_sec_inputs(root / "read", table, LOADED_EDITS), table, [])
    folder, table = _restated(root / "left", s, left, points, LOADED_EDITS)
    stages["left"] = (folder, table,
                      table.loc[table["row_kind"] == "derived", "point_id"].tolist())
    return stages


def test_the_states_an_expense_loading_of_1_reaches_are_refused_or_read_as_s(tmp_path):
    """Every state ``Annuity_JP_S`` reaches at an ``expense_loading`` of 1 with every module
    switched on is refused by the first rule it breaks, or read in force as S reads it
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M13*, its first item; the loaded set's
    states, above :data:`LOADED_REFUSED`).

    Each point is restated at the edges of its windows, or with ``JPLIB_SEC_FULL=1`` at
    every month (:func:`_every_state_months`), into one table beside its twins
    (:func:`_loaded_tables`).  ``Data`` refuses it, naming exactly the rows whose loan is
    below 0, by rule 19; less those, the rows whose accumulated dividend is below 0, by
    rule 20; less those, the rows in payout whose 基本年金額 is below 0, by rule 21; and
    reads the rest, no row's ``proj_len()`` refusing it, the fund below 0 on each row past
    the first anniversary and each frame striking ``Annuity_JP_S``'s 基本年金額, below 0
    on every point but 5.  Each point's latest row read agrees with S from its month, its
    frames and every cell S caches, to 1e-9 relative with no floor; with
    ``JPLIB_SEC_FULL=1`` every row read agrees in its frames too.  The months every policy
    has left are refused by their rule.
    """
    s = _loaded_s(tmp_path / "s")
    try:
        stages = _loaded_tables(tmp_path, s)
        for stage, (column, what) in LOADED_REFUSED.items():
            folder, table, labels = stages[stage]
            assert labels, stage
            message = _present(column, _FINITE, what, labels).format(file=TABLE)
            assert _refused_in_force(folder) == [f"Data: ValueError: {message}"], stage
        folder, table, _ = stages["read"]
        assert _refused_in_force(folder) == []
        derived = table[table["row_kind"] == "derived"]
        assert set(derived["source_mth"]) == set(range(1, 24)), sorted(
            set(derived["source_mth"]))
        assert (derived.loc[derived["source_mth"] >= 12, "av_pp_prev_anniv_init"]
                < 0.0).all()
        amounts = {p: _point(s, p).annuity_amount_pp() for p in S_POINTS}
        assert all(b < 0.0 for p, b in amounts.items() if p != 5), amounts
        assert amounts[5] == 0.0, amounts
        model = mx.read_model(folder, name=_name("loaded"))
        try:
            found = []
            for p in S_POINTS:
                rows = derived[derived["source_policy_id"] == _policy_of(p)]
                label, month = (int(v) for v in rows.loc[rows["source_mth"].idxmax(),
                                                         ["point_id", "source_mth"]])
                sec_proj = _point(model, label)
                assert sec_proj.annuity_amount_pp() == amounts[p], p
                found += [f"point {p} at {month}: {line}" for line in _compare(
                    _point(s, p), sec_proj, month, SPLICE_EXEMPT)]
                _release(model, _key(model, label))
            if SEC_FULL:
                for label, p_id, month in derived[["point_id", "source_policy_id",
                                                   "source_mth"]].itertuples(index=False):
                    p = [q for q in S_POINTS if _policy_of(q) == p_id][0]
                    found += [f"point {p} at {month}: {report}: {line}"
                              for report in REPORTS for line in frame_mismatches(
                                  _point(s, p).cells[report](),
                                  _point(model, label).cells[report](), t_offset=month,
                                  atol=0.0)]
                    _release(model, _key(model, label))
            assert not found, found[:10]
        finally:
            _release_all(model)
            model.close()
        folder, table, labels = stages["left"]
        assert set(table.loc[table["row_kind"] == "derived", "source_policy_id"]) == {
            _policy_of(5)}
        assert _refused_in_force(folder) == [
            f"Data: ValueError: {TABLE}: {_LEFT}; it is not at point_id {labels}"]
    finally:
        _release_all(s)
        s.close()


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a policy issued later than it, and 0 refuses all.

    The committed table's one future point is issued 13 months on.  It reads at the shipped
    120 months and at 13, the shortest horizon that admits it, and is refused at 12, by
    name.  At 0 the model takes no future new business, D4's fallback for a product that
    cannot support it, and the message says so.  A negative horizon is itself refused, and
    so is one that is not whole, printed as ``float()`` prints it, as the compiled model
    will hold it.  Setting the Reference clears the table, so each value is read afresh.  A
    horizon that is not a finite number is refused by name, which every point reads alike:
    at NaN or infinity no point would be refused, and at minus infinity the message's
    ``int()`` would raise ``OverflowError`` in its place (JPLIB-SEC-PLAN.md §4, *Decided at
    the reviews of M10, M4 and Term's pool* and *Decided at the review of M12*).
    """
    future = _label(_committed(), "future", 8, -13)
    later = (f"{TABLE}: duration_mth must be -12 or more, a policy issued at most 12 "
             f"months after the valuation date; it is not at point_id [{future}]")
    no_future = (f"{TABLE}: duration_mth must be 0 or more: this model takes no future new "
                 f"business; it is not at point_id [{future}]")
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        negative = "future_horizon_mth must be 0 months or more, not -1"
        nonfinite = "future_horizon_mth must be a finite number of months, not {}"
        fraction = "future_horizon_mth must be a whole number of months, not 12.5"
        for horizon, refusal in ((13, None), (12, later), (0, no_future), (-1, negative),
                                 (12.0, later), (-1.0, negative), (12.5, fraction),
                                 *[(value, nonfinite.format(value))
                                   for value in (math.nan, math.inf, -math.inf)],
                                 (13.0, None), (120, None)):
            model.Data.future_horizon_mth = horizon
            if refusal is None:
                assert len(model.Data.model_point_table()) == len(_committed()), horizon
            else:
                _refused(model.Data.model_point_table, refusal)
    finally:
        _release_all(model)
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

    The anchor cell at 527 is moved on to ``duration_mth`` 540, the month its cover ends.
    That is a rule of the product, not of the table: it needs the frame the point's own
    columns give, read where the frame is defined, so the table reads, and the point is
    refused on its first projection, rather than projecting nothing.  A loop over the block
    would meet the point only when it reached it, after projecting the points before it, so
    ``run_sec.py --block``, run beside the table, asks every point for its frame first: it
    fails naming the point, and prints nothing before.
    """
    moved = _label(_committed(), "derived", 1, 527)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 540))
    message = (f"point_id {moved}: duration_mth 540 is at or past the end of cover, policy "
               f"month 540")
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


def test_a_state_after_every_policy_has_left_is_refused_by_proj_len(sec_model, tmp_path):
    """A row in force whose state says every policy left before the valuation date is
    refused by name, where its count does not (§6.9, the rows after a lapse or a
    commutation).

    ``Data`` refuses a count of 0 on a point in force (:data:`MALFORMED`); a count above 0
    beside a state that leaves no policy is the frame's to refuse, from the point's own
    columns, as :mod:`~.Annuity_JP_S` would have left it: the APL point at 96 moved a
    month on, mid-year, its balance above the cash value at anniversary 8, every policy
    having lapsed in month 96; point 5 at its switch moved a month on, its every policy
    commuted there, its 基本年金額 carried and its dividends blanked so that ``Data``
    reads it; and the loan point at 241, its balance above the cash value it is capped at.
    Each is refused on its first projection, the balances printed by ``repr``, every digit
    the extract holds.
    """
    committed = _committed()
    lapse = _label(committed, "derived", 7, 96)
    commute = _label(committed, "derived", 5, 120)
    loan = _label(committed, "derived", 8, 241)
    apl = float(committed.at[lapse, "apl_bal_init"])
    cv = _point(sec_model, lapse).cv_pp(8)
    amount = _point(sec_model, commute).annuity_amount_pp()
    cap = _point(sec_model, loan).cv_pp(20)
    model = _read_edited(tmp_path, _then(
        _set("duration_mth", [lapse], 97), _set("duration_mth", [commute], 121),
        _set("annuity_amount_pp_init", [commute], amount),
        _set("div_acc_pp_init", [commute], float("nan")),
        _set("loan_pp_init", [loan], math.nextafter(cap, math.inf))))
    try:
        assert len(model.Data.model_point_table()) == len(committed)
        _refused(_point(model, lapse).result_cf,
                 f"point_id {lapse}: apl_bal_init, {apl!r}, is above the cash value at "
                 f"anniversary 8, {cv!r}, so every policy lapsed in policy month 96, before "
                 f"duration_mth 97")
        _refused(_point(model, commute).result_cf,
                 f"point_id {commute}: commute_rate is 1, so every policy commuted at the "
                 f"switch, policy month 120, before duration_mth 121")
        _refused(_point(model, loan).result_cf,
                 f"point_id {loan}: loan_pp_init, {math.nextafter(cap, math.inf)!r}, is "
                 f"above the value it is capped at, {cap!r}, at anniversary 20")
    finally:
        _release_all(model)
        model.close()


# What the contract does not issue, refused by proj_len() as a point past its cover is, as
# (case, the table's edit, the References set, the point, the message).  Data reads an age
# as Annuity_JP_S does, so each reads.  The product issues from 20 to 55 and annuitises
# from 50, and the compiled caches will be sized from the ages and the payout table's
# terminal age, an input that lengthens cover, so a table carried past omega_age_max, 126,
# is refused by it; each bound is a Reference, held at its edge by moving it.  Each of the
# four is moved once, written as a float, so that a refusal printing a bound as it is set,
# 49.0 where the compiled model prints 49, fails (JPLIB-SEC-PLAN.md §6.8, *Record — M14*,
# *Carried into later products*).
NOT_ISSUED = [
    ("an issue age of 19", _then(_set("issue_age", [1], 19),
                                 _set("defer_gap_y", [1], 16)), {}, 1,
     "point_id 1: the issue age, 19, is outside issue_age_min to issue_age_max, 20 to 55"),
    ("an issue age of 56", _then(_set("issue_age", [3], 56),
                                 _set("annuity_start_age", [3], 71)), {}, 3,
     "point_id 3: the issue age, 56, is outside issue_age_min to issue_age_max, 20 to 55"),
    ("an issue age below a moved bound", lambda t: t, {"issue_age_min": 31.0}, 1,
     "point_id 1: the issue age, 30, is outside issue_age_min to issue_age_max, 31 to 55"),
    ("an issue age past a moved bound", lambda t: t, {"issue_age_max": 49.0}, 4,
     "point_id 4: the issue age, 50, is outside issue_age_min to issue_age_max, 20 to 49"),
    ("a start at 49", _then(_set("premium_term_y", [3], 4), _set("annuity_start_age", [3], 49),
                            _set("tax_rider", [3], 0)), {}, 3,
     "point_id 3: the annuity start age, 49, is below annuity_start_age_min, 50"),
    ("a start below a moved bound", lambda t: t, {"annuity_start_age_min": 61.0}, 3,
     "point_id 3: the annuity start age, 60, is below annuity_start_age_min, 61"),
    ("a payout table past a moved bound", lambda t: t, {"omega_age_max": 125.0}, 2,
     "point_id 2: the terminal age of annuity_payout_2007 for sex F, 126, is above "
     "omega_age_max, 125"),
]


@pytest.mark.parametrize("case, edit, refs, point, message", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(
        tmp_path, case, edit, refs, point, message):
    """Each point the contract does not issue reads, and is refused on its first
    projection, naming it (§6.9, *the contract's bounds*).

    An issue age below 20, where :mod:`~.Annuity_JP_S` raises a bare ``KeyError`` from 18
    down, or above 55; a start below 50, the payout table's first age; and a terminal age
    above ``omega_age_max``, which lengthens the life form's cover past the caches.  Each
    bound is a lower-case Reference, and a test variant that moves it moves the refusal,
    the bound printed as the int it is: each is moved once written as a float, so that a
    refusal printing it as set fails.  At the edges, 20, 55, 50 and 126, every committed
    point projects (:func:`test_the_edges_of_the_in_force_interface_are_accepted`).
    """
    model = _read_edited(tmp_path, edit)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()


# Each bound and the tolerance, which every point reads alike in proj_len(), not finite or
# not whole: each is refused on every point, by name, first (JPLIB-SEC-PLAN.md §4,
# *Decided at the reviews of M10, M4 and Term's pool* and *Decided at the review of M5*).
# At NaN a bound bounds nothing, no comparison with NaN holding, and at an infinity it
# bounds nothing or its refusal's int() raises OverflowError; the tolerance at infinity
# passes whatever a check compares, and at NaN or minus infinity fails whatever it
# compares.  Every other input is a table's, whose checks refuse a value not finite
# (UNREADABLE), so no Reference reaches a number unchecked: Annuity has no Reference some
# points read and others do not, nor one no point refuses.  As (case, the References set,
# the refusal, after the point's label).
_YEARS = "a whole number of years"
NONFINITE_REFS = {"issue_age_min": _YEARS, "issue_age_max": _YEARS,
                  "annuity_start_age_min": _YEARS, "omega_age_max": _YEARS,
                  "roll_fwd_tol": "a finite number"}
DOMAINS = [
    *[(f"{ref} at {case}", {ref: value}, f"{ref} must be {what}, not {value}")
      for ref, what in NONFINITE_REFS.items()
      for case, value in (("NaN", math.nan), ("infinity", math.inf),
                          ("minus infinity", -math.inf))],
    *[(f"{ref} at a fraction", {ref: value}, f"{ref} must be {_YEARS}, not {value}")
      for ref, value in (("issue_age_min", 20.5), ("issue_age_max", 55.5),
                         ("annuity_start_age_min", 49.5), ("omega_age_max", 126.5))],
]

# The default run asks each Reference at one value, and the full grid at every one (J6):
# the tolerance at infinity, the value that would make each check vacuous.
DOMAIN_CORE = frozenset({"issue_age_min at NaN", "issue_age_max at infinity",
                         "annuity_start_age_min at minus infinity", "omega_age_max at NaN",
                         "roll_fwd_tol at infinity", "omega_age_max at a fraction"})
assert DOMAIN_CORE <= {case[0] for case in DOMAINS}


@pytest.fixture(scope="class")
def extract_folder(tmp_path_factory):
    """A copy of the product directory whose SEC table is the committed one labelled
    :data:`EXTRACT_LABELS`, which each case reads afresh, closing the model it reads.
    Scoped to :class:`TestOnTheExtract`, which holds the tests that read it."""
    root = tmp_path_factory.mktemp("extract")
    labels = dict(zip(_committed().index, EXTRACT_LABELS))
    return _sec_inputs(root, _committed().rename(index=labels))


class TestOnTheExtract:
    """The tests that read the committed table labelled as an extract
    (:func:`extract_folder`): a Reference outside its domain."""

    @pytest.mark.parametrize(
        "case, refs, message",
        [pytest.param(*c, id=c[0], marks=() if c[0] in DOMAIN_CORE else FULL_ONLY)
         for c in DOMAINS])
    def test_a_reference_outside_its_domain_is_refused_on_every_point(
            self, extract_folder, case, refs, message):
        """A bound or the tolerance outside its domain is refused on every point, first.

        Each is set as the model is read, before it computes anything, the form that runs
        compiled unchanged (K7).  The frame refuses every point, naming the point and the
        Reference, the value printed by ``float()``, as the compiled model will hold it,
        before it asks whether the contract issues the point: the case is read with
        ``issue_age_max`` at 19, or ``issue_age_min`` at 56 where it sets
        ``issue_age_max``, so that the frame would otherwise refuse every point as one the
        contract does not issue (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*).
        The SEC table is labelled otherwise than by position (:func:`extract_folder`), so
        that a refusal naming its point by ``idx + 1`` names another and fails.
        """
        sec = mx.read_model(extract_folder, name=_name("domain"))
        first = {"issue_age_min": 56} if "issue_age_max" in refs else {"issue_age_max": 19}
        try:
            for ref, value in {**refs, **first}.items():
                setattr(sec.Projection, ref, value)
            for label in sec.Data.model_point_table().index:
                _refused(_point(sec, label).result_cf, f"point_id {label}: {message}")
        finally:
            _release_all(sec)
            sec.close()


def test_no_frame_outruns_the_contract_s_longest_cover(tmp_path):
    """No frame runs past age ``omega_age_max + 1`` (§6.9, the C step's caches).

    A frame ends at the payout table's terminal age for the sex plus one, which
    ``proj_len()`` holds to ``omega_age_max``, 126; from an issue age of
    ``issue_age_min``, 20, it is 1,273 months at the most, the contract's longest cover,
    from which the C step sizes the ``t`` cache with the horizon.  So the female life-form
    point issued at 20 has a frame of 1,273 months, the certain form to the same age one
    fewer, and the oldest start the deferral table allows, 113 for her, holds the fund's
    chain at 93 years (:func:`_longest_rows`).
    """
    rows, frames = _longest_rows()
    model = mx.read_model(_sec_inputs(tmp_path, rows), name=_name("longest"))
    try:
        for label, months, entry in frames:
            p = _point(model, label)
            assert (p.proj_len(), p.t_entry()) == (months, entry), label
        assert max(months for _, months, entry in frames if entry == 0) == 1273
    finally:
        _release_all(model)
        model.close()


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count on new business, whole numbers in any type, the horizon and each
    bound's edge are read.

    A count of 0 issued at or after the valuation date is a point that projects zeros, its
    policies never issued; ``125.0`` is a whole number of months, read back as the int the
    policy clock counts in; a policy issued 120 months after the valuation date, the
    shipped ``future_horizon_mth``, is the last one the table admits.  Flags written
    ``True`` and ``False`` read as 1 and 0 do.  The life-form point at 245, inside its
    guarantee, holds an annuitant who has died, a survival of 0, and pays on; the
    payout's survival equal to the switch's, at 1; and the edges of the contract: an issue
    age of 20 and of 55, a start of 50, a guarantee to the payout table's terminal age
    and a certain period to it, a start at the deferral table's terminal age, a
    死亡給付金 ratio and a commutation of 0, and a 据置期間 of 0.  The APL point at 50
    and the loan point at 241, with their flags written as ``True`` and ``False``, project
    what the committed table projects, exactly.
    """
    committed = _committed()
    future = _label(committed, "future", 8, -13)
    dead = _label(committed, "derived", 4, 245)
    apl = _label(committed, "derived", 7, 50)
    loan = _label(committed, "derived", 8, 241)
    flags = ("tax_rider", "apl_on", "loan_on")
    table = _interface_edges()
    model = mx.read_model(_sec_inputs(tmp_path, table), name=_name("edges"))
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        assert all(read[f].dtype == bool for f in flags)
        df = _point(model, 1).result_cf()
        assert len(df) == 540 and (df == 0.0).all().all()
        p = _point(model, _label(committed, "derived", 1, 125))
        assert p.duration_mth(0) == 125 and type(p.duration_mth(0)) is int
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 660, 0.0)
        gone = _point(model, dead)
        assert gone.lives_if(0) == 0.0 and gone.pols_if(0) == gone.policy_count() > 0.0
        amount = gone.annuity_amount_pp_init()
        assert amount > 0.0 and all(
            gone.claims(t, _code(gone, "ANNUITY")) == amount * gone.policy_count()
            for t in range(7, 115, 12))
        for point, months in ((2, 12 * 60), (3, 12 * 20), (5, 12 * 20), (4, 865),
                              (6, 12 * 82), (9, 1105)):
            assert _point(model, point).proj_len() == months, point
        for point in (apl, loan):
            assert frame_mismatches(_point(sec_model, point).result_cf(),
                                    _point(model, point).result_cf(),
                                    rtol=0, atol=0) == [], point
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# T5 -- the assumption tables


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


def _death_row(sex, age):
    return _mort("death_cover_2018", sex, age)


def _payout_row(sex, age):
    return _mort("annuity_payout_2007", sex, age)


def _key_is(column, value):
    return lambda t: t[column] == value


def _segment(segment, year):
    return lambda t: (t["segment"] == segment) & (t["from_year"] == year)


def _anchors(table, sex):
    return lambda t: (t["table"] == table) & (t["sex"] == sex)


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


def _anchored(sex, ages, rates):
    """An edit of the anchor table that writes ``ages`` and ``rates`` into the three
    ``annuity_payout_2007`` anchors of ``sex``, in the order of their lines."""
    def edit(table):
        rows = table.index[_anchors("annuity_payout_2007", sex)(table)]
        assert len(rows) == 3, rows
        table = table.astype({"age": object, "mort_rate": object})
        for row, age, rate in zip(rows, ages, rates):
            table.at[row, "age"], table.at[row, "mort_rate"] = age, rate
        return table
    return edit


def _held(x, toward):
    """The float nearest ``x`` toward ``toward``, ``x`` itself first, that a table the tests
    write gives the models back as itself: pandas' default parser, the models' reader, can
    read no text as some doubles, and the writer then writes the text it reads nearest
    (:func:`jp_sec_support._float_texts`)."""
    while _default_reads(_float_texts([x])) != [x]:
        x = math.nextafter(x, toward)
    return x


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
ANCHOR_RATE = f"{ANCHOR}: mort_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "
VALUE = "{}: value must be a finite number; it is not on line "
YEARS = f"{LAPSE}: each segment must hold from_year 0 and no year twice; "
COUNTS = (f"{COMMUTE}: the remaining years must run from 1, one row a count, without a gap "
          f"or a repeat; ")


def _ages_apart(*faults):
    """The message of a mortality table whose tables and sexes do not run one row an age,
    naming ``faults``: each age below 0 with its lines, each repeat with its lines, and
    each span a table and sex lacks."""
    return (f"{MORT}: each table and sex must run from its first age to its last, one row "
            f"an age, none below 0; " + "; ".join(faults))


def _priced(item, what, line):
    return f"{PRICING}: {item} must be {what}; it is not on line [{line}]"


# The messages of omega_ages' rules 6 to 10, which hold the anchors inside the graduation
# check's domain: the payout anchors' lines are 49 to 51 for the male, 52 to 54 for the
# female.
PAYOUT_LINES = {"M": [49, 50, 51], "F": [52, 53, 54]}


def _spaced(sex):
    return (f"{ANCHOR}: annuity_payout_2007 sex {sex} must hold its anchors at three "
            f"distinct ages, equally spaced, where the graduation check fits its Makeham "
            f"law; it does not on lines {PAYOUT_LINES[sex]}")


def _forces(sex):
    return (f"{ANCHOR}: the forces of mortality at the annuity_payout_2007 sex {sex} "
            f"anchors must rise or fall strictly, the second step's ratio to the first "
            f"other than 1, for the graduation check's Makeham law; they do not on lines "
            f"{PAYOUT_LINES[sex]}")


def _law(sex, last):
    return (f"{ANCHOR}: the Makeham law through the annuity_payout_2007 sex {sex} anchors "
            f"must be finite, and so must B * c ** x and the rate it gives at each age x "
            f"from 50 to {last}, which the graduation check reads; it is not on lines "
            f"{PAYOUT_LINES[sex]}")


def _bracketed(sex, first, last, lines):
    return (f"{ANCHOR}: the death_cover_2018 sex {sex} anchors must hold its first age, "
            f"{first}, and an age at or above {last}, so that the graduation check has an "
            f"anchor on either side of each age it reads; they do not on lines {lines}")


def _logged(sex, lines):
    return (f"{MORT}: the death_cover_2018 sex {sex} mort_rate must be above 0 at each "
            f"anchor the graduation check interpolates from, where it takes the rate's "
            f"log; it is not on line {lines}")


# Three anchor rates, each read back from the file as itself, whose forces of mortality,
# -log(1 - q), step by exactly the same amount twice: the ratio of the steps is 1.0, at
# which Annuity_JP_S's Makeham fit divides by 0.
RATIO_ONE = (0.006420000000000647, 0.03356999999999999, 0.05997811459570379)
# Three anchor rates a year apart whose forces fall by a ratio of 5e-6: c ** 60 is below
# the least normal float, B = (mu1 - mu0) / (c ** 60 (ch - 1)) is infinite and A minus
# infinity, and every rate the law gives is NaN, Annuity_JP_S's check failing on it
# without a word.
NOT_A_NUMBER = (0.5034146962085905, 0.1812692469220182, 0.1812672000925769)


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message).  The lines are the shipped
# files', the header line 1: mort_table.csv holds the 死亡保険用 table's male ages 18 to
# 109 on lines 2 to 93 and its female ages 18 to 113 on 94 to 189, then the 年金開始後用
# table's male ages 50 to 122 on 190 to 262 and its female ages 50 to 126 on 263 to 339;
# mort_anchor_table.csv the 死亡保険用 anchors, 25 male and 22 female, on lines 2 to 48,
# then the three male and the three female 年金開始後用 anchors on 49 to 54; lapse_table.csv
# the five premium_paying steps from year 0, 1, 2, 3 and 10 on 2 to 6, defer_gap on 7 and
# pre_annuitisation on 8; the two bases one item a line; and commute_factor_table.csv the
# count j on line j + 1.  A repeated row is appended as the file's last line.  Every point
# reads every table, the mortality table through proj_len(), the lapse table, both bases
# and the commutation factors in month 0, so a projection of the anchor cell's twin meets
# each.  A value no point reads is refused too: Annuity_JP_S's three rates on the current
# issue cohort, which this model reads from each point instead.  Each range is held one
# float past its edge, which the next test accepts at it
# (test_each_range_data_holds_is_read_at_its_edge).
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _death_row("M", 50)),
     "mort_ages", RATE + "[34]"),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _death_row("F", 45)),
     "mort_ages", RATE + "[121]"),
    ("an infinite mortality rate", MORT,
     _written("mort_rate", float("inf"), _payout_row("F", 118)), "mort_ages", RATE + "[331]"),
    ("a negative mortality rate", MORT, _written("mort_rate", _BELOW, _payout_row("M", 60)),
     "mort_ages", RATE + "[200]"),
    ("a mortality rate past 1", MORT, _written("mort_rate", _ABOVE, _death_row("M", 60)),
     "mort_ages", RATE + "[44]"),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", float("nan"), _death_row("F", 18)),
        _written("mort_rate", float("nan"), _death_row("M", 18))),
     "mort_ages", RATE + "[2, 94]"),
    ("an age not whole", MORT, _written("age", 45.5, _death_row("M", 45)), "mort_ages",
     f"{MORT}: age must be a whole number; it is not on line [29]"),
    ("an age written as text", MORT, _written("age", "x", _death_row("F", 40)), "mort_ages",
     f"{MORT}: age must be a whole number; it is not on line [116]"),
    # numpy casts a number past int64 to the least int64, without a word: each table
    # refuses a key of 2**53 or more in size, which an int64 key cannot hold whole.
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _death_row("M", 45)), "mort_ages",
     f"{MORT}: age must be below 2**53 in size; it is not on line [29]"),
    # A whole age far past the rest is named at once, its span found from the ages each
    # table and sex holds rather than counted out, which at 10**15 would not end: the age
    # it left, and the ages between the table's last age and it.
    ("an age far past the table", MORT, _written("age", 10 ** 15, _death_row("M", 60)),
     "mort_ages", _ages_apart(
         "no line holds death_cover_2018 sex M, age 60",
         "no line holds death_cover_2018 sex M, ages 110 to 999999999999999")),
    ("an age below 0", MORT, _written("age", -1, _death_row("M", 18)), "mort_ages",
     _ages_apart("age -1, below 0, is on lines [2]")),
    ("an unknown sex", MORT, _written("sex", "X", _death_row("F", 41)), "mort_ages",
     f"{MORT}: sex must be M or F; it is not on line [117]"),
    ("an unknown table", MORT, _written("table", "death_cover_2019", _death_row("M", 18)),
     "mort_ages",
     f"{MORT}: table must be death_cover_2018 or annuity_payout_2007; it is not on line "
     f"[2]"),
    ("an age missing", MORT, _dropped(_death_row("M", 50)), "mort_ages",
     _ages_apart("no line holds death_cover_2018 sex M, age 50")),
    ("two ages missing", MORT,
     _dropped(lambda t: _payout_row("F", 70)(t) | _payout_row("F", 71)(t)), "mort_ages",
     _ages_apart("no line holds annuity_payout_2007 sex F, ages 70 to 71")),
    ("an age twice", MORT, _repeated(_death_row("F", 60)), "mort_ages",
     _ages_apart("death_cover_2018 sex F, age 60 repeats on lines [136, 340]")),
    ("a table and sex missing", MORT,
     _dropped(_anchors("annuity_payout_2007", "F")), "mort_ages",
     _ages_apart("no line holds annuity_payout_2007 sex F")),
    ("an unknown anchor table", ANCHOR,
     _written("table", "life_2018", _death_row("M", 18)), "omega_ages",
     f"{ANCHOR}: table must be death_cover_2018 or annuity_payout_2007; it is not on "
     f"line [2]"),
    ("an omega age not whole", ANCHOR,
     _written("omega_age", 122.5, _payout_row("M", 60)), "omega_ages",
     f"{ANCHOR}: omega_age must be a whole number; it is not on line [49]"),
    ("an anchor age of 2**53", ANCHOR, _written("age", 2.0 ** 53, _payout_row("M", 80)),
     "omega_ages", f"{ANCHOR}: age must be below 2**53 in size; it is not on line [50]"),
    ("an omega age of 2**53", ANCHOR,
     _written("omega_age", 2.0 ** 53, _payout_row("M", 60)), "omega_ages",
     f"{ANCHOR}: omega_age must be below 2**53 in size; it is not on line [49]"),
    ("two omega ages for a table", ANCHOR,
     _written("omega_age", 123, _payout_row("M", 80)), "omega_ages",
     f"{ANCHOR}: annuity_payout_2007 sex M must hold one omega_age; it holds [122, 123] "
     f"on lines [49, 50, 51]"),
    ("an omega age past the rates", ANCHOR,
     _written("omega_age", 128, _anchors("annuity_payout_2007", "F")), "omega_ages",
     f"{ANCHOR}: the omega_age of annuity_payout_2007 sex F, 128, must be above 50 and at "
     f"most 127, one past the last age {MORT} holds for it; it is not on lines "
     f"[52, 53, 54]"),
    ("an omega age at the table's first age", ANCHOR,
     _written("omega_age", 50, _anchors("annuity_payout_2007", "M")), "omega_ages",
     f"{ANCHOR}: the omega_age of annuity_payout_2007 sex M, 50, must be above 50 and at "
     f"most 123, one past the last age {MORT} holds for it; it is not on lines "
     f"[49, 50, 51]"),
    ("a payout anchor missing", ANCHOR, _dropped(_payout_row("M", 100)), "omega_ages",
     f"{ANCHOR}: annuity_payout_2007 sex M must hold three anchors whose mort_rate is "
     f"above 0 and below 1; it does not on lines [49, 50]"),
    ("a payout anchor of 1", ANCHOR, _written("mort_rate", 1.0, _payout_row("F", 104)),
     "omega_ages",
     f"{ANCHOR}: annuity_payout_2007 sex F must hold three anchors whose mort_rate is "
     f"above 0 and below 1; it does not on lines [52, 53, 54]"),
    ("a fourth payout anchor", ANCHOR,
     lambda t: pd.concat([t, t[_payout_row("M", 80)(t)].assign(age=90)],
                         ignore_index=True), "omega_ages",
     f"{ANCHOR}: annuity_payout_2007 sex M must hold three anchors whose mort_rate is "
     f"above 0 and below 1; it does not on lines [49, 50, 51, 55]"),
    ("a blank anchor rate", ANCHOR, _written("mort_rate", float("nan"), _death_row("M", 30)),
     "omega_ages", ANCHOR_RATE + "[6]"),
    # The anchors outside the graduation check's domain, on which Annuity_JP_S's Makeham
    # fit or its log-linear interpolation raises naming nothing, or fits a law through an
    # age it does not take, the check passing: the third anchor at 110, fitted at 100, the
    # law the shipped one and q(110) 0.3672 against the anchor's 0.17469.  A law past the
    # largest float leaves it at age 81, where S's residual raises OverflowError on the
    # life form, its fit finite; one whose fit leaves it, at the first age S reads.
    ("payout anchors unequally spaced", ANCHOR,
     _written("age", 110, _payout_row("M", 100)), "omega_ages", _spaced("M")),
    ("two payout anchors at one age", ANCHOR,
     _written("age", 60, _payout_row("M", 80)), "omega_ages", _spaced("M")),
    ("payout forces neither rising nor falling", ANCHOR,
     _written("mort_rate", 0.02, _payout_row("M", 100)), "omega_ages", _forces("M")),
    ("a payout force repeated", ANCHOR,
     _written("mort_rate", 0.00642, _payout_row("M", 80)), "omega_ages", _forces("M")),
    ("payout forces stepping in a ratio of 1", ANCHOR,
     _anchored("F", (64, 84, 104), RATIO_ONE), "omega_ages", _forces("F")),
    ("a Makeham law past the largest float", ANCHOR,
     _anchored("M", (60, 61, 62), (1e-4, 2e-4, 0.5)), "omega_ages", _law("M", 121)),
    ("a Makeham fit past the largest float", ANCHOR,
     _anchored("M", (60, 61, 62), (1e-15, 2e-15, 0.9)), "omega_ages", _law("M", 121)),
    ("a Makeham law that is not a number", ANCHOR,
     _anchored("M", (60, 61, 62), NOT_A_NUMBER), "omega_ages", _law("M", 121)),
    ("no death-cover anchor at the table's first age", ANCHOR,
     _dropped(_death_row("M", 18)), "omega_ages",
     _bracketed("M", 18, 108, list(range(2, 26)))),
    ("no death-cover anchor at the table's last age", ANCHOR,
     _dropped(_death_row("M", 109)), "omega_ages",
     _bracketed("M", 18, 108, list(range(2, 26)))),
    ("a death-cover rate of 0 the check takes the log of", MORT,
     _written("mort_rate", 0.0, _death_row("M", 60)), "omega_ages", _logged("M", [44])),
    ("a death-cover rate of 0 at the table's first age", MORT,
     _written("mort_rate", 0.0, _death_row("F", 18)), "omega_ages", _logged("F", [94])),
    ("a blank lapse rate", LAPSE,
     _written("lapse_rate", float("nan"), _segment("premium_paying", 2)), "lapse_rates",
     LAPSE_RATE + "[4]"),
    ("a lapse rate past 1", LAPSE,
     _written("lapse_rate", _ABOVE, _segment("defer_gap", 0)), "lapse_rates",
     LAPSE_RATE + "[7]"),
    ("a negative lapse rate", LAPSE,
     _written("lapse_rate", _BELOW, _segment("premium_paying", 0)), "lapse_rates",
     LAPSE_RATE + "[2]"),
    ("a text lapse rate", LAPSE,
     _written("lapse_rate", "high", _segment("premium_paying", 10)), "lapse_rates",
     LAPSE_RATE + "[6]"),
    ("a year not whole", LAPSE,
     _written("from_year", 2.5, _segment("premium_paying", 2)), "lapse_rates",
     f"{LAPSE}: from_year must be a whole number; it is not on line [4]"),
    ("a year of 2**53", LAPSE,
     _written("from_year", 2.0 ** 53, _segment("premium_paying", 2)), "lapse_rates",
     f"{LAPSE}: from_year must be below 2**53 in size; it is not on line [4]"),
    ("a year below 0", LAPSE, _written("from_year", -1, _segment("premium_paying", 3)),
     "lapse_rates", f"{LAPSE}: from_year must be 0 or more; it is not on line [5]"),
    ("a year twice", LAPSE, _repeated(_segment("premium_paying", 3)), "lapse_rates",
     YEARS + "segment premium_paying, from_year 3 repeats on lines [5, 9]"),
    ("no year 0 for the premium term", LAPSE, _dropped(_segment("premium_paying", 0)),
     "lapse_rates", YEARS + "no line holds segment premium_paying, from_year 0"),
    ("a segment missing", LAPSE, _dropped(_key_is("segment", "pre_annuitisation")),
     "lapse_rates", YEARS + "no line holds segment pre_annuitisation, from_year 0"),
    ("an unknown segment", LAPSE, _written("segment", "deferral", _segment("defer_gap", 0)),
     "lapse_rates",
     f"{LAPSE}: segment must be premium_paying, defer_gap or pre_annuitisation; it is not "
     f"on line [7]"),
    ("a pricing item twice", PRICING, _repeated(_key_is("item", "apl_rate")),
     "pricing_values",
     f"{PRICING}: each item must have one row; item apl_rate is on lines [13, 19]"),
    ("a pricing item missing", PRICING, _dropped(_key_is("item", "lapse_dyn_cap")),
     "pricing_values", f"{PRICING}: no line holds item lapse_dyn_cap"),
    ("a blank loading", PRICING,
     _written("value", float("nan"), _key_is("item", "expense_loading")),
     "pricing_values", VALUE.format(PRICING) + "[4]"),
    ("an infinite cohort rate no cell reads", PRICING,
     _written("value", float("inf"), _key_is("item", "int_rate_defer")),
     "pricing_values", VALUE.format(PRICING) + "[2]"),
    ("a text dividend rate", PRICING,
     _written("value", "high", _key_is("item", "div_int_rate")),
     "pricing_values", VALUE.format(PRICING) + "[11]"),
    ("a loading past 1", PRICING,
     _written("value", _ABOVE, _key_is("item", "expense_loading")), "pricing_values",
     _priced("expense_loading", "a number from 0 to 1", 4)),
    ("a negative draw share", PRICING,
     _written("value", _BELOW, _key_is("item", "loan_draw_frac")), "pricing_values",
     _priced("loan_draw_frac", "a number from 0 to 1", 14)),
    ("a run-off not whole", PRICING,
     _written("value", 10.5, _key_is("item", "surr_charge_years")), "pricing_values",
     _priced("surr_charge_years", "a whole number of years, below 2**53, 1 or more", 6)),
    ("a run-off of 0", PRICING,
     _written("value", 0, _key_is("item", "surr_charge_years")), "pricing_values",
     _priced("surr_charge_years", "a whole number of years, below 2**53, 1 or more", 6)),
    ("a run-off of 2**53", PRICING,
     _written("value", 2.0 ** 53, _key_is("item", "surr_charge_years")), "pricing_values",
     _priced("surr_charge_years", "a whole number of years, below 2**53, 1 or more", 6)),
    ("a draw year not whole", PRICING,
     _written("value", 20.5, _key_is("item", "loan_draw_year")), "pricing_values",
     _priced("loan_draw_year", "a whole number of years, below 2**53, 0 or more", 15)),
    ("a draw year of 2**53", PRICING,
     _written("value", 2.0 ** 53, _key_is("item", "loan_draw_year")), "pricing_values",
     _priced("loan_draw_year", "a whole number of years, below 2**53, 0 or more", 15)),
    ("a rounding step of 0", PRICING,
     _written("value", 0.0, _key_is("item", "annuity_round_to")), "pricing_values",
     _priced("annuity_round_to", "a number above 0", 10)),
    ("a commutation rate of 0", PRICING,
     _written("value", 0.0, _key_is("item", "commute_int_rate")), "pricing_values",
     _priced("commute_int_rate", "a number above 0", 18)),
    ("a lapse cap below 1", PRICING,
     _written("value", math.nextafter(1.0, 0.0), _key_is("item", "lapse_dyn_cap")),
     "pricing_values", _priced("lapse_dyn_cap", "a number, 1 or more", 17)),
    ("a negative best-estimate factor", PRICING,
     _written("value", _BELOW, _key_is("item", "mort_be_factor_payout")),
     "pricing_values", _priced("mort_be_factor_payout", "a number, 0 or more", 9)),
    ("a negative APL rate", PRICING,
     _written("value", _BELOW, _key_is("item", "apl_rate")), "pricing_values",
     _priced("apl_rate", "a number, 0 or more", 13)),
    ("a blank inflation", EXPENSE,
     _written("value", float("nan"), _key_is("item", "inflation_rate")), "expense_values",
     VALUE.format(EXPENSE) + "[8]"),
    ("an infinite inflation", EXPENSE,
     _written("value", float("inf"), _key_is("item", "inflation_rate")), "expense_values",
     VALUE.format(EXPENSE) + "[8]"),
    ("a negative commission rate", EXPENSE,
     _written("value", _BELOW, _key_is("item", "comm_init_rate")), "expense_values",
     f"{EXPENSE}: comm_init_rate must be a number, 0 or more; it is not on line [3]"),
    ("an expense item missing", EXPENSE, _dropped(_key_is("item", "expense_claim")),
     "expense_values", f"{EXPENSE}: no line holds item expense_claim"),
    ("an expense item twice", EXPENSE, _repeated(_key_is("item", "inflation_rate")),
     "expense_values",
     f"{EXPENSE}: each item must have one row; item inflation_rate is on lines [8, 9]"),
    ("a count not whole", COMMUTE, _written("remaining_years", 2.5,
                                             _key_is("remaining_years", 2)),
     "commute_last_year",
     f"{COMMUTE}: remaining_years must be a whole number; it is not on line [3]"),
    ("a count of 2**53", COMMUTE, _written("remaining_years", 2.0 ** 53,
                                            _key_is("remaining_years", 2)),
     "commute_last_year",
     f"{COMMUTE}: remaining_years must be below 2**53 in size; it is not on line [3]"),
    ("a count missing", COMMUTE, _dropped(_key_is("remaining_years", 5)),
     "commute_last_year", COUNTS + "no line holds remaining_years 5"),
    ("two counts missing", COMMUTE,
     _dropped(lambda t: t["remaining_years"].isin([5, 6])), "commute_last_year",
     COUNTS + "no line holds remaining_years 5 to 6"),
    ("a count twice", COMMUTE, _repeated(_key_is("remaining_years", 4)),
     "commute_last_year", COUNTS + "remaining_years 4 repeats on lines [5, 16]"),
    ("a count of 0", COMMUTE, _written("remaining_years", 0,
                                        _key_is("remaining_years", 1)),
     "commute_last_year",
     COUNTS + "remaining_years 0, below 1, is on lines [2]; no line holds remaining_years 1"),
    ("a blank factor", COMMUTE, _written("factor", float("nan"),
                                          _key_is("remaining_years", 10)),
     "commute_last_year",
     f"{COMMUTE}: factor must be a finite number, 0 or more; it is not on line [11]"),
    ("a negative factor", COMMUTE, _written("factor", _BELOW,
                                             _key_is("remaining_years", 1)),
     "commute_last_year",
     f"{COMMUTE}: factor must be a finite number, 0 or more; it is not on line [2]"),
]


# The cases the default run asks of a rule it asks in another case too, the graduation
# domain's; the full grid asks every one (J6).
UNREADABLE_FULL = frozenset({
    "two payout anchors at one age", "a payout force repeated",
    "payout forces stepping in a ratio of 1", "a Makeham fit past the largest float",
    "a Makeham law that is not a number", "no death-cover anchor at the table's last age",
    "a death-cover rate of 0 at the table's first age"})
assert UNREADABLE_FULL <= {case[0] for case in UNREADABLE}


@pytest.mark.parametrize(
    "case, file, edit, cell, message",
    [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[0] in UNREADABLE_FULL else ())
     for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(
        tmp_path, case, file, edit, cell, message):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``Annuity_JP_S`` reads a blank mortality rate as NaN, which its cap keeps and every
    flow carries, and an infinite one as certain death; a key that is not whole, gapped or
    repeated as a ``KeyError`` only where a projection reaches it, or as a wrong row; a
    lapse rate past 1 as a complex monthly rate; a run-off of 0 years as a division by 0;
    a commutation rate of 0 as a division by 0 past the factor table; a terminal age past
    the rates as a rate it has not; and anchors outside the domain of its graduation check,
    or a rate of 0 whose log the check takes, as ``ZeroDivisionError``, ``OverflowError``,
    ``TypeError`` or ``ValueError`` naming nothing, as a NaN, or as a law fitted through an
    age the anchor is not at, the check passing.  Here the cell the projection asks first
    refuses each, naming the file, the column and its lines (:data:`UNREADABLE`), and so
    does a projection of the anchor cell's twin, which reads every table.  The full grid
    asks the cases of :data:`UNREADABLE_FULL` too.
    """
    folder = _sec_inputs(tmp_path, _committed(), edits={file: edit})
    model = mx.read_model(folder, name=_name("edited"))
    try:
        _refused(model.Data.cells[cell], message)
        _refused(lambda: _point(model, 1).result_cf(), message)
    finally:
        _release_all(model)
        model.close()


def test_each_range_data_holds_is_read_at_its_edge(tmp_path):
    """Every range ``Data`` holds is read at its edge, and the survival's bound refused one
    float past it (T5; M13's review, finding 3).

    A rule off at an edge, ``<`` for ``<=``, refuses a value its range admits, so each range
    is held at its edge as well as one float past it, which :data:`MALFORMED` and
    :data:`UNREADABLE` refuse.  On one copy of the product directory, the model point
    table holds a death-benefit ratio of 0, a commutation of 1 and of 0, a dividend of 0,
    each rate of the basis at 0, a premium at the least float above 0, each module's
    balance at 0, a 基本年金額 of 0, an annuitant's survival of 0 inside the guarantee and
    a survival to the switch of 1, and an annuitant's survival equal to the survival to
    the switch, the edge of survival only falling; and the assumption tables a mortality
    rate of 0, at 31, an anchor whose log the graduation check never takes, its
    neighbours each an anchor a year away, lapse rates of 0 and of 1, every pricing item at
    its edge, each share at 0
    or 1, the counts of years at their least, the cap at 1, the rounding step and the
    commutation rate at the least float above 0, each expense at 0, a commutation factor
    of 0, and a terminal age one past the table's last.  Each reader reads it and gives
    each edge back as written.  Then the survival one float above the survival to the
    switch is refused, naming its point.  Each value is the float the table gives back
    nearest the turn on its side (:func:`_held`).
    """
    committed = _committed()
    life = _label(committed, "derived", 4, 245)
    surv = float(committed.at[life, "surv_to_payout_init"])
    least = _held(math.nextafter(0.0, 1.0), 1.0)
    at_edges = {(6, "db_ratio"): 0.0, (3, "commute_rate"): 1.0, (2, "div_rate"): 0.0,
                (10, "int_rate_defer"): 0.0, (2, "int_rate_payout"): 0.0,
                (8, "loan_rate"): 0.0, (1, "premium_pp"): least,
                (_label(committed, "derived", 7, 30), "apl_bal_init"): 0.0,
                (_label(committed, "derived", 8, 425), "loan_pp_init"): 0.0,
                (_label(committed, "derived", 2, 200), "div_acc_pp_init"): 0.0,
                (_label(committed, "derived", 1, 431), "annuity_amount_pp_init"): 0.0,
                (_label(committed, "derived", 9, 430), "lives_if_init"): 0.0,
                (_label(committed, "derived", 9, 430), "surv_to_payout_init"): 1.0,
                (life, "lives_if_init"): surv}
    table = _then(*[_set(c, [p], v) for (p, c), v in at_edges.items()])(committed)
    temp_inputs(tmp_path, model_path(SEC), model_point_file="past_sec.csv",
                model_points=_set("lives_if_init", [life],
                                  _held(math.nextafter(surv, 2.0), 2.0))(table))
    pricing = {"expense_loading": 1.0, "annuitisation_charge": 0.0, "surr_charge_years": 1,
               "surr_charge_prems": 0.0, "mort_be_factor_defer": 0.0,
               "mort_be_factor_payout": 0.0, "annuity_round_to": least, "div_int_rate": 0.0,
               "apl_rate": 0.0, "loan_draw_frac": 1.0, "loan_draw_year": 0,
               "lapse_dyn_phi": 0.0, "lapse_dyn_cap": 1.0, "commute_int_rate": least}
    expense = {"expense_acq": 0.0, "comm_init_rate": 0.0, "comm_renewal_rate": 0.0,
               "expense_maint_defer": 0.0, "expense_maint_payout": 0.0,
               "expense_claim": 0.0}
    edits = {
        MORT: _written("mort_rate", 0.0, _death_row("M", 31)),
        ANCHOR: _written("omega_age", 123, _anchors("annuity_payout_2007", "M")),
        LAPSE: _then(_written("lapse_rate", 0.0, _segment("premium_paying", 1)),
                     _written("lapse_rate", 1.0, _segment("premium_paying", 2))),
        PRICING: _then(*[_written("value", v, _key_is("item", k))
                         for k, v in pricing.items()]),
        EXPENSE: _then(*[_written("value", v, _key_is("item", k))
                         for k, v in expense.items()]),
        COMMUTE: _written("factor", 0.0, _key_is("remaining_years", 1)),
    }
    model = mx.read_model(_sec_inputs(tmp_path, table, edits), name=_name("ranges"))
    try:
        read = model.Data.model_point_table()
        assert {key: read.at[key] for key in at_edges} == at_edges
        assert model.Data.mort_table().at[("death_cover_2018", "M", 31), "mort_rate"] == 0.0
        assert model.Data.omega_ages()[("annuity_payout_2007", "M")] == 123
        rates = model.Data.lapse_rates()["lapse_rate"]
        assert (rates[("premium_paying", 1)], rates[("premium_paying", 2)]) == (0.0, 1.0)
        values = model.Data.pricing_values()
        assert {k: values[k] for k in pricing} == pricing
        values = model.Data.expense_values()
        assert {k: values[k] for k in expense} == expense
        assert model.Data.commute_last_year() == 14
        assert model.Data.commute_factor_table().at[1, "factor"] == 0.0
        model.Data.model_point_file = "past_sec.csv"
        _refused(model.Data.model_point_table,
                 f"past_sec.csv: lives_if_init must be at most surv_to_payout_init, "
                 f"survival only falling; it is not at point_id [{life}]")
    finally:
        _release_all(model)
        model.close()


# The inputs at the edge of the graduation check's domain that Data accepts (omega_ages'
# rules 6 to 10): the male payout anchors a year apart, the least spacing, their forces
# falling, so that the law's c is below 1; the male death-cover anchors ending at 108,
# one below ω, the anchor at 109 moved there; and a death-cover rate of 0 at 31, an
# anchor whose neighbours are anchors a year away, whose log the check never takes.
DOMAIN_EDGE = {
    ANCHOR: _then(_anchored("M", (60, 61, 62), (0.03, 0.02, 0.015)),
                  _written("age", 108, _death_row("M", 109))),
    MORT: _written("mort_rate", 0.0, _death_row("M", 31)),
}


def test_the_graduation_check_s_domain_is_accepted_at_its_edge(tmp_path):
    """An input at the edge of the graduation check's domain is accepted, and read as
    ``Annuity_JP_S`` reads it (JPLIB-SEC-PLAN.md §9 item 7).

    ``Data`` refuses the anchors on which ``Annuity_JP_S``'s graduation check raises or
    fits a law it does not mean (:data:`UNREADABLE`), and no more: on the inputs of
    :data:`DOMAIN_EDGE`, each at the edge of a rule, S's check and its projection run, and
    so do this model's.  The twin of S point 1, a male issued at 30, which reads the
    death-cover rate at 31 in its fund's recursion and its best estimate, and the payout
    law from 65 in its check, agrees with S: the check's verdict, its residual in every
    month, bit for bit, and ``result_cf``.  The rates the law gives are not the table's,
    so the check fails in both models.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=DOMAIN_EDGE),
                      name=_name("edge_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _committed(), DOMAIN_EDGE),
                        name=_name("edge"))
    try:
        assert sec.Data.omega_ages()[("death_cover_2018", "M")] == 109
        s_proj, sec_proj = _point(s, 1), _row(sec, "twin", 1, 0)
        assert sec_proj.mort_rate_at_age(_code(sec_proj, "DEATH_COVER_2018"), 31) == 0.0
        resid = [[p.check_mort_graduation_resid(t) for t in range(p.proj_len())]
                 for p in (s_proj, sec_proj)]
        assert resid[0] == resid[1]
        assert s_proj.check_mort_graduation() is sec_proj.check_mort_graduation() is False
        assert frame_mismatches(s_proj.result_cf(), sec_proj.result_cf()) == []
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


def test_a_read_below_the_mortality_table_is_refused_naming_its_point(tmp_path):
    """A read below the first age of a mortality table is refused by the one cell that
    reads it, naming the point and the age, on an extract, so that the point is named by
    its label (§6.9, *the contract's bounds*).

    ``Annuity_JP_S``'s lookup raises ``KeyError``, naming no point.  The 死亡保険用 table's
    male rows are cut to start at 31, so that the twin of the anchor cell, issued at 30,
    has no rate at its first attained age, in its 予定死亡率 or its best estimate; and the
    年金開始後用 table's male rows to start at 61, so that the twin of point 3, annuitising
    at 60, has none at its first payout age.  ``Data`` reads each table, whose ages run on
    from their first, and every point issued older, or annuitising later, reads on.
    Above a table no read is made: the frame ends at the terminal age.  The reader,
    ``mort_rate_at_age``, is asked first, and then the reports.
    """
    anchor, older = _extract_label(1), _extract_label(3)
    cut = (lambda t: ((t["table"] == "death_cover_2018") & (t["sex"] == "M")
                      & (t["age"] < 31))
           | ((t["table"] == "annuity_payout_2007") & (t["sex"] == "M") & (t["age"] < 61)))
    model = _read_extract(tmp_path, edits={MORT: _dropped(cut)})
    try:
        assert model.Data.mort_ages().at[("death_cover_2018", "M"), "first"] == 31
        message = (f"point_id {anchor}: mort_table.csv has no death_cover_2018 rate at "
                   f"attained age 30 for sex M; its first age is 31")
        p = _point(model, anchor)
        _refused(lambda: p.mort_rate_at_age(_code(p, "DEATH_COVER_2018"), 30), message)
        _refused(lambda: p.mort_rate_base(0), message)
        _refused(p.result_cf, message)
        message = (f"point_id {older}: mort_table.csv has no annuity_payout_2007 rate at "
                   f"attained age 60 for sex M; its first age is 61")
        q = _point(model, older)
        assert q.mort_rate_base(179) > 0.0
        _refused(lambda: q.mort_rate_base(180), message)
        _refused(q.result_pols, message)
        assert len(_point(model, _extract_label(6)).result_cf()) == 420
    finally:
        _release_all(model)
        model.close()


def _committed_text():
    """The committed SEC table read as text, every cell the string the file holds, indexed
    by ``point_id`` as ints.

    Written back through the harness (:func:`jp_sec_support.temp_inputs`), each cell is
    the file's own text, which the models read as they read the committed file: a float
    read and written again comes back as itself wherever pandas' parser can give it back,
    and a test that holds a copy to the committed numbers exactly writes the file's text.
    """
    table = pd.read_csv(model_path(SEC).parent / TABLE, dtype=str, keep_default_na=False)
    labels = pd.Index(table["point_id"].astype(int), name="point_id")
    return table.drop(columns="point_id").set_index(labels)


# The committed rows the float-key test projects by default, as (row_kind, S point,
# source_mth), a row of each kind: the life-form anchor's twin, whose frame reads the
# 死亡保険用 table from 30 and the 年金開始後用 table to its terminal age, the payout
# factor's loop over it, and every lapse step; point 5 at its switch, its commutation
# priced off the factor table in month 0; and the loan point issued 13 months on, its
# duration a negative float.  Every other row runs on the full grid (J6).
FLOAT_ROWS = (("twin", 9, 0), ("derived", 5, 120), ("future", 8, -13))

# The model point table's whole columns, and each assumption table's keys, written as
# floats by the float-key test.
WHOLE_COLUMNS = ("duration_mth", "issue_age", "premium_term_y", "defer_gap_y",
                 "annuity_start_age", "payout_term_y", "guar_term_y", "tax_rider",
                 "apl_on", "loan_on")


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_annuity_jp_s_reads_it(sec_model, tmp_path,
                                                                 grid):
    """A key written ``65.0`` is the key 65, in every table and in every whole column,
    and a label written ``3.0`` is the point 3.

    ``Annuity_JP_S``'s lookups match a float key to the int the projection asks, and read
    the ages, the terms and the flags with ``int`` and ``bool``, so a table written by a
    tool that writes every number with a decimal point reads the same.  Each assumption
    table's keys, the mortality table's ages, the anchors' ages and terminal ages, the
    lapse steps' years and the commutation factors' counts, and the model point table's
    labels, whole columns and flags (:data:`WHOLE_COLUMNS`) are written as floats, and the
    table is read under the labels the file means, and the rows of
    :data:`FLOAT_ROWS`, which between them read every table at its first and last keys
    read, project what the committed tables project, exactly, and with
    ``JPLIB_SEC_FULL=1`` every other row: the model point table's other cells are written
    as the file's own text (:func:`_committed_text`).
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    def floats(table, *columns):
        return table.assign(**{c: [repr(float(v)) for v in table[c]] for c in columns})

    edits = {MORT: as_float("age"), ANCHOR: as_float("age", "omega_age"),
             LAPSE: as_float("from_year"), COMMUTE: as_float("remaining_years")}
    table = floats(_committed_text(), *WHOLE_COLUMNS)
    table = table.rename(index=lambda p: repr(float(p)))
    folder = _sec_inputs(tmp_path, table, edits)
    model = mx.read_model(folder, name=_name("floats"))
    try:
        read = model.Data.model_point_table()
        assert all(read[c].dtype == float for c in WHOLE_COLUMNS)
        assert read.index.dtype == "int64"
        assert list(read.index) == list(_committed().index)
        for point_id in _rows_of(_committed(), FLOAT_ROWS, grid):
            for report in REPORTS:
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
            _release(model, _key(model, point_id))
    finally:
        _release_all(model)
        model.close()


# The rows whose frames the order test compares by default, as (row_kind, S point,
# source_mth): the life-form anchor's twin, which reads the male rows of both mortality
# tables from 30 to the terminal age, the anchors' graduation and every lapse step; the
# female certain point's twin, the female rows; and point 5 at its switch, which reads the
# commutation factors.  Every other row runs on the full grid (J6).
ORDER_CORE = (("twin", 9, 0), ("twin", 2, 0), ("derived", 5, 120))


@pytest.mark.parametrize("grid", GRIDS)
def test_every_table_reads_the_same_in_any_row_order(tmp_path, grid):
    """Each table ``Data`` accepts in any row order reads the same with its rows reversed
    (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*), and the
    anchor table with its lines interleaved.

    ``Data`` checks a table's keys as a set, so it accepts its rows in any order, and the
    model reads every row by its key: each table's first and last ages and each terminal
    age by ``min``, ``max`` and the sorted keys, the anchors in age order for the Makeham
    law and the log-linear graduation, the lapse step at or below the duration, the
    commutation factors by their count and the bases by item.  So from a copy whose model
    point table and five assumption tables are each reversed, and whose anchor table has
    every second line first, and from a copy of the committed tables, the readers give the
    same, the two that sort a table of unique keys, the mortality and lapse tables, the
    same frames, and the rows of :data:`ORDER_CORE` read the same anchors and the same
    Makeham law and project the same frames exactly, by default, and every other row with
    ``JPLIB_SEC_FULL=1``.  A scan that kept the last row it met would read another age's
    rate, and a fit through the anchors in the file's order another law.  The anchor table
    is interleaved, not reversed, because each sex's three payout anchors are equally
    spaced, and through three such anchors reversed the fit is the same law: interleaved,
    neither sex's are in age order or its reverse.
    """
    def backwards(table):
        return table.iloc[::-1].reset_index(drop=True)

    def interleaved(table):
        return pd.concat([table.iloc[1::2], table.iloc[::2]], ignore_index=True)

    edits = {name: backwards for name in (MORT, LAPSE, PRICING, EXPENSE, COMMUTE)}
    edits[ANCHOR] = interleaved
    shipped = _read_edited(tmp_path / "shipped", lambda table: table)
    turned = _read_edited(tmp_path / "turned", lambda table: table.iloc[::-1], edits=edits)
    try:
        assert list(turned.Data.model_point_table().index) == list(range(30, 0, -1))
        anchors = turned.Data.mort_anchor_table_rows()
        for sex in ("M", "F"):
            ages = list(anchors["age"][(anchors["table"] == "annuity_payout_2007")
                                       & (anchors["sex"] == sex)])
            assert ages not in (sorted(ages), sorted(ages, reverse=True)), (sex, ages)
        assert turned.Data.mort_ages().sort_index().equals(
            shipped.Data.mort_ages().sort_index())
        assert turned.Data.omega_ages().sort_index().equals(
            shipped.Data.omega_ages().sort_index())
        assert turned.Data.commute_last_year() == shipped.Data.commute_last_year() == 14
        for reader in ("mort_table", "lapse_table", "lapse_rates"):
            assert turned.Data.cells[reader]().equals(shipped.Data.cells[reader]()), reader
        found = []
        for label in _rows_of(_committed(), ORDER_CORE, grid):
            mine, want = _point(turned, label), _point(shipped, label)
            for report in REPORTS:
                found += [f"point {label}, {report}: {line}" for line in frame_mismatches(
                    want.cells[report](), mine.cells[report](), rtol=0, atol=0)]
            for cell in ("annuity_due_life_factor", "annuity_due_factor",
                         "commute_value_pp"):
                if mine.duration_mth_init() <= mine.annuitisation_t():
                    a, b = mine.cells[cell](), want.cells[cell]()
                    if a != b:
                        found.append(f"point {label}, {cell}: {a!r}, not {b!r}")
            payout = _code(mine, "ANNUITY_PAYOUT_2007")
            for cell, args in (*(("makeham_coeff", (payout, k)) for k in range(3)),
                               ("mort_anchor_ages", ("death_cover_2018",))):
                a, b = mine.cells[cell](*args), want.cells[cell](*args)
                if a != b:
                    found.append(f"point {label}, {cell}{args}: {a!r}, not {b!r}")
            _release(turned, _key(turned, label))
            _release(shipped, _key(shipped, label))
        assert not found, found[:10]
    finally:
        _release_all(turned)
        turned.close()
        _release_all(shipped)
        shipped.close()


def test_a_payout_table_past_omega_age_max_is_refused_by_proj_len(tmp_path):
    """A payout table carried past ``omega_age_max`` is refused on every point of that sex,
    and admitted once the Reference is moved (§6.9, *an input that lengthens cover*).

    The anchor table's female terminal age of the 年金開始後用 table is written 127, one past
    the last age the rates hold, which ``Data`` admits (:data:`UNREADABLE` refuses 128).
    It would lengthen the female life form's cover past the caches the C step sizes from
    ``omega_age_max``, 126, so ``proj_len()`` refuses each female point by name, the
    certain form among them, whose own frame it does not lengthen, since the bound is the
    contract's and not the form's; each male point projects as committed.  With
    ``omega_age_max`` at 127 the female points project again.
    """
    edits = {ANCHOR: _written("omega_age", 127, _anchors("annuity_payout_2007", "F"))}
    model = mx.read_model(_sec_inputs(tmp_path, _committed(), edits), name=_name("omega"))
    try:
        assert model.Data.omega_ages()[("annuity_payout_2007", "F")] == 127
        table = model.Data.model_point_table()
        female = table.index[table["sex"] == "F"].tolist()
        assert female == [2, 5, 8, 15, 20, 25, 26, 30], female
        for label in female:
            _refused(_point(model, label).result_cf,
                     f"point_id {label}: the terminal age of annuity_payout_2007 for sex F, "
                     f"127, is above omega_age_max, 126")
        assert _point(model, 1).proj_len() == 540
        model.Projection.omega_age_max = 127
        assert [_point(model, label).proj_len() for label in (2, 5, 30)] == [540, 240, 553]
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The two clocks


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On a twin of S's new business the two coincide, and its policies enter as new business
    at ``t = 0``.  The life-form point valued at 245 is in payout, in policy year 21, at
    attained age 70 at ``t = 0``, has 620 months of cover left, and is on the books from
    ``t = 0`` with no new business.  The point issued 13 months on has nothing in force and
    nothing to do before ``t = 13``, and a frame of 553 months.  The life-form point valued
    in the first month of its terminal age, 122, loses every life in force at ``t = 0`` to
    the mortality cap, and nothing is carried into ``t = 1``, as S carries nothing into its
    ``pols_if(865)``.  A timing the model does not know is refused rather than answered
    with another count.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 539)] == [0, 1, 539]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len()) == (540, 540)
    old = _row(sec_model, "derived", 4, 245)
    assert (old.duration_mth(0), old.policy_year(0), old.age(0)) == (245, 21, 70)
    assert old.duration_mth(0) > old.annuitisation_t() == 240
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0)) == (620, 0, 0.0)
    assert old.is_active(619) and not old.is_active(620)
    assert old.pols_if_init() == old.pols_if(0) == old.policy_count() > 0.0
    fut = _row(sec_model, "future", 8, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 553)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 4, 864)
    assert (last.proj_len(), last.age(0), last.mort_rate(0)) == (1, 122, 1.0)
    assert last.pols_if(0) > 0.0 and last.pols_death(0) == last.pols_if(0)
    assert last.pols_if_at(1, _code(last, "BEF_NB")) == 0.0 and last.pols_if(1) == 0.0
    _refused(lambda: old.pols_if_at(0, "BEF_NOTHING"), "invalid timing")


def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model):
    """The acquisition expense and the initial commission fall in the issue month, on the
    policies issued, and on nothing else (§6.9).

    ``Annuity_JP_S`` charges them on the count at ``t = 0``, its issue month, which a point
    valued in force would read as a second issue.  Here each is charged on
    ``pols_new_biz(t)``: a twin pays both at ``t = 0``; the point with no 据置期間 valued at
    168, its last premium in month 0, pays neither, its first month's expense the
    maintenance alone and its commission the renewal alone; and the point issued 13 months
    on pays nothing before ``t = 13`` and both there, its maintenance a year inflated.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert twin.expenses(0) == 30000.0 + 4000.0 / 12.0 * twin.pols_if(0)
    assert twin.commissions(0) == 0.4 * twin.premium_pp() * twin.pols_new_biz(0) == 72000.0
    old = _row(sec_model, "derived", 3, 168)
    assert old.pols_new_biz(0) == 0.0
    assert old.expenses(0) == 4000.0 / 12.0 * 1.0 * old.pols_if(0)
    assert old.commissions(0) == 0.02 * old.premiums(0) > 0.0
    fut = _row(sec_model, "future", 8, -13)
    assert all(fut.expenses(t) == fut.commissions(t) == 0.0 for t in range(13))
    assert fut.commissions(13) == 0.4 * fut.premium_pp() * fut.policy_count() > 0.0
    assert fut.expenses(13) == 30000.0 + 4000.0 / 12.0 * (1.0 + INFLATION) * fut.pols_if(13)


def test_the_premium_and_renewal_commission_run_on_the_policy_clock(sec_model):
    """The premium falls at each 契約応当日 of the 保険料払込期間, and renewal commission from
    policy year 2 to its end, on the policy clock (§6.9).

    The anchor cell valued at 125 pays no premium at ``t = 0``, five months past an
    anniversary, and pays its twelfth at ``t = 7``, policy month 132, with renewal
    commission on it.  The point with no 据置期間 valued at 168 pays its fifteenth and last
    at ``t = 0`` and none at ``t = 12``, its 払込満了.  The point issued 13 months on pays its
    first at ``t = 13``, with no renewal commission, none at ``t = 14`` or 24, and its second
    at ``t = 25``, its twelfth policy month, renewal commission on it.
    """
    anchor = _row(sec_model, "derived", 1, 125)
    assert anchor.premiums(0) == anchor.commissions(0) == 0.0
    assert anchor.premiums(7) == anchor.premium_pp() * anchor.pols_if(7) > 0.0
    assert anchor.commissions(7) == 0.02 * anchor.premiums(7)
    last = _row(sec_model, "derived", 3, 168)
    assert last.premiums(0) > 0.0 and last.premiums(12) == last.commissions(12) == 0.0
    fut = _row(sec_model, "future", 8, -13)
    assert fut.premiums(13) == fut.premium_pp() * fut.pols_if(13)
    assert fut.commissions(13) == 0.4 * fut.premium_pp() * fut.policy_count()
    assert [fut.premiums(t) for t in (12, 14, 24)] == [0.0, 0.0, 0.0]
    assert [fut.commissions(t) for t in (12, 14, 24)] == [0.0, 0.0, 0.0]
    assert fut.commissions(25) == 0.02 * fut.premiums(25) > 0.0


def test_the_switch_runs_on_the_policy_clock(sec_model, tmp_path):
    """The 年金支払開始日 falls at policy month ``n``, whatever month of the valuation clock
    it is, and the count in payout reads the count at ``max(n, t_entry)`` (§6.9; R2).

    The anchor cell valued at 360 reads the 死亡保険用 table, the deferral's best-estimate
    factor and its maintenance to ``t = 59``, and the 年金開始後用 table, the payout's
    factor and its maintenance from ``t = 60``, policy month 420, where B is struck, its
    first instalment paid on the count there, and its count carried on unchanged, no
    policy commuting.  The anchor cell valued at its switch strikes B in month 0 from the
    年金原資 it opens with, and the point whose every policy commutes, valued at its
    switch, pays the commuted value of B over its ten instalments on its whole count in
    month 0, from the 年金原資 it opens with, worked here: B is ``(F (1 - theta) +
    dividends) / adue(10)`` rounded down to the 100 yen, nothing after.  A point valued in
    payout carries its count, the certain form's in full to its last month, where it
    matures.  And the lapses stop at the switch on the policy clock, which the shipped
    rate of 0 from the anniversary before it hides: on a lapse table at 5% there, the
    anchor cell valued at 360 lapses to ``t = 59`` and from ``t = 60`` none, the rate read
    on.
    """
    early = _row(sec_model, "derived", 1, 360)
    assert [early.mort_table_name(t) for t in (59, 60)] == [
        _code(early, "DEATH_COVER_2018"), _code(early, "ANNUITY_PAYOUT_2007")]
    factors = [early.pricing_basis(f"mort_be_factor_{phase}") for phase in ("defer", "payout")]
    assert [early.mort_be_factor(t) for t in (59, 60)] == factors and factors[0] != factors[1]
    assert [early.mort_rate(t) for t in (59, 60)] == [
        min(f * early.mort_rate_base(t), 1.0) for f, t in zip(factors, (59, 60))]
    assert early.expenses(59) == 4000.0 / 12.0 * early.inflation_factor(59) * early.pols_if(59)
    assert early.expenses(60) == 2000.0 / 12.0 * early.inflation_factor(60) * early.pols_if(60)
    b = early.annuity_amount_pp()
    assert early.claims(60, _code(early, "ANNUITY")) == b * early.pols_if(60) > 0.0
    assert early.pols_if(61) == early.pols_if(60) - early.pols_commute(60) == early.pols_if(60)
    at = _row(sec_model, "derived", 1, 420)
    assert at.annuity_fund_pp() == at.av_pp_prev_anniv_init() == at.av_pp(35)
    assert at.annuity_amount_pp() == b
    whole = _row(sec_model, "derived", 5, 120)
    f = whole.av_pp_prev_anniv_init()
    assert whole.annuity_fund_pp() == f
    gross = f * (1.0 - whole.annuitisation_charge()) + whole.div_acc_pp(10)
    want = float(int(gross / whole.annuity_due_factor() / 100.0)) * 100.0
    assert whole.annuity_amount_pp() == want > 0.0
    assert whole.pols_commute(0) == whole.pols_if(0) > 0.0
    assert whole.claims(0, _code(whole, "COMMUTATION")) == (
        want * whole.commute_factor(10) * whole.pols_if(0))
    assert whole.claims(0, _code(whole, "ANNUITY")) == 0.0
    assert all(whole.pols_if(t) == 0.0 for t in range(1, whole.proj_len()))
    carried = _row(sec_model, "derived", 1, 431)
    last = carried.proj_len() - 1
    assert all(carried.pols_if(t) == carried.policy_count() for t in range(last + 1))
    assert carried.pols_maturity(last) == carried.pols_if(last) > 0.0
    model = _read_edited(tmp_path, lambda t: t, {LAPSE: lambda t: t.assign(
        lapse_rate=t["lapse_rate"].where(t["segment"] != "pre_annuitisation", 0.05))})
    try:
        late = _row(model, "derived", 1, 360)
        assert late.lapse_rate(59) == late.lapse_rate(60) > 0.0
        assert late.pols_lapse(59) > 0.0 == late.pols_lapse(60)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# NaN at the bounds, and the checks


# A NaN sent to each bound, as (the bound, the S point whose twin reads it, the calls that
# must give the float NaN, and the cells whose value at the given arguments is set to NaN
# before any call).  Each bound is Annuity_JP_S's, its operands in its order wherever they
# are numbers, and a NaN in any operand kept: the mortality and lapse caps, min(x, 1.0),
# the bound second; the dynamic lapse's floor at 0 on the rate's excess, a NaN rate, and
# its floor at 1 and cap on the multiplier, a NaN phi, each of which S's max and min, their
# bounds first, would read as the multiplier's floor of 1; the floors at 0 of the death
# benefit and the cash value net of the balances, of the surrender charge's run-off, of the
# 年金原資, and of the deaths in payout; the cash value's floor and its cap at the death
# benefit, a NaN in the fund or in the cap; the loan's cap, a NaN in the balance carried
# or in the cash value capping it; the life form's count, max(1{guarantee}, L(t) / L(n)),
# and the annuity factor's weight, max(1{j < g}, survival), each of which S's max would
# read as the guarantee's 1.  No input the frame accepts sends a NaN to them, since Data
# refuses each input that is not a finite number in its range, so the values are set in a
# cell; the C step brings them to its form.
NAN_BOUNDS = [
    ("the mortality cap, min(q, 1.0)", 1,
     [("mort_rate", (0,)), ("mort_rate_mth", (0,)), ("lives_if", (1,)),
      ("pols_if_frac", (1,))], (("mort_rate_base", (0,)),)),
    ("the lapse cap, min(w M, 1.0)", 1,
     [("lapse_rate", (0,)), ("lapse_rate_mth", (0,)), ("pols_lapse", (0,)),
      ("pols_if_frac", (1,))], (("lapse_rate_base", (0,)),)),
    ("the dynamic lapse's floor at 1 and cap, a NaN phi", 8,
     [("lapse_dyn_factor", (0,)), ("lapse_rate", (0,))], (("Data.lapse_dyn_phi", ()),)),
    ("the dynamic lapse's floor at 0, a NaN new-business rate", 8,
     [("lapse_dyn_factor", (0,)), ("lapse_rate", (0,))], (("rate_new", ()),)),
    ("the floors net of the balances, a NaN loan", 8,
     [("db_pp_net", (20,)), ("db_net_at_m", (241,)), ("cv_pp_net", (20,)),
      ("cv_net_at_m", (241,)), ("loan_pp", (21,)), ("annuity_fund_pp", ())],
     (("loan_pp", (20,)),)),
    ("the loan's cap, a NaN cash value", 8, [("loan_pp", (21,))], (("cv_pp", (21,)),)),
    ("the cash value's floor and cap, a NaN fund", 1,
     [("cv_pp", (5,)), ("cv_at_m", (61,)), ("cv_pp_net", (5,)), ("cv_net_at_m", (61,))],
     (("av_pp", (5,)),)),
    ("the cash value's cap, a NaN death benefit", 1, [("cv_pp", (5,))],
     (("db_pp", (5,)),)),
    ("the monthly cash value's cap, a NaN death benefit", 1, [("cv_at_m", (61,))],
     (("db_at_m", (61,)),)),
    ("the surrender charge's run-off floor", 1,
     [("surr_charge_pp", (5,)), ("surr_charge_at_m", (61,)), ("cv_pp", (5,)),
      ("cv_at_m", (61,))], (("Data.surr_charge_years", ()),)),
    ("the 年金原資's floor", 1, [("annuity_fund_pp", ())], (("av_pp", (35,)),)),
    ("the annuity factor's weight, a NaN survival", 9, [("annuity_due_life_factor", ())],
     (("mort_rate_at_age", ("ANNUITY_PAYOUT_2007", 70)),)),
    ("the life form's count, a NaN survival", 9,
     [("pols_if_frac", (425,)), ("pols_if", (425,))], (("lives_if", (425,)),)),
    ("the deaths' floor past the guarantee", 9, [("pols_death", (600,))],
     (("pols_if_frac", (601,)),)),
]


@pytest.mark.parametrize("bound, s_point, calls, put", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_bound_stays_nan(bound, s_point, calls, put):
    """A NaN that reaches a bound stays NaN, and is not read as the bound (§6.9;
    JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).

    ``min`` keeps its first argument unless a later one compares smaller, and ``max`` unless
    a later one compares larger, in modelx and compiled alike, and no comparison with NaN
    holds, so with its bound first each would turn a NaN into the bound, and with its bound
    second a NaN bound into no bound.  Each of :data:`NAN_BOUNDS` keeps
    ``Annuity_JP_S``'s operands where they are numbers, and the NaN where one is not.  The
    value is set in a cell of the twin of the S point, a table named by its code, or in
    the ``Data`` cell the projection reads a pricing value from, on a model read for the
    test, and every call must give the float NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        p = _row(model, "twin", s_point, 0)
        for name, args in put:
            if name.startswith("Data."):
                model.Data.cells[name[len("Data."):]][args] = float("nan")
                continue
            p.cells[name][tuple(_code(p, a) if isinstance(a, str) else a
                                for a in args)] = float("nan")
        lost = [f"{name}{args} = {value!r}" for name, args in calls
                for value in [p.cells[name](*args)]
                if not (type(value) is float and math.isnan(value))]
        assert not lost, f"{bound} loses a NaN: {lost}"
    finally:
        _release_all(model)
        model.close()


# Each check and the residual it compares.
CHECKS = [("check_pols_roll_fwd", "check_pols_roll_fwd_resid"),
          ("check_lives_roll_fwd", "check_lives_roll_fwd_resid"),
          ("check_fund", "check_fund_resid"),
          ("check_cv_cap", "check_cv_cap_resid"),
          ("check_annuity_total", "check_annuity_total_resid"),
          ("check_net_cf", "check_net_cf_resid"),
          ("check_mort_graduation", "check_mort_graduation_resid")]


def _check_args(p, check):
    """The arguments ``check`` reads its residual at on ``p``: the frame, ``t = 0 ..
    proj_len() - 1``, and for the fund's, the anniversaries ``s = d_0 .. proj_years() -
    1``, none on a point valued in payout, where the check reads no year."""
    if check == "check_fund":
        if p.duration_init() >= p.annuitisation_y():
            return []
        return [(s,) for s in range(p.duration_init(), p.proj_years())]
    return [(t,) for t in range(p.proj_len())]


def test_no_check_passes_a_tolerance_that_is_not_a_number():
    """No check passes where its tolerance is not a number: each is refused it by name,
    before it compares (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11).

    A check is ``abs(resid) <= tolerance`` over its range, or ``resid >= -tolerance``, and
    no comparison with NaN holds, so a NaN tolerance would fail it, and the fund's on a
    point valued in payout, which compares nothing, would pass it.  ``roll_fwd_tol`` at
    NaN, set on a model read for the test before it computes anything, is refused by every
    check of every committed point of each kind, each asking the frame first, the fund's
    included; on the shipped tolerance each is the bool True.
    """
    rows = (("twin", 1, 0), ("derived", 4, 245), ("future", 8, -13))
    for tolerance in (math.nan, None):
        model = mx.read_model(model_path(SEC), name=_name("nan_check"))
        try:
            if tolerance is None:
                assert model.Projection.roll_fwd_tol == 1e-10
            else:
                model.Projection.roll_fwd_tol = tolerance
            for row in rows:
                p = _row(model, *row)
                label = _label(model.Data.model_point_table(), *row)
                for check, _ in CHECKS:
                    if tolerance is not None:
                        _refused(p.cells[check],
                                 f"point_id {label}: roll_fwd_tol must be a finite number, "
                                 f"not nan")
                    else:
                        assert p.cells[check]() is True, (row, check)
        finally:
            _release_all(model)
            model.close()


def _nan_at_the_first_month(t):
    """A residual NaN at ``t = 0``, the first month of a check, and 0 at every other: one
    of the formulas a test puts in place of a residual's, each read in the Space's
    namespace."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_last_month(t):
    """A residual NaN in the frame's last month, ``proj_len() - 1``, and 0 elsewhere."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


def _nan_at_the_first_anniversary(s):
    """The fund's residual NaN at ``d_0``, the first year its check reads, and 0 at every
    other."""
    return float("nan") if s == duration_init() else 0.0             # noqa: F821


def _nan_in_the_last_year(s):
    """The fund's residual NaN in the last year its check reads, ``proj_years() - 1``, and
    0 elsewhere."""
    return float("nan") if s == proj_years() - 1 else 0.0           # noqa: F821


# The committed rows the test below reads by default, a row of each kind, as (row_kind,
# S point, source_mth): the life form's twin; the anchor cell at its switch; the life form
# in payout inside its guarantee, whose fund's check reads no year; the APL point with a
# balance; and the point issued 13 months on.  The full grid reads every other row (J6).
NAN_RESID_CORE = (("twin", 9, 0), ("derived", 1, 420), ("derived", 4, 245),
                  ("derived", 7, 50), ("future", 8, -13))


@pytest.mark.parametrize("grid", GRIDS)
@pytest.mark.parametrize("check, resid", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, grid):
    """Each check returns False where its residual is NaN at one argument of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    No input the frame accepts gives a residual a NaN, so the residual's formula is
    replaced, on a model read for the test, by one that is NaN at one argument and 0 at
    every other: the first of the check's own range, then its last (:func:`_check_args`),
    the fund's its first and last years.  On each committed row the residual is
    NaN at that argument and at no other of the range, and the check is the bool False
    each time, where with its own formula it is True: by default on five rows, one of each
    kind (:data:`NAN_RESID_CORE`), and with ``JPLIB_SEC_FULL=1`` on every other.  A row
    valued in payout gives the fund's check no year to read, and its check is True.  A
    check that asked whether any residual was past its tolerance, ``not abs(r) > tol``,
    would pass NaN, and a loop that stopped a year short, or started a month late, would
    pass the argument it skips.
    """
    if check == "check_fund":
        formulas = (_nan_at_the_first_anniversary, _nan_in_the_last_year)
    else:
        formulas = (_nan_at_the_first_month, _nan_in_the_last_month)
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        table = model.Data.model_point_table()
        rows = set(_rows_of(table, NAN_RESID_CORE, grid))
        keys = [key for key, label in zip(point_keys(model), table.index) if label in rows]
        assert len(keys) == (5 if grid == "core" else len(table) - 5), keys
        for n, formula in enumerate(formulas):
            model.Projection.cells[resid].formula = formula
            for key in keys:
                p, shipped = projection(model, key), projection(sec_model, key)
                args = _check_args(p, check)
                if not args:
                    assert p.duration_init() >= p.annuitisation_y(), key
                    assert p.cells[check]() is True, key
                    continue
                index = args[0] if n == 0 else args[-1]
                where = (key, formula.__name__, index)
                assert math.isnan(p.cells[resid](*index)), where
                assert sum(math.isnan(p.cells[resid](*a)) for a in args) == 1, where
                assert shipped.cells[check]() is True, where
                assert p.cells[check]() is False, where
                _release(model, key)
    finally:
        _release_all(model)
        model.close()


def test_the_instalment_check_fails_a_total_that_is_not_a_number(sec_model):
    """``check_annuity_total`` is False where the instalments' total from the valuation
    date is NaN and every instalment's residual a number (JPLIB-SEC-PLAN.md §4, *Settled by
    Medical's E step*).

    The check compares two things: each guaranteed instalment with B, its residual, which
    the test above holds, and the instalments due from the valuation date, summed over
    every month of the guarantee, with their number times B.  A NaN instalment in a month
    between two instalment dates, where the residual is 0 without reading it, leaves every
    residual a number and the total NaN: a check that asked whether the total was past its
    tolerance, ``not abs(total - due B) > tol``, would pass it.  On the anchor cell at its
    switch, whose ten instalments fall in months 0, 12, .. 108, the instalment of month 1
    is set to NaN on a model read for the test.
    """
    assert _row(sec_model, "derived", 1, 420).check_annuity_total() is True
    model = mx.read_model(model_path(SEC), name=_name("nan_total"))
    try:
        p = _row(model, "derived", 1, 420)
        p.cells["annuity_pp"][1] = float("nan")
        assert not any(math.isnan(p.check_annuity_total_resid(t))
                       for t in range(p.proj_len()))
        assert p.check_annuity_total() is False
    finally:
        _release_all(model)
        model.close()


# A power an input the model accepts pushes past the largest float, as (case, the edits of
# the inputs both models read, the edit of the SEC table, the S point and the call that
# meets it): expense inflation of 1e20 a year, past it at t = 192, (1e20)^16, on the twin
# of the point whose every policy commutes, the shortest frame that reaches it (J6); and a
# payout 予定利率 of 1e10 on the life form, its annuity factor's discount past it at the
# 32nd year of the loop to ω, (1e10)^31, which S reads from its pricing table and this
# model from the point's column.  Python's float power raises OverflowError past the
# largest float, in both models, from a finite base; Data refuses an infinite base
# (UNREADABLE).  No other power of the model can leave the floats on an input Data
# accepts: each decrement's monthly rate raises a number from 0 to 1 to the power 1/12,
# each other discount is a power below 1, and the graduation check's Makeham law, its
# powers of c and its exponential, Data holds finite at every age the check reads, refusing
# the anchors on which they would leave the floats (omega_ages' rule 8, UNREADABLE).
OVERFLOWS = [
    ("expense inflation past the largest float",
     {EXPENSE: _written("value", 1e20, _key_is("item", "inflation_rate"))}, None, 5,
     "inflation_factor", (192,)),
    ("a payout rate past the largest float in the life annuity's factor",
     {PRICING: _written("value", 1e10, _key_is("item", "int_rate_payout"))},
     _set("int_rate_payout", [9], 1e10), 9, "annuity_due_life_factor", ()),
]


@pytest.mark.parametrize("case, edits, sec_edit, s_point, cell, args", OVERFLOWS,
                         ids=[c[0] for c in OVERFLOWS])
def test_a_power_past_the_largest_float_raises_python_s_overflow(tmp_path, case, edits,
                                                                 sec_edit, s_point, cell,
                                                                 args):
    """Each power an accepted input pushes past the largest float raises what
    ``Annuity_JP_S`` raises: Python's ``OverflowError``, on the twin of the S point,
    through the same call (:data:`OVERFLOWS`), and through its report."""
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits)
    s = mx.read_model(s_folder, name=_name("overflow_s"))
    table = sec_edit(_committed()) if sec_edit is not None else _committed()
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", table, edits),
                        name=_name("overflow"))
    try:
        outcomes = []
        for proj in (_point(s, s_point), _row(sec, "twin", s_point, 0)):
            for call in (lambda: proj.cells[cell](*args), proj.result_cf):
                try:
                    call()
                    outcomes.append("returned")
                except Exception as err:            # the outcome compared
                    outcomes.append(_raised(err))
        assert outcomes[0].startswith("OverflowError") and len(set(outcomes)) == 1, (
            outcomes)
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# ---------------------------------------------------------------------------
# An extract


# The rows of the extract the test projects by default, as (row_kind, S point,
# source_mth), a row of each kind: the twin of the point whose every policy commutes, the
# shortest frame issued now; the life form in payout inside its guarantee, its survival at
# the switch carried; and the point issued 13 months on.  Every other row is projected on
# the full grid (J6).
EXTRACT_ROWS = (("twin", 5, 0), ("derived", 4, 245), ("future", 8, -13))


def _extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    return extract


# How run_sec.py describes the life-form point 4's product.
LIFE_PRODUCT = ("M50 kojin nenkin hoken (individual annuity), premium 600,000 JPY a year "
                "for 10 years, 10-year deferral gap, annuity from age 70: whole-life annuity "
                "with a 10-year guarantee, tax rider")


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path, grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made
    each shipped row, and an administration extract carries none of them.  Read without
    them, every label changed, a row of each kind (:data:`EXTRACT_ROWS`) projects what the
    committed table projects, in every report, exactly, and with ``JPLIB_SEC_FULL=1`` every
    other row; and ``run_sec.py``, run beside that extract, prints the point without
    saying where it came from.  On every shipped row ``source_mth`` equals
    ``duration_mth``, so a formula that read the one for the other would pass every test
    that leaves ``duration_mth`` as generated.  And a refusal names the extract's label.
    """
    extract = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    committed = _committed()
    assert (committed["source_mth"] == committed["duration_mth"]).all()
    folder = _sec_inputs(tmp_path / "extract", extract)
    model = mx.read_model(folder, name=_name("extract"))
    try:
        table = model.Data.model_point_table()
        assert not set(generated_columns(SPEC)) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        keys, base_keys = point_keys(model), point_keys(sec_model)
        for at in [list(committed.index).index(label)
                   for label in _rows_of(committed, EXTRACT_ROWS, grid)]:
            mine, base = projection(model, keys[at]), projection(sec_model, base_keys[at])
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=0, atol=0) == [], (keys[at], report)
            _release(model, keys[at])
    finally:
        _release_all(model)
        model.close()
    if grid == "full":
        return
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "JP-ANN-0004-M245"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 4, 245).pols_if(0)
    assert out.splitlines()[:2] == [
        f"model point {label}: JP-ANN-0004-M245 - {LIFE_PRODUCT}",
        f"at the valuation date: in force 245 months, in payout: policy year 21, attained "
        f"age 70, {count:.6f} in force"]
    last = extract.index[extract["policy_id"] == "JP-ANN-0004-M864"][0]
    moved = _set("duration_mth", [last], 865)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved), name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 865 is at or past the end of cover, "
                 f"policy month 865")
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


# ---------------------------------------------------------------------------
# The runner


# How run_sec.py describes the anchor cell's product, S point 1's.
ANCHOR_PRODUCT = ("M30 kojin nenkin hoken (individual annuity), premium 180,000 JPY a year "
                  "for 30 years, 5-year deferral gap, annuity from age 65: 10-year kakutei "
                  "nenkin (annuity-certain), tax rider")

# The decimals run_sec.py prints result_cf's columns to: the count in force to six, every
# cash flow to 2; and the count a projection year takes at its first month.
DECIMALS = {"pols_if": 6}
YEAR_COUNTS = ("pols_if",)


def _rounded(frame):
    """``frame`` rounded as ``run_sec.py`` prints it (:data:`DECIMALS`)."""
    return frame.round({c: DECIMALS.get(c, 2) for c in frame.columns})


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    phase = "deferral" if d < p.annuitisation_t() else "payout"
    return (f"in force {d} months, in {phase}: policy year {p.policy_year(0)}, attained "
            f"age {p.age(0)}, {p.pols_if(0):.6f} in force")


# The rows the block runs on by default, a copy of the runner beside them, as (row_kind,
# S point, source_mth), a row of each kind: the twin of the point whose every policy
# commutes, the shortest frame issued now; the life form at its terminal age, the shortest
# frame in force, one month; and the point issued 13 months on.  The full grid runs the
# block on the committed table (J6).
BLOCK_CORE = (("twin", 5, 0), ("derived", 4, 864), ("future", 8, -13))


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_a_point_and_the_block(sec_model, grid, tmp_path):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell, the runner's default, with its lines at the valuation
    date, each asserted whole, so that a longer number cannot pass for the one asserted,
    and its first twelve rows of cash flows and counts.  Point 17, the life form in payout
    at 245, with its state at ``t = 0``; point 25, the loan point at 241; and point 30, to
    be issued 13 months on: each with the lines that say where its row came from and where
    it stands, which only the committed table's generator columns can say.  And the block:
    a line for each point, in table order, and no more, its first twelve rows, which must
    be the points' frames summed row by row, as this test sums them, and those frames
    summed into projection years, each year's count that in force in its first month.  The
    default run runs the anchor cell and point 17, and the block on three rows of the
    committed table, a copy of the runner beside them, a row of each kind
    (:data:`BLOCK_CORE`); ``JPLIB_SEC_FULL=1`` runs points 25 and 30, and the block on the
    committed table, its 30 points.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    p = _row(sec_model, "derived", 4, 245)
    loan = _row(sec_model, "derived", 8, 241)
    points = {
        "17": [f"model point 17: JP-ANN-0004-M245 (S's JP-ANN-0004 at its month 245) - "
               f"{LIFE_PRODUCT}",
               f"at the valuation date: in force 245 months, in payout: policy year 21, "
               f"attained age 70, {p.pols_if(0):.6f} in force",
               "proj_len = 620 months from the valuation date (t = 0..619); cover ends at "
               "policy month 865",
               "basis fixed at issue: deferral rate 1.0000%, payout rate 0.6500%, loan rate "
               "2.4000%",
               f"state at t = 0: annuitant's survival {p.lives_if_init():.6f}, fund at the "
               f"switch JPY {p.av_pp_prev_anniv_init():,.2f}, annuity B JPY "
               f"{p.annuity_amount_pp_init():,.0f} a year, survival at the switch "
               f"{p.surv_to_payout_init():.6f}"],
        "25": ["model point 25: JP-ANN-0008-M241 (S's JP-ANN-0008 at its month 241) - F30 "
               "kojin nenkin hoken (individual annuity), premium 180,000 JPY a year for 30 "
               "years, 5-year deferral gap, annuity from age 65: 10-year kakutei nenkin "
               "(annuity-certain), tax rider, policy loan, dividend 0.200%",
               f"at the valuation date: in force 241 months, in deferral: policy year 21, "
               f"attained age 50, {loan.pols_if(0):.6f} in force"],
        "30": ["model point 30: JP-ANN-0008-F13 (S's JP-ANN-0008, issued 13 months on) - "
               "F30 kojin nenkin hoken (individual annuity), premium 180,000 JPY a year for "
               "30 years, 5-year deferral gap, annuity from age 65: 10-year kakutei nenkin "
               "(annuity-certain), tax rider, policy loan, dividend 0.200%",
               "at the valuation date: to be issued at t = 13, 13 months after the "
               "valuation date",
               "proj_len = 553 months from the valuation date (t = 0..552); cover ends at "
               "policy month 540"]}
    for point_id, lines in points.items():
        if (point_id == "17") == (grid == "core"):
            assert _run_sec(runner, point_id).splitlines()[:len(lines)] == lines, point_id
    table = sec_model.Data.model_point_table()
    labels = list(table.index)
    if grid == "core":
        out = _run_sec(runner)
        assert out.splitlines()[:4] == [
            f"model point 1: JP-ANN-0001 (S's JP-ANN-0001) - {ANCHOR_PRODUCT}",
            "at the valuation date: issued at the valuation date, t = 0",
            "proj_len = 540 months from the valuation date (t = 0..539); cover ends at "
            "policy month 540",
            "basis fixed at issue: deferral rate 1.0000%, payout rate 0.6500%, loan rate "
            "2.4000%"]
        anchor = _row(sec_model, "twin", 1, 0)
        assert _rounded(anchor.result_cf().head(12)).to_string() in out
        assert anchor.result_pols().head(12).round(6).to_string() in out
        labels = _rows_of(table, BLOCK_CORE, "core")
        assert len(labels) == 3, labels
        folder = _sec_inputs(tmp_path, _committed().loc[labels])
        runner = shutil.copy(runner, folder.parent / "run_sec.py")
    out = _run_sec(runner, "--block")
    keys = dict(zip(table.index, point_keys(sec_model)))
    points = [projection(sec_model, keys[label]) for label in labels]
    assert out.splitlines()[:len(points) + 2] == [
        "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<15} {}; proj_len {}".format(
            label, table.at[label, "policy_id"], _standing(p), p.proj_len())
          for label, p in zip(labels, points)), ""]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum()
    assert _rounded(block.head(12)).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.drop(columns=list(YEAR_COUNTS)).groupby(years).sum()
    for i, count in enumerate(YEAR_COUNTS):
        annual.insert(i, count, block[count].groupby(years).first())
    assert _rounded(annual.head(12)).to_string() in out


# run_sec.py run as though it sat at /m/products/individual_annuity, in a products/ folder
# whose parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/individual_annuity/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Carried into Phase 1*; UKLIB-SEC-PLAN.md
    §6.1, *Record — M1*), so that the C step changed nothing in its code.  ``--cython``
    builds with the ``build_sec_cy.py`` the library carries at its root, beside
    ``products/``, so that lifelib and every ``lifelib.create()`` copy of the library build
    as the source repository does; at stage E it stopped there with the tool's message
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


# ---------------------------------------------------------------------------
# The docstrings, the names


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

    docutils reads a table's columns on the page, where a wide character, 保険料積立金 or
    基本年金額, takes two, and pads each such character before it slices a row by its
    rule's spans; the symbol map holds some.
    """
    return "".join(ch + "\0" if unicodedata.east_asian_width(ch) in "WF" else ch
                   for ch in line)


def _mapped_cells(doc):
    """The names in the Cells column of the symbol map in ``doc``, the Projection docstring.

    The map is an RST simple table whose header row starts ``Notes symbol``.  The runs of
    ``=`` in the border under the header give the column spans, on the page
    (:func:`_padded`).  A name is an identifier outside the parentheses of the column,
    ``av_pp`` of ``av_pp(s)``; a cell of two names maps both.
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


# What only Annuity_JP_S's docstrings may say: a reference into its Spaces, which the SEC
# pages would link to the wrong model; its clock, t counting policy months from issue and
# t = 0 the first policy month; and its frame's events at policy months passed as t.
STALE = re.compile(r"~\.Annuity_JP_S\.|``t = 0`` is the first|\bpolicy month t\b"
                   r"|``t = n``|\bt = n - 1\b|0-based policy month|floor\(t / 12\)")


@pytest.mark.docutils
def test_the_docstrings_parse_as_rst(sec_model):
    """Every docstring of the model parses as reStructuredText, without a warning.

    The docs build reads each docstring through docutils, which reports a malformed table, a
    bad indentation or an unclosed inline markup and drops what it cannot read; a raw-text
    test sees none of it.  Each docstring, dedented as autodoc dedents it and its Sphinx
    roles read as plain interpreted text, which docutils alone does not know, is parsed
    here, and any warning or error is a fault.  docutils comes with the docs build, not with
    the models' requirements, so the test is skipped where it is absent, and fails there
    under ``JPLIB_REQUIRE_DOCUTILS=1``; the column check of ``TestAgainstS`` runs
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


def test_running_in_force_adds_none_of_the_names_the_product_has_no_use_for(sec_model):
    """The cells running in force adds keep ``Annuity_JP_S``'s absences
    (``test_individual_annuity_jp.py``): nothing is paid for reaching the scheduled end,
    so no maturity benefit, sum assured or benefit amount, and no claim kind for it; no
    outgo-positive cash flow, the notes' sign income-positive; and the dividends are
    accumulated into B, never paid in cash.

    ``pols_maturity`` is the count whose cover ends at the scheduled end, paid for or not,
    and ``end_mth`` the policy month cover ends at: neither names a benefit.
    """
    names = set(sec_model.Projection.cells) | set(sec_model.Projection.refs)
    assert "pols_maturity" in names and "end_mth" in names
    for absent in ("claims_maturity", "maturity_pp", "benefit_pp", "sum_assured",
                   "liability_cf", "claims_dividend"):
        assert absent not in names, absent
    assert not [n for n in NEW_CELLS if "maturity" in n or "benefit" in n]
    twin = _row(sec_model, "twin", 1, 0)
    assert not {"claims_maturity", "claims_dividend"} & set(twin.result_cf().columns)
    assert "MATURITY" not in names
    _refused(lambda: twin.claims(420, _code(twin, "ALL") + 1), "invalid kind")


# ---------------------------------------------------------------------------
# The C step's representation (JPLIB-SEC-PLAN.md §6.9, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers, or a number (USLIB-SEC-PLAN.md R5-R8); the
# graduated rate is S's formula of its age, computed with Python's math.log and math.exp
# and the builtin round, which the registry admits in mort_rate_graduated and
# makeham_coeff alone (R16); a timing, a kind and a mortality table are int codes, and the
# claims' total is a code of its own, S's four kinds added left to right in S's order (R9,
# R12).  These tests hold the representation in modelx, with no compiler, in seconds: the
# compiled section after the fingerprint holds the compiled model to modelx on it.


def _twins(tmp_path, points, edits=None, tag="twins"):
    """S and SEC read on copies of their inputs holding the rows ``points`` names, as
    ``(s, sec)``.

    ``points`` is ``{label: (S point, changes)}``: S's row of each S point, with
    ``changes`` made, goes into S's table under ``label``, and the committed twin of the S
    point, with the same changes, into SEC's, its ``source_policy_id`` the row's
    ``policy_id``.  A twin opens on its issue values whatever the columns it shares with S
    hold, so this is the row the generator makes of the changed S row, as T6 holds of every
    committed twin, read without projecting S to find each row's first month.  ``edits``
    changes the other inputs of both, as :func:`jp_sec_support.temp_inputs` takes them
    (JPLIB-SEC-PLAN.md, *Record -- M10*, *Carried*: a representation test reads twins from
    committed rows).
    """
    s_table, committed = _s_table(), _committed()
    s_rows, sec_rows = [], []
    for label, (base, changes) in points.items():
        index = pd.Index([label], name="point_id")
        s_rows.append(s_table.loc[[base]].assign(**changes).set_axis(index))
        sec_rows.append(committed.loc[[_label(committed, "twin", base, 0)]]
                        .assign(**changes).set_axis(index))
    sec_table = pd.concat(sec_rows)
    sec_table["source_policy_id"] = sec_table["policy_id"]
    s = mx.read_model(temp_inputs(tmp_path / tag / "s", model_path(TWIN),
                                  model_points=pd.concat(s_rows), edits=edits),
                      name=_name(f"{tag}_s"))
    try:
        sec = mx.read_model(_sec_inputs(tmp_path / tag / "sec", sec_table, edits),
                            name=_name(tag))
    except BaseException:
        _release_all(s)
        s.close()
        raise
    return s, sec


# The kinds of claims a month pays together, by their names in S's order, where two pay:
# the deferral's deaths and lapses; the switch's first instalment beside the commutation,
# or beside the deaths on the life form with no guarantee, whose commuted value is 0; and
# the instalments beside the deaths after the guarantee on the life form.  No month pays
# three (test_the_all_total_is_s_sum_bit_for_bit_and_no_month_pays_three_kinds).  The
# committed points pay the first and the last, none of them commuting a part of its
# policies; the splice, which commutes 30% on every point, pays the second
# (TestTheSplice.test_no_month_of_a_splice_row_pays_three_kinds).
PAIRS = {("DEATH", "LAPSE"), ("ANNUITY", "COMMUTATION"), ("ANNUITY", "DEATH")}
COMMITTED_PAIRS = {("DEATH", "LAPSE"), ("ANNUITY", "DEATH")}


def _kinds_paid(proj):
    """``(paid, apart)`` on point ``proj``: the kinds of claims paid together in each month
    of the frame and the month after it, a set of tuples of their names in S's order, and
    each month whose total, ``ALL``, is not, by ``float.hex``, both the four kinds added
    left to right from 0.0 in S's order and their ``sum()`` on the Python running."""
    codes_ = [_code(proj, kind) for kind in KINDS]
    total, paid, apart = _code(proj, "ALL"), set(), []
    for t in range(proj.proj_len() + 1):
        values = [proj.claims(t, code) for code in codes_]
        paid.add(tuple(kind for kind, v in zip(KINDS, values) if v != 0.0))
        got = proj.claims(t, total)
        plain = 0.0 + values[0] + values[1] + values[2] + values[3]
        if (type(got) is not float or got.hex() != plain.hex()
                or got.hex() != float(sum(values)).hex()):
            apart.append(t)
    return paid, apart


def test_the_all_total_is_s_sum_bit_for_bit_and_no_month_pays_three_kinds(sec_model):
    """``claims(t, ALL)`` is ``Annuity_JP_S``'s ``claims(t)``, the ``sum()`` of its four
    kinds, to the last bit, on every Python, since no month pays more than two kinds.

    S totals its four kinds with ``sum()``, which from Python 3.12 compensates and on 3.11
    adds left to right, and ``ALL`` adds them left to right from 0.0, in S's order, with
    no compensated loop (JPLIB-SEC-PLAN.md §6.9, *C*).  The two agree to the last bit
    wherever at most two kinds are not 0: the sum of two numbers is their one rounded
    ``+``, compensated or not, and adding a zero moves no bit.  And no month pays three,
    on any point ``Data`` accepts: the deferral pays deaths and lapses alone, no
    instalment before the switch and no commutation outside its month; from the switch no
    lapse is paid; and the commutation's month pays no death but on the life form with no
    guarantee, whose commuted value, the factor for no instalments left, is 0, so that it
    pays no commutation (:data:`PAIRS`).  So no floor is needed, as Cancer's was, and the
    ``test`` job's 3.11 step need not run this: 3.11's ``sum()`` gives the same bits.

    On every committed point, in every month of the frame and the month after it, the
    total must be, by ``float.hex``, the four added left to right and their ``sum()`` on
    the Python running (:func:`_kinds_paid`), and the kinds paid together must make no
    three and exactly the pairs the committed points pay (:data:`COMMITTED_PAIRS`), so
    that the comparison meets two kinds at once.  The splice's rows are held alike on
    every row they compare, the commutation beside the instalment among them
    (:meth:`TestTheSplice.test_no_month_of_a_splice_row_pays_three_kinds`); the total is
    S's ``claims(t)`` itself on every twin of S's new business, in :class:`TestAgainstS`,
    which reads S as shipped
    (:meth:`TestAgainstS.test_the_claims_total_is_s_sum_in_s_order`); and every C4
    comparison of the compiled model holds the compiled total to this one's, the also
    asking ``ALL`` in every month, on the committed points in
    ``test_compiled_conventions_jp.py`` and on the splice grid here.
    """
    found, together = [], set()
    for key, label in zip(point_keys(sec_model), sec_model.Data.model_point_table().index):
        paid, apart = _kinds_paid(projection(sec_model, key))
        together |= paid
        found += [f"point {label}, t = {t}" for t in apart]
    assert not found, found[:10]
    assert {kinds for kinds in together if len(kinds) > 1} == COMMITTED_PAIRS, together
    assert PAIRS > COMMITTED_PAIRS


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each sex, each payout form, and each flag both ways, on the points that
# ship it so.  Data refuses a sex but M or F, a payout form but certain or life_guar, and a
# flag but True or False, 0 or 1, so no other value is read.  Each flag is read as S's
# table writes it, 0 or 1, and as True or False (FLAG_FORMS).
FLAGS = ("tax_rider", "apl_on", "loan_on")
DECODED = [
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    (1, {"payout_form": "certain"}), (9, {"payout_form": "life_guar"}),
    *[(p, {flag: value}) for flag, on, off in (("tax_rider", 1, 6), ("apl_on", 7, 1),
                                               ("loan_on", 8, 1))
      for p, value in ((on, 1), (off, 0))],
]
FLAG_FORMS = {"0/1": int, "True/False": bool}

# The cells each decoded point is compared on, Annuity_JP_S's own, which read the text or
# the flag themselves, or the sex's payout table, and the decodes here, each against S's
# reading of the text: the sex's row and the life form's flag.
DECODING_CELLS = ("sex", "payout_form", "tax_rider", "apl_on", "loan_on", "issue_age",
                  "annuity_start_age", "payout_term_y", "guar_term_y", "annuitisation_y",
                  "annuitisation_t", "proj_years", "proj_len", "annuity_due_factor",
                  "annuity_due_life_factor", "annuity_fund_pp", "annuity_amount_pp",
                  "commute_value_pp")
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex()),
           "is_life_form": lambda s: s.payout_form() == "life_guar"}
TABLES = ("death_cover_2018", "annuity_payout_2007")


def test_every_decode_is_annuity_jp_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``Annuity_JP_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin
    into a copy of SEC's, as :func:`_twins` reads them, once with each flag written as S's
    table writes it, 0 or 1, and once as True or False, every row's flags so
    (:data:`FLAG_FORMS`).  On each pair every cell of :data:`DECODING_CELLS` agrees
    exactly, in value and in type, the labels and the flags among them, the floats by
    ``float.hex``; each decode of :data:`DECODES` is S's reading of the text, the sex's row
    and the life form's flag; and for each table, as its code names it, the sex's row of
    the mortality array holds S's rate for that sex at every age of the table, from the
    row's first age, ``mort_rate_at_age`` is S's at every age from the first to one past
    the terminal age, and the terminal age is S's ``omega_age``.  T1 and the splice see
    these through the cells that use them, at the values their points carry; this sees
    every value, on its own.
    """
    found = []
    s_table = _s_table()
    for form, kind in FLAG_FORMS.items():
        points = {}
        for i, (base, changes) in enumerate(DECODED, start=1):
            flags = {flag: kind(s_table.at[base, flag]) for flag in FLAGS}
            changes = {**flags, **{c: kind(v) if c in FLAGS else v
                                   for c, v in changes.items()}}
            points[i] = (base, {**changes, "policy_id": f"JP-ANN-8{i:03d}"})
        s, sec = _twins(tmp_path, points, tag=f"decoded_{kind.__name__}")
        try:
            array, first = sec.Data.mort_table_array(), sec.Data.mort_age_first()
            omega = sec.Data.omega_age_array()
            for label, (base, changes) in zip(points, DECODED):
                case = f"S point {base} with {changes}, flags as {form}"
                sp, p = _point(s, label), _point(sec, label)
                for cell in DECODING_CELLS:
                    want, got = sp.cells[cell](), p.cells[cell]()
                    same = (type(got) is float and got.hex() == want.hex()
                            if type(want) is float else
                            got == want and type(got) is type(want))
                    if not same:
                        found.append(f"{case}: {cell}() is {got!r}, S {want!r}")
                for cell, read in DECODES.items():
                    want, got = read(sp), p.cells[cell]()
                    if got != want or type(got) is not type(want):
                        found.append(f"{case}: {cell}() is {got!r}, S's text gives "
                                     f"{want!r}")
                for name in TABLES:
                    code = _code(p, name.upper())
                    row = 2 * code + p.sex_code()
                    if not int(omega[row]) == sp.omega_age(name) == p.omega_age(code):
                        found.append(f"{case}: {name}'s row {row} ends at {omega[row]}, "
                                     f"S's omega_age {sp.omega_age(name)}")
                    rates = s.Data.mort_table()["mort_rate"]
                    for a in range(int(first[row]), sp.omega_age(name) + 2):
                        want = sp.mort_rate_at_age(name, a)
                        if p.mort_rate_at_age(code, a).hex() != float(want).hex():
                            found.append(f"{case}: mort_rate_at_age({code}, {a})")
                        if a <= sp.omega_age(name) and float(
                                array[row, a - int(first[row])]) != float(
                                rates.loc[(name, sp.sex(), a)]):
                            found.append(f"{case}: {name}'s row {row} at age {a}")
        finally:
            _release_all(sec)
            sec.close()
            _release_all(s)
            s.close()
    assert not found, found[:20]


def test_every_padded_array_holds_its_padding_and_no_reader_reads_it(sec_model):
    """The padding is NaN, or -1 in an int array, and each array's readers read inside
    what the file holds alone, to the last key and past it.

    ``Data`` tables the mortality rates by table and sex, each row from its own first age
    and as wide as the longest row, the death-cover table's female 18 to 113, and pads
    each shorter row past its last age; the anchors by table and sex, as wide as the most
    anchors a row holds, and pads each row past its count; and the commutation factors by
    the instalments left, from 0, which no instalment count is: as its docstring says,
    so that a read past a check, were one lost, would make every number after it NaN, or
    an anchor's age -1, rather than another key's value.  Inside, nothing is padding, and
    the lapse steps, rows of the steps alone, hold none.

    The readers: the table rate is read at the attained age, below the row's terminal age,
    and is 1 unread at it and past it, on every committed point in every month of cover,
    so that each of the four rows is read, the male payout row to 121, below its terminal
    age, 122, and never at it; the lapse step at the last step at or below the policy
    year, to the steps' last key, 10, and past it; and the commutation factor at each count
    from the table's first to its last, 14, by its key, and past it by the implied rate,
    and 0 at no instalment left.  The rows' first ages and the deferral table's last are
    read by no committed frame, and the compiled readers' test asks the reader there
    (:func:`test_the_compiled_loops_and_readers_hold_at_their_edges`).  Below a mortality
    table the reader refuses, naming the point
    (:func:`test_a_read_below_the_mortality_table_is_refused_naming_its_point`).
    """
    data = sec_model.Data
    mort, first, ages = data.mort_table_array(), data.mort_age_first(), data.mort_ages()
    keys = [(name, sex) for name in TABLES for sex in ("M", "F")]
    last = [int(ages.loc[key, "last"]) for key in keys]
    assert (list(first), last) == ([18, 18, 50, 50], [109, 113, 122, 126])
    assert list(data.omega_age_array()) == last
    assert mort.shape == (4, max(b - a for a, b in zip(first, last)) + 1) == (4, 96)
    for row in range(4):
        held = last[row] - int(first[row]) + 1
        assert not np.isnan(mort[row, :held]).any() and np.isnan(mort[row, held:]).all()
    count, anchor_ages = data.mort_anchor_count(), data.mort_anchor_age_array()
    anchor_rates = data.mort_anchor_rate_array()
    assert list(count) == [25, 22, 3, 3] and anchor_ages.shape == anchor_rates.shape == (
        4, 25)
    for row, n in enumerate(count):
        assert (anchor_ages[row, n:] == -1).all() and np.isnan(anchor_rates[row, n:]).all()
        assert (anchor_ages[row, :n] >= 0).all()
        assert not np.isnan(anchor_rates[row, :n]).any()
        assert list(anchor_ages[row, :n]) == sorted(anchor_ages[row, :n]), row
    factors, last_count = data.commute_factor_array(), data.commute_last_year()
    assert factors.shape == (last_count + 1,) and last_count == 14 and np.isnan(factors[0])
    assert not np.isnan(factors[1:]).any()
    steps, step_rates = data.lapse_step_years(), data.lapse_step_rates()
    assert data.lapse_step_count() == len(steps) == len(step_rates) == 5
    assert list(steps) == [0, 1, 2, 3, 10] and not np.isnan(step_rates).any()
    found, read, years = [], set(), set()
    for key, label in zip(point_keys(sec_model), data.model_point_table().index):
        p = projection(sec_model, key)
        for t in range(p.proj_len()):
            if not p.is_active(t):
                continue
            code, a = p.mort_table_name(t), p.age(t)
            row = 2 * code + p.sex_code()
            if a >= last[row]:
                want = 1.0
            else:
                want = float(mort[row, a - int(first[row])])
                read.add((row, a - int(first[row])))
            if p.mort_rate_base(t) != want:
                found.append(f"point {label}: mort_rate_base({t}) at age {a}")
            d = p.duration(t)
            if d < p.premium_term_y() and d < p.annuitisation_y() - 1:
                step = max(i for i, y in enumerate(steps) if y <= d)
                years.add(min(d, int(steps[-1]) + 1))
                if p.lapse_rate_base(t) != float(step_rates[step]):
                    found.append(f"point {label}: lapse_rate_base({t}) in year {d}")
    i = data.commute_int_rate()
    for j in range(-1, last_count + 3):
        want = (0.0 if j <= 0 else float(factors[j]) if j <= last_count
                else (1.0 - (1.0 + i) ** (-j)) / i * (1.0 + i))
        if p.commute_factor(j) != want:
            found.append(f"commute_factor({j}) is {p.commute_factor(j)!r}, not {want!r}")
    assert not found, found[:10]
    assert {row for row, _ in read} == {0, 1, 2, 3}
    assert (2, 121 - 50) in read and (2, 122 - 50) not in read
    assert {int(steps[-1]), int(steps[-1]) + 1} <= years, sorted(years)[-3:]


# The mortality table moved whole by MOVED_AGES, every age that far past any a frame reads
# and no gap in it, so that the model point table's reading refuses it by name before a
# rate of it is read: its array, asked directly, is held from each row's first age
# (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
MOVED_AGES = 2 ** 40

# Data's refusal of the moved table, whole: the anchor table's first terminal age is no
# longer inside it.
MOVED_REFUSAL = (f"{ANCHOR}: the omega_age of death_cover_2018 sex M, 109, must be above "
                 f"{18 + MOVED_AGES} and at most {110 + MOVED_AGES}, one past the last age "
                 f"{MORT} holds for it; it is not on lines {list(range(2, 27))}")


def _moved_mortality(table):
    """*mort_table.csv* with every age moved by :data:`MOVED_AGES`."""
    return table.assign(age=table["age"] + MOVED_AGES)


def test_the_mortality_array_is_held_from_the_table_s_first_age(sec_model, tmp_path):
    """``Data.mort_table_array()`` holds the table's ages alone, each row from its own first
    age, and pads nothing below it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).

    Asked directly on the table moved whole by ``2**40`` (:data:`MOVED_AGES`), it is the
    shipped table's array, every rate in its place, where an array padded from age 0 would
    ask for 16 TiB and raise an unnamed ``MemoryError``; ``Data.mort_age_first()`` is the
    shipped first ages moved; and the model point table is refused by name as it is read,
    before any frame, as the E model refuses it: the anchor table's terminal ages are no
    longer inside the moved table, its whole message held (:data:`MOVED_REFUSAL`).  The
    compiled model's array and the first point's frame are held alike
    (:func:`test_the_compiled_mortality_array_is_held_from_the_table_s_first_age`).
    """
    shipped = sec_model.Data
    model = mx.read_model(temp_inputs(tmp_path, model_path(SEC),
                                      edits={MORT: _moved_mortality}),
                          name=_name("moved_mortality"))
    try:
        data = model.Data
        np.testing.assert_array_equal(data.mort_age_first(),
                                      shipped.mort_age_first() + MOVED_AGES)
        np.testing.assert_array_equal(data.mort_table_array(), shipped.mort_table_array())
        _refused(data.model_point_table, MOVED_REFUSAL)
    finally:
        _release_all(model)
        model.close()


def _set_reference(model, ref, value):
    """Set ``ref`` on ``model``'s ``Projection``, or, named ``"Data.<name>"``, on its
    ``Data``, as the compiled refusals' child sets it."""
    if ref.startswith("Data."):
        setattr(model.Data, ref[len("Data."):], value)
    else:
        setattr(model.Projection, ref, value)


# Data's readers and checks, each a DataFrame, a Series or a path, which only the label
# accessors, the reports, the engine cells and Data's own cells read.  Every other Data
# cell is a vector, an int or a float in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "mort_table_rows", "mort_table",
           "mort_anchor_table_rows", "mort_anchor_table", "lapse_table_rows", "lapse_table",
           "pricing_table", "expense_table", "commute_factor_table", "mort_ages",
           "omega_ages", "lapse_rates", "pricing_values", "expense_values")
FUND_TIMINGS = _ANNUITY_FUND_TIMINGS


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
    rows and keys, float64 for counts of policies, amounts, rates and factors, as the
    table states it: a month held as a float64 reads the same numbers, and compiled reads
    a double through ``int()``, Python arithmetic, which neither C3 nor C5 sees.  Every
    cell is in the table, and every cell the table names is a cell.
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
    ``[table × sex]`` the two tables' two sexes, ``[table × sex, age]`` them by the longest
    row the mortality table holds, ``[table × sex, anchor]`` them by the most anchors a row
    holds, ``[step]`` the lapse steps, ``[instalments left]`` the commutation table's last
    count and one, and ``scalar`` a number, and the vector must have that shape.  The From
    column must name only columns of the model point table, or their values, on a vector by
    point, and only files ``Data`` reads; and where it names one column alone, as read or
    ``0/1``, on a vector by point, the vector must be that column, element by element.
    And the *Codes* table must list exactly the count's timings, the fund's, the kinds,
    ``ALL`` after them, and the two tables, each with the value the model's Reference of
    that name holds and the cell it is a code of, the tables' each a table's.  A table the
    docutils build renders without a fault can still say what the model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    ages = data.mort_ages()
    shapes = {"[point]": (len(table),), "[table × sex]": (4,),
              "[table × sex, age]": (4, int((ages["last"] - ages["first"]).max()) + 1),
              "[table × sex, anchor]": (4, int(data.mort_anchor_count().max())),
              "[step]": (data.lapse_step_count(),),
              "[instalments left]": (data.commute_last_year() + 1,), "scalar": ()}
    files = {data.model_point_file, data.mort_table_file, data.mort_anchor_file,
             data.lapse_table_file, data.pricing_table_file, data.expense_table_file,
             data.commute_factor_file}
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
        if shape != "[point]":
            continue
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"``(\w+)``(, 0/1)?", came)
        if alone:
            cells = pd.to_numeric(table[alone.group(1)], errors="coerce")
            if not np.array_equal(value, cells.to_numpy(dtype=dtype),
                                  equal_nan=dtype == "float64"):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
    proj_source = (model_path(SEC) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    codes_ = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = sec_model.Projection.refs
    tables = [name.upper() for name in TABLES]
    assert [c[0] for c in codes_] == [*TIMINGS, *FUND_TIMINGS, *KINDS, "ALL", *tables], (
        [c[0] for c in codes_])
    for code, value, meaning in codes_:
        cell = ("pols_if_at" if code in TIMINGS else "av_pp_at" if code in FUND_TIMINGS
                else None if code in tables else "claims")
        head = f":func:`{cell}`" if cell else "the "
        if int(value) != refs[code] or not meaning.startswith(head):
            found.append(f"*Codes*: {code} {value} {meaning!r}, the model's {code} "
                         f"{refs[code]}, a code of {cell or 'a table'}")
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
    assert {"point_id", "sex_code", "is_life_form", "issue_age", "duration_mth_init",
            "tax_rider", "apl_on", "loan_on", "policy_count", "lives_if_init",
            "annuity_amount_pp_init", "annuity_fund_pp", "annuity_amount_pp",
            "commute_value_pp"} <= set(names)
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
    size above the comment's, and the sample can hide one below it, mx2cy raising a size to
    the largest argument the sample passes, plus one (JPLIB-SEC-PLAN.md §4, *Settled by
    IncomeTerm's C step*).  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References, and holds each size to the comment's
    derivation from them: ``t`` to ``12 * (omega_age_max - issue_age_min) + 1 +
    future_horizon_mth + 2``, the longest cover, the female life form issued at 20, issued
    at the horizon, its month after, where C4's full sweep evaluates every cell of ``t``,
    and the month after that, which the roll-forward's residual reads there; the
    anniversary ``s`` to ``omega_age_max - issue_age_min + 2``; the elapsed policy month
    ``u`` to ``12 * (omega_age_max - issue_age_min) + 2``; the instalments given up ``j``
    to ``omega_age_max - annuity_start_age_min + 1``; and the ages ``x``, beside the two
    tables, to ``omega_age_max + 1``.  So ``t`` is 1,395, ``s`` 108, ``u`` 1,274, ``j`` 77
    and the ages 127, as JPLIB-SEC-PLAN.md §6.9's C list has them.  The 2-D caches of one
    outer size share one inner width, ``t``'s the timings' 7 beside the kinds' 5 and
    ``table``'s the ages' 127 beside the coefficients' 3, since gcc refuses two widths of
    one outer size and MSVC, which builds the Windows leg, accepts them (UKLIB-SEC-PLAN.md
    §6.3, *Record -- M8*); and the codes are dense from 0, ints, as the caches index them.
    A change to a bound or a size is derived again in the comment and here.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (omega_age_max - issue_age_min) + 1 + future_horizon_mth + 2",
                    "omega_age_max - issue_age_min + 2",
                    "12 * (omega_age_max - issue_age_min) + 2",
                    "omega_age_max - annuity_start_age_min + 1",
                    "2 by omega_age_max + 1"):
        assert formula in comment, formula
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names in ((*TIMINGS, *FUND_TIMINGS), (*KINDS, "ALL"),
                  tuple(name.upper() for name in TABLES)):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    years = proj["omega_age_max"] - proj["issue_age_min"]
    t = 12 * years + 1 + data["future_horizon_mth"] + 2
    s, u = years + 2, 12 * years + 2
    j = proj["omega_age_max"] - proj["annuity_start_age_min"] + 1
    width, ages = max(len(TIMINGS) + len(FUND_TIMINGS), len(KINDS) + 1), proj[
        "omega_age_max"] + 1
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     "s": s, ("s", "timing"): (s, width), "u": u, "j": j,
                     "table": len(TABLES), ("table", "x"): (len(TABLES), ages),
                     ("table", "k"): (len(TABLES), ages)}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).add(size[1])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width, s, u, j, ages) == (1395, 7, 108, 1274, 77, 127)


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need of the deepest call the contract allows:
    a cold ``lives_if``, the survival, the chain that runs deepest, in the last month of
    the longest cover, a female point issued at 20 on the life form and covered to her
    terminal age, with every module on, now or 120 months on, needs the limit the comment
    states in the export, 2,574, above a cold ``net_cf``'s on either form; and the reports
    and checks the sample runs in ascending ``t`` less, from a script's top level
    (measured at M18).  The limit is four times the first, rounded up to the thousand,
    11,000.  No build can tell a lower limit above the reports' need: a limit of 1,000
    builds the same model.  So this holds the limit, read from the sample's code, to the
    value derived from its comment's need, the need ``lives_if``'s, and holds the call
    before the import of the export.  A change to the need is measured again and written
    in the comment.
    """
    source, comment = _comment("sample_sec.py")
    need = re.search(r"a cold lives_if\b[^.]*?needs a limit of ([\d,]+) in the export",
                     comment)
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
    assert limit == -(-4 * need // 1000) * 1000 == 11_000, (limit, need)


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
# the call, its arguments, the message): a point_id that is not a whole number below
# 2**53, which the table's reader refuses as it reads the file, and Data.point_id as the
# family's compiled models hold it, here asked of the anchor cell's twin; a timing past
# the count's codes, the fund's first, inside the caches' width, and one outside it; a
# timing past the fund's, the count's last, inside it; a kind inside the width past the
# codes and one outside it; a table past the two, in each cell of a table; and a Makeham
# coefficient past A, B and c, inside the width the ages give the cache of a table, each
# refused by the cell, ValueError and its message, as Annuity_JP_S's are where S has the
# cell.
NOT_HELD = [
    ("a label with a fraction", lambda t: t.rename(index={1: 1.5}), None, (),
     f"{TABLE}: point_id must be a whole number; [1.5] is not"),
    ("a label of 2**53", lambda t: t.rename(index={1: 2 ** 53}), None, (),
     f"{TABLE}: point_id must be below 2**53 in size; [{2 ** 53}] is not"),
    ("a fund timing the count does not take", None, "pols_if_at", (0, "BEF_PREM"),
     "invalid timing"),
    ("a timing no cell takes", None, "pols_if_at", (0, 7), "invalid timing"),
    ("a count timing the fund does not take", None, "av_pp_at", (0, "AFT_DECR"),
     "invalid timing"),
    ("a kind inside the width no cell takes", None, "claims", (0, 5), "invalid kind"),
    ("a kind no cell takes", None, "claims", (0, 7), "invalid kind"),
    ("a table no cell takes", None, "omega_age", (2,), "invalid table"),
    ("a table no cell takes, by age", None, "mort_rate_at_age", (2, 60), "invalid table"),
    ("a table no cell takes, graduated", None, "mort_rate_graduated", (2, 60),
     "invalid table"),
    ("the death-cover table's law", None, "makeham_coeff", ("DEATH_COVER_2018", 0),
     "invalid table"),
    ("a coefficient inside the width", None, "makeham_coeff", ("ANNUITY_PAYOUT_2007", 3),
     "invalid coefficient"),
]


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    The table's reader refuses a label that is not a whole number, or is ``2**53`` or more
    in size, naming every such label, as it reads the file, and so every frame and the
    label's vector, which reads the table first; and ``Data.point_id``, which reads each
    label by value, refuses it by the same rule, as the family's compiled models hold it,
    when it reads a table handed to it by another route: here the edited table set as the
    reader's value on the committed model, and the label's vector asked.  And a timing, a
    kind, a table or a coefficient past the codes is refused by the cell
    (:data:`NOT_HELD`), on the twin of the anchor cell: the fund's timings in the count's
    cell and the count's in the fund's, the kind 5 and the coefficient 3, inside the
    widths, in either engine; compiled, a code past a cache raises ``IndexError``
    instead, which the compiled refusal test holds.
    """
    if edit is None:
        model = mx.read_model(model_path(SEC), name=_name("not_held"))
        try:
            p = _row(model, "twin", 1, 0)
            args = tuple(_code(p, a) if isinstance(a, str) else a for a in args)
            _refused(lambda: p.cells[cell](*args), message)
        finally:
            _release_all(model)
            model.close()
        return
    model = _read_edited(tmp_path, edit)
    try:
        _refused(model.Data.model_point_table, message)
        _refused(model.Data.point_id, message)
    finally:
        _release_all(model)
        model.close()
    model = mx.read_model(model_path(SEC), name=_name("handed"))
    try:
        model.Data.cells["model_point_table"][()] = edit(model.Data.model_point_table())
        _refused(model.Data.point_id, message)
    finally:
        _release_all(model)
        model.close()


# The zero divisors the tables and the point's columns decide, which Data refuses by name
# where Annuity_JP_S divides by 0 naming nothing (JPLIB-SEC-PLAN.md §4, *Decided at the
# review of M17*, its second item), as (case, the edits of the inputs both models read, the
# edit of the SEC table, Data's rule, the points it names, the S points asked): a
# death-cover rate of 1 at an age the fund's recursion reads, from the age at the
# anniversary on or before the valuation date, issue_age + d_0, to the start age less 1,
# where it divides by 1 - q' (rule 14); on the life form, mort_be_factor_defer times that
# rate at 1 or more, Projection.mort_rate's min(f q, 1.0) at 1, which takes every life, so
# that the share in payout divides by a survival to the switch of 0 (rule 14); and on a
# certain-form point valued at or before the switch, a payout rate above 0 that does not
# move 1, 0 < i <= 2**-53, which makes the annuity factor 0 (rule 15).  S reads its payout
# rate from the pricing table and this model the point's own, so such a case writes both.
# Each set named is the points whose frames would divide by 0 and no more: the male rate
# of 1 at 69, read by point 4's twin alone, which starts at 70; at 40, the age row 10,
# valued at 125, reads first, and point 6's issue age; at 39, which neither reads; the
# deferral rate of 1 at 69, read by point 4's life form alone; a factor of 1e300 on the two
# life-form points before the switch; 2**-53 on every certain-form row valued at or before
# the switch, rows 12 and 20 at it among them, and 1e-17 on point 1's row alone.  S, asked
# at its points, divides by 0 at exactly the twins named.  Then rows breaking two rules,
# each named by the first in Data's order (§4, *Decided at the review of M17*, its fourth
# item): a rate of 1 at 64 and a factor of 1, the fund's rule before the share's on points
# 4 and 9; the share's before the basis' finite rates, 0 or more; those before the payout
# rate that does not move 1; and that before the survival's range.  A start past the
# deferral table's terminal age, which reads its rate of 1 at 109, breaks the start's rule
# before the fund's (MALFORMED).
_FUND_DIVISOR = ("the death_cover_2018 table's rate for the sex must be below 1 at each age "
                 "the fund's recursion reads, issue_age + max(duration_mth, 0) // 12 to "
                 "annuity_start_age - 1, where it divides by 1 - q', 0 at a rate of 1")
_SHARE_DIVISOR = ("mort_be_factor_defer times the death_cover_2018 table's rate for the sex "
                  "must be below 1 at each age the deferral reads on the life form, "
                  "issue_age + max(duration_mth, 0) // 12 to annuity_start_age - 1, where a "
                  "rate of 1 takes every life and the share in payout divides by the "
                  "survival to the switch, 0")
_FACTOR_DIVISOR = ("int_rate_payout must be 0 or above 2**-53 on a certain-form point "
                   "valued at or before the switch, 12 (annuity_start_age - issue_age), "
                   "where a rate that does not move 1 makes the annuity factor "
                   "annuity_amount_pp divides by 0")
_CERTAIN_TO_SWITCH = [1, 2, 3, 5, 6, 7, 8, 10, 11, 12, 15, 16, 20, 21, 22, 23, 24, 25, 30]


def _death_rate(age, rate):
    """The mortality table with the death-cover table's male rate at ``age`` ``rate``."""
    return _written("mort_rate", rate, _death_row("M", age))


def _deferral(factor, age, rate):
    """The pricing table's ``mort_be_factor_defer`` at ``factor`` and the death-cover
    table's male rate at ``age`` at ``rate``, as edits of the inputs."""
    return {PRICING: _pricing_with({"mort_be_factor_defer": factor}),
            MORT: _death_rate(age, rate)}


def _payout_rate(rate, points=None):
    """The edit writing ``int_rate_payout`` ``rate`` into the SEC table at ``points``, or at
    every row."""
    return _set("int_rate_payout", ALL_POINTS if points is None else points, rate)


DIVISORS = [
    ("a death-cover rate of 1 at the start age less 1", {MORT: _death_rate(69, 1.0)}, None,
     _FUND_DIVISOR, [4], S_POINTS),
    ("a death-cover rate of 1 at the first age a valuation reads",
     {MORT: _death_rate(40, 1.0)}, None, _FUND_DIVISOR, [1, 6, 7, 9, 10, 22, 23, 24],
     S_POINTS),
    ("a death-cover rate of 1 a year before", {MORT: _death_rate(39, 1.0)}, None,
     _FUND_DIVISOR, [1, 7, 9, 22, 23, 24], S_POINTS),
    ("a deferral rate of 1 on the life form", _deferral(2.0, 69, 0.5), None,
     _SHARE_DIVISOR, [4], S_POINTS),
    ("a deferral factor that takes every life",
     {PRICING: _pricing_with({"mort_be_factor_defer": 1e300})}, None, _SHARE_DIVISOR,
     [4, 9], S_POINTS),
    ("a payout rate that does not move 1",
     {PRICING: _pricing_with({"int_rate_payout": 2.0 ** -53})}, _payout_rate(2.0 ** -53),
     _FACTOR_DIVISOR, _CERTAIN_TO_SWITCH, S_POINTS),
    ("a payout rate of 1e-17 on one point",
     {PRICING: _pricing_with({"int_rate_payout": 1e-17})}, _payout_rate(1e-17, [1]),
     _FACTOR_DIVISOR, [1], (1,)),
    ("a death-cover rate of 1 that takes every life", _deferral(1.0, 64, 1.0), None,
     _FUND_DIVISOR, [1, 4, 6, 7, 9, 10, 11, 21, 22, 23, 24], ()),
    ("a deferral rate of 1 and a negative deferral rate", _deferral(2.0, 69, 0.5),
     _set("int_rate_defer", [4], _BELOW), _SHARE_DIVISOR, [4], ()),
    ("a negative deferral rate and a payout rate that does not move 1", None,
     _then(_set("int_rate_defer", [1], _BELOW), _payout_rate(2.0 ** -53, [1])),
     f"int_rate_defer must be {_FINITE}", [1], ()),
    ("a payout rate that does not move 1 and a survival past 1", None,
     _then(_payout_rate(2.0 ** -53, [10]), _set("lives_if_init", [10], _ABOVE)),
     _FACTOR_DIVISOR, [10], ()),
]


@pytest.mark.parametrize("case, edits, edit, rule, points, s_points", DIVISORS,
                         ids=[c[0] for c in DIVISORS])
def test_a_zero_divisor_the_inputs_decide_is_refused_by_name(tmp_path, case, edits, edit,
                                                             rule, points, s_points):
    """``Data`` refuses each zero divisor the tables and the point's columns decide, by name,
    on the points whose frames would divide by 0 and on no other (:data:`DIVISORS`).

    ``Annuity_JP_S`` divides by 0 naming nothing on each: its fund's recursion at a
    death-cover rate of 1, its life form's share at a deferral rate of 1, and its
    基本年金額 at a certain factor of 0.  ``Data.model_point_table()`` refuses the table by
    its rule, naming each point whose frame reads the cause, the rest of the table read as
    it stands; and S, on the same inputs at the S points the case asks, raises
    ``ZeroDivisionError`` at exactly those whose twins ``Data`` names.  A row breaking two
    rules is named by the first.
    """
    table = edit(_committed()) if edit is not None else _committed()
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", table, edits), name=_name("divisor"))
    try:
        _refused(sec.Data.model_point_table,
                 f"{TABLE}: {rule}; it is not at point_id {points}")
    finally:
        _release_all(sec)
        sec.close()
    if not s_points:
        return
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits),
                      name=_name("divisor_s"))
    try:
        divided = set()
        for point in s_points:
            try:
                _point(s, point).result_cf()
            except Exception as err:            # S's raise, compared below
                assert _raised(err).startswith("ZeroDivisionError: "), _raised(err)
                divided.add(point)
            _release(s, _key(s, point))
    finally:
        _release_all(s)
        s.close()
    assert divided == set(s_points) & set(points), (sorted(divided), points)


# The edges of DIVISORS's rules, each accepted and read as Annuity_JP_S reads it, as (case,
# the edits of the inputs both models read, the edit of the SEC table, the S point whose
# twin reads the edge, what the edge holds there): the male death-cover rate of 1 at 70,
# point 4's start age, which neither its fund nor its deferral reads; the deferral rate an
# ulp below 1, 2 (0.5 - 2**-54) at 69, which leaves 2**-53 of point 4's lives through the
# year, its survival to the switch above 0 and below 2**-52; and the payout rate an ulp
# above 2**-53, which 1 + i rounds to 1 + 2**-52, and 2**-52, on every certain-form row,
# each moving 1, its factor above 0.
DIVISOR_EDGES = [
    ("a death-cover rate of 1 at the start age", {MORT: _death_rate(70, 1.0)}, None, 4,
     lambda p: p.mort_rate_pricing(p.annuity_start_age() - p.issue_age()) == 1.0),
    ("a deferral rate an ulp below 1", _deferral(2.0, 69, 0.5 - 2.0 ** -54), None, 4,
     lambda p: 0.0 < p.lives_if(p.annuitisation_t()) < 2.0 ** -52),
    *[(case, {PRICING: _pricing_with({"int_rate_payout": rate})}, _payout_rate(rate), 1,
       lambda p: 1.0 + p.int_rate_payout() > 1.0 and p.annuity_due_factor() > 0.0)
      for case, rate in (("a payout rate an ulp above 2**-53",
                          math.nextafter(2.0 ** -53, 1.0)),
                         ("a payout rate of 2**-52", 2.0 ** -52))],
]


@pytest.mark.parametrize("case, edits, edit, s_point, edge", DIVISOR_EDGES,
                         ids=[c[0] for c in DIVISOR_EDGES])
def test_a_zero_divisor_s_edge_is_accepted_and_read_as_s_reads_it(tmp_path, case, edits,
                                                                   edit, s_point, edge):
    """At the edge of each rule of :data:`DIVISORS`, ``Data`` accepts the table, and the
    twin of the S point that reads the edge agrees with ``Annuity_JP_S``, which runs there:
    its frames and every cell S caches, to 1e-9 relative with no floor
    (:data:`DIVISOR_EDGES`).  The compiled model is held to modelx there
    (:func:`test_the_compiled_model_computes_what_modelx_computes_at_the_domains_edges`).
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits),
                      name=_name("divisor_edge_s"))
    table = edit(_committed()) if edit is not None else _committed()
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", table, edits),
                        name=_name("divisor_edge"))
    try:
        sec.Data.model_point_table()
        p = _row(sec, "twin", s_point, 0)
        assert edge(p)
        found = _compare(_point(s, s_point), p, 0, SPLICE_EXEMPT)
        assert not found, found[:10]
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# Where an input Data accepts meets a raise of Python's arithmetic that only the projection
# computes, as (case, the edits of the inputs both models read, the edit of both tables,
# the S point and the call that meets it, what Python raises there, whole): a survival
# that falls below the least float, every rate below 1, the male death-cover rates from 18
# to 108 at 0.5 and the deferral factor at 2 - 2**-51, so that a year of the deferral
# leaves 2**-52 of the lives and 35 years of point 9's leave 0, which its life form's share
# in payout divides by, where point 4's 20 years leave 2**-1040; an annuity_round_to of
# 5e-324, the smallest float, past which the quotient is an infinity; and a premium of
# 1.7e308, whose fund is an infinity and its 基本年金額's quotient NaN.  S raises each in
# its arithmetic, a division by 0 or int() of a quotient that is not finite; a compiled
# division or cast says otherwise or nothing, so each cell checks first and raises Python's
# words, and the compiled refusal test holds the compiled model to them.  The zero divisors
# the tables and the point's columns decide Data refuses by name (DIVISORS).
RAISED_IN_PYTHON = [
    ("a survival that falls below the least float",
     {PRICING: _pricing_with({"mort_be_factor_defer": 2.0 - 2.0 ** -51}),
      MORT: _written("mort_rate", 0.5, lambda t: (t["table"] == "death_cover_2018")
                     & (t["sex"] == "M") & (t["age"] < 109))}, None,
     9, "pols_if_frac", (421,), "ZeroDivisionError: float division by zero"),
    ("the smallest step",
     {PRICING: _written("value", 5e-324, _key_is("item", "annuity_round_to"))}, None, 1,
     "annuity_amount_pp", (), "OverflowError: cannot convert float infinity to integer"),
    ("a premium near the largest float", None, _set("premium_pp", [1], 1.7e308), 1,
     "annuity_amount_pp", (), "ValueError: cannot convert float NaN to integer"),
]


@pytest.mark.parametrize("case, edits, edit, s_point, cell, args, line", RAISED_IN_PYTHON,
                         ids=[c[0] for c in RAISED_IN_PYTHON])
def test_what_python_s_arithmetic_raises_is_raised_in_python_s_words(
        tmp_path, case, edits, edit, s_point, cell, args, line):
    """Each raise of Python's arithmetic an accepted input meets is raised in Python's
    words, by the cell that meets it and by its report, as ``Annuity_JP_S`` raises it
    (:data:`RAISED_IN_PYTHON`).

    A division by 0 raises ``ZeroDivisionError`` in Python and divides to an infinity or a
    NaN in C, and ``int()`` of a quotient that is not finite raises ``ValueError`` or
    ``OverflowError`` in Python and casts to a garbage integer in C, so each cell that
    divides by what only the projection can make 0, or rounds what it can make not finite,
    checks first and raises Python's own words: the life form's share, whose survival to
    the switch falls below the least float with every rate below 1, and the 基本年金額,
    which takes the whole part of its quotient in floats, so that a quotient past ``2**63``
    is held.  On the twin of the S point, read with its S row, the cell and the report
    raise the line, whole; and S's report raises the error's type, in whatever words the
    Python running gives it.  ``Data`` refuses by name the zero divisors the inputs decide
    (:func:`test_a_zero_divisor_the_inputs_decide_is_refused_by_name`).
    """
    s_table = edit(_s_table()) if edit is not None else None
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=s_table,
                                  edits=edits), name=_name("raised_s"))
    table = edit(_committed()) if edit is not None else _committed()
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", table, edits), name=_name("raised"))
    try:
        p = _row(sec, "twin", s_point, 0)
        for call in (lambda: p.cells[cell](*args), p.result_cf):
            with pytest.raises(Exception) as excinfo:
                call()
            assert _raised(excinfo.value) == line, str(excinfo.value)
        with pytest.raises(Exception) as excinfo:
            _point(s, s_point).result_cf()
        assert _raised(excinfo.value).startswith(line.split(":")[0] + ": "), (
            str(excinfo.value))
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# The 基本年金額 at a quotient below 0 and at one past 2**63, as (case, the edits of the
# inputs both models read, the edit of both tables, the S point): an expense_loading of 1,
# which Data accepts, takes the fund to 0, and the dividend declared on the loan point,
# its accumulation below 0 under the loan, leaves the quotient between -5 and -4; and a
# premium of 1e25 takes it past 2**63.
ROUNDED = [
    ("a quotient below 0",
     {PRICING: _written("value", 1.0, _key_is("item", "expense_loading"))}, None, 8),
    ("a quotient past 2**63", None, _set("premium_pp", [1], 1e25), 1),
]


@pytest.mark.parametrize("case, edits, edit, s_point", ROUNDED,
                         ids=[c[0] for c in ROUNDED])
def test_the_basic_annuity_takes_s_whole_part_of_its_quotient(tmp_path, case, edits, edit,
                                                               s_point):
    """The 基本年金額 is ``Annuity_JP_S``'s ``float(int(q)) * annuity_round_to``, toward 0,
    in floats, at a quotient below 0 and at one past ``2**63`` (:data:`ROUNDED`).

    S rounds by ``int()``, toward 0, and the model takes the quotient's whole part in
    floats, its size less its fraction, its sign kept, which is the double's floor at a
    quotient of 0 or more and S's truncation below 0: an ``expense_loading`` of 1 takes a
    quotient below 0, where the floor would round away from 0, and the 基本年金額 must be
    S's, by ``float.hex``, and not the floor's; and past ``2**63``, where a cast to a C
    integer would overflow, the double is whole and must be S's too.
    """
    s_table = edit(_s_table()) if edit is not None else None
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=s_table,
                                  edits=edits), name=_name("rounded_s"))
    table = edit(_committed()) if edit is not None else _committed()
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", table, edits), name=_name("rounded"))
    try:
        p, sp = _row(sec, "twin", s_point, 0), _point(s, s_point)
        step = p.pricing_basis("annuity_round_to")
        factor = (p.annuity_due_life_factor() if p.is_life_form()
                  else p.annuity_due_factor())
        q = (p.annuity_fund_pp() * (1.0 - p.annuitisation_charge())
             + p.div_acc_pp(p.annuitisation_y())) / factor / step
        got, want = p.annuity_amount_pp(), sp.annuity_amount_pp()
        assert got.hex() == float(want).hex() == (float(int(q)) * step).hex(), (got, want)
        if q < 0.0:
            assert -5.0 < q < -4.0 and math.floor(q) * step != got
        else:
            assert q > 2.0 ** 63
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# ---------------------------------------------------------------------------
# C4's also
#
# The spec's c4_also, _annuity_c4_also, which C4 passes on every compiled comparison, asks
# what the full sweep leaves unasked.  TestTheSplice holds it to what each row takes in
# modelx (test_the_c4_comparisons_ask_every_code_on_every_row), with these.


# The rows C4's also is run on by default, as (row_kind, S point, source_mth), a row of
# each kind: the twin of the point whose every policy commutes, which pays the commutation
# kind; the life form at its terminal age, in force; and the point issued 13 months on,
# with months before issue.  Every other row runs on the full grid (J6).
ALSO_CORE = (("twin", 5, 0), ("derived", 4, 864), ("future", 8, -13))

# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _annuity_c4_also, the spec's
# c4_also, asks in every month of every row, the count's and the claims', and at every
# anniversary from d_0 to the end of cover, the fund's.  What each takes is derived in
# modelx, row by row, and this must name exactly that
# (test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = {**_ANNUITY_CODED, "av_pp_at": _ANNUITY_FUND_TIMINGS}


def _coded_cells(proj):
    """``{cell: its parameters}`` for every cell of ``proj`` that takes a code: each of a
    month or an anniversary and a timing or a kind, read from the space, so that such a
    cell added later, under whatever name, is held with the others."""
    return {name: tuple(cells.parameters) for name, cells in proj.cells.items()
            if len(cells.parameters) == 2 and cells.parameters[0] in ("t", "s")
            and cells.parameters[1] in ("timing", "kind")}


def _inner_width():
    """The one inner width ``spec_sec.py`` gives the caches of a month or an anniversary
    and a code."""
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    (width,) = {size[1] for key, size in sizes.items()
                if isinstance(size, tuple) and key[1] in ("timing", "kind")}
    return width


def _keys_asked(proj, parameter):
    """Where the also asks a cell of a code whose first parameter is ``parameter``: every
    month of the frame and the month after it, ``t``, or every anniversary from ``d_0`` to
    the end of cover, ``s``."""
    if parameter == "t":
        return range(proj.proj_len() + 1)
    return range(proj.duration_init(), proj.proj_years() + 1)


def _codes_taken(proj, width):
    """``({cell: codes}, lines)``: the codes each cell of :func:`_coded_cells` takes on
    point ``proj``, in modelx, and a line for each other raise.

    Each such cell is asked every code of the caches' inner width, ``width``, at the
    point's first month on the books or its first anniversary the also asks, and the codes
    it takes are those it does not refuse by its parameter's name, ``invalid timing`` or
    ``invalid kind``.  A refused call caches nothing.
    """
    taken, lines = {}, []
    for cell, parameters in sorted(_coded_cells(proj).items()):
        key = _keys_asked(proj, parameters[0])[0]
        taken[cell] = set()
        for code in range(width):
            try:
                proj.cells[cell](key, code)
            except Exception as err:            # a code the cell does not take
                if _raised(err) != f"ValueError: invalid {parameters[-1]}":
                    lines.append(f"{cell}{(key, code)} raised {_raised(err)}")
                continue
            taken[cell].add(code)
    return taken, lines


class _Asked:
    """A stand-in for a point, which records what :func:`_annuity_c4_also` asks of each cell
    of a code, the arguments of each call, over the point's frame and its anniversaries;
    its References, its frame and its anniversaries are the point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.first, self.years = proj.duration_init(), proj.proj_years()
        self.cells = {name: self._cell(name) for name in _coded_cells(proj)}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months

    def duration_init(self):
        return self.first

    def proj_years(self):
        return self.years


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (JPLIB-SEC-PLAN.md J2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M17 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of
    the column's own magnitude (``jp_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    Annuity_JP_SEC --check`` runs the same comparison from the command line.
    """
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# Annuity_JP_SEC's fingerprint, frozen from the model as M17 commits it and committed
# alone, before its C step changes anything.  Each point is keyed by its point_id; each
# column holds (its sum over the frame, its largest absolute value, (its values at the
# months)).  The block is written by tools/gen_sec_fingerprint.py, and is never edited by
# hand: a refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Annuity_JP_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 540, "months": (0, 134, 269, 404, 539),
        "result_cf": {
            "pols_if": (263.68553736351083, 1.0, (
                1.0, 0.613489750428586, 0.4267986276474598, 0.3097402746591153,
                0.30552641469223607)),
            "premiums": (3176375.0143499346, 180000.0, (
                180000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1949564.0521511585, 194956.40521511584, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (147569.610881323, 1098.28703280764, (
                0.7226914730018574, 112.69292542963498, 408.2479577341491,
                1011.5859864473244, 0.0)),
            "claims_lapse": (1282567.8752743, 4521.909269210382, (
                0.0, 3130.8989217980384, 4380.883912671274, 1399.4138669383242, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (126080.46495389806, 30333.333333333332, (
                30333.333333333332, 228.15036518559273, 177.08100691757372,
                143.37774948076483, 78.89290714080084)),
            "claim_expenses": (188.97419166077503, 1.0169324377848517, (
                0.2408971576672858, 0.27825413686329625, 0.504009824363147,
                0.93665369115493, 0.0)),
            "commissions": (131927.50028699872, 72000.0, (
                72000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-461523.4633894048, 195035.29812225665, (
                77665.703078036, -3472.0204665501296, -4966.7168871473605,
                -2555.3142565575686, -78.89290714080084)),
        },
        "result_pols": {
            "pols_if": (263.68553736351083, 1.0, (
                1.0, 0.613489750428586, 0.4267986276474598, 0.3097402746591153,
                0.30552641469223607)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (511.8369245115983, 1.0, (
                1.0, 0.9919432496237511, 0.9721214337447582, 0.9221760067538907,
                0.7799542956268215)),
            "pols_death": (0.03779483833215501, 0.00020338648755697034, (
                4.817943153345716e-05, 5.565082737265925e-05, 0.00010080196487262941,
                0.000187330738230986, 0.0)),
            "pols_lapse": (0.6566787469756088, 0.00514276504438834, (
                0.00514276504438834, 0.0015550852638742125, 0.0010816997315237712,
                0.0002591507160996897, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.30552641469223607, 0.30552641469223607, (
                0.0, 0.0, 0.0, 0.0, 0.30552641469223607)),
            "mort_rate": (2.986492080226202, 0.02229973593971959, (
                0.0005780000000000001, 0.001088, 0.0028305, 0.0072335,
                0.02229973593971959)),
            "mort_rate_mth": (0.25027159448785063, 0.0018775796701168135, (
                4.817943153345716e-05, 9.07119105637566e-05, 0.00023618155809979058,
                0.0006047994192461825, 0.0018775796701168135)),
            "lapse_rate": (12.899999999999999, 0.06, (
                0.06, 0.03, 0.03, 0.01, 0.0)),
            "lapse_rate_mth": (1.0927203447758962, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.0008371773591205889, 0.0)),
            "av_at_m": (1415347331.7686076, 6261482.0756743075, (
                0.0, 1997526.3830906993, 4250316.735833576, 6168905.902760353, 0.0)),
            "db_at_m": (1941300000.0, 5400000.0, (
                0.0, 2010000.0, 4035000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1280140166.769016, 5400000.0, (
                0.0, 1997526.3830906993, 4035000.0, 5400000.0, 0.0)),
        },
    },
    2: {"rows": 540, "months": (0, 134, 269, 404, 539),
        "result_cf": {
            "pols_if": (275.64147544307036, 1.0, (
                1.0, 0.6132601464966658, 0.426515917588208, 0.3695231499233623,
                0.3695231499233623)),
            "premiums": (3794959.0176495146, 240000.0, (
                240000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (2581303.9637896474, 172086.93091930985, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (107917.41716153239, 721.7911171178201, (
                0.8360255146855344, 157.24534955907967, 496.5410538154588, 0.0, 0.0)),
            "claims_lapse": (1348294.8915467735, 5968.868646382022, (
                0.0, 4172.918778059501, 5837.429606860668, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (124841.54097231635, 30333.333333333332, (
                30333.333333333332, 228.06497790588833, 176.96370901941978,
                85.52552243224366, 95.41811820966875)),
            "claim_expenses": (130.88875702076712, 0.6014925975981834, (
                0.2090063786713836, 0.29119509177607344, 0.4597602350143137, 0.0, 0.0)),
            "commissions": (167099.18035299028, 96000.0, (
                96000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-534628.8649307676, 220522.45548330137, (
                113665.6216347733, -4558.520300616246, -6511.394129930561,
                -85.52552243224366, -95.41811820966875)),
        },
        "result_pols": {
            "pols_if": (275.64147544307036, 1.0, (
                1.0, 0.6132601464966658, 0.426515917588208, 0.3695231499233623,
                0.3695231499233623)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (510.40562051983215, 1.0, (
                1.0, 0.9915720061429979, 0.9714775035858234, 0.9184812354786981,
                0.7635065745219423)),
            "pols_death": (0.026177751404153425, 0.00012029851951963668, (
                4.180127573427672e-05, 5.823901835521469e-05, 9.195204700286273e-05, 0.0,
                0.0)),
            "pols_lapse": (0.6042990986724841, 0.005142797847325458, (
                0.005142797847325458, 0.0015544966455549043, 0.0010810054827519757, 0.0,
                0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.3695231499233623, 0.3695231499233623, (
                0.0, 0.0, 0.0, 0.0, 0.3695231499233623)),
            "mort_rate": (3.240430339397564, 0.024251109499742293, (
                0.0005015, 0.001139, 0.002584, 0.00974187197258352, 0.024251109499742293)),
            "mort_rate_mth": (0.27172492629606193, 0.0020437428739908947, (
                4.180127573427672e-05, 9.496625320903895e-05, 0.00021558878159300132,
                0.0008154701947959975, 0.0020437428739908947)),
            "lapse_rate": (11.1, 0.06, (
                0.06, 0.03, 0.03, 0.0, 0.0)),
            "lapse_rate_mth": (0.9406174279456949, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688, 0.0,
                0.0)),
            "av_at_m": (1355644897.1587334, 6747105.257235296, (
                0.0, 2663347.326800043, 5666981.341158896, 0.0, 0.0)),
            "db_at_m": (2337000000.0, 6000000.0, (
                0.0, 2680000.0, 5380000.0, 6000000.0, 6000000.0)),
            "cv_at_m": (1239452298.1407857, 6000000.0, (
                0.0, 2663347.326800043, 5380000.0, 0.0, 0.0)),
        },
    },
    3: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (194.44929215372298, 1.0, (
                1.0, 0.7404170011365114, 0.5761694433475496, 0.5423494189718729,
                0.5423494189718729)),
            "premiums": (3957156.523993224, 360000.0, (
                360000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (3023598.010768192, 302359.8010768192, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (91179.91574204674, 1243.9706239807977, (
                3.763846112697644, 363.8890386213501, 925.5948733993253, 0.0, 0.0)),
            "claims_lapse": (780109.5132681727, 7583.6280458046895, (
                0.0, 5143.292081788992, 6570.432541118893, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (89092.01643463118, 30333.333333333332, (
                30333.333333333332, 261.9891888513235, 216.4140501204076, 108.1216480738892,
                114.7733081466232)),
            "claim_expenses": (151.58466210454452, 1.1572177556053216, (
                0.6273076854496074, 0.8086423080474446, 1.0284387482214725, 0.0, 0.0)),
            "commissions": (215943.13047986449, 144000.0, (
                144000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-242917.64736178843, 330575.53463302844, (
                185662.27551286854, -5769.978951569713, -7713.469903386847,
                -108.1216480738892, -114.7733081466232)),
        },
        "result_pols": {
            "pols_if": (194.44929215372298, 1.0, (
                1.0, 0.7404170011365114, 0.5761694433475496, 0.5423494189718729,
                0.5423494189718729)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (286.5580930379314, 1.0, (
                1.0, 0.9880129732225917, 0.9677542098440629, 0.9285396608586052,
                0.8617216895547648)),
            "pols_death": (0.030316932420908903, 0.0002314435511210643, (
                0.00012546153708992147, 0.00016172846160948892, 0.0002056877496442945, 0.0,
                0.0)),
            "pols_lapse": (0.4273336486072177, 0.005142367581527792, (
                0.005142367581527792, 0.002513946286783191, 0.0014600961202486428, 0.0,
                0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.5423494189718729, 0.5423494189718729, (
                0.0, 0.0, 0.0, 0.0, 0.5423494189718729)),
            "mort_rate": (1.7928083059645696, 0.014693626074320492, (
                0.0015045, 0.0026179999999999997, 0.0042755, 0.008982778425324882,
                0.014693626074320492)),
            "mort_rate_mth": (0.15000165228413298, 0.001232793373009966, (
                0.00012546153708992147, 0.00021842888718281994, 0.0003569917704230319,
                0.0007516645940824906, 0.001232793373009966)),
            "lapse_rate": (6.659999999999999, 0.06, (
                0.06, 0.04, 0.03, 0.0, 0.0)),
            "lapse_rate_mth": (0.5658064976814638, 0.005143012831822946, (
                0.005143012831822946, 0.003396053198917559, 0.002535048613836688, 0.0,
                0.0)),
            "av_at_m": (512977055.5715116, 5471269.209961324, (
                0.0, 2150848.554082229, 4469468.815638488, 0.0, 0.0)),
            "db_at_m": (1131300000.0, 5400000.0, (
                0.0, 2220000.0, 4470000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (456891756.1131403, 5370000.0, (
                0.0, 2012848.5540822288, 4469468.815638488, 0.0, 0.0)),
        },
    },
    4: {"rows": 865, "months": (0, 216, 432, 648, 864),
        "result_cf": {
            "pols_if": (282.741252995427, 1.0, (
                1.0, 0.5363141340019086, 0.3067077046831295, 0.022135936555176587,
                4.328143592322974e-08)),
            "premiums": (4818968.259563032, 600000.0, (
                600000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (3496190.597548982, 177559.20036653336, (
                0.0, 0.0, 104986.04731303523, 7577.131082836946, 0.01481523551652154)),
            "claims_death": (3486138.50259265, 670306.5796255758, (
                10.104974592994864, 2989.7630208404753, 9648.219472260022,
                3315.9343996374614, 0.25968861553937844)),
            "claims_lapse": (1093662.7352695137, 12481.016077518589, (
                0.0, 2691.437340266397, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (116307.93877643418, 30333.333333333332, (
                30333.333333333332, 213.8369325204876, 73.13796825794118, 6.313945592812565,
                1.4766899617524923e-05)),
            "claim_expenses": (2968.718176569365, 558.5888163546465, (
                1.0104974592994864, 2.4914691840337295, 8.040182893550018,
                2.763278666364551, 0.0002164071796161487)),
            "commissions": (324379.36519126064, 240000.0, (
                240000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3700679.5979923788, 670980.5416239391, (
                329655.55119461427, -5897.528762811394, -114715.44493644674,
                -10902.142706733584, -0.27473502513513365)),
        },
        "result_pols": {
            "pols_if": (282.741252995427, 1.0, (
                1.0, 0.5363141340019086, 0.3067077046831295, 0.022135936555176587,
                4.328143592322974e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (425.1006836733224, 1.0, (
                1.0, 0.906951835278914, 0.5239073276084562, 0.037811829268242066,
                7.393182852391251e-08)),
            "pols_death": (0.593743635313873, 0.1117177632709293, (
                0.00020209949185989728, 0.0004982938368067459, 0.0016080365787100037,
                0.0005526557332729103, 4.328143592322974e-08)),
            "pols_lapse": (0.40625636468612697, 0.0051419734315430055, (
                0.0051419734315430055, 0.0004485728900443995, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (143.7137862750657, 1.0, (
                0.0024225, 0.0110925, 0.06113188076096938, 0.2616968517625908, 1.0)),
            "mort_rate_mth": (16.925661744965776, 1.0, (
                0.00020209949185989728, 0.000929108157356473, 0.005242895936935499,
                0.02496644909942458, 1.0)),
            "lapse_rate": (6.3, 0.06, (
                0.06, 0.01, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.5345393190023264, 0.005143012831822946, (
                0.005143012831822946, 0.0008371773591205889, 0.0, 0.0, 0.0)),
            "av_at_m": (1137567103.610022, 6575921.88746421, (
                0.0, 6431837.800329161, 0.0, 0.0, 0.0)),
            "db_at_m": (4827000000.0, 6000000.0, (
                0.0, 6000000.0, 6000000.0, 6000000.0, 6000000.0)),
            "cv_at_m": (1033514570.5573378, 6000000.0, (
                0.0, 6000000.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (95.1999578278709, 1.0, (
                1.0, 0.7786581841083964, 0.6477965550496699, 0.0, 0.0)),
            "premiums": (4021160.59797611, 500000.0, (
                500000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (60291.043839100035, 1050.3570813904246, (
                7.9771444398089395, 472.2043467248384, 1050.3570813904246, 0.0, 0.0)),
            "claims_lapse": (533005.4444457034, 9683.382506228027, (
                0.0, 5703.922678175262, 0.0, 0.0, 0.0)),
            "claims_commutation": (3232269.3391262335, 3232269.3391262335, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (62971.85824105299, 30333.333333333332, (
                30333.333333333332, 270.0916096008385, 236.16185065116258, 0.0, 0.0)),
            "claim_expenses": (117.02315883767373, 1.0541111599933781, (
                0.9572573327770728, 0.9444086934496767, 1.0503570813904246, 0.0, 0.0)),
            "commissions": (270423.2119595222, 200000.0, (
                200000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-137917.32279433915, 3232388.56218589, (
                269657.73226489406, -6447.1630431943895, -1287.5692891229776, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (95.1999578278709, 1.0, (
                1.0, 0.7786581841083964, 0.6477965550496699, 0.0, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (229.30200511192018, 1.0, (
                1.0, 0.9873523378420108, 0.9704125521072804, 0.9278273088584026,
                0.8667194227640403)),
            "pols_death": (0.023404631767534746, 0.00021082223199867564, (
                0.00019145146655541456, 0.00018888173868993535, 0.0002100714162780849, 0.0,
                0.0)),
            "pols_lapse": (0.32900888459907307, 0.005142028194473781, (
                0.005142028194473781, 0.002643723164571762, 0.0, 0.0, 0.0)),
            "pols_commute": (0.6475864836333919, 0.6475864836333919, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (1.7238083103777948, 0.01596600036776866, (
                0.002295, 0.002907, 0.0038845, 0.01056936249033236, 0.01596600036776866)),
            "mort_rate_mth": (0.1443201086567112, 0.0013403367831255064, (
                0.00019145146655541456, 0.00024257336857791412, 0.00032428609667733976,
                0.0008850759990881585, 0.0013403367831255064)),
            "lapse_rate": (4.739999999999999, 0.06, (
                0.06, 0.04, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.4033715258302921, 0.005143012831822946, (
                0.005143012831822946, 0.003396053198917559, 0.0, 0.0, 0.0)),
            "av_at_m": (321016282.7101094, 4937162.087592528, (
                0.0, 2366615.368556917, 4894153.882013632, 0.0, 0.0)),
            "db_at_m": (897500000.0, 5000000.0, (
                0.0, 2458333.333333333, 4958333.333333333, 5000000.0, 5000000.0)),
            "cv_at_m": (261803180.96067178, 4889987.215346965, (
                0.0, 2112448.7018902507, 4889987.215346965, 0.0, 0.0)),
        },
    },
    6: {"rows": 420, "months": (0, 104, 209, 314, 419),
        "result_cf": {
            "pols_if": (235.46017188152643, 1.0, (
                1.0, 0.6684416358369105, 0.49184354760156745, 0.41718624780507324,
                0.41718624780507324)),
            "premiums": (4063299.752450166, 300000.0, (
                300000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (2863566.4049340226, 286356.64049340226, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (134685.9169178512, 1166.4136859367525, (
                1.4633811837477806, 205.51340268192956, 645.271563198149, 0.0, 0.0)),
            "claims_lapse": (889407.785845375, 4793.6421197521195, (
                0.0, 4170.54348160169, 4580.528045844798, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (109724.92981958702, 30333.333333333332, (
                30333.333333333332, 241.27550256233394, 194.16416432224057,
                90.06052033117973, 97.52263835297201)),
            "claim_expenses": (224.20086335460044, 1.388587721353277, (
                0.418108909642223, 0.5592201433521893, 0.8779204941471416, 0.0, 0.0)),
            "commissions": (195265.99504900334, 120000.0, (
                120000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-129575.48097902816, 286454.16313175525, (
                149664.78517657332, -4617.891606989305, -5420.841693859335,
                -90.06052033117973, -97.52263835297201)),
        },
        "result_pols": {
            "pols_if": (235.46017188152643, 1.0, (
                1.0, 0.6684416358369105, 0.49184354760156745, 0.41718624780507324,
                0.41718624780507324)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (394.9278549451438, 1.0, (
                1.0, 0.9878060361611631, 0.9620179026693275, 0.9075459680209524,
                0.7853580815369336)),
            "pols_death": (0.04484017267092009, 0.00027771754427065537, (
                8.36217819284446e-05, 0.00011184402867043786, 0.00017558409882942832, 0.0,
                0.0)),
            "pols_lapse": (0.5379735795240062, 0.005142582763925469, (
                0.005142582763925469, 0.00226968352740228, 0.0012464021893455232, 0.0,
                0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.41718624780507324, 0.41718624780507324, (
                0.0, 0.0, 0.0, 0.0, 0.41718624780507324)),
            "mort_rate": (2.9036680802262023, 0.02229973593971959, (
                0.001003, 0.002006, 0.0042755, 0.01147135312431306, 0.02229973593971959)),
            "mort_rate_mth": (0.24336735238221863, 0.0018775796701168135, (
                8.36217819284446e-05, 0.00016732055975299254, 0.0003569917704230319,
                0.000961009321485462, 0.0018775796701168135)),
            "lapse_rate": (9.3, 0.06, (
                0.06, 0.04, 0.03, 0.0, 0.0)),
            "lapse_rate_mth": (0.7885145111154936, 0.005143012831822946, (
                0.005143012831822946, 0.003396053198917559, 0.002535048613836688, 0.0,
                0.0)),
            "av_at_m": (1160069101.3442042, 6735670.2177589685, (
                0.0, 2558379.3382513216, 5411194.043355871, 0.0, 0.0)),
            "db_at_m": (1257900000.0, 4200000.0, (
                0.0, 1820000.0, 3657500.0, 4200000.0, 4200000.0)),
            "cv_at_m": (750477691.1484636, 4200000.0, (
                0.0, 1820000.0, 3657500.0, 0.0, 0.0)),
        },
    },
    7: {"rows": 540, "months": (0, 134, 269, 404, 539),
        "result_cf": {
            "pols_if": (87.66333140671293, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (349102.20239999995, 180000.0, (
                180000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1404.368054568387, 23.213662264006654, (
                0.7226914730018574, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (5199.41869425559, 755.1654023108698, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (60263.64425311233, 30333.333333333332, (
                30333.333333333332, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (23.52427588343816, 0.31162178615602315, (
                0.2408971576672858, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (75382.044048, 72000.0, (
                72000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (206829.20307418023, 165299.39707277922, (
                77665.703078036, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (87.66333140671293, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (511.8369245115983, 1.0, (
                1.0, 0.9919432496237511, 0.9721214337447582, 0.9221760067538907,
                0.7799542956268215)),
            "pols_death": (0.004704855176687632, 6.232435723120463e-05, (
                4.817943153345716e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.995295144823312, 0.8883557270065439, (
                0.00514276504438834, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (2.986492080226202, 0.02229973593971959, (
                0.0005780000000000001, 0.001088, 0.0028305, 0.0072335,
                0.02229973593971959)),
            "mort_rate_mth": (0.25027159448785063, 0.0018775796701168135, (
                4.817943153345716e-05, 9.07119105637566e-05, 0.00023618155809979058,
                0.0006047994192461825, 0.0018775796701168135)),
            "lapse_rate": (253.79999999999998, 1.0, (
                0.06, 1.0, 1.0, 0.01, 0.0)),
            "lapse_rate_mth": (252.1530844925504, 1.0, (
                0.005143012831822946, 1.0, 1.0, 0.0008371773591205889, 0.0)),
            "av_at_m": (1415347331.7686076, 6261482.0756743075, (
                0.0, 1997526.3830906993, 4250316.735833576, 6168905.902760353, 0.0)),
            "db_at_m": (1941300000.0, 5400000.0, (
                0.0, 2010000.0, 4035000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1280140166.769016, 5400000.0, (
                0.0, 1997526.3830906993, 4035000.0, 5400000.0, 0.0)),
        },
    },
    8: {"rows": 540, "months": (0, 134, 269, 404, 539),
        "result_cf": {
            "pols_if": (250.2712553990304, 1.0, (
                1.0, 0.5853711355422383, 0.3957324170537582, 0.2857659713308772,
                0.28326156763959615)),
            "premiums": (3040262.127128008, 180000.0, (
                180000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1129647.1317467096, 112964.71317467095, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (53711.02768466817, 266.6117824553082, (
                0.39318167872004484, 78.95524015886991, 135.2977500461484,
                257.79407783492337, 0.0)),
            "claims_lapse": (1050446.5850062263, 4339.435454759567, (
                0.0, 3290.9708751686026, 2389.4269738257963, 776.4361977788969, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (121091.93935651294, 30333.333333333332, (
                30333.333333333332, 217.69334899200263, 164.19147190812623,
                132.2801237026674, 73.14368734650759)),
            "claim_expenses": (110.56357428370882, 0.4610800058253733, (
                0.13106055957334828, 0.19495121026881462, 0.31281802549434945,
                0.43694400901851294, 0.0)),
            "commissions": (129205.24254256015, 72000.0, (
                72000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (775783.5362469745, 775783.5362469745, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-219733.89902992756, 702225.7052729693, (
                77666.14242442837, -3587.8144155297437, -2689.229013805565,
                -1166.9473433255064, -73.14368734650759)),
        },
        "result_pols": {
            "pols_if": (250.2712553990304, 1.0, (
                1.0, 0.5853711355422383, 0.3957324170537582, 0.2857659713308772,
                0.28326156763959615)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (521.066927080014, 1.0, (
                1.0, 0.994254805529484, 0.9804381216201082, 0.950951956323645,
                0.8452787215375336)),
            "pols_death": (0.022112714856741766, 9.221600116507466e-05, (
                2.6212111914669656e-05, 3.899024205376292e-05, 6.256360509886989e-05,
                8.738880180370259e-05, 0.0)),
            "pols_lapse": (0.6946257175036613, 0.0056735978330478476, (
                0.0056735978330478476, 0.0016345355360767257, 0.0011049050376080551,
                0.00026320165913341453, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.28326156763959615, 0.28326156763959615, (
                0.0, 0.0, 0.0, 0.0, 0.28326156763959615)),
            "mort_rate": (2.0241983103777947, 0.01596600036776866, (
                0.0003145, 0.0007989999999999999, 0.0018955, 0.0036634999999999997,
                0.01596600036776866)),
            "mort_rate_mth": (0.1693676275598861, 0.0013403367831255064, (
                2.6212111914669656e-05, 6.660772915911828e-05, 0.0001580957293432217,
                0.00030580548620506853, 0.0013403367831255064)),
            "lapse_rate": (14.190000000000001, 0.066, (
                0.066, 0.033, 0.033, 0.011000000000000001, 0.0)),
            "lapse_rate_mth": (1.203995369672222, 0.0056737465539274945, (
                0.0056737465539274945, 0.0027924923467828044, 0.0027924923467828044,
                0.0009213209362890495, 0.0)),
            "av_at_m": (1414198919.0040202, 6240245.440809665, (
                0.0, 1997594.9498233749, 4249549.361886773, 6153178.609950294, 0.0)),
            "db_at_m": (1941300000.0, 5400000.0, (
                0.0, 2010000.0, 4035000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1280145579.8159065, 5400000.0, (
                0.0, 1997594.9498233749, 4035000.0, 5400000.0, 0.0)),
        },
    },
    9: {"rows": 1105, "months": (0, 276, 552, 828, 1104),
        "result_cf": {
            "pols_if": (310.4091808212033, 1.0, (
                1.0, 0.41858960074801205, 0.25428454012431534, 0.03959687181796643,
                2.3933313710274128e-08)),
            "premiums": (3176375.0143499346, 180000.0, (
                180000.0, 75346.12813464217, 0.0, 0.0, 0.0)),
            "claims_annuity": (1988994.0655641346, 85944.580452926, (
                0.0, 0.0, 71530.24113696991, 11138.600042393957, 0.006732441146700113)),
            "claims_death": (1797412.250219398, 242578.4035905884, (
                0.7226914730018574, 445.36481502964625, 3055.247226536273,
                3454.9679523828427, 0.12923989403548028)),
            "claims_lapse": (1282567.8752743, 4521.909269210382, (
                0.0, 4407.928400120928, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (139473.56234515327, 30333.333333333332, (
                30333.333333333332, 175.4117886418784, 66.98104217558969,
                13.112467304842012, 9.96363870537631e-06)),
            "claim_expenses": (1716.6062651219554, 224.60963295424853, (
                0.2408971576672858, 0.5359384055711748, 2.8289326171632156,
                3.1990444003544836, 0.00011966656855137065)),
            "commissions": (131927.5002869987, 72000.0, (
                72000.0, 1506.9225626928435, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2165716.8456051718, 242881.90613068343, (
                77665.703078036, 68809.96462975131, -74655.29833829893, -14609.879506481997,
                -0.1361019653894371)),
        },
        "result_pols": {
            "pols_if": (310.4091808212033, 1.0, (
                1.0, 0.41858960074801205, 0.25428454012431534, 0.03959687181796643,
                2.3933313710274128e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (651.4119692604127, 1.0, (
                1.0, 0.9705153919713088, 0.7596106262329528, 0.1182856204463186,
                7.149470984906577e-08)),
            "pols_death": (0.3433212530243911, 0.0449219265908497, (
                4.817943153345716e-05, 0.00010718768111423496, 0.0005657865234326431,
                0.0006398088800708968, 2.3933313710274128e-08)),
            "pols_lapse": (0.6566787469756087, 0.00514276504438834, (
                0.00514276504438834, 0.0010608732611602715, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (144.1142596358558, 1.0, (
                0.0005780000000000001, 0.0030685, 0.02637582755599924, 0.1775605168717885,
                1.0)),
            "mort_rate_mth": (16.95916939193024, 1.0, (
                4.817943153345716e-05, 0.00025606866707317266, 0.002225013456012781,
                0.016158066299080454, 1.0)),
            "lapse_rate": (12.900000000000002, 0.06, (
                0.06, 0.03, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (1.0927203447758962, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.0, 0.0, 0.0)),
            "av_at_m": (1415347331.7686076, 6261482.0756743075, (
                0.0, 4374205.740590549, 0.0, 0.0, 0.0)),
            "db_at_m": (4992300000.0, 5400000.0, (
                0.0, 4140000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1280140166.769016, 5400000.0, (
                0.0, 4140000.0, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 415, "months": (0, 103, 207, 310, 414),
        "result_cf": {
            "pols_if": (165.19983584149765, 0.6281473494989582, (
                0.6281473494989582, 0.47761888796795016, 0.3570865480889468,
                0.30552641469223585, 0.30552641469223585)),
            "premiums": (1601766.1135291338, 111010.31177070338, (
                0.0, 85971.39983423102, 0.0, 0.0, 0.0)),
            "claims_annuity": (1949564.052151157, 194956.4052151157, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (142133.54034848447, 1098.2870328076394, (
                99.27565328280417, 301.2897008669431, 636.7474101876286, 0.0, 0.0)),
            "claims_lapse": (1028764.3171375925, 4521.90926921038, (
                2980.767333654231, 4158.2899040677075, 4520.018449329739, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (55712.75995945769, 209.38244983298605, (
                209.38244983298605, 172.39760519024054, 140.96639376180153,
                65.30280825403779, 71.42071965237186)),
            "claim_expenses": (160.73780203835415, 1.0169324377848512, (
                0.26263400339366183, 0.4385585165457688, 0.6373847949826111, 0.0, 0.0)),
            "commissions": (32035.322270582674, 2220.2062354140676, (
                0.0, 1719.4279966846204, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1606604.6161401786, 195027.11879892994, (
                -3289.688070773415, 79619.55606890496, -5298.369638074152,
                -65.30280825403779, -71.42071965237186)),
        },
        "result_pols": {
            "pols_if": (165.19983584149765, 0.6281473494989582, (
                0.6281473494989582, 0.47761888796795016, 0.3570865480889468,
                0.30552641469223585, 0.30552641469223585)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (387.24572237289465, 0.9927041723382136, (
                0.9927041723382136, 0.980352866368935, 0.9543757366428851,
                0.9004352890965486, 0.7799542956268216)),
            "pols_death": (0.03214756040767083, 0.00020338648755697025, (
                5.2526800678732366e-05, 8.771170330915376e-05, 0.00012747695899652223, 0.0,
                0.0)),
            "pols_lapse": (0.2904733743990509, 0.0015922509096392738, (
                0.0015922509096392738, 0.0012105647464534812, 0.0009049085984644122, 0.0,
                0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.30552641469223585, 0.30552641469223585, (
                0.0, 0.0, 0.0, 0.0, 0.30552641469223585)),
            "mort_rate": (2.8986530802262025, 0.02229973593971959, (
                0.001003, 0.0022015, 0.0042755, 0.01147135312431306, 0.02229973593971959)),
            "mort_rate_mth": (0.2429492434725764, 0.0018775796701168135, (
                8.36217819284446e-05, 0.0001836437073967634, 0.0003569917704230319,
                0.000961009321485462, 0.0018775796701168135)),
            "lapse_rate": (7.530000000000002, 0.03, (
                0.03, 0.03, 0.03, 0.0, 0.0)),
            "lapse_rate_mth": (0.6359209374894099, 0.002535048613836688, (
                0.002535048613836688, 0.002535048613836688, 0.002535048613836688, 0.0,
                0.0)),
            "av_at_m": (1302248111.3202329, 6261482.0756743075, (
                1856400.5675666174, 3538056.6707553975, 5397245.69545176, 0.0, 0.0)),
            "db_at_m": (1825050000.0, 5400000.0, (
                1875000.0, 3420000.0, 4980000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1176804815.3315687, 5400000.0, (
                1856400.5675666174, 3420000.0, 4980000.0, 0.0, 0.0)),
        },
    },
    11: {"rows": 180, "months": (0, 44, 89, 134, 179),
        "result_cf": {
            "pols_if": (55.645301135538205, 0.3288868047928411, (
                0.3288868047928411, 0.30974027465911574, 0.3055264146922364,
                0.3055264146922364, 0.3055264146922364)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1949564.0521511605, 194956.40521511604, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (57015.12978817728, 1098.2870328076413, (
                823.5660348728121, 1011.5859864473259, 0.0, 0.0, 0.0)),
            "claims_lapse": (69130.97675508929, 1486.1280972666923, (
                1486.1280972666923, 1399.4138669383262, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (13172.238735925253, 109.62893493094703, (
                109.62893493094703, 106.37523824052055, 54.594278365675535,
                56.81102499037821, 58.53245585861167)),
            "claim_expenses": (52.79178684090488, 1.016932437784853, (
                0.7625611434007519, 0.9366536911549314, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2088935.189217193, 195014.93767097464, (
                -2420.0856282138525, -2518.3117453173277, -54.594278365675535,
                -56.81102499037821, -58.53245585861167)),
        },
        "result_pols": {
            "pols_if": (55.645301135538205, 0.3288868047928411, (
                0.3288868047928411, 0.30974027465911574, 0.3055264146922364,
                0.3055264146922364, 0.3055264146922364)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (158.1969305634985, 0.9437529072858499, (
                0.9437529072858499, 0.9221760067538907, 0.8880278502589224,
                0.8407204362295263, 0.7799542956268215)),
            "pols_death": (0.010558357368180976, 0.0002033864875569706, (
                0.00015251222868015038, 0.00018733073823098628, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.012802032732423944, 0.0002752089069012393, (
                0.0002752089069012393, 0.00025915071609969005, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.3055264146922364, 0.3055264146922364, (
                0.0, 0.0, 0.0, 0.0, 0.3055264146922364)),
            "mort_rate": (2.292790080226202, 0.02229973593971959, (
                0.0055505, 0.0072335, 0.01245448028640827, 0.0173523284557931,
                0.02229973593971959)),
            "mort_rate_mth": (0.1923875705662872, 0.0018775796701168135, (
                0.0004637225527373001, 0.0006047994192461825, 0.0010438454269980912,
                0.0014576569767754677, 0.0018775796701168135)),
            "lapse_rate": (0.48000000000000004, 0.01, (
                0.01, 0.01, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.040184513237788266, 0.0008371773591205889, (
                0.0008371773591205889, 0.0008371773591205889, 0.0, 0.0, 0.0)),
            "av_at_m": (406063788.41759235, 6261482.0756743075, (
                5929599.045863905, 6168905.902760353, 0.0, 0.0, 0.0)),
            "db_at_m": (972000000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (324000000.0, 5400000.0, (
                5400000.0, 5400000.0, 0.0, 0.0, 0.0)),
        },
    },
    12: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (36.663169763068325, 0.30552641469223607, (
                0.30552641469223607, 0.30552641469223607, 0.30552641469223607,
                0.30552641469223607, 0.30552641469223607)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1949564.0521511585, 194956.40521511584, (
                194956.40521511584, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (6392.964574873359, 55.69162336082555, (
                50.921069115372674, 51.944582604591666, 52.98866871494396,
                54.59427836567547, 55.69162336082555)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1955957.016726032, 195012.09683847666, (
                -195007.3262842312, -51.944582604591666, -52.98866871494396,
                -54.59427836567547, -55.69162336082555)),
        },
        "result_pols": {
            "pols_if": (36.663169763068325, 0.30552641469223607, (
                0.30552641469223607, 0.30552641469223607, 0.30552641469223607,
                0.30552641469223607, 0.30552641469223607)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (102.42772942686359, 0.9126827414738538, (
                0.9126827414738538, 0.8880278502589224, 0.8579149864271765,
                0.8219976001891377, 0.7799542956268215)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.30552641469223607, 0.30552641469223607, (
                0.0, 0.0, 0.0, 0.0, 0.30552641469223607)),
            "mort_rate": (1.8924400802262018, 0.02229973593971959, (
                0.01056936249033236, 0.01245448028640827, 0.014693626074320492,
                0.018862647670105252, 0.02229973593971959)),
            "mort_rate_mth": (0.15892100203181814, 0.0018775796701168135, (
                0.0008850759990881585, 0.0010438454269980912, 0.001232793373009966,
                0.0015856429251763782, 0.0018775796701168135)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (40699633.491882995, 6261482.0756743075, (
                6261482.0756743075, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (648000000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    13: {"rows": 109, "months": (0, 27, 54, 81, 108),
        "result_cf": {
            "pols_if": (33.30237920145374, 0.30552641469223607, (
                0.30552641469223607, 0.30552641469223607, 0.30552641469223607,
                0.30552641469223607, 0.30552641469223607)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1754607.6469360427, 194956.40521511584, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5780.3567179042775, 55.69162336082555, (
                50.921069115372674, 51.944582604591666, 52.98866871494396,
                54.05374095611434, 55.69162336082555)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1760388.0036539473, 195011.54543626518, (
                -50.921069115372674, -51.944582604591666, -52.98866871494396,
                -54.05374095611434, -55.69162336082555)),
        },
        "result_pols": {
            "pols_if": (33.30237920145374, 0.30552641469223607, (
                0.30552641469223607, 0.30552641469223607, 0.30552641469223607,
                0.30552641469223607, 0.30552641469223607)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (92.43253015843514, 0.903836230495264, (
                0.903836230495264, 0.8795607718009492, 0.8511303402133851,
                0.8180936130299599, 0.7799542956268214)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.30552641469223607, 0.30552641469223607, (
                0.0, 0.0, 0.0, 0.0, 0.30552641469223607)),
            "mort_rate": (1.7761770928325462, 0.02229973593971959, (
                0.01056936249033236, 0.013525958090468781, 0.01596600036776866,
                0.018862647670105252, 0.02229973593971959)),
            "mort_rate_mth": (0.1491851660418484, 0.0018775796701168135, (
                0.0008850759990881585, 0.0011342118937421874, 0.0013403367831255064,
                0.0015856429251763782, 0.0018775796701168135)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (521790.1729728592, 521790.1729728592, (
                521790.1729728592, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (588600000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    14: {"rows": 13, "months": (0, 3, 6, 9, 12),
        "result_cf": {
            "pols_if": (3.971843390999069, 0.30552641469223607, (
                0.30552641469223607, 0.30552641469223607, 0.30552641469223607,
                0.30552641469223607, 0.30552641469223607)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (194956.40521511584, 194956.40521511584, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (662.4831091909986, 51.4302798065264, (
                50.921069115372674, 50.921069115372674, 50.921069115372674,
                50.921069115372674, 51.4302798065264)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-195618.8883243068, 195007.3262842312, (
                -50.921069115372674, -50.921069115372674, -50.921069115372674,
                -50.921069115372674, -51.4302798065264)),
        },
        "result_pols": {
            "pols_if": (3.971843390999069, 0.30552641469223607, (
                0.30552641469223607, 0.30552641469223607, 0.30552641469223607,
                0.30552641469223607, 0.30552641469223607)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (10.254517313828527, 0.797622052567665, (
                0.797622052567665, 0.7932587202006707, 0.7887988850492749,
                0.7843641238479927, 0.7799542956268215)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.30552641469223607, 0.30552641469223607, (
                0.0, 0.0, 0.0, 0.0, 0.30552641469223607)),
            "mort_rate": (0.2881046787962556, 0.02229973593971959, (
                0.02050784751962056, 0.02229973593971959, 0.02229973593971959,
                0.02229973593971959, 0.02229973593971959)),
            "mort_rate_mth": (0.024256220507868576, 0.0018775796701168135, (
                0.0017252644664668138, 0.0018775796701168135, 0.0018775796701168135,
                0.0018775796701168135, 0.0018775796701168135)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (70200000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    15: {"rows": 340, "months": (0, 84, 169, 254, 339),
        "result_cf": {
            "pols_if": (134.3822765818828, 0.5145429348637409, (
                0.5145429348637409, 0.4092144007256602, 0.3695231499233626,
                0.3695231499233626, 0.3695231499233626)),
            "premiums": (874351.9076477289, 122170.06445580689, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (2581303.9637896493, 172086.93091930996, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (83738.53025056692, 721.7911171178206, (
                307.93582273752094, 532.6779650107102, 0.0, 0.0, 0.0)),
            "claims_lapse": (659630.0798293693, 5968.868646382028, (
                5242.872609938284, 5911.706511596274, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (37563.07013732002, 171.51431162124697, (
                171.51431162124697, 146.2444085364216, 70.79288867187421, 75.89955862289221,
                81.37460000892119)),
            "claim_expenses": (76.73138223215719, 0.6014925975981839, (
                0.38300475464865785, 0.4672613728164124, 0.0, 0.0, 0.0)),
            "commissions": (17487.03815295458, 2443.401289116138, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2505447.505894363, 172167.49983020988, (
                -5722.7057490517, -6591.096146516222, -70.79288867187421,
                -75.89955862289221, -81.37460000892119)),
        },
        "result_pols": {
            "pols_if": (134.3822765818828, 0.5145429348637409, (
                0.5145429348637409, 0.4092144007256602, 0.3695231499233626,
                0.3695231499233626, 0.3695231499233626)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (311.68330818408344, 0.983686238566526, (
                0.983686238566526, 0.9682416162749473, 0.9424770372465647,
                0.8742914164580294, 0.7635065745219423)),
            "pols_death": (0.01534627644643144, 0.00012029851951963676, (
                7.660095092973157e-05, 9.345227456328248e-05, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.12967350849394726, 0.0013041971666513145, (
                0.0013041971666513145, 0.0010371414932625043, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.3695231499233626, 0.3695231499233626, (
                0.0, 0.0, 0.0, 0.0, 0.3695231499233626)),
            "mort_rate": (3.043162339397564, 0.024251109499742293, (
                0.001785, 0.0027370000000000003, 0.007647791046749701, 0.013525958090468781,
                0.024251109499742293)),
            "mort_rate_mth": (0.2552774052417668, 0.0020437428739908947, (
                0.00014887183505885027, 0.00022836995569452956, 0.0006395608407498976,
                0.0011342118937421874, 0.0020437428739908947)),
            "lapse_rate": (3.4800000000000004, 0.03, (
                0.03, 0.03, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.29368937462145706, 0.002535048613836688, (
                0.002535048613836688, 0.002535048613836688, 0.0, 0.0, 0.0)),
            "av_at_m": (960153512.7907032, 6747105.257235296, (
                4088612.6107871663, 6022858.922424635, 1686776.314308824, 0.0, 0.0)),
            "db_at_m": (1939000000.0, 6000000.0, (
                4000000.0, 5680000.0, 6000000.0, 6000000.0, 6000000.0)),
            "cv_at_m": (859000000.0, 6000000.0, (
                4000000.0, 5680000.0, 0.0, 0.0, 0.0)),
        },
    },
    16: {"rows": 132, "months": (0, 32, 65, 98, 131),
        "result_cf": {
            "pols_if": (71.60811978322593, 0.5451202652802928, (
                0.5451202652802928, 0.5423494189718728, 0.5423494189718728,
                0.5423494189718728, 0.5423494189718728)),
            "premiums": (196243.2955009054, 196243.2955009054, (
                196243.2955009054, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (3023598.010768191, 302359.80107681913, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (14504.959762598104, 1243.9706239807977, (
                1173.418804183796, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (13637.229785730971, 181.70675509343093, (
                181.70675509343093, 92.20844038220123, 95.00244833422234, 97.88111752119761,
                99.84852798337366)),
            "claim_expenses": (13.854231542099779, 1.1572177556053216, (
                1.1572177556053216, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (3924.865910018108, 3924.865910018108, (
                3924.865910018108, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2859435.624957175, 302459.6496048025, (
                190962.14681385446, -92.20844038220123, -95.00244833422234,
                -97.88111752119761, -99.84852798337366)),
        },
        "result_pols": {
            "pols_if": (71.60811978322593, 0.5451202652802928, (
                0.5451202652802928, 0.5423494189718728, 0.5423494189718728,
                0.5423494189718728, 0.5423494189718728)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (121.21464894084639, 0.9608418898524347, (
                0.9608418898524347, 0.9443612082674813, 0.9219825448648264,
                0.8947672411239503, 0.8617216895547648)),
            "pols_death": (0.002770846308419956, 0.0002314435511210643, (
                0.0002314435511210643, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.5423494189718728, 0.5423494189718728, (
                0.0, 0.0, 0.0, 0.0, 0.5423494189718728)),
            "mort_rate": (1.3142243059645695, 0.014693626074320492, (
                0.005083, 0.007647791046749701, 0.00974187197258352, 0.01245448028640827,
                0.014693626074320492)),
            "mort_rate_mth": (0.11006153184146594, 0.001232793373009966, (
                0.00042457337556889296, 0.0006395608407498976, 0.0008154701947959975,
                0.0010438454269980912, 0.001232793373009966)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (98675726.1933551, 5471269.209961324, (
                5080076.257510649, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (710460000.0, 5400000.0, (
                5040000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (62460000.0, 5370000.0, (
                5040000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    17: {"rows": 620, "months": (0, 154, 309, 464, 619),
        "result_cf": {
            "pols_if": (117.68399192664249, 0.5187239274511638, (
                0.5187239274511638, 0.35543853053672186, 0.11440019201126476,
                0.0034298712891869493, 4.328143592322974e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (3318631.3971824488, 177559.20036653336, (
                0.0, 0.0, 0.0, 0.0, 0.01481523551652154)),
            "claims_death": (3112343.564706983, 670306.5796255758, (
                0.0, 8636.338757454841, 8547.586758585358, 795.3339167595229,
                0.25968861553937844)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (21873.2841173464, 94.5534533403881, (
                86.4539879085273, 66.75283881368411, 24.45174441189348, 0.8343317605048406,
                1.19823078470975e-05)),
            "claim_expenses": (2593.619637255819, 558.5888163546465, (
                0.0, 7.196948964545702, 7.122988965487798, 0.6627782639662692,
                0.0002164071796161487)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-6455441.865644033, 670959.7218952709, (
                -86.4539879085273, -8710.28854523307, -8579.16149196274, -796.831026783994,
                -0.2747322405433632)),
        },
        "result_pols": {
            "pols_if": (117.68399192664249, 0.5187239274511638, (
                0.5187239274511638, 0.35543853053672186, 0.11440019201126476,
                0.0034298712891869493, 4.328143592322974e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (190.81263640808584, 0.8801437546498072, (
                0.8801437546498072, 0.6071476125940748, 0.1954143895290698,
                0.005858785657228211, 7.393182852391251e-08)),
            "pols_death": (0.5187239274511638, 0.1117177632709293, (
                0.0, 0.0014393897929091404, 0.0014245977930975595, 0.00013255565279325383,
                4.328143592322974e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (142.18780027322683, 1.0, (
                0.01596600036776866, 0.047527517991756994, 0.13961155217289622,
                0.3768502988544678, 1.0)),
            "mort_rate_mth": (16.798033883386694, 1.0, (
                0.0013403367831255064, 0.004049616654490551, 0.012452757010733784,
                0.03864741315837428, 1.0)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (15343817.73741649, 3835954.4343541223, (
                3835954.4343541223, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (3720000000.0, 6000000.0, (
                6000000.0, 6000000.0, 6000000.0, 6000000.0, 6000000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    18: {"rows": 500, "months": (0, 124, 249, 374, 499),
        "result_cf": {
            "pols_if": (56.00841133623489, 0.4006750715822453, (
                0.4006750715822453, 0.21493895986304737, 0.045764293388448556,
                0.0009526803885971524, 4.328143592322974e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1581280.383884754, 134173.60645826516, (
                0.0, 0.0, 0.0, 0.0, 0.01481523551652154)),
            "claims_death": (2404050.429493472, 10211.287197404106, (
                7526.10795754105, 9550.516571902866, 5279.395067437867, 263.3364673771852,
                0.25968861553937844)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (10069.886592578898, 66.77917859704088, (
                66.77917859704088, 39.57105511293216, 9.306855829640254,
                0.21615165345231654, 1.0847426981092732e-05)),
            "claim_expenses": (2003.3753579112265, 8.509405997836755, (
                6.271756631284209, 7.958763809919056, 4.399495889531556,
                0.21944705614765433, 0.0002164071796161487)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3997404.0753287165, 142267.08788064503, (
                -7599.158892769376, -9598.046390825717, -5293.101419157038,
                -263.7720660867852, -0.2747311056624972)),
        },
        "result_pols": {
            "pols_if": (56.00841133623489, 0.4006750715822453, (
                0.4006750715822453, 0.21493895986304737, 0.045764293388448556,
                0.0009526803885971524, 4.328143592322974e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (95.6716008718382, 0.6844190830121246, (
                0.6844190830121246, 0.3671511812105593, 0.07817295843220542,
                0.001627335175588674, 7.393182852391251e-08)),
            "pols_death": (0.4006750715822453, 0.001701881199567351, (
                0.0012543513262568418, 0.0015917527619838112, 0.0008798991779063112,
                4.388941122953087e-05, 4.328143592322974e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (139.20950940583208, 1.0, (
                0.03692699999999989, 0.08533548953185972, 0.20782107791608637,
                0.43219216885016637, 1.0)),
            "mort_rate_mth": (16.546798435266147, 1.0, (
                0.00313059487655043, 0.00740560372581156, 0.01922676201810225,
                0.0460693972027274, 1.0)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (3000000000.0, 6000000.0, (
                6000000.0, 6000000.0, 6000000.0, 6000000.0, 6000000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    19: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (4.328143592322975e-08, 4.328143592322975e-08, (
                4.328143592322975e-08,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_annuity": (0.014815235516521542, 0.014815235516521542, (
                0.014815235516521542,)),
            "claims_death": (0.2596886155393785, 0.2596886155393785, (
                0.2596886155393785,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_commutation": (0.0, 0.0, (
                0.0,)),
            "expenses": (7.213572653871624e-06, 7.213572653871624e-06, (
                7.213572653871624e-06,)),
            "claim_expenses": (0.00021640717961614873, 0.00021640717961614873, (
                0.00021640717961614873,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "policy_loans": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-0.27472747180817003, 0.27472747180817003, (
                -0.27472747180817003,)),
        },
        "result_pols": {
            "pols_if": (4.328143592322975e-08, 4.328143592322975e-08, (
                4.328143592322975e-08,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "lives_if": (7.393182852391251e-08, 7.393182852391251e-08, (
                7.393182852391251e-08,)),
            "pols_death": (4.328143592322975e-08, 4.328143592322975e-08, (
                4.328143592322975e-08,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_commute": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.0, 0.0, (
                0.0,)),
            "mort_rate": (1.0, 1.0, (
                1.0,)),
            "mort_rate_mth": (1.0, 1.0, (
                1.0,)),
            "lapse_rate": (0.0, 0.0, (
                0.0,)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0,)),
            "av_at_m": (0.0, 0.0, (
                0.0,)),
            "db_at_m": (6000000.0, 6000000.0, (
                6000000.0,)),
            "cv_at_m": (0.0, 0.0, (
                0.0,)),
        },
    },
    20: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (0.6475864836333919, 0.6475864836333919, (
                0.6475864836333919, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (3232269.3391262335, 3232269.3391262335, (
                3232269.3391262335, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (107.93108060556531, 107.93108060556531, (
                107.93108060556531, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3232377.270206839, 3232377.270206839, (
                -3232377.270206839, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (0.6475864836333919, 0.6475864836333919, (
                0.6475864836333919, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (110.917829174299, 0.9700978608085908, (
                0.9700978608085908, 0.9511188590797897, 0.9278273088584026,
                0.8998387098372768, 0.8667194227640403)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.6475864836333919, 0.6475864836333919, (
                0.6475864836333919, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (1.3600763103777949, 0.01596600036776866, (
                0.007647791046749701, 0.008982778425324882, 0.01056936249033236,
                0.013525958090468781, 0.01596600036776866)),
            "mort_rate_mth": (0.11396573113846564, 0.0013403367831255064, (
                0.0006395608407498976, 0.0007516645940824906, 0.0008850759990881585,
                0.0011342118937421874, 0.0013403367831255064)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (32091553.56935143, 4937162.087592528, (
                4937162.087592528, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (600000000.0, 5000000.0, (
                5000000.0, 5000000.0, 5000000.0, 5000000.0, 5000000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    21: {"rows": 170, "months": (0, 42, 84, 126, 169),
        "result_cf": {
            "pols_if": (71.517174310353, 0.4432777607870871, (
                0.4432777607870871, 0.41939700941547986, 0.41718624780507346,
                0.41718624780507346, 0.41718624780507346)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (2863566.4049340244, 286356.64049340243, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (51856.26601683746, 1166.413685936753, (
                863.3431581762217, 1163.3353738077772, 0.0, 0.0, 0.0)),
            "claims_lapse": (57728.08850761987, 1557.9060702118343, (
                1557.9060702118343, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (16364.285231663165, 147.7592535956957, (
                147.7592535956957, 144.0350527325928, 74.54668744744912, 76.80552662379428,
                79.9241389948821)),
            "claim_expenses": (61.73365002004459, 1.3885877213532773, (
                1.0277894740193116, 1.3849230640568775, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2989576.778340165, 286435.77330428845, (
                -2570.036271457771, -1308.7553496044268, -74.54668744744912,
                -76.80552662379428, -79.9241389948821)),
        },
        "result_pols": {
            "pols_if": (71.517174310353, 0.4432777607870871, (
                0.4432777607870871, 0.41939700941547986, 0.41718624780507346,
                0.41718624780507346, 0.41718624780507346)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (149.8098624208152, 0.9458940132638054, (
                0.9458940132638054, 0.9238761301042888, 0.8895232084396345,
                0.8440790840031382, 0.7853580815369336)),
            "pols_death": (0.012346730004008918, 0.0002777175442706555, (
                0.0002055578948038623, 0.0002769846128113755, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.01374478297800473, 0.0003709300167171034, (
                0.0003709300167171034, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.41718624780507346, 0.41718624780507346, (
                0.0, 0.0, 0.0, 0.0, 0.41718624780507346)),
            "mort_rate": (2.2372850802262017, 0.02229973593971959, (
                0.0055505, 0.007896499999999999, 0.01245448028640827, 0.0173523284557931,
                0.02229973593971959)),
            "mort_rate_mth": (0.1877503450389142, 0.0018775796701168135, (
                0.0004637225527373001, 0.0006604353550289099, 0.0010438454269980912,
                0.0014576569767754677, 0.0018775796701168135)),
            "lapse_rate": (0.38, 0.01, (
                0.01, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.03181273964658238, 0.0008371773591205889, (
                0.0008371773591205889, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (371346284.3663217, 6735670.2177589685, (
                6383004.009207804, 6675661.585085325, 0.0, 0.0, 0.0)),
            "db_at_m": (714000000.0, 4200000.0, (
                4200000.0, 4200000.0, 4200000.0, 4200000.0, 4200000.0)),
            "cv_at_m": (210000000.0, 4200000.0, (
                4200000.0, 4200000.0, 0.0, 0.0, 0.0)),
        },
    },
    22: {"rows": 510, "months": (0, 127, 254, 381, 509),
        "result_cf": {
            "pols_if": (59.63917165640697, 0.8916950065202811, (
                0.8916950065202811, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1091.6785960739226, 23.213662264006654, (
                20.564751775951088, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (20344.957749702546, 311.36587760639964, (
                297.2316688400937, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (16.696397568686095, 0.3116217861560232, (
                0.22112636318226975, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-21453.332743345156, 328.2337906358903, (
                -318.01754697922706, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (59.63917165640697, 0.8916950065202811, (
                0.8916950065202811, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (481.857992074174, 0.998538641120136, (
                0.998538641120136, 0.9897669504217519, 0.9685290242556984,
                0.9181256105109546, 0.7799542956268216)),
            "pols_death": (0.003339279513737219, 6.232435723120464e-05, (
                4.422527263645395e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.8883557270065441, 0.8883557270065441, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (2.9689480802262023, 0.02229973593971959, (
                0.0005949999999999999, 0.0012835, 0.0030685, 0.007896499999999999,
                0.02229973593971959)),
            "mort_rate_mth": (0.2488092024302324, 0.0018775796701168135, (
                4.9596860263956266e-05, 0.00010702130544515409, 0.00025606866707317266,
                0.0006604353550289099, 0.0018775796701168135)),
            "lapse_rate": (252.48, 1.0, (
                0.0, 1.0, 1.0, 0.0, 0.0)),
            "lapse_rate_mth": (252.04018451323776, 1.0, (
                0.0, 1.0, 1.0, 0.0, 0.0)),
            "av_at_m": (1409161957.8465576, 6261482.0756743075, (
                428337.27287767455, 2363229.0192764103, 4517336.268549439,
                6209042.974753696, 0.0)),
            "db_at_m": (1934775000.0, 5400000.0, (
                450000.0, 2355000.0, 4260000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1277576161.8578935, 5400000.0, (
                293337.27287767455, 2355000.0, 4260000.0, 5400000.0, 0.0)),
        },
    },
    23: {"rows": 490, "months": (0, 122, 244, 366, 489),
        "result_cf": {
            "pols_if": (41.81378802810838, 0.8907907139751096, (
                0.8907907139751096, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (703.1743124165655, 22.4396089516258, (
                16.84433400288863, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (14143.769269898852, 305.30947900344034, (
                296.93023799170317, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (12.174934842827874, 0.3116217861560231, (
                0.23352873165647156, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-14859.118517158246, 322.15632263691134, (
                -314.00810072624824, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (41.81378802810838, 0.8907907139751096, (
                0.8907907139751096, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (461.8967562082181, 0.9975259954928442, (
                0.9975259954928442, 0.9881456055020302, 0.9659323410395249,
                0.9150977994324113, 0.7799542956268215)),
            "pols_death": (0.0024349869685655746, 6.232435723120461e-05, (
                4.670574633129431e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.8883557270065437, 0.8883557270065437, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (2.9567760802262018, 0.02229973593971959, (
                0.000629, 0.0013855, 0.003315, 0.007896499999999999, 0.02229973593971959)),
            "mort_rate_mth": (0.2477945859674362, 0.0018775796701168135, (
                5.243178403024906e-05, 0.00011553171674605345, 0.0002766706184456069,
                0.0006604353550289099, 0.0018775796701168135)),
            "lapse_rate": (252.48, 1.0, (
                0.0, 1.0, 1.0, 0.0, 0.0)),
            "lapse_rate_mth": (252.04018451323776, 1.0, (
                0.0, 1.0, 1.0, 0.0, 0.0)),
            "av_at_m": (1397836734.3247695, 6261482.0756743075, (
                719616.7110703436, 2605739.616692155, 4697434.175487498, 6238175.80859848,
                0.0)),
            "db_at_m": (1922925000.0, 5400000.0, (
                750000.0, 2580000.0, 4410000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1268665938.3361053, 5400000.0, (
                614616.7110703436, 2580000.0, 4410000.0, 5400000.0, 0.0)),
        },
    },
    24: {"rows": 444, "months": (0, 110, 221, 332, 443),
        "result_cf": {
            "pols_if": (0.888418051363775, 0.888418051363775, (
                0.888418051363775, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1.800886935653535, 1.800886935653535, (
                1.800886935653535, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (296.1393504545917, 296.1393504545917, (
                296.1393504545917, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (0.31162178615602315, 0.31162178615602315, (
                0.31162178615602315, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-298.25185917640124, 298.25185917640124, (
                -298.25185917640124, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (0.888418051363775, 0.888418051363775, (
                0.888418051363775, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (416.06767448733945, 0.9948690384812715, (
                0.9948690384812715, 0.98381493280882, 0.9593003088011509, 0.906240376206656,
                0.7799542956268215)),
            "pols_death": (6.232435723120463e-05, 6.232435723120463e-05, (
                6.232435723120463e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.8883557270065439, 0.8883557270065439, (
                0.8883557270065439, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (2.924782080226202, 0.02229973593971959, (
                0.0008415, 0.0018189999999999999, 0.0039185, 0.01056936249033236,
                0.02229973593971959)),
            "mort_rate_mth": (0.24512756358803367, 0.0018775796701168135, (
                7.015206088567538e-05, 0.00015170985668344628, 0.0003271296011044811,
                0.0008850759990881585, 0.0018775796701168135)),
            "lapse_rate": (252.48, 1.0, (
                1.0, 1.0, 1.0, 0.0, 0.0)),
            "lapse_rate_mth": (252.04018451323782, 1.0, (
                1.0, 1.0, 1.0, 0.0, 0.0)),
            "av_at_m": (1349336491.0101404, 6261482.0756743075, (
                1408251.779921873, 3166521.8141251807, 5117977.362549173, 2087160.691891436,
                0.0)),
            "db_at_m": (1872900000.0, 5400000.0, (
                1440000.0, 3090000.0, 4755000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1223443195.0214765, 5400000.0, (
                1372251.779921873, 3090000.0, 4755000.0, 0.0, 0.0)),
        },
    },
    25: {"rows": 299, "months": (0, 74, 149, 223, 298),
        "result_cf": {
            "pols_if": (94.61575959350625, 0.4297272954949576, (
                0.4297272954949576, 0.34512430738425076, 0.2906899395683662,
                0.28326156763959615, 0.28326156763959615)),
            "premiums": (586980.8449733341, 74892.64986539162, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1129647.1317467096, 112964.71317467095, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (35300.91198771946, 266.61178245530834, (
                109.8200094100206, 186.51711518265813, 252.43024125621406, 0.0, 0.0)),
            "claims_lapse": (336027.017794807, 2671.2492518144104, (
                2195.7119649524143, 2567.642190971835, 805.2026879117664, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (28431.300271829, 143.2424318316525, (
                143.2424318316525, 122.11880225019857, 109.18556663772823,
                56.47043484852507, 59.94450450491029)),
            "claim_expenses": (65.12632492790324, 0.46108000582537345, (
                0.300054670519182, 0.3499722764139898, 0.41968330378507307, 0.0, 0.0)),
            "commissions": (11739.616899466682, 1497.8529973078325, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-954230.2600521251, 113024.06416923026, (
                -2449.074460864607, -2876.628080681106, -1167.2381791094938,
                -56.47043484852507, -59.94450450491029)),
        },
        "result_pols": {
            "pols_if": (94.61575959350625, 0.4297272954949576, (
                0.4297272954949576, 0.34512430738425076, 0.2906899395683662,
                0.28326156763959615, 0.28326156763959615)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (281.45979435211274, 0.9844793430672619, (
                0.9844793430672619, 0.9724321131706909, 0.954934841296303,
                0.9167181824118926, 0.8452787215375336)),
            "pols_death": (0.013025264985580647, 9.22160011650747e-05, (
                6.00109341038364e-05, 6.999445528279796e-05, 8.393666075701462e-05, 0.0,
                0.0)),
            "pols_lapse": (0.13344046286978065, 0.0011998426037991335, (
                0.0011998426037991335, 0.000963561528078542, 0.00026774139469005673, 0.0,
                0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.28326156763959615, 0.28326156763959615, (
                0.0, 0.0, 0.0, 0.0, 0.28326156763959615)),
            "mort_rate": (1.8365778103777948, 0.01596600036776866, (
                0.0016745, 0.002431, 0.0034595, 0.00974187197258352, 0.01596600036776866)),
            "mort_rate_mth": (0.15372587461563747, 0.0013403367831255064, (
                0.0001396488767014814, 0.00020280940456873786, 0.0002887497960254448,
                0.0008154701947959975, 0.0013403367831255064)),
            "lapse_rate": (4.455000000000001, 0.033, (
                0.033, 0.033, 0.011000000000000001, 0.0, 0.0)),
            "lapse_rate_mth": (0.3765299942090281, 0.0027924923467828044, (
                0.0027924923467828044, 0.0027924923467828044, 0.0009213209362890495, 0.0,
                0.0)),
            "av_at_m": (978042493.3407367, 6240245.440809665, (
                3760807.828220613, 5078549.178166468, 6078538.382612872, 0.0, 0.0)),
            "db_at_m": (1507500000.0, 5400000.0, (
                3615000.0, 4725000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (859500000.0, 5400000.0, (
                3615000.0, 4725000.0, 5400000.0, 0.0, 0.0)),
        },
    },
    26: {"rows": 115, "months": (0, 28, 57, 85, 114),
        "result_cf": {
            "pols_if": (32.575080278553564, 0.28326156763959615, (
                0.28326156763959615, 0.28326156763959615, 0.28326156763959615,
                0.28326156763959615, 0.28326156763959615)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1016682.4185720386, 112964.71317467095, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5668.919613382085, 51.63316747415187, (
                47.21026127326602, 48.159187524858666, 49.12718719410833,
                50.615790093277006, 51.63316747415187)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1022351.3381854206, 113015.83512266516, (
                -47.21026127326602, -48.159187524858666, -49.12718719410833,
                -50.615790093277006, -51.63316747415187)),
        },
        "result_pols": {
            "pols_if": (32.575080278553564, 0.28326156763959615, (
                0.28326156763959615, 0.28326156763959615, 0.28326156763959615,
                0.28326156763959615, 0.28326156763959615)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (103.44951797897393, 0.9430782335871543, (
                0.9430782335871543, 0.9248045002437094, 0.9023372397960586,
                0.8765833512646111, 0.8452787215375336)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.28326156763959615, 0.28326156763959615, (
                0.0, 0.0, 0.0, 0.0, 0.28326156763959615)),
            "mort_rate": (1.321837355144046, 0.01596600036776866, (
                0.007647791046749701, 0.008982778425324882, 0.01147135312431306,
                0.013525958090468781, 0.01596600036776866)),
            "mort_rate_mth": (0.11076792693471615, 0.0013403367831255064, (
                0.0006395608407498976, 0.0007516645940824906, 0.000961009321485462,
                0.0011342118937421874, 0.0013403367831255064)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (14560572.695222553, 3640143.1738056378, (
                3640143.1738056378, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (621000000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    27: {"rows": 675, "months": (0, 168, 337, 505, 674),
        "result_cf": {
            "pols_if": (80.33154907383843, 0.30552641469223607, (
                0.30552641469223607, 0.22636117742034823, 0.08529095056280031,
                0.0031425565461723286, 2.3933313710274128e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1903049.4851112084, 85944.580452926, (
                0.0, 0.0, 0.0, 0.0, 0.006732441146700113)),
            "claims_death": (1649842.6393380747, 242578.4035905884, (
                0.0, 3512.8468384755697, 4421.958224931163, 550.5037805532345,
                0.12923989403548028)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (15211.964995530341, 55.69162336082555, (
                50.921069115372674, 43.36605605379944, 18.78236042279889,
                0.7954805209400664, 6.963835680259344e-06)),
            "claim_expenses": (1527.6320734611802, 224.60963295424853, (
                0.0, 3.2526359615514533, 4.094405763825152, 0.5097257227344764,
                0.00011966656855137065)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3569631.721518275, 242858.70484690345, (
                -50.921069115372674, -3559.4655304909206, -4444.8349911177875,
                -551.808986796909, -0.136098965586412)),
        },
        "result_pols": {
            "pols_if": (80.33154907383843, 0.30552641469223607, (
                0.30552641469223607, 0.22636117742034823, 0.08529095056280031,
                0.0031425565461723286, 2.3933313710274128e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (232.91221181015538, 0.9046369029059156, (
                0.9046369029059156, 0.6761966561200994, 0.2547851015139924,
                0.009387591337025075, 7.149470984906577e-08)),
            "pols_death": (0.30552641469223607, 0.0449219265908497, (
                0.0, 0.0006505271923102907, 0.0008188811527650303, 0.00010194514454689527,
                2.3933313710274128e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (142.91451401095244, 1.0, (
                0.01056936249033236, 0.03394624814974998, 0.1093190795974023,
                0.32681593947566107, 1.0)),
            "mort_rate_mth": (16.85896803948333, 1.0, (
                0.0008850759990881585, 0.002873846123809032, 0.009601032083258021,
                0.03244019416963728, 1.0)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (1565370.5189185769, 1043580.3459457177, (
                1043580.3459457177, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (3645000000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    28: {"rows": 564, "months": (0, 140, 281, 422, 563),
        "result_cf": {
            "pols_if": (46.46303896959108, 0.2600718795358991, (
                0.2600718795358991, 0.16176304102575306, 0.04330624635568813,
                0.0010802499314314258, 2.3933313710274128e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1056240.2185319546, 71530.24113696991, (
                0.0, 0.0, 0.0, 0.0, 0.006732441146700113)),
            "claims_death": (1404388.149493855, 5081.877280670621, (
                2870.2082728450873, 4579.776668917401, 3464.22555651138, 246.11991727586354,
                0.12923989403548028)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (8508.62578971265, 43.345313255983186, (
                43.345313255983186, 30.078984088792613, 9.0738352303096,
                0.25504750501139106, 6.304269595964321e-06)),
            "claim_expenses": (1300.3593976794955, 4.705441926546872, (
                2.65760025263434, 4.2405339527012975, 3.2076162560290555,
                0.22788881229246624, 0.00011966656855137065)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2470437.3532132017, 74630.69805281074, (
                -2916.2111863537048, -4614.0961869588955, -3476.507007997719,
                -246.6028535931674, -0.13609830602032771)),
        },
        "result_pols": {
            "pols_if": (46.46303896959108, 0.2600718795358991, (
                0.2600718795358991, 0.16176304102575306, 0.04330624635568813,
                0.0010802499314314258, 2.3933313710274128e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (138.79655487951658, 0.776898836174881, (
                0.776898836174881, 0.48322609323731097, 0.12936643689766025,
                0.003226972927656426, 7.149470984906577e-08)),
            "pols_death": (0.2600718795358991, 0.0009410883853093743, (
                0.000531520050526868, 0.0008481067905402595, 0.0006415232512058111,
                4.557776245849325e-05, 2.3933313710274128e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (141.10351644612985, 1.0, (
                0.024251109499742293, 0.06113188076096938, 0.1639722922408473,
                0.40386826781861934, 1.0)),
            "mort_rate_mth": (16.7068540545684, 1.0, (
                0.0020437428739908947, 0.005242895936935499, 0.014813642492511825,
                0.04219186794865026, 1.0)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (3045600000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    29: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (2.3933313710274128e-08, 2.3933313710274128e-08, (
                2.3933313710274128e-08,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_annuity": (0.006732441146700113, 0.006732441146700113, (
                0.006732441146700113,)),
            "claims_death": (0.12923989403548028, 0.12923989403548028, (
                0.12923989403548028,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_commutation": (0.0, 0.0, (
                0.0,)),
            "expenses": (3.988885618379021e-06, 3.988885618379021e-06, (
                3.988885618379021e-06,)),
            "claim_expenses": (0.00011966656855137065, 0.00011966656855137065, (
                0.00011966656855137065,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "policy_loans": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-0.1360959906363501, 0.1360959906363501, (
                -0.1360959906363501,)),
        },
        "result_pols": {
            "pols_if": (2.3933313710274128e-08, 2.3933313710274128e-08, (
                2.3933313710274128e-08,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "lives_if": (7.149470984906577e-08, 7.149470984906577e-08, (
                7.149470984906577e-08,)),
            "pols_death": (2.3933313710274128e-08, 2.3933313710274128e-08, (
                2.3933313710274128e-08,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_commute": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.0, 0.0, (
                0.0,)),
            "mort_rate": (1.0, 1.0, (
                1.0,)),
            "mort_rate_mth": (1.0, 1.0, (
                1.0,)),
            "lapse_rate": (0.0, 0.0, (
                0.0,)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0,)),
            "av_at_m": (0.0, 0.0, (
                0.0,)),
            "db_at_m": (5400000.0, 5400000.0, (
                5400000.0,)),
            "cv_at_m": (0.0, 0.0, (
                0.0,)),
        },
    },
    30: {"rows": 553, "months": (0, 138, 276, 414, 552),
        "result_cf": {
            "pols_if": (250.27125539903034, 1.0, (
                0.0, 0.6006325620506887, 0.4028064139653129, 0.28682032872056684,
                0.28326156763959615)),
            "premiums": (3040262.127128008, 180000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1129647.1317467096, 112964.71317467095, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (53711.027684668166, 266.6117824553082, (
                0.0, 70.78479280032224, 124.28442335216495, 258.74523059015735, 0.0)),
            "claims_lapse": (1050446.5850062263, 4339.435454759567, (
                0.0, 3139.826167405857, 2330.942135210138, 779.3009239005484, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (122078.29672739987, 30336.666666666668, (
                0.0, 223.36891248548167, 168.79777573024668, 134.0958640763529,
                74.61387546217239)),
            "claim_expenses": (110.56357428370883, 0.4610800058253733, (
                0.0, 0.1872613566146091, 0.29983265010245513, 0.4385561503894526, 0.0)),
            "commissions": (129205.24254256015, 72000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (775783.5362469745, 775783.5362469745, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-220720.2564008144, 702227.4582421251, (
                0.0, -3434.167134048276, -2624.324166942652, -1172.5805747174481,
                -74.61387546217239)),
        },
        "result_pols": {
            "pols_if": (250.27125539903034, 1.0, (
                0.0, 0.6006325620506887, 0.4028064139653129, 0.28682032872056684,
                0.28326156763959615)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (521.0669270800141, 1.0, (
                0.0, 0.9948214102826466, 0.9813596015399233, 0.9518249091528251,
                0.8452787215375336)),
            "pols_death": (0.022112714856741766, 9.221600116507466e-05, (
                0.0, 3.745227132292182e-05, 5.9966530020491026e-05, 8.771123007789052e-05,
                0.0)),
            "pols_lapse": (0.6946257175036614, 0.0056735978330478476, (
                0.0, 0.0016771572475740573, 0.001124666372157017, 0.00026417276361094717,
                0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.28326156763959615, 0.28326156763959615, (
                0.0, 0.0, 0.0, 0.0, 0.28326156763959615)),
            "mort_rate": (2.0241983103777947, 0.01596600036776866, (
                0.0, 0.000748, 0.001785, 0.0036634999999999997, 0.01596600036776866)),
            "mort_rate_mth": (0.1693676275598861, 0.0013403367831255064, (
                0.0, 6.235471349580468e-05, 0.00014887183505885027, 0.00030580548620506853,
                0.0013403367831255064)),
            "lapse_rate": (14.190000000000001, 0.066, (
                0.0, 0.033, 0.033, 0.011000000000000001, 0.0)),
            "lapse_rate_mth": (1.203995369672222, 0.0056737465539274945, (
                0.0, 0.0027924923467828044, 0.0027924923467828044, 0.0009213209362890495,
                0.0)),
            "av_at_m": (1414198919.0040202, 6240245.440809665, (
                0.0, 1856465.8897828287, 4143674.989488538, 6137068.370027989, 0.0)),
            "db_at_m": (1941300000.0, 5400000.0, (
                0.0, 1875000.0, 3945000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1280145579.8159065, 5400000.0, (
                0.0, 1856465.8897828287, 3945000.0, 5400000.0, 0.0)),
        },
    },
}
# END generated fingerprint: Annuity_JP_SEC


# ---------------------------------------------------------------------------
# Compiled (JPLIB-SEC-PLAN.md J2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_jp CI job, which sets JPLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_jp.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points, where the mortality caps
# bind at the terminal ages, the life form pays past its guarantee and point 5 commutes
# every policy, at the shipped References; these hold what is Annuity's own: the
# comparison on the splice grid, bit for bit, every module switched on and the loan at its
# cap in the 据置期間 among it, at the contract's longest covers, at the edges of the
# References' domains and of the tables' ranges, on histories of their own, on keys
# written as floats, on tables past the contract and on the mortality table moved whole;
# the loops and the readers at their edges; the 2-D caches as they are unpickled and the
# Python the formulas call; the refusals, and every state of S's read or refused as modelx
# reads or refuses it; the NaNs sent to a bound or a residual; the deepest calls on a
# 1 MiB stack; a Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _annuity_c4_also, the spec's c4_also,
# which the conventions' C4 passes on the committed points: the count at every timing and
# the claims at every kind and their total, ALL, in every month of the frame and the month
# after it, and the fund at every timing of every anniversary from d_0 to the end of cover
# (UKLIB-SEC-PLAN.md, M15).  TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row, which needs no compiler, holds it to
# the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (jp_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


def _compiled_case(build, dest, table=None, edits=None):
    """A directory where modelx and the compiled model read the same inputs
    (``jp_sec_support.compiled_case``); its model folder.

    Its SEC table is ``table``, by default the committed one, indexed by ``point_id``, and
    every other input is changed by ``edits``, as :func:`jp_sec_support.temp_inputs` takes
    them.
    """
    return compiled_case(build, dest, model_points=_committed() if table is None else table,
                         edits=edits)


# How many rows of a grid C4 compares at once, counting both processes, the pytest process
# and its child, which each hold a chunk at once (JPLIB-SEC-PLAN.md §4, *Decided at the
# reviews of M10, M4 and Term's pool*).  compiled_mismatches sweeps every row of its case
# in one modelx read and keeps every value of every row, in the parent and in the child,
# until it compares them.  An Annuity row runs at most 1,393 months, and its count, its
# claims and its survival cache a value a month, its fund three a year: a row of the
# splice's grid holds about as many as an LTC row.  Measured at M18, the splice grid's
# core, compared ten rows at a time, peaks inside a runner's 7 GB; the shard's peaks, the
# process tree's among them, are in the record.
C4_CHUNK = 10


def _chunked_mismatches(build, root, table, *, refs=None, edits=None, exact=None,
                        size=C4_CHUNK):
    """C4 on the rows of ``table``, ``size`` at a time: each chunk beside the build in a
    directory of its own under ``root``, its other inputs changed by ``edits``
    (:func:`_compiled_case`), compared under ``refs`` with the model's ``also``
    (``jp_sec_support.compiled_mismatches``), bit for bit where ``exact`` is True, and
    removed, and collected, before the next, so that no comparison holds more than a
    chunk's values.  The mismatches, each naming the chunk's first row."""
    found = []
    for start in range(0, len(table), size):
        case = _compiled_case(build, root / f"chunk{start}", table.iloc[start:start + size],
                              edits)
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs=refs, exact=exact, also=_annuity_c4_also)]
        shutil.rmtree(case.parent)
        gc.collect()
    return found


def _compiled_grid(tmp_path):
    """The splice grid this run selects, built from S as the splice builds it
    (:func:`spliced`, :func:`spliced_drawn`), each S closed and its points released before
    any comparison: ``[(tag, the generated SEC table indexed by point_id, the edits of its
    inputs)]``, the main pair's and the priced variant's, on its own pricing table."""
    grids = []
    for tag, s_table, edits, priced in (
            ("main", _s_table_with_variants(), SPLICED_EDITS, False),
            ("drawn", _priced_table(), PRICED_EDITS, True)):
        s = mx.read_model(temp_inputs(tmp_path / f"s_{tag}", model_path(TWIN),
                                      model_points=s_table, edits=edits),
                          name=_name(f"grid_s_{tag}"))
        try:
            derived = [(p, d) for _, p, d in _selected(SPLICES, CORE_SPLICES)
                       if (p in PRICED_VARIANTS) == priced]
            futures = () if priced else tuple(_selected(FUTURES, CORE_FUTURES))
            spec = dataclasses.replace(SPEC, derived=tuple(derived), future=futures,
                                       derived_refs={})
            table, companions = build_sec_table(spec, s)
        finally:
            _release_all(s)
            s.close()
            gc.collect()
        assert companions == {}
        grids.append((tag, table.set_index("point_id"), edits))
    return grids


# The row where the 契約者貸付 binds its cap in the 据置期間, a path no derived row of S's
# points can bind, the core's, as (row_kind, S point, source_mth): T2's seventh variant,
# drawn whole at anniversary 20 on its own pricing table (PRICED_VARIANTS).
BINDING_ROW = ("derived", 16, 252)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(sec_build,
                                                                             tmp_path):
    """C4 on the branches, bit for bit: compiled, every cell of the splice grid is
    modelx's, on every platform, as C2 holds the committed rows.

    The sample traces the committed points alone, and they leave branches untaken, which
    are typed all the same, because every branch of a cell returns the one type the
    others return (``sample_sec.py``).  What the compiled model computes on them is held
    here: the splice grid's rows, S's points and its variants as twins, restated in force
    at T2's months and issued later, under the splice's inputs, every module that ships
    off switched on in the tables (:data:`SWITCHED_ON`), which no committed row carries:
    the 契約者貸付, a declared dividend, the dynamic lapse and a partial commutation; the
    variants, the life form's APL in payout, a guarantee of five years and one of none,
    the female life form, the dynamic lapse at its cap and five instalments; and the
    seventh variant on its own pricing table, the loan drawn whole, at its cap in the
    据置期間 (:data:`BINDING_ROW`).  The grid is the one this run selects, the core by
    default and the full grid under ``JPLIB_SEC_FULL=1``, and the test carries no
    ``sec_full`` mark, since a skipped compile test fails the cython_jp job.  The grid's
    tables are generated first, each S released (:func:`_compiled_grid`); they then go
    beside the build :data:`C4_CHUNK` rows at a time, modelx sweeps every point fully, and
    the compiled model must agree at every argument modelx caches, bit for bit
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M13*; §6.9, *Record — M17*), with
    every raise and every ``Data`` array (``jp_sec_support.compiled_mismatches``).
    """
    build = sec_build(SEC)
    found, compared = [], set()
    for tag, table, edits in _compiled_grid(tmp_path / "grid"):
        compared |= set(zip(table["source_policy_id"], table["source_mth"]))
        found += [f"{tag}: {line}" for line in _chunked_mismatches(
            build, tmp_path / tag, table, edits=edits, exact=True)]
    _, s_point, month = BINDING_ROW
    assert (_policy_of(s_point), month) in compared, sorted(compared)[:5]
    assert not found, _mismatch_lines(found)


# The commutation's longest: the certain form from annuity_start_age_min, 50, to the female
# payout table's terminal age, 126, 76 instalments, ten premiums from 20 and a 据置期間 of
# 20 years, commuting 30% at the switch, so that its commuted value reads the factor of 76
# instalments, the furthest j spec_sec.py sizes for.  The 税制適格特約 is not claimed, its
# start below 60.
LONGEST_COMMUTED = {"premium_term_y": 10, "defer_gap_y": 20, "annuity_start_age": 50,
                    "payout_form": "certain", "payout_term_y": 76, "tax_rider": 0}


def _contract_extremes():
    """The rows at the contract's extremes: the longest covers of :func:`_longest_rows`,
    each form issued now and 120 months on, and :data:`LONGEST_COMMUTED`, S point 8's twin
    issued at 20 with every module on, under a label of its own."""
    rows, _ = _longest_rows()
    committed = _committed()
    twin = _label(committed, "twin", 8, 0)
    commuted = committed.loc[[twin]].assign(
        issue_age=YOUNGEST, **LONGEST_COMMUTED, **SWITCHED_ON,
        commute_rate=SWITCHED_COMMUTATION).set_axis([rows.index.max() + 1])
    return pd.concat([rows, commuted]).rename_axis("point_id")


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest covers, every cell compiled.

    The rows of :func:`_contract_extremes`: the female life form issued at 20 to her
    terminal age, 126, 1,273 months, and the certain form deferred to the deferral table's
    terminal age, each issued now and 120 months on, every module on; and the certain form
    from 50 to 126, commuting 30% of its 76 instalments.  They read every cache as far as
    ``spec_sec.py`` sizes it for: ``t`` to 1,394, the count the roll-forward reads in the
    month after the month after the 1,393-month frame, beside it the timings and the kinds
    at every code; ``s`` to 107, the anniversary after the last of the longest cover, the
    fund at its timings; ``u`` to 1,273, its policy months; ``x`` to 126, the payout
    table's terminal age, at which the rate is 1; and ``j`` to 76, the instalments a
    commutation gives up.  The reach is asserted in modelx first, each row released once
    read.  modelx then sweeps every row fully, and the compiled model must agree
    everywhere.  A cache one too small for the contract raises ``IndexError`` compiled
    where modelx reads on, and fails here, though the spec check passes it and the sample,
    which traces the committed points, passes no ``t`` past 1,106: this holds the caches
    to the contract, and not the contract to the sample.
    """
    build = sec_build(SEC)
    folder = _compiled_case(build, tmp_path / "extremes", _contract_extremes())
    model = mx.read_model(folder, name=_name("extremes"))
    limit = mx.get_recursion()
    mx.set_recursion(5000)
    try:
        reach = {"t": set(), "s": set(), "u": set(), "x": set(), "j": set()}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _annuity_c4_also(p)
            reach["t"] |= {args[0] for args in _cached_args(p.cells["pols_if_at"])}
            reach["s"] |= {args[0] for args in _cached_args(p.cells["av_pp_at"])}
            reach["u"] |= {args[0] for name in ("av_at_m", "db_at_m", "cv_at_m")
                           for args in _cached_args(p.cells[name])}
            reach["x"] |= {args[1] for args in _cached_args(p.cells["mort_rate_at_age"])}
            reach["j"] |= {args[0] for args in _cached_args(p.cells["commute_factor"])}
            del p
            _release(model, key, collect=True)
        top = {name: max(values) for name, values in reach.items()}
        assert top == {"t": 1394, "s": 107, "u": 1273, "x": 126, "j": 76}, top
    finally:
        mx.set_recursion(limit)
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, also=_annuity_c4_also)
    assert not found, _mismatch_lines(found)


def _histories(tmp_path):
    """The rows whose history the inputs they are projected under would not rebuild, as
    (case, the rows): the rows of :data:`HISTORY_ROWS`, read from S under
    :data:`HISTORY_PRICING` and point 8's dividend of :data:`HISTORY_DIVIDEND` by the
    generator and projected at the shipped tables (:class:`TestHistory`); and the
    balances :class:`TestHistory` writes into committed rows by hand, each under a label
    of its own: the anchor cell at 125 with its fund at 1.5 times its own, the APL point
    at 50 with its balance at half, the loan point at 241 with its loan at half, the life
    form at 245 with its survival at the switch at 0.95, the anchor cell at 431 with its
    B at 500,000 and the female certain point at 200 with its dividends at 1,000 yen.  S is
    closed, its points released, before the rows are returned.
    """
    points = _s_table().loc[sorted({p for p, _ in HISTORY_ROWS})]
    points = _set("div_rate", [8], HISTORY_DIVIDEND)(points)
    pricing = _then(*[_written("value", v, _key_is("item", k))
                      for k, v in HISTORY_PRICING.items()])
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=points,
                                  edits={PRICING: pricing}),
                      name=_name("histories_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=HISTORY_ROWS, future=(), derived_refs={})
        table, _ = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    table = table[table["row_kind"] == "derived"].set_index("point_id")
    assert len(table) == len(HISTORY_ROWS), list(table.index)
    committed = _committed()
    label = {key: _label(committed, "derived", *key)
             for key in ((1, 125), (7, 50), (8, 241), (4, 245), (1, 431), (2, 200))}
    written = [
        (label[1, 125], "av_pp_prev_anniv_init",
         1.5 * float(committed.at[label[1, 125], "av_pp_prev_anniv_init"])),
        (label[7, 50], "apl_bal_init", 0.5 * float(committed.at[label[7, 50],
                                                               "apl_bal_init"])),
        (label[8, 241], "loan_pp_init", 0.5 * float(committed.at[label[8, 241],
                                                                "loan_pp_init"])),
        (label[4, 245], "surv_to_payout_init", 0.95),
        (label[1, 431], "annuity_amount_pp_init", 500000.0),
        (label[2, 200], "div_acc_pp_init", 1000.0)]
    rows = []
    for n, (row, column, value) in enumerate(written):
        edited = _set(column, [row], value)(committed).loc[[row]]
        edited.index = pd.Index([201 + n], name="point_id")
        rows.append(edited)
    return [("the history rows", table), ("the balances written by hand", pd.concat(rows))]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_histories_of_their_own(
        sec_build, tmp_path):
    """C4 on history the inputs a row is projected under would not rebuild, each cell
    compiled as in modelx (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §4, *Decided at the
    review of M5*).

    A row opens on the basis and the balances its columns hold, whatever the pricing table
    it is projected under would have given: the rows of :data:`HISTORY_ROWS`, read from S
    under the cohort's rates before the 2025 revision and a declared dividend of 0.5%, and
    projected at the shipped rates; and the balances written by hand into committed rows,
    the fund, the APL's balance, the loan, the survival at the switch, B and the
    dividends, each a value no S run reaches (:func:`_histories`).  Each set goes beside
    the build, and the compiled model must agree with modelx everywhere, each check's
    verdict among it.
    """
    build = sec_build(SEC)
    found = []
    for n, (case, rows) in enumerate(_histories(tmp_path / "s")):
        folder = _compiled_case(build, tmp_path / f"history{n}", rows)
        found += [f"{case}: {line}" for line in compiled_mismatches(
            build, folder, also=_annuity_c4_also)]
        shutil.rmtree(folder.parent)
    assert not found, _mismatch_lines(found)


def _interface_edges():
    """The committed table at the edges of the in-force interface
    (:func:`test_the_edges_of_the_in_force_interface_are_accepted`): a count of 0 issued
    at and after the valuation date, the months written as floats, a policy issued 120
    months on, the flags written as ``True`` and ``False``, an annuitant who has died
    inside the guarantee, and the contract's edges, an issue age of 20 and of 55, a start
    of 50, a guarantee and a certain period to the payout table's terminal age, a start at
    the deferral table's terminal age, a 死亡給付金 ratio and a commutation of 0, and a
    据置期間 of 0."""
    committed = _committed()
    future = _label(committed, "future", 8, -13)
    dead = _label(committed, "derived", 4, 245)
    flags = ("tax_rider", "apl_on", "loan_on")
    table = _set("policy_count", [1, future], 0.0)(committed.copy())
    table = table.assign(duration_mth=table["duration_mth"].astype(float))
    table = _set("duration_mth", [future], -120.0)(table)
    table = table.assign(**{f: table[f].astype(bool) for f in flags})
    table = _set("lives_if_init", [dead], 0.0)(table)
    edges = {2: {"issue_age": 20, "premium_term_y": 40, "defer_gap_y": 5},
             3: {"issue_age": 55, "premium_term_y": 10, "defer_gap_y": 0},
             5: {"issue_age": 40, "premium_term_y": 10, "defer_gap_y": 0,
                 "annuity_start_age": 50, "tax_rider": False},
             4: {"guar_term_y": 52, "db_ratio": 0.0},
             6: {"payout_term_y": 57, "commute_rate": 0.0},
             9: {"defer_gap_y": 49, "annuity_start_age": 109, "guar_term_y": 13}}
    for point, columns in edges.items():
        for column, value in columns.items():
            table = _set(column, [point], value)(table)
    for point in (2, 3):
        x, m, d = (table.at[point, c] for c in ("issue_age", "premium_term_y",
                                                  "defer_gap_y"))
        table = _set("annuity_start_age", [point], int(x) + int(m) + int(d))(table)
    return table


def _domain_cases(tmp_path):
    """Each set of inputs at the edges of the domains that the frame accepts, as (case,
    the rows, the edits of the other inputs).

    The committed table at the edges of the in-force interface, every bound at the edge a
    point reaches (:func:`_interface_edges`); each payout best-estimate factor of
    :data:`LEFT_AT_END`, below 1, at which the terminal age's rate is below 1 and lives are
    left at the frame's end, on the life form's twin and its row restated at S month
    1,104, read from S at the factor by the generator, as the lives' test at the frame's
    end reads them; the anchors and the rate at the edge of the graduation check's domain
    (:data:`DOMAIN_EDGE`), on the twins that read them; each of B's quotients of
    :data:`ROUNDED`, below 0 and past ``2**63``; the edges of the zero divisors ``Data``
    refuses (:data:`DIVISOR_EDGES`), on the twin that reads each; and the tables at the
    edges of the ranges ``Data`` holds, every item at its edge (:func:`_range_edges`).
    Each S is closed, its points released, before the rows are returned.
    """
    committed = _committed()
    cases = [("the in-force interface's edges", _interface_edges(), None)]
    for factor in LEFT_AT_END:
        edits = {**SPLICED_EDITS, PRICING: _payout_factor(factor)}
        s = mx.read_model(temp_inputs(tmp_path / f"s{factor}", model_path(TWIN),
                                      model_points=_s_table().loc[[9]], edits=edits),
                          name=_name("domain_s"))
        try:
            spec = dataclasses.replace(SPEC, derived=((9, 1104),), future=(),
                                       derived_refs={})
            table, _ = build_sec_table(spec, s)
        finally:
            _release_all(s)
            s.close()
        cases.append((f"lives left at the frame's end, mort_be_factor_payout at {factor}",
                      table.set_index("point_id"), edits))
    twins = [_label(committed, "twin", p, 0) for p in (1, 9)]
    cases.append(("the graduation check's domain at its edge", committed.loc[twins],
                  DOMAIN_EDGE))
    for case, edits, edit, s_point in ROUNDED:
        table = edit(committed) if edit is not None else committed
        cases.append((f"B at {case}", table.loc[[_label(committed, "twin", s_point, 0)]],
                      edits))
    for case, edits, edit, s_point, _ in DIVISOR_EDGES:
        table = edit(committed) if edit is not None else committed
        cases.append((f"a zero divisor's edge, {case}",
                      table.loc[[_label(committed, "twin", s_point, 0)]], edits))
    cases.append(("each range Data holds at its edge", *_range_edges()))
    return cases


def _range_edges():
    """The committed table and the assumption tables at the edges of the ranges ``Data``
    holds, as :func:`test_each_range_data_holds_is_read_at_its_edge` writes them, but the
    rounding step, which at the least float above 0 takes B's quotient past the floats, a
    raise the compiled refusal test holds (:data:`RAISED_IN_PYTHON`): ``(table, edits)``."""
    committed = _committed()
    life = _label(committed, "derived", 4, 245)
    least = _held(math.nextafter(0.0, 1.0), 1.0)
    at_edges = {(6, "db_ratio"): 0.0, (3, "commute_rate"): 1.0, (2, "div_rate"): 0.0,
                (10, "int_rate_defer"): 0.0, (2, "int_rate_payout"): 0.0,
                (8, "loan_rate"): 0.0, (1, "premium_pp"): least,
                (_label(committed, "derived", 7, 30), "apl_bal_init"): 0.0,
                (_label(committed, "derived", 8, 425), "loan_pp_init"): 0.0,
                (_label(committed, "derived", 2, 200), "div_acc_pp_init"): 0.0,
                (_label(committed, "derived", 1, 431), "annuity_amount_pp_init"): 0.0,
                (_label(committed, "derived", 9, 430), "lives_if_init"): 0.0,
                (_label(committed, "derived", 9, 430), "surv_to_payout_init"): 1.0,
                (life, "lives_if_init"): float(committed.at[life, "surv_to_payout_init"])}
    table = _then(*[_set(c, [p], v) for (p, c), v in at_edges.items()])(committed)
    pricing = {"expense_loading": 1.0, "annuitisation_charge": 0.0, "surr_charge_years": 1,
               "surr_charge_prems": 0.0, "mort_be_factor_defer": 0.0,
               "mort_be_factor_payout": 0.0, "div_int_rate": 0.0, "apl_rate": 0.0,
               "loan_draw_frac": 1.0, "loan_draw_year": 0, "lapse_dyn_phi": 0.0,
               "lapse_dyn_cap": 1.0, "commute_int_rate": least}
    expense = {"expense_acq": 0.0, "comm_init_rate": 0.0, "comm_renewal_rate": 0.0,
               "expense_maint_defer": 0.0, "expense_maint_payout": 0.0,
               "expense_claim": 0.0}
    edits = {
        MORT: _written("mort_rate", 0.0, _death_row("M", 31)),
        ANCHOR: _written("omega_age", 123, _anchors("annuity_payout_2007", "M")),
        LAPSE: _then(_written("lapse_rate", 0.0, _segment("premium_paying", 1)),
                     _written("lapse_rate", 1.0, _segment("premium_paying", 2))),
        PRICING: _then(*[_written("value", v, _key_is("item", k))
                         for k, v in pricing.items()]),
        EXPENSE: _then(*[_written("value", v, _key_is("item", k))
                         for k, v in expense.items()]),
        COMMUTE: _written("factor", 0.0, _key_is("remaining_years", 1)),
    }
    return table, edits


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_domains_edges(
        sec_build, tmp_path):
    """C4 at the edges of the domains the frame accepts, compiled as in modelx, the lives
    left at the frame's end below the shipped payout factor among them (JPLIB-SEC-PLAN.md
    §4, *Decided at the review of M13*).

    Each bound is a Reference that ``proj_len()`` holds a point to, and the edges it
    accepts take the cells where no committed row takes them: an issue age of 20 and of
    55, a start of 50, a guarantee and a certain period to the payout table's terminal
    age, and a start at the deferral table's, beside the in-force interface's own edges
    (:func:`_interface_edges`).  Below the shipped payout factor, which its domain
    accepts, the terminal age's rate is below 1, and the frame leaves lives in force at
    its end, as ``Annuity_JP_S`` does: the count, the deaths and the survival of the last
    month, and the count carried out of it, all above 0 (:data:`LEFT_AT_END`).  The
    graduation check's domain at its edge (:data:`DOMAIN_EDGE`); B's quotient below 0 and
    past ``2**63``, where it must be S's whole part in floats bit for bit, and not a
    floor's or a C integer's (:data:`ROUNDED`); the edge of each zero divisor ``Data``
    refuses, where ``Annuity_JP_S`` runs, the survival to the switch below ``2**-52``
    among them (:data:`DIVISOR_EDGES`); and every range ``Data`` holds at its edge
    (:func:`_range_edges`).  Each case of :func:`_domain_cases` goes beside the build, and
    the compiled model must agree with modelx everywhere, what the frame leaves at its end
    among it, every value bit for bit.
    """
    build = sec_build(SEC)
    cases = _domain_cases(tmp_path / "s")
    assert len(cases) == 3 + len(LEFT_AT_END) + len(ROUNDED) + len(DIVISOR_EDGES), [
        c for c, *_ in cases]
    found = []
    for n, (case, rows, edits) in enumerate(cases):
        folder = _compiled_case(build, tmp_path / f"edge{n}", rows, edits)
        found += [f"{case}: {line}" for line in compiled_mismatches(
            build, folder, exact=True, also=_annuity_c4_also)]
        shutil.rmtree(folder.parent)
    assert not found, _mismatch_lines(found)


# Each assumption table's numeric keys, written as floats by the compiled float-key test,
# as the float-key test writes them (test_a_key_written_as_a_float_reads_as_annuity_jp_s_
# reads_it).
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              ANCHOR: lambda t: t.assign(age=t["age"].astype(float),
                                         omega_age=t["omega_age"].astype(float)),
              LAPSE: lambda t: t.assign(from_year=t["from_year"].astype(float)),
              COMMUTE: lambda t: t.assign(remaining_years=t["remaining_years"]
                                          .astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 65.0 as 65, as modelx does.

    The committed table with its labels written ``1.0`` to ``30.0`` and its whole columns
    and flags as floats (:data:`WHOLE_COLUMNS`), and each assumption table's keys as
    floats (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first, in seconds,
    modelx's ``Data`` on the floats is held to its ``Data`` on the same rows as written:
    every array of the same dtype and values, and every number of the same type and value,
    ``fund_unknown``'s NaN a NaN, so that a key read as a float fails here, naming its
    cell, and not in the compiled sweep.  Then, a chunk at a time
    (:func:`_chunked_mismatches`), modelx sweeps every point, and the compiled model must
    agree everywhere, every ``Data`` array included, in dtype and shape.
    """
    build = sec_build(SEC)
    rows = _committed()
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows), name=_name("ints"))
    floats = rows.assign(**{c: rows[c].astype(float) for c in WHOLE_COLUMNS})
    floats.index = pd.Index(rows.index.astype(float), name="point_id")
    folder = _compiled_case(build, tmp_path / "floats", floats, FLOAT_KEYS)
    written = pd.read_csv(folder.parent / TABLE)
    assert all(written[c].dtype == float for c in ("point_id", *WHOLE_COLUMNS))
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
            elif type(got) is not type(want) or not (got == want
                                                     or (got != got and want != want)):
                apart.append(f"{name}: {got!r}, not {want!r}")
        assert not apart, apart
    finally:
        _release_all(model)
        model.close()
        _release_all(as_written)
        as_written.close()
    found = _chunked_mismatches(build, tmp_path / "chunks", floats, edits=FLOAT_KEYS)
    assert not found, _mismatch_lines(found)


# Where the tables past the contract carry each table: the mortality rows to age 0, each
# (table, sex) at its first rate below it, and the death-cover anchors from age 0, at the
# rate of their first; a lapse step from year 40 in the premium-paying segment, at year
# 10's rate, past every premium term the contract issues; and the commutation factors to
# 20 instalments, each past 14 the last factor plus as many tenths as it is past it.
PAST_LAPSE_YEAR = 40
PAST_COMMUTE_LAST = 20


def _tables_past_the_contract(table, file):
    """Each assumption table reshaped past what the contract reads, its rows out of order,
    an edit of ``file``.

    The mortality table from age 0, each table's and sex's ages below its first at its
    first age's rate, and the death-cover anchors from age 0 at their first anchor's rate,
    since ``Data`` asks them to hold the table's first age (``Data.omega_ages``, rule 9);
    the lapse table with a premium-paying step from year :data:`PAST_LAPSE_YEAR`, at year
    10's rate; and the commutation factors to :data:`PAST_COMMUTE_LAST` instalments.  Each
    table's rows the added ones first, then the rest in reverse, and the pricing and
    expense tables reversed.
    """
    if file == MORT:
        parts = []
        for (name, sex), rows in table.groupby(["table", "sex"], sort=False):
            first = int(rows["age"].min())
            parts += [rows[rows["age"] == first].assign(age=a) for a in range(first)]
        return pd.concat([*parts, table.iloc[::-1]], ignore_index=True)
    if file == ANCHOR:
        cover = table[table["table"] == "death_cover_2018"]
        firsts = cover.loc[cover.groupby("sex", sort=False)["age"].idxmin()]
        return pd.concat([firsts.assign(age=0), table.iloc[::-1]], ignore_index=True)
    if file == LAPSE:
        last = table[(table["segment"] == "premium_paying") & (table["from_year"] == 10)]
        return pd.concat([last.assign(from_year=PAST_LAPSE_YEAR), table.iloc[::-1]],
                         ignore_index=True)
    if file == COMMUTE:
        last = table[table["remaining_years"] == 14]
        factor = float(last["factor"].iloc[0])
        added = [last.assign(remaining_years=j, factor=factor + 0.1 * (j - 14))
                 for j in range(PAST_COMMUTE_LAST, 14, -1)]
        return pd.concat([*added, table.iloc[::-1]], ignore_index=True)
    return table.iloc[::-1].reset_index(drop=True)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_tables_past_the_contract(
        sec_build, tmp_path):
    """C4 where the assumption tables' keys lie past what the contract reads, and in any
    order: each table's lookup reads the table's own extent, not a cache, and each array
    is built from its table sorted by its key (JPLIB-SEC-PLAN.md §4, *Settled by Term's C
    step* and *Decided at the review of M8*; §6.9, *C*).

    The mortality table from age 0, so that each array is held from age 0 by the table
    and as wide as the table it holds, and the death-cover anchors from age 0, one more
    each; a lapse step from year 40, which no premium term reaches, so that every
    premium-paying year from 10 reads year 10's rate as before and the step vector is one
    longer; and the commutation factors to 20 instalments, so that the factor of 15 to 20
    is the table's and not the implied annuity's; each table's rows added first and the
    rest in reverse, the pricing and expense tables reversed, and the model point table in
    reverse too (:func:`_tables_past_the_contract`).  No key a file gives sizes a cache:
    the arrays are ``Data``'s, read by their positions.  The committed points go beside
    the build with those tables, and the compiled model must agree with modelx
    everywhere, every ``Data`` array, its padding among it, included.
    """
    build = sec_build(SEC)
    edits = {file: (lambda t, f=file: _tables_past_the_contract(t, f))
             for file in (MORT, ANCHOR, LAPSE, PRICING, EXPENSE, COMMUTE)}
    turned = _committed().iloc[::-1]
    folder = _compiled_case(build, tmp_path / "past", turned, edits)
    model = mx.read_model(folder, name=_name("past"))
    try:
        data = model.Data
        facts = (list(data.mort_age_first()), data.commute_last_year(),
                 list(data.lapse_step_years()), list(data.model_point_table().index[:2]))
        assert facts == ([0, 0, 0, 0], PAST_COMMUTE_LAST, [0, 1, 2, 3, 10, PAST_LAPSE_YEAR],
                         [30, 29]), facts
    finally:
        _release_all(model)
        model.close()
    shutil.rmtree(folder.parent)
    found = _chunked_mismatches(build, tmp_path / "chunks", turned, edits=edits)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_mortality_array_is_held_from_the_table_s_first_age(sec_build,
                                                                         tmp_path):
    """Compiled, ``Data.mort_table_array()`` asked directly on the table moved whole by
    ``2**40`` is modelx's, the shipped table's array, and ``Data.mort_age_first()`` the
    shipped first ages moved, where an array padded from age 0 would ask for 16 TiB
    (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`): both read in a
    child, each space's class from an extension module.  Modelx's are read from the
    shipped model read afresh, no point swept, and closed: ``sec_model`` would sweep the
    committed model for them and hold it to the module's end.  And the first point's
    ``proj_len`` and ``result_cf`` on the moved table, asked in the same child, raise
    modelx's error with modelx's words, ``Data``'s refusal of the anchor table's terminal
    age, whole (:data:`MOVED_REFUSAL`), modelx's read from the moved table afresh and
    closed.  The point is asked at its position, ``Projection[0]``, a table ``Data``
    refuses having no keys to give.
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
        kind, first = got["data"]["mort_age_first"]
        assert kind == "ok", first
        np.testing.assert_array_equal(first, shipped.mort_age_first() + MOVED_AGES)
        kind, array = got["data"]["mort_table_array"]
        assert kind == "ok", array
        np.testing.assert_array_equal(array, shipped.mort_table_array())
    finally:
        _release_all(model)
        model.close()
    moved = mx.read_model(folder, name=_name("moved_mortality"))
    try:
        p = moved.Projection[0]
        want = [_did(p.proj_len), _did(p.result_cf)]
    finally:
        _release_all(moved)
        moved.close()
    assert want == [("raised", f"ValueError: {MOVED_REFUSAL}")] * 2, want
    assert got["values"][0] == want, got["values"]


# The twins whose commutation reads the factor table at its last key, 14, and past it, 15,
# the implied annuity's: S point 2's, the female certain point, at 14 and 15 instalments,
# commuting 30% at the switch, each under a label of its own, as (label, payout_term_y).
COMMUTED_EDGES = ((41, 14), (42, 15))


def _commuted_edges():
    """The rows of :data:`COMMUTED_EDGES`, each S point 2's twin with its instalments and
    a commutation of :data:`SWITCHED_COMMUTATION`."""
    committed = _committed()
    twin = committed.loc[[_label(committed, "twin", 2, 0)]]
    rows = []
    for label, years in COMMUTED_EDGES:
        row = twin.assign(payout_term_y=years, commute_rate=SWITCHED_COMMUTATION)
        row.index = pd.Index([label], name="point_id")
        rows.append(row)
    return pd.concat(rows)


# The mortality reader asked directly at each table's edges, on the twin of a point of
# each sex, as (S point, table, ages): below the table's first age, a refusal naming the
# point; at its first age, at its last below ω, at ω and past ω, 1; the female payout
# table's past ω, 127, is past the cache, the compiled model's alone to refuse
# (COMPILED_ONLY).
READER_EDGES = ((1, "DEATH_COVER_2018", (17, 18, 108, 109, 110)),
                (2, "DEATH_COVER_2018", (17, 18, 112, 113, 114)),
                (1, "ANNUITY_PAYOUT_2007", (49, 50, 121, 122, 123)),
                (2, "ANNUITY_PAYOUT_2007", (49, 50, 125, 126)))


@pytest.mark.cython
def test_the_compiled_loops_and_readers_hold_at_their_edges(sec_build, tmp_path):
    """C4 where a compiled loop or reader's edges show, each edge asserted in modelx first
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).

    * The commutation factors' reader at the table's last key, 14, and past it, 15, the
      implied annuity's, on S point 2's twin at 14 and 15 instalments, commuting 30%
      (:data:`COMMUTED_EDGES`).
    * The lapse steps' reader at the last step, year 10, and past it, on the anchor
      cell's twin, which pays premiums for 30 years: years 9, 10 and 11 read steps 3, 10
      and 10.
    * The edges of the payout, the deferral and the loan: the guarantee's last
      instalment and the first month after it on the life form's twin, its count
      guaranteed through the first and read from the survival from the second; the
      certain form's last instalment on the anchor cell's twin, and no instalment after
      it; the deferral's last premium on the anchor cell's twin, at anniversary 29, and
      none at 30; the loan's draw anniversary on the loan point's twin, no balance before
      20 and a balance from it; and the first payout year's interpolation on the anchor
      cell's twin, the fund falling from ``V(35)`` to 0 through the year of the switch.
    The rows go beside the build in one case, and the compiled model must agree with
    modelx at every argument modelx caches, each loop's every iteration among them.  And
    the mortality reader is asked directly at each table's edges, for each sex, in a child
    of the compiled model (:data:`READER_EDGES`): below the first age it refuses, naming
    the point, at the first age and below ω it reads the array, and from ω it is 1,
    without a read, each as modelx gives it.
    """
    build = sec_build(SEC)
    committed = _committed()
    twins = {p: _label(committed, "twin", p, 0) for p in (1, 2, 8, 9)}
    rows = pd.concat([committed.loc[list(twins.values())], _commuted_edges()])
    folder = _compiled_case(build, tmp_path / "edges", rows)
    model = mx.read_model(folder, name=_name("edges"))
    calls, want = {}, {}
    try:
        for label, years in COMMUTED_EDGES:
            p = _point(model, label)
            p.commute_value_pp()
            assert set(_cached_args(p.cells["commute_factor"])) == {(years,)}, label
        assert model.Data.commute_last_year() == 14
        anchor, life, loan = (_point(model, twins[p]) for p in (1, 9, 8))
        assert [anchor.lapse_rate_base(12 * y) for y in (9, 10, 11)] == [
            float(model.Data.lapse_step_rates()[k]) for k in (3, 4, 4)]
        n = anchor.annuitisation_t()
        last = n + 12 * (anchor.payout_term_y() - 1)
        assert anchor.claims(last, _code(anchor, "ANNUITY")) > 0.0
        assert anchor.claims(last + 12, _code(anchor, "ANNUITY")) == 0.0
        paid = 12 * (anchor.premium_term_y() - 1)
        assert anchor.premiums(paid) > 0.0 == anchor.premiums(paid + 12)
        assert anchor.av_at_m(n) == anchor.av_pp(anchor.annuitisation_y()) > 0.0
        assert 0.0 < anchor.av_at_m(n + 11) < anchor.av_at_m(n + 1)
        assert anchor.av_pp(anchor.annuitisation_y() + 1) == 0.0
        start = life.annuitisation_t()
        end = start + 12 * life.guar_term_y()
        assert life.pols_if(start + 1) == life.pols_if(end - 1) > life.pols_if(end + 1)
        draw = model.Data.loan_draw_year()
        assert loan.loan_pp(draw - 1) == 0.0 < loan.loan_pp(draw)
        for s_point, table, ages in READER_EDGES:
            key = _key(model, twins[s_point])
            p = projection(model, key)
            code = _code(p, table)
            calls[key] = [("mort_rate_at_age", (code, x)) for x in ages]
            want[key] = [_did(lambda: p.mort_rate_at_age(code, x)) for x in ages]
            omega = p.omega_age(code)
            assert [d[0] for d in want[key]] == ["raised", *["ok"] * (len(ages) - 1)]
            assert [d[1] for d in want[key]][ages.index(omega):] == [1.0] * (
                len(ages) - ages.index(omega)), (s_point, table)
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, also=_annuity_c4_also)
    assert not found, _mismatch_lines(found)
    got = run_compiled(folder.parent, build.package.name, {"refs": {}, "calls": calls})
    assert got["exit"] == 0, got["stderr"]
    assert all(got["compiled"].values()), got["compiled"]
    apart = [f"{key}: {cell}{args}: compiled {have}, modelx {did}"
             for key in calls
             for (cell, args), have, did in zip(calls[key], got["values"][key], want[key],
                                                strict=True)
             if have != did]
    assert not apart, apart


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
    count's cache of the timings and the claims' cache of the kinds, both 1,395 months
    long, take one inner width, the seven codes of the timings, and why the fund's, 108
    anniversaries long, takes it too, and the three caches of a table, the rate at an age,
    the graduated rate and the Makeham coefficients, 2 tables long, take the ages' 127
    (§6.9, *C*).  Were two widths of one outer size apart, a cache would be read into a
    temporary of another's shape: gcc and clang refuse the build under
    ``-Werror=incompatible-pointer-types``, which the library's ``build_sec_cy.py`` passes
    on Linux and macOS, and the spec test holds the sizes, but MSVC, on the ``cython_jp``
    job's Windows legs, only warns, and the build would write past the narrower array.  So
    this reads the generated C, which Cython writes alike for every compiler: in
    ``__pyx_unpickle__c_Projection__set_state``, every 2-D member of the compiled
    ``Projection``'s struct, values and flags, the caches ``spec_sec.py`` sizes in two
    dimensions among them, at its sizes (:func:`_two_d_caches`), is read through a 2-D
    temporary declared with the member's own shape, by a converter of that width called
    with that length (:func:`_unpickle_faults`), and no temporary serves two shapes, so
    that a 2-D cache added later is held too.  A layout this cannot read fails here,
    rather than passing unread.
    """
    build = sec_build(SEC)
    caches = _two_d_caches()
    assert caches == {"pols_if_at": (1395, 7), "av_pp_at": (108, 7),
                      "mort_rate_at_age": (2, 127), "claims": (1395, 7),
                      "makeham_coeff": (2, 127), "mort_rate_graduated": (2, 127)}, caches
    source = (build.package / "_mx_classes.c").read_text(encoding="utf-8", errors="replace")
    found = _unpickle_faults(source, caches)
    assert not found, found


_C_MEMBER = re.compile(r"__pyx_v_self->(\w+)")
_C_METHOD_CALL = re.compile(
    r"__pyx_callargs\[\d+\] = \{(__pyx_t_\d+)\b[^}]*\};\s*__pyx_t_\d+ = "
    r"__Pyx_PyObject_FastCallMethod\(\(PyObject\*\)__pyx_mstate_global->__pyx_n_u_(\w+),")
_C_SET_FROM_MEMBER = re.compile(r"__pyx_t_\d+ = __pyx_v_self->(\w+);")
_C_ARITHMETIC = re.compile(
    r"\b((?:__Pyx_)?PyNumber_\w+|__Pyx_Py(?:Float|Int)_\w+?(?:CObj|ObjC))\(")


def _python_in_formulas(source, modules, admitted, reporting):
    """Where the generated C ``source`` runs Python in a ``Projection`` formula outside
    ``reporting`` that C3 does not look for, a line each; and the module functions each
    formula calls, ``{cell: {"math.exp", ...}}``.

    A formula reads a module Reference of ``Projection``, ``modules`` ``{name: module}``,
    as the Space's member, ``__pyx_v_self->math``, into a temporary, and calls its
    function as a method of it, by the function's interned name, ``__pyx_n_u_exp``, the
    temporary the first of the call's arguments: each function so called must be one the
    registry's ``"python_calls"``, ``admitted`` ``{cell: ("math.exp", ...)}``, admits in
    that cell, and a formula that reads a module must call one.  A method of another
    object is not the module's, though its name be: the power guard's ``float.__pow__``,
    whose interned name is ``__pyx_n_u_pow``, is called on ``PyFloat_Type``.  And no
    formula may compute on a Python object, by ``PyNumber_Add``, ``PyNumber_Float`` or a
    helper of Cython's mixing a Python number with a C one, ``__Pyx_PyFloat_AddCObj``: an
    admitted call's result is a C double at once, as ``float(...)`` makes it.
    """
    found, looked_up = [], {}
    for match in _C_FORMULA.finditer(source):
        cell, body = match.group(1), match.group(2)
        if cell in reporting:
            continue
        calls = {}
        for call in _C_METHOD_CALL.finditer(body):
            receiver, name = call.group(1), call.group(2)
            last = body.rfind(f"{receiver} = ", 0, call.start())
            member = _C_SET_FROM_MEMBER.match(body, last) if last >= 0 else None
            if member is not None:
                calls.setdefault(member.group(1), set()).add(name)
        for module in sorted(set(_C_MEMBER.findall(body)) & set(modules)):
            names = {f"{module}.{name}" for name in calls.get(module, ())}
            looked_up.setdefault(cell, set()).update(names)
            unadmitted = sorted(names - set(admitted.get(cell, ())))
            if unadmitted or not names:
                found.append(f"Projection.{cell} reads the module {module} and calls "
                             f"{', '.join(unadmitted) or 'no function of it'}, which its "
                             f"python_calls do not admit")
        computed = sorted(set(_C_ARITHMETIC.findall(body)))
        if computed:
            found.append(f"Projection.{cell} computes on a Python object: "
                         f"{', '.join(computed)}")
    return found, looked_up


@pytest.mark.cython
def test_the_compiled_projection_calls_python_in_the_graduation_alone(sec_build):
    """Compiled, ``makeham_coeff`` and ``mort_rate_graduated`` alone call Python's
    ``math``, and only as ``float(...)``, as the registry's ``"python_calls"`` admits them
    (R16; JPLIB-SEC-PLAN.md §4, *Decided at the review of M14*, item 1).

    The graduated rate stays a formula of its age in its cell, as ``Annuity_JP_S`` has it,
    with no table to hold: ``makeham_coeff`` takes the payout anchors' logs,
    ``math.log``, and ``mort_rate_graduated`` the Makeham law's and the log-linear
    interpolation's, ``math.log`` and ``math.exp``, and rounds the rate to five places by
    the builtin ``round``, which C3 holds by name.  C5 holds the formulas' source to the
    admission (``_admitted_call``); C3, which reads the generated C, faults a Python
    builtin a cell calls and a Python object a cell keeps as a local, but not a module's
    function, which a formula reaches through the Space's member and calls by name, its
    locals C doubles all the same (USLIB-SEC-PLAN.md §7.8, *C3 on module calls*,
    deferred).  Nor the call's result taken unconverted: ``1.0 + math.exp(...)`` adds in
    Python, through temporaries C3 does not read.  So this reads the generated C
    (:func:`_python_in_formulas`): outside the reporting cells, the formulas that read a
    module Reference of ``Projection`` and the functions they call on it are exactly what
    the registry admits of the module, and no formula computes on a Python object.
    A layout this cannot read fails here, rather than passing unread, since the two cells'
    calls must be found.
    """
    build = sec_build(SEC)
    model = mx.read_model(model_path(SEC), name=_name("calls"))
    try:
        proj = model.Projection
        reporting = reporting_cells(SEC, proj)
        modules = {name: value for name, value in proj.refs.items()
                   if isinstance(value, types.ModuleType) and not name.startswith("_")}
    finally:
        _release_all(model)
        model.close()
    admitted = meta(SEC)["python_calls"]
    assert admitted == {"makeham_coeff": ("math.log",),
                        "mort_rate_graduated": ("math.exp", "math.log", "round")}, admitted
    assert sorted(modules) == ["math", "pd"], sorted(modules)
    source = (build.package / "_mx_classes.c").read_text(encoding="utf-8", errors="replace")
    found, looked_up = _python_in_formulas(source, modules, admitted, reporting)
    assert not found, found
    assert looked_up == {"makeham_coeff": {"math.log"},
                         "mort_rate_graduated": {"math.exp", "math.log"}}, looked_up


# The graduated rate at a half of its fifth decimal.  No interpolated rate of the shipped
# anchors comes nearer such a half than 9.1e-5 of a unit in the fifth place, so the shipped
# tables cannot tell S's round(rate, 5) from a half-up in C's arithmetic,
# round(float(int(rate * 1e5 + 0.5)) / 1e5, 5) or its cast taken in doubles.  Each rate
# here, written over every death-cover rate below 1 (_flat), makes the log-linear rate
# between two anchors exp(log(r)), 0x1.7635e74299d88p-9 and 0x1.9862f5989df11p-2, each
# just below the half: round gives 0.00285 and 0.39881, a half-up 0.00286 and 0.39882.
FLAT_RATES = (0.002855, 0.398815)


def _flat(rate):
    """The edits writing ``rate`` over every death-cover rate below 1: in the mortality
    table, whose rates at the anchor ages the interpolation reads, and in the anchor
    table.  The terminal age's rate of 1 stays, which ``mort_rate_at_age`` takes there."""
    def below_1(table):
        return ((table["table"] == "death_cover_2018")
                & (pd.to_numeric(table["mort_rate"]) < 1.0))
    return {MORT: _written("mort_rate", rate, below_1),
            ANCHOR: _written("mort_rate", rate, below_1)}


def _flat_s(root, rate):
    """``Annuity_JP_S``'s graduated death-cover rate on :func:`_flat`'s tables at ``rate``,
    ``{s_point: {age: rate}}``, on S points 1 and 2, a man and a woman, at every age from
    the sex's first anchor to its last."""
    s = mx.read_model(temp_inputs(root, model_path(TWIN), edits=_flat(rate)),
                      name=_name("flat_s"))
    try:
        values = {}
        for s_point in (1, 2):
            sp = _point(s, s_point)
            anchors = sp.mort_anchor_ages("death_cover_2018")
            values[s_point] = {x: float(sp.mort_rate_graduated("death_cover_2018", x))
                               for x in range(anchors[0], anchors[-1] + 1)}
    finally:
        _release_all(s)
        s.close()
    return values


def _at_the_half(rate, values):
    """How many of ``values``, :func:`_flat_s`'s for ``rate``, are its rate at the half,
    each sex's: every age between two anchors below the terminal one; and that a half-up
    would part from them."""
    at = math.exp(math.log(rate))
    assert round(at, 5) != float(int(at * 1e5 + 0.5)) / 1e5, rate
    return [sum(value == round(at, 5) for value in ages.values())
            for ages in values.values()]


@pytest.mark.cython
def test_the_compiled_graduated_rate_is_s_at_a_fifth_decimal_half(sec_build, tmp_path):
    """Compiled, ``mort_rate_graduated`` is ``Annuity_JP_S``'s at every age of the
    death-cover tables flat at :data:`FLAT_RATES`, by ``float.hex``, held against S.

    The C of the builtin ``round`` is Python's own (C3; the graduation's generated-C test
    above), which no shipped age tells from a half-up in C's arithmetic.  On the death-cover
    table's every rate below 1 written at 0.002855, and then at 0.398815, the log-linear
    rate between two anchors lands just below a half of its fifth decimal, 64 ages of the
    man's and 72 of the woman's, where S's ``round`` takes it down and a half-up takes it
    up.  On the twins of S points 1 and 2, at every age from the sex's first anchor to its
    last, each table read by the compiled model from its case's own copies of the files
    (:data:`REFUSALS_CHILD`), against S read on the same tables, as the modelx test in
    :class:`TestAgainstS` holds the source; a fault in the source moves the two engines
    alike, and S alone does not move.
    """
    build = sec_build(SEC)
    root = tmp_path / "flat"
    compiled_case(build, root / "base")
    committed = _committed()
    death = _projection_code("DEATH_COVER_2018")
    jobs, wants = [], []
    for i, rate in enumerate(FLAT_RATES):
        want = _flat_s(root / f"s{i}", rate)
        assert _at_the_half(rate, want) == [64, 72], rate
        folder = _sec_inputs(root / f"case{i}", committed, _flat(rate))
        files = {ref: str((folder.parent / name).resolve())
                 for ref, name in CASE_FILES.items()}
        calls = [(list(committed.index).index(_label(committed, "twin", s_point, 0)),
                  "mort_rate_graduated", (death, x))
                 for s_point, ages in want.items() for x in ages]
        jobs.append((files, {}, calls, ()))
        wants.append([(s_point, x, value) for s_point, ages in want.items()
                      for x, value in ages.items()])
    got = _run_cases(root / "base", build.package.name, jobs, tmp_path)
    found = []
    for rate, want, (have, _) in zip(FLAT_RATES, wants, got, strict=True):
        for (s_point, x, value), did in zip(want, have, strict=True):
            if did[0] != "ok" or float(did[1]).hex() != value.hex():
                found.append(f"{rate}: S point {s_point}: age {x}: compiled {did}, S "
                             f"{value!r}")
    assert sum(map(len, wants)) == 2 * (92 + 96)
    assert not found, found[:10]


def _did(call):
    """``("ok", value)`` or ``("raised", "Type: message")``, as the compiled runner reports
    a call, modelx's ``FormulaError`` unwrapped to the error it carries."""
    try:
        return ("ok", call())
    except Exception as err:            # the outcome compared with the compiled one
        return ("raised", _raised(err))


# The compiled refusals' child: one process, which imports the compiled package once and
# runs each case on a fresh instance of the model, whose Data reads the case's own copies
# of the seven files by absolute path.  A refusal names a file by its Reference, so the
# child's names the path, and the test writes each path as the file's name (_named), as
# modelx, reading the files by name, writes it.  Each point's ItemSpace is deleted once its
# calls are made, and collected 25 at a time, as run_sec.py --block releases its points,
# and each case's model once its case is done.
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
for files, refs, calls, data in cases:
    model = getattr(module, "_c_" + module.mx_model._name)()
    for ref, path in files.items():
        setattr(model.Data, ref, path)
    for ref, value in refs.items():
        if ref.startswith("Data."):
            setattr(model.Data, ref[len("Data."):], value)
        else:
            setattr(model.Projection, ref, value)
    values, released = [], 0
    for n, (idx, cell, args) in enumerate(calls):
        values.append(did(lambda: getattr(model.Projection[idx], cell)(*args)))
        if n + 1 == len(calls) or calls[n + 1][0] != idx:
            try:
                del model.Projection[idx]
            except Exception:
                pass
            released += 1
            if released % 25 == 0:
                gc.collect()
    read = [did(lambda: getattr(model.Data, name)()) for name in data]
    results.append((values, read))
    del model
    gc.collect()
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
CASE_FILES = {"model_point_file": TABLE, "mort_table_file": MORT,
              "mort_anchor_file": ANCHOR, "lapse_table_file": LAPSE,
              "pricing_table_file": PRICING, "expense_table_file": EXPENSE,
              "commute_factor_file": COMMUTE}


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
# the refusal test cannot set compiled: a bound or the horizon is truncated as it is set,
# 20.5 to 20, and a NaN or an infinity cannot be set at all, which raises as it is set.
# The Projection and Data docstrings and model-sec.md say to set each whole; the refusal
# test holds what the compiled model does with each such value (UNHELD), and compares
# every other case.
INT_REFERENCES = ("issue_age_min", "issue_age_max", "annuity_start_age_min",
                  "omega_age_max", "Data.future_horizon_mth")


def _held_compiled(refs):
    """Whether the compiled model holds every Reference of ``refs`` as set: a value of an
    int Reference (:data:`INT_REFERENCES`) that is a whole, finite number."""
    return all(ref not in INT_REFERENCES
               or (isinstance(value, (int, float)) and math.isfinite(value)
                   and value == int(value))
               for ref, value in refs.items())


def _projection_code(name):
    """The int a code of ``Projection`` is, read from its source (:func:`_references`)."""
    return _references("Projection")[name]


# The horizons the horizon's test sets that the model refuses, each by the future point and
# by Data's table (test_the_future_horizon_is_a_reference_that_bounds_future_business):
# below the future point's 13 months, written as an int and as a float, at 0, below 0, not
# whole and not finite.
HORIZONS = (12, 0, -1, 12.0, -1.0, 12.5, math.nan, math.inf, -math.inf)

# Codes no cell takes, inside the caches spec_sec.py sizes, each refused by its cell's own
# formula, in both engines, as (call, arguments), on the anchor cell's twin: a fund timing
# in the count's cache and a count timing in the fund's, in the first month or anniversary
# and the cache's last, the kinds 5 and 6, inside the width the timings give the claims'
# cache, the death-cover table's law and a coefficient past c, inside the width the ages
# give a table's cache, and the mortality reader and the graduated rate at the ages 0 and
# 126, the cache's ends, outside the death-cover table and its anchors, each refused
# naming the point.
CODES_IN_CACHE = [("pols_if_at", (0, 4)), ("pols_if_at", (1394, 6)),
                  ("av_pp_at", (0, 3)), ("av_pp_at", (107, 0)),
                  ("claims", (0, 5)), ("claims", (1394, 6)),
                  ("makeham_coeff", (0, 0)), ("makeham_coeff", (1, 3)),
                  ("makeham_coeff", (1, 126)), ("mort_rate_at_age", (0, 0)),
                  ("mort_rate_graduated", (0, 0)), ("mort_rate_graduated", (0, 126))]

# Projection's idx past the extract's last row, 30, and -1, beside the last row, 29, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(30, "point_id", ()), (30, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (29, "point_id", ()),
             (29, "proj_len", ()), (29, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (the committed point, call, arguments, what modelx does, None for a number):
# a month either side of the t cache, on the anchor cell's twin, and the count's month
# past it; a timing and a kind past their codes; an anniversary either side of the s
# cache, and a policy month either side of u's; a j either side of its cache, on the
# twin of the point commuting every policy; a table past the two codes, and before them,
# in each cell of a table; an age past the x cache, at which modelx's rate is 1 and its
# graduated rate the law's, and before it, which modelx refuses naming the point; a
# coefficient past the x width; and a cell inside its own cache that reads past another's,
# the 予定死亡率 at an anniversary whose attained age, 127, is past the x cache.  modelx
# answers a month, an anniversary or a policy month outside cover with zero, or the fund's
# value its recursion reads there, a j outside the commutation with zero or the implied
# annuity, an age at or past ω with 1, and refuses a code it does not take.
COMPILED_ONLY = [
    (1, "net_cf", (1395,), ("ok", 0.0)), (1, "net_cf", (-1,), ("ok", 0.0)),
    (1, "pols_if_at", (1395, 0), ("ok", 0.0)),
    (1, "pols_if_at", (0, 7), ("raised", "ValueError: invalid timing")),
    (1, "claims", (0, 7), ("raised", "ValueError: invalid kind")),
    (1, "av_pp_at", (108, 6), ("ok", 0.0)), (1, "av_pp", (-1,), ("ok", 0.0)),
    (1, "av_at_m", (1274,), ("ok", 0.0)), (1, "av_at_m", (-1,), ("ok", 0.0)),
    (5, "commute_factor", (77,), None), (5, "commute_factor", (-1,), ("ok", 0.0)),
    (1, "omega_age", (2,), ("raised", "ValueError: invalid table")),
    (1, "omega_age", (-1,), ("raised", "ValueError: invalid table")),
    (1, "mort_rate_at_age", (2, 60), ("raised", "ValueError: invalid table")),
    (1, "mort_rate_graduated", (2, 60), ("raised", "ValueError: invalid table")),
    (1, "mort_rate_at_age", (1, 127), ("ok", 1.0)),
    (1, "mort_rate_graduated", (1, 127), None),
    (1, "mort_rate_at_age", (1, -1),
     ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: {MORT} has no "
                f"annuity_payout_2007 rate at attained age -1 for sex M; its first age is "
                f"50")),
    (1, "makeham_coeff", (1, 127), ("raised", "ValueError: invalid coefficient")),
    (1, "mort_rate_pricing", (97,), ("ok", 1.0)),
]

# The other cells inside their own caches that read past another's, compiled alone, on the
# longest life row, issued 120 months on, the second of _longest_rows(), as (call,
# arguments, what modelx does): the 予定死亡率 at its last anniversary, 107, at the
# attained age 127, past the x cache; and in the month 1,394, inside the t cache, past the
# longest frame's month after, the count after the month's decrements and the two
# roll-forward residuals, which read the count, or the survival, at 1,395, past it.  Every
# row reads past the caches there alike.
COMPILED_ONLY_LONGEST = [
    ("mort_rate_pricing", (107,), ("ok", 1.0)),
    ("pols_if_at", (1394, 3), ("ok", 0.0)),
    ("check_pols_roll_fwd_resid", (1394,), ("ok", 0.0)),
    ("check_lives_roll_fwd_resid", (1394,), ("ok", 0.0)),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    edits of the assumption tables, the References, [(position, cell, arguments)], the
    Data cells to read).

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

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def at(point):
        return list(committed.index).index(point)

    def twin(s_point):
        return at(_label(committed, "twin", s_point, 0))

    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, file, edit, cell, _ in UNREADABLE:
        cases.append((case, extract(), {file: edit}, {}, [(twin(1), "result_cf", ())],
                      (cell,)))
    for case, edit, refs, point, _ in NOT_ISSUED:
        if _held_compiled(refs):
            cases.append((case, extract(edit), None, refs,
                          [(at(point), cell, ()) for cell in ("result_cf", "proj_len")],
                          ()))
    for case, refs, _ in DOMAINS:
        if _held_compiled(refs):
            cases.append((case, extract(), None, refs,
                          [(i, "result_cf", ()) for i in range(len(committed))], ()))
    rows = [at(_label(committed, *row)) for row in (("twin", 1, 0), ("derived", 4, 245),
                                                    ("future", 8, -13))]
    cases.append(("roll_fwd_tol at NaN, by every check", extract(), None,
                  {"roll_fwd_tol": math.nan},
                  [(i, check, ()) for i in rows for check, _ in CHECKS], ()))
    for case, edits, sec_edit, s_point, cell, args in OVERFLOWS:
        cases.append((case, extract(sec_edit), edits, {},
                      [(twin(s_point), cell, args), (twin(s_point), "result_cf", ())], ()))
    for case, edits, edit, s_point, cell, args, _ in RAISED_IN_PYTHON:
        cases.append((case, extract(edit), edits, {},
                      [(twin(s_point), cell, args), (twin(s_point), "result_cf", ())], ()))
    for case, edits, edit, _, points, _ in DIVISORS:
        cases.append((case, extract(edit), edits, {},
                      [(at(points[0]), cell, ()) for cell in ("proj_len", "result_cf")],
                      ("model_point_table",)))
    future = at(_label(committed, "future", 8, -13))
    for horizon in HORIZONS:
        refs = {"Data.future_horizon_mth": horizon}
        if _held_compiled(refs):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), None, refs,
                          [(future, "result_cf", ())], ("model_point_table",)))
    moved = _label(committed, "derived", 1, 527)
    cases.append(("past its cover", extract(_set("duration_mth", [moved], 540)), None, {},
                  [(at(moved), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    lapse = _label(committed, "derived", 7, 96)
    commute = _label(committed, "derived", 5, 120)
    loan = _label(committed, "derived", 8, 241)
    model = mx.read_model(model_path(SEC), name=_name("left"))
    try:
        amount = _point(model, commute).annuity_amount_pp()
        cap = _point(model, loan).cv_pp(20)
    finally:
        _release_all(model)
        model.close()
    left = _then(_set("duration_mth", [lapse], 97), _set("duration_mth", [commute], 121),
                 _set("annuity_amount_pp_init", [commute], amount),
                 _set("div_acc_pp_init", [commute], float("nan")),
                 _set("loan_pp_init", [loan], math.nextafter(cap, math.inf)))
    cases.append(("a state after every policy has left", extract(left), None, {},
                  [(at(p), "result_cf", ()) for p in (lapse, commute, loan)], ()))
    cut = (lambda t: ((t["table"] == "death_cover_2018") & (t["sex"] == "M")
                      & (t["age"] < 31))
           | ((t["table"] == "annuity_payout_2007") & (t["sex"] == "M") & (t["age"] < 61)))
    death = _projection_code("DEATH_COVER_2018")
    cases.append(("a read below the mortality table", extract(), {MORT: _dropped(cut)}, {},
                  [(twin(1), "mort_rate_at_age", (death, 30)),
                   (twin(1), "mort_rate_base", (0,)), (twin(1), "result_cf", ()),
                   (twin(3), "mort_rate_base", (180,)), (twin(3), "result_pols", ())], ()))
    female = [at(p) for p in committed.index[committed["sex"] == "F"]]
    past = _written("omega_age", 127, _anchors("annuity_payout_2007", "F"))
    cases.append(("a payout table past omega_age_max", extract(), {ANCHOR: past}, {},
                  [(i, "result_cf", ()) for i in female], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), None, {}, [(0, "point_id", ())],
                          ("model_point_table", "point_id")))
    cases.append(("codes no cell takes, inside the caches", extract(), None, {},
                  [(twin(1), cell, args) for cell, args in CODES_IN_CACHE], ()))
    return cases


def _unheld(value):
    """What the compiled model does as an int Reference is set to ``value``, NaN or an
    infinity: the error Python's ``int()`` of it raises."""
    if math.isnan(value):
        return ("raised", "ValueError: cannot convert float NaN to integer")
    return ("raised", "OverflowError: cannot convert float infinity to integer")


# The int References set as the compiled model cannot hold them, as (Reference, value, what
# the compiled model does as it is set): each bound written with a fraction, from DOMAINS,
# and the horizon written with one, from HORIZONS, held truncated toward 0, 20.5 as 20,
# which modelx refuses as not whole; and each not finite, from DOMAINS and HORIZONS, which
# modelx refuses by name, raising as it is set.  The refusal test holds it to every value
# of an int Reference its cases leave out, and to no other.
UNHELD = [("issue_age_min", 20.5, ("ok", 20)), ("issue_age_max", 55.5, ("ok", 55)),
          ("annuity_start_age_min", 49.5, ("ok", 49)),
          ("omega_age_max", 126.5, ("ok", 126)),
          ("Data.future_horizon_mth", 12.5, ("ok", 12)),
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
    checks the file; every case of :data:`UNREADABLE`, by a projection and by the
    ``Data`` cell that checks the table, so that a compiled ``Data`` cell refuses each
    value its modelx cell refuses; every case of :data:`NOT_ISSUED`, by ``result_cf`` and
    ``proj_len``, each bound moved and written as a float among them; the tolerance of
    :data:`DOMAINS` outside its domain, by the frame on every point, and at NaN by every
    check of a row of each kind; each overflow of :data:`OVERFLOWS`, by the cell that
    meets it and the report, where the cell calls Python's own power where C's gives an
    infinity, so that it raises the platform's ``OverflowError`` as modelx does; each
    raise of Python's arithmetic of :data:`RAISED_IN_PYTHON`, a division by zero and the
    whole part of a quotient that is not finite, by the cell and the report, in Python's
    own words, which a compiled division or cast would not give; each zero divisor the
    inputs decide (:data:`DIVISORS`), by ``proj_len`` and ``result_cf`` on the first point
    named and by ``Data``'s table, which refuses it by name; ``Data``'s
    ``future_horizon_mth`` below the future point, at 0 and below 0, as an int and as a
    float (:data:`HORIZONS`), by a projection and by ``Data``'s table, a ``Data``
    Reference set as a ``Projection`` one is; a point past its cover; a state after every
    policy has left; a read below the mortality table, by its reader,
    ``mort_rate_at_age``, which below the table would otherwise read the array held from
    its first age at a negative index, by ``mort_rate_base`` and by the reports; a payout
    table past ``omega_age_max``, on every point of that sex; a label the vectors cannot
    hold, by ``Data``'s table and by ``Data.point_id`` (:data:`NOT_HELD`); and the codes
    of :data:`CODES_IN_CACHE`, inside the caches, which each cell refuses by its own
    formula.
    And the calls that are the compiled model's alone to refuse (:data:`COMPILED_ONLY`): a
    month, an anniversary, a policy month, a ``j`` and an age past their caches either
    side, a timing, a kind and a table past their codes, a coefficient past its width,
    and the four cells inside their own caches that read past another's, the 予定死亡率 at
    an attained age of 127 and, on the longest life row (:data:`COMPILED_ONLY_LONGEST`),
    the count after the month's decrements and the two roll-forward residuals at 1,394,
    each raising ``IndexError`` compiled, beside what modelx does.  And
    ``Projection``'s ``idx`` at the table's edges (:data:`IDX_EDGES`): one past the last
    row raises ``IndexError`` in both engines, compared by its type, the words being each
    engine's own, and ``-1`` is the last row in both, its every outcome the last row's and
    modelx's, which a build without bounds checks, or without Python's negative indices,
    would part from.  And the bounds and the horizon of :data:`UNHELD`, set as the
    compiled model cannot hold them, which it truncates or refuses as they are set, as the
    Projection and ``Data`` docstrings say: every value of an int Reference the cases
    above leave out, and no other.
    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the seven files by absolute path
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
    longest, _ = _longest_rows()
    cases.append(("compiled only, on the longest life row", longest, None, {},
                  [(1, cell, args) for cell, args, _ in COMPILED_ONLY_LONGEST], ()))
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
            _release_all(model)
            model.close()
        files = {ref: str((folder.parent / name).resolve())
                 for ref, name in CASE_FILES.items()}
        jobs.append((files, refs, calls, data))
        wants.append((want, want_data))
    got = _run_cases(root / "base", build.package.name, jobs, tmp_path)
    found, refused, edges = [], 0, {}
    only = iter([*(does for *_, does in COMPILED_ONLY),
                 *(does for *_, does in COMPILED_ONLY_LONGEST)])
    for (case, *_, calls, data), (files, *_), (want, want_data), (have, have_data) in zip(
            cases, jobs, wants, got, strict=True):
        have = [_named(did, files) for did in have]
        have_data = [_named(did, files) for did in have_data]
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
            if case.startswith("compiled only"):
                does = next(only)
                if (modelx_did[0] != "ok") if does is None else (modelx_did != does):
                    found.append(f"{where}: modelx {modelx_did}, not {does or 'a number'}")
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
    left_out = {case for case, refs, _ in DOMAINS if not _held_compiled(refs)}
    bounds = ("issue_age_min", "issue_age_max", "annuity_start_age_min", "omega_age_max")
    assert left_out == {
        *(f"{ref} at a fraction" for ref in bounds),
        *(f"{ref} at {case}" for ref in bounds
          for case in ("NaN", "infinity", "minus infinity"))}, left_out
    assert all(_held_compiled(refs) for _, _, refs, *_ in NOT_ISSUED)
    unheld = {(ref, repr(value))
              for refs in (*(refs for _, refs, _ in DOMAINS),
                           *({"Data.future_horizon_mth": h} for h in HORIZONS))
              for ref, value in refs.items() if not _held_compiled({ref: value})}
    assert unheld == {(ref, repr(value)) for ref, value, _ in UNHELD}, unheld
    done = subprocess.run([sys.executable, "-P", "-c", UNHELD_CHILD, str(root / "base"),
                           build.package.name,
                           pickle.dumps([(ref, value) for ref, value, _ in UNHELD]).hex()],
                          capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, done.stderr[-4000:]
    held = pickle.loads(bytes.fromhex(done.stdout.split()[-1]))
    assert held == [does for *_, does in UNHELD], held


def _every_state_cases(root):
    """Every state of ``Annuity_JP_S``'s the every-state tests restate, each table of them
    a case, as (case, the model folder, the rows' count, whether modelx's ``Data`` or
    frame refuses every row).

    Each set of inputs on which the states differ, as
    :meth:`TestTheSplice.test_every_state_s_reaches_is_accepted_in_force` restates them:
    S as shipped, the splice's, every module switched on and the variants appended, and
    the priced variant's on its own pricing table, each point restated at the months
    :func:`_every_state_months` gives, by default the edges of its windows and with
    ``JPLIB_SEC_FULL=1`` every month, in one table beside its twins, read; and the months
    every policy has left, in another, refused (:func:`_states`).  And each set of
    :data:`DEFECT_SETS`, its S point restated at its months, refused, as
    :func:`test_a_state_s_s_defects_take_out_of_range_is_refused_by_the_first_rule_it_breaks`
    restates them.  And each table of the loaded set, every module switched on at an
    ``expense_loading`` of 1, its rows refused stage by stage and the rest read
    (:func:`_loaded_tables`).  Each S is closed, its points released, before the cases are
    returned.
    """
    sets = {"shipped": (_s_table(), None), "spliced": (_s_table_with_variants(),
                                                       SPLICED_EDITS),
            "drawn": (_priced_table(), PRICED_EDITS)}
    cases = []
    for tag, (s_table, edits) in sets.items():
        s = mx.read_model(temp_inputs(root / f"s_{tag}", model_path(TWIN),
                                      model_points=s_table, edits=edits),
                          name=_name(f"every_s_{tag}"))
        try:
            points = list(s_table.index)
            reached, aside = _states(s, points)
            for name, states, refused in (("read", reached, False),
                                          ("left", aside, True)):
                if states:
                    folder, rows = _restated(root / f"{tag}_{name}", s, states, points,
                                             edits)
                    cases.append((f"{tag}, {name}", folder, len(rows), refused))
        finally:
            _release_all(s)
            s.close()
            gc.collect()
    for tag, (s_point, changes, months, _) in sorted(DEFECT_SETS.items()):
        table = _s_table().loc[[s_point]]
        for column, value in changes.items():
            table = table.assign(**{column: table[column].astype(object)})
            table.loc[s_point, column] = value
        s = mx.read_model(temp_inputs(root / f"s_defect_{tag}", model_path(TWIN),
                                      model_points=table),
                          name=_name("every_s_defect"))
        try:
            spec = dataclasses.replace(SPEC, derived=tuple((s_point, d) for d in months),
                                       future=(), derived_refs={})
            rows, _ = build_sec_table(spec, s)
        finally:
            _release_all(s)
            s.close()
        cases.append((f"defect {tag}", _sec_inputs(root / f"defect_{tag}", rows),
                      len(rows), True))
    s = _loaded_s(root / "s_loaded")
    try:
        for stage, (folder, table, _) in _loaded_tables(root / "loaded", s).items():
            cases.append((f"loaded, {stage}", folder, len(table), stage != "read"))
    finally:
        _release_all(s)
        s.close()
    return cases


@pytest.mark.cython
def test_the_compiled_model_reads_and_refuses_every_state_modelx_does(sec_build, tmp_path):
    """Compiled, the model reads every state of ``Annuity_JP_S``'s that modelx reads, and
    refuses the rest with modelx's message, and nothing more (JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M13*).

    ``Data`` holds what S holds in every state it reaches, and each share's range, and the
    every-state tests hold modelx to it: each state of S's is read in force, or, where every
    policy has left or S's defects take it out of range, refused by name.  A compiled
    ``Data`` or frame that refused one state more, or one fewer, or in other words, would
    part from modelx on the states no other comparison reaches, so each table of
    :func:`_every_state_cases` goes beside the build: S as shipped, the splice's and the
    priced variant's, its rows read and its rows every policy has left each in a table of
    their own, each set of :data:`DEFECT_SETS`, and each table of the loaded set, an
    ``expense_loading`` of 1, refused by rules 19, 20 and 21 in turn and read
    (:func:`_loaded_tables`); and each row's frame, ``proj_len()``, which reads the table
    first and then holds the row to the contract, must be modelx's in the compiled model,
    the same number of months, or the same refusal, word for word, in every row: by default
    at the edges of each point's windows, and with ``JPLIB_SEC_FULL=1`` at every month of
    every frame.  Where ``Data`` refuses the table, every row's frame raises that one
    refusal, which names each row that breaks the rule, and asking each row would check the
    whole table again for each, its time growing as the square of the rows: there ``Data``'s
    table is asked itself, and the frame at the first row and the last.  The compiled model
    runs every table in one child (:data:`REFUSALS_CHILD`), each path in a message written
    as the file's name.
    """
    build = sec_build(SEC)
    root = tmp_path / "states"
    cases = _every_state_cases(root / "inputs")
    assert {case.split(",")[0] for case, *_ in cases} == {
        "shipped", "spliced", "drawn", *(f"defect {tag}" for tag in DEFECT_SETS),
        "loaded"}
    compiled_case(build, root / "base")
    jobs, wants, asked = [], [], []
    for case, folder, count, _ in cases:
        model = mx.read_model(folder, name=_name("states"))
        try:
            table = _did(model.Data.cells["model_point_table"])
            reads = table[0] == "ok"
            calls = [(i, "proj_len", ()) for i in (range(count) if reads
                                                    else sorted({0, count - 1}))]
            data = () if reads else ("model_point_table",)
            wants.append([*(_did(lambda: model.Projection[idx].cells[cell](*args))
                            for idx, cell, args in calls), *([] if reads else [table])])
        finally:
            _release_all(model)
            model.close()
        asked.append([*(f"row {idx}" for idx, *_ in calls),
                      *(f"Data.{name}" for name in data)])
        files = {ref: str((folder.parent / name).resolve())
                 for ref, name in CASE_FILES.items()}
        jobs.append((files, {}, calls, data))
    got = _run_cases(root / "base", build.package.name, jobs, tmp_path)
    found, read, refused = [], 0, 0
    for (case, _, count, refusing), (files, *_), want, what, (have, have_data) in zip(
            cases, jobs, wants, asked, got, strict=True):
        have = [_named(did, files) for did in [*have, *have_data]]
        kinds = {did[0] for did in want}
        if kinds != ({"raised"} if refusing else {"ok"}):
            found.append(f"{case}: modelx did {sorted(kinds)}")
        for where, modelx_did, compiled_did in zip(what, want, have, strict=True):
            if compiled_did != modelx_did:
                found.append(f"{case}: {where}: compiled {compiled_did}, modelx "
                             f"{modelx_did}")
        read += 0 if refusing else count
        refused += count if refusing else 0
    assert not found, "\n".join(found[:40])
    assert read and refused, (read, refused)


# Where the NaN build of nan_build makes each residual NaN, by the formula
# test_a_check_fails_a_residual_that_is_not_a_number puts in its place, as an expression of
# the cell's month or anniversary; and the index each is NaN at on a point.
NAN_WHERE = {_nan_at_the_first_month: "t == 0",
             _nan_in_the_last_month: "t == proj_len() - 1",
             _nan_at_the_first_anniversary: "s == duration_init()",
             _nan_in_the_last_year: "s == proj_years() - 1"}
NAN_INDEX = {_nan_at_the_first_month: lambda p: 0,
             _nan_in_the_last_month: lambda p: p.proj_len() - 1,
             _nan_at_the_first_anniversary: lambda p: p.duration_init(),
             _nan_in_the_last_year: lambda p: p.proj_years() - 1}


def _nan_ends(check):
    """The two formulas that make ``check``'s residual NaN at either end of its range."""
    if check == "check_fund":
        return (_nan_at_the_first_anniversary, _nan_in_the_last_year)
    return (_nan_at_the_first_month, _nan_in_the_last_month)


# The row of NAN_BOUNDS whose NaN the compiled model cannot hold: the surrender charge's
# run-off reads its years from Data's int, a C long long compiled, which holds no NaN, so
# no NaN reaches its floor compiled, and the bound is held in modelx alone.
NAN_UNFED = frozenset({"the surrender charge's run-off floor"})

# The instalments' total from the valuation date, NaN in a month between two instalment
# dates (test_the_instalment_check_fails_a_total_that_is_not_a_number): on the anchor cell
# at its switch, the instalment of month 1, as (row, cell, where).
NAN_TOTAL = (("derived", 1, 420), "annuity_pp", "t == 1")


def _nan_put(name, args):
    """The feed of a NaN put in ``name`` at ``args`` by :data:`NAN_BOUNDS`, as (cell,
    where): ``where`` an expression of the cell's parameters, a code by its Reference's
    name, or None for a cell of no parameter, ``Data``'s among them."""
    if name.startswith("Data.") or not args:
        return (name, None)
    source = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    (node,) = [node for node in ast.parse(source).body
               if isinstance(node, ast.FunctionDef) and node.name == name]
    params = [arg.arg for arg in node.args.args]
    return (name, " and ".join(f"{p} == {a}" for p, a in zip(params, args, strict=True)))


# The cells the NaN build feeds a NaN through, each at a place of its own, from 1: the
# value each row of NAN_BOUNDS but NAN_UNFED sets NaN, each check's residual at either end
# of its range, and the instalment of NAN_TOTAL, as (cell, where), where None for every
# call.
NAN_FEEDS = (*dict.fromkeys(_nan_put(name, args)
                            for bound, _, _, put in NAN_BOUNDS if bound not in NAN_UNFED
                            for name, args in put),
             *((resid, NAN_WHERE[formula]) for check, resid in CHECKS
               for formula in _nan_ends(check)),
             NAN_TOTAL[1:])


@pytest.fixture(scope="module")
def nan_build(tmp_path_factory):
    """``Annuity_JP_SEC`` compiled with a switch that sends a NaN through one cell of
    :data:`NAN_FEEDS`, in a copy of the product directory of its own: the compiled form of
    :func:`test_a_nan_that_reaches_a_bound_stays_nan`'s,
    :func:`test_a_check_fails_a_residual_that_is_not_a_number`'s and
    :func:`test_the_instalment_check_fails_a_total_that_is_not_a_number`'s models.

    The copy is the product directory's, its sample and spec among them, outside the
    tree, with an int Reference ``nan_feed``, 0, in ``Projection`` and in ``Data``, and at
    the head of each cell of :data:`NAN_FEEDS` a branch that returns NaN where
    ``nan_feed`` is the cell's place there, from 1, at the arguments its feed names, a
    residual's at the end of its check's range the formula names (:data:`NAN_WHERE`);
    built by the library's ``build_sec_cy.py`` in place.  The sample runs at ``nan_feed``
    0, so no branch is taken where the cells are typed, and each returns the float its
    cell returns.  The session's own build is the committed model's and is left as it is.
    Returns the copy's directory and its package, or skips, as every compile test does,
    where nothing can compile.
    """
    tool = require_cython()
    root = tmp_path_factory.mktemp("nan_build")
    product = root / "products" / "individual_annuity"
    shutil.copytree(model_path(SEC).parent, product,
                    ignore=shutil.ignore_patterns("__pycache__", "*_nomx*", "build", "*.so",
                                                  "setup.py"))
    for space in ("Projection", "Data"):
        source = product / SEC / space / "__init__.py"
        text = source.read_text(encoding="utf-8")
        cells = {node.name: node for node in ast.parse(text).body
                 if isinstance(node, ast.FunctionDef)}
        branches = {}
        for place, (cell, where) in enumerate(NAN_FEEDS, start=1):
            owner, _, name = cell.rpartition(".")
            if (owner or "Projection") != space:
                continue
            body = cells[name].body
            first = body[1] if isinstance(body[0], ast.Expr) else body[0]
            test = f"nan_feed == {place}" + ("" if where is None else f" and {where}")
            branches.setdefault(first.lineno - 1, []).append(
                f"    if {test}:\n        return float(\"nan\")\n")
        assert branches, space
        lines = text.splitlines(keepends=True)
        for line in sorted(branches, reverse=True):
            lines[line:line] = branches[line]
        text = "".join(lines)
        anchor = "\nidx = 0\n" if space == "Projection" else "\nfuture_horizon_mth = 120\n"
        assert text.count(anchor) == 1, space
        source.write_text(text.replace(anchor, f"{anchor}\nnan_feed = 0\n"),
                          encoding="utf-8")
    package = tool.build(product, model=SEC)
    return product, package


def _fed_compiled(product, package, rows, tmp_path):
    """What the NaN build of :func:`nan_build` gives ``rows`` that is not as each row
    expects, or, compiled, not what modelx computes on the same copy: each row ``(case,
    the feed's place, the committed row read, as (row_kind, S point, source_mth), the
    calls)``, a call ``(cell, arguments or a formula of NAN_INDEX, expect)``, ``expect``
    None for the float NaN or False for the bool.  The compiled calls run in one child
    (:data:`REFUSALS_CHILD`), on a fresh instance of the compiled model a row, its feed
    set in both spaces first; the lines found, in the rows' order.
    """
    committed = _committed()
    models, jobs, asked, found = [], [], [], []
    try:
        for case, feed, row, calls in rows:
            position = list(committed.index).index(_label(committed, *row))
            model = mx.read_model(product / SEC, name=_name("nan_build"))
            models.append(model)
            model.Projection.nan_feed = feed
            model.Data.nan_feed = feed
            p = projection(model, position)
            these = []
            for name, args, expect in calls:
                args = ((NAN_INDEX[args](p),) if callable(args)
                        else tuple(_code(p, a) if isinstance(a, str) else a for a in args))
                these.append((name, args, expect, _did(lambda: p.cells[name](*args))))
            asked.append((case, these))
            jobs.append(({}, {"nan_feed": feed, "Data.nan_feed": feed},
                         [(position, name, args) for name, args, *_ in these], ()))
        got = _run_cases(product, package.name, jobs, tmp_path)
        for (case, these), (have, _) in zip(asked, got, strict=True):
            for (name, args, expect, modelx_did), compiled_did in zip(these, have,
                                                                    strict=True):
                where = f"{case}: {name}{args}"
                for engine, (kind, value) in (("modelx", modelx_did),
                                              ("compiled", compiled_did)):
                    if kind != "ok":
                        found.append(f"{where}: {engine} raised {value}")
                    elif expect is False:
                        if value is not False:
                            found.append(f"{where}: {engine} {value!r}, not False")
                    elif not (type(value) is float and math.isnan(value)):
                        found.append(f"{where}: {engine} {value!r}, not NaN")
    finally:
        for model in models:
            _release_all(model)
            model.close()
    return found


@pytest.mark.cython
def test_a_nan_sent_to_a_compiled_bound_or_residual_stays_nan(nan_build, tmp_path):
    """Compiled, a NaN that reaches a bound stays NaN, and a check fails a residual NaN at
    either end of its range and a total NaN between two instalments, as in modelx
    (:func:`test_a_nan_that_reaches_a_bound_stays_nan`,
    :func:`test_a_check_fails_a_residual_that_is_not_a_number`,
    :func:`test_the_instalment_check_fails_a_total_that_is_not_a_number`).

    ``min`` and ``max`` keep their first argument unless a later one compares past it, and
    no comparison with NaN holds, so each bound of ``Annuity_JP_S``'s keeps its operands
    in their order wherever they are numbers, and the NaN where one is not
    (:data:`NAN_BOUNDS`): the mortality and lapse caps, the dynamic lapse's floors and
    cap, the floors net of the balances, the loan's cap, the cash value's floor and caps,
    the 年金原資's floor, the annuity factor's weight, the life form's count and the
    deaths' floor.  Compiled, each is a C comparison of two doubles, which must keep
    Python's order: a ``fmin`` or a bound first would turn the NaN into the bound.  No
    input the model accepts sends a NaN there, nor makes a residual NaN at one index, so
    the build of :func:`nan_build` feeds the value each row sets NaN, each residual NaN at
    either end of its check's range, and the instalment between two instalment dates
    (:data:`NAN_FEEDS`), all in one child (:func:`_fed_compiled`): every call of each row
    of :data:`NAN_BOUNDS` must give the float NaN, but the surrender charge's run-off,
    whose years are an int compiled (:data:`NAN_UNFED`); each check of :data:`CHECKS`
    must be the bool False with its residual NaN at the first and at the last index of its
    range, on the life form's twin, so that a compiled loop a month or a year short, or
    late, fails; and the instalment check False with the total NaN, on the anchor cell at
    its switch; each in modelx on the same copy at the same feed alike.
    """
    product, package = nan_build
    feeds = {feed: place for place, feed in enumerate(NAN_FEEDS, start=1)}
    rows = []
    for bound, s_point, calls, put in NAN_BOUNDS:
        if bound in NAN_UNFED:
            continue
        (feed,) = [feeds[_nan_put(name, args)] for name, args in put]
        rows.append((bound, feed, ("twin", s_point, 0),
                     [(name, args, None) for name, args in calls]))
    rows += [(f"{check}, its residual NaN where {NAN_WHERE[formula]}",
              feeds[(resid, NAN_WHERE[formula])], ("twin", 9, 0),
              [(resid, formula, None), (check, (), False)])
             for check, resid in CHECKS for formula in _nan_ends(check)]
    row, cell, where = NAN_TOTAL
    rows.append(("the instalments' total NaN", feeds[(cell, where)], row,
                 [(cell, (1,), None), ("check_annuity_total", (), False)]))
    assert len(rows) == len(NAN_BOUNDS) - len(NAN_UNFED) + 2 * len(CHECKS) + 1
    found = _fed_compiled(product, package, rows, tmp_path)
    assert not found, "\n".join(found[:40])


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
    """The contract's longest covers, and each chain head on a row of its own.

    The rows of :func:`_longest_rows`: S point 8's twin issued at 20 on the life form to
    126 and on the certain form deferred to 113, every module on, now and 120 months on,
    1,273 and 1,393 months on the life form and 1,272 and 1,392 on the certain, each
    copied once for each of :data:`CHAIN_HEADS` under a label of its own, so that each
    runs cold on an ItemSpace of its own: the count, its share and the annuitant's
    survival, ``net_cf`` over them, the fund at the switch, the APL, the loan and the
    dividends.  Returns ``(rows, heads)``, each head ``(label, cell, its timing or None,
    where it is called, the row's proj_len(), its t_entry())``.
    """
    rows, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for label, months, entry in frames:
        for cell, timing, where in CHAIN_HEADS:
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, timing, where, months, entry))
    return pd.concat(copies), heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7, K15).

    On the rows of :func:`_every_shape_rows`: the contract's longest covers, the female
    life form issued at 20 to her terminal age, 126, and the certain form deferred to
    113, every module on, issued now and 120 months on, its frame 1,393 months, the
    longest ``proj_len()`` admits (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10,
    M4 and Term's pool*).  Each chain head of :data:`CHAIN_HEADS`, cold in the frame's
    last month, at the switch or at the frame's last anniversary, on a row of its own,
    runs its chain one cell a month, or three or one a year, back to ``t_entry()`` or
    ``d_0``, as many cells deep and at most :data:`CHAIN_OVERHEAD` more in modelx on a
    model just read (:class:`TestTheColdChains`): the annuitant's survival in the last
    month of the life form issued 120 months on, 1,393 months to ``t_entry()``, the
    deepest of jplib's.  Compiled each runs on the C stack, which the interpreter's
    recursion limit does not count.  1 MiB is the stack MSVC gives an executable's main
    thread unless the executable asks for more: a host that embeds Python, where
    python.exe itself asks for 2,000,000 bytes.  A thread whose stack is reserved at 1 MiB
    stands in for it on every platform (``jp_sec_support.run_compiled``), and in one each
    call runs cold and returns modelx's number, identically on x86-64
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
    rows, heads = _every_shape_rows()
    folder = _compiled_case(build, tmp_path / "longest", rows)
    model = mx.read_model(folder, name=_name("longest"))
    calls, want = {}, {}
    limit = mx.get_recursion()
    mx.set_recursion(5000)
    try:
        for label, cell, timing, where, months, entry in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
            last = {"month": months - 1, "switch": proj.annuitisation_y(),
                    "year": proj.proj_years() - 1}[where]
            args = (last,) if timing is None else (last, _code(proj, timing))
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            del proj
            _release(model, key, collect=True)
    finally:
        mx.set_recursion(limit)
        _release_all(model)
        model.close()
    assert {cell for _, cell, *_ in heads} == {cell for cell, *_ in CHAIN_HEADS}
    assert {months for *_, months, _ in heads} == {1272, 1273, 1392, 1393}
    job = {"refs": {}, "calls": calls}

    def child(timeout, **where):
        """The job in a child, at one stack, or what it did instead of running."""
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
# check_net_cf(), before roll_fwd_tol is set to -1 and after.
STALE_CHILD = """\
import json, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
p = model.Projection
early = p[9]
values = [p.check_net_cf(), early.check_net_cf()]
p.roll_fwd_tol = -1.0
values += [p.check_net_cf(), early.check_net_cf(), p[10].check_net_cf()]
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
    imported.  This holds the compiled model to what they say, on ``roll_fwd_tol``, the
    one float Reference of ``Projection``, which at -1, below every residual's size, turns
    ``check_net_cf()`` False on every point: the base ``Projection``, the anchor cell's
    twin at ``idx`` 0, the anchor cell in force 125 months, at ``idx`` 9, made before, and
    the anchor cell in force 360 months, at ``idx`` 10, made after, so that a
    modelx-cython that began to clear caches would be seen here, and the advice changed
    with it.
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
        before = (p.check_net_cf(), projection(model, 9).check_net_cf())
        p.roll_fwd_tol = -1.0
        fresh = (p.check_net_cf(), projection(model, 9).check_net_cf(),
                 projection(model, 10).check_net_cf())
    finally:
        _release_all(model)
        model.close()
    assert (base, early) == before == (True, True), (base, early, before)
    assert fresh == (False, False, False), fresh
    assert (base_after, early_after) == (base, early), "the compiled model cleared a cache"
    assert late is False, late


@pytest.mark.cython
def test_run_sec_prints_the_compiled_model_as_it_prints_modelx(sec_build, tmp_path):
    """``run_sec.py --cython`` prints, for a point and for the block, what modelx prints.

    Each run in an interpreter of its own, as a user runs it.  With ``--build`` it runs the
    session's build, so nothing is built in the tree, and it checks for itself that the
    package it imported is compiled.  Line for line, the compiled model's output is
    modelx's: point 17's description, the life form in payout at 245 with its state at the
    valuation date, its first twelve rows of cash flows and counts; point 25's, the loan
    point at 241; and the block's lines for each point, its first twelve rows and its
    first twelve projection years.  The same output is what a runner that ignored
    ``--build`` and ran modelx would print, so the runner is also given a directory that
    holds no build, and must refuse it, saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("17",), ("25",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "17", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr


# ---------------------------------------------------------------------------
# Against Annuity_JP_S as shipped (JPLIB-SEC-PLAN.md J6)


@pytest.fixture(scope="class")
def _committed_released(sec_model):
    """Release every committed point and collect as :class:`TestAgainstS` opens, before S
    is read; and again as it ends."""
    _release_all(sec_model)
    gc.collect()
    yield
    _release_all(sec_model)


@pytest.fixture
def _each_releases(sec_model):
    """Release every committed point after each test of :class:`TestAgainstS`, so that the
    next reads only its own."""
    yield
    _release_all(sec_model)


@pytest.mark.usefixtures("_committed_released", "_each_releases")
class TestAgainstS:
    """The tests that read ``Annuity_JP_S`` as shipped (:func:`s_model`), after every other
    test of the module but :class:`TestHistory`.

    S is read and swept for this class, as for :class:`TestTheSplice`'s every-state test,
    and closed as the class ends, its points released first.  The committed model is swept
    by then, every test before this class having read it, so its points are released as
    the class opens (:func:`_committed_released`), and again after each of its tests
    (:func:`_each_releases`): S's sweep never stands beside the committed sweep, and each
    test here recomputes only the committed points it reads.
    """

    # ---------------------------------------------------------------------------
    # The count algebra (T4)

    def test_result_pols_is_s_report_with_the_new_business_beside_it(self, sec_model,
                                                                      s_model):
        """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

        T1 skips the report as a whole, because its frame has a column S's lacks (the spec's
        exempt), so it is compared here, on every twin, issued at the valuation date.  Every
        column S's report has agrees, to 1e-9 with no absolute floor, frames ending
        together, the four rates and three values, which this model reads in cover alone,
        among them; and ``pols_new_biz`` holds the count in the issue month and 0 in every
        other.  The counts, rates and values carry no inflation, so the shipped assumptions
        serve.
        """
        table = sec_model.Data.model_point_table()
        twins = table.index[table["row_kind"] == "twin"].tolist()
        assert twins == sorted(s_model.Data.model_point_table().index)
        for point_id in twins:
            p = _point(sec_model, point_id)
            mine, theirs = p.result_pols(), _point(s_model, point_id).result_pols()
            assert list(mine.columns) == RESULT_POLS, point_id
            assert list(mine.columns) == [theirs.columns[0], "pols_new_biz",
                                          *theirs.columns[1:]], point_id
            assert frame_mismatches(theirs, mine, atol=0.0) == [], point_id
            assert list(mine["pols_new_biz"]) == [
                p.policy_count() if t == 0 else 0.0 for t in mine.index], point_id

    # ---------------------------------------------------------------------------
    # T6 -- regeneration

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` is what Annuity_JP_S and its table generate today.

        Every row and column, the text cells, the three rates of the basis and the seven
        opening-state columns included: an edit to an S row the table copies or derives
        from, to an S formula a row's state is read from, or to S's pricing table, whose
        rates the twins carry, fails here until ``python tools/gen_sec_points.py
        Annuity_JP_SEC`` regenerates it, in the same commit.  Text and integers compare
        exactly, and a float by its value, to 1e-12, because the text the writer picks for a
        computed float depends on the platform's parser (§5).  The product has no
        companion.
        """
        assert not SPEC.companions
        assert check_generated(SEC, s_model=s_model) == []

    # ---------------------------------------------------------------------------
    # The product's own facts

    def test_the_committed_rows_continue_their_s_points(self, sec_model, s_model):
        """Each committed row in force, or issued later, is its S point from its month on.

        T6 compares a float to 1e-12, which pins a small count only to that much of itself,
        so each committed row is compared with its S point frame by frame and cell by cell
        (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the twenty derived rows from
        their months, and the row issued 13 months on from S's issue month, at the shipped
        assumptions, to 1e-9 relative with no absolute floor but on the residuals, every
        cell but those expense inflation moves (:func:`_continues_s`), which the inflation
        test holds.  S is the class's, swept once; each committed row is projected again,
        the class having released the committed model's points (:class:`TestAgainstS`), and
        released after.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        found, rows = [], 0
        for point_id in table.index:
            kind = table.at[point_id, "row_kind"]
            month = int(table.at[point_id, "source_mth"])
            if kind == "twin":
                continue
            rows += 1
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_table.index[s_table["policy_id"] == policy][0])
            found += [f"point {point_id}: {line}" for line in _continues_s(
                _point(s_model, s_point), _point(sec_model, point_id), month)]
        assert rows == len(SPEC.derived) + len(SPEC.future) == 21
        assert not found, found[:20]

    def test_the_labels_are_s_values_of_their_columns(self, sec_model, s_model):
        """The model has no label cell, as ``Annuity_JP_S`` has none, and its two text
        codes, ``sex()`` and ``payout_form()``, return S's values of their columns and
        refuse what S refuses, by S's messages (JPLIB-SEC-PLAN.md §4, *Decided at the
        review of M6*).

        The runner reads each point's ``policy_id`` from the table, which ``Data`` holds to
        text (:data:`MALFORMED`), as it holds ``sex`` and ``payout_form`` to their codes,
        so the codes meet another value only past ``Data``'s checks, which a table set as
        an input value reaches: there ``sex()`` refuses ``X`` and ``payout_form()``
        ``joint``, as S's do, and the rider's check, which no formula calls, refuses a
        point that claims the rider where its conditions fail, by S's message.
        """
        assert "policy_id" not in sec_model.Projection.cells
        assert "policy_id" not in s_model.Projection.cells
        table = sec_model.Data.model_point_table()
        twins = table.index[table["row_kind"] == "twin"].tolist()
        for point_id in twins:
            mine, theirs = _point(sec_model, point_id), _point(s_model, point_id)
            assert (mine.sex(), mine.payout_form(), mine.tax_rider()) == (
                theirs.sex(), theirs.payout_form(), theirs.tax_rider()), point_id
            assert (mine.sex(), mine.payout_form()) == (
                table.at[point_id, "sex"], table.at[point_id, "payout_form"])
        model = mx.read_model(model_path(SEC), name=_name("label"))
        try:
            table = model.Data.model_point_table().astype({"sex": object,
                                                           "payout_form": object})
            for column, value, cell, message in (
                    ("sex", "X", "sex", "invalid sex"),
                    ("payout_form", "joint", "payout_form", "invalid payout_form"),
                    ("payout_term_y", 5, "tax_rider",
                     "model point does not satisfy the 税制適格特約 conditions")):
                edited = table.copy()
                edited.iloc[0, edited.columns.get_loc(column)] = value
                model.Data.model_point_table[()] = edited
                p = projection(model, point_keys(model)[0])
                _refused(p.cells[cell], message)
        finally:
            _release_all(model)
            model.close()

    def test_expense_inflation_runs_on_the_valuation_clock(self, sec_model, s_model):
        """Maintenance inflates from the valuation date, the one input this model moves off
        Annuity_JP_S's clock (D7).

        ``inflation_factor(t)`` is ``1.01^(t // 12)`` on every point, stepping at each
        anniversary of the valuation date, so that maintenance is in valuation-date yen
        alike: on the anchor cell valued at 360, ``expenses(t)`` is the deferral's 4,000 yen
        a year, and from the switch at ``t = 60`` the payout's 2,000, a twelfth of it a
        month, times ``1.01^(t // 12)`` and ``pols_if(t)``, where S's at its month ``360 +
        t`` carries thirty years more, ``1.01^(30 + t // 12)``, on the same count.  On the
        point issued 13 months on the first anniversary of the valuation date has passed
        before issue, so its maintenance in its issue month is ``4000 / 12 x 1.01``, beside
        the acquisition expense, where S's at issue is ``4000 / 12``.
        """
        base = 1.0 + INFLATION
        old, s1 = _row(sec_model, "derived", 1, 360), _point(s_model, 1)
        for t in (0, 11, 12, 59, 60, 100, 179):
            level = 4000.0 if t < 60 else 2000.0
            assert old.inflation_factor(t) == base ** (t // 12)
            assert old.expenses(t) == level / 12.0 * old.inflation_factor(t) * old.pols_if(t)
            assert s1.inflation_factor(360 + t) == base ** (30 + t // 12)
            assert s1.expenses(360 + t) / s1.inflation_factor(360 + t) == pytest.approx(
                old.expenses(t) / old.inflation_factor(t), rel=1e-9)
        fut, s8 = _row(sec_model, "future", 8, -13), _point(s_model, 8)
        assert fut.inflation_factor(13) == base and s8.inflation_factor(0) == 1.0
        assert fut.expenses(13) == 30000.0 + 4000.0 / 12.0 * base * fut.pols_if(13)
        assert s8.expenses(0) == 30000.0 + 4000.0 / 12.0 * s8.pols_if(0)

    def test_the_mean_lapse_rate_averages_the_anniversaries_from_the_valuation_date(
            self, sec_model, s_model):
        """``lapse_rate_mean`` averages the deferral's anniversaries from the valuation
        date, where ``Annuity_JP_S``'s averages them from issue (JPLIB-SEC-PLAN.md §6.9,
        R1a).

        No formula reads it and the sweep reaches it nowhere, so T1 and T2 compare it
        nowhere: it is held here, on every committed row, at both weightings, against S's
        point at the row's month.  The anniversaries are the first at or after that month,
        ``ceil(max(d, 0) / 12)``, to ``n_y - 1``, each weighted by S's count or S's fund
        there, as S weights its own, to 1e-9 relative: a row's count is S's from its month
        on, times one constant, and its fund S's from ``d_0``.  On a twin and on the row
        issued 13 months on the range is S's whole deferral and the mean S's own, on a twin
        to the bit, its weights S's products in S's order, the count 1; on the eleven rows
        valued at or after the switch no anniversary of the deferral is left, and the mean
        is 0.0, as S's is over no weight: a float, its kind asserted, where the empty
        ``sum`` is the int 0 (JPLIB-SEC-PLAN.md §6.4, *Record — M6*, *Carried into later
        products*).  The fund weighting tells the anniversaries before the valuation date,
        where the fund holds its opening value, from those after, and the count weighting
        the policy months, where a mean read on ``t`` from issue reads the wrong year's
        rate.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        payout = 0
        for point_id in table.index:
            policy = table.at[point_id, "source_policy_id"]
            month = int(table.at[point_id, "source_mth"])
            s = _point(s_model, int(s_table.index[s_table["policy_id"] == policy][0]))
            p = _point(sec_model, point_id)
            ys = range(-(-max(month, 0) // 12), s.annuitisation_y())
            payout += not ys
            for weighting in ("count", "fund"):
                weights = ([s.pols_if(12 * y) for y in ys] if weighting == "count"
                           else [s.av_pp(y) for y in ys])
                num = sum(w * s.lapse_rate(12 * y) for w, y in zip(weights, ys))
                mean = num / sum(weights) if sum(weights) else 0.0
                if month <= 0:
                    assert mean == s.lapse_rate_mean(weighting), (point_id, weighting)
                if month == 0:
                    assert p.lapse_rate_mean(weighting) == mean, (point_id, weighting)
                assert p.lapse_rate_mean(weighting) == pytest.approx(mean, rel=1e-9,
                                                                     abs=0.0), (
                    point_id, weighting)
                assert type(p.lapse_rate_mean(weighting)) is float, (point_id, weighting)
        assert payout == 11

    def test_the_claims_total_is_s_sum_in_s_order(self, sec_model, s_model):
        """``claims(t, ALL)`` is ``Annuity_JP_S``'s ``claims(t)``, the ``sum()`` of its four
        kinds in its order, bit for bit, in every month (JPLIB-SEC-PLAN.md §4, *Decided at
        the review of M12*; §6.9, *C*).

        A float sum depends on its order, and ``sum()`` on the Python it runs on, so the
        total is held to S's by ``float.hex``, and to the four kinds summed in S's order
        on the Python running, on the loan point's twin, which pays the death benefit, the
        cash value net of its loan and every instalment, and on the life form's twin,
        which pays the death benefit after its guarantee beside its instalments.  No month
        of theirs holds kinds whose sum another order changes, so on a fresh read of each
        model the loan point's kinds in month 0 are set to 1, half its last place,
        ``2**-53``, and two amounts below the half's own last place, ``2**-106`` and
        ``2**-113``.  In S's order the half ties and rounds to 1, and the two after it are
        lost, by a plain sum, Python 3.11's, by the compensated one of 3.12 on, and by
        ``ALL``'s ``+`` from 0.0, left to right, alike: the total is 1.  Added right to
        left, or exactly, the two break the tie, and it is ``1 + 2**-52``.
        """
        for s_point in (8, 9):
            twin, s = _row(sec_model, "twin", s_point, 0), _point(s_model, s_point)
            total = _code(twin, "ALL")
            for t in range(twin.proj_len()):
                kinds = [twin.claims(t, _code(twin, kind)) for kind in KINDS]
                got = twin.claims(t, total)
                assert got.hex() == float(sum(kinds)).hex() == float(s.claims(t)).hex(), (
                    s_point, t)
        tie = (1.0, 2.0 ** -53, 2.0 ** -106, 2.0 ** -113)
        assert sum(tie) == 1.0 < sum(tie[::-1]) == math.fsum(tie) == 1.0 + 2.0 ** -52
        for path, point, total in ((model_path(SEC), lambda m: _row(m, "twin", 8, 0), "ALL"),
                                   (model_path(TWIN), lambda m: _point(m, 8), None)):
            model = mx.read_model(path, name=_name("order"))
            try:
                p = point(model)
                for kind, value in zip(KINDS, tie):
                    p.cells["claims"][0, _code(p, kind)] = value
                args = (0,) if total is None else (0, _code(p, total))
                assert p.claims(*args) == 1.0, path.name
            finally:
                _release_all(model)
                model.close()

    def test_the_mortality_cap_binds_where_it_should_in_both_models(self, sec_model,
                                                                    s_model):
        """The mortality cap is ``min(q, 1.0)`` and binds where ``Annuity_JP_S``'s does
        (§6.9).

        The best-estimate payout rate is 1.10 times the 年金開始後用 table's, which reaches 1
        at the terminal age, 122 on the male life form: in its first month there, month
        1,104 of the life-form anchor and month 864 of point 4, the rate past it uncapped,
        ``1.10 x 1.0``, the cap binding in the same month in both models, at the same values
        a month before.
        """
        for s_point, terminal in ((9, 1104), (4, 864)):
            mine, theirs = _row(sec_model, "twin", s_point, 0), _point(s_model, s_point)
            assert mine.age(terminal) == 122 == mine.omega_age(
                _code(mine, "ANNUITY_PAYOUT_2007"))
            assert mine.mort_be_factor(terminal) * mine.mort_rate_base(terminal) > 1.0
            for p in (mine, theirs):
                assert p.mort_rate(terminal - 1) < 1.0 == p.mort_rate(terminal)
            assert mine.mort_rate(terminal - 1) == theirs.mort_rate(terminal - 1)

    def test_the_graduated_rate_is_s_at_every_age(self, sec_model, s_model):
        """``mort_rate_graduated`` and ``makeham_coeff`` are ``Annuity_JP_S``'s, bit for
        bit, at every age a cache of a table holds, and outside the death-cover anchors
        the graduated rate is refused by name where S's raised an unnamed ``ValueError``.

        The graduated rate is S's formula of its age, its ``math`` calls Python's own,
        which the registry admits in these two cells alone (JPLIB-SEC-PLAN.md §6.9, *C*,
        as corrected at M17's landing); a table with rows would be held to the furthest
        key a projection reads, and a formula needs no such bound.  On the twins of the
        anchor cell and of S point 2, a man and a woman, at every age from 0 to
        ``omega_age_max``: the payout law's rate, and its three coefficients, by
        ``float.hex``; and the death-cover rate at every age from the sex's first anchor
        to its last.  Below the first and above the last a frame never reads it, the
        cover's ages lying inside the anchors, and S raises ``ValueError`` from its
        ``max`` or ``min`` of no anchor; this model refuses by name, the point, the side
        and the age: the one value of the C step's that moves, on the graduated rate
        called on its own past what a frame reads.
        """
        found = []
        omega = sec_model.Projection.omega_age_max
        for s_point in (1, 2):
            p, sp = _row(sec_model, "twin", s_point, 0), _point(s_model, s_point)
            payout, death = _code(p, "ANNUITY_PAYOUT_2007"), _code(p, "DEATH_COVER_2018")
            coeffs = sp.makeham_coeff("annuity_payout_2007")
            for k in range(3):
                if p.makeham_coeff(payout, k).hex() != coeffs[k].hex():
                    found.append(f"S point {s_point}: makeham_coeff({payout}, {k})")
            anchors = sp.mort_anchor_ages("death_cover_2018")
            for x in range(omega + 1):
                got = p.mort_rate_graduated(payout, x)
                want = sp.mort_rate_graduated("annuity_payout_2007", x)
                if got.hex() != float(want).hex():
                    found.append(f"S point {s_point}: the payout law at {x}")
                if anchors[0] <= x <= anchors[-1]:
                    got = p.mort_rate_graduated(death, x)
                    want = sp.mort_rate_graduated("death_cover_2018", x)
                    if got.hex() != float(want).hex():
                        found.append(f"S point {s_point}: the death-cover rate at {x}")
                    continue
                side = "below" if x < anchors[0] else "above"
                _refused(lambda: p.mort_rate_graduated(death, x),
                         f"point_id {p.point_id()}: {ANCHOR} has no death_cover_2018 "
                         f"anchor {side} attained age {x} for sex {p.sex()}, which the "
                         f"interpolation reads")
                with pytest.raises(Exception) as excinfo:
                    sp.mort_rate_graduated("death_cover_2018", x)
                assert re.fullmatch(r"ValueError: (max|min)\(\) (iterable argument is "
                                    r"empty|arg is an empty sequence)",
                                    _raised(excinfo.value)), str(excinfo.value)
        assert not found, found[:10]

    def test_the_graduated_rate_is_s_at_a_fifth_decimal_half(self, tmp_path):
        """``mort_rate_graduated`` is ``Annuity_JP_S``'s at every age of the death-cover
        tables flat at :data:`FLAT_RATES`, bit for bit, where its rate lands at a half of
        its fifth decimal.

        The shipped anchors' interpolated rates come no nearer such a half than 9.1e-5 of a
        unit in the fifth place, so they cannot tell S's ``round(rate, 5)`` from a half-up
        in C's arithmetic.  On the death-cover table's every rate below 1 written at
        0.002855, and then at 0.398815, in the mortality table, whose rates at the anchor
        ages the interpolation reads, and in the anchor table (:func:`_flat`), ``Data``
        reads the committed table, and between two anchors below the terminal one the rate
        is ``exp(log(r))``, just below the half: 64 ages of the man's and 72 of the
        woman's, which S's ``round`` takes to 0.00285 and 0.39881 and a half-up to 0.00286
        and 0.39882.  On the twins of S points 1 and 2, at every age from the sex's first
        anchor to its last, the anchors and the ages beside the terminal one among them, by
        ``float.hex``.  Compiled, in the shard, by
        :func:`test_the_compiled_graduated_rate_is_s_at_a_fifth_decimal_half`.
        """
        found = []
        for i, rate in enumerate(FLAT_RATES):
            want = _flat_s(tmp_path / f"s{i}", rate)
            assert _at_the_half(rate, want) == [64, 72], rate
            model = mx.read_model(_sec_inputs(tmp_path / f"e{i}", _committed(), _flat(rate)),
                                  name=_name("flat"))
            try:
                assert len(model.Data.model_point_table()) == 30
                for s_point, ages in want.items():
                    p = _row(model, "twin", s_point, 0)
                    death = _code(p, "DEATH_COVER_2018")
                    for x, value in ages.items():
                        got = p.mort_rate_graduated(death, x)
                        if got.hex() != value.hex():
                            found.append(f"{rate}: S point {s_point}: age {x}: {got!r}, S "
                                         f"{value!r}")
            finally:
                _release_all(model)
                model.close()
        assert not found, found[:10]

    # ---------------------------------------------------------------------------
    # The docstrings and the shared tables

    def test_the_docstrings_describe_the_valuation_clock(self, sec_model, s_model):
        """The docstrings say what this model is, and none says what only Annuity_JP_S is.

        Whitespace is collapsed first, as ``test_model_conventions_jp`` collapses it, so
        that a phrase split across a line break still matches.  The Projection docstring
        names the valuation date, BasicTerm_SE, the policy clock and the SEC table.  The
        symbol map in it maps every cell running in force adds, which are exactly the cells
        ``Annuity_JP_S`` lacks, and names nothing the model lacks: every name in it is a
        cell or a Reference.  No row of a simple table in any docstring puts text between
        two of its columns (:func:`_table_overruns`), which would drop the table from the
        rendered page.  And no docstring says what :data:`STALE` matches.
        """
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE):
            assert phrase in flat["Projection"], phrase
        for phrase in ("external", "once per model"):
            assert phrase in flat["model"], phrase
        assert set(NEW_CELLS) == (set(sec_model.Projection.cells)
                                  - set(s_model.Projection.cells))
        mapped = _mapped_cells(sec_model.Projection.doc)
        missing = [cells for cells in NEW_CELLS if cells not in mapped]
        assert not missing, f"the symbol map does not map {missing}"
        known = set(sec_model.Projection.cells) | set(sec_model.Projection.refs)
        unknown = sorted(mapped - known)
        assert not unknown, f"the symbol map names what the model lacks: {unknown}"
        overruns = {where: rows
                    for where, rows in ((where, _table_overruns(doc))
                                        for where, doc in _docs(sec_model)) if rows}
        assert not overruns, f"table rows that run into a column gap: {overruns}"
        stale = sorted(where for where, doc in flat.items() if STALE.search(doc))
        assert not stale, f"docstrings that describe Annuity_JP_S: {stale}"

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
# K14 -- the history a point carries


# The pricing table S reads its history under, other than the shipped one, so that a model
# rebuilding the history from the pricing table it projects under fails (JPLIB-SEC-PLAN.md
# §4, *Decided at the review of M5*; §6.9, *K14, the locked basis*): the deferral 予定利率
# at 0.60%, the rate of the cohort before the 2025 revision, which moves the fund, its
# cash value and the 年金原資; the payout rate at 0.30%, which moves B; and the 契約者貸付's
# rate at 3%, which moves the loan's balance.  And S's point 8 declares a dividend of
# 0.5% where it ships 0.2%: its accumulation is the declared-rate history behind B.  Each
# row of HISTORY_ROWS, as (S point, month), is read from S under them by the generator and
# projected at the shipped pricing table, where every check closes.
HISTORY_PRICING = {"int_rate_defer": 0.006, "int_rate_payout": 0.003, "loan_rate": 0.03}
HISTORY_DIVIDEND = 0.005
HISTORY_ROWS = ((1, 125), (4, 245), (7, 50), (8, 241), (8, 425))


@pytest.fixture(scope="class")
def history(tmp_path_factory):
    """S under :data:`HISTORY_PRICING`, its point 8 declaring :data:`HISTORY_DIVIDEND`,
    and SEC at the shipped pricing table on the rows the generator reads from it at
    :data:`HISTORY_ROWS`: ``(s, sec)``.

    S holds only the points of :data:`HISTORY_ROWS`, whose twins and rows the generator
    makes, so that it projects no other (J6).  Scoped to :class:`TestHistory`, which holds
    every test that reads it, so that its two models are closed as the class ends, their
    points released first (:func:`_release_all`).
    """
    points = _s_table().loc[sorted({p for p, _ in HISTORY_ROWS})]
    points = _set("div_rate", [8], HISTORY_DIVIDEND)(points)
    pricing = _then(*[_written("value", v, _key_is("item", k))
                      for k, v in HISTORY_PRICING.items()])
    s = mx.read_model(temp_inputs(tmp_path_factory.mktemp("history_s"), model_path(TWIN),
                                  model_points=points, edits={PRICING: pricing}),
                      name=_name("history_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=HISTORY_ROWS, future=())
        rows, _ = build_sec_table(spec, s)
        sec = mx.read_model(_sec_inputs(tmp_path_factory.mktemp("history"), rows),
                            name=_name("history"))
        try:
            yield s, sec
        finally:
            _release_all(sec)
            sec.close()
    finally:
        _release_all(s)
        s.close()


# The opening columns each row of HISTORY_ROWS holds, and the S value each is read from.
def _history_state(sp, d):
    n_y = sp.annuitisation_y()
    return {"av_pp_prev_anniv_init": sp.av_pp(min(d // 12, n_y)),
            "apl_bal_init": sp.apl_bal(d // 12) if sp.apl_on() else None,
            "loan_pp_init": (sp.loan_pp(d // 12)
                             if sp.loan_on() and d > 12 * sp.pricing_basis("loan_draw_year")
                             else None),
            "div_acc_pp_init": (sp.div_acc_pp(d // 12)
                                if 12 <= d <= sp.annuitisation_t() else None),
            "annuity_amount_pp_init": (sp.annuity_amount_pp()
                                       if d > sp.annuitisation_t() else None)}


class TestHistory:
    """The basis and the balances a point carries, read and not recomputed
    (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.9).

    Each reads a row from S under :data:`HISTORY_PRICING` and projects it at the shipped
    pricing table, asserting each rate and balance by value, where a model rebuilding the
    history from the shipped table would hold S's under it; or writes a balance S would not
    reach into a committed row, and reads it back through the projection, worked by hand;
    or reads the recursions at their edges.
    """

    def test_the_basis_and_the_balances_are_read_from_the_model_point(self, history,
                                                                      sec_model):
        """The three rates of the basis and the opening balances are history, read and not
        recomputed (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.9).

        Each row of :data:`HISTORY_ROWS`, read from S under :data:`HISTORY_PRICING`, holds
        the rates the contract was issued on, 0.60%, 0.30% and 3%, which its projection
        reads where the shipped pricing table it projects under gives 1.00%, 0.65% and
        2.4%; and S's fund at the anniversary, or on a row in payout at the switch, its
        APL, loan and dividend balances and its B there, each by value, where the
        committed row of the same S point and month, read at the shipped table, holds
        another.  So each row continues its S point, from
        its month on, cell by cell, but ``pricing_basis``, which reads the table each model
        is given, and the cells expense inflation moves (:func:`_continues_s`); and every
        check closes at the shipped table.  A model reading a rate from the pricing table,
        or rebuilding a balance from the rates it projects on, departs from S here.
        """
        s, sec = history
        committed = _committed()
        found = []
        for s_point, month in HISTORY_ROWS:
            p, sp = _row(sec, "derived", s_point, month), _point(s, s_point)
            shipped = _point(sec_model, _label(committed, "derived", s_point, month))
            assert (p.int_rate_defer(), p.int_rate_payout(), p.loan_rate()) == (
                0.006, 0.003, 0.03), s_point
            assert [p.pricing_basis(k) for k in HISTORY_PRICING] == [0.01, 0.0065, 0.024]
            assert p.div_rate() == (HISTORY_DIVIDEND if s_point == 8 else 0.0)
            for column, want in _history_state(sp, month).items():
                mine = float(p.model_point()[column])
                if want is None:
                    assert math.isnan(mine), (s_point, column)
                    continue
                assert mine == pytest.approx(want, rel=1e-15), (s_point, column)
                theirs = float(shipped.model_point()[column])
                if want != 0.0 and column != "apl_bal_init":
                    assert mine != pytest.approx(theirs, rel=1e-6), (s_point, column)
            keep = [c for c in sp.result_cf().columns if c not in INFLATED]
            exempt = SPLICE_EXEMPT | INFLATION_CELLS | {"pricing_basis"}
            found += [f"S point {s_point} at {month}: {line}"
                      for line in _compare(sp, p, month, exempt, keep)]
            assert all(p.cells[check]() is True for check, _ in CHECKS), s_point
        assert not found, found[:20]

    def test_a_balance_written_into_a_row_is_read_back_by_the_projection(self, sec_model,
                                                                         tmp_path):
        """A balance S would not reach, written into a committed row, is what the
        projection reads, worked by hand (UKLIB-SEC-PLAN.md K14).

        * The anchor cell valued at 125, its fund at anniversary 10 written 1.5 times the
          committed: ``av_pp(10)`` is it, and ``av_pp(11)`` its recursion, ``((V + NP) (1 +
          i_d) - q' DB(11)) / (1 - q')``.
        * The APL point valued at 50, its balance at anniversary 4 written at half: the
          premium of anniversary 5 is carried, and ``apl_bal(5)`` is ``(W + P) (1 +
          apl_rate)``.
        * The loan point valued at 241, its loan written at half: ``loan_pp(21)`` is ``W (1 +
          i_L)``, below its cap, and the death benefit net of it at ``t = 0`` is ``DB(241) -
          W``.
        * The life form valued at 245, its survival at the switch written 0.95: past the
          guarantee, from ``t = 115``, its count is ``count x L(t) / 0.95``.
        * The anchor cell valued at 431, its B written 500,000: each instalment is it.
        * The female certain point valued at 200, its dividends written 1,000 yen: they
          accumulate at ``div_int_rate``, nothing declared at a ``div_rate`` of 0, into B
          at the switch, ``(F (1 - theta) + 1000 x 1.006^14) / adue(15)`` rounded down to
          the 100 yen.
        """
        committed = _committed()
        label = {key: _label(committed, "derived", *key)
                 for key in ((1, 125), (7, 50), (8, 241), (4, 245), (1, 431), (2, 200))}
        fund = 1.5 * float(committed.at[label[1, 125], "av_pp_prev_anniv_init"])
        apl = 0.5 * float(committed.at[label[7, 50], "apl_bal_init"])
        loan = 0.5 * float(committed.at[label[8, 241], "loan_pp_init"])
        model = _read_edited(tmp_path, _then(
            _set("av_pp_prev_anniv_init", [label[1, 125]], fund),
            _set("apl_bal_init", [label[7, 50]], apl),
            _set("loan_pp_init", [label[8, 241]], loan),
            _set("surv_to_payout_init", [label[4, 245]], 0.95),
            _set("annuity_amount_pp_init", [label[1, 431]], 500000.0),
            _set("div_acc_pp_init", [label[2, 200]], 1000.0)))
        try:
            p = _point(model, label[1, 125])
            fund = p.av_pp_prev_anniv_init()
            q = p.mort_rate_pricing(10)
            assert p.av_pp(10) == fund
            assert p.av_pp(11) == ((fund + p.prem_to_av_pp(10)) * (1.0 + p.int_rate_defer())
                                   - q * p.db_pp(11)) / (1.0 - q)
            p = _point(model, label[7, 50])
            assert p.apl_bal(4) == p.apl_bal_init() and p.apl_engaged(4)
            assert p.apl_bal(5) == ((p.apl_bal_init() + p.premium_pp())
                                    * (1.0 + p.pricing_basis("apl_rate")))
            p = _point(model, label[8, 241])
            w = p.loan_pp_init()
            assert p.loan_pp(20) == w and p.loan_pp(21) == w * (1.0 + p.loan_rate())
            assert p.loan_pp(21) < p.cv_pp(21)
            assert p.claims(0, _code(p, "DEATH")) == (
                (p.db_at_m(242) - w - 0.0) * p.pols_death(0))
            p = _point(model, label[4, 245])
            assert p.surv_to_payout_init() == 0.95
            assert all(p.pols_if(t) == p.policy_count() for t in range(115))
            for t in (115, 200, 600):
                assert p.pols_if(t) == p.policy_count() * (1.0 * (p.lives_if(t) / 0.95)), t
            p = _point(model, label[1, 431])
            assert p.annuity_amount_pp() == 500000.0
            assert p.claims(1, _code(p, "ANNUITY")) == 500000.0 * p.pols_if(1)
            p = _point(model, label[2, 200])
            assert p.div_acc_pp(16) == 1000.0
            want = 1000.0
            for _ in range(16, 30):
                want = (want + 0.0) * (1.0 + p.pricing_basis("div_int_rate"))
            assert p.div_acc_pp(30) == want
            gross = p.annuity_fund_pp() * (1.0 - p.annuitisation_charge()) + want
            assert p.annuity_amount_pp() == float(
                int(gross / p.annuity_due_factor() / 100.0)) * 100.0
            for key in label.values():
                assert all(_point(model, key).cells[check]() is True
                           for check, _ in CHECKS), key
        finally:
            _release_all(model)
            model.close()

    def test_the_recursions_reach_their_edges(self, sec_model):
        """Each recursion runs to its edges (JPLIB-SEC-PLAN.md §4, *Decided at the review
        of M12*; §6.9).

        At the valuation anniversary, the fund and every balance are their columns at
        ``d_0``, and no anniversary before it is read: the anchor cell valued at 125 holds
        ``V(10)`` at its column and each year before, and ``V(0)`` at 0, and the APL
        point valued at 50 its balance; the year after is the recursion's.  The loan point
        valued at 241 declares no dividend before ``d_0``, 20, whose declarations its
        column holds, and declares its first at 20, accumulated into the year after.  At
        the switch, the 年金原資 of the anchor cell valued at 360 is its fund carried five
        years from the column, ``V(35)``, and B is struck from it in month 60.  At the
        guarantee's end, the life form valued at 245 pays no death inside its guarantee but
        in its last month, ``t = 114``, where every death of the guarantee falls,
        ``pols_if(114) - pols_if(115)``.  And the life annuity's factor loops over every
        age from the start to the terminal age, worked here: ``sum over j of max(1{j <
        10}, jp) / 1.0065^j``, 65 to 122.
        """
        p = _row(sec_model, "derived", 1, 125)
        v = p.av_pp_prev_anniv_init()
        assert p.duration_init() == 10
        assert [p.av_pp(s) for s in (0, 1, 9, 10)] == [0.0, v, v, v]
        assert p.av_pp(11) != v and p.check_fund_resid(9) == 0.0
        apl = _row(sec_model, "derived", 7, 50)
        assert apl.apl_bal(4) == apl.apl_bal(1) == apl.apl_bal_init() > 0.0
        assert apl.apl_engaged(4)
        assert apl.apl_bal(5) == ((apl.apl_bal_init() + apl.premium_pp())
                                  * (1.0 + apl.pricing_basis("apl_rate")))
        loan = _row(sec_model, "derived", 8, 241)
        assert loan.duration_init() == 20 and loan.div_rate() > 0.0
        assert [loan.div_credit_pp(s) for s in (0, 1, 19)] == [0.0, 0.0, 0.0]
        assert loan.div_acc_pp(20) == loan.div_acc_pp(1) == loan.div_acc_pp_init() > 0.0
        assert loan.div_credit_pp(20) == loan.div_rate() * loan.av_pp(20) > 0.0
        assert loan.div_acc_pp(21) == ((loan.div_acc_pp_init() + loan.div_credit_pp(20))
                                       * (1.0 + loan.pricing_basis("div_int_rate")))
        switch = _row(sec_model, "derived", 1, 360)
        f = switch.av_pp(35)
        for s in range(30, 35):
            assert switch.check_fund_resid(s) == pytest.approx(0.0, abs=1e-6)
        assert switch.annuity_fund_pp() == f
        assert switch.claims(60, _code(switch, "ANNUITY")) == (
            switch.annuity_amount_pp() * switch.pols_if(60))
        life = _row(sec_model, "derived", 4, 245)
        assert all(life.pols_death(t) == 0.0 for t in range(114))
        assert life.pols_death(114) == life.pols_if(114) - life.pols_if(115) > 0.0
        assert life.duration_mth(115) - life.annuitisation_t() == 12 * life.guar_term_y()
        twin = _row(sec_model, "twin", 9, 0)
        payout = _code(twin, "ANNUITY_PAYOUT_2007")
        total, surv = 0.0, 1.0
        for j, age in enumerate(range(65, 123)):
            total += max(1.0 if j < 10 else 0.0, surv) / (1.0 + twin.int_rate_payout()) ** j
            surv = surv * (1.0 - twin.mort_rate_at_age(payout, age))
        assert twin.annuity_due_life_factor() == total
        assert twin.omega_age(payout) == 122
