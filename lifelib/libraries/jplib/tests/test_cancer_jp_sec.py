"""In-force tests for Cancer_JP_SEC: the splice, future business, counts, regeneration.

``Cancer_JP_SEC`` is ``Cancer_JP_S`` taught to run in force at a valuation date
(JPLIB-SEC-PLAN.md, milestone M11, after UKLIB-SEC-PLAN.md's and USLIB-SEC-PLAN.md's Phase
1), and represented so that it compiles under modelx-cython (milestone M12, the C step,
after their Phase 2).  It runs on two clocks: ``t`` counts months from the valuation date,
the same month for every model point, and ``duration_mth(t)`` counts the months the policy
has been in force, ``duration_mth_init() + t``.  A model point may be a policy already in
force at the valuation date, one issued at it, or one to be issued after it, as in
``basiclife/BasicTerm_SE``.  A policy in force opens with nine columns of state beside its
count, each a scalar measured at the valuation instant: the never-diagnosed share and the
diagnosed share out of its cycle, the 上皮内 allowance, the treatment months and the
先進医療 ledger with a flag beside it saying whether the rider reached its cap, the issued
cohort's lapsed share and its never-diagnosed share in force, and the 定期 repricing so
far; and with a companion, ``locked_pipeline_sec.csv``, the locked cohorts by the months
since their trigger.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Cancer_JP_S``, and ``test_model_conventions_jp.py``
asserts that cell by cell on the twins of S's eight new-business points (T1), so every
golden of ``test_cancer_jp.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``.  The months straddle the product's events (JPLIB-SEC-PLAN.md §6.7): the
  waiting period and cover attaching, the anniversary, the pipeline filling and its first
  cohort unlocking at ``C + W``, the first repeat's at ``W + 2C``, the lapse ratio
  crossing ``sel_lapse_ref``, the incidence and stay bands' edges, the 定期 renewals and
  the 65歳払済 premium end, the 先進医療 room binding, point 4's treatment cap binding and
  its draw reaching 0, the 100+ band, where the sex clamp binds, the mortality cap at the
  terminal age and the last two months.  Every switch that ships off is on, the 先進医療
  cap is lowered so that its room binds, and three variants of S's points, in a copy of
  S's table, add a 12-month cycle, the disability trigger, which S reads as no waiver,
  and repeats conditioned on treatment on 終身.  A row S leaves with no lives, held at the
  shipped switches, moves no money and parts from S in its in-situ use alone.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to
  ``t_entry()``, at the longest cover of each design; and no cell a chain recurses through
  formats a refusal.
* T4, the count algebra: the count rolls forward through new business and decrements,
  ``result_pols`` is S's report with the new business beside it, multiplying
  ``policy_count`` by 2.5 with every switch that ships off switched on multiplies every
  flow and every counted cell by 2.5 and moves no per-policy value, the shares and the
  ledgers among them, and the checks whose tolerances scale with the count close on ten
  million policies.
* T5, validation: each malformed row of the table or of its companion is refused as it is
  read, naming its point; each assumption table, malformed or holding a value that is not a
  number in its range, is refused before a value of it is read, naming its lines, and a
  read below a table is refused naming the point; each table reads the same with its keys
  written as floats, or its rows in any order; the future horizon is a Reference that
  bounds future business; a point past its cover, one the contract does not issue, a frame
  that would outrun the contract's longest cover, a pipeline that does not hold the lags
  its point has, a ledger past its cap by more than its check allows, a Reference outside
  its domain and a loading that would take a rate past 1 are refused by the frame, each
  value one float past a bound, the bounds' References refused when not whole; the edges
  of the interface and of each bound are accepted; and so is every state ``Cancer_JP_S``
  reaches, on each set of inputs on which those states differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` and
  ``locked_pipeline_sec.csv`` are what the generator makes of ``Cancer_JP_S`` and its
  table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points, those read under References of their own under those
  References; each opening column read rather than recomputed, read from S under
  References of its own, projected at the shipped ones and asserted by value, and worked
  by hand where it departs from what the References give (UKLIB-SEC-PLAN.md K14): the
  shares and the pipeline, each cohort unlocking in the month its cycle ends, the 上皮内
  allowance, the treatment ledger binding its room from ``t = 0``, the 先進医療 ledger and
  the flag that keeps a capped rider closed under a raised cap, the lapse ratio and the
  cohort's share, and the 定期 repricing; expense inflation on the valuation clock;
  acquisition and the initial commission on new business, renewal commission and the
  premium end on the policy clock; the validity adjustment on new business alone; the
  claims' total in S's order; the mortality cap at the terminal age, a NaN that reaches a
  bound, and each check failing a residual that is NaN; the values outside cover; the
  block; an in-force extract; the runner; the docstrings; the shared input tables; the
  names the product has no use for; the label, ``str()`` of its column past ``Data``'s
  checks; and what the default grid reaches.
* C4's also: the spec's ``c4_also``, which C4 passes, asks the count at every timing and
  the claims at every kind and their total in every month, which the full sweep leaves
  partly unasked (UKLIB-SEC-PLAN.md, M15); a test of the splice's class, which needs no
  compiler, holds it to the codes each cell takes in modelx, row by row, and runs it on one
  committed row of each kind, and on every committed row with ``JPLIB_SEC_FULL=1``.
* The C step's representation, in modelx: the claims' total, a code of its own, is S's
  ``sum`` written out as it compensates from Python 3.12, and the cash flow residual's
  claims are added left to right, as S's ``sum`` adds the report's numpy floats on any
  Python: Python 3.11's ``sum`` adds S's total left to right, and there its bits skip,
  naming 3.11, and the rest is held; each decode is S's reading of its text, on every value
  a column can hold; each padded array holds NaN where no file does, and its one reader
  refuses a key below it; each ``Data`` vector is the int64 or float64 its docstring
  states; each parameterless cell returns a Python number; the spec's sizes and the
  sample's recursion limit are what their comments derive; the runner rebuilds exactly
  when a source is newer; and what the vectors cannot hold, or a cell cannot take, is
  refused.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid, at
  the contract's longest covers, where each ledger binds from the valuation date, on keys
  written as floats, on assumption tables past the contract and on histories of their own,
  each with the model's ``also``, every code no swept cell reads; the refusals, message
  for message; every check failing a residual that is not a number; the deepest cold call
  of each chain on a 1 MiB stack and on the main thread; a Reference set late; and the
  runner.  ``test_compiled_conventions_jp.py`` holds C3, C4 on the committed points, with
  the same ``also``, and the release.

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
time beyond a core of them (:data:`GRIDS`), and the Reference edges beyond each
Reference's edge and NaN and an edge on each twin (:func:`_domain_params`), to shorten
the default run, which J6 budgets at five minutes.  They are never dropped: one leg of the
CI matrix sets it, and ``JPLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/jplib/tests/test_cancer_jp_sec.py`` runs them alone.  The default run
still takes longer than J6's five minutes, and stands past it for what a further cut would
drop: the committed model's cold sweep, which the fingerprint and the rules need; the held
test over every committed point; and T2's core, at the reach its test asserts
(JPLIB-SEC-PLAN.md, *Record — M11*); and, since the C step, the domain test's reads of the
model, one a case, which K7's form, a Reference set on a model just read, needs, and the
unreadable tables, each case reading a table of its own.

**What the module holds** (JPLIB-SEC-PLAN.md J6).  The splice's two models are read for the
class of tests that read them (``TestTheSplice``), first, and closed as it ends, before the
committed model is swept; the cold chains' calls (``TestTheColdChains``), the malformed
tables' model (``TestMalformed``) and the extract's folder (``TestOnTheExtract``) are each
made for the class that reads them and dropped as it ends.  The committed model and S as
shipped, each swept once, serve the whole module, and no test releases a point of either,
which would make a later test recompute it.  Each splice row is released once it has been
read (``_release``), as ``run_sec.py --block`` releases its points.  The splice's S points
are swept as the cases first need them (``_swept``), so the default run sweeps only the
core's.  Each swept model is frozen out of the collector (``_freeze``), so that the
collections after it do not scan it, and a class's fixture releases its models' points as
it closes them (``_release_all``), so that their memory serves the tests after it.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest.cancer`` reads S under its default name, and reading a model under a name in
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
``jp_sec_support.codes`` and the spec's ``twin_arg_map``, which turns S's ``claims(t,
None)``, its total, into ``claims(t, ALL)``.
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
    run_compiled, spec_c4_also, sweep, temp_inputs, twin_mismatches)
from jp_sec_support import _CANCER_CODED, _cancer_c4_also, _default_reads, _float_texts

SEC, TWIN = "Cancer_JP_SEC", "Cancer_JP_S"
TABLE, PIPELINE = "model_point_table_sec.csv", "locked_pipeline_sec.csv"
MORT, LAPSE = "mort_table.csv", "lapse_table.csv"
INC, SEXF = "incidence_table.csv", "sex_factor_table.csv"
SURV, STAY = "survival_table.csv", "hosp_stay_table.csv"
SPEC = SEC_SPECS[SEC]

# S's eight new-business points: the anchor cell, M40 終身, a 24-month cycle, the in-situ
# tier at 50%, the 先進医療 rider, the premium waived on diagnosis (1); F35 with the
# in-situ tier at 100% (2); M50 定期, ten-year renewable, its repeats conditioned on
# treatment (3); F60 on the ¥5,000 course, a 12-month treatment cap, without the 先進医療
# rider (4); M20 65歳払済, the longest frame (5); M75, the oldest (6); F45 with no waiver,
# its diagnosed lives lapsing and paying (7); and M55 65歳払済 with the 退院 rider (8).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8)

# T2's months (JPLIB-SEC-PLAN.md §6.7): 1 and 2, inside the waiting period, cover
# attaching at t = 2 and t = 1; 3 and 4, cover attaching at t = 0, the first diagnosed
# lives and the first lag; 11 to 13, the anniversary and renewal commission's start; 26 to
# 28, the pipeline full at C + W - 1 and its first cohort unlocking at C + W, 27; 35 to 37,
# where the lapse ratio crosses sel_lapse_ref, 0.2, under the splice's loading; 50 to 52,
# W + 2C, the first repeat's cohort unlocking; 59 to 61, lapse year 6 and an incidence band
# edge at every issue age, which are multiples of five; 119 to 121 and 239 to 241, the 定期
# renewals, lapse year 21 and the 65歳払済 premium end at 120 on point 8.  Then each
# point's own: its last two months, T - 2 and T - 1; and :data:`POINT_MTHS`.  A month at or
# past a point's cover is left out.  T3's: issued one month on, which puts the policy
# anniversaries a month off the valuation years, and twelve, which puts them back on; and
# later, more than a year after the valuation date (USLIB-SEC-PLAN.md §7.1, *Record —
# M14*, *Splice grid*).
SPLICE_MTHS = (1, 2, 3, 4, 11, 12, 13, 26, 27, 28, 35, 36, 37, 50, 51, 52, 59, 60, 61,
               119, 120, 121, 239, 240, 241)
END_MTHS = (2, 1)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((7, 13), (5, 25))

# Each point's own months, measured under the splice's References: the 先進医療 room under
# the splice's adv_cap of 637,000 binds from month 199 on the anchor (198 to 200), 167 on
# point 2, 193 on point 3, 355 on point 5, 135 on point 6, 175 on point 7 and 178 on point
# 8; the stay bands' edges at ages 35, 65 and 75 under the splice's gradient, 300 on the
# anchor, 180 on points 4 and 5 and 540 on point 8; the 定期 point's third renewal, 360;
# point 4's treatment cap, binding from 279, its draw 0 from 481; the 65歳払済 premium end
# at 540 on point 5; the oldest point's lapse ratio crossing at 39; the 100+ band and the
# month before it, 12 (100 - x), where the sex clamp binds and, on the female points, the
# limb is 0; and the first month of each point's terminal age and the month before it,
# 12 (omega - x), where the mortality cap binds.
POINT_MTHS = {1: (198, 199, 200, 299, 300, 719, 720, 911, 912),
              2: (167, 779, 780, 995, 996),
              3: (193, 360, 599, 600, 791, 792),
              4: (179, 180, 278, 279, 280, 479, 480, 481, 482, 695, 696),
              5: (179, 180, 181, 355, 539, 540, 541, 959, 960, 1151, 1152),
              6: (39, 135, 299, 300, 491, 492),
              7: (175, 659, 660, 875, 876),
              8: (178, 539, 540, 731, 732)}

# Three more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed in its columns alone, to reach what S's own points cannot
# (JPLIB-SEC-PLAN.md §6.7, *Splice months*):
#
# 9, S point 1 on a 12-month cycle: its pipeline full at 14, its first cohort unlocking at
#   15 and its first repeat's at 27, an eleven-lag pipeline;
# 10, S point 7 on the disability trigger, which S reads as no waiver;
# 11, S point 2 with its repeats conditioned on treatment, on 終身.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    9: (1, {"policy_id": "CA-009009", "cycle_months": 12}),
    10: (7, {"policy_id": "CA-009010", "waiver_trigger": "disability"}),
    11: (2, {"policy_id": "CA-009011", "repeat_conditioned": True}),
}
VARIANT_MTHS = {9: (1, 3, 13, 14, 15, 16, 26, 27, 28, 120),
                10: (1, 60, 120),
                11: (27, 51, 120)}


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
    """The months of cover from issue of an S row: Cancer_JP_S's proj_len(), on its
    columns, the terminal ages of its shipped References, 116 male and 118 female."""
    return 12 * ((116 if row["sex"] == "M" else 118) - int(row["issue_age"]) + 1)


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
    ("derived", 1, 2): "inside the waiting period: cover attaching at t = 1",
    ("derived", 1, 3): "cover attaching at t = 0: the first lives diagnosed",
    ("derived", 1, 12): "the first anniversary: renewal commission, a nine-lag pipeline",
    ("derived", 1, 27): "C + W: the pipeline full, its first cohort unlocked at t = 0",
    ("derived", 1, 51): "W + 2C: the first repeat's cohort unlocking",
    ("derived", 1, 199): "the 先進医療 room binding at t = 0",
    ("derived", 1, 300): "the stay band moving to the 65-74 row at t = 0",
    ("derived", 1, 720): "the 100+ band at t = 0: the sex clamp binding",
    ("derived", 1, 912): "the mortality cap at the terminal age",
    ("derived", 1, 922): "the anchor cell's last months",
    ("derived", 2, 36): "female, the lapse ratio crossing sel_lapse_ref",
    ("derived", 3, 120): "the 定期 point's first renewal at t = 0, repriced",
    ("derived", 3, 121): "the 定期 point a month on: its repricing carried",
    ("derived", 4, 279): "the 12-month treatment cap binding at t = 0",
    ("derived", 7, 60): "the no-waiver point: its diagnosed lives lapsing and paying",
    ("derived", 8, 120): "the 退院 rider's 65歳払済 point at its premium end at t = 0",
    ("derived", 9, 15): "a 12-month cycle: its first cohort unlocked at t = 0",
    ("derived", 10, 60): "the disability trigger, read as no waiver",
}
CORE_FUTURES = {
    (1, 12): "the anchor cell issued a year on, on the valuation anniversaries",
    (3, 1): "the 定期 chassis, issued a month off the valuation anniversaries",
    (7, 13): "the no-waiver point, more than a year on",
    (5, 25): "the 65歳払済 point issued at 20, more than two years on",
    (9, 1): "a 12-month cycle",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("JPLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6)"))

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input Cancer reads on the valuation clock (D7): S inflates
# from issue and SEC from the valuation date, so at the shipped 1% the expenses of a point
# opened at d differ by 1.01^(d // 12), by design, and at 0 both factors are 1.  The clock
# itself is then asserted on its own, at the shipped rate.  There is no scenario table and
# no mortality improvement, so no input table moves with d.  The rest are switches that
# ship off, or a cap that ships out of reach, each of which hides some of the state from
# any comparison:
#   sel_lapse_lambda, the selective-lapse loading on incidence, without which the lapse
#     ratio and the cohort's share reach no number;
#   mort_age_offset, at 0.5, which reads the mortality table between ages;
#   net_of_cancer, hosp_age_gradient and void_adjust, the cancer-free mortality, the stay
#     bands by age and the validity adjustment on new business;
#   renew_reprice_rate, at 0.05, without which the 定期 repricing is 1 at every renewal
#     and its column reaches no number;
#   adv_cap, at 637,000, a cap the 先進医療 ledger reaches from month 135 to 355 by point,
#     without which the room never binds and the ledger's column moves no number.
# Each differs from the value it ships at, and from every value it could be mistaken for
# (UKLIB-SEC-PLAN.md §6.2, *Record — M3*).  The identity does not depend on the values,
# only on both models having the same ones.
SPLICED_REFS = {"inflation_rate": 0.0, "sel_lapse_lambda": 0.3, "mort_age_offset": 0.5,
                "net_of_cancer": True, "hosp_age_gradient": True, "void_adjust": True,
                "renew_reprice_rate": 0.05, "adv_cap": 637000.0}

# The splice's switches, for T4, at the shipped inflation.
SWITCHED_ON = {ref: value for ref, value in SPLICED_REFS.items() if ref != "inflation_rate"}

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  insitu_used is based at 1 - insitu_avail_init() in force, where
# S adds up from issue a share of each month's never-diagnosed lives, so its level departs
# from S's by the rounding of that sum, and it is compared by its increments instead
# (_compare).  void_prob is new business's alone, 0 on a point in force, where S's is the
# issue month's.  unlock is 0 at t = 0 on a point in force, where S's unlock(d) is the
# cohort whose cycle ends at the valuation instant, which S's state at d, and so the row's
# pols_open_init, already holds (JPLIB-SEC-PLAN.md §6.7): it is compared from t = 1 on
# (_unlock_steps).  Both tests compare result_pols column by column instead.
SPLICE_EXEMPT = (TWIN_EXEMPT_DEFAULT | SPEC.exempt
                 | {"proj_len", "insitu_used", "void_prob", "unlock"})
FUTURE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1%, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf")
INFLATION_CELLS = frozenset({"inflation_factor", "maint_expenses", "expenses", "net_cf",
                             "result_cf", "check_net_cf_resid"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_cancer_roll_fwd_resid",
                       "check_cycle_ledger_resid", "check_insitu_ledger_resid",
                       "check_treat_cap_resid", "check_adv_cap_resid",
                       "check_net_cf_resid"})

# Point 4's treatment draw once its ledger reaches the cap: K - M is then a few ulps of 12
# and the draw and the treatment claim match S only absolutely (JPLIB-SEC-PLAN.md §6.7,
# within 1.1e-14 months and 2.1e-11 yen), so a comparison holds them, and the report and
# the frame column they reach, at the residuals' floor there, from the month the draw
# first falls below treat_prob (:func:`_floored`).
AT_THE_CAP = frozenset({"paid_months", "claims", "result_cf"})

# The 先進医療 draw once its ledger reaches the cap, S point 7's under adv_freq 12 from S
# month 661, point 24's from its valuation date: each month's step, (V + f pay) x held /
# entering, which is V where nobody is newly diagnosed and nothing is drawn, rounds S's
# ledger, held on counts, an ulp of the cap below it in some months, 705, 748 and 782 of
# S's frame, and this model's, held on shares, ulps above it in others, which no draw takes
# back, two by month 60 of point 24.  So one draws an ulp's room, 3.7e-9 yen per diagnosed
# life, where the other draws none, and the ledger's residual, its excursion past the cap,
# is ulps in one where it is 0 in the other.  The step rounds three times, by at most half
# an ulp of the cap each, in each model, so a comparison holds the draw and the residual at
# three ulps of the cap for each month it compares, and the claims and the report the draw
# reaches at the residuals' floor, 8.4e-13 yen on point 24's count (:func:`_floored`).
ADV_AT_THE_CAP = frozenset({"adv_pay", "check_adv_cap_resid"})

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which may be evaluated before issue (R1, D4).
DECREMENT_RATES = ("mort_rate", "mort_rate_mth", "mort_rate_canc_mth", "lapse_rate",
                   "lapse_rate_mth", "lapse_rate_canc_mth", "inc_band_index",
                   "inc_rate_both", "inc_rate", "inc_rate_mth", "insitu_rate",
                   "insitu_rate_mth", "relapse_rate_mth", "hosp_stay_days",
                   "hosp_rate_mth")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a rate,
# a share, a ledger per policy, a clock or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_healthy", "pols_locked", "pols_open", "pols_cancer", "unlock", "diag_first",
    "diag_rep", "trig", "insitu_ev", "pols_death", "pols_lapse", "pols_payer", "premiums",
    "claims", "claim_expenses", "maint_expenses", "expenses", "commissions", "net_cf",
    "check_pols_roll_fwd_resid", "check_cancer_roll_fwd_resid",
    "check_cycle_ledger_resid", "check_net_cf_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the three
# states, the month's deaths and lapses, the diagnoses and the in-situ events, then S's
# ledgers and rates, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_healthy", "pols_locked", "pols_open",
               "pols_cancer", "pols_death", "pols_lapse", "diag_first", "diag_rep",
               "insitu_ev", "insitu_avail", "treat_months", "adv_paid", "inc_rate",
               "mort_rate", "lapse_rate"]
OUTFLOWS = ("pols_death", "pols_lapse")
PER_POLICY = {"result_cf": (), "result_pols": tuple(RESULT_POLS[11:])}

# S's three timings and BEF_NB, the one running in force adds; and the kinds, in
# result_cf's order, and their total, ALL, S's kind None, a code of its own from stage EC.
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("DIAG", "INSITU", "HOSP", "SURGERY", "TREAT", "OUTPATIENT", "ADVANCED",
         "DISCHARGE", "LAPSE", "ALL")

# What each cell holds outside cover, before issue and from the month cover has ended, as
# its docstring says: no flow, no rate read at an age or a policy year the policy does not
# have, no stay, no draw, and the 定期 factor 1.  The type is part of the value.  A count
# is a float in every branch and a flag a bool, because the C step types a cell by the
# values it returns (USLIB-SEC-PLAN.md F3).  The guard test also calls pols_if_at at each
# timing and claims at each kind and at ALL, all 0.0 but BEF_NB and BEF_DECR, which carry
# the count; the count, BEF_NB and BEF_DECR, the three states and the cohort's share are 0
# before issue, and at t = proj_len() where every life has died by then, as at the shipped
# rates, S's pols_if(proj_len()) being 0 there alone; and every ledger is 0 before issue.
OUTSIDE_COVER = {
    "is_active": False, "cover": 0.0, "mort_rate": 0.0, "mort_rate_canc_mth": 0.0,
    "lapse_rate": 0.0, "lapse_rate_canc_mth": 0.0, "inc_rate_both": 0.0, "inc_rate": 0.0,
    "relapse_rate_mth": 0.0, "hosp_stay_days": 0.0, "hosp_rate_mth": 0.0,
    "inc_band_index": -1, "surv_canc": 1.0, "paid_months": 0.0, "adv_pay": 0.0,
    "premium_factor": 1.0,
    "pols_death": 0.0, "pols_lapse": 0.0, "premiums": 0.0, "claim_expenses": 0.0,
    "maint_expenses": 0.0, "expenses": 0.0, "commissions": 0.0, "net_cf": 0.0}

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract and the rates, each keyed by a policy year or an attained age the policy does
# not have there.  The reads that guard themselves are held by their values in
# OUTSIDE_COVER instead.
IN_COVER_ONLY = ("age", "policy_year", "mort_rate_mth", "lapse_rate_mth",
                 "sel_lapse_factor", "inc_rate_mth", "insitu_rate", "insitu_rate_mth")

# The opening state, in the table's order, and the cells running in force and compiling
# add to Cancer_JP_S's, each of which the symbol map must name: from stage EC the label,
# the decodes and the incidence band's position in Data's vectors.
STATE = ("pols_healthy_init", "pols_open_init", "insitu_avail_init", "treat_months_init",
         "adv_paid_init", "adv_capped_init", "lapse_cum_init", "cohort_frac_init",
         "premium_factor_init")
NEW_CELLS = ("pols_healthy_init", "pols_open_init", "pols_locked_init",
             *STATE[2:], "policy_count", "duration_mth_init", "duration_mth", "t_entry",
             "is_active", "end_mth", "cohort_frac", "pols_new_biz", "pols_healthy_frac",
             "unlock_frac", "pols_locked_frac", "pols_open_frac", "diag_first_frac",
             "diag_rep_frac", "trig_frac", "insitu_ev_frac", "adv_cap_eff", "point_id",
             "sex_code", "is_teiki", "is_short_pay", "is_diag_waiver", "inc_band_index")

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


def _release_all(model):
    """Release every ItemSpace ``model`` holds (:func:`_release`).

    A class's fixture does this as it closes its model, so that each point's caches are
    freed as the last reference to them goes, though they are frozen (:func:`_freeze`) and
    though pytest still holds the model while the fixture's teardown runs: closing alone
    leaves them for a collection that the freeze defers to the module's end.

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

    Each fixture that sweeps a model calls this once its sweep is done, and the splice's S
    once more for each point it sweeps (:func:`_swept`), so that the collections after it,
    automatic or :func:`_release`'s, no longer scan the millions of objects a swept model
    holds, as uslib's SEC modules freeze theirs.  The collection first means no garbage is
    frozen with them.  :func:`_collector` undoes the freezes as the module ends; a class's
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


def _committed_pipeline():
    """The committed pipeline as the file holds it, unvalidated, on a default index."""
    return pd.read_csv(model_path(SEC).parent / PIPELINE)


def _sec_inputs(tmp_path, table, pipeline=None, edits=None):
    """A copy of the product directory whose SEC table is ``table``, and whose pipeline is
    ``pipeline``, or where ``None`` the committed pipeline's rows of the points ``table``
    labels, other inputs changed by ``edits``, as :func:`jp_sec_support.temp_inputs` takes
    them; its SEC folder.  ``table`` is indexed by ``point_id``, or holds it as a column on
    a default index, as the generator writes it."""
    edits = dict(edits or {})
    if pipeline is None:
        labels = table["point_id"] if "point_id" in table.columns else table.index
        pipeline = _committed_pipeline()
        pipeline = pipeline[pipeline["point_id"].isin(labels)].reset_index(drop=True)
    edits[PIPELINE] = pipeline
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, pipeline_edit=None, edits=None):
    """Cancer_JP_SEC read from a copy whose SEC table is ``edit(_committed())`` and whose
    pipeline is ``pipeline_edit(_committed_pipeline())``."""
    pipeline = None if pipeline_edit is None else pipeline_edit(_committed_pipeline())
    folder = _sec_inputs(tmp_path, edit(_committed()), pipeline, edits)
    return mx.read_model(folder, name=_name("edited"))


# The labels an extract gives the committed rows, in their order: no row's position plus
# one, so that a refusal naming a point by ``idx + 1`` names another.
EXTRACT_LABELS = tuple(range(125, 100, -1))


def _extract_label(point):
    """The label committed point ``point`` takes in an extract labelled
    :data:`EXTRACT_LABELS`, otherwise than by position."""
    return dict(zip(_committed().index, EXTRACT_LABELS))[point]


def _relabel_pipeline(pipeline):
    """``pipeline`` with each committed label written as the extract's, a label the table
    does not hold left as it is, and a pipeline without the column as it is."""
    if "point_id" not in pipeline.columns:
        return pipeline
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    return pipeline.assign(point_id=[relabel.get(p, p) for p in pipeline["point_id"]])


def _read_extract(tmp_path, edit=None, pipeline_edit=None, edits=None):
    """Cancer_JP_SEC read from a copy whose SEC table is ``edit(_committed())`` and whose
    pipeline is ``pipeline_edit(_committed_pipeline())``, each edited by its own labels and
    then labelled :data:`EXTRACT_LABELS`, so that a refusal naming a point by its position,
    ``idx + 1``, names another (:func:`_on_extract`)."""
    table = edit(_committed()) if edit is not None else _committed()
    pipeline = (pipeline_edit(_committed_pipeline()) if pipeline_edit is not None
                else _committed_pipeline())
    labels = dict(zip(_committed().index, EXTRACT_LABELS))
    folder = _sec_inputs(tmp_path, table.rename(index=labels), _relabel_pipeline(pipeline),
                         edits)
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
    printed ``74.0`` where the compiled model will print ``74`` among them, fails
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
    """Evaluate on an S point what the splice compares: the sweep, and two cells more.

    :func:`jp_sec_support.sweep` reaches ``Cancer_JP_S``'s ``pols_if_at(t, "BEF_DECR")``
    nowhere, since S's ``pols_if`` is a recursion of its own, and an SEC point's ``unlock``
    nowhere, since its recursions run on the shares, :func:`unlock_frac` among them; a
    cell a model never evaluates is compared nowhere.  Each is evaluated here over the
    frame, so the splice, the future comparison and the scaling test see them too.  The
    timing is passed through :func:`_code`, so the same sweep serves both models.
    """
    sweep(proj)
    bef_decr = _code(proj, "BEF_DECR")
    for t in range(proj.proj_len()):
        proj.pols_if_at(t, bef_decr)
        proj.unlock(t)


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


REPORTS = ("result_cf", "result_pols")


def _floored(s_proj, month):
    """The cells, and ``result_cf``'s columns, a comparison with S point ``s_proj`` from S
    month ``month`` on holds at an absolute floor, each mapped to its floor.

    :data:`AT_THE_CAP`, and the treatment claim's column, at the residuals' floor of 1e-9
    where the treatment ledger's room, ``K - M``, falls below 1e-4 months in some month of
    S's frame from ``month`` on, so that the ulps by which the two models' ledgers part
    are no longer small beside the draw.  Where the 先進医療 ledger's room, ``adv_cap -
    V``, falls below 1 yen, :data:`ADV_AT_THE_CAP`, the draw and the ledger's residual, at
    three ulps of the cap for each month compared, the most by which the two models'
    ledgers' roundings part, and ``claims``, the report and the 先進医療 claim's column,
    which the draw reaches, at the residuals' floor.  None elsewhere.  Returns ``(cells,
    columns)``.
    """
    cells, columns = {}, {}
    months = range(month, s_proj.proj_len())
    if any(s_proj.treat_cap() - s_proj.treat_months(t) < 1e-4 for t in months):
        cells.update(dict.fromkeys(AT_THE_CAP, 1e-9))
        columns["claims_treat"] = 1e-9
    cap = s_proj.adv_cap
    if any(cap - s_proj.adv_paid(t) < 1.0 for t in months):
        cells.update(dict.fromkeys(("claims", "result_cf"), 1e-9))
        cells.update(dict.fromkeys(ADV_AT_THE_CAP, 3 * len(months) * math.ulp(cap)))
        columns["claims_advanced"] = 1e-9
    return cells, columns


def _insitu_steps(s_proj, sec_proj, month):
    """Where SEC's ``insitu_used`` moves otherwise than S's from S month ``month`` on.

    In force the ledger is based at ``1 - insitu_avail_init()``, where S's adds up from
    issue a share of each month's never-diagnosed lives, so its level parts from S's by the
    rounding of S's sum (JPLIB-SEC-PLAN.md §6.7), and what is compared is each month's
    increment, ``insitu_used(t) - insitu_used(t - 1)``, against S's at ``t + month``, to
    1e-9 relative with the residuals' floor of 1e-9: the increment is itself a difference
    of two levels, whose rounding is all that is left of it when it is 0.
    """
    found = []
    for t in range(sec_proj.t_entry() + 1, sec_proj.proj_len()):
        a = s_proj.insitu_used(t + month) - s_proj.insitu_used(t + month - 1)
        b = sec_proj.insitu_used(t) - sec_proj.insitu_used(t - 1)
        if not abs(a - b) <= 1e-9 * abs(a) + 1e-9:
            found.append(f"insitu_used's increment at t = {t}: S {a!r}, SEC {b!r}")
    return found


def _unlock_steps(s_proj, sec_proj, month):
    """Where SEC's ``unlock`` departs from S's from S month ``month`` on.

    The cohort whose cycle ends at the valuation instant unlocks there, and S's state at
    month ``month`` already holds it in ``pols_open``: so a row in force opens with it in
    ``pols_open_init``, and has no cohort left to unlock at ``t = 0``, where S's
    ``unlock(month)`` is that cohort (JPLIB-SEC-PLAN.md §6.7, *E -- the opening state*).
    On a row in force, SEC's ``unlock(0)`` must be the float 0.0; and from ``t = 1``, or
    from ``t_entry()`` on a row not yet in force, each month must be S's at ``t + month``,
    to 1e-9 relative with no absolute floor, as :func:`_compare` holds every other cell.
    """
    found, first = [], sec_proj.t_entry()
    if month > 0:
        got = sec_proj.unlock(0)
        if got != 0.0 or type(got) is not float:
            found.append(f"unlock at t = 0 on a row in force: {got!r}, not 0.0")
        first = 1
    for t in range(first, sec_proj.proj_len()):
        a, b = s_proj.unlock(t + month), sec_proj.unlock(t)
        if not (a == b or abs(a - b) <= 1e-9 * max(abs(a), abs(b))):
            found.append(f"unlock at t = {t}: S {a!r}, SEC {b!r}")
    return found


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
    when an opening state comes back from the CSV one ulp off; and the cells, and the claim
    columns, :func:`_floored` names on a row whose treatment or 先進医療 ledger reaches its
    cap, each at its floor.  Then ``insitu_used``'s increments, where ``exempt`` drops the
    ledger itself (:func:`_insitu_steps`), and ``unlock`` from ``t = 1`` on, where it drops
    that (:func:`_unlock_steps`).  Returns the mismatch lines, empty when the row is S's.
    """
    floored, floored_columns = _floored(s_proj, month)
    found = []
    for report in REPORTS:
        keep = columns if report == "result_cf" else None
        if report == "result_cf" and floored_columns:
            keep = [c for c in (keep or s_proj.result_cf().columns)
                    if c not in floored_columns]
            for column, floor in floored_columns.items():
                found += [f"{report}: {line}" for line in frame_mismatches(
                    s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
                    columns=[column], atol=floor)]
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, t_offset=month,
                         exempt=exempt | RESIDUALS | set(floored), atol=0.0)
    found += _mismatches(s_proj, sec_proj, t_offset=month,
                         exempt=exempt | (set(s_proj.cells) - (RESIDUALS - set(floored))))
    for floor in sorted(set(floored.values())):
        held = {cell for cell, f in floored.items() if f == floor}
        found += _mismatches(s_proj, sec_proj, t_offset=month,
                             exempt=exempt | (set(s_proj.cells) - held), atol=floor)
    if "insitu_used" in exempt and "insitu_used" not in TWIN_EXEMPT_DEFAULT:
        found += _insitu_steps(s_proj, sec_proj, month)
    if "unlock" in exempt and "unlock" not in TWIN_EXEMPT_DEFAULT:
        found += _unlock_steps(s_proj, sec_proj, month)
    return found


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), at the assumptions both models are read
    under: frame by frame, then cell by cell over every cell of S's but
    :data:`SPLICE_EXEMPT`.  The shipped 1% expense inflation runs from issue in S and from
    the valuation date here (D7), so :data:`INFLATED`'s two columns, and
    :data:`INFLATION_CELLS`, differ by design and are left out; the inflation test holds
    them.  Every other column and cell must agree, to 1e-9 relative, with no absolute floor
    but on the residuals and on a ledger's draw at its cap (:func:`_floored`).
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


def _rows_of(table, core, grid, under=()):
    """The labels of ``table`` a test of :data:`GRIDS` projects in ``grid``: on the core the
    rows ``core`` names, as (row_kind, S point, source_mth), read at the shipped References
    (:func:`_label`), and those ``under`` names, as (S point, source_mth), read under
    References of their own (:func:`_under`); and on the full grid every other row, so that
    the two grids together project every row once."""
    rows = {*(_label(table, *row) for row in core), *(_under(table, *row) for row in under)}
    return [label for label in table.index if (label in rows) == (grid == "core")]


def _sec_of(spliced, s_point):
    """The splice's SEC model, which reads every S point's rows, the variants' among
    them: no variant is off the contract's menu."""
    return spliced[1]


# The committed rows C4's also itself is run on by default, one of each kind, as (row_kind,
# S point, source_mth): the anchor cell's twin, the anchor cell restated at 12 and the
# no-waiver point issued 13 months on, points 1, 9 and 21; every committed row with
# JPLIB_SEC_FULL=1 (J6).  The stand-in, which records what the also asks, runs on every row
# of either run (TestTheSplice's codes test).
ALSO_CORE = (("twin", 1, 0), ("derived", 1, 12), ("future", 7, -13))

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
    """Cancer_JP_SEC read in place, as committed, and swept once, cold; what it met.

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
    _release_all(model)
    model.close()


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """Cancer_JP_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="module")
def s_model():
    """Cancer_JP_S read in place, as committed, with every point swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it.  The swept model is then frozen out of the collector (:func:`_freeze`).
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
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both: ``(s,
    sec)``.

    S is read from a copy of the product directory whose table has the variants appended.
    SEC runs on the same assumption tables, and on a model point table and a pipeline of
    its own, built by the generator from the registered spec with its rows replaced by the
    cases this run selects, the core or the full grid (:func:`_selected`), and no row under
    References of its own, out of this S model, so each row opens with the state of the
    very run it is compared with, its locked cohorts among it.  No input table moves with
    ``d``: Cancer's one valuation-clock input is the ``inflation_rate`` Reference.  Each S
    point is swept by the first case that compares a row of it (:func:`_swept`), and stays
    swept, frozen out of the collector, so the default run sweeps only the points its core
    reads, nine of the eleven; each SEC row is projected by the case that compares it and
    released once compared, and collected (:func:`_settle`).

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
                               future=tuple(_selected(FUTURES, CORE_FUTURES)),
                               derived_refs={})
    table, companions = build_sec_table(spec, s)
    assert set(companions) == {PIPELINE}
    sec_folder = _sec_inputs(root / "sec", table, companions[PIPELINE])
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


def _excess(x, t):
    """The selective-lapse loading's argument in month ``t``, ``w_cum - w_ref``."""
    return x.lapse_cum(t) - x.sel_lapse_ref


def _locked_at_entry(x):
    """The locked share a row opens with: its pipeline's lags summed, as the chain's base
    sums them."""
    return x.pols_locked_frac(x.t_entry())


def _premium_end(x):
    """The policy month a 65歳払済 point's premiums end in, 12 (65 - x); None on 終身払."""
    return 12 * (65 - x.issue_age()) if x.prem_period_type() == "to_65" else None


def _cap_binds(x, t):
    """Whether the mortality cap binds in month ``t``: the loaded rate at 1 or past it,
    before ``net_of_cancer`` scales it."""
    return x.is_active(t) and x.mort_be_factor * x.mort_rate_at_age(
        x.age(t) + x.mort_age_offset) >= 1.0


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use: a
# lapse ratio and a cohort's share, a share locked and one out of its cycle, a pipeline
# partly filled, the 上皮内 allowance part used, each ledger under way, a repricing carried,
# the loading's argument past 0, inside the waiting period, each room binding at t = 0, the
# premium end and a 定期 renewal there.  Later in the frame, every branch and both sides of
# each min and max the full grid reaches: the lapse table's last year, the loading's max,
# cover attaching, a cohort unlocking and a repeat diagnosis, each band's edge crossed, the
# sex clamp binding, the treatment room binding and not and its draw at 0, the 先進医療
# room binding and not, a 定期 repricing, the premium end, the diagnosed lapsing, the
# mortality cap binding, the validity adjustment on new business and a frame's end with
# lives.  The adv_capped flag is never 1 on the splice's rows, the ledger reaching the cap
# only at a monthly frequency of 1 with nobody newly diagnosed, and the 上皮内 allowance
# never 0; both are held by the K14 tests.
AT_VALUATION = {
    "a lapse ratio carried": lambda x: x.lapse_cum_init() > 0.0,
    "the cohort's share below 1": lambda x: x.cohort_frac_init() < 1.0,
    "a share locked in its cycle": lambda x: _locked_at_entry(x) > 0.0,
    "a share out of its cycle": lambda x: x.pols_open_init() > 0.0,
    "a pipeline partly filled": lambda x: (
        0 < x.duration_mth_init() - x.wait_months() < x.cycle_months() - 1),
    "a pipeline full": lambda x: (
        x.duration_mth_init() - x.wait_months() >= x.cycle_months() - 1),
    "the 上皮内 allowance part used": lambda x: x.insitu_avail_init() < 1.0,
    "a treatment ledger carried": lambda x: x.treat_months_init() > 0.0,
    "a 先進医療 ledger carried": lambda x: x.adv_paid_init() > 0.0,
    "a repricing carried": lambda x: x.premium_factor_init() > 1.0,
    "the loading's argument past 0 at t = 0": lambda x: _excess(x, 0) > 0.0,
    "inside the waiting period at t = 0": lambda x: (
        0 < x.duration_mth_init() < x.wait_months()),
    "the treatment room binding at t = 0": lambda x: (
        x.is_active(0) and x.paid_months(0) < x.treat_prob),
    "the 先進医療 room binding at t = 0": lambda x: (
        x.is_active(0) and x.adv_rider() and x.adv_pay(0) < x.adv_sev),
    "the premium end at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.duration_mth_init() == _premium_end(x)),
    "a 定期 renewal at t = 0": lambda x: (
        x.chassis() == "teiki" and x.duration_mth_init() > 0
        and x.duration_mth_init() % int(x.renewal_months) == 0),
}
IN_FRAME = {
    "inside the lapse table": lambda x, t: x.policy_year(t) <= x.data.lapse_last_year(),
    "past the lapse table's last year": lambda x, t: (
        x.is_active(t) and x.policy_year(t) > x.data.lapse_last_year()),
    "the loading's argument at 0": lambda x, t: _excess(x, t) <= 0.0,
    "the loading's argument past 0": lambda x, t: _excess(x, t) > 0.0,
    "cover attaching": lambda x, t: (
        t > 0 and x.is_active(t - 1) and x.cover(t) == 1.0 and x.cover(t - 1) == 0.0),
    "a cohort unlocking": lambda x, t: x.unlock(t) > 0.0,
    "a repeat diagnosis": lambda x, t: x.diag_rep(t) > 0.0,
    "an incidence band edge crossed": lambda x, t: (
        t > 0 and x.is_active(t - 1) and x.is_active(t)
        and x.inc_band_at_age(x.age(t)) != x.inc_band_at_age(x.age(t - 1))),
    "a stay band edge crossed": lambda x, t: (
        t > 0 and x.is_active(t - 1) and x.is_active(t)
        and x.hosp_stay_days(t) != x.hosp_stay_days(t - 1)),
    "the sex clamp binding": lambda x, t: (
        x.is_active(t)
        and x.sex_factor(x.inc_band_at_age(x.age(t)) + 2.5) in (0.0, 2.0)),
    "the treatment room binding": lambda x, t: (
        x.is_active(t) and 0.0 < x.paid_months(t) < x.treat_prob),
    "the treatment room not binding": lambda x, t: (
        x.is_active(t) and x.paid_months(t) == x.treat_prob),
    "the treatment draw at 0": lambda x, t: x.is_active(t) and x.paid_months(t) == 0.0,
    "the 先進医療 room binding": lambda x, t: (
        x.is_active(t) and x.adv_rider() and x.adv_pay(t) < x.adv_sev),
    "the 先進医療 room not binding": lambda x, t: (
        x.is_active(t) and x.adv_rider() and x.adv_pay(t) == x.adv_sev),
    "a 定期 repricing": lambda x, t: (
        t > 0 and x.is_active(t) and x.premium_factor(t) != x.premium_factor(t - 1)),
    "the premium ended": lambda x, t: x.is_active(t) and x.prem_payable(t) == 0.0,
    "the diagnosed lapsing": lambda x, t: x.lapse_rate_canc_mth(t) > 0.0,
    "the mortality cap binding": lambda x, t: _cap_binds(x, t) and x.pols_if(t) > 0.0,
    "the validity adjustment on new business": lambda x, t: (
        x.pols_new_biz(t) > 0.0 and x.void_prob() > 0.0),
    "a frame's end with lives": lambda x, t: (
        t == x.proj_len() - 1 and x.pols_if(t) > 0.0),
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
# What the splice's other tests ask of it: the values outside cover, and every
# state S reaches


# The ledgers and shares each 0 before issue, beside the counts.
BEFORE_ISSUE = ("lapse_cum", "cohort_frac", "pols_healthy_frac", "pols_locked_frac",
                "pols_open_frac", "insitu_avail", "insitu_used", "treat_months",
                "adv_paid")


def _outside_cover_faults(p, where, carried=False):
    """Where ``p``, an ItemSpace that has evaluated nothing, departs from OUTSIDE_COVER.

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each of its four timings, and
    ``claims`` at each kind and its total, ``ALL``, in every month before issue and at
    ``t = proj_len()``, the first month after cover, which the count's look-ahead reads,
    against :data:`OUTSIDE_COVER`; the count and the three states, and the cohort's share,
    0 there too, and every ledger and share of :data:`BEFORE_ISSUE` 0 before issue.  Under
    References that leave lives at the end of cover, ``carried``, the count, the states
    and the cohort's share at ``t = proj_len()`` are those lives, as S's are, and are not
    asked there.  Then whether any of :data:`IN_COVER_ONLY` was evaluated at a month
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
    for t in range(p.t_entry()):
        for name in BEFORE_ISSUE:
            ask(name, (t,), 0.0)
    for t in [*range(p.t_entry()), end]:
        held = TIMINGS if t < end or not carried else ("BEF_LAPSE", "AFT_DECR")
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [(name, (t,), 0.0) for name in ("pols_if", "pols_healthy", "pols_locked",
                                                 "pols_open", "cohort_frac")
                  if t < end or not carried]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in held]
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


def _every_state_months(start, end, prem_end):
    """The S months a point whose S frame runs from ``start`` to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month to 28,
    the first after the waiting period and the first cycle, through which a pipeline fills,
    the first cycle runs out and ``Data``'s rules for a policy not yet in force end; the
    months either side of 36; each anniversary to the 21st, where the lapse table ends, and
    every fifth after it, where the incidence and stay bands step for issue ages that are
    multiples of five, as every S point's is, with the month before each, the 定期
    renewals among them; the premium end and the months either side of it; and the last
    13 months, the mortality cap among them, and the months after it, which hold no
    policy.  With ``JPLIB_SEC_FULL=1``, every month.  Each after ``start``, the twin's
    month.
    """
    if SEC_FULL:
        return list(range(start + 1, end))
    months = {*range(1, 29), 35, 36, 37, *range(end - 13, end),
              *(m for a in range(12, end, 12) if a <= 252 or a % 60 == 0
                for m in (a - 1, a))}
    if prem_end is not None:
        months |= {prem_end - 1, prem_end, prem_end + 1}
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
                                                             _premium_end(p))]
    return found


def _restated(root, s, states, points):
    """The twins of ``points`` of ``s`` and a row in force at each of ``states``, ``(S
    point, month)``, built by the generator out of ``s`` into a copy of the product
    directory, with their pipeline: ``(folder, table)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=(), derived_refs={})
    table, companions = build_sec_table(spec, s)
    policies = s.Data.model_point_table().loc[list(points), "policy_id"]
    table = table[table["source_policy_id"].isin(policies)]
    pipeline = companions[PIPELINE]
    pipeline = pipeline[pipeline["point_id"].isin(table["point_id"])].reset_index(drop=True)
    return _sec_inputs(root, table, pipeline), table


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
    ``refs`` set first: ``Data``'s refusal of the table or the pipeline, or each row's
    ``proj_len()``'s, each by the line that names it.  Each row is released once asked
    (:func:`_release`)."""
    model = mx.read_model(folder, name=_name("every"))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        try:
            model.Data.model_point_table()
            model.Data.locked_pipeline()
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


# The References under which S's 先進医療 ledger reaches its cap: a monthly frequency of 1,
# at which a cohort no diagnosis dilutes draws the ledger to the cap, as the rows read under
# References of their own do.
CAPPED_REFS = {"adv_freq": 12.0}

# The S point the default run restates under CAPPED_REFS, F45 whole of life, whose ledger
# reaches the cap from its month 661, committed points 23 and 24 restated either side of
# it; the full grid restates every 先進医療 point (J6).
CAPPED_CORE = 7


# ---------------------------------------------------------------------------
# The splice: T2, T3 and what their rows show
#
# Every test that reads the splice's models is in this class, whose fixtures they are, so
# that the two models are closed before the committed model is swept (spliced).


class TestTheSplice:
    """T2 and T3 on the splice's grid, and the tests that read its models or its rows'
    records: the rules, the guards on its future rows, the block, the core's reach and
    every state S reaches."""

    # ---------------------------------------------------------------------------
    # T2 -- the splice

    @pytest.mark.parametrize(
        "kind, s_point, month",
        [_case(case, CORE_SPLICES, _case_id(*case)) for case in SPLICES])
    def test_an_in_force_point_continues_its_s_projection(self, spliced, splice_records,
                                                          kind, s_point, month):
        """Opened with S's state at month d, the point is S from d on, in every cell of S's.

        This is the test that says the opening state is complete: a state column the SEC row
        did not carry, or carried from the wrong instant, would make SEC part from S here,
        and nowhere else, because on a point issued at ``t = 0`` the two clocks coincide and
        the opening state is the issue value.  For the same reason it is the test that
        catches a policy month passed as ``t`` (R1a) and a recursion based at the wrong
        month.  The frame comparisons read SEC row ``t`` against S row ``t + d`` in every
        column of ``result_cf`` and ``result_pols`` both reports hold, and fail frames that
        end apart.  The cell comparison then evaluates every cell of S's but
        :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month
        ``d`` on, moved onto SEC's clock: the counts at every timing, the three states and
        the cohorts unlocking, the lapse ratio and its loading, the 上皮内 allowance, the
        treatment and 先進医療 ledgers and their rooms, and the 定期 factor among them.  Each
        compares to 1e-9 relative with no absolute floor, but the residuals, which keep the
        floor of 1e-9, and point 4's draw once its ledger reaches the cap, held there with
        them; ``insitu_used``'s increments, where its level is based afresh; and ``unlock``
        from ``t = 1``, the cohort whose cycle ends at the valuation instant being open
        already, and 0 at ``t = 0`` (:func:`_compare`).  An S cell this model lacked would
        fail it.

        The months where a cohort unlocks are the ones that see the pipeline carried wrong:
        a lag lost, or carried a month early or late, moves the open share and every repeat
        diagnosis from the month its cycle ends, and no earlier.  The months where a room
        binds are the ones that see a ledger's column carried wrong: at the shipped
        References only point 4's treatment room binds, so the 先進医療 ledger lost at the
        valuation date moves no cash flow, but under the splice's cap its room binds on
        every point with the rider, and its column decides the benefit.  The row is then
        recorded for the rules test and released (:func:`_settle`).
        """
        s, sec = spliced[0], _sec_of(spliced, s_point)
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
    def test_future_new_business_is_the_s_projection_k_months_on(
            self, spliced, splice_records, s_point, k):
        """Issued k months after the valuation date, the point is S's projection k months
        on.

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of cover, in
        ``result_cf`` and every column of ``result_pols`` S's has, and every
        cell of S's but :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its
        own frame, moved ``k`` later.  Each compares as the splice compares, with no
        absolute floor but on the residuals (:func:`_compare`).  Before issue every column
        of ``result_cf`` and ``result_pols`` is an exact zero, and the policies arrive in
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
        s, sec = spliced[0], _sec_of(spliced, s_point)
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
          negative on a point in force past it.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion
          based at ``t == 0`` reads the pre-issue zeros, so no number shows it and no
          argument goes negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`).
        * And no call of the full sweep raised.

        Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a
        row no case has scanned is scanned here.  The core case covers the core's rows, the
        full case every other row of the full grid, with ``JPLIB_SEC_FULL=1``.  The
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
    # Outside cover and the block, on the splice's rows

    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced):
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

        On every committed point, in every month before issue and in the first month after
        cover, ``t = proj_len()``, which the count's look-ahead reads, on a model that
        evaluates nothing else; the counts carried, the three states, the cohort's share and
        the ledgers are 0 before issue, and the counts 0 at ``t = proj_len()`` too, as
        ``Cancer_JP_S``'s ``pols_if(proj_len())`` is.  So afterwards none of
        :data:`IN_COVER_ONLY` may hold a value from outside cover: ``is_active``'s docstring
        promises that outside cover no cell evaluates a rate, and no table is read at an
        attained age or a policy year the policy does not have.

        The committed table's one point issued after the valuation date is the no-waiver
        point, so the same scan runs on the splice's future rows, the core's or, with
        ``JPLIB_SEC_FULL=1``, all of them: the 定期 point, the 65歳払済 point and the variant
        on a 12-month cycle among them.  Each row is made afresh first and released after.
        The splice's mortality net of cancer deaths leaves the terminal age's rate below 1,
        0.72 a year, so on those rows lives remain at the end of cover, as in S, and the
        counts at ``t = proj_len()`` are not asked; T3 compares the last month's survivors,
        which read them, with S's.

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
        for s_point, k in futures:
            sec = _sec_of(spliced, s_point)
            key = _row_key(sec, "future", s_point, -k)
            if key in sec.Projection.itemspaces:
                _release(sec, key)
            try:
                faults += _outside_cover_faults(
                    projection(sec, key), _case_id("future", s_point, -k), carried=True)
            finally:
                _release(sec, key)
        assert futures and not faults, (
            f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))

    def test_the_points_sum_row_by_row_into_a_block(self, spliced):
        """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

        S point 1's twin, the point restated at month 12 and the point issued 12 months on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..935 and equal S's frame
        added to itself moved 12 months earlier and 12 months later.  A model whose frames
        sat on the policy clock would fail it.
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

    # ---------------------------------------------------------------------------
    # The core grid's reach

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: both chassis, both
        sexes, both premium periods, each waiver trigger, each cycle, each treatment cap,
        each rider and repeats conditioned on treatment; and each kind of valuation month:
        inside the waiting period and at its end, an anniversary, ``C + W`` and ``W + 2C``,
        the lapse ratio's crossing, a 定期 renewal and the month after it, the premium end, a
        stay band's edge, the 100+ band, the mortality cap's month and the last covered
        months.  And of some core future case: issued off the valuation anniversaries and on
        them, more than a year on, each chassis, no waiver, the 65歳払済 period and a 12-month
        cycle.

        Then, on the splice's models, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, a room binding, the premium end and a renewal at ``t = 0``; and every branch
        and both sides of every ``min`` and ``max`` the full grid reaches: the lapse table's
        last year, the loading's argument either side of 0, cover attaching, a cohort
        unlocking, a repeat, each band's edge, the sex clamp, each room binding and not, the
        treatment draw at 0, a repricing, the premium end, the diagnosed lapsing, the
        mortality cap, the validity adjustment and a frame's end with lives.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``JPLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = _s_table_with_variants()

        def at(p, column):
            return s_table.at[p, column]

        def age(p, d):
            return int(at(p, "issue_age")) + d // 12

        splices = {
            **{f"the {c} chassis": (lambda k, p, d, c=c: at(p, "chassis") == c)
               for c in ("shushin", "teiki")},
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            **{f"the {w} premium period": (lambda k, p, d, w=w: at(p, "prem_period") == w)
               for w in ("whole_life", "to_65")},
            **{f"the {w} waiver trigger": (
                lambda k, p, d, w=w: at(p, "waiver_trigger") == w)
               for w in ("cancer_diag", "none", "disability")},
            **{f"a {n}-month cycle": (lambda k, p, d, n=n: at(p, "cycle_months") == n)
               for n in (24, 12)},
            **{f"a {n}-month treatment cap": (lambda k, p, d, n=n: at(p, "treat_cap") == n)
               for n in (60, 12)},
            **{f"the {m}": (lambda k, p, d, m=m: bool(at(p, m)))
               for m in ("adv_rider", "disch_rider", "repeat_conditioned")},
            "no 先進医療 rider": lambda k, p, d: not bool(at(p, "adv_rider")),
            "inside the waiting period": lambda k, p, d: d < int(at(p, "wait_months")),
            "at the waiting period's end": lambda k, p, d: d == int(at(p, "wait_months")),
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "at C + W": lambda k, p, d: d == int(at(p, "cycle_months")) + int(
                at(p, "wait_months")),
            "at W + 2C": lambda k, p, d: d == 2 * int(at(p, "cycle_months")) + int(
                at(p, "wait_months")),
            "at the lapse ratio's crossing": lambda k, p, d: 34 <= d <= 39,
            "on a 定期 renewal": lambda k, p, d: at(p, "chassis") == "teiki" and d % 120 == 0,
            "a month after a 定期 renewal": lambda k, p, d: (
                at(p, "chassis") == "teiki" and d % 120 == 1),
            "at the premium end": lambda k, p, d: (
                at(p, "prem_period") == "to_65"
                and d == 12 * (65 - int(at(p, "issue_age")))),
            "on a stay band's edge": lambda k, p, d: (
                d % 12 == 0 and age(p, d) in (35, 65, 75)),
            "in the 100+ band": lambda k, p, d: age(p, d) >= 100,
            "in the mortality cap's month": lambda k, p, d: d == COVER[p] - 12,
            "in the last covered months": lambda k, p, d: d >= COVER[p] - 2,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            **{f"the {c} chassis": (lambda p, k, c=c: at(p, "chassis") == c)
               for c in ("shushin", "teiki")},
            "no waiver": lambda p, k: at(p, "waiver_trigger") == "none",
            "the 65歳払済 period": lambda p, k: at(p, "prem_period") == "to_65",
            "a 12-month cycle": lambda p, k: at(p, "cycle_months") == 12,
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

    # ---------------------------------------------------------------------------
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, s_model, spliced, tmp_path):
        """Every state ``Cancer_JP_S`` reaches is a valid opening state (T5).

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in
        force can be, so they must accept each state the S model reaches: a rule exercised
        only on the rows the other tests choose could refuse a state S reaches elsewhere
        (D6).  So each point of S is restated in force by the generator at the edges of its
        windows, or with ``JPLIB_SEC_FULL=1`` at every month of its frame
        (:func:`_every_state_months`), into one table beside its twins, with its pipeline:
        ``Data`` reads both, and no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2,
        T5, precised at M10).  The splice's References move every state but the 先進医療 flag:
        the age offset the count, the loading the never-diagnosed share and with it every
        share and ledger that follows a diagnosis, and the repricing the 定期 factor.  A
        monthly 先進医療 frequency of 1 moves the 先進医療 ledger alone, and flags it at its cap.
        So the test runs on each set of inputs on which those states differ
        (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*), and asserts which states each
        moves:

        * S as shipped, its eight points under its own References, the switches off, as T1
          and the committed rows read it (``s_model``), where the mortality cap takes every
          count to 0 in the terminal age's first month and the months after it hold no
          policy;
        * the splice's, its points and the variants of a 12-month cycle, the disability
          waiver and conditioned repeats under :data:`SPLICED_REFS`, the switches on;
        * S's 先進医療 point 7 under :data:`CAPPED_REFS`, whose ledger reaches the cap
          (:data:`CAPPED_CORE`), or with ``JPLIB_SEC_FULL=1`` every 先進医療 point.

        ``Cancer_JP_SEC`` refuses no state ``Cancer_JP_S`` reaches on these inputs, so none
        is set aside.
        """
        s = spliced[0]
        menu = list(s.Data.model_point_table().index)
        capped = mx.read_model(model_path(TWIN), name=_name("s_capped"))
        try:
            for ref, value in CAPPED_REFS.items():
                setattr(capped.Projection, ref, value)
            table = capped.Data.model_point_table()
            riders = [p for p in S_POINTS if bool(table.at[p, "adv_rider"])
                      and (SEC_FULL or p == CAPPED_CORE)]
            sets = {"shipped": (s_model, list(S_POINTS), {}),
                    "spliced": (s, menu, SPLICED_REFS),
                    "capped": (capped, riders, CAPPED_REFS)}
            found, states = {}, {}
            for tag, (model, points, refs) in sets.items():
                reached = _states(model, points)
                folder, rows = _restated(tmp_path / tag, model, reached, points)
                assert len(rows) == len(points) + len(reached)
                states[tag] = rows.set_index(["source_policy_id", "source_mth"])
                refused = _refused_in_force(folder, refs)
                if refused:
                    found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
        finally:
            _release_all(capped)
            capped.close()
        assert not found, found
        shipped, splice, cap = states["shipped"], states["spliced"], states["capped"]
        assert _states_apart(shipped, splice) == set(STATE) - {"adv_capped_init"} | {
            "policy_count"}
        assert _states_apart(shipped, cap) == {"adv_paid_init", "adv_capped_init"}
        for table in (shipped, splice):
            assert (table["adv_capped_init"] == 0).all()
        assert (cap["adv_capped_init"] == 1).any()
        count = shipped["policy_count"]
        assert (count == 0.0).any() and (count > 0.0).any()
        assert (splice["premium_factor_init"] > 1.0).any()

    # ---------------------------------------------------------------------------
    # C4's also, on every row of the splice

    def test_the_c4_comparisons_ask_every_code_on_every_row(self, spliced):
        """C4's ``also`` asks every code its cells take, in every month of every row.

        Nothing in a comparison shows what it leaves out: dropped from
        :func:`_cancer_c4_also`, a code is simply not compared, and no formula reads the
        count at ``BEF_DECR``, ``BEF_LAPSE`` or ``AFT_DECR``, only at ``BEF_NB``, the
        roll-forward's look-ahead.  So the cells of a code are read from the model, each of
        a month and a timing or a kind (:func:`_coded_cells`), the count and the claims;
        and what each takes is derived in modelx, not read from :data:`CODED`: on a fresh
        read of the committed model, and on every row of the splice grid this run selects,
        the twins, the rows restated in force and the future rows among them, each such
        cell is asked every code in the caches' one inner width, 0 to 9, in the row's first
        month on the books, and the codes it takes are those it does not refuse, ``invalid
        timing`` or ``invalid kind`` (:func:`_codes_taken`): the count's four timings,
        whose 4 to 9, inside the width, the count refuses, and the claims' nine kinds and
        their total, ``ALL``, which fill the width.  :data:`CODED` must name exactly the
        codes each takes, by the model's own References, row by row.

        Then :func:`_cancer_c4_also` is run on a stand-in of each of those rows
        (:class:`_Asked`), one at a time, which records what the also itself asks: it must
        ask each cell of a code at every code the cell takes on the row, in every month of
        the frame and the month after it, and no other, so that a code left out, or one
        too many, on one kind of row fails here, where a union over the rows would pass
        it.  On one committed row of each kind, :data:`ALSO_CORE`, the also is run on the
        row itself too, and raises nothing, and with ``JPLIB_SEC_FULL=1`` on every committed
        row (J6).  And it must be the spec's ``c4_also``, which the conventions' C4 on the
        committed points passes (``jp_sec_support.spec_c4_also``).  Needs no compiler.
        """
        width, found, rows = _inner_width(), [], 0
        fresh = mx.read_model(model_path(SEC), name=_name("codes"))
        try:
            table = fresh.Data.model_point_table()
            assert sorted(kind for kind, *_ in ALSO_CORE) == sorted(set(table["row_kind"]))
            also = set(table.index) if SEC_FULL else {_label(table, *row)
                                                      for row in ALSO_CORE}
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
                    _cancer_c4_also(stand_in)
                    months = range(p.proj_len() + 1)
                    want = {cell: {(t, code) for t in months for code in codes_}
                            for cell, codes_ in taken.items()}
                    if stand_in.asked != want:
                        apart = {cell: sorted(stand_in.asked.get(cell, set())
                                              ^ want.get(cell, set()))[:4]
                                 for cell in {*want, *stand_in.asked}
                                 if stand_in.asked.get(cell) != want.get(cell)}
                        found.append(f"{where}: asked or missed {apart}")
                    if name == "committed" and label in also:
                        try:
                            _cancer_c4_also(p)
                        except Exception as err:    # reported with the row
                            found.append(f"{where}: the also raised {_raised(err)}")
                    rows += 1
                    if name != "committed":
                        _release(model, key)
        finally:
            _release_all(fresh)
            fresh.close()
        assert rows > len(_committed()) and not found, (rows, found[:10])
        assert SPEC.c4_also is _cancer_c4_also, SPEC.c4_also
        assert spec_c4_also(SEC) is _cancer_c4_also


def test_a_row_s_leaves_with_no_lives_moves_no_money_and_its_in_situ_ledger_parts(
        tmp_path):
    """A row S leaves with no lives moves no money; its in-situ ledger alone parts from S's.

    At the shipped References S's mortality takes every life at the end of the terminal
    age's first month, the annual rate capped at 1 converting to a monthly 1
    (JPLIB-SEC-PLAN.md §6.7): S point 1's never-diagnosed lives are a few billionths at S
    month 912 and none from 913 on.  A row derived from it there opens with no policy in
    force, on a never-diagnosed share of 1, as the generator writes a state of no lives.  At
    ``d = 922``, the switches off as shipped and the expense inflation 0 in both models, as
    the splice holds it, the row is S from ``d`` on in every cell S caches but one: every
    count at every timing is 0 and so is ``net_cf``, in every month of its frame, as S's
    are, so no money moves.  The one is ``insitu_used``, the 上皮内 tier used per
    never-diagnosed policy, which the row's share of 1 moves by ``Z(t) iz(t) cover(t)``,
    3.0e-4, in its first month, where S's divides no lives by no lives and reads 0: so T2's
    comparison finds that increment alone, S's 0.0 against the row's, by value (M11's
    departure, kept at the C step).  T2's core reaches the anchor's last months only under
    :data:`SPLICED_REFS`, whose ``net_of_cancer`` keeps lives to the end of cover, so this
    row is held here.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table_with_variants()),
                      name=_name("s_no_lives"))
    sec = None
    try:
        s.Projection.inflation_rate = 0.0
        spec = dataclasses.replace(SPEC, derived=((1, 922),), future=(), derived_refs={})
        table, companions = build_sec_table(spec, s)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", table, companions[PIPELINE]),
                            name=_name("sec_no_lives"))
        sec.Projection.inflation_rate = 0.0
        sp = projection(s, _key(s, 1))
        _sweep_s(sp)
        p = _row(sec, "derived", 1, 922)
        assert 0.0 < sp.pols_healthy(912) < 1e-8, sp.pols_healthy(912)
        assert [sp.pols_if(d) for d in (913, 922, 923)] == [0.0] * 3
        assert (p.policy_count(), p.pols_healthy_frac(0), p.proj_len()) == (0.0, 1.0, 2)
        timings = [_code(p, timing) for timing in ("BEF_NB", "BEF_DECR", "BEF_LAPSE",
                                                   "AFT_DECR")]
        for t in range(p.proj_len()):
            assert [p.pols_if_at(t, timing) for timing in timings] == [0.0] * 4, t
            assert (p.net_cf(t), sp.net_cf(t + 922)) == (0.0, 0.0), t
        steps = [(t, p.insitu_used(t) - p.insitu_used(t - 1))
                 for t in range(p.t_entry() + 1, p.proj_len())]
        assert steps, steps
        for t, step in steps:
            z_iz = p.insitu_avail(t - 1) * p.insitu_rate_mth(t - 1) * p.cover(t - 1)
            assert math.isclose(step, z_iz, rel_tol=1e-9) and 0.0 < step < 1e-3, (t, step)
            assert sp.insitu_used(t + 922) - sp.insitu_used(t + 921) == 0.0, t
        assert _compare(sp, p, 922, SPLICE_EXEMPT) == [
            f"insitu_used's increment at t = {t}: S 0.0, SEC {step!r}" for t, step in steps]
    finally:
        if sec is not None:
            _release_all(sec)
            sec.close()
        _release_all(s)
        s.close()


# ---------------------------------------------------------------------------
# D3's closed-form clock and R2's recursions on the committed points, and D5's chains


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
# Data's first reads of its tables.  Measured at M12 on a model just read, at the longest
# cover of each design with both riders and every switch on: a cold net_cf in the last
# month runs 12 cells beyond its chain on the composite and 13 on the no-waiver design,
# the count's head 10, the locked share, the treatment months and the 先進医療 ledger 9,
# the never-diagnosed share and the in-situ allowance and its use 7, and the open share,
# the cohort's share and the lapse ratio 5, issued now or 120 months on, on either design;
# 12 for net_cf on both at M11, before the C step.  Term's 16, as for uslib's and uklib's
# Term (USLIB-SEC-PLAN.md D5).  Any chain of two cells a month runs a frame's length
# beyond.
CHAIN_OVERHEAD = 16

# The contract's longest cover of each design (product-spec.md, held by proj_len()):
# issued at issue_age_min, 20, a female point to the terminal age 118, 99 years, 1,188
# months, on the composite, its premium waived on diagnosis, and on the no-waiver design,
# whose diagnosed lives lapse.  The 定期 flag reprices and the riders add benefits, none of
# which shortens or lengthens a chain.
YOUNGEST = 20

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, each on an ItemSpace made afresh: (cell, the timing it takes, or None).  The
# count, through the three states, the locked and open shares recursing through each other
# by the cohorts unlocking; the cohort's share in force and the lapse ratio it feeds, whose
# chains run beside the count's; the 上皮内 allowance and its use; the treatment and
# 先進医療 ledgers, each diluted by the month's first diagnoses; and net_cf over them.  With
# every rider and switch on, every chain runs the frame's length.
CHAIN_HEADS = (("net_cf", None), ("pols_if_at", "BEF_NB"), ("pols_healthy_frac", None),
               ("pols_locked_frac", None), ("pols_open_frac", None),
               ("cohort_frac", None), ("lapse_cum", None), ("insitu_avail", None),
               ("insitu_used", None), ("treat_months", None), ("adv_paid", None))


def _longest_rows():
    """The two designs at their longest cover, every rider and switch on, and each row's
    frame and ``t_entry()``.

    S point 2's twin, the female composite, and S point 7's twin, the female no-waiver
    design, each issued at 20 with both riders, and issued now and 120 months on, the
    shipped ``future_horizon_mth``: frames of 1,188 and 1,308 months, whose chains stop at
    ``t_entry()``.  The shipped tables serve both: the mortality table runs from 20.
    Returns ``(rows, frames)``.
    """
    committed = _committed()
    composite, none = _label(committed, "twin", 2, 0), _label(committed, "twin", 7, 0)
    top = committed.index.max()
    rows = committed.loc[[composite, composite, none, none]].assign(
        issue_age=YOUNGEST, adv_rider=True, disch_rider=True,
    ).set_axis([composite, top + 1, none, top + 2]).rename_axis("point_id")
    rows = _set("duration_mth", [top + 1, top + 2], -120)(rows)
    frames = ((composite, 1188, 0), (top + 1, 1308, 120), (none, 1188, 0),
              (top + 2, 1308, 120))
    return rows, frames


# The rows of _longest_rows() the default run calls cold, by design and months to issue:
# the composite, its premium waived on diagnosis, issued now, whose chains the recursion
# test reads, and the no-waiver design 120 months on, the longest frame, 1,308 months, and
# the deepest chain; with JPLIB_SEC_FULL=1 all four (J6, as M10 keeps it).
COLD_CORE = frozenset({("cancer_diag", 0), ("none", 120)})


def _cold_frames():
    """The frames of :func:`_longest_rows` this run calls cold, as it gives them:
    :data:`COLD_CORE`'s by default, and every one with ``JPLIB_SEC_FULL=1`` (J6)."""
    rows, frames = _longest_rows()
    return tuple(f for f in frames
                 if SEC_FULL or (rows.at[f[0], "waiver_trigger"], f[2]) in COLD_CORE)


def _deepest_stack(proj, cell, args):
    """The cells on modelx's stack where ``cell(*args)`` on ``proj`` runs deepest, from the
    call down, each by name, as many as the call runs deep; and the cells the stack held
    twice or more at any point of the call, each by name: ``(deepest, recursed)``.

    A chain's deepest path runs through the chain that recurses deepest, and a chain that
    calls another first finds it cached when it recurses through itself: ``insitu_used``,
    ``treat_months`` and ``adv_paid`` each recurse once the never-diagnosed and diagnosed
    shares their months read are cached, and never on the deepest path.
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


@pytest.fixture(scope="class")
def cold_calls(tmp_path_factory):
    """Each of :data:`CHAIN_HEADS` called cold in the last month of each row of
    :func:`_longest_rows` this run calls (:func:`_cold_frames`), under modelx's stack
    trace: ``{(label, cell): (proj_len, t_entry, args, stack, recursed)}``, ``stack`` the
    cells on the call's deepest path, from the call down, and ``recursed`` the cells the
    stack held twice or more at any point of the call (:func:`_deepest_stack`).

    One model is read for each row, with :data:`SWITCHED_ON` set before it computes
    anything, and each call is made on an ItemSpace of its own, made afresh and released
    once called (:func:`_release`), so that nothing of the row is cached as the call
    starts and its chain runs its whole length; the first call on each model pays Data's
    first reads of its tables too, which :data:`CHAIN_OVERHEAD` allows, and the model is
    closed once its row's calls are made.  Scoped to :class:`TestTheColdChains`, whose two
    tests read the same calls, which are made once and dropped as the class ends.
    """
    rows, _ = _longest_rows()
    folder = _sec_inputs(tmp_path_factory.mktemp("cold"), rows)
    calls = {}
    with warnings.catch_warnings():
        # modelx warns as its stack trace starts and stops, which is all this does with it.
        warnings.filterwarnings("ignore", "call stack trace", UserWarning)
        for label, _, _ in _cold_frames():
            model = mx.read_model(folder, name=_name("cold"))
            try:
                for ref, value in SWITCHED_ON.items():
                    setattr(model.Projection, ref, value)
                key = _key(model, label)
                for cell, timing in CHAIN_HEADS:
                    p = projection(model, key)
                    last = p.proj_len() - 1
                    args = (last,) if timing is None else (last, _code(p, timing))
                    calls[label, cell] = (p.proj_len(), p.t_entry(), args,
                                          *_deepest_stack(p, cell, args))
                    del p
                    _release(model, key, collect=True)
            finally:
                _release_all(model)
                model.close()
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


# The cells the chains recurse through, one a chain: the count's three states, the
# cohort's share, the lapse ratio, the 上皮内 allowance and its use, and the treatment and
# 先進医療 ledgers.  Each must be among those the test below checks.
CHAIN_CELLS = frozenset({"pols_healthy_frac", "pols_locked_frac", "pols_open_frac",
                         "cohort_frac", "lapse_cum", "insitu_avail", "insitu_used",
                         "treat_months", "adv_paid"})


class TestTheColdChains:
    """The chains called cold (:func:`cold_calls`): how deep each runs, and that no cell
    one recurses through formats a refusal."""

    def test_every_chain_runs_one_cell_a_month_from_a_cold_start(self, cold_calls):
        """Called cold, each chain runs one cell a month back to ``t_entry()``, no more
        (D5).

        No number shows how deep a chain runs, and a compiled model runs it on the C stack,
        so a chain of two cells a month, which gives the same numbers, needs twice the stack
        on every platform (F7).  On an ItemSpace made afresh nothing is
        cached, so modelx's stack trace counts how deep a call runs, against one cell a
        month back to ``t_entry()`` and :data:`CHAIN_OVERHEAD` more: each of
        :data:`CHAIN_HEADS` in the last month of the frame, each on an ItemSpace of its own,
        with :data:`SWITCHED_ON` set, at the longest cover of each design, issued at 20, now
        and 120 months on, every rider on (:func:`_longest_rows`, :func:`cold_calls`), each
        row's frame asserted first, as uslib's §7.5 *Record — M5* and uklib's M1 ask: by
        default the composite now and the no-waiver design 120 months on, the longest frame
        (:data:`COLD_CORE`).
        """
        found = []
        for label, months, entry in _cold_frames():
            for cell, _ in CHAIN_HEADS:
                frame, first, args, stack, _ = cold_calls[label, cell]
                assert (frame, first) == (months, entry), label
                depth, chain = len(stack), args[0] - first
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where one cell a month back to t_entry() {first} "
                                 f"is {chain} and {CHAIN_OVERHEAD} more are allowed")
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
        recurses through: ``proj_len()``, which every report reads first;
        ``mort_rate``, ``mort_rate_at_age`` and ``hosp_stay_days``, which name an age
        below their table, each held once at a chain's foot; and ``check_net_cf_resid``,
        which names a month before the valuation date, and which no chain reads.  At the
        longest cover of each design, issued now, each of :data:`CHAIN_HEADS` is called
        cold in the last month, under modelx's stack
        trace, with :data:`SWITCHED_ON` set (:func:`cold_calls`).  A cell the stack held
        twice or more at any point of the call is one a chain recurses through, on the
        deepest path or on a chain that runs once the deepest is cached; none of them may
        raise other than one exception on one string constant, nor format text anywhere in
        its formula (:func:`_text_faults`): the frame holds a message's code whether or not
        its branch runs.  :data:`CHAIN_CELLS` must be among the cells checked, or the test
        would check less than it says.
        """
        found, checked = [], set()
        for label, _, entry in _cold_frames():
            if entry != 0:
                continue
            for cell, _ in CHAIN_HEADS:
                _, _, args, stack, recursed = cold_calls[label, cell]
                assert len(stack) > args[0], (label, cell, len(stack))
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
    """The count leaves month t by its deaths and lapses, and by nothing else.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the two outflows of month ``t``, to 1e-12: a
    diagnosis moves a life between states, and no payment ends a contract.  The count
    carried into the next month is exactly the end-of-month count, ``pols_if_at(t,
    "AFT_DECR")``, in every month, the last among them, where at the shipped References
    it is 0: the mortality cap binds at the terminal age, and every life has died in its
    first month.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t``, plus the new business of ``t + 1``, and row 0 opens from
    ``pols_if_init()``; and ``pols_if`` is ``pols_healthy`` plus ``pols_cancer``, exactly
    as it is formed, and ``pols_cancer`` the two diagnosed states' sum.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        last = p.proj_len() - 1
        for t in range(p.proj_len()):
            out = p.pols_death(t) + p.pols_lapse(t)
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
        states = pols["pols_healthy"] + pols["pols_cancer"]
        assert (pols["pols_if"] == states).all(), point_id
        assert (pols["pols_cancer"] == pols["pols_locked"] + pols["pols_open"]).all()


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

# What T4 sets on the committed table: the splice's switches, and no cap.  The committed
# rows read under References of their own hold the 先進医療 ledger within a draw of its
# shipped cap, and at it; a cap lowered to the splice's would refuse their ledgers, as
# proj_len() refuses a ledger past its cap.
COUNT_REFS = {ref: value for ref, value in SWITCHED_ON.items() if ref != "adv_cap"}

# The rows T4 scales by default, as (row_kind, S point, source_mth), between them nonzero
# in every counted cell: the 定期 twin, issued at the valuation date and repriced; the
# no-waiver twin, its diagnosed lives lapsing; the anchor cell at C + W, the pipeline full
# and its cohorts unlocking; point 4 with its treatment room binding; the anchor cell at
# its mortality cap; and the no-waiver point issued 13 months on, under the validity
# adjustment.  Two of the rows read under References of their own join them, as
# (S point, source_mth), COUNT_UNDER_CORE: the 先進医療 room binding and reopening, and the
# rider capped (:func:`_scaled_tables`); every other row is scaled on the full grid, the
# room binding in every month and the repricing carried among them.
COUNT_CORE = (("twin", 3, 0), ("twin", 7, 0), ("derived", 1, 27), ("derived", 4, 276),
              ("derived", 1, 912), ("future", 7, -13))
COUNT_UNDER_CORE = ((1, 240), (7, 700))


def _scaled_tables():
    """The table T4 scales, the committed one, and the labels of its core: the rows of
    :data:`COUNT_CORE`, and those of :data:`COUNT_UNDER_CORE`, read under References of
    their own.  Returns ``(table, core)``."""
    table = _committed()
    core = {*_rows_of(table, COUNT_CORE, "core"),
            *(_under(table, *row) for row in COUNT_UNDER_CORE)}
    return table, core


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
    References of their own hold the 先進医療 room binding and the rider capped.  On every
    point ``result_cf`` and the counts of ``result_pols`` are 2.5 times the
    committed table's, element by element, to 1e-12 relative: a scaled count is a computed
    float, which may come back from the CSV within two ulps (``jp_sec_support``'s module
    docstring).  The per-policy columns, :data:`PER_POLICY`, are the committed table's
    exactly: the rates and every ledger.  So is every
    other cell of :data:`COUNTED`, at every argument the sweep of the committed table's
    point cached, :data:`CANCELLING`'s ``net_cf`` to 1e-12 of its largest magnitude on the
    point, where it crosses 0: the count at each timing and the claims of each kind, which
    no report shows, among them, and the residuals, a rounding about 0 on that many
    policies, to the residuals' floor of 1e-9.  And every cell outside :data:`COUNTED` (the
    three states' shares, the ledgers, the lapse ratio, the cohort's share, the loading and
    every rate, both clocks, the flag) agrees bit for bit at every argument that sweep
    cached.  So a flow that dropped the count, or read it as whole policies, which a table
    of counts of 1 hides from every comparison with S and a count doubled hides here,
    fails, and so does a share or a ledger taken over the point's count, S's form for the
    lapse ratio and the ledgers' dilution, which a count of 2.5 would move.  Each counted
    cell but the residuals is nonzero on some point of the core.  The default run scales the
    core's rows and ``JPLIB_SEC_FULL=1`` every other (:data:`GRIDS`).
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
        _release_all(scaled)
        scaled.close()
        _release_all(base)
        base.close()
    if grid == "core":
        want = set(counted) - RESIDUALS
        assert want <= nonzero, f"0 on every point: {sorted(want - nonzero)}"


# The rows the ten-million-policy test projects by default, as (row_kind, S point,
# source_mth): the 定期 twin, the no-waiver twin and the oldest twin, the anchor cell at
# C + W, the no-waiver point in force and issued 13 months on, and the anchor cell at its
# mortality cap; every other row on the full grid.
TEN_MILLION_CORE = (("twin", 3, 0), ("twin", 7, 0), ("twin", 6, 0), ("derived", 1, 27),
                    ("derived", 7, 60), ("derived", 1, 912), ("future", 7, -13))


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_ten_million_policies(tmp_path, grid):
    """The count checks scale their tolerances with the count, and close at 1e7.

    A residual is rounding on that many policies, so ``check_pols_roll_fwd``,
    ``check_cancer_roll_fwd`` and ``check_cycle_ledger`` hold their residuals to
    ``roll_fwd_tol``, 1e-10, times ``max(policy_count(), 1)``, and ``check_net_cf`` to
    ``roll_fwd_tol`` times ``max(premium_mth_pp(), 1)`` and the same, where
    ``Cancer_JP_S``'s tolerances are a policy's: at the counts the other tests use, one
    policy or less, the two are one.  So the committed points are projected from a copy
    where each counts ten million policies, the core's rows by default and every other with
    ``JPLIB_SEC_FULL=1`` (:data:`TEN_MILLION_CORE`, :data:`GRIDS`): every check closes on
    each, and on some point of the core the largest residual of each of the four exceeds
    its unscaled tolerance, so the scaling is what closes it (USLIB-SEC-PLAN.md §5.2, T4,
    precised at M10).  At a million the two diagnosed checks' residuals, rounding on the
    diagnosed lives, a few percent of the count, stay inside their unscaled tolerance on
    every committed point, at most 0.58 of it, so a tolerance left unscaled would pass
    there; ten million is the count ``IncomeTerm_JP_SEC``'s test runs at for the same
    reason (JPLIB-SEC-PLAN.md, M11's record).  The ledger checks hold a per-policy
    quantity, which no count moves, and keep ``Cancer_JP_S``'s tolerances.
    """
    table = _committed()
    rows = _rows_of(table, TEN_MILLION_CORE, grid)
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e7)),
                          name=_name("ten_million"))
    checks = ("check_pols_roll_fwd", "check_cancer_roll_fwd", "check_cycle_ledger",
              "check_insitu_ledger", "check_treat_cap", "check_adv_cap", "check_net_cf")
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if point_id not in rows:
                continue
            p = projection(model, key)
            assert p.policy_count() == 1e7
            for check in checks:
                assert getattr(p, check)() is True, (point_id, check)
            unscaled = {"check_pols_roll_fwd_resid": p.roll_fwd_tol,
                        "check_cancer_roll_fwd_resid": p.roll_fwd_tol,
                        "check_cycle_ledger_resid": p.roll_fwd_tol,
                        "check_net_cf_resid": p.roll_fwd_tol * max(p.premium_mth_pp(), 1.0)}
            for check, tol in unscaled.items():
                worst = max(abs(p.cells[check](t)) for t in range(p.proj_len()))
                if worst > tol:
                    past.add(check)
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    if grid == "core":
        assert past == {"check_pols_roll_fwd_resid", "check_cancer_roll_fwd_resid",
                        "check_cycle_ledger_resid", "check_net_cf_resid"}, past


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 8 the twins of S's points; 9, the anchor cell
# at 12, nine lags in its pipeline; 10, the same at 27, its pipeline full; 11, at 51; 12,
# the oldest point at 2, inside the waiting period; 13, the 定期 point at 120; 14, point 4
# at 276, without the 先進医療 rider; 15, point 4 at 481, its 12-month treatment ledger at
# its cap; 16, the 65歳払済 point issued at 20, at 540; 17, the 退院 rider's point at 120;
# 18, the no-waiver point at 60; 19, the anchor cell at 720; 20, at 912; 21, the no-waiver
# point issued 13 months on; then the rows read under References of their own: 22, the
# anchor cell at 240, its 先進医療 room binding; 23, the no-waiver point at 660, its room
# binding; 24, the same at 700, its rider capped and flagged; 25, the 定期 point at 245,
# its repricing carried.  A {file} in a message is the file's name: every case is read by
# one model, from a file of its own, labelled otherwise than by position (the malformed
# fixture).  Each range is held one float past its edge, ``math.nextafter``, which pandas'
# default parser reads back exactly here.  A companion's message names the lines at
# fault, 2 the first after the header, as the assumption tables' do.

ALL_POINTS = list(range(1, 26))

# The float next below 0 and next above 1, the first values outside a share's range or a
# domain from 0 (the parser reads each back exactly).
_BELOW = math.nextafter(0.0, -1.0)
_ABOVE = math.nextafter(1.0, 2.0)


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


def _rider(column, points):
    return (f"{{file}}: {column} must be 0 unless adv_rider is attached; it is not at "
            f"point_id {points}")


_SHARE = "a number from 0 to 1"

MALFORMED = [
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *STATE, "policy_id", "chassis",
                     "issue_age", "sex", "base_amount", "diag_benefit", "cycle_months",
                     "insitu_pct", "daily_amount", "surg_mult", "treat_benefit",
                     "treat_cap", "outp_daily", "wait_months", "prem_period", "premium",
                     "prem_mode", "waiver_trigger", "adv_rider", "disch_rider",
                     "repeat_conditioned")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[10]].assign(policy_id="CA-009099")]),
     "{file}: point_id [10] appears more than once"),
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
    ("a fractional duration", _set("duration_mth", [10], 27.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [10]"),
    ("a blank duration", _set("duration_mth", [21], float("nan")),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [21]"),
    ("a text duration", _set("duration_mth", [12], "x2"),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [12]"),
    # numpy casts a float past int64 to the least int64, a policy issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [10], 1e19),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [10]"),
    ("durations of 2**53 months at two points", _set("duration_mth", [10, 12], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [10, 12]"),
    ("issued beyond the horizon", _set("duration_mth", [21], -121),
     "{file}: duration_mth must be -120 or more, a policy issued at most 120 months after "
     "the valuation date; it is not at point_id [21]"),
    # Cancer_JP_S reads each flag with bool(), which reads a blank, NaN, as True and any
    # text, "False" and "0" among it, as True too.  A blank leaves the column's other cells
    # bools as read; a text cell, or a number among bools, makes the whole column text as
    # it is read, every cell of which bool() would misread, so every point is named.
    ("a blank flag", _set("disch_rider", [8], float("nan")), _flag("disch_rider", [8])),
    ("a flag written yes", _set("repeat_conditioned", [3], "yes"),
     _flag("repeat_conditioned", ALL_POINTS)),
    ("a flag of 2", _set("adv_rider", [4], 2), _flag("adv_rider", ALL_POINTS)),
    ("a flag of 1 among bools", _set("disch_rider", [7], 1),
     _flag("disch_rider", ALL_POINTS)),
    # Cancer_JP_S's policy_id() returns str() of the column, a number's digits and a blank's
    # nan, and C5's label check holds a label to its column as the table holds it, which
    # str() of a number or a blank is not: so the table refuses either, naming the point.
    # Ids that are all numbers are read as numbers, so every point is named.
    ("a blank policy_id", _set("policy_id", [6], float("nan")),
     "{file}: policy_id must be text; it is not at point_id [6]"),
    ("numeric policy_ids", lambda t: t.assign(policy_id=range(10001, 10001 + len(t))),
     f"{{file}}: policy_id must be text; it is not at point_id {ALL_POINTS}"),
    ("an unknown chassis", _set("chassis", [3], "term"),
     "{file}: chassis must be shushin or teiki; it is not at point_id [3]"),
    ("an unknown sex", _set("sex", [2], "X"),
     "{file}: sex must be M or F; it is not at point_id [2]"),
    ("an unknown premium period", _set("prem_period", [5], "to_60"),
     "{file}: prem_period must be whole_life or to_65; it is not at point_id [5]"),
    ("an unknown premium mode", _set("prem_mode", [1], "quarterly"),
     "{file}: prem_mode must be monthly or semiannual or annual; it is not at point_id "
     "[1]"),
    ("an unknown waiver trigger", _set("waiver_trigger", [7], "nursing"),
     "{file}: waiver_trigger must be cancer_diag or disability or none; it is not at "
     "point_id [7]"),
    ("a fractional issue age", _set("issue_age", [1], 40.5),
     "{file}: issue_age must be a whole number; it is not at point_id [1]"),
    ("a blank issue age", _set("issue_age", [2], float("nan")),
     "{file}: issue_age must be a whole number; it is not at point_id [2]"),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53),
     "{file}: issue_age must be below 2**53 in size; it is not at point_id [1]"),
    ("a fractional cycle", _set("cycle_months", [1], 24.5),
     "{file}: cycle_months must be a whole number; it is not at point_id [1]"),
    ("a text cycle", _set("cycle_months", [2], "24m"),
     "{file}: cycle_months must be a whole number; it is not at point_id [2]"),
    ("a cycle of 2**53", _set("cycle_months", [1], 2.0 ** 53),
     "{file}: cycle_months must be below 2**53 in size; it is not at point_id [1]"),
    ("a negative wait", _set("wait_months", [1], -1),
     "{file}: wait_months must be 0 or more; it is not at point_id [1]"),
    ("a wait of 2**53", _set("wait_months", [1], 2.0 ** 53),
     "{file}: wait_months must be below 2**53 in size; it is not at point_id [1]"),
    ("a treatment cap of 2**53", _set("treat_cap", [4], 2.0 ** 53),
     "{file}: treat_cap must be below 2**53 in size; it is not at point_id [4]"),
    ("a negative treatment cap", _set("treat_cap", [4], -12),
     "{file}: treat_cap must be 0 or more; it is not at point_id [4]"),
    ("a premium of 0", _set("premium", [2], 0.0),
     _state("premium", "a number above 0", [2])),
    ("a text premium", _set("premium", [2], "2600 yen"),
     _state("premium", "a number above 0", [2])),
    ("an in-situ grading past 1", _set("insitu_pct", [2], _ABOVE),
     _state("insitu_pct", _SHARE, [2])),
    ("a negative in-situ grading", _set("insitu_pct", [3], _BELOW),
     _state("insitu_pct", _SHARE, [3])),
    ("a negative diagnosis benefit", _set("diag_benefit", [5], _BELOW),
     _state("diag_benefit", "a number, zero or more", [5])),
    ("an infinite daily amount", _set("daily_amount", [5], float("inf")),
     _state("daily_amount", "a number, zero or more", [5])),
    ("a text surgery multiple", _set("surg_mult", [6], "none"),
     _state("surg_mult", "a number, zero or more", [6])),
    ("a negative treatment benefit", _set("treat_benefit", [4], -1.0),
     _state("treat_benefit", "a number, zero or more", [4])),
    ("a never-diagnosed share past 1", _set("pols_healthy_init", [10], _ABOVE),
     _state("pols_healthy_init", _SHARE, [10])),
    ("a negative open share", _set("pols_open_init", [11], _BELOW),
     _state("pols_open_init", _SHARE, [11])),
    ("a blank in-situ tier", _set("insitu_avail_init", [11], float("nan")),
     _state("insitu_avail_init", _SHARE, [11])),
    ("a text lapse ratio", _set("lapse_cum_init", [13], "x"),
     _state("lapse_cum_init", _SHARE, [13])),
    ("a cohort's share past 1", _set("cohort_frac_init", [9], _ABOVE),
     _state("cohort_frac_init", _SHARE, [9])),
    ("an infinite treatment ledger", _set("treat_months_init", [15], float("inf")),
     _state("treat_months_init", "a number, zero or more", [15])),
    ("a negative treatment ledger", _set("treat_months_init", [10], _BELOW),
     _state("treat_months_init", "a number, zero or more", [10])),
    ("a negative 先進医療 ledger", _set("adv_paid_init", [10], _BELOW),
     _state("adv_paid_init", "a number, zero or more", [10])),
    ("an infinite 先進医療 ledger", _set("adv_paid_init", [22], float("inf")),
     _state("adv_paid_init", "a number, zero or more", [22])),
    ("a capped flag of 2", _set("adv_capped_init", [24], 2),
     _state("adv_capped_init", "0 or 1", [24])),
    ("a capped flag one float past 1", _set("adv_capped_init", [24], _ABOVE),
     _state("adv_capped_init", "0 or 1", [24])),
    ("a blank capped flag", _set("adv_capped_init", [22], float("nan")),
     _state("adv_capped_init", "0 or 1", [22])),
    ("a repricing of 0", _set("premium_factor_init", [25], 0.0),
     _state("premium_factor_init", "a number above 0", [25])),
    ("an infinite repricing", _set("premium_factor_init", [25], float("inf")),
     _state("premium_factor_init", "a number above 0", [25])),
    # The lapse ratio and the cohort's share are shares of one cohort, summing to 1 or
    # less: 0.5 and the float two above 0.5 sum to the float above 1, the first sum past
    # it, where 0.5 and the float one above 0.5 sum to 1 itself, the tie rounding to even.
    ("a lapse ratio and a cohort's share past 1",
     _then(_set("lapse_cum_init", [10], 0.5),
           _set("cohort_frac_init", [10], math.nextafter(math.nextafter(0.5, 1.0), 1.0))),
     "{file}: lapse_cum_init and cohort_frac_init must sum to 1 or less; they do not at "
     "point_id [10]"),
    ("a never-diagnosed share below 1 on new business",
     _set("pols_healthy_init", [1], 0.9), _issued("pols_healthy_init", 1, [1])),
    ("an open share on future business", _set("pols_open_init", [21], 0.1),
     _issued("pols_open_init", 0, [21])),
    ("an in-situ tier part used on new business", _set("insitu_avail_init", [2], 0.5),
     _issued("insitu_avail_init", 1, [2])),
    ("a treatment ledger on future business", _set("treat_months_init", [21], 1.0),
     _issued("treat_months_init", 0, [21])),
    ("a 先進医療 ledger on new business", _set("adv_paid_init", [1], 10.0),
     _issued("adv_paid_init", 0, [1])),
    ("a capped rider on new business", _set("adv_capped_init", [1], 1),
     _issued("adv_capped_init", 0, [1])),
    # A lapse ratio on new business, with the cohort's share lowered beside it so that the
    # two still sum to 1, which the sum's rule would refuse first.
    ("a lapse ratio on new business",
     _then(_set("lapse_cum_init", [2], 0.1), _set("cohort_frac_init", [2], 0.9)),
     _issued("lapse_cum_init", 0, [2])),
    ("a cohort's share below 1 on future business", _set("cohort_frac_init", [21], 0.9),
     _issued("cohort_frac_init", 1, [21])),
    ("a repricing on the 定期 twin", _set("premium_factor_init", [3], 1.05),
     _issued("premium_factor_init", 1, [3])),
    ("a 先進医療 ledger without the rider", _set("adv_paid_init", [14], 100.0),
     _rider("adv_paid_init", [14])),
    ("a capped flag without the rider", _set("adv_capped_init", [15], 1),
     _rider("adv_capped_init", [15])),
    ("a repricing on 終身", _set("premium_factor_init", [10], 1.05),
     "{file}: premium_factor_init must be 1 unless the chassis is teiki; it is not at "
     "point_id [10]"),
    ("an open share before C + W", _set("pols_open_init", [9], 0.001),
     "{file}: pols_open_init must be 0 before duration_mth reaches cycle_months plus "
     "wait_months; it is not at point_id [9]"),
    # The rule's edge: point 10, the anchor cell at 27, C + W, holds an open share, which
    # the edges test reads; a month earlier, at C + W - 1, past the cycle but not past the
    # waiting period with it, it holds none.
    ("an open share at C + W - 1", _set("duration_mth", [10], 26),
     "{file}: pols_open_init must be 0 before duration_mth reaches cycle_months plus "
     "wait_months; it is not at point_id [10]"),
]


def _cell(point_id, lag, column, value):
    """An edit of the pipeline that writes ``value`` into ``column`` on the row of
    ``point_id`` at ``lag``, the column made ``object`` first, as :func:`_set` does."""
    def edit(table):
        hit = (table["point_id"] == point_id) & (table["lag"] == lag)
        assert hit.sum() == 1, (point_id, lag)
        cells = table[column].astype(object)
        return table.assign(**{column: cells.where(~hit, value)})
    return edit


def _append(point_id, lag, share):
    """An edit of the pipeline that appends a row, on a default index."""
    def edit(table):
        row = pd.DataFrame({"point_id": [point_id], "lag": [lag],
                            "pols_locked_init": [share]})
        return pd.concat([table, row], ignore_index=True)
    return edit


def _line_of(point_id, lag):
    """The committed pipeline's line of ``point_id`` at ``lag``, 2 the first after the
    header."""
    table = _committed_pipeline()
    hit = table.index[(table["point_id"] == point_id) & (table["lag"] == lag)]
    return int(hit[0]) + 2


_APPENDED = len(_committed_pipeline()) + 2      # the line an appended row takes


def _lag_rule(line):
    return (f"{{file}}: lag must be from 1 to its point's cycle_months - 1 and duration_mth "
            f"- wait_months; it is not on line [{line}]")


PIPELINE_MALFORMED = [
    ("no point_id column", _drop("point_id"), "{file} has no point_id column"),
    ("no lag column", _drop("lag"), "{file} has no lag column"),
    ("no pols_locked_init column", _drop("pols_locked_init"),
     "{file} has no pols_locked_init column"),
    ("a fractional lag", _cell(9, 3, "lag", 3.5),
     f"{{file}}: lag must be a whole number; it is not on line [{_line_of(9, 3)}]"),
    ("a blank point_id", _cell(10, 1, "point_id", float("nan")),
     f"{{file}}: point_id must be a whole number; it is not on line [{_line_of(10, 1)}]"),
    ("a lag of 2**53", _cell(10, 1, "lag", 2.0 ** 53),
     f"{{file}}: lag must be below 2**53 in size; it is not on line [{_line_of(10, 1)}]"),
    ("a point_id of 2**53", _cell(10, 1, "point_id", 2.0 ** 53),
     f"{{file}}: point_id must be below 2**53 in size; it is not on line "
     f"[{_line_of(10, 1)}]"),
    ("a row on no point", _append(99, 1, 0.0),
     f"{{file}}: point_id [99] on line [{_APPENDED}] is no point of {{table}}"),
    ("a repeated lag", _append(9, 1, 0.0),
     f"{{file}}: each point_id and lag must have one row; point_id {{p9}} lag 1 is on line "
     f"[{_line_of(9, 1)}, {_APPENDED}]"),
    ("a lag of 0", _cell(9, 1, "lag", 0), _lag_rule(_line_of(9, 1))),
    ("a lag past duration_mth - wait_months", _append(9, 10, 0.0), _lag_rule(_APPENDED)),
    ("a lag of the cycle", _append(10, 24, 0.0), _lag_rule(_APPENDED)),
    ("a lag on future business", _append(21, 1, 0.0), _lag_rule(_APPENDED)),
    ("a lag inside the waiting period", _append(12, 1, 0.0), _lag_rule(_APPENDED)),
    ("a share past 1", _cell(10, 1, "pols_locked_init", _ABOVE),
     f"{{file}}: pols_locked_init must be a number from 0 to 1; it is not on line "
     f"[{_line_of(10, 1)}]"),
    ("a negative share", _cell(10, 2, "pols_locked_init", _BELOW),
     f"{{file}}: pols_locked_init must be a number from 0 to 1; it is not on line "
     f"[{_line_of(10, 2)}]"),
    ("a text share", _cell(10, 3, "pols_locked_init", "abc"),
     f"{{file}}: pols_locked_init must be a number from 0 to 1; it is not on line "
     f"[{_line_of(10, 3)}]"),
    ("shares summing past 1", _cell(10, 1, "pols_locked_init", 0.5),
     "{file}: pols_healthy_init, pols_open_init and the point's pols_locked_init must sum "
     "to 1 within 1e-10; they do not at point_id [10]"),
]

# The relabelled committed table the pipeline cases are read beside.
_EXTRACT_TABLE = "extract_sec.csv"


@pytest.fixture(scope="class")
def malformed(tmp_path_factory):
    """One model, and beside it every table of :data:`MALFORMED` and every pipeline of
    :data:`PIPELINE_MALFORMED`, each a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points ``Data.model_point_file`` or ``Data.locked_pipeline_file`` at its own
    file, which clears what was read from it, and reads it afresh.  Each table is edited by
    its committed labels and then relabelled as an extract is, :data:`EXTRACT_LABELS`, no
    row's position plus one, so that a refusal naming a row by its position names another
    (:func:`_relabelled`); each pipeline likewise, read beside the committed table so
    relabelled.  Returns ``(model, {case: filename})``.  Scoped to
    :class:`TestMalformed`, which holds the tests that read it, so that the model is
    closed as the class ends; its cases ask ``Data`` alone, so it holds no point to
    release.
    """
    root = tmp_path_factory.mktemp("malformed")
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED):
        files[case] = f"malformed_{number:02d}_sec.csv"
        temp_inputs(root, model_path(SEC),
                    model_points=edit(_committed()).rename(index=relabel),
                    model_point_file=files[case])
    temp_inputs(root, model_path(SEC), model_points=_committed().rename(index=relabel),
                model_point_file=_EXTRACT_TABLE)
    for number, (case, edit, _) in enumerate(PIPELINE_MALFORMED):
        files[case] = f"pipeline_{number:02d}_sec.csv"
        temp_inputs(root, model_path(SEC),
                    model_points=_relabel_pipeline(edit(_committed_pipeline())),
                    model_point_file=files[case])
    model = mx.read_model(root / SEC, name=_name("malformed"))
    yield model, files
    _release_all(model)
    model.close()


class TestMalformed:
    """Each malformed table and pipeline, refused as it is read (:func:`malformed`)."""

    @pytest.mark.parametrize("case, edit, message", MALFORMED,
                             ids=[c[0] for c in MALFORMED])
    def test_a_malformed_in_force_row_is_refused_naming_its_point(self, malformed, case,
                                                                  edit, message):
        """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5).

        Each table is relabelled off its positions (:func:`malformed`), and each message
        names the rows at fault by the labels the file gives them.
        """
        model, files = malformed
        model.Data.model_point_file = files[case]
        _refused(model.Data.model_point_table,
                 _relabelled(message.format(file=files[case])))

    @pytest.mark.parametrize("case, edit, message", PIPELINE_MALFORMED,
                             ids=[c[0] for c in PIPELINE_MALFORMED])
    def test_a_malformed_pipeline_is_refused_naming_its_lines(self, malformed, case, edit,
                                                              message):
        """``Data.locked_pipeline()`` refuses the companion, naming the fault (D8, T5).

        Each row is a cohort locked in its cycle at the valuation instant, ``lag`` months
        after its trigger: whole keys, a point the table holds, one row a lag, a lag from 1
        to ``min(C - 1, duration_mth - W)``, the cohorts a point in force can hold, and a
        share of the count in force from 0 to 1, the point's never-diagnosed, open and
        locked shares summing to 1 within ``Data.state_sum_tol``.  The message names the
        lines at fault, or the point whose shares do not sum, by the label the relabelled
        table gives it.
        """
        model, files = malformed
        model.Data.model_point_file = _EXTRACT_TABLE
        model.Data.locked_pipeline_file = files[case]
        expected = message.format(file=files[case], table=_EXTRACT_TABLE,
                                  p9=_extract_label(9))
        _refused(model.Data.locked_pipeline, _relabelled(expected))


def test_the_label_is_str_of_its_column_and_refuses_nothing():
    """``policy_id()`` returns ``str()`` of its column as read, as ``Cancer_JP_S``'s and the
    E step's do, and refuses nothing: a label's raise is a fault (JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M6*).

    ``Data`` refuses a ``policy_id`` that is not text (:data:`MALFORMED`), since C5's label
    check holds a label to its column as the table holds it, which ``str()`` of a number or
    a blank is not.  So the label meets one only past ``Data``'s checks, which the
    committed model's table replaced by an input value reaches, as C3's
    ``jp_sec_support.labels_refusing_non_text`` does: the first point's id the number
    10001, it returns ``'10001'``, and blank, ``'nan'``.  Compiled, ``spec_sec.py``
    declares its return type ``object``, which C3 holds of a label that refuses nothing.
    """
    model = mx.read_model(model_path(SEC), name=_name("label"))
    try:
        table = model.Data.model_point_table().astype({"policy_id": object})
        for value, want in ((10001, "10001"), (math.nan, "nan")):
            table.iloc[0, table.columns.get_loc("policy_id")] = value
            model.Data.model_point_table[()] = table.copy()
            assert projection(model, point_keys(model)[0]).policy_id() == want, value
    finally:
        _release_all(model)
        model.close()


def _moved_share(point_id, by):
    """An edit of the pipeline that moves the share of ``point_id``'s lag 1 by ``by``."""
    def edit(table):
        hit = (table["point_id"] == point_id) & (table["lag"] == 1)
        return table.assign(pols_locked_init=table["pols_locked_init"].where(
            ~hit, table["pols_locked_init"] + by))
    return edit


def test_the_state_sum_tolerance_is_a_finite_reference(tmp_path):
    """``Data.state_sum_tol`` holds a point's three shares to 1, and is refused not finite.

    A point's never-diagnosed, open and locked shares are every policy in force, so they
    sum to 1 within the tolerance, 1e-10 as shipped: the anchor cell's row at 27, its lag
    1's share moved by half the tolerance, reads, and moved by twice it is refused, naming
    the point by its label.  At infinity the rule would pass whatever the shares sum to,
    and at NaN or minus infinity it would fail every point, so each is refused by name,
    before the shares are summed (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4
    and Term's pool*).  Setting the Reference clears the pipeline, so each value is read
    afresh.
    """
    for by, refused in ((5e-11, False), (2e-10, True)):
        model = _read_extract(tmp_path / f"by{by}", pipeline_edit=_moved_share(10, by))
        try:
            if refused:
                _refused(model.Data.locked_pipeline,
                         f"{PIPELINE}: pols_healthy_init, pols_open_init and the point's "
                         f"pols_locked_init must sum to 1 within 1e-10; they do not at "
                         f"point_id [{_extract_label(10)}]")
            else:
                assert len(model.Data.locked_pipeline()) == len(_committed_pipeline())
        finally:
            _release_all(model)
            model.close()
    model = _read_extract(tmp_path / "nonfinite")
    try:
        for tol in (math.nan, math.inf, -math.inf):
            model.Data.state_sum_tol = tol
            _refused(model.Data.locked_pipeline,
                     f"state_sum_tol must be a finite number, not {tol}")
        model.Data.state_sum_tol = 1e-10
        assert len(model.Data.locked_pipeline()) == len(_committed_pipeline())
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

    The anchor cell at 912, in its terminal age's year, is moved on to ``duration_mth``
    924, the month its cover ends.  That is a rule of the product, not of the table: it
    needs the frame the point's own columns give, read where the frame is defined, so the
    table reads, and the point is refused on its first projection, rather than projecting
    nothing.  A loop over the block would meet the point only when it reached it, after
    projecting the points before it, so ``run_sec.py --block``, run beside the table, asks
    every point for its frame first: it fails naming the point, and prints nothing before.
    """
    moved = _label(_committed(), "derived", 1, 912)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 924))
    message = (f"point_id {moved}: duration_mth 924 is at or past the end of cover, policy "
               f"month 924")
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
# point projects at the shipped References, or None).  Data reads an age and a cycle as
# Cancer_JP_S does, so each reads.  product-spec.md writes issue ages from 20 to 75, the
# terminal ages of 第三分野標準生命表2018, 116 male and 118 female, a repeat cycle of 24
# months and a 65歳払済 point issued below 65, and the compiled caches will be sized from
# the ages, the terminal age and the cycle; each bound is refused just past it here, and
# accepted at it in the edges test.  And each bound, moved past a committed twin, refuses
# it, which at the shipped bound projects its frame: the Reference is what refuses it.  A
# bound that only refusals read is refused on every point unless whole, and so are the
# terminal ages, which a frame counts in years; each not finite is a case of DOMAINS.
# Point 1 is the anchor cell, M40; point 2, F35; point 5, M20 65歳払済; point 6, M75;
# point 8, M55 65歳払済.
NOT_ISSUED = [
    ("an issue age of 19", _set("issue_age", [5], 19), {}, 5,
     "point_id 5: the issue age, 19, is outside issue_age_min to issue_age_max, 20 to 75",
     None),
    ("an issue age of 76", _set("issue_age", [6], 76), {}, 6,
     "point_id 6: the issue age, 76, is outside issue_age_min to issue_age_max, 20 to 75",
     None),
    ("an issue age below a bound raised to 21", None, {"issue_age_min": 21}, 5,
     "point_id 5: the issue age, 20, is outside issue_age_min to issue_age_max, 21 to 75",
     1164),
    ("an issue age above a bound lowered to 74", None, {"issue_age_max": 74}, 6,
     "point_id 6: the issue age, 75, is outside issue_age_min to issue_age_max, 20 to 74",
     504),
    ("issue_age_min at 20.5", None, {"issue_age_min": 20.5}, 1,
     "point_id 1: issue_age_min must be a whole number of years, not 20.5", 924),
    ("issue_age_max at 75.5", None, {"issue_age_max": 75.5}, 1,
     "point_id 1: issue_age_max must be a whole number of years, not 75.5", 924),
    ("omega_age_max at 118.5", None, {"omega_age_max": 118.5}, 1,
     "point_id 1: omega_age_max must be a whole number of years, not 118.5", 924),
    ("cycle_months_max at 24.5", None, {"cycle_months_max": 24.5}, 1,
     "point_id 1: cycle_months_max must be a whole number of months, not 24.5", 924),
    ("a terminal age above a bound lowered to 117", None, {"omega_age_max": 117}, 2,
     "point_id 2: the terminal age for sex F, 118, is above omega_age_max, 117", 1008),
    ("a female terminal age of 119", None, {"omega_age_female": 119.0}, 2,
     "point_id 2: the terminal age for sex F, 119, is above omega_age_max, 118", 1008),
    ("a terminal age past the mortality table", None,
     {"omega_age_female": 119.0, "omega_age_max": 119}, 2,
     "point_id 2: the terminal age for sex F, 119, is above mort_table.csv's last age for "
     "the sex, 118", 1008),
    ("a terminal age below the issue age", None, {"omega_age_male": 39.0}, 1,
     "point_id 1: the terminal age for sex M, 39, is below the issue age, 40", 924),
    ("a male terminal age of 116.5", None, {"omega_age_male": 116.5}, 2,
     "point_id 2: omega_age_male must be a whole number of years, 0 or more, not 116.5",
     1008),
    ("a female terminal age of -1", None, {"omega_age_female": -1.0}, 1,
     "point_id 1: omega_age_female must be a whole number of years, 0 or more, not -1.0",
     924),
    ("a cycle of 0", _set("cycle_months", [1], 0), {}, 1,
     "point_id 1: the cycle, 0 months, is outside 1 to cycle_months_max, 24", None),
    ("a cycle of 25", _set("cycle_months", [1], 25), {}, 1,
     "point_id 1: the cycle, 25 months, is outside 1 to cycle_months_max, 24", None),
    ("a cycle above a bound lowered to 23", None, {"cycle_months_max": 23}, 1,
     "point_id 1: the cycle, 24 months, is outside 1 to cycle_months_max, 23", 924),
    ("a 65歳払済 point issued at 65", _set("issue_age", [8], 65), {}, 8,
     "point_id 8: a to_65 point issued at 65 pays no premium before age 65", None),
    # Each bound written as a float, which the compiled model will hold as an int, printed
    # as it will.
    ("an issue age below a bound raised to 21, written as a float", None,
     {"issue_age_min": 21.0}, 5,
     "point_id 5: the issue age, 20, is outside issue_age_min to issue_age_max, 21 to 75",
     1164),
    ("an issue age above a bound lowered to 74, written as a float", None,
     {"issue_age_max": 74.0}, 6,
     "point_id 6: the issue age, 75, is outside issue_age_min to issue_age_max, 20 to 74",
     504),
    ("a terminal age above a bound lowered to 117, written as a float", None,
     {"omega_age_max": 117.0}, 2,
     "point_id 2: the terminal age for sex F, 118, is above omega_age_max, 117", 1008),
    ("a cycle above a bound lowered to 23, written as a float", None,
     {"cycle_months_max": 23.0}, 1,
     "point_id 1: the cycle, 24 months, is outside 1 to cycle_months_max, 23", 924),
    # And each terminal age, which the compiled model will hold as a float, written as an
    # int, printed as it will (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*).
    ("a female terminal age of -1, written as an int", None, {"omega_age_female": -1}, 1,
     "point_id 1: omega_age_female must be a whole number of years, 0 or more, not -1.0",
     924),
    ("a terminal age below the issue age, written as an int", None,
     {"omega_age_male": 39}, 1,
     "point_id 1: the terminal age for sex M, 39, is below the issue age, 40", 924),
    ("a female terminal age of 119, written as an int", None, {"omega_age_female": 119},
     2, "point_id 2: the terminal age for sex F, 119, is above omega_age_max, 118", 1008),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(
        tmp_path, case, edit, refs, point, message, frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.7).

    ``Cancer_JP_S`` refuses an issue age outside 20 to 75, but projects a terminal age
    its mortality table lacks or one below the issue age, a cycle of any length, which at 0
    recurses without end, and a 65歳払済 point issued at 65, which pays no premium.  The
    contract does not write them, and the compiled model's caches will be sized from the
    contract: a frame of at most 1,188 months and the horizon, a pipeline of at most 23
    lags.  So the frame refuses such a point, naming it, as it refuses a point past its
    cover, and every report with it (:data:`NOT_ISSUED`): each value just past a bound, and
    each bound moved past a committed twin, whose frame at the shipped bound is its cover,
    on a model read afresh.  A bound off by one, or a refusal lost, lets a point through.
    The table reads either way.  Every Reference is set on a model just read, before its
    projection computes anything (K7).  The table is the committed one, edited by its own
    labels and then labelled otherwise than by position (:func:`_read_extract`), so that a
    refusal naming its point by ``idx + 1`` names another and fails.
    """
    model = _read_extract(tmp_path, edit)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused(_point(model, _extract_label(point)).result_cf, _on_extract(message, point))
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


def _without(point_id, lag):
    """An edit of the pipeline that drops the row of ``point_id`` at ``lag`` and adds its
    share to the point's lag 1, so that its shares still sum to 1."""
    def edit(table):
        hit = (table["point_id"] == point_id) & (table["lag"] == lag)
        share = float(table.loc[hit, "pols_locked_init"].iloc[0])
        table = _moved_share(point_id, share)(table)
        return table[~hit].reset_index(drop=True)
    return edit


# A pipeline that holds other lags than its point reads, which Data's rules admit, each row
# a valid cohort and the shares still summing, refused by proj_len(), as (case, the table's
# edit, the pipeline's edit, the point, the lag the case is about, the message): a lag
# missing inside the pipeline, the last lag missing, and the point moved later than its
# pipeline.  Point 9 is the anchor cell at 12, its lags 1 to 9; point 10 the same at 27,
# its lags 1 to 23.  Each lag is one the frame reads: the array, placed by order, holds
# the next lag's cohort there in the first case and its NaN padding in the other two.
PIPELINE_LAGS = [
    ("a lag missing inside the pipeline", None, _without(9, 5), 9, 5,
     "point_id 9: locked_pipeline_sec.csv holds 8 lags, where a point in force 12 months "
     "holds one for each of its lags 1 to 9, min(cycle_months - 1, duration_mth - "
     "wait_months)"),
    ("the last lag missing", None, _without(10, 23), 10, 23,
     "point_id 10: locked_pipeline_sec.csv holds 22 lags, where a point in force 27 "
     "months holds one for each of its lags 1 to 23, min(cycle_months - 1, duration_mth - "
     "wait_months)"),
    ("a point moved later than its pipeline", _set("duration_mth", [9], 13), None, 9, 10,
     "point_id 9: locked_pipeline_sec.csv holds 9 lags, where a point in force 13 months "
     "holds one for each of its lags 1 to 10, min(cycle_months - 1, duration_mth - "
     "wait_months)"),
]


@pytest.mark.parametrize("case, edit, pipeline_edit, point, lag, message", PIPELINE_LAGS,
                         ids=[c[0] for c in PIPELINE_LAGS])
def test_a_pipeline_that_does_not_hold_its_point_s_lags_is_refused_by_proj_len(
        tmp_path, case, edit, pipeline_edit, point, lag, message):
    """``proj_len()`` refuses a point whose pipeline holds other lags than it reads (§6.7).

    ``pols_locked_init(lag)`` reads each lag of ``1 .. min(C - 1, duration_mth - W)`` from
    the companion, and a lag the companion lacked would be a ``KeyError`` deep in a chain,
    or, were it read as 0, a cohort lost without a word.  ``Data`` holds each row to a lag
    its point can have, once each, and the shares to 1, but not the rows to every lag: so
    the frame counts them, by ``Data.locked_pipeline_count``, the count of lags from 1 to
    the point's last that ``Data`` admits being every lag only where it is that many, and
    refuses the point, naming it, the lags it holds and the lags it reads
    (:data:`PIPELINE_LAGS`), on an extract labelled otherwise than by position.

    The reader refuses it too, before its read: ``pols_locked_init`` at the lag the case is
    about, one the frame reads, asks ``proj_len()`` first, where the array holds the next
    lag's cohort, placed by order, or its padding; and so does ``net_cf(0)``, which opens on
    every cohort the point holds.  Each is asked on its own, since ``result_cf`` and
    ``proj_len`` ask ``proj_len()`` themselves.
    """
    model = _read_extract(tmp_path, edit, pipeline_edit)
    try:
        model.Data.locked_pipeline()
        p = _point(model, _extract_label(point))
        refusal = _on_extract(message, point)
        _refused(lambda: p.pols_locked_init(lag), refusal)
        _refused(lambda: p.net_cf(0), refusal)
        _refused(p.result_cf, refusal)
    finally:
        _release_all(model)
        model.close()


# The shipped roll_fwd_tol, the tolerance of the cap checks.
_TOL = 1e-10


def _ledger_past(cap, tol):
    """The first float ledger ``m`` past ``cap`` by more than ``tol / 2``, ``m - cap >
    tol / 2``, as ``proj_len()`` writes it: where the valuation month's residual of
    ``check_treat_cap``, the draw 0, first exceeds half its tolerance."""
    m = cap + tol / 2.0
    while m - cap > tol / 2.0:
        m = math.nextafter(m, -math.inf)
    while not m - cap > tol / 2.0:
        m = math.nextafter(m, math.inf)
    return m


def _held(x, toward):
    """The float nearest ``x`` toward ``toward``, ``x`` itself first, that a table the tests
    write gives the models back as itself: pandas' default parser, the models' reader, can
    read no text as some doubles, ``12.000000000050001`` among them, and the writer then
    writes the text it reads nearest (:func:`jp_sec_support._float_texts`)."""
    while _default_reads(_float_texts([x])) != [x]:
        x = math.nextafter(x, toward)
    return x


def _cap_below(ledger, tol):
    """The largest float cap ``c`` that ``ledger`` passes by more than ``tol`` times ``c``,
    halved, ``ledger - c > tol c / 2``, as ``proj_len()`` writes it: where the valuation
    month's residual of ``check_adv_cap``, the draw 0, first exceeds half its tolerance as
    the cap falls."""
    c = ledger / (1.0 + tol / 2.0)
    while not ledger - c > tol * c / 2.0:
        c = math.nextafter(c, -math.inf)
    while ledger - math.nextafter(c, math.inf) > tol * math.nextafter(c, math.inf) / 2.0:
        c = math.nextafter(c, math.inf)
    return c


# A ledger opened past its cap, which proj_len() refuses where the valuation month's
# excursion is more than half what the cap check allows and accepts within it, as (case,
# the table edit or None, the References set, the point, the ledger, and the outcome: the
# refusal; "edge", the point projected, the valuation month's residual within half the
# tolerance and the check closing in every month; or "closes", the point projected and
# its check closing in every month).  S reaches a ledger a few ulps past its cap (the
# every-state test), which its own checks pass, so the refusal is at half the check's
# tolerance: refused one float past it, accepted at it.  The other half is the rounding's.
# A ledger past its cap draws nothing and moves only by its dilution, whose roundings
# carry it up by at most 2**-52 of itself a month, at most 1,308 x 2**-52 of it over the
# longest frame (proj_len()'s docstring): at the check's whole tolerance the 12-month
# ledger failed its check from t = 8, in 187 of its 227 months, by up to 1.000124e-10
# (M11's review), and at half of it closes in every month.  Point 15 is point 4 at 481, its
# 12-month treatment ledger at the cap, the cap a column of the table; point 22 the anchor
# cell at 240, read under adv_freq 12, its 先進医療 ledger within a draw of the shipped cap,
# the cap a Reference Data cannot read; point 24 the no-waiver point at 700, its ledger at
# the cap and flagged, which draws on itself (adv_cap_eff), so that a cap lowered below it
# leaves the rider closed and its check closing.  The treatment ledger is a column, so
# each of its two cases is the float the table gives back nearest the turn on its side
# (:func:`_held`): the first float past it, 12.000000000050001, is one the reader cannot
# hold, and the case refused is the next.
_K15 = int(_committed().at[15, "treat_cap"])
_M15 = _held(_ledger_past(_K15, _TOL), math.inf)
_E15 = _held(math.nextafter(_ledger_past(_K15, _TOL), 0.0), 0.0)
_V22 = float(_committed().at[22, "adv_paid_init"])
_C22 = _cap_below(_V22, _TOL)
_V24 = float(_committed().at[24, "adv_paid_init"])
LEDGER_CAPS = [
    ("a treatment ledger past its cap by more than the check allows",
     _set("treat_months_init", [15], _M15), {}, 15, "treat",
     f"point_id 15: treat_months_init, {_M15}, is above the point's treat_cap, {_K15}, by "
     f"more than roll_fwd_tol / 2, {_TOL / 2.0}, half what check_treat_cap allows"),
    ("a treatment ledger past its cap by half what the check allows",
     _set("treat_months_init", [15], _E15), {}, 15, "treat", "edge"),
    ("a treatment ledger a float past its cap",
     _set("treat_months_init", [15], math.nextafter(float(_K15), 13.0)), {}, 15, "treat",
     "closes"),
    ("a 先進医療 ledger past a cap lowered below it by more than half the check", None,
     {"adv_cap": _C22}, 22, "adv",
     f"point_id 22: adv_paid_init, {_V22}, is above adv_cap, {_C22}, by more than "
     f"roll_fwd_tol times adv_cap / 2, {_TOL * _C22 / 2.0}, half what check_adv_cap "
     f"allows"),
    ("a 先進医療 ledger past a cap lowered below it by half what the check allows", None,
     {"adv_cap": math.nextafter(_C22, math.inf)}, 22, "adv", "edge"),
    ("a 先進医療 ledger at a cap lowered to it", None, {"adv_cap": _V22}, 22, "adv",
     "closes"),
    ("a flagged ledger past a cap lowered below it by more than half the check", None,
     {"adv_cap": _cap_below(_V24, _TOL)}, 24, "adv", "closes"),
    # The cap written as an int, which the compiled model holds as a float, printed as it
    # will.
    ("a 先進医療 ledger past a cap written as an int", None, {"adv_cap": int(_V22)}, 22,
     "adv",
     f"point_id 22: adv_paid_init, {_V22}, is above adv_cap, {float(int(_V22))}, by more "
     f"than roll_fwd_tol times adv_cap / 2, {_TOL * float(int(_V22)) / 2.0}, half what "
     f"check_adv_cap allows"),
]

# Each ledger's draw, its check's residual and its check.
LEDGER_DRAWS = {"treat": ("paid_months", "check_treat_cap_resid", "check_treat_cap"),
                "adv": ("adv_pay", "check_adv_cap_resid", "check_adv_cap")}


def _finite(ref, value, points="all"):
    """Cases of a Reference whose domain is a finite number, zero or more: 0 and
    ``value`` accepted, where given, and the float below 0, the int -1, NaN and infinity
    refused."""
    accepted = (("0", 0.0), *((("a large value", value),) if value is not None else ()))
    return [*[(f"{ref} at {case}", {ref: v}, points, "accepted", None)
              for case, v in accepted],
            *[(f"{ref} at {case}", {ref: v}, points, "refused",
               f"{ref} must be a finite number, 0 or more, not {float(v)}")
              for case, v in (("the float below 0", _BELOW), ("the int -1", -1),
                              ("NaN", math.nan), ("infinity", math.inf))]]


def _ranged(ref, top, points="all", also=None):
    """Cases of a Reference whose domain is from 0 to ``top``, set with ``also``: each edge
    accepted, and the float next outside each, the int past the top and NaN refused."""
    return [*[(f"{ref} at {case}", {**(also or {}), ref: v}, points, "accepted", None)
              for case, v in (("0", 0.0), (f"{top}", float(top)))],
            *[(f"{ref} at {case}", {**(also or {}), ref: v}, points, "refused",
               f"{ref} must be a number from 0 to {top}, not {float(v)}")
              for case, v in (("the float below 0", _BELOW),
                              (f"the float above {top}",
                               math.nextafter(float(top), 2.0 * top)),
                              (f"the int {top + 1}", top + 1), ("NaN", math.nan))]]


def _switch(ref):
    """Cases of a switch, read on every point: True and 0 accepted, the int 2, 0.5 and
    NaN refused."""
    return [*[(f"{ref} at {case}", {ref: v}, "all", "accepted", None)
              for case, v in (("True", True), ("0", 0))],
            *[(f"{ref} at {case}", {ref: v}, "all", "refused",
               f"{ref} must be True or False, or 0 or 1, not {float(v)}")
              for case, v in (("the int 2", 2), ("0.5", 0.5), ("NaN", math.nan))]]


def _whole(ref, low, points, accepted):
    """Cases of a Reference whose domain is a whole number of months, ``low`` or more:
    ``accepted`` accepted, and the int below ``low``, a fraction, NaN and infinity
    refused."""
    more = {0: "0 or more", 1: "1 or more"}[low]
    return [*[(f"{ref} at {a}", {ref: a}, points, "accepted", None) for a in accepted],
            *[(f"{ref} at {case}", {ref: v}, points, "refused",
               f"{ref} must be a whole number of months, {more}, not {float(v)}")
              for case, v in ((f"the int {low - 1}", low - 1),
                              ("a fraction", accepted[-1] + 0.5),
                              ("NaN", math.nan), ("infinity", math.inf))]]


# The bounds, the terminal ages and the tolerance, which every point reads alike, and the
# seven References with a range that some points read: each not finite is refused on every
# point, by name, first (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
# Term's pool* and *Decided at the review of M5*).  At NaN a bound bounds nothing, no
# comparison with NaN holding, and at an infinity it bounds nothing or its refusal's int()
# raises OverflowError; the tolerance at infinity passes whatever a check compares, and at
# NaN or minus infinity fails whatever it compares; and each of the seven is refused on a
# point that does not read it too, so that a value one point refuses every point refuses,
# whatever else is set: cancer_death_share whatever net_of_cancer.  Each range is refused
# on the points that read it (:data:`DOMAINS`).
NONFINITE_REFS = {"issue_age_min": "a whole number of years",
                  "issue_age_max": "a whole number of years",
                  "omega_age_max": "a whole number of years",
                  "cycle_months_max": "a whole number of months",
                  "omega_age_male": "a whole number of years, 0 or more",
                  "omega_age_female": "a whole number of years, 0 or more",
                  "roll_fwd_tol": "a finite number",
                  "cancer_death_share": "a finite number",
                  "adv_sev": "a finite number",
                  "disch_mult": "a finite number",
                  "disch_qual_share": "a finite number",
                  "lapse_canc_factor": "a finite number",
                  "renew_reprice_rate": "a finite number",
                  "renewal_months": "a finite number"}
NONFINITE_DOMAINS = [
    (f"{ref} at {case}", {ref: value}, "all", "refused", f"{ref} must be {what}, not {value}")
    for ref, what in NONFINITE_REFS.items()
    for case, value in (("NaN", math.nan), ("infinity", math.inf),
                        ("minus infinity", -math.inf))]

# The default run asks each of NONFINITE_DOMAINS at one value, and the full grid at every
# one (J6): the tolerance at infinity, the value that would make each check vacuous.
NONFINITE_CORE = frozenset({"issue_age_min at NaN", "issue_age_max at infinity",
                            "omega_age_max at minus infinity", "cycle_months_max at NaN",
                            "omega_age_male at infinity",
                            "omega_age_female at minus infinity",
                            "roll_fwd_tol at infinity", "cancer_death_share at NaN",
                            "adv_sev at infinity", "disch_mult at minus infinity",
                            "disch_qual_share at NaN", "lapse_canc_factor at infinity",
                            "renew_reprice_rate at minus infinity",
                            "renewal_months at NaN"})


def _ranges(cases):
    """``cases`` but NaN and infinity: the range of a Reference some points read, which
    :data:`NONFINITE_DOMAINS` refuses not finite on every point, first."""
    return [c for c in cases if not c[0].endswith((" at NaN", " at infinity"))]

# Each Reference's domain at its edges, as (case, the References set, the points that read
# them, what the model does, and its refusal, the point's label put before it):
# "accepted", every such point projected and the twin of the S point that reads it S's in
# every report column; "refused", proj_len() refusing on every such point.  Each is a
# Reference with no table to hold it, which Cancer_JP_S reads unchecked: a rate or a share
# past its range projects a count, a claim or a premium no policy can have, and a NaN or an
# infinity reaching a min or a max written with its bound second is lost there, or bounds
# nothing.  The float next outside each edge and NaN are refused, and, where the domain has
# no upper edge, infinity.  A Reference written as an int, which the compiled model will
# hold as a float, is refused in the same words.  "all" reads every point, and is refused
# first, before the frame asks whether the contract issues the point; "net_of_cancer"
# every point, under the switch; "adv_rider" and "disch_rider" the points that carry the
# rider, "teiki" the 定期 points and "no_waiver" those whose waiver does not fire on
# diagnosis.  insitu_share's, sel_lapse_lambda's and lapse_canc_factor's upper edges are
# the loading tests'.  The 先進医療 References every point reads are refused not finite on
# every point, their ranges on the points with the rider (:data:`OFF_THE_RIDER`); and the
# cap holds every committed ledger below it, so its lower edge is where an unflagged ledger
# passes it by more than half what its check allows, which the ledger test holds
# (:data:`LEDGER_CAPS`).  The seven References with a range that some points read are
# refused not finite on every point (:data:`NONFINITE_DOMAINS`), and each range here on
# the points that read it (:func:`_ranges`).
DOMAINS = [
    *_finite("mort_be_factor", 1e9), *_finite("hosp_rate", 1e9),
    *_finite("surg_per_hosp", 1e9), *_finite("surg_per_insitu", 1e9),
    *_finite("outp_days", 1e9), *_finite("adv_topup_cap", 1e9),
    *[c for c in _finite("adv_cap", 1e12) if not c[0].endswith(" at 0")],
    *_finite("insitu_share", None), *_finite("sel_lapse_lambda", None),
    *_ranges(_finite("adv_sev", 1e9, "adv_rider")),
    *_ranges(_finite("disch_mult", 1e9, "disch_rider")),
    *_ranges(_finite("lapse_canc_factor", None, "no_waiver")),
    *_ranged("mort_age_offset", 1), *_ranged("sel_lapse_ref", 1),
    *_ranged("treat_prob", 1), *_ranged("rel_rate", 12),
    *_ranges(_ranged("cancer_death_share", 1, "net_of_cancer",
                     also={"net_of_cancer": True})),
    *_ranges(_ranged("disch_qual_share", 1, "disch_rider")),
    *[c for c in _ranged("adv_freq", 12, "adv_rider") if not c[0].endswith(" NaN")],
    *_switch("net_of_cancer"), *_switch("hosp_age_gradient"), *_switch("void_adjust"),
    *_ranges(_whole("renewal_months", 1, "teiki", (1.0, 120.0))),
    *_whole("comm_renewal_start", 0, "all", (0.0, 12.0)),
    # adv_freq and adv_topup_rate are read on every point, whose ledger and claim take them
    # times a draw of 0 without the rider, so each is refused not finite on every point,
    # and adv_topup_rate below 0 on a 先進医療 point alone.
    ("adv_freq at NaN", {"adv_freq": math.nan}, "all", "refused",
     "adv_freq must be a finite number, not nan"),
    ("adv_freq at infinity", {"adv_freq": math.inf}, "all", "refused",
     "adv_freq must be a finite number, not inf"),
    ("adv_topup_rate at 0", {"adv_topup_rate": 0.0}, "adv_rider", "accepted", None),
    ("adv_topup_rate at the float below 0", {"adv_topup_rate": _BELOW}, "adv_rider",
     "refused", f"adv_topup_rate must be a finite number, 0 or more, not {_BELOW}"),
    ("adv_topup_rate at the int -1", {"adv_topup_rate": -1}, "adv_rider", "refused",
     "adv_topup_rate must be a finite number, 0 or more, not -1.0"),
    ("adv_topup_rate at NaN", {"adv_topup_rate": math.nan}, "all", "refused",
     "adv_topup_rate must be a finite number, not nan"),
    ("adv_topup_rate at infinity", {"adv_topup_rate": math.inf}, "all", "refused",
     "adv_topup_rate must be a finite number, not inf"),
    # The 定期 repricing's domain is chosen: above -1, where a renewal leaves a premium of
    # the right sign.
    ("renew_reprice_rate at 0", {"renew_reprice_rate": 0.0}, "teiki", "accepted", None),
    ("renew_reprice_rate at the float above -1",
     {"renew_reprice_rate": math.nextafter(-1.0, 0.0)}, "teiki", "accepted", None),
    ("renew_reprice_rate at the int -1", {"renew_reprice_rate": -1}, "teiki", "refused",
     "renew_reprice_rate must be a finite number above -1, not -1.0"),
    *NONFINITE_DOMAINS,
]

# The S point whose twin each domain's accepted case is compared on: the shortest frame
# that reads the Reference, the oldest point's 504 months for those every point reads and
# the 先進医療 rider's, the 退院 rider's point's 744, the 定期 point's 804 and the no-waiver
# point's 888.
DOMAIN_TWIN = {"all": 6, "net_of_cancer": 6, "adv_rider": 6, "disch_rider": 8, "teiki": 3,
               "no_waiver": 7}

# The accepted cases the default run compares with S: an edge of each twin
# :data:`DOMAIN_TWIN` names.
DOMAIN_CORE = frozenset({"mort_be_factor at 0", "adv_freq at 12", "disch_mult at 0",
                         "renew_reprice_rate at the float above -1",
                         "lapse_canc_factor at 0"})


def _domain_params():
    """:data:`DOMAINS` as parametrized cases: by default every refused one but those of
    :data:`NONFINITE_DOMAINS` that :data:`NONFINITE_CORE` leaves to the full grid, and the
    accepted ones of :data:`DOMAIN_CORE`, and every other case on the full grid.

    A refused case reads a model and asks each point that reads the Reference for its
    frame, which costs about a second; an accepted one projects a twin in both models,
    which costs more, so the default run compares an edge on each twin with S, and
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
        return True

    return [pytest.param(*case, id=case[0], marks=() if core(case) else FULL_ONLY)
            for case in DOMAINS]


def _reading(table, reads):
    """The labels of ``table`` whose module reads a Reference of :data:`DOMAINS`."""
    if reads in ("all", "net_of_cancer"):
        return list(table.index)
    if reads == "teiki":
        return [p for p in table.index if table.at[p, "chassis"] == "teiki"]
    if reads == "no_waiver":
        return [p for p in table.index if table.at[p, "waiver_trigger"] != "cancer_diag"]
    return [p for p in table.index if bool(table.at[p, reads])]


# The seven checks, each with its residual.
CHECKS = (("check_pols_roll_fwd", "check_pols_roll_fwd_resid"),
          ("check_cancer_roll_fwd", "check_cancer_roll_fwd_resid"),
          ("check_cycle_ledger", "check_cycle_ledger_resid"),
          ("check_insitu_ledger", "check_insitu_ledger_resid"),
          ("check_treat_cap", "check_treat_cap_resid"),
          ("check_adv_cap", "check_adv_cap_resid"),
          ("check_net_cf", "check_net_cf_resid"))

# The committed points on which each of HELD_NONFINITE's References, not finite, changes no
# number, every check True: the points whose frames the value reaches no month of, by the
# W1 probe (M11's record).
HELD_UNCHANGED = {"inflation_rate": (20,)}

# The References every point reads that no point refuses not finite, as (case, the
# Reference, the value, the committed points whose numbers it leaves as they are): the
# four expenses and the two commission rates reach the cash flow statement in every month
# of cover that pays or incurs them, the acquisition expense and the initial commission
# times a count issued of 0 on a point in force, so that its residual is NaN, NaN itself or
# inf - inf, and check_net_cf fails; the inflation reaches no month before the valuation
# date's first anniversary, NaN or an infinity to the power 0 being 1, so the point whose
# frame ends before it, 20, changes no number, and every other fails check_net_cf
# (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*; the W1 probe
# in M11's record).  The default run asks the inflation at NaN, the one case that leaves a
# point's numbers as they are beside the points it fails, and the full grid every Reference
# at NaN and at both infinities (J6, one case of the kind by default, as M10 keeps it).
HELD_CORE = "inflation_rate at NaN"
HELD_NONFINITE = [
    (f"{ref} at {name}", ref, value, HELD_UNCHANGED.get(ref, ()))
    for ref in ("expense_acq", "expense_maint", "expense_claim_diag", "expense_claim_hosp",
                "inflation_rate", "comm_init_rate", "comm_renewal_rate")
    for name, value in (("NaN", math.nan), ("infinity", math.inf),
                        ("minus infinity", -math.inf))]


def _same_report(a, b):
    """Whether two reports hold the same numbers, NaN for NaN, under the same labels."""
    return (list(a.columns) == list(b.columns) and a.index.equals(b.index)
            and np.array_equal(a.to_numpy(dtype=float), b.to_numpy(dtype=float),
                               equal_nan=True))


@pytest.mark.parametrize(
    "case, ref, value, unchanged",
    [pytest.param(*case, id=case[0], marks=() if case[0] == HELD_CORE else FULL_ONLY)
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
    False, or else every check is True and every report, ``result_cf`` and
    ``result_pols``, is the shipped model's, NaN for NaN: on the points
    :data:`HELD_NONFINITE` names and no other.  So a value read silently as a number on a
    point, a check made vacuous, or a refusal of it on some points alone fails here.  The
    default run asks the inflation at NaN (:data:`HELD_CORE`), and the full grid every
    Reference at NaN and at both infinities.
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
            assert all(p.cells[check]() is True for check, _ in CHECKS), (case, label)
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


# Each 先進医療 Reference every point reads, not finite, on a point without the rider, as
# (case, the References set, the point, the message): the twin of S point 4, F60, and its
# rows at 276 and 481, 14 and 15, which hold no 先進医療 rider (JPLIB-SEC-PLAN.md §4,
# *Settled by WholeLife's E step*).  adv_freq times a draw of 0 is the ledger's step and
# adv_topup_rate times it the top-up, each NaN where the Reference is not finite; the
# top-up's cap reads min(rate pay, cap), which a cap of NaN would lose and one of minus
# infinity carry; and the ledger's residual adds its overflow above adv_cap.
OFF_THE_RIDER = [
    (f"{ref} at {name} on a point without the rider", {ref: value}, point,
     f"point_id {point}: {ref} must be {what}, not {float(value)}")
    for ref, point, what in (("adv_freq", 4, "a finite number"),
                             ("adv_topup_rate", 14, "a finite number"),
                             ("adv_topup_cap", 15, "a finite number, 0 or more"),
                             ("adv_cap", 4, "a finite number, 0 or more"))
    for name, value in (("NaN", math.nan), ("infinity", math.inf),
                        ("minus infinity", -math.inf))]

# The value of each of OFF_THE_RIDER's References the default run asks, and the full grid
# every one (J6).
OFF_THE_RIDER_CORE = {"adv_freq": "NaN", "adv_topup_rate": "infinity",
                      "adv_topup_cap": "minus infinity", "adv_cap": "NaN"}


def _incidence_paths(model, lam, share):
    """``proj_len()``'s two bounds on the incidence loading, each in its cells' order: the
    incidence table's largest annual rate on either limb, ``Data.inc_rate_max``, times the
    loading at a lapse ratio of 1 by ``lam``, and a twelfth of that, as ``inc_rate_mth``
    takes it; and ``share``, the in-situ share, times the loaded rate, and a twelfth of
    that, as ``insitu_rate_mth`` takes it."""
    loaded = (model.Data.inc_rate_max()
              * (1.0 + lam * (1.0 - model.Projection.sel_lapse_ref)))
    return loaded / 12.0, share * loaded / 12.0


def _incidence_refusal(point_id, lam, share, paths):
    """The frame's refusal of a loading whose ``paths``, :func:`_incidence_paths`, pass
    1: the incidence path's, where it does, and else the in-situ path's."""
    inc, insitu = paths
    if inc > 1.0:
        return (f"point_id {point_id}: sel_lapse_lambda, {float(lam)}, loads the incidence "
                f"table's largest rate, at a lapse ratio of 1, to {inc!r} diagnoses a "
                f"month, past 1, where the never-diagnosed lives would go below 0")
    return (f"point_id {point_id}: insitu_share, {float(share)}, and sel_lapse_lambda, "
            f"{float(lam)}, take the incidence table's largest rate, loaded at a lapse "
            f"ratio of 1, to {insitu!r} in-situ diagnoses a month, past 1, where the "
            f"in-situ tier would go below 0")


def _edge(f, start):
    """The largest value ``x`` near ``start`` at which ``f(x)`` is 1 or less, found one
    float at a time: ``f`` rises with ``x``."""
    x = start
    while f(x) > 1.0:
        x = math.nextafter(x, 0.0)
    while f(math.nextafter(x, math.inf)) <= 1.0:
        x = math.nextafter(x, math.inf)
    return x


def _insitu_peak(p):
    """The largest monthly in-situ rate point ``p``'s frame reaches."""
    return max(p.insitu_rate_mth(t) for t in range(p.proj_len()))


def _swapped(table):
    """The sex-factor table with its two ratios swapped, so that ``f_male`` falls with
    age, its female limb peaking where the shipped table's male limb does."""
    return table.assign(f_male=table["f_male"].to_numpy()[::-1])


def test_the_incidence_bound_reads_the_female_limb_where_it_is_the_larger(tmp_path):
    """``Data.inc_rate_max`` reads the larger sex limb in each band, the female one where
    it peaks (M11's review, finding 6).

    On the shipped tables the largest rate is the male limb's, at the 95-99 band, where
    ``f_male`` is 1.968, so a bound reading the male limb alone moves no shipped number.
    On a copy of the sex-factor table with its two ratios swapped (:func:`_swapped`),
    ``f_male`` falls with age and is clamped to 0 from the 95-99 band on, where the female
    limb, ``2 - f``, is 2: the table's largest rate is then the female limb's there,
    2275.13 per 100,000 times 2, and the male limb's largest 0.0107.  So the largest
    ``insitu_share`` the bound admits at the shipped loading, found one float at a time,
    projects S point 2's twin, F35, whose frame reaches that band, its in-situ rate
    taking the bound itself, 1 or less; and one float above it the point is refused by
    name.  A bound reading the male limb alone would admit an in-situ rate past 1.
    """
    model = _read_edited(tmp_path, lambda table: table, edits={SEXF: _swapped})
    try:
        top = model.Data.inc_rate_max()
        assert top == 2275.13 / 100000.0 * 2.0
        most = _edge(lambda v: _incidence_paths(model, 0.0, v)[1], 12.0 / top)
        female = _label(_committed(), "twin", 2, 0)
        for share, refused in ((most, False), (math.nextafter(most, math.inf), True)):
            model.Projection.insitu_share = share
            bound = _incidence_paths(model, 0.0, share)[1]
            p = _point(model, female)
            if refused:
                assert bound > 1.0
                _refused(p.result_cf, _incidence_refusal(female, 0.0, share, (0.0, bound)))
            else:
                assert p.proj_len() > 0 and _insitu_peak(p) == bound <= 1.0
    finally:
        _release_all(model)
        model.close()


@pytest.fixture(scope="class")
def extract_folder(tmp_path_factory):
    """A copy of the product directory whose SEC table and pipeline are the committed ones
    labelled :data:`EXTRACT_LABELS`, which each case that needs no other edit reads
    afresh, closing the model it reads.  Scoped to :class:`TestOnTheExtract`, which holds
    the tests that read it."""
    root = tmp_path_factory.mktemp("extract")
    labels = dict(zip(_committed().index, EXTRACT_LABELS))
    return _sec_inputs(root, _committed().rename(index=labels),
                       _relabel_pipeline(_committed_pipeline()))


class TestOnTheExtract:
    """The tests that read the committed table labelled as an extract
    (:func:`extract_folder`): a ledger past its cap, a Reference outside its domain, a
    rider's Reference on a point without the rider, and the loadings past 1."""

    @pytest.mark.parametrize("case, edit, refs, point, ledger, outcome", LEDGER_CAPS,
                             ids=[c[0] for c in LEDGER_CAPS])
    def test_a_ledger_past_its_cap_by_more_than_its_check_allows_is_refused(
            self, extract_folder, tmp_path, case, edit, refs, point, ledger, outcome):
        """``proj_len()`` refuses a ledger opened past its cap by more than half what the
        cap's check allows in the valuation month, and accepts one within it (§6.7).

        The treatment ledger's cap is a column of the table and the 先進医療 ledger's a
        product-wide Reference, ``Data`` reading neither against the other, so the frame
        holds each: past the cap by more than ``roll_fwd_tol / 2``, or ``roll_fwd_tol``
        times ``adv_cap``, halved, half the ledger check's tolerance for its residual in the
        valuation month, where the draw is 0, and the frame refuses it, naming the point,
        the ledger, the cap and the half tolerance; the other half is the dilution's
        rounding.  Within it, as a ledger S reaches a few ulps past its cap is, the point
        projects, its draw 0 in the valuation month, its residual there within half the
        tolerance, and its check closing in every month of the frame, at the edge itself
        among them; a float past the cap, at the cap exactly, and a flagged ledger, which
        draws on itself, under a cap lowered below it, each closes its check in every month
        (:data:`LEDGER_CAPS`).  Each edge is the float where the refusal's comparison turns,
        on an extract labelled otherwise than by position (:func:`extract_folder`).
        """
        model = (mx.read_model(extract_folder, name=_name("caps")) if edit is None
                 else _read_extract(tmp_path, edit))
        try:
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            p = _point(model, _extract_label(point))
            assert p.roll_fwd_tol == _TOL
            if outcome in ("edge", "closes"):
                draw, resid, check = LEDGER_DRAWS[ledger]
                half = _TOL / 2.0 if ledger == "treat" else _TOL * p.adv_cap / 2.0
                assert len(p.result_cf()) == p.proj_len()
                assert p.cells[draw](0) == 0.0
                assert 0.0 < p.cells[resid](0) <= half or outcome == "closes"
                assert p.cells[check]() is True
            else:
                _refused(p.result_cf, _on_extract(outcome, point))
        finally:
            _release_all(model)
            model.close()

    @pytest.mark.parametrize("case, refs, reads, outcome, message", _domain_params())
    def test_a_reference_outside_its_domain_is_refused(self, extract_folder, case, refs,
                                                       reads, outcome, message):
        """A Reference outside its domain is refused on the points that read it, and inside
        it every such point projects (§6.7, T5).

        Each is set in both models as each is read, before either computes anything, the
        form that runs compiled unchanged (K7).  Outside the domain the frame refuses every
        point whose module reads the Reference, naming the point and the Reference, the
        float next outside either edge, NaN and, where the domain has no upper edge,
        infinity among them, each written as an int too, which the compiled model holds as a
        float (:data:`DOMAINS`); a bound, a terminal age or the tolerance not finite is
        refused on every point, which every point reads, and so is each Reference some
        points read, not finite; and a point without the module reads none of its other
        References, and its frame takes whatever the Reference is.  A value refused on every
        point is refused first, on every point, whatever else the point is
        (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*): the case is read with
        ``issue_age_min`` at 76, or ``issue_age_max`` at 19 where it sets ``issue_age_min``,
        so that the frame would otherwise refuse every point as one the contract does not
        issue.  Inside it, at each edge, no such point is refused, and the twin of S's point
        that reads it, the shortest such frame (:data:`DOMAIN_TWIN`), is S's in every column
        of ``result_cf`` and ``result_pols``, frames ending together: the Reference reaches
        the cells it should, in both models alike.  The SEC table is labelled otherwise than
        by position (:func:`extract_folder`), so that a refusal naming its point by
        ``idx + 1`` names another and fails.
        """
        sec = mx.read_model(extract_folder, name=_name("domain"))
        s = (mx.read_model(model_path(TWIN), name=_name("domain_s"))
             if outcome == "accepted" else None)
        first = {}
        if outcome == "refused" and reads == "all":
            first = ({"issue_age_max": 19} if "issue_age_min" in refs
                     else {"issue_age_min": 76})
        try:
            for model in (sec, s):
                for ref, value in (refs.items() if model is not None else ()):
                    setattr(model.Projection, ref, value)
            for ref, value in first.items():
                setattr(sec.Projection, ref, value)
            table = sec.Data.model_point_table()
            points = _reading(table, reads)
            others = [p for p in table.index if p not in points]
            assert points
            if outcome == "refused":
                for label in points:
                    _refused(_point(sec, label).result_cf, f"point_id {label}: {message}")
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
            _release_all(sec)
            sec.close()
            if s is not None:
                _release_all(s)
                s.close()

    @pytest.mark.parametrize(
        "case, refs, point, message",
        [pytest.param(
            *case, id=case[0],
            marks=() if case[0].startswith(f"{ref} at {OFF_THE_RIDER_CORE[ref]} on")
            else FULL_ONLY)
         for case in OFF_THE_RIDER for ref in case[1]])
    def test_a_rider_s_reference_is_refused_not_finite_on_a_point_without_the_rider(
            self, extract_folder, case, refs, point, message):
        """A 先進医療 Reference that every point reads is refused, not finite, on a point
        without the rider (JPLIB-SEC-PLAN.md §4, *Settled by WholeLife's E step*).

        ``adv_paid`` steps by the month's frequency times the draw, 0 without the rider, and
        ``claims(t, "ADVANCED")`` adds the top-up, its rate times the draw; NaN or an
        infinity times 0 is NaN.  And the ledger's residual adds its overflow above the cap,
        which a cap of NaN or of minus infinity fails on every point.  So ``proj_len()``
        refuses each at NaN, infinity and minus infinity on every point, naming the point,
        before the ranges it holds on the points with the rider, and every report with it
        (:data:`OFF_THE_RIDER`): on a point without the rider, the message asserted whole,
        on an extract labelled otherwise than by position.
        """
        model = mx.read_model(extract_folder, name=_name("off_rider"))
        try:
            (ref, value), = refs.items()
            assert not bool(_committed().at[point, "adv_rider"]), (point, ref)
            setattr(model.Projection, ref, value)
            _refused(_point(model, _extract_label(point)).result_cf,
                     _on_extract(message, point))
        finally:
            _release_all(model)
            model.close()

    def test_a_loading_that_would_take_a_month_s_incidence_past_1_is_refused(
            self, extract_folder):
        """``proj_len()`` refuses a loading under which a month's incidence could pass 1,
        naming the point and the loading (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E
        step*; §6.7).

        The never-diagnosed lives step by ``1 - i``, and the in-situ tier by ``1 - iz``,
        which stay at 0 or more while the month's incidence, and its in-situ rate, are 1 or
        less; past it ``Cancer_JP_S`` projects a negative count without a word.  So the
        frame bounds each path by the table's largest rate, ``Data.inc_rate_max``, either
        limb's largest annual rate, 0.04476745024384286, loaded at a lapse ratio of 1, the
        most the ratio can be, each computed in its cells' order, so that the bound is the
        largest value the cell can take, float for float (:func:`_incidence_paths`).  At the
        shipped tables the largest ``sel_lapse_lambda`` it admits at the shipped
        ``insitu_share`` is 333.81487231899115, the incidence path's edge, and the largest
        ``insitu_share`` at the shipped loading 268.0518978551929, the in-situ path's, above
        1, each found here one float at a time.  At each every point projects, and the
        oldest twin's checks close, its never-diagnosed lives 0 or more; at the in-situ
        path's edge the anchor twin, whose frame reaches the male limb's peak at the 95-99
        band, takes an in-situ rate of the bound itself, 1 or less; one float above either
        edge every point is refused by name, and so is the whole number above it written as
        an int, which the compiled model holds as a float; each on an extract labelled
        otherwise than by position.
        """
        model = mx.read_model(model_path(SEC), name=_name("loading"))
        try:
            share, ref = model.Projection.insitu_share, model.Projection.sel_lapse_ref
            top = model.Data.inc_rate_max()
            lam = _edge(lambda v: _incidence_paths(model, v, share)[0],
                        (12.0 / top - 1.0) / (1.0 - ref))
            most = _edge(lambda v: _incidence_paths(model, 0.0, v)[1], 12.0 / top)
            assert (top, lam, most) == (0.04476745024384286, 333.81487231899115,
                                        268.0518978551929)
        finally:
            _release_all(model)
            model.close()
        oldest = _extract_label(6)
        anchor = _extract_label(_label(_committed(), "twin", 1, 0))
        for refs, refused in (({"sel_lapse_lambda": lam}, False),
                              ({"sel_lapse_lambda": math.nextafter(lam, math.inf)}, True),
                              ({"sel_lapse_lambda": 334}, True),
                              ({"insitu_share": most}, False),
                              ({"insitu_share": math.nextafter(most, math.inf)}, True),
                              ({"insitu_share": 269}, True)):
            model = mx.read_model(extract_folder, name=_name("loading"))
            try:
                for name, value in refs.items():
                    setattr(model.Projection, name, value)
                v_lam = model.Projection.sel_lapse_lambda
                v_share = model.Projection.insitu_share
                paths = _incidence_paths(model, v_lam, v_share)
                assert (max(paths) > 1.0) is refused, refs
                for label in model.Data.model_point_table().index:
                    if refused:
                        _refused(_point(model, label).result_cf,
                                 _incidence_refusal(label, v_lam, v_share, paths))
                    else:
                        assert _point(model, label).proj_len() > 0, label
                if not refused:
                    p = _point(model, oldest)
                    assert all(p.cells[check]() is True for check, _ in CHECKS), refs
                    assert min(p.result_pols()["pols_healthy"]) >= 0.0, refs
                if refs == {"insitu_share": most}:
                    assert _insitu_peak(_point(model, anchor)) == paths[1] <= 1.0
            finally:
                _release_all(model)
                model.close()

    def test_a_diagnosed_lapse_loading_past_1_is_refused(self, extract_folder):
        """``proj_len()`` refuses a diagnosed lapse loading that could take a month's lapse
        past 1, on the points that read it (JPLIB-SEC-PLAN.md §6.7).

        On the no-waiver and disability designs the diagnosed lives lapse at ``w
        lapse_canc_factor``, and past 1 they would go below 0, a count no policy can have,
        which ``Cancer_JP_S`` projects without a word.  So the frame bounds
        ``lapse_canc_factor`` by the lapse table's largest monthly rate,
        ``Data.lapse_rate_mth_max``, 0.007828420342483211: the largest factor it admits,
        127.73969156628034, found one float at a time, projects every such point, and one
        float above it, and 128 written as an int, every such point is refused by name,
        while a point whose premium is waived on diagnosis reads no such lapse and projects;
        on an extract labelled otherwise than by position.
        """
        model = mx.read_model(extract_folder, name=_name("lapse_load"))
        try:
            worst = model.Data.lapse_rate_mth_max()
            factor = _edge(lambda v: v * worst, 1.0 / worst)
            assert (worst, factor) == (0.007828420342483211, 127.73969156628034)
            table = model.Data.model_point_table()
        finally:
            _release_all(model)
            model.close()
        reading = _reading(table, "no_waiver")
        assert reading and len(reading) < len(table)
        for value, refused in ((factor, False), (math.nextafter(factor, math.inf), True),
                               (128, True)):
            model = mx.read_model(extract_folder, name=_name("lapse_load"))
            try:
                model.Projection.lapse_canc_factor = value
                for label in table.index:
                    p = _point(model, label)
                    if refused and label in reading:
                        _refused(p.result_cf, (
                            f"point_id {label}: lapse_canc_factor, {float(value)}, takes "
                            f"the lapse table's largest monthly rate to {value * worst!r}, "
                            f"past 1, where the diagnosed lives would go below 0"))
                    else:
                        assert p.proj_len() > 0, label
            finally:
                _release_all(model)
                model.close()


def test_no_frame_outruns_the_contract_s_longest_cover(tmp_path):
    """No frame runs past age ``omega_age_max + 1`` (§6.7, the C step's caches).

    A frame ends at its sex's terminal age plus one, which ``proj_len()`` holds to
    ``omega_age_max``, 118, and to the last age the mortality table holds for the sex;
    from an issue age of ``issue_age_min``, 20, it is 1,188 months at the most, the
    contract's longest cover, from which the C step sizes the ``t`` cache.  So the female
    point issued at 20 has a frame of 1,188 months, and so does the male point issued at
    20 under a male terminal age raised to 118, the mortality table's male rows extended to
    it, and no further (:data:`NOT_ISSUED`).
    """
    committed = _committed()
    female, male = _label(committed, "twin", 2, 0), _label(committed, "twin", 5, 0)

    def mort_to_118(table):
        last = table[table["sex"] == "M"].iloc[[-1]]
        return pd.concat([table, last.assign(age=117), last.assign(age=118)],
                         ignore_index=True)

    model = _read_edited(tmp_path, _set("issue_age", [female], YOUNGEST),
                         edits={MORT: mort_to_118})
    try:
        assert _point(model, female).proj_len() == 1188
        assert int(model.Data.mort_age_last()[0]) == 118
        model.Projection.omega_age_male = 118.0
        assert _point(model, male).proj_len() == 1188
    finally:
        _release_all(model)
        model.close()


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count, whole numbers in any type, the horizon and each bound's edge are read.

    A count of 0 is a point that projects zeros, and a cohort's share of 0 with it, a
    point whose lives have all left; ``27.0`` is a whole number of months, read back as the
    int the policy clock counts in; a policy issued 120 months after the valuation date,
    the shipped ``future_horizon_mth``, is the last one the table admits.  Flags written 0
    and 1 throughout their columns read as True and False do.  A treatment ledger at its
    cap, the 上皮内 allowance used up and a 先進医療 ledger at its cap, flagged, are states a
    policy in force can hold, and read: the month's treatment pays no month, a diagnosis in
    situ no benefit and the 先進医療 draw is 0, and each ledger's check closes.  And each
    bound of the contract at its edge has its frame: an issue age of 20 and of 75, a female
    terminal age of 118, a cycle of 1 month and of 24, and a 65歳払済 point issued at 64.
    The anchor cell at 27, ``C + W``, the first month an open share may be held, holds
    one, which a month earlier is refused (:data:`MALFORMED`).
    The 定期 twin and the 退院 point at 120, which between them hold every flag True,
    project with their flags written as 0 and 1 what the committed table projects,
    exactly; the 退院 twin is the 65歳払済 point issued at 64.
    """
    committed = _committed()
    zero = _label(committed, "derived", 1, 912)
    future = _label(committed, "future", 7, -13)
    anchor = _label(committed, "derived", 1, 27)
    discharge = _label(committed, "derived", 8, 120)
    flags = ("adv_rider", "disch_rider", "repeat_conditioned")

    def edit(table):
        table = _set("policy_count", [zero], 0.0)(table)
        table = _set("cohort_frac_init", [zero], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        table = table.assign(**{f: table[f].astype(int) for f in flags})
        table = _set("treat_months_init", [anchor], 60.0)(table)
        table = _set("insitu_avail_init", [anchor], 0.0)(table)
        table = _set("adv_paid_init", [anchor], 2e7)(table)
        table = _set("adv_capped_init", [anchor], 1)(table)
        table = _set("cycle_months", [1], 1)(table)
        return _set("issue_age", [8], 64)(table)

    model = _read_edited(tmp_path, edit)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        assert all(read[f].dtype == "int64" for f in flags)
        df = _point(model, zero).result_cf()
        assert len(df) == 12 and (df == 0.0).all().all()
        p = _point(model, anchor)
        assert p.duration_mth(0) == 27 and type(p.duration_mth(0)) is int
        assert p.cycle_months() + p.wait_months() == 27 and p.pols_open_init() > 0.0
        assert p.paid_months(0) == 0.0 and p.adv_pay(0) == 0.0
        assert p.claims(0, _code(p, "INSITU")) == 0.0 and p.pols_if(1) > 0.0
        assert p.check_treat_cap() and p.check_adv_cap() and p.check_insitu_ledger()
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 1008, 1.0)
        for point, months in ((5, 1164), (6, 504), (2, 1008), (1, 924), (8, 636)):
            assert _point(model, point).proj_len() == months, point
        assert _point(model, 1).cycle_months() == 1
        assert all(bool(read.at[discharge, f]) for f in flags[:2])
        for point in (3, discharge):
            assert frame_mismatches(_point(sec_model, point).result_cf(),
                                    _point(model, point).result_cf(),
                                    rtol=0, atol=0) == [], point
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# T5 -- the assumption tables
#
# Each case is the shipped tables with one fault, read from a copy, refused by its Data cell
# alone, naming the file, the column and its lines, the header line 1, and through a
# projection of the first point that reads the table.  The lines are the shipped files':
# mort_table.csv holds M at ages 20 to 116 on lines 2 to 98, then F at 20 to 118 on lines 99
# to 197, so M's age a is on line a - 18 and F's on line a + 79; lapse_table.csv policy
# years 1 to 21 on lines 2 to 22; incidence_table.csv the band edges 15, 20, ..., 100 on
# lines 2 to 19, so band b is on line (b - 15) / 5 + 2; hosp_stay_table.csv all_ages from 0
# on line 2 and age_band from 0, 35, 65 and 75 on lines 3 to 6; and sex_factor_table.csv
# ages 37.5 and 72.5, and survival_table.csv M and F, on lines 2 and 3.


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


def _stay(basis, age_from):
    return lambda t: (t["basis"] == basis) & (t["age_from"] == age_from)


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "
INC_RATE = f"{INC}: rate_per_100k must be a number, zero or more; it is not on line "
F_MALE = f"{SEXF}: f_male must be a number from 0 to 2; it is not on line "
SURV_RATE = f"{SURV}: surv_5y must be a number above 0 and no more than 1; it is not on line "
DAYS = f"{STAY}: days must be a number, zero or more; it is not on line "


def _ages_apart(*faults, first=20):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each age below 0 and each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from {first}, the table's first, to "
            f"its own last, one row an age, none below 0; " + "; ".join(faults))


YEARS = (f"{LAPSE}: the policy years must run from 1, one row a year, without a gap or a "
         f"repeat; ")
BANDS = f"{INC}: the bands must run five years apart, without a gap or a repeat; "


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every table is read by every point.  A value no point reads is refused too: the
# 15-19 band's rate, which no point issued at 20 or older reads, and the age_band stays,
# which only ``hosp_age_gradient`` reads.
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
    ("an age below 0", MORT, _written("age", -1, _mort("M", 20)), "mort_age_first",
     _ages_apart("age -1, below 0, is on lines [2]", "no line holds sex M, age 20"), 1),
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
    ("a policy year below 1", LAPSE, _written("policy_year", 0, _key_is("policy_year", 1)),
     "lapse_last_year",
     YEARS + "policy_year 0, below 1, is on lines [2]; no line holds policy_year 1", 1),
    ("a band edge not whole", INC, _written("band_start", 40.5, _key_is("band_start", 40)),
     "inc_band_first",
     f"{INC}: band_start must be a whole number; it is not on line [7]", 1),
    ("a band edge written as text", INC,
     _written("band_start", "x", _key_is("band_start", 20)),
     "inc_band_first",
     f"{INC}: band_start must be a whole number; it is not on line [3]", 1),
    ("a band edge of 2**53", INC,
     _written("band_start", 2.0 ** 53, _key_is("band_start", 90)),
     "inc_band_first",
     f"{INC}: band_start must be below 2**53 in size; it is not on line [17]", 1),
    ("a band edge off the five-year step", INC,
     _written("band_start", 42, _key_is("band_start", 40)), "inc_band_first",
     f"{INC}: band_start must be a multiple of 5; it is not on line [7]", 1),
    ("a band twice", INC, _repeated(_key_is("band_start", 45)), "inc_band_first",
     BANDS + "band_start 45 repeats on lines [8, 20]", 1),
    ("a band missing", INC, _dropped(_key_is("band_start", 50)), "inc_band_first",
     BANDS + "no line holds band_start 50", 1),
    ("two bands missing", INC,
     _dropped(lambda t: t["band_start"].isin([50, 55])), "inc_band_first",
     BANDS + "no line holds band_start 50 to 55", 1),
    ("a blank incidence rate", INC, _written("rate_per_100k", float("nan"),
                                             _key_is("band_start", 40)),
     "inc_band_first", INC_RATE + "[7]", 1),
    ("a negative incidence rate", INC,
     _written("rate_per_100k", -1.0, _key_is("band_start", 35)), "inc_band_first",
     INC_RATE + "[6]", 1),
    ("an infinite incidence rate", INC,
     _written("rate_per_100k", float("inf"), _key_is("band_start", 25)), "inc_band_first",
     INC_RATE + "[4]", 1),
    ("a text incidence rate in a band no point reads", INC,
     _written("rate_per_100k", "many", _key_is("band_start", 15)), "inc_band_first",
     INC_RATE + "[2]", 1),
    ("a blank sex factor age", SEXF, _written("age", float("nan"), _key_is("age", 37.5)),
     "sex_factor_age_first",
     f"{SEXF}: age must be a finite number; it is not on line [2]", 1),
    ("an infinite sex factor age", SEXF,
     _written("age", float("inf"), _key_is("age", 72.5)), "sex_factor_age_first",
     f"{SEXF}: age must be a finite number; it is not on line [3]", 1),
    ("a sex factor age written as text", SEXF,
     _written("age", "mid", _key_is("age", 37.5)), "sex_factor_age_first",
     f"{SEXF}: age must be a finite number; it is not on line [2]", 1),
    ("a sex factor age twice", SEXF, _repeated(_key_is("age", 37.5)),
     "sex_factor_age_first",
     f"{SEXF}: each age must have one row; age 37.5 repeats on lines [2, 4]", 1),
    ("one sex factor age", SEXF, _dropped(_key_is("age", 72.5)), "sex_factor_age_first",
     f"{SEXF}: the table must hold two ages or more; it holds 1", 1),
    ("a blank sex factor", SEXF, _written("f_male", float("nan"), _key_is("age", 72.5)),
     "sex_factor_age_first", F_MALE + "[3]", 1),
    ("a sex factor past 2", SEXF, _written("f_male", 2.5, _key_is("age", 37.5)),
     "sex_factor_age_first", F_MALE + "[2]", 1),
    ("a negative sex factor", SEXF, _written("f_male", -0.1, _key_is("age", 37.5)),
     "sex_factor_age_first", F_MALE + "[2]", 1),
    ("an unknown survival sex", SURV, _written("sex", "X", _key_is("sex", "M")),
     "survival_rates", f"{SURV}: sex must be M or F; it is not on line [2]", 1),
    ("a survival sex twice", SURV, _repeated(_key_is("sex", "F")), "survival_rates",
     f"{SURV}: each sex must have one row; sex F is on lines [3, 4]", 1),
    ("a survival sex missing", SURV, _dropped(_key_is("sex", "M")), "survival_rates",
     f"{SURV}: each sex must have one row; sex M is on lines []", 1),
    ("a blank survival ratio", SURV, _written("surv_5y", float("nan"), _key_is("sex", "F")),
     "survival_rates", SURV_RATE + "[3]", 1),
    ("a survival ratio of 0", SURV, _written("surv_5y", 0.0, _key_is("sex", "M")),
     "survival_rates", SURV_RATE + "[2]", 1),
    ("a survival ratio past 1", SURV, _written("surv_5y", 1.5, _key_is("sex", "F")),
     "survival_rates", SURV_RATE + "[3]", 1),
    ("a text survival ratio", SURV, _written("surv_5y", "most", _key_is("sex", "M")),
     "survival_rates", SURV_RATE + "[2]", 1),
    ("an unknown stay basis", STAY, _written("basis", "all", _stay("all_ages", 0)),
     "hosp_stay_rows",
     f"{STAY}: basis must be all_ages or age_band; it is not on line [2]", 1),
    ("a stay band not whole", STAY, _written("age_from", 35.5, _stay("age_band", 35)),
     "hosp_stay_rows", f"{STAY}: age_from must be a whole number; it is not on line [4]",
     1),
    ("a stay band written as text", STAY, _written("age_from", "x", _stay("age_band", 65)),
     "hosp_stay_rows", f"{STAY}: age_from must be a whole number; it is not on line [5]",
     1),
    ("a stay band of 2**53", STAY, _written("age_from", 2.0 ** 53, _stay("age_band", 75)),
     "hosp_stay_rows",
     f"{STAY}: age_from must be below 2**53 in size; it is not on line [6]", 1),
    ("a basis and band twice", STAY, _repeated(_stay("age_band", 35)), "hosp_stay_rows",
     f"{STAY}: each basis and age_from must have one row; basis age_band, age_from 35 is "
     f"on lines [4, 7]", 1),
    ("a blank stay", STAY, _written("days", float("nan"), _stay("all_ages", 0)),
     "hosp_stay_rows", DAYS + "[2]", 1),
    ("a negative stay", STAY, _written("days", -1.0, _stay("age_band", 65)),
     "hosp_stay_rows", DAYS + "[5]", 1),
    ("an infinite stay", STAY, _written("days", float("inf"), _stay("age_band", 75)),
     "hosp_stay_rows", DAYS + "[6]", 1),
    ("a text stay", STAY, _written("days", "long", _stay("age_band", 0)),
     "hosp_stay_rows", DAYS + "[3]", 1),
]


@pytest.mark.parametrize("case, file, edit, cell, message, point", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(
        tmp_path, case, file, edit, cell, message, point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``Cancer_JP_S`` reads a blank rate as NaN, which its cap would keep and every flow
    carry; an infinite one, which the cap reads as certain death; a blank sex factor as
    0, which turns the male incidence off; a key that is not whole, gapped or repeated, as a
    ``KeyError`` only where a projection reaches it, or as a wrong row; and a lapse rate
    past 1 as a complex monthly rate a month later.  Here the cell the projection asks
    first refuses each, naming the file, the column and its lines (:data:`UNREADABLE`),
    and so does a projection of a point that reads the table.
    """
    folder = _sec_inputs(tmp_path, _committed(), edits={file: edit})
    model = mx.read_model(folder, name=_name("edited"))
    try:
        _refused(model.Data.cells[cell], message)
        _refused(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()


def test_a_read_below_a_table_is_refused_naming_its_point(tmp_path):
    """A read below the first age of the mortality table, or below the first band of the
    stay basis in use, is refused by the one cell that reads it, naming the point and the
    age, on an extract, so that the point is named by its label.

    ``Cancer_JP_S``'s lookups raise ``KeyError`` or ``IndexError``, naming no point.  Each
    table is cut to start above 20, so that the point issued at 20, twin 5, has no rate or
    no stay at its first attained age; every other point, issued older, reads on.  Above
    the tables every read takes the last row, as in ``Cancer_JP_S``: the terminal age's
    rate and the last band.  On the mortality table so cut, the engine cell
    ``mort_rate_at_age``, which no projection cell calls, is asked at 20.0 too and refused
    alike, as the compiled refusal test asks it (JPLIB-SEC-PLAN.md §4, *Decided at the
    review of M12*, its third item): the array is held from the table's first age, and a
    read below it, unguarded, would take the array's end, at the index -1.  The incidence
    table, which ``Cancer_JP_S`` reads at its nearer end below its first band, is read so:
    cut to start at 25, twin 5 reads that band at 20.

    And a read below the report's first row: the cash flow's residual, which reads the
    month's cells and no report, refuses a month before the valuation date on a point then
    in force, point 10, the anchor cell at 27, naming the point and the month, where
    ``Cancer_JP_S``'s read of its report's row raised ``KeyError``; on the twin of S's
    anchor cell, issued at the valuation date, that month is before issue, and the residual
    0.  Compiled, the ``t`` cache's ``IndexError`` comes first (:data:`COMPILED_ONLY`).
    """
    youngest, anchor = _extract_label(5), _extract_label(1)
    cuts = ((MORT, _dropped(lambda t: t["age"] < 21), {},
             "mort_table.csv has no rate at attained age 20.0"),
            (STAY, _written("age_from", 21, _stay("all_ages", 0)), {},
             "hosp_stay_table.csv has no all_ages row at attained age 20"),
            (STAY, _dropped(_stay("age_band", 0)), {"hosp_age_gradient": True},
             "hosp_stay_table.csv has no age_band row at attained age 20"))
    for n, (file, edit, refs, message) in enumerate(cuts):
        model = _read_extract(tmp_path / f"cut{n}", edits={file: edit})
        try:
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            _refused(_point(model, youngest).result_cf, f"point_id {youngest}: {message}")
            if file == MORT:
                _refused(lambda: _point(model, youngest).mort_rate_at_age(20.0),
                         f"point_id {youngest}: {message}")
            assert len(_point(model, anchor).result_cf()) == 924
        finally:
            _release_all(model)
            model.close()
    model = _read_extract(tmp_path / "inc",
                          edits={INC: _dropped(lambda t: t["band_start"] < 25)})
    try:
        assert model.Data.inc_band_first() == 25
        assert _point(model, youngest).inc_band_at_age(20) == 25
        assert len(_point(model, youngest).result_cf()) == 1164
    finally:
        _release_all(model)
        model.close()
    model = _read_extract(tmp_path / "shipped")
    try:
        in_force = _extract_label(10)
        _refused(lambda: _point(model, in_force).check_net_cf_resid(-1),
                 f"point_id {in_force}: result_cf has no row at month -1")
        assert _point(model, anchor).check_net_cf_resid(-1) == 0.0
    finally:
        _release_all(model)
        model.close()


# The committed rows the float-key test projects, as (row_kind, S point, source_mth): the
# point issued at 20, whose frame reads the first row of the mortality table and runs past
# the lapse table's last year; the F35 point, which reads the female table to 118; the
# oldest, which reads the last bands; the 定期 point; a point in force, its duration and
# its pipeline's lags read as floats; and the point issued 13 months on.
FLOAT_ROWS = (("twin", 5, 0), ("twin", 2, 0), ("twin", 6, 0), ("twin", 3, 0),
              ("derived", 1, 27), ("future", 7, -13))


def test_a_key_written_as_a_float_reads_as_cancer_jp_s_reads_it(sec_model, tmp_path):
    """A key written ``35.0`` is the key 35, in every table and in every extent.

    ``Cancer_JP_S``'s lookups match a float key to the int the projection asks, and read
    the issue age, the cycle, the waiting period and the treatment cap with ``int``, so a
    table written by a tool that writes every number with a decimal point reads the same.
    Each assumption table's keys, the model point table's whole columns and the pipeline's
    keys are written as floats, and the rows of :data:`FLOAT_ROWS`, which between them read
    every table at its first and last keys read, project what the committed tables
    project, exactly.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    edits = {MORT: as_float("age"), LAPSE: as_float("policy_year"),
             INC: as_float("band_start"), STAY: as_float("age_from")}
    model = _read_edited(tmp_path, as_float("duration_mth", "issue_age", "cycle_months",
                                            "wait_months", "treat_cap"),
                         pipeline_edit=as_float("point_id", "lag"), edits=edits)
    try:
        for point_id in [_label(_committed(), *row) for row in FLOAT_ROWS]:
            for report in REPORTS:
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
    finally:
        _release_all(model)
        model.close()


# The cells that read an assumption table, the order test's: the mortality, read between
# two ages under the offset, and the diagnosed survival; the lapse year; the incidence band
# and the sex factor at its midpoint; and the stay band, read under the gradient
# (:data:`TABLE_REFS`).
TABLE_CELLS = ("mort_rate", "mort_rate_canc_mth", "lapse_rate", "inc_rate_both",
               "inc_rate", "hosp_stay_days")
TABLE_REFS = {"mort_age_offset": 0.5, "hosp_age_gradient": True}


def test_every_table_reads_the_same_in_any_row_order(tmp_path):
    """Each table ``Data`` accepts in any row order reads the same with its rows reversed
    (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*).

    ``Data`` checks a table's keys as a set, so it accepts its rows in any order, and the
    model reads every row by its key: a table's first and last keys by ``min`` and
    ``max``, and the stay basis's band as the row with the highest ``age_from`` at or below
    the attained age, sorted as ``Cancer_JP_S`` sorts it.  So on a copy whose six
    assumption tables, model point table and pipeline are each reversed, and on one of the
    committed tables, both read under a mortality offset that reads between two ages and
    the stay gradient (:data:`TABLE_REFS`), each of :data:`TABLE_CELLS` takes the same value
    in every month of the twins of the male point issued at 20 and the female point issued
    at 35, which between them read every row their sexes and ages reach, and every lag of
    every point in force holds the same cohort.  A scan that kept the last row it met would
    read the stay of the band below.
    """
    def backwards(table):
        return table.iloc[::-1].reset_index(drop=True)

    edits = {name: backwards for name in (MORT, LAPSE, INC, SEXF, SURV, STAY)}
    shipped = _read_edited(tmp_path / "shipped", lambda table: table)
    turned = _read_edited(tmp_path / "turned", lambda table: table.iloc[::-1],
                          pipeline_edit=backwards, edits=edits)
    try:
        for model in (shipped, turned):
            for ref, value in TABLE_REFS.items():
                setattr(model.Projection, ref, value)
        assert list(turned.Data.model_point_table().index) == list(range(25, 0, -1))
        assert list(turned.Data.hosp_stay_rows()["age_from"]) == [75, 65, 35, 0, 0]
        found = []
        for row in (("twin", 5, 0), ("twin", 2, 0)):
            label = _label(_committed(), *row)
            mine, want = _point(turned, label), _point(shipped, label)
            for t in range(want.proj_len()):
                for cell in TABLE_CELLS:
                    a, b = mine.cells[cell](t), want.cells[cell](t)
                    if a != b:
                        found.append(f"point {label}, {cell}({t}): {a!r}, not {b!r}")
        table = _committed()
        for label in table.index[table["duration_mth"] > 0]:
            mine, want = _point(turned, label), _point(shipped, label)
            for lag in range(1, want.cycle_months()):
                a, b = mine.pols_locked_init(lag), want.pols_locked_init(lag)
                if a != b:
                    found.append(f"point {label}, lag {lag}: {a!r}, not {b!r}")
        assert not found, found[:10]
    finally:
        _release_all(turned)
        turned.close()
        _release_all(shipped)
        shipped.close()


# ---------------------------------------------------------------------------
# T6 -- regeneration


def test_the_committed_sec_inputs_are_what_s_generates(s_model):
    """``model_point_table_sec.csv`` and ``locked_pipeline_sec.csv`` are what Cancer_JP_S
    and its table generate today.

    Every row and column of both, the text cells and the nine opening-state columns
    included, the rows read under References of their own among them, and every locked
    cohort of every point in force: an edit to an S row the table copies or derives from,
    or to an S formula a row's state is read from, fails here until ``python
    tools/gen_sec_points.py Cancer_JP_SEC`` regenerates them, in the same commit.  Text and
    integers compare exactly, and a float by its value, to 1e-12, because the text the
    writer picks for a computed float depends on the platform's parser (§5).
    """
    assert set(SPEC.companions) == {PIPELINE}
    assert check_generated(SEC, s_model=s_model) == []


# ---------------------------------------------------------------------------
# The product's own facts


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On a twin of S's new business the two coincide, and its policies enter as new business
    at ``t = 0``.  The anchor cell valued at 27 is in policy year 3, at attained age 42 at
    ``t = 0``, has 897 months of cover left, and is on the books from ``t = 0`` with no new
    business, its count the three states' sum.  The point issued 13 months on has nothing
    in force and nothing to do before ``t = 13``, and a frame of 901 months.  The anchor
    cell valued in the first month of its terminal age, 116, loses every life in force at
    ``t = 0`` to the mortality cap, and nothing is carried into ``t = 1``, as S carries
    nothing into its ``pols_if(913)``.  A timing the model does not know is refused rather
    than answered with another count.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 923)] == [0, 1, 923]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len()) == (924, 924)
    old = _row(sec_model, "derived", 1, 27)
    assert (old.duration_mth(0), old.policy_year(0), old.age(0)) == (27, 3, 42)
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0)) == (897, 0, 0.0)
    assert old.is_active(896) and not old.is_active(897)
    assert old.pols_if(0) == old.pols_if_init() == old.policy_count()
    fut = _row(sec_model, "future", 7, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 901)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 1, 912)
    assert (last.proj_len(), last.age(0), last.mort_rate(0)) == (12, 116, 1.0)
    assert last.pols_if(0) > 0.0 and last.pols_death(0) == last.pols_if(0)
    assert last.pols_if_at(1, _code(last, "BEF_NB")) == 0.0 and last.pols_if(1) == 0.0
    _refused(lambda: old.pols_if_at(0, "BEF_NOTHING"), "invalid timing")


# The rows read under References of their own that the default run compares with S, by
# (S point, source_mth): the no-waiver point at 700, its 先進医療 ledger at the cap and
# flagged.  The other three, the anchor cell's room nearly used at 240, the no-waiver
# point's at 660 and the 定期 point repriced twice at 245, whose paths the K14 tests, T2
# and C2 hold too, are compared on the full grid.
UNDER_CORE = frozenset({(7, 700)})


@pytest.mark.parametrize("grid", GRIDS)
def test_the_committed_rows_continue_their_s_points(sec_model, s_model, grid):
    """Each committed row in force, or issued later, is its S point from its month on.

    T6 compares a float to 1e-12, which pins a small count only to that much of itself, so
    each committed row is compared with its S point frame by frame and cell by cell
    (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the twelve derived rows from their
    months, and the row issued 13 months on from S's issue month, at the shipped
    assumptions; and each of the four rows read under References of their own, its
    ``source_refs``, from its month with those References set in both models, as
    ``CI_UK_SEC``'s row under a review change of its own is compared (UKLIB-SEC-PLAN.md
    §6.2, *Record — M3*).  All to 1e-9 relative with no absolute floor but on the
    residuals, every cell but those expense inflation moves (:func:`_continues_s`), which
    the inflation test holds.  The default run compares every row but three of those read
    under References of their own (:data:`UNDER_CORE`), and ``JPLIB_SEC_FULL=1`` those
    three.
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
                _release_all(sec)
                sec.close()
                _release_all(s)
                s.close()
            continue
        found += [f"point {point_id}: {line}" for line in _continues_s(
            _point(s_model, s_point), _point(sec_model, point_id), month)]
    assert len(SPEC.derived_refs) == 4 and UNDER_CORE <= set(SPEC.derived_refs)
    assert under == (len(UNDER_CORE) if grid == "core" else 4 - len(UNDER_CORE))
    assert not found, found[:20]


def _moved_cohort(point_id, lag, to):
    """An edit of the pipeline that moves point ``point_id``'s cohort at ``lag`` to
    ``to``, beside the cohort there, leaving 0 at ``lag``: the same lives, triggered
    ``to - lag`` months earlier, so that they unlock that much sooner."""
    def edit(pipeline):
        at = {k: (pipeline["point_id"] == point_id) & (pipeline["lag"] == k)
              for k in (lag, to)}
        share = float(pipeline.loc[at[lag], "pols_locked_init"].iloc[0])
        moved = pipeline.copy()
        moved.loc[at[lag], "pols_locked_init"] = 0.0
        moved.loc[at[to], "pols_locked_init"] += share
        return moved
    return edit


# The point the lapse-ratio test opens: the anchor cell valued at 51, attained age 44, in
# the 40-44 band, its incidence 220.28 / 100,000 a year both sexes, times the male limb at
# the band's midpoint, 0.669559, 0.00147490 a year unloaded.
K14_ROW = (1, 51)


# The References the K14 tests read their history under, other than the shipped ones, so
# that a model rebuilding the history from the References it projects under fails
# (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*): the relapse rate and the incidence
# loading, at a reference lapse ratio of 0, move the three states and the cohorts, the
# in-situ share the allowance left, the treatment frequency the months paid, the 先進医療
# frequency its ledger, and the loading the lapsed share and the cohort's share.  Each row
# of HISTORY_ROWS, as (S point, month), is read from S under them by the generator and
# projected at the shipped References, where every check closes.  None moves the
# diagnosed lives' survival, so each cohort read unlocks as S's does.
HISTORY_REFS = {"rel_rate": 0.3, "insitu_share": 0.5, "treat_prob": 0.11, "adv_freq": 12.0,
                "sel_lapse_lambda": 0.3, "sel_lapse_ref": 0.0}
HISTORY_ROWS = ((1, 27), (4, 276), (1, 51))


@pytest.fixture(scope="class")
def history(tmp_path_factory):
    """S under :data:`HISTORY_REFS`, and SEC at the shipped References on the rows the
    generator reads from it at :data:`HISTORY_ROWS`: ``(s, sec)``.

    Scoped to :class:`TestHistory`, which holds every test that reads it, so that its two
    models are closed as the class ends, their points released first
    (:func:`_release_all`).
    """
    s = mx.read_model(model_path(TWIN), name=_name("history_s"))
    try:
        for ref, value in HISTORY_REFS.items():
            setattr(s.Projection, ref, value)
        spec = dataclasses.replace(SPEC, derived=HISTORY_ROWS, future=(),
                                   derived_refs={})
        rows, companions = build_sec_table(spec, s)
        sec = mx.read_model(_sec_inputs(tmp_path_factory.mktemp("history"), rows,
                                        companions[PIPELINE]), name=_name("history"))
        try:
            yield s, sec
        finally:
            _release_all(sec)
            sec.close()
    finally:
        _release_all(s)
        s.close()


class TestHistory:
    """The opening columns a point carries, read and not recomputed (UKLIB-SEC-PLAN.md K14;
    JPLIB-SEC-PLAN.md §6.7).

    Each test reads its row from S under :data:`HISTORY_REFS`, projects it at the shipped
    References and asserts each balance by value, where a model rebuilding the history from
    the shipped References would hold S's balance under them; and each writes a balance S
    would not reach, and reads it back through the projection, worked by hand.
    """

    def test_the_shares_and_the_pipeline_are_read_from_the_model_point(
            self, history, sec_model, tmp_path):
        """The three states and the locked cohorts are history, read and not recomputed,
        and each cohort unlocks in the month its cycle ends (UKLIB-SEC-PLAN.md K14;
        JPLIB-SEC-PLAN.md §6.7).

        The anchor cell valued at 27, ``C + W``, read from S under :data:`HISTORY_REFS`,
        opens with S's never-diagnosed share and its open share there, 0.997024 and
        0.000121, and 23 locked cohorts, lags 1 to 23, whose shares sum to S's locked
        share, 0.002855, where the shipped References give 0.997110, 0.000120 and
        0.002770: the cohort at lag ``k`` was triggered ``k`` months before the valuation
        date and unlocks at ``t = 24 - k``, carried there on the diagnosed survival, which
        is S's ``unlock(51 - k)``; the cohort 24 months back unlocked at the valuation
        instant, and is in the open share.  Moved in the committed pipeline, the cohort at
        lag 5 written at lag 10 beside the cohort there, as though triggered five months
        earlier, unlocks with it at ``t = 14``, and nothing unlocks at ``t = 19``; the
        open share at ``t = 15`` holds it, less the month's repeat diagnoses among it,
        which lock it again, and the locked share at ``t = 0`` is the same lives.
        """
        s, sec = history
        p, sp = _row(sec, "derived", 1, 27), _point(s, 1)
        assert (p.pols_healthy_init(), p.pols_open_init(), p.pols_locked_frac(0)) == (
            pytest.approx((0.9970240455517257, 0.00012072322090922168,
                           0.002855231227365031), rel=1e-12))
        assert p.pols_healthy_frac(0) == p.pols_healthy_init() == pytest.approx(
            sp.pols_healthy(27) / sp.pols_if(27), rel=1e-12)
        assert p.pols_open_frac(0) == p.pols_open_init() == pytest.approx(
            sp.pols_open(27) / sp.pols_if(27), rel=1e-12)
        cohorts = [p.pols_locked_init(k) for k in range(1, 24)]
        assert p.pols_locked_frac(0) == pytest.approx(sum(cohorts), rel=1e-15)
        assert p.pols_locked_frac(0) == pytest.approx(sp.pols_locked(27) / sp.pols_if(27),
                                                      rel=1e-12)
        assert p.unlock_frac(0) == 0.0 and all(c > 0.0 for c in cohorts)
        for k in range(1, 24):
            carried = math.prod(p.surv_canc(v) for v in range(24 - k))
            assert p.unlock_frac(24 - k) == pytest.approx(cohorts[k - 1] * carried,
                                                          rel=1e-15), k
            assert p.unlock(24 - k) == pytest.approx(sp.unlock(51 - k), rel=1e-12), k
        assert all(p.cells[check]() is True for check, _ in CHECKS)
        row = _label(_committed(), "derived", 1, 27)
        c = _point(sec_model, row)
        shipped = [c.pols_locked_init(k) for k in range(1, 24)]
        model = _read_edited(tmp_path, lambda t: t, pipeline_edit=_moved_cohort(row, 5, 10))
        try:
            q = _point(model, row)
            assert (q.pols_locked_init(5), q.pols_locked_init(10)) == pytest.approx(
                (0.0, shipped[4] + shipped[9]), rel=1e-15)
            assert q.pols_locked_frac(0) == pytest.approx(c.pols_locked_frac(0), rel=1e-12)
            assert q.unlock_frac(19) == 0.0
            carried = math.prod(q.surv_canc(v) for v in range(14))
            assert q.unlock_frac(14) == pytest.approx((shipped[4] + shipped[9]) * carried,
                                                      rel=1e-15)
            stays = 1.0 - q.relapse_rate_mth(14) * q.cover(14)
            assert q.pols_open_frac(15) - c.pols_open_frac(15) == pytest.approx(
                shipped[4] * carried * stays * q.surv_canc(14), rel=1e-12)
            assert q.check_cycle_ledger() and q.check_pols_roll_fwd()
        finally:
            _release_all(model)
            model.close()

    def test_the_in_situ_allowance_is_read_from_the_model_point(self, history, sec_model,
                                                                tmp_path):
        """The 上皮内 allowance left is history, read and not recomputed (UKLIB-SEC-PLAN.md
        K14; JPLIB-SEC-PLAN.md §6.7).

        The anchor cell valued at 27, read from S under :data:`HISTORY_REFS`, the in-situ
        share 0.5, opens with S's allowance there, 0.998482 of a never-diagnosed policy,
        where the shipped share gives 0.999640, and the share used, its complement.  The
        committed row written 0.5, as though half the allowance had been paid, the in-situ
        claim at ``t = 0`` is the committed row's scaled by 0.5 over 0.999640, the
        allowance a month on is ``0.5 (1 - u(0))``, ``u`` the month's in-situ rate, and
        the ledger's check closes.
        """
        s, sec = history
        h = _row(sec, "derived", 1, 27)
        assert h.insitu_avail(0) == h.insitu_avail_init() == pytest.approx(
            0.9984822172119774, rel=1e-12)
        assert h.insitu_avail_init() == pytest.approx(_point(s, 1).insitu_avail(27),
                                                      rel=1e-12)
        assert h.insitu_used(0) == 1.0 - h.insitu_avail_init() and h.check_insitu_ledger()
        row = _label(_committed(), "derived", 1, 27)
        p = _point(sec_model, row)
        assert p.insitu_avail_init() == pytest.approx(0.999640, abs=1e-6)
        model = _read_edited(tmp_path, _set("insitu_avail_init", [row], 0.5))
        try:
            q = _point(model, row)
            insitu = _code(q, "INSITU")
            assert (q.insitu_avail(0), q.insitu_used(0)) == (0.5, 0.5)
            assert q.claims(0, insitu) == pytest.approx(
                p.claims(0, insitu) * 0.5 / p.insitu_avail_init(), rel=1e-14)
            assert q.insitu_avail(1) == pytest.approx(
                0.5 * (1.0 - q.insitu_rate_mth(0) * q.cover(0)), rel=1e-15)
            assert q.check_insitu_ledger()
        finally:
            _release_all(model)
            model.close()

    def test_the_treatment_ledger_binds_its_room_from_the_valuation_date(
            self, history, sec_model, tmp_path):
        """The treatment months paid are history, and the cap binds on them from ``t = 0``
        (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.7).

        The F60 point on the 12-month treatment cap, valued at 276 and read from S under
        :data:`HISTORY_REFS`, ``treat_prob`` 0.11, opens with S's ledger there,
        11.945836 months of its 12, where the shipped 0.10 gives 11.947077: projected at
        the shipped References, the month's draw at ``t = 0`` is the room, 0.054164, not
        the 0.10 a month ``treat_prob`` gives, and the treatment claim is the room's.  The
        committed row written 6, the draw is ``treat_prob``; written 12, the cap, it is 0
        at ``t = 0``, and a month on the ledger is 12 diluted by the month's first
        diagnoses, who enter with none paid.
        """
        s, sec = history
        h = _row(sec, "derived", 4, 276)
        assert (h.treat_cap(), h.treat_prob) == (12, 0.10)
        assert h.treat_months(0) == h.treat_months_init() == pytest.approx(
            11.945836014520927, rel=1e-12)
        assert h.treat_months_init() == pytest.approx(_point(s, 4).treat_months(276),
                                                      rel=1e-12)
        assert h.paid_months(0) == 12 - h.treat_months_init()
        assert h.claims(0, _code(h, "TREAT")) == pytest.approx(
            h.treat_benefit() * h.paid_months(0) * h.pols_cancer(0), rel=1e-15)
        assert h.check_treat_cap()
        row = _label(_committed(), "derived", 4, 276)
        assert _point(sec_model, row).treat_months_init() == pytest.approx(11.947077,
                                                                          abs=1e-6)
        for written, draw in ((6.0, 0.10), (12.0, 0.0)):
            model = _read_edited(tmp_path / f"treat{written}",
                                 _set("treat_months_init", [row], written))
            try:
                q = _point(model, row)
                assert q.paid_months(0) == draw, written
                held = q.pols_locked_frac(0) + q.pols_open_frac(0)
                assert q.treat_months(1) == pytest.approx(
                    (written + draw) * held / (held + q.diag_first_frac(0)), rel=1e-15)
                assert q.check_treat_cap()
            finally:
                _release_all(model)
                model.close()

    def test_the_advanced_medicine_ledger_and_its_flag_are_read_from_the_model_point(
            self, history, sec_model, tmp_path):
        """The 先進医療 reimbursements paid are history, and an exhausted rider stays closed
        (UKLIB-SEC-PLAN.md K14 and §6.2, *Record — M3*; JPLIB-SEC-PLAN.md §6.7).

        ``Cancer_JP_S`` rebuilds the ledger from today's frequency and severity.  The
        anchor cell valued at 27, read from S under :data:`HISTORY_REFS`, ``adv_freq`` 12,
        opens with S's ledger there, ¥6,824,371.07, where the shipped 0.012 gives a few
        thousand yen: projected at the shipped References, the reimbursement at ``t = 0``
        is the ¥600,000 severity, the room left being more, and the ledger grows by the
        shipped frequency times it, diluted by the month's first diagnoses.  The committed
        row is projected with ¥19,900,000 paid, ¥100,000 of room: the reimbursement at
        ``t = 0`` is the room, ¥100,000, not the severity, the claim ``0.012 / 12 x
        (100,000 + min(0.1 x 100,000, 500,000))`` a diagnosed policy.  And the rider
        terminates at the cap [S1]: a point that reached it before the valuation date, its
        ledger ¥20,000,000 and its flag set, is projected under a cap raised to
        ¥25,000,000 at the valuation date, and its room at ``t = 0`` is 0, its cap the one
        it closed at; with the flag clear, ``Cancer_JP_S``'s ``max(cap - V, 0)`` would
        reopen it, paying the full ¥600,000 severity again.
        """
        s, sec = history
        h = _row(sec, "derived", 1, 27)
        assert h.adv_paid(0) == h.adv_paid_init() == pytest.approx(6824371.071004922,
                                                                   rel=1e-12)
        assert h.adv_paid_init() == pytest.approx(_point(s, 1).adv_paid(27), rel=1e-12)
        assert (h.adv_freq_mth(), h.adv_pay(0)) == (0.001, 600000.0)
        held = h.pols_locked_frac(0) + h.pols_open_frac(0)
        assert h.adv_paid(1) == pytest.approx(
            (h.adv_paid_init() + 0.001 * 600000.0) * held / (held + h.diag_first_frac(0)),
            rel=1e-15)
        assert h.check_adv_cap()
        row = _label(_committed(), "derived", 1, 27)
        advanced = _code(_point(sec_model, row), "ADVANCED")
        model = _read_edited(tmp_path / "room", _set("adv_paid_init", [row], 19900000.0))
        try:
            q = _point(model, row)
            assert q.adv_pay(0) == 100000.0
            assert q.claims(0, advanced) == pytest.approx(
                q.adv_freq_mth() * 110000.0 * q.pols_cancer(0), rel=1e-15)
            held = q.pols_locked_frac(0) + q.pols_open_frac(0)
            assert q.adv_paid(1) == pytest.approx(
                (19900000.0 + q.adv_freq_mth() * 100000.0) * held
                / (held + q.diag_first_frac(0)), rel=1e-15)
            assert q.check_adv_cap()
        finally:
            _release_all(model)
            model.close()
        for flag, cap, paid in ((True, 20000000.0, 0.0), (False, 25000000.0, 600000.0)):
            model = _read_edited(tmp_path / f"flag{flag}", _then(
                _set("adv_paid_init", [row], 20000000.0),
                _set("adv_capped_init", [row], int(flag))))
            try:
                model.Projection.adv_cap = 25000000.0
                q = _point(model, row)
                assert q.adv_capped_init() is flag
                assert (q.adv_cap_eff(), q.adv_pay(0)) == (cap, paid), flag
                assert q.check_adv_cap()
            finally:
                _release_all(model)
                model.close()
        assert _point(sec_model, row).adv_pay(0) == 600000.0

    def test_the_lapse_ratio_and_the_cohort_s_share_are_read_from_the_model_point(
            self, history, sec_model, s_model, tmp_path):
        """The issued cohort's lapsed share and its never-diagnosed share in force are
        history, read and not recomputed (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.7).

        ``Cancer_JP_S`` divides each month's lapses by its count at issue, which a point
        counted from its valuation date would read as its count then, the cohort as though
        whole, and load nothing: the selective-lapse loading on incidence reads the lapses
        of the *original* block.  So the anchor cell valued at 51, read from S under
        :data:`HISTORY_REFS`, the loading 0.3 from a reference lapse ratio of 0, opens with
        S's lapsed share there, 0.256706, and the cohort's never-diagnosed share in force,
        0.734096, where the shipped References give 0.256726 and 0.734299; projected at
        the shipped loading of 0, its incidence at ``t = 0`` is unloaded, and its lapsed
        share a month on adds the cohort's share of the month's lapses.  With the loading
        switched on at 0.3 in both models, the point restated at 51 from S under it by the
        generator opens with S's lapsed share there, and the lapsed share, the loading and
        the incidence it loads are S's from month 51, month by month, the incidence at
        ``t = 0`` loaded by ``1 + 0.3 x (0.256726 - 0.2) = 1.017018``.  The figures worked
        by hand on the committed row:

        * written 0.5, as though half the cohort had lapsed, the cohort's share written 0.5
          beside it so that the two sum to no more than 1, as ``Data`` holds them, the
          loading at ``t = 0`` is ``1 + 0.3 x (0.5 - 0.2) = 1.09``, and the incidence
          ``0.00147490 x 1.09``; written 0.1, below the reference, it is 1;
        * the share written 1.0 and the lapsed share 0, as though the cohort were whole, as
          a point counted from its valuation date would be read, the lapsed share grows
          from 0 by the month's whole lapses of the never diagnosed, ``1.0 x (1 - i(0)) (1
          - q(0)) w(0)``, where the committed row adds ``0.734299 x (1 - i(0)) (1 - q(0))
          w(0)``.
        """
        s, sec = history
        h, sp = _row(sec, "derived", *K14_ROW), _point(s, 1)
        assert (h.lapse_cum_init(), h.cohort_frac_init()) == pytest.approx(
            (0.25670566629197855, 0.7340962566616281), rel=1e-12)
        assert h.lapse_cum_init() == pytest.approx(sp.lapse_cum(51), rel=1e-15)
        assert h.cohort_frac_init() == pytest.approx(
            sp.pols_healthy(51) / sp.pols_if_init(), rel=1e-12)
        assert (h.sel_lapse_factor(0), h.inc_rate(0)) == (1.0, 0.0014749039358285714)
        step = ((1.0 - h.inc_rate_mth(0) * h.cover(0)) * (1.0 - h.mort_rate_mth(0))
                * h.lapse_rate_mth(0))
        assert h.lapse_cum(1) == pytest.approx(h.lapse_cum_init()
                                               + h.cohort_frac_init() * step, rel=1e-15)
        row = _label(_committed(), "derived", *K14_ROW)
        p, s1 = _point(sec_model, row), _point(s_model, 1)
        assert p.lapse_cum_init() == pytest.approx(s1.lapse_cum(51), rel=1e-15)
        assert p.lapse_cum_init() == pytest.approx(0.256726, abs=1e-6)
        assert p.cohort_frac_init() == pytest.approx(
            s1.pols_healthy(51) / s1.pols_if_init(), rel=1e-12)
        assert p.cohort_frac(10) == pytest.approx(s1.pols_healthy(61) / s1.pols_if_init(),
                                                  rel=1e-12)
        s_on = mx.read_model(model_path(TWIN), name=_name("loaded_s"))
        try:
            s_on.Projection.sel_lapse_lambda = 0.3
            spec = dataclasses.replace(SPEC, derived=(K14_ROW,), future=(), derived_refs={})
            rows, companions = build_sec_table(spec, s_on)
            on = mx.read_model(_sec_inputs(tmp_path / "loaded", rows, companions[PIPELINE]),
                               name=_name("loaded"))
            try:
                on.Projection.sel_lapse_lambda = 0.3
                mine, theirs = _row(on, "derived", *K14_ROW), _point(s_on, 1)
                assert mine.lapse_cum_init() == pytest.approx(theirs.lapse_cum(51),
                                                              rel=1e-15)
                for t in range(mine.proj_len()):
                    for cell in ("lapse_cum", "sel_lapse_factor", "inc_rate"):
                        assert mine.cells[cell](t) == pytest.approx(
                            theirs.cells[cell](51 + t), rel=1e-12), (cell, t)
                assert mine.sel_lapse_factor(0) == pytest.approx(
                    1.0 + 0.3 * (mine.lapse_cum_init() - 0.2), rel=1e-15)
                assert mine.sel_lapse_factor(0) == pytest.approx(1.017018, abs=1e-6)
            finally:
                _release_all(on)
                on.close()
        finally:
            _release_all(s_on)
            s_on.close()
        assert p.inc_rate(0) == pytest.approx(0.0014749039358285714, rel=1e-15)
        for written, factor in ((0.5, 1.09), (0.1, 1.0)):
            share = min(p.cohort_frac_init(), 1.0 - written)
            model = _read_edited(tmp_path / f"lapse{written}", _then(
                _set("lapse_cum_init", [row], written),
                _set("cohort_frac_init", [row], share)))
            try:
                model.Projection.sel_lapse_lambda = 0.3
                q = _point(model, row)
                assert q.sel_lapse_factor(0) == pytest.approx(factor, rel=1e-15), written
                assert q.inc_rate(0) == pytest.approx(0.0014749039358285714 * factor,
                                                      rel=1e-15)
            finally:
                _release_all(model)
                model.close()
        model = _read_edited(tmp_path / "whole", _then(
            _set("cohort_frac_init", [row], 1.0), _set("lapse_cum_init", [row], 0.0)))
        try:
            q = _point(model, row)
            step = ((1.0 - q.inc_rate_mth(0) * q.cover(0)) * (1.0 - q.mort_rate_mth(0))
                    * q.lapse_rate_mth(0))
            assert q.lapse_cum(1) == pytest.approx(1.0 * step, rel=1e-15)
            assert p.lapse_cum(1) == pytest.approx(p.lapse_cum_init()
                                                   + p.cohort_frac_init() * step, rel=1e-15)
            assert p.cohort_frac_init() == pytest.approx(0.734299, abs=1e-6)
        finally:
            _release_all(model)
            model.close()


def test_the_teiki_repricing_is_read_from_the_model_point(sec_model, s_model, tmp_path):
    """The 定期 premium factor in force is history, read and not recomputed, and each
    renewal reprices it on the policy clock (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md
    §6.7).

    ``premium_factor_init`` is the factor in force before the valuation month, so a renewal
    falling at ``t = 0`` reprices it there.  The 定期 point valued at 120, its first
    renewal, opens at 1, and at the shipped ``renew_reprice_rate`` of 0 its factor is 1 in
    every month.  At 0.05, set in both models, its factor is S's from month 120, 1.05 at
    ``t = 0`` and 1.05² from ``t = 120``.  Written 1.2, as though repriced before, the
    factor at ``t = 0`` is ``1.2 x 1.05`` and the premium with it.  The point valued at 245
    under 0.05, two renewals behind it, opens at ``1.05² = 1.1025`` and keeps it, at the
    shipped rate of 0 too, where the References would give 1; under 0.05 its next renewal,
    at ``t = 115``, takes it to ``1.1025 x 1.05``.
    """
    row = _label(_committed(), "derived", 3, 120)
    p = _point(sec_model, row)
    assert p.premium_factor_init() == 1.0
    assert all(p.premium_factor(t) == 1.0 for t in range(p.proj_len()))
    sec = mx.read_model(model_path(SEC), name=_name("repriced"))
    s = mx.read_model(model_path(TWIN), name=_name("repriced_s"))
    try:
        for model in (sec, s):
            model.Projection.renew_reprice_rate = 0.05
        mine, theirs = _point(sec, row), _point(s, 3)
        for t in (0, 1, 119, 120, 240, mine.proj_len() - 1):
            assert mine.premium_factor(t) == pytest.approx(theirs.premium_factor(120 + t),
                                                           rel=1e-15), t
        assert (mine.premium_factor(0), mine.premium_factor(120)) == pytest.approx(
            (1.05, 1.05 ** 2), rel=1e-15)
        later = _under(_committed(), 3, 245)
        two = _point(sec, later)
        assert two.premium_factor_init() == pytest.approx(1.05 ** 2, rel=1e-15)
        assert (two.premium_factor(0), two.premium_factor(114),
                two.premium_factor(115)) == pytest.approx(
            (1.1025, 1.1025, 1.1025 * 1.05), rel=1e-15)
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()
    shipped = _point(sec_model, _under(_committed(), 3, 245))
    assert shipped.premium_factor(0) == shipped.premium_factor(115) == pytest.approx(
        1.1025, rel=1e-15)
    model = _read_edited(tmp_path, _set("premium_factor_init", [row], 1.2))
    try:
        model.Projection.renew_reprice_rate = 0.05
        q = _point(model, row)
        assert q.premium_factor(0) == pytest.approx(1.2 * 1.05, rel=1e-15)
        assert q.premiums(0) == pytest.approx(
            q.premium_mth_pp() * 1.2 * 1.05 * q.pols_payer(0), rel=1e-15)
    finally:
        _release_all(model)
        model.close()


def test_expense_inflation_runs_on_the_valuation_clock(sec_model, s_model):
    """Maintenance is in valuation-date yen, for every point alike (D7).

    At the shipped 1%, the factor at ``t`` is ``1.01^(t // 12)`` on every point, whatever
    its duration, stepping on the valuation date's anniversaries.  So the anchor cell
    valued at 51 pays S's month-``51 + t`` maintenance deflated by the inflation S had
    applied by then, ``1.01^((51 + t) // 12 - t // 12)``, and the point issued 13 months on
    pays S's maintenance a year of inflation earlier than S's issue month would.
    Acquisition is not inflated on either.  This is the only test that sees inflation run
    on the policy clock: the splice sets the rate to 0, and on a point issued at ``t = 0``
    the clocks agree.
    """
    assert sec_model.Projection.inflation_rate == INFLATION
    p, s = _row(sec_model, "derived", 1, 51), _point(s_model, 1)
    fut = _row(sec_model, "future", 7, -13)
    for t in (0, 11, 12, 30):
        assert p.inflation_factor(t) == fut.inflation_factor(t) == pytest.approx(
            (1 + INFLATION) ** (t // 12), rel=1e-15)
    for t in range(p.proj_len()):
        assert p.maint_expenses(t) == pytest.approx(
            s.maint_expenses(51 + t) * (1 + INFLATION) ** (t // 12 - (51 + t) // 12),
            rel=1e-12), t
    s7 = _point(s_model, 7)
    for t in range(13, fut.proj_len()):
        assert fut.maint_expenses(t) == pytest.approx(
            s7.maint_expenses(t - 13) * (1 + INFLATION) ** (t // 12 - (t - 13) // 12),
            rel=1e-12), t
    assert fut.expenses(13) - fut.maint_expenses(13) == fut.expense_acq


def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model):
    """¥20,000 and 1.5 times the annualized premium per policy issued, in the issue month.

    On every committed point, what ``expenses(t)`` holds beyond its maintenance part is
    ``20,000 * policy_count()`` in the issue month, ``t = -duration_mth``, and 0 in every
    other month, to 1e-9, and the commission beyond its renewal part is ``1.5 x 12 P x
    policy_count()`` there and 0 elsewhere: the twins of S's new business bear both at
    ``t = 0``, the point issued 13 months on at ``t = 13``, and the points already in force
    never, though on the valuation clock their row 0 is ``t = 0``.  ``Cancer_JP_S`` charges
    both at ``t = 0`` on the count in force there, which on a point issued at the valuation
    date is the issued count, so the twins agree with S at any count.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        ts = range(p.proj_len())
        issue = -table.at[point_id, "duration_mth"]
        acq = [p.expenses(t) - p.maint_expenses(t) for t in ts]
        assert acq == pytest.approx([p.expense_acq * p.policy_count() if t == issue
                                     else 0.0 for t in ts], abs=1e-9), point_id
        renew = [p.comm_renewal_rate * p.premiums(t)
                 if p.duration_mth(t) >= p.comm_renewal_start else 0.0 for t in ts]
        init = [p.commissions(t) - renew[t] for t in ts]
        want = p.comm_init_rate * 12.0 * p.premium_mth_pp() * p.policy_count()
        assert init == pytest.approx([want if t == issue else 0.0 for t in ts],
                                     abs=1e-9), point_id
        assert (issue in ts) == (sum(acq) > 0.0), point_id


def test_renewal_commission_runs_on_the_policy_clock(sec_model):
    """Renewal commission starts at policy month 12, wherever the frame opens.

    ``Cancer_JP_S`` tests ``t >= comm_renewal_start``, which is the policy's twelfth month
    only on a point issued at ``t = 0``.  On the anchor cell valued at 27, renewal
    commission is paid from ``t = 0``; on the point issued 13 months on, from ``t = 25``,
    its first anniversary, and not at ``t = 14 .. 24``, though they are past the valuation
    date's twelfth month.
    """
    old, fut = _row(sec_model, "derived", 1, 27), _row(sec_model, "future", 7, -13)
    assert old.comm_renewal_start == 12
    assert old.commissions(0) == pytest.approx(0.03 * old.premiums(0), rel=1e-12)
    assert fut.commissions(13) == pytest.approx(
        fut.comm_init_rate * 12.0 * fut.premium_mth_pp() * fut.policy_count(), rel=1e-15)
    assert all(fut.commissions(t) == 0.0 for t in range(14, 25))
    assert fut.premiums(25) > 0.0
    assert fut.commissions(25) == pytest.approx(0.03 * fut.premiums(25), rel=1e-12)


def test_the_premium_end_runs_on_the_policy_clock(sec_model):
    """The 65歳払済 premium end falls at the 契約応当日 at age 65, wherever the frame opens.

    ``Cancer_JP_S`` stops premiums where ``age(t) >= 65`` on its own policy months.  The
    65歳払済 point issued at 20 and valued at 540, and the 退院 rider's point issued at 55
    and valued at 120, each in the month of its anniversary at age 65, pay no premium and
    no renewal commission in any month of their frames, and are still serviced; the
    65歳払済 twin issued at 20 pays its last premium at ``t = 539``.
    """
    for s_point, month in ((5, 540), (8, 120)):
        end = _row(sec_model, "derived", s_point, month)
        assert end.age(0) == 65 and end.prem_payable(0) == 0.0
        assert all(end.premiums(t) == 0.0 for t in range(end.proj_len()))
        assert all(end.commissions(t) == 0.0 for t in range(end.proj_len()))
        assert end.maint_expenses(0) > 0.0
    twin = _row(sec_model, "twin", 5, 0)
    assert (twin.age(539), twin.age(540)) == (64, 65)
    assert twin.premiums(539) > 0.0 and twin.premiums(540) == 0.0


def test_the_validity_adjustment_is_made_on_new_business_alone(sec_model, s_model):
    """``void_prob`` is the issue month's, made once, as the policy is issued (§6.7).

    With ``void_adjust`` on, in both models, a twin removes the share of its issued
    policies that a diagnosis in the waiting period would void, ``1 - (1 - i)^W``, ``i``
    the monthly incidence at issue, as ``Cancer_JP_S`` removes it at its ``t = 0``; the
    point issued 13 months on removes it at ``t = 13``, at its own incidence then; and a
    point in force, whose waiting period is history and whose never-diagnosed share is read
    as measured, removes nothing.  ``pols_if_at(t, "BEF_NB")`` takes the void out of the
    month's new business.
    """
    sec = mx.read_model(model_path(SEC), name=_name("void"))
    s = mx.read_model(model_path(TWIN), name=_name("void_s"))
    try:
        for model in (sec, s):
            model.Projection.void_adjust = True
        twin, theirs = _row(sec, "twin", 1, 0), _point(s, 1)
        assert twin.void_prob() == pytest.approx(
            1.0 - (1.0 - twin.inc_rate_mth(0)) ** 3, rel=1e-15)
        assert twin.void_prob() == pytest.approx(theirs.void_prob(), rel=1e-15)
        assert twin.void_prob() > 0.0
        assert twin.pols_healthy_frac(0) == pytest.approx(1.0 - twin.void_prob(), rel=1e-15)
        fut = _row(sec, "future", 7, -13)
        assert fut.void_prob() == pytest.approx(
            1.0 - (1.0 - fut.inc_rate_mth(13)) ** 3, rel=1e-15)
        assert fut.pols_if(13) == pytest.approx(1.0 - fut.void_prob(), rel=1e-15)
        assert fut.pols_if_at(13, _code(fut, "BEF_NB")) == pytest.approx(0.0, abs=1e-15)
        old = _row(sec, "derived", 1, 27)
        assert old.void_prob() == 0.0
        assert old.pols_healthy_frac(0) == old.pols_healthy_init()
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()
    assert _row(sec_model, "twin", 1, 0).void_prob() == 0.0


# ---------------------------------------------------------------------------
# The claims' total in S's order
#
# A compensated sum's order shows where a term lies below the rounding error the others'
# sum leaves, by less than that error's last bit, as in (1, 2**-53, 2**-106, 2**-106)
# (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool* and *Decided
# at the review of M5*).  A left-to-right total parts from Python's sum on every committed
# point, but no committed point shows the order of the compensated sum itself: the kinds
# reversed, or any one moved last, sum to the same bits in every month of all 25 (M11's
# rework).  A row of the test's own making does: the anchor cell valued at 27 read alone
# under ORDER_REFS, as (the References), which leave four kinds in month 0: the stay,
# surgery and 先進医療 kinds at 0, the in-situ share at 2 bringing the 上皮内 claim to the
# diagnosis claim's binade, their sum a tie rounded down to even, and the treatment and
# outpatient frequencies taking those two claims each to between a quarter and a half of
# the last bit of that tie's error.
ORDER_REFS = {"hosp_rate": 0.0, "surg_per_insitu": 0.0, "adv_freq": 0.0,
              "insitu_share": 2.0, "treat_prob": 5e-33, "outp_days": 6e-31}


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


def test_the_claims_total_is_s_sum_in_s_order_where_the_order_shows(tmp_path):
    """``claims(t, ALL)`` is ``sum`` over the nine kinds in ``Cancer_JP_S``'s order, to the
    last bit, on a row where the order shows (JPLIB-SEC-PLAN.md §4).

    S totals its kinds with Python's ``sum``, which compensates from Python 3.12,
    Neumaier's way, and adds left to right on 3.11; this model's total, ``ALL``, is that
    compensated loop written out, over the same kinds in the same order (§6.7, *C*).  No
    committed point shows the compensated sum's order, but a row of the test's own does
    (:data:`ORDER_REFS`): the anchor cell valued at 27, read alone, projects 897 months and
    every check is True.  In month 0 its diagnosis and 上皮内 claims share a binade and sum
    to a tie rounded down, and its treatment and outpatient claims each lie between a
    quarter and a half of the last bit of the tie's error, every other kind 0: so a
    compensated sum, on any Python (:func:`_neumaier`), with the kinds reversed, or with
    the diagnosis kind moved last, parts from one in S's order, each rounding the tie up.
    In every month of the frame the total must be :func:`_neumaier` of the kinds in S's
    order, ``sum``'s from Python 3.12 written out in Python, by ``float.hex``, on any
    Python: so a total in another order fails in month 0, and a left-to-right total in
    some month.  Then, where ``sum()`` adds left to right, on Python 3.11
    (:data:`SUM_COMPENSATES`), the bits against ``sum`` itself skip, naming Python 3.11
    (:data:`SUM_311`), the rest held; elsewhere the total must be ``sum`` of the kinds in
    S's order, by ``float.hex``.
    """
    model = mx.read_model(_sec_inputs(tmp_path, _committed().loc[[10]]),
                          name=_name("order"))
    try:
        for ref, value in ORDER_REFS.items():
            setattr(model.Projection, ref, value)
        p = _point(model, 10)
        assert p.proj_len() == 897 and all(p.cells[check]() is True for check, _ in CHECKS)
        kinds = [_code(p, kind) for kind in KINDS if kind != "ALL"]
        total = _code(p, "ALL")
        terms = [p.claims(0, kind) for kind in kinds]
        diag, insitu, treat, outpatient = terms[0], terms[1], terms[4], terms[5]
        assert [terms[k] for k in (2, 3, 6, 7, 8)] == [0.0] * 5, terms
        tie = diag + insitu
        assert 64.0 <= insitu < diag < 128.0 and (diag - tie) + insitu == math.ulp(tie) / 2
        last = math.ulp(math.ulp(tie) / 2)
        assert all(last / 4 < x <= last / 2 for x in (treat, outpatient)), terms
        s_order = float(_neumaier(terms)).hex()
        assert float(_neumaier(terms[::-1])).hex() != s_order, terms
        assert float(_neumaier(terms[1:] + terms[:1])).hex() != s_order, terms
        months = [[p.claims(t, kind) for kind in kinds] for t in range(p.proj_len())]
        apart = 0
        for t, values in enumerate(months):
            assert p.claims(t, total).hex() == float(_neumaier(values)).hex(), (t, values)
            apart += _plain(values) != p.claims(t, total)
        assert apart, "a left-to-right total is the compensated one in every month"
        _hold_the_sums_bits()
        for t, values in enumerate(months):
            assert p.claims(t, total).hex() == float(sum(values)).hex(), (t, values)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The cap on mortality
#
# mort_rate caps the annual rate at 1 with its bound second, as Cancer_JP_S does.  The
# shipped table's rate is 1 at each sex's terminal age, and mort_be_factor of 1.25 takes
# the product there to 1.25: so the cap binds on every point as shipped, in the first month
# of its terminal age, 12 (omega - x), month 912 on the anchor cell, and every policy then
# in force dies in that month.  No variant table is needed.
CAP_MTH = 912


def test_the_mortality_cap_binds_at_the_terminal_age_in_both_models(sec_model, s_model,
                                                                    tmp_path):
    """Where the annual mortality product passes 1, both models' rate is 1.

    On the anchor cell, ``Cancer_JP_S``'s product of the factor and the table rate is 1.25
    from month :data:`CAP_MTH`, the first of its terminal age, 116, to the end of its
    frame, and below 1 before.  Both models cap it: ``mort_rate`` and the monthly rate,
    ``1 - (1 - q)^(1/12)``, are 1.0 in every one of those months, the float, not the int
    1, which compares equal to it, and S's are floats below 1 in every month before.  So
    every policy in force at the start of the capped month dies in it, none is in force
    after it, and every report holds finite floats alone.

    Three rows of the point: its twin, issued at the valuation date; the committed row
    valued at the capped month, opened with S's count and state there; and a row restated
    in the month before the cap, built from S by the generator with its pipeline.  Each is
    compared with S in every cell, the capped months included, as T1 and the splice compare
    them, to 1e-9 relative with no absolute floor, but for the residuals, which keep the
    floor of 1e-9 (USLIB-SEC-PLAN.md §5.1, step 6), and for ``unlock`` on a row in force,
    0 at ``t = 0`` and S's from ``t = 1`` (:func:`_unlock_steps`); and on each the rate is
    1.0 from its first capped month, every policy in force there dies in it, and the count
    is 0.0 after it.
    """
    sp = _point(s_model, 1)
    end = sp.proj_len()
    product = [sp.mort_be_factor * sp.mort_rate_at_age(sp.age(t) + sp.mort_age_offset)
               for t in range(end)]
    cap = next(t for t in range(end) if product[t] > 1)
    assert (cap, sp.age(cap), product[cap]) == (CAP_MTH, 116, 1.25)
    after = range(cap, end)
    for rate in (sp.mort_rate, sp.mort_rate_mth):
        assert all(type(rate(t)) is float and rate(t) < 1.0 for t in range(cap))
        assert [(type(rate(t)), rate(t)) for t in after] == [(float, 1.0)] * len(after)
    spec = dataclasses.replace(SPEC, derived=((1, cap - 1),), future=(), derived_refs={})
    rows, companions = build_sec_table(spec, s_model)
    model = mx.read_model(_sec_inputs(tmp_path, rows, companions[PIPELINE]),
                          name=_name("capped"))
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
            if "unlock" in exempt:
                assert _unlock_steps(sp, p, month) == [], month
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
        _release_all(model)
        model.close()


# A NaN sent to each bound written with its bound second, as (the bound, the Reference that
# feeds it, set to NaN on a model read for the test before it computes anything, or None,
# the S point whose twin reads it, the calls that must give the float NaN, and the cells
# whose value at a month is set to NaN before any call).  A ledger is held for the
# diagnosed lives, the first of whom the twin diagnoses in month 3, as the waiting period
# ends, so each ledger is called in month 4, where it first carries a draw: before it the
# ledger is 0 whatever the draw, no life holding it.  (An in-force row would read its
# pipeline, which asks proj_len() first, and proj_len() refuses each of these References
# at NaN.)  The mortality cap reads mort_be_factor; the selective-lapse loading's max reads
# sel_lapse_ref, at the shipped loading of 0, since 0 x NaN is NaN; the treatment draw's
# min reads treat_prob, its value, with the room its bound, and the room's max the ledger a
# NaN draw makes NaN a month on; and the 先進医療 reimbursement's min reads the severity,
# with the room its bound, the room's max the ledger it makes NaN, and the top-up's min
# the top-up rate.  A NaN room is the draw: each ledger set to NaN in month 4, its draw's
# value finite, the draw and its claim are NaN, where min(value, room) would pay the value
# (M11's review, finding 7).  The 先進医療 residual's floor, max(excursion, 0.0), reads
# adv_freq, whose NaN the excursion carries on every point, the draw finite; and the sex
# clamp, min(max(f, 0.0), 2.0), is asked at NaN, its argument the only route a NaN has to
# it, Data refusing a sex factor table holding one.  A bound written first would turn
# each NaN into the bound.  A NaN in a bound that is not a literal is lost wherever the min
# takes it second, which proj_len() refuses: adv_cap, adv_topup_cap, treat_cap and the
# ledgers' opening values, which Data refuses.  The References run compiled unchanged,
# since a compiled ItemSpace takes them when it is made (USLIB-SEC-PLAN.md §5.1, step 6,
# precised at M12); the ledgers' values set in a cell are the C step's to bring to its
# form.
NAN_BOUNDS = [
    ("the mortality cap, min(q, 1.0)", "mort_be_factor", 1,
     [("mort_rate", (0,)), ("mort_rate_mth", (923,)), ("pols_if", (1,))], ()),
    ("the loading's max, max(w_cum - w_ref, 0.0)", "sel_lapse_ref", 1,
     [("sel_lapse_factor", (0,)), ("inc_rate", (0,)), ("pols_healthy", (1,))], ()),
    ("the treatment draw's min(treat_prob, room)", "treat_prob", 1,
     [("paid_months", (0,)), ("claims", (0, "TREAT")), ("treat_months", (4,)),
      ("paid_months", (4,))], ()),
    ("the reimbursement's min(adv_sev, room)", "adv_sev", 1,
     [("adv_pay", (0,)), ("claims", (0, "ADVANCED")), ("adv_paid", (4,)),
      ("adv_pay", (4,))], ()),
    ("the top-up's min(rate pay, cap)", "adv_topup_rate", 1,
     [("claims", (0, "ADVANCED"))], ()),
    ("the treatment draw's NaN room", None, 1,
     [("paid_months", (4,)), ("claims", (4, "TREAT"))], (("treat_months", 4),)),
    ("the reimbursement's NaN room", None, 1,
     [("adv_pay", (4,)), ("claims", (4, "ADVANCED"))], (("adv_paid", 4),)),
    ("the 先進医療 residual's floor, max(excursion, 0.0)", "adv_freq", 1,
     [("check_adv_cap_resid", (0,))], ()),
    ("the sex clamp, min(max(f, 0.0), 2.0)", None, 1, [("sex_factor", (math.nan,))], ()),
]


@pytest.mark.parametrize("bound, ref, s_point, calls, put", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_bound_stays_nan(bound, ref, s_point, calls, put):
    """A NaN that reaches a bound written second stays NaN, and is not read as the bound.

    ``min`` keeps its first argument unless a later one compares smaller, and ``max`` unless
    a later one compares larger, in modelx and compiled alike, and no comparison with NaN
    holds, so with its bound first each would turn a NaN into the bound.  Each is written
    with its bound second (:data:`NAN_BOUNDS`): the mortality cap as ``Cancer_JP_S`` writes
    it, and the loading's ``max``, the treatment draw's and the 先進医療 reimbursement's,
    each room's ``max``, the top-up's ``min``, the 先進医療 residual's floor and the sex
    clamp; and a NaN room is the draw, not the draw's value.  The Reference that feeds it
    is set to NaN on a model read for the test, or a ledger's value in a month, or the
    clamp is asked at NaN, and every call must give the float NaN, a ledger's from the
    month it first carries a draw, the waiting period over.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        if ref is not None:
            setattr(model.Projection, ref, float("nan"))
        p = _row(model, "twin", s_point, 0)
        for name, month in put:
            p.cells[name][month] = float("nan")
        lost = [f"{name}{args} = {value!r}" for name, args in calls
                for value in [p.cells[name](*(_code(p, a) if isinstance(a, str) else a
                                              for a in args))]
                if not (type(value) is float and math.isnan(value))]
        assert not lost, f"{bound} loses a NaN {ref}: {lost}"
    finally:
        _release_all(model)
        model.close()


# Inputs the frame accepts that make a residual NaN, as (case, the References, the S point
# whose twin is read, the checks whose residual is then NaN in some month of their own): a
# NaN and an infinite expense inflation, which no refusal reads.  From the valuation date's
# first anniversary each makes the maintenance expense NaN or infinite, Python's power and
# C's alike from a base that is not a finite number, and so the cash flow statement's
# residual NaN, inf - inf where the expense is infinite; every other check holds.  Before
# it the power is 1, NaN to the power 0 among them.  inflation_factor calls Python's own
# power only where its own is infinite from a finite base (OVERFLOWS): from these it
# carries the NaN or the infinity on, where without the finite-base half it would raise the
# float Python's power returns, which is no exception (USLIB-SEC-PLAN.md, *Record --
# M22*).
NAN_INPUTS = [
    ("a NaN expense inflation", {"inflation_rate": math.nan}, 1, ("check_net_cf",)),
    ("an infinite expense inflation", {"inflation_rate": math.inf}, 1, ("check_net_cf",)),
]


def test_no_check_passes_a_residual_that_is_not_a_number():
    """No check passes a residual that is NaN (USLIB-SEC-PLAN.md §7.1, *Precised at M3*,
    item 11; UKLIB-SEC-PLAN.md §6.2, CI's *Carried*).

    A check is ``abs(resid) <= tolerance`` over its months, and no comparison with NaN
    holds, so a NaN residual would fail it; and the frame comes first.  With
    ``treat_prob`` NaN, set on a model read for the test before it computes anything, the
    anchor cell's twin draws NaN treatment months, and so the treatment ledger's residual
    is NaN, its ``max`` written value first so that the NaN reaches it, and so is the cash
    flow's, which rebuilds the statement from the kinds of claim (R17), the treatment
    claim's NaN among them; and each of the seven checks, asking ``proj_len()`` for the
    frame, is refused the Reference, by name, before it compares one.  On the shipped
    References each residual is a number and each check the bool True.

    That is the whole of the cash flow residual's scope.  It reads the month's cells, as
    Medical's, Endowment's, WholeLife's and IncomeTerm's do, and neither the report nor
    ``proj_len()``: so on a point holding no locked cohort, such as a twin, as here, a
    point not yet issued or one in force no longer than its waiting period, it refuses
    nothing the frame refuses, at any Reference or table ``proj_len()`` refuses, returning
    0.0, a balanced month, or NaN, as here, where the E step's read of the report was
    refused.  On a point in force holding a locked cohort, the anchor cell at 12 here,
    every month's counts open on ``pols_locked_init``, which asks ``proj_len()`` before its
    read, so the residual is refused as the E step's was.  And ``check_net_cf``, reading
    ``proj_len()`` first, refuses on every point.

    And two inputs the frame accepts make a residual NaN (:data:`NAN_INPUTS`), a NaN and an
    infinite expense inflation, each set on a model read for the test: on the twin of S's
    anchor cell the cash flow statement's residual is NaN in some month of its check
    (:func:`_check_args`) and its check the bool False, and every other check, whose
    residual the input does not reach, stays the bool True.
    """
    for prob, closes in ((math.nan, False), (0.10, True)):
        model = mx.read_model(model_path(SEC), name=_name("nan_check"))
        try:
            model.Projection.treat_prob = prob
            p = _row(model, "twin", 1, 0)
            refusal = "point_id 1: treat_prob must be a number from 0 to 1, not nan"
            assert math.isnan(p.check_treat_cap_resid(0)) != closes, prob
            assert math.isnan(p.check_net_cf_resid(0)) != closes, prob
            for check, _ in CHECKS:
                if closes:
                    assert p.cells[check]() is True, check
                else:
                    _refused(p.cells[check], refusal)
            locked = _row(model, "derived", 1, 12)
            if closes:
                assert math.isfinite(locked.check_net_cf_resid(0)), prob
            else:
                _refused(lambda: locked.check_net_cf_resid(0),
                         refusal.replace("point_id 1:", f"point_id {locked.point_id()}:"))
        finally:
            _release_all(model)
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
            _release_all(model)
            model.close()


def _check_args(p, check):
    """The arguments ``check`` reads its residual at on ``p``: the frame, ``t = 0 …
    proj_len() - 1``, and for the in-situ ledger's, which is a share of the never
    diagnosed, the months of the frame that hold some."""
    months = range(p.proj_len())
    if check == "check_insitu_ledger":
        months = [t for t in months if p.pols_healthy_frac(t) > 0.0]
    return [(t,) for t in months]


def _nan_at_the_first_month(t):
    """A residual NaN at ``t = 0``, the first month of a check over the frame, and 0 at
    every other: one of the formulas a test puts in place of a residual's, each read in the
    Space's namespace."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_last_month(t):
    """A residual NaN in the frame's last month, ``proj_len() - 1``, and 0 elsewhere."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


def _nan_where_the_insitu_check_starts(t):
    """A residual NaN in the first month that holds a never-diagnosed policy, where the
    in-situ ledger's check starts, and 0 elsewhere.  The months that hold one are a single
    run, from the first on the books to the terminal age's first month, after which none
    is left, so the run starts where the month before holds none; the test asserts the
    NaN is the range's one."""
    held = pols_healthy_frac(t) > 0.0                                # noqa: F821
    starts = t == 0 or not pols_healthy_frac(t - 1) > 0.0            # noqa: F821
    return float("nan") if held and starts else 0.0


def _nan_where_the_insitu_check_ends(t):
    """A residual NaN in the last month that holds a never-diagnosed policy, where the
    in-situ ledger's check ends, and 0 elsewhere: where the month after holds none, or
    the frame ends."""
    held = pols_healthy_frac(t) > 0.0                                # noqa: F821
    ends = t == proj_len() - 1 or not pols_healthy_frac(t + 1) > 0.0  # noqa: F821
    return float("nan") if held and ends else 0.0


# The committed rows the test below reads by default, a row of each kind, as (row_kind,
# S point, source_mth): the anchor cell's twin; the anchor cell at C + W and at its
# mortality cap, its frame twelve months; the oldest point inside its waiting period; and
# the no-waiver point issued 13 months on.  And, as (S point, source_mth), the no-waiver
# point at 700, read under References of its own, its 先進医療 ledger at the cap and
# flagged.  The full grid reads every other row (J6).
NAN_RESID_CORE = (("twin", 1, 0), ("derived", 1, 27), ("derived", 1, 912), ("derived", 6, 2),
                  ("future", 7, -13))
NAN_RESID_UNDER_CORE = ((7, 700),)


@pytest.mark.parametrize("grid", GRIDS)
@pytest.mark.parametrize("check, resid", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, grid):
    """Each check returns False where its residual is NaN at one index of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*; M10's review, its finding 6).

    A check is ``abs(resid) <= tolerance`` over its months, which no NaN passes; but no
    input the frame accepts gives every residual a NaN, so the residual's formula is
    replaced, on a model read for the test, by one that is NaN at one index and 0 at every
    other: the first of the check's own range, then its last (:func:`_check_args`), as
    ``IncomeTerm_JP_SEC``'s and ``WholeLife_JP_SEC``'s tests do; the in-situ ledger's
    range is the months that hold a never-diagnosed policy.  On each committed row the
    residual is NaN at that index and at no other of the range, and the check is the bool
    False each time, where with its own formula it is True: by default on six rows, one of
    each kind (:data:`NAN_RESID_CORE`), and with ``JPLIB_SEC_FULL=1`` on every other.  A
    check that asked whether any residual was past its tolerance, ``not abs(r) > tol``,
    would pass NaN, and a loop that stopped a month short, or started a month late, would
    pass the month it skips.
    """
    if check == "check_insitu_ledger":
        formulas = (_nan_where_the_insitu_check_starts, _nan_where_the_insitu_check_ends)
    else:
        formulas = (_nan_at_the_first_month, _nan_in_the_last_month)
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        table = model.Data.model_point_table()
        rows = set(_rows_of(table, NAN_RESID_CORE, grid, NAN_RESID_UNDER_CORE))
        keys = [key for key, label in zip(point_keys(model), table.index) if label in rows]
        assert len(keys) == (6 if grid == "core" else len(table) - 6), keys
        for n, formula in enumerate(formulas):
            model.Projection.cells[resid].formula = formula
            for key in keys:
                p, shipped = projection(model, key), projection(sec_model, key)
                args = _check_args(p, check)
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


# A power an input the model accepts pushes past the largest float, as (case, the
# References, the S point and the call that meets it): expense inflation of 1e20 a year,
# past it at t = 192, (1e20)^16; and the 定期 repricing at 1e100 a renewal, past it at the
# fourth renewal, t = 480 on the 定期 twin, (1e100)^4.  Python's float power raises
# OverflowError past the largest float, where C's pow gives an infinity, so each cell calls
# Python's own power where its is infinite from a finite base, and raises the platform's
# message in both engines (USLIB-SEC-PLAN.md, *Record -- M22*).  No other power of the
# model can leave the floats: each decrement's monthly rate raises a number from 0 to 1 to
# the power 1/12, and the validity adjustment one to the waiting period.
OVERFLOWS = [
    ("expense inflation past the largest float", {"inflation_rate": 1e20}, 1,
     "inflation_factor", (192,)),
    ("the repricing past the largest float", {"renew_reprice_rate": 1e100}, 3,
     "premium_factor", (480,)),
]

# A power from a base already infinite, which no refusal reads, given as OVERFLOWS gives
# each: expense inflation at infinity, (1 + inf)^16 at t = 192, infinite in Python's power
# as in C's, so no overflow.  The cell calls Python's own power only from a finite base,
# the finite-base half of M22's test, and returns E's values, the infinity Cancer_JP_S's
# power gives; without that half it would raise the float Python's power returns, which is
# no exception, a TypeError in both engines.  The repricing at infinity proj_len() refuses.
INFINITE_BASES = [
    ("expense inflation at infinity", {"inflation_rate": math.inf}, 1, "inflation_factor",
     (192,)),
]


@pytest.mark.parametrize("case, refs, s_point, cell, args", OVERFLOWS + INFINITE_BASES,
                         ids=[c[0] for c in OVERFLOWS + INFINITE_BASES])
def test_a_power_past_the_largest_float_raises_python_s_overflow(case, refs, s_point, cell,
                                                                 args):
    """Each power an accepted input pushes past the largest float raises what
    ``Cancer_JP_S`` raises: Python's ``OverflowError``, on the twin of the S point,
    through the same call (:data:`OVERFLOWS`), and through its report.

    A power from an infinite base passes no float (:data:`INFINITE_BASES`): there the call
    and the report each return E's values, ``Cancer_JP_S``'s on the twin, the infinity its
    power gives and a report whose every column is S's to T1's 1e-9, each infinity and NaN
    in S's place.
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
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# ---------------------------------------------------------------------------
# An extract


# The rows of the extract the test projects, as (row_kind, S point, source_mth), a row of
# each kind: two twins, the 定期 one among them; three rows in force, the no-waiver point,
# the 12-month treatment cap reached and the anchor cell at its mortality cap among them;
# and the point issued 13 months on.  And the row read under adv_freq of 12, its 先進医療
# ledger at the cap and flagged.
EXTRACT_ROWS = (("twin", 3, 0), ("twin", 6, 0), ("derived", 7, 60), ("derived", 4, 481),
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
    Read without them, with every label changed in the table and its pipeline, a row of
    each kind (:data:`EXTRACT_ROWS`) projects what the committed table projects, in every
    report, to 1e-12, and ``run_sec.py``, run beside that extract, prints the point without
    saying where it came from.  On every shipped row in force ``source_mth`` equals
    ``duration_mth``, so a formula that read the one for the other would pass every test
    that leaves ``duration_mth`` as generated.  And a refusal names the extract's label.
    """
    extract = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth", "source_refs")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    pipeline = _relabel_pipeline(_committed_pipeline())
    folder = _sec_inputs(tmp_path / "extract", extract, pipeline)
    model = mx.read_model(folder, name=_name("extract"))
    try:
        table = model.Data.model_point_table()
        assert not set(generated_columns(SPEC)) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        committed = _committed()
        rows = [*(_label(committed, *row) for row in EXTRACT_ROWS),
                _under(committed, 7, 700)]
        keys, base_keys = point_keys(model), point_keys(sec_model)
        for at in [list(committed.index).index(label) for label in rows]:
            mine, base = projection(model, keys[at]), projection(sec_model, base_keys[at])
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (keys[at], report)
            _release(model, keys[at])
    finally:
        _release_all(model)
        model.close()
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "CA-000001-M27"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 1, 27).pols_if(0)
    assert out.splitlines()[:2] == [
        f"model point {label}: CA-000001-M27 - {ANCHOR_PRODUCT}",
        f"at the valuation date: in force 27 months: policy year 3, attained age 42, "
        f"{count:.6f} in force"]
    last = extract.index[extract["policy_id"] == "CA-000001-M912"][0]
    moved = _set("duration_mth", [last], 925)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved, pipeline),
                          name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 925 is at or past the end of cover, "
                 f"policy month 924")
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
            PIPELINE: (_committed_pipeline(), PIPELINE_MALFORMED)}


def _page_folder(tmp_path, tables, drop):
    """A copy of the product directory whose own tables are the committed ones of
    ``tables`` without the columns ``drop`` names, ``{file: [column]}``, ``run_sec.py``
    beside the model; its SEC folder."""
    reduced = {file: table.drop(columns=drop.get(file, []))
               for file, (table, _) in tables.items()}
    folder = _sec_inputs(tmp_path, reduced[TABLE], reduced[PIPELINE])
    shutil.copy(model_path(SEC).parent / "run_sec.py", folder.parent / "run_sec.py")
    return folder


@pytest.mark.parametrize("grid", GRIDS)
def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path, grid):
    """``model-sec.md`` names each column of the model's own tables that no cell or check
    reads, and no other, and says truly which of them ``run_sec.py``'s report reads.

    The columns ``Data`` accepts a table without are its committed columns less those the
    module's malformed cases hold it refused without, by name, :data:`MALFORMED`'s for the
    model point table and :data:`PIPELINE_MALFORMED`'s for the pipeline, each case's edit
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


# ---------------------------------------------------------------------------
# The runner


# How run_sec.py describes the anchor cell's product, S point 1's.
ANCHOR_PRODUCT = ("M40 gan hoken (cancer insurance), shushin (whole of life), diagnosis "
                  "1,000,000 JPY on a 24-month cycle, premiums for life, waived on "
                  "diagnosis, advanced medicine")

# The decimals run_sec.py prints result_cf's columns to: the counts to six, the diagnosed
# state to eight, every cash flow to 2; and the counts a projection year takes at its
# first month.
DECIMALS = {"pols_if": 6, "pols_healthy": 6, "pols_cancer": 8}
YEAR_COUNTS = ("pols_if", "pols_healthy", "pols_cancer")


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
    return (f"in force {d} months: policy year {p.policy_year(0)}, attained age "
            f"{p.age(0)}, {p.pols_if(0):.6f} in force")


# The rows the block runs on by default, a copy of the runner beside them, as (row_kind,
# S point, source_mth): the oldest point's twin, the shortest frame issued now; the anchor
# cell at its mortality cap; and the no-waiver point issued 13 months on.  And, as (S point,
# source_mth), the no-waiver point at 700, read under References of its own, its 先進医療
# ledger at the cap and flagged.  The full grid runs the block on the committed table (J6).
BLOCK_CORE = (("twin", 6, 0), ("derived", 1, 912), ("future", 7, -13))
BLOCK_UNDER_CORE = ((7, 700),)


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_a_point_and_the_block(sec_model, grid, tmp_path):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell, the runner's default, with its lines at the valuation
    date, each asserted whole, so that a longer number cannot pass for the one asserted,
    and its first twelve rows of cash flows and counts.  Point 3, the 定期 point; point 10,
    restated in force at S's month 27, with its state and its ledgers at ``t = 0``; and
    point 21, to be issued 13 months on: each with the lines that say where its row came
    from and where it stands, which only the committed table's generator columns can say.
    And the block: a line for each point, in table order, and no more, its first twelve
    rows, which must be the points' frames summed row by row, as this test sums them, and
    those frames summed into projection years, each year's counts those in force in its
    first month.  Nothing else runs the runner on the committed table.  The default run
    runs the anchor cell and point 10, and the block on four rows of the committed table, a
    copy of the runner beside them, a row of each kind (:data:`BLOCK_CORE`);
    ``JPLIB_SEC_FULL=1`` runs points 3 and 21, and the block on the committed table, its 25
    points.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    p = _row(sec_model, "derived", 1, 27)
    locked = sum(p.pols_locked_init(lag) for lag in range(1, 24))
    points = {
        "3": ["model point 3: CA-000003 (S's CA-000003) - M50 gan hoken (cancer "
              "insurance), teiki (10-year renewable), diagnosis 1,000,000 JPY on a 24-month "
              "cycle, premiums for life, waived on diagnosis, advanced medicine, repeats "
              "conditioned on treatment",
              "at the valuation date: issued at the valuation date, t = 0"],
        "10": [f"model point 10: CA-000001-M27 (S's CA-000001 at its month 27) - "
               f"{ANCHOR_PRODUCT}",
               f"at the valuation date: in force 27 months: policy year 3, attained age "
               f"42, {p.pols_if(0):.6f} in force",
               "proj_len = 897 months from the valuation date (t = 0..896); cover ends at "
               "policy month 924",
               f"state at t = 0, shares of the count in force: never diagnosed "
               f"{p.pols_healthy_init():.6f}, locked in a cycle {locked:.6f}, out of it "
               f"{p.pols_open_init():.6f}",
               f"ledgers at t = 0: in-situ allowance {p.insitu_avail_init():.6f} per "
               f"never-diagnosed policy; treatment {p.treat_months_init():,.4f} of 60 "
               f"months and advanced medicine {p.adv_paid_init():,.2f} JPY per diagnosed "
               f"policy; lapse ratio {p.lapse_cum_init():.6f}; premium factor 1.000000"],
        "21": ["model point 21: CA-000007-F13 (S's CA-000007, issued 13 months on) - F45 "
               "gan hoken (cancer insurance), shushin (whole of life), diagnosis 1,000,000 "
               "JPY on a 24-month cycle, premiums for life, not waived, advanced medicine",
               "at the valuation date: to be issued at t = 13, 13 months after the "
               "valuation date"]}
    for point_id, lines in points.items():
        if (point_id == "10") == (grid == "core"):
            assert _run_sec(runner, point_id).splitlines()[:len(lines)] == lines, point_id
    table = sec_model.Data.model_point_table()
    labels = list(table.index)
    if grid == "core":
        out = _run_sec(runner)
        assert out.splitlines()[:3] == [
            f"model point 1: CA-000001 (S's CA-000001) - {ANCHOR_PRODUCT}",
            "at the valuation date: issued at the valuation date, t = 0",
            "proj_len = 924 months from the valuation date (t = 0..923); cover ends at "
            "policy month 924"]
        anchor = _row(sec_model, "twin", 1, 0)
        assert _rounded(anchor.result_cf().head(12)).to_string() in out
        assert anchor.result_pols().head(12).round(6).to_string() in out
        labels = _rows_of(table, BLOCK_CORE, "core", BLOCK_UNDER_CORE)
        assert len(labels) == 4, labels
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


# run_sec.py run as though it sat at /m/products/cancer, in a products/ folder whose
# parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/cancer/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Carried into Phase 1*; UKLIB-SEC-PLAN.md
    §6.1, *Record — M1*), so that the C step changed nothing in it but the position it
    takes.  ``--cython`` builds with the ``build_sec_cy.py`` the library carries at its
    root, beside ``products/``, so that lifelib and every ``lifelib.create()`` copy of the
    library build as the source repository does; at stage E it stopped there with the
    tool's message that the model had no ``sample_sec.py``, and from the C step on it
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


# ---------------------------------------------------------------------------
# The docstrings, the shared tables, the names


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

    docutils reads a table's columns on the page, where a wide character, 罹患率 or 上皮内,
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
    ``mort_rate_at_age`` of ``mort_rate_at_age(a)``; a cell of two names maps both.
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


# What only Cancer_JP_S's docstrings may say: a reference into its Spaces, which the SEC
# pages would link to the wrong model; its clock, t counting policy months from issue and
# t = 0 the first policy month; and its frame's reads at policy months passed as t.
STALE = re.compile(r"~\.Cancer_JP_S\.|``t = 0`` is the first policy month"
                   r"|``t`` is the policy month|``t`` counts \*\*policy months\*\*"
                   r"|``t >= 12``|``t == 0``|t // 12 \+ 1")


def test_the_docstrings_describe_the_valuation_clock(sec_model, s_model):
    """The docstrings say what this model is, and none says what only Cancer_JP_S is.

    Whitespace is collapsed first, as ``test_model_conventions_jp`` collapses it, so that a
    phrase split across a line break still matches.  The Projection docstring names the
    valuation date, BasicTerm_SE, the policy clock, the SEC table and its pipeline.  The
    symbol map in it maps every cell running in force adds, which are exactly the cells
    ``Cancer_JP_S`` lacks, and names nothing the model lacks: every name in it is a cell or
    a Reference.  No row of a simple table in any docstring puts text between two of its
    columns (:func:`_table_overruns`), which would drop the table from the rendered page.
    And no docstring says what :data:`STALE` matches.
    """
    flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
    for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, PIPELINE):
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
    assert not stale, f"docstrings that describe Cancer_JP_S: {stale}"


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
    ``model_point_file`` changed, to ``model_point_table_sec.csv``, and one added, its
    pipeline's, ``locked_pipeline_sec.csv``: an edit to a table reaches both models, and
    the two can never drift apart.
    """
    assert sec_model.Data.input_dir() == s_model.Data.input_dir()
    files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
    assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
        **files, "model_point_file": TABLE, "locked_pipeline_file": PIPELINE}


def test_running_in_force_adds_none_of_the_names_the_product_has_no_use_for(sec_model):
    """The cells running in force adds keep ``Cancer_JP_S``'s absences
    (``test_cancer_jp.py``): no day ledger, no exhaustion and no 180-day rule, and no
    maturity or policy term, the frame of every twin ending at its sex's terminal age.

    The 先進医療 flag says the rider's ledger reached its cap, ``adv_capped_init``, and
    ``end_mth`` the policy month cover ends at the terminal age: neither names a limit, an
    exhaustion or a maturity, which the product does not have.
    """
    names = set(sec_model.Projection.cells) | set(sec_model.Projection.refs)
    for absent in ("l1", "la", "day_limit", "days_limit", "days_per_hosp",
                   "hosp_days_ledger", "tsusan_days", "pols_exhaust", "pols_term"):
        assert absent not in names, absent
    assert not [n for n in names if "limit" in n or "exhaust" in n]
    assert not [n for n in names if "180" in n or "one_hosp" in n or "hosp_group" in n]
    assert not [c for c in sec_model.Projection.cells if "maturity" in c]
    assert "policy_term" not in names
    for s_point, omega in ((1, 116), (2, 118), (3, 116), (7, 118)):
        p = _row(sec_model, "twin", s_point, 0)
        assert p.omega_age() == omega
        assert p.end_mth() == p.proj_len() == 12 * (omega - p.issue_age() + 1)
        assert p.mort_rate(p.proj_len() - 1) == 1.0


# ---------------------------------------------------------------------------
# The C step's representation (JPLIB-SEC-PLAN.md §6.7, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8); the incidence
# table is read at its band's position, and the stay table by basis and row; a timing and
# a kind are int codes, and the claims' total is a code of its own (R9, R12); and the two
# sums Cancer_JP_S takes with Python's sum are written out: the claims' total as the loop
# sum runs on Python's floats, the cash flow residual's claims left to right, as sum adds
# the report's numpy floats.  These tests hold the representation in modelx, with no
# compiler, in seconds: the compiled section after the fingerprint holds the compiled
# model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_jp.py's SUM_COMPENSATES reads
# it.  The claims' total adds its terms as Cancer_JP_S's sum() does, written out, so it is
# S's bits only where sum() compensates.  Python 3.11's sum() adds left to right, and there
# S's totals part from this in some months: the total's bit tests and the order test hold
# the rest and skip the bits there, with this reason.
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
    """``terms`` added left to right from ``0``, as Python 3.11's ``sum`` adds them, and
    as every Python's ``sum`` adds numpy's floats."""
    total = 0
    for x in terms:
        total = total + x
    return float(total)


# A count no finite flow holds, as (the S point, the count, the months the total is read
# in): S point 1, the anchor cell, at 1.7e308 policies, S's pols_if_init and its twin's
# policy_count, which Data and proj_len() accept, a finite number of 0 or more.  Its
# claims overflow from month 3, where cover attaches, and S's claims(t) is then inf:
# sum() carries an error of NaN there, which it does not add back, being no finite
# number, where a total that added it would be NaN.
INFINITE_COUNT = (1, 1.7e308, (3, 4, 12, 120))


def test_the_all_total_is_s_total_bit_for_bit(sec_model, s_model, tmp_path):
    """``claims(t, ALL)`` is ``Cancer_JP_S``'s ``claims(t)``, its ``sum``, to the last bit.

    S totals its nine kinds with Python's ``sum``, which compensates from Python 3.12,
    Neumaier's way, and adds left to right on 3.11; ``ALL`` is that compensated loop
    written out, over the kinds in S's order, from ``DIAG`` to ``LAPSE`` (``claims``).  T1
    compares the totals to 1e-9, the fingerprint covers the reports alone, and C4 compares
    two engines that run the same loop, so this compares the bits.  On every committed
    point, in every month of the frame and the month after it, the kinds non-zero together
    are counted: none and three to eight must each occur, and all nine never, no point
    carrying both the 退院 rider and a design whose diagnosed lives lapse; and the total is
    compared by ``float.hex`` with :func:`_neumaier` of the
    kinds in S's order, ``sum``'s from Python 3.12 written out in Python, which no
    interpreter's ``sum`` decides.  The kinds added left to right must part from it in some
    month, so that the comparison can fail, and a kind must pass the running total in size
    in some month, where the loop carries the other branch of its error.  The order shows
    on no committed point; the order test holds it on a row where it does
    (:func:`test_the_claims_total_is_s_sum_in_s_order_where_the_order_shows`).

    Then, on S point 1 and its twin at :data:`INFINITE_COUNT`'s count, read on copies of
    both models' tables, the total must be S's ``inf`` in each of its months, by ``repr``,
    on every Python: ``sum`` carries an error of NaN there, which it adds back only where
    the error is a finite number.  Then, where ``sum()`` adds left to right, on Python 3.11
    (:data:`SUM_COMPENSATES`), S's totals are plain and the bits skip, naming Python 3.11
    (:data:`SUM_311`).  Elsewhere, on every twin of S's new business, every month's total
    must be S's ``claims(t)`` itself, by ``float.hex``.
    """
    kinds = [kind for kind in KINDS if kind != "ALL"]
    found, counts, apart, larger = [], dict.fromkeys(range(len(kinds) + 1), 0), 0, 0
    for key, label in zip(point_keys(sec_model), sec_model.Data.model_point_table().index):
        p = projection(sec_model, key)
        codes_, total = [_code(p, kind) for kind in kinds], _code(p, "ALL")
        for t in range(p.proj_len() + 1):
            values = [p.claims(t, kind) for kind in codes_]
            counts[sum(v != 0.0 for v in values)] += 1
            want, got = float(_neumaier(values)), p.claims(t, total)
            if got.hex() != want.hex():
                found.append(f"point {label}, t = {t}: {got!r}, the kinds compensated "
                             f"{want!r}")
            apart += _plain(values) != want
            run = 0.0
            for x in values:
                larger += run != 0.0 and abs(x) > abs(run)
                run += x
    assert all(counts[n] for n in (0, 3, 4, 5, 6, 7, 8)) and not counts[len(kinds)], counts
    assert not found, found[:10]
    assert apart and larger, (apart, larger)
    point, count, months = INFINITE_COUNT
    s_table, table = _s_table(), _committed()
    s_table.loc[point, "pols_if_init"] = count
    twin = _label(table, "twin", point, 0)
    table.loc[twin, "policy_count"] = count
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=s_table),
                      name=_name("all_inf_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", table), name=_name("all_inf"))
    try:
        sp, p = _point(s, point), _point(sec, twin)
        for t in months:
            got, want = p.claims(t, _code(p, "ALL")), sp.claims(t)
            assert repr(got) == repr(want) == "inf", (t, got, want)
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()
    _hold_the_sums_bits()
    bits, compared = [], 0
    for point in S_POINTS:
        sp, p = _point(s_model, point), _row(sec_model, "twin", point, 0)
        total = _code(p, "ALL")
        for t in range(p.proj_len()):
            want, got = sp.claims(t), p.claims(t, total)
            compared += 1
            if got.hex() != float(want).hex():
                bits.append(f"point {point}, t = {t}: {got!r}, S {want!r}")
    assert compared and not bits, bits[:10]


def _report_residual(p, t):
    """``Cancer_JP_S``'s cash flow residual of point ``p`` in month ``t``, on ``p``'s own
    report: the row of ``result_cf()``, its claims columns summed with ``sum``, which adds
    numpy's floats left to right on every Python, as S's formula writes it."""
    row = p.result_cf().loc[t]
    outgo = sum(row[c] for c in row.index if str(c).startswith("claims_"))
    return (row["premiums"] - outgo - row["expenses"] - row["claim_expenses"]
            - row["commissions"] - row["net_cf"])


def test_the_cash_flow_residual_adds_its_claims_as_s_report_does(sec_model, s_model):
    """``check_net_cf_resid(t)`` is ``Cancer_JP_S``'s residual to the last bit: its claims
    added left to right, on any Python.

    S rebuilds ``net_cf`` from its report's row, its nine claims columns summed with
    ``sum``, which compensates Python's floats alone: the row's are numpy's, so it adds
    them left to right on every Python, from the int 0.  A compiled cell reads no report,
    so the model reads the cells each column holds, and adds the claims left to right from
    ``0.0`` (``check_net_cf_resid``).  On every committed point, in every month of the
    frame, the residual must be S's expression on the point's own report row
    (:func:`_report_residual`), by ``float.hex``, so that a residual whose claims were
    compensated, or read as ``claims(t, ALL)``, fails here: the claims compensated
    (:func:`_neumaier`) must part from them added left to right in some month, and the
    residual on them with it.  Then, where ``sum()`` compensates, on every twin of S's new
    business, every month's residual must be S's own, by ``float.hex``: S's ``net_cf``
    takes S's ``claims(t)``, its ``sum``, which on Python 3.11 adds left to right where
    ``ALL`` compensates, so that there the twins' ``net_cf`` part in their last bits, with
    the residual on them, and their bits skip, naming Python 3.11 (:data:`SUM_311`).
    """
    kinds = [kind for kind in KINDS if kind != "ALL"]
    found, apart, compared = [], 0, 0
    for key, label in zip(point_keys(sec_model), sec_model.Data.model_point_table().index):
        p = projection(sec_model, key)
        codes_ = [_code(p, kind) for kind in kinds]
        for t in range(p.t_entry(), p.proj_len()):
            want, got = _report_residual(p, t), p.check_net_cf_resid(t)
            compared += 1
            if type(got) is not float or got.hex() != float(want).hex():
                found.append(f"point {label}, t = {t}: {got!r}, S's on the report "
                             f"{want!r}")
            values = [p.claims(t, kind) for kind in codes_]
            if float(_neumaier(values)) != _plain(values):
                apart += 1
    assert compared and not found, found[:10]
    assert apart, "the claims compensated are their sum left to right in every month"
    _hold_the_sums_bits()
    bits = []
    for point in S_POINTS:
        sp, p = _point(s_model, point), _row(sec_model, "twin", point, 0)
        for t in range(p.proj_len()):
            want, got = sp.check_net_cf_resid(t), p.check_net_cf_resid(t)
            if got.hex() != float(want).hex():
                bits.append(f"point {point}, t = {t}: {got!r}, S {want!r}")
    assert not bits, bits[:10]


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
    committed rows).  SEC's pipeline holds no row, a twin holding none, whatever labels
    ``points`` gives.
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
        sec = mx.read_model(_sec_inputs(tmp_path / tag / "sec", sec_table,
                                        _committed_pipeline().iloc[:0], edits=edits),
                            name=_name(tag))
    except BaseException:
        _release_all(s)
        s.close()
        raise
    return s, sec


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each chassis, sex, premium period and waiver trigger, disability among
# them, which S reads as none; each premium mode, which stays a label; and each flag both
# ways.  Data refuses an issue age, a cycle or a wait that is not whole, so no fraction is
# read, and no decode can round one.
DECODED = [
    (1, {"chassis": "shushin"}), (3, {"chassis": "teiki"}),
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    (1, {"prem_period": "whole_life"}), (5, {"prem_period": "to_65"}),
    (1, {"waiver_trigger": "cancer_diag"}), (7, {"waiver_trigger": "none"}),
    (7, {"waiver_trigger": "disability"}), (1, {"waiver_trigger": "disability"}),
    (1, {"prem_mode": "monthly"}), (2, {"prem_mode": "semiannual"}),
    (3, {"prem_mode": "annual"}),
    *[(p, {flag: value}) for flag in ("adv_rider", "disch_rider", "repeat_conditioned")
      for p, value in ((1, True), (3, False))],
]

# The cells each decoded point is compared on, Cancer_JP_S's own, which read the text or
# the number themselves, and the decodes here, each against S's reading of the text.
DECODING_CELLS = ("policy_id", "chassis", "issue_age", "sex", "base_amount", "diag_benefit",
                  "cycle_months", "insitu_pct", "daily_amount", "surg_mult",
                  "treat_benefit", "treat_cap", "outp_daily", "wait_months",
                  "prem_period_type", "premium_mth_pp", "prem_mode", "waiver_trigger",
                  "adv_rider", "disch_rider", "repeat_conditioned", "omega_age", "proj_len",
                  "surv_5y", "mu_ex", "adv_freq_mth")
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex()),
           "is_teiki": lambda s: s.chassis() == "teiki",
           "is_short_pay": lambda s: s.prem_period_type() == "to_65",
           "is_diag_waiver": lambda s: s.waiver_trigger() == "cancer_diag"}


def test_every_decode_is_cancer_jp_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``Cancer_JP_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin
    into a copy of SEC's, as :func:`_twins` reads them.  On each pair every cell of
    :data:`DECODING_CELLS` agrees exactly, in value and in type, the labels among them;
    each decode of :data:`DECODES` is S's comparison of the text, as an int or a bool, the
    disability trigger reading as ``none``, as S reads it; the sex's row of the mortality
    table holds S's rate for that sex at every age of the table, at the age less the
    table's first; the sex's row of the incidence limb holds S's limb, ``sex_factor`` at
    each band's midpoint for M and 2 less it for F; and the sex's survival, excess hazard
    and monthly excess survival are S's, so that the rates are S's at every age a frame
    reads.  T1 and the splice see these through the cells that use them, at the values
    their points carry; this sees every value, on its own.
    """
    points = {i: (base, {**changes, "policy_id": f"CA-8{i:05d}"})
              for i, (base, changes) in enumerate(DECODED, start=1)}
    s, sec = _twins(tmp_path, points, tag="decoded")
    found = []
    try:
        rates = s.Data.mort_table()["mort_rate"]
        array, limb = sec.Data.mort_table_array(), sec.Data.inc_limb()
        bands = s.Data.incidence_table().index
        first = sec.Data.inc_band_first()
        for label, (base, changes) in zip(points, DECODED):
            case = f"S point {base} with {changes}"
            sp, p = _point(s, label), _point(sec, label)
            for cell in DECODING_CELLS:
                want, got = sp.cells[cell](), p.cells[cell]()
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S {want!r}")
            for cell, read in DECODES.items():
                want, got = read(sp), p.cells[cell]()
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S's text gives {want!r}")
            row, age_first = p.sex_code(), sec.Data.mort_age_first()
            for a in range(age_first, sp.omega_age() + 1):
                if array[row, a - age_first] != rates.loc[(sp.sex(), a)]:
                    found.append(f"{case}: row {row} at age {a} is "
                                 f"{array[row, a - age_first]!r}")
            for band in bands:
                f = sp.sex_factor(int(band) + 2.5)
                want = f if sp.sex() == "M" else 2.0 - f
                got = limb[row, (int(band) - first) // 5]
                if float(got).hex() != float(want).hex():
                    found.append(f"{case}: the limb at band {band} is {got!r}, S {want!r}")
            for cell, vector in (("surv_5y", sec.Data.survival_rates()),
                                 ("mu_ex", sec.Data.mu_ex())):
                if float(vector[row]).hex() != sp.cells[cell]().hex():
                    found.append(f"{case}: {cell} is {vector[row]!r}, S "
                                 f"{sp.cells[cell]()!r}")
            excess = float(sec.Data.excess_surv_mth()[row])
            if excess.hex() != math.exp(-sp.mu_ex() / 12.0).hex():
                found.append(f"{case}: the monthly excess survival is {excess!r}")
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()
    assert not found, found[:20]


def test_every_padded_array_holds_its_padding_and_no_reader_reads_it(sec_model, tmp_path):
    """The padding is NaN, or 0 in an int array, and each array's readers read inside what
    the file holds alone.

    ``Data`` tables the mortality rates from the table's first age, 20 as shipped, and pads
    nothing below it (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`),
    to the table's last age, the lapse rates from policy year 0, the pipeline from lag 0,
    as wide as one more than the most lags a point holds, and the stay table by basis and
    row, as wide as the basis with the most rows, and pads what no file holds with NaN, or
    0 where the array holds ints, as its docstring says, so that a read past a check, were
    one lost, would make every number after it NaN rather than another key's value: M's
    ages past its own terminal age, 117 and 118; year 0; each point's lag 0 and its lags
    past its count, every lag of a point not in force; and each basis's rows past its
    count.  Inside, nothing is NaN.  The incidence vectors are the table's bands, dense,
    and hold no padding.

    The readers: a cohort of the pipeline is read at its lag after ``proj_len()`` has held
    the point's lags to exactly 1 to its count, and 0 is read at every other lag without a
    read, on every committed point at every lag from -1 to 25; and a stay is read at the
    row the scan finds inside the basis's count, on the point issued at 20 with the stay
    bands by age, whose first attained age reads the basis's first row and whose last the
    basis's last.  Below the tables the readers refuse, naming the point
    (:func:`test_a_read_below_a_table_is_refused_naming_its_point`), and above them every
    read takes the last row, as in ``Cancer_JP_S``: an age past the sex's terminal age reads
    the terminal rate, never the padding.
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
    pipe, held = data.locked_pipeline_array(), data.locked_pipeline_count()
    assert pipe.shape == (len(held), int(held.max()) + 1) and int(held.max()) == 23
    assert np.isnan(pipe[:, 0]).all() and int((held == 0).sum()) > 0
    for i, n in enumerate(held):
        assert np.isnan(pipe[i, n + 1:]).all() and not np.isnan(pipe[i, 1:n + 1]).any(), i
    days, ages, rows = (data.hosp_stay_mean_days(), data.hosp_stay_age_from(),
                        data.hosp_stay_count())
    assert days.shape == ages.shape == (2, int(rows.max())) and list(rows) == [1, 4]
    for b, n in enumerate(rows):
        assert np.isnan(days[b, n:]).all() and (ages[b, n:] == 0).all(), b
        assert not np.isnan(days[b, :n]).any(), b
    for vector in (data.inc_rate_per_100k(), data.inc_limb()):
        assert not np.isnan(vector).any()
    found = []
    for key, label in zip(point_keys(sec_model), data.model_point_table().index):
        p = projection(sec_model, key)
        n = int(held[key])
        for lag in range(-1, 26):
            want = float(pipe[key, lag]) if 1 <= lag <= n else 0.0
            got = p.pols_locked_init(lag)
            if got != want or type(got) is not float:
                found.append(f"point {label}: pols_locked_init({lag}) is {got!r}, the "
                             f"array {want!r}")
    assert not found, found[:10]
    p = _row(sec_model, "twin", 5, 0)
    assert p.mort_rate_at_age(117.5) == p.mort_rate_at_age(116) == mort[0, 116 - first]
    assert p.mort_rate_at_age(10 ** 6) == mort[0, 116 - first]
    model = mx.read_model(_sec_inputs(tmp_path, _committed().loc[[5]]), name=_name("stay"))
    try:
        model.Projection.hosp_age_gradient = True
        q = _point(model, 5)
        stays = [q.hosp_stay_days(t) for t in range(q.proj_len())]
        assert stays[0] == days[1, 0] and stays[-1] == days[1, rows[1] - 1], stays[::120]
        assert set(stays) == set(days[1, :rows[1]]), sorted(set(stays))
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
        _refused(p.result_cf, f"point_id {p.point_id()}: mort_table.csv has no rate at "
                              f"attained age 40.0")
    finally:
        _release_all(model)
        model.close()


# Data's readers and checks, each a DataFrame or a path, which only the label accessors,
# the reports, the two engine cells and Data's own cells read.  Every other Data cell is a
# vector, an int or a float in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "locked_pipeline", "mort_table",
           "incidence_table", "sex_factor_table", "survival_table", "lapse_table",
           "hosp_stay_table", "hosp_stay_rows")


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
    each vector is of R5's kind, int64 for ages, months, lags, flags, codes, counts of rows
    and keys, float64 for counts of policies, amounts, rates, factors and shares, as the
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
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points
    and ``[point, lag]`` them by one more than the most lags a point holds, ``[sex, age]``
    the two sexes by the mortality table's ages, its first to its last, ``[sex]``,
    ``[policy year]``, ``[band]`` the incidence table's bands and ``[sex, band]`` the two
    sexes by them, ``[basis]`` the stay table's two bases and ``[basis, row]`` them by the
    rows of the basis with the most, and ``scalar`` a number, and the vector must have that
    shape.  The From column must name only columns of the table the vector reads, the model
    point table, the pipeline, the incidence table or the stay table, or their values, and
    only files ``Data`` reads; and where it names one column alone, as read or ``0/1``, on
    a vector by point or by band, the vector must be that column, element by element.  And
    the *Codes* table must list exactly the timings and the kinds, each with the value the
    model's Reference of that name holds and the cell it is a code of.  A table the
    docutils build renders without a fault can still say what the model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    inc, stay = data.incidence_table().reset_index(), data.hosp_stay_table()
    pipeline = data.locked_pipeline().reset_index()
    bands = (data.inc_band_last() - data.inc_band_first()) // 5 + 1
    ages = int(data.mort_age_last().max()) - data.mort_age_first() + 1
    shapes = {"[point]": (len(table),),
              "[point, lag]": (len(table), int(data.locked_pipeline_count().max()) + 1),
              "[sex, age]": (2, ages), "[sex]": (2,),
              "[policy year]": (data.lapse_last_year() + 1,), "[band]": (bands,),
              "[sex, band]": (2, bands), "[basis]": (2,),
              "[basis, row]": (2, int(data.hosp_stay_count().max())), "scalar": ()}
    sources = {"[point]": table, "[point, lag]": pipeline, "[band]": inc,
               "[sex, band]": inc, "[basis]": stay, "[basis, row]": stay}
    files = {data.model_point_file, data.locked_pipeline_file, data.mort_table_file,
             data.lapse_table_file, data.incidence_table_file, data.sex_factor_file,
             data.survival_table_file, data.hosp_stay_file}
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
    codes_ = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = sec_model.Projection.refs
    assert [c[0] for c in codes_] == [*TIMINGS, *KINDS], [c[0] for c in codes_]
    for code, value, meaning in codes_:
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
    assert {"point_id", "sex_code", "is_teiki", "is_short_pay", "is_diag_waiver",
            "issue_age", "cycle_months", "duration_mth_init", "omega_age",
            "adv_capped_init", "surv_5y", "mu_ex", "adv_rider"} <= set(names)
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
    derivation from them: ``t`` to ``12 * (omega_age_max + 1 - issue_age_min) +
    future_horizon_mth + 2``, the longest cover issued at the horizon, its month after,
    where C4's full sweep evaluates every cell of ``t``, and the month after that, which the
    two roll-forward residuals read there; ``x`` to ``omega_age_max + 1``, the attained
    ages of cover, at which the incidence band is read; and ``lag`` to ``cycle_months_max
    + 1``, the pipeline's lags, the cohort a full cycle back, which ``unlock_frac(0)``
    reads, among them.  So ``t`` is 1,310, as JPLIB-SEC-PLAN.md §6.7's C list has it.  The
    two 2-D caches of ``t`` share one inner width, the kinds' 10, the wider, since gcc
    refuses two widths of one outer size and MSVC, which builds the Windows leg, accepts
    them (UKLIB-SEC-PLAN.md §6.3, *Record -- M8*); and the codes are dense from 0, ints, as
    the caches index them.  No cell takes a band, a basis or a row, so none has a size.  A
    change to a bound or a size is derived again in the comment and here.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (omega_age_max + 1 - issue_age_min) + future_horizon_mth + 2",
                    "omega_age_max + 1", "cycle_months_max + 1"):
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
                     "x": proj["omega_age_max"] + 1,
                     "lag": proj["cycle_months_max"] + 1}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).add(size[1])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width, sizes["x"], sizes["lag"]) == (1310, 10, 119, 25)


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: a cold ``net_cf`` in the last month of
    the longest cover, a female point issued at 20 and covered to her terminal age, 120
    months on, needs the limit the comment states in the export, and the reports and checks
    the sample runs in ascending ``t`` less, from a script's top level (measured at M12).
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
# twin moved past its cover, a point that holds no pipeline row its label would have to
# match; a timing and a kind past the codes, outside the caches' width, each refused by the
# cell, as Cancer_JP_S's are, ValueError and its message.
NOT_HELD_POINT = 1
NOT_HELD = [
    ("a label with a fraction",
     lambda t: _set("duration_mth", [NOT_HELD_POINT], 924)(t).rename(
         index={NOT_HELD_POINT: 1.5}),
     "result_cf", (), "model_point_table_sec.csv: point_id must be a whole number; [1.5] "
     "is not"),
    ("a label of 2**53", lambda t: _set("duration_mth", [NOT_HELD_POINT], 924)(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"model_point_table_sec.csv: point_id must be below 2**53 in size; [{2 ** 53}] is "
     f"not"),
    ("a timing no cell takes", None, "pols_if_at", (0, 10), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, 10), "invalid kind"),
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
    the codes is refused by the cell, as ``Cancer_JP_S``'s are (:data:`NOT_HELD`), on point
    1: compiled, a code past a cache raises ``IndexError`` instead, which the compiled
    refusal test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[9]).result_cf()) == 897
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# C4's also
#
# The spec's c4_also, _cancer_c4_also, which C4 passes on every compiled comparison, asks
# what the full sweep leaves unasked.  TestTheSplice holds it to what each row takes in
# modelx (test_the_c4_comparisons_ask_every_code_on_every_row), with these.


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _cancer_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that
# (test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _CANCER_CODED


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
    """A stand-in for a point, which records what :func:`_cancer_c4_also` asks of each
    cell of a code, the arguments of each call, over the point's frame; its References and
    its frame are the point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.cells = {name: self._cell(name) for name in _coded_cells(proj)}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (JPLIB-SEC-PLAN.md J2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M11 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of
    the column's own magnitude (``jp_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    Cancer_JP_SEC --check`` runs the same comparison from the command line.
    """
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# Cancer_JP_SEC's fingerprint, frozen from the model as M11 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Cancer_JP_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 924, "months": (0, 230, 461, 692, 923),
        "result_cf": {
            "pols_if": (199.26522210719477, 1.0, (
                1.0, 0.3473186473571318, 0.11684520075472962, 0.0032988494596997253, 0.0)),
            "pols_healthy": (187.74246214867202, 1.0, (
                1.0, 0.32989444841200954, 0.08702361912439076, 0.001716387888437214, 0.0)),
            "pols_cancer": (11.52275995852276, 0.031003206820113007, (
                0.0, 0.01742419894512224, 0.029821581630338857, 0.0015824615712625113,
                0.0)),
            "premiums": (563227.386446016, 3000.0, (
                3000.0, 989.6833452360287, 261.07085737317226, 5.149163665311642, 0.0)),
            "claims_diag": (166041.8752053739, 502.8599625648578, (
                0.0, 241.72666097684578, 360.12204068927457, 12.88365104148834, 0.0)),
            "claims_insitu": (7415.942084317742, 23.977681161708432, (
                0.0, 10.924569717241353, 14.414132163377303, 0.33426854719279686, 0.0)),
            "claims_hosp": (34568.27987556828, 93.00962046033902, (
                0.0, 52.27259683536672, 89.46474489101657, 4.747384713787534, 0.0)),
            "claims_surgery": (19177.126406494037, 51.343878636157285, (
                0.0, 28.906152437820495, 48.102328836524904, 2.414722393192857, 0.0)),
            "claims_treat": (115227.59958522761, 310.0320682011301, (
                0.0, 174.2419894512224, 298.2158163033886, 15.824615712625112, 0.0)),
            "claims_outpatient": (10562.529961979199, 28.419606251770258, (
                0.0, 15.972182366362054, 27.336449827810622, 1.4505897736573021, 0.0)),
            "claims_advanced": (7605.021572625023, 20.462116501274586, (
                0.0, 11.499971303780677, 19.682243876023644, 1.0444246370332575, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (77906.65677077913, 20250.0, (
                20250.0, 104.89969163202288, 42.63468822849524, 1.454188854154375, 0.0)),
            "claim_expenses": (1624.5412942777195, 4.485318636356538, (
                0.0, 2.4068914361267826, 3.8086003769763246, 0.16666478888327663, 0.0)),
            "commissions": (69862.94470751965, 54000.0, (
                54000.0, 29.69050035708086, 7.832125721195167, 0.15447490995934926, 0.0)),
            "net_cf": (53234.8689818538, 71250.0, (
                -71250.0, 317.1421387221587, -650.5423135409108, -35.32582170666256, 0.0)),
        },
        "result_pols": {
            "pols_if": (199.26522210719477, 1.0, (
                1.0, 0.3473186473571318, 0.11684520075472962, 0.0032988494596997253, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (187.74246214867202, 1.0, (
                1.0, 0.32989444841200954, 0.08702361912439076, 0.001716387888437214, 0.0)),
            "pols_locked": (3.3870303658430982, 0.009840893183447892, (
                0.0, 0.005196898238823945, 0.007841313880200073, 0.0002863698528773017,
                0.0)),
            "pols_open": (8.135729592679663, 0.022400936806862896, (
                0.0, 0.012227300706298296, 0.021980267750138786, 0.0012960917183852097,
                0.0)),
            "pols_cancer": (11.52275995852276, 0.031003206820113007, (
                0.0, 0.01742419894512224, 0.029821581630338857, 0.0015824615712625113,
                0.0)),
            "pols_death": (0.2522043081118409, 0.0006507955553799855, (
                7.920115808890404e-05, 0.00031431895272562697, 0.0006247431759420761,
                8.245028796252191e-05, 0.0)),
            "pols_lapse": (0.7477956918881589, 0.00782780032252608, (
                0.00782780032252608, 0.0012620315195841388, 0.00021922892857593898,
                4.242131778959945e-06, 0.0)),
            "diag_first": (0.12536322724197557, 0.0004036283360208246, (
                0.0, 0.0001805901574453543, 0.00025022070193858067, 6.403192449562291e-06,
                0.0)),
            "diag_rep": (0.04067864796339832, 0.00011200468403431448, (
                0.0, 6.113650353149148e-05, 0.00010990133875069394, 6.480458591926049e-06,
                0.0)),
            "insitu_ev": (0.014831884168635482, 4.7955362323416865e-05, (
                0.0, 2.1849139434482705e-05, 2.8828264326754606e-05, 6.685370943855937e-07,
                0.0)),
            "insitu_avail": (852.0048362661278, 1.0, (
                1.0, 0.991700264142105, 0.9443553101292051, 0.8557937766553982,
                0.7815384379285866)),
            "treat_months": (10138.845204772319, 24.639542364787253, (
                0.0, 6.9920444696458475, 9.19844424063225, 16.025140623813215, 0.0)),
            "adv_paid": (60833071.22863388, 147837.25418872244, (
                0.0, 41952.266817875214, 55190.665443793616, 96150.84374287953, 0.0)),
            "inc_rate": (24.282776037178287, 0.04476745024384286, (
                0.0014749039358285714, 0.0065690159375999995, 0.03450383302228571,
                0.04476745024384286, 0.0377954)),
            "mort_rate": (141.66264270000002, 1.0, (
                0.0009500000000000001, 0.006205725, 0.0399374, 0.22862123750000002, 1.0)),
            "lapse_rate": (32.52000000000001, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
        },
    },
    2: {"rows": 1008, "months": (0, 251, 503, 755, 1007),
        "result_cf": {
            "pols_if": (222.383959317621, 1.0, (
                1.0, 0.335546391671462, 0.14233946393857613, 0.013430576404257561, 0.0)),
            "pols_healthy": (211.4825358669695, 1.0, (
                1.0, 0.3170037333021161, 0.12174098020088116, 0.011750824191697347, 0.0)),
            "pols_cancer": (10.901423450651505, 0.022108924245328905, (
                0.0, 0.01854265836934589, 0.020598483737694975, 0.0016797522125602139,
                0.0)),
            "premiums": (549854.5932541207, 2600.0, (
                2600.0, 824.2097065855019, 316.526548522291, 30.552142898413102, 0.0)),
            "claims_diag": (129443.58275442956, 270.4926344539974, (
                0.0, 234.69423665908081, 199.31408285656838, 8.18757452210328, 0.0)),
            "claims_insitu": (10638.746704443267, 23.059088651931123, (
                0.0, 20.011296495025547, 13.923037900169467, 0.08350529296743223, 0.0)),
            "claims_hosp": (32704.270351954514, 66.32677273598671, (
                0.0, 55.627975108037674, 61.795451213084924, 5.039256637680642, 0.0)),
            "claims_surgery": (17600.1086715777, 35.40531111288159, (
                0.0, 30.24318422783351, 32.26714151483228, 2.4629994901917676, 0.0)),
            "claims_treat": (109014.23450651506, 221.08924245328905, (
                0.0, 185.4265836934589, 205.98483737694974, 16.79752212560214, 0.0)),
            "claims_outpatient": (9992.971496430548, 20.266513891551497, (
                0.0, 16.99743683856707, 18.881943426220396, 1.5397728615135295, 0.0)),
            "claims_advanced": (7194.9394774299935, 14.591890001917077, (
                0.0, 12.238154523768287, 13.594999266878684, 1.1086364602897412, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (86670.8655778929, 20250.0, (
                20250.0, 102.35759126449936, 53.51082659342495, 6.222427354519348, 0.0)),
            "claim_expenses": (1381.7506129600831, 2.7793070183613144, (
                0.0, 2.4324438138546496, 2.3535908373896253, 0.14633991236036692, 0.0)),
            "commissions": (62399.47888224477, 46800.0, (
                46800.0, 24.726291197565054, 9.49579645566873, 0.916564286952393, 0.0)),
            "net_cf": (82813.64421824228, 64450.0, (
                -64450.0, 139.454512763811, -294.5951589188961, -11.952456045767532, 0.0)),
        },
        "result_pols": {
            "pols_if": (222.383959317621, 1.0, (
                1.0, 0.335546391671462, 0.14233946393857613, 0.013430576404257561, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (211.4825358669695, 1.0, (
                1.0, 0.3170037333021161, 0.12174098020088116, 0.011750824191697347, 0.0)),
            "pols_locked": (2.7197640369591447, 0.005565562131482076, (
                0.0, 0.004710540059846731, 0.004344016847446328, 0.00018621423379242013,
                0.0)),
            "pols_open": (8.181659413692362, 0.016875673257367805, (
                0.0, 0.013832118309499158, 0.016254466890248648, 0.0014935379787677937,
                0.0)),
            "pols_cancer": (10.901423450651505, 0.022108924245328905, (
                0.0, 0.01854265836934589, 0.020598483737694975, 0.0016797522125602139,
                0.0)),
            "pols_death": (0.19031109678473102, 0.00046190082256175667, (
                3.204418862856606e-05, 0.00017441539184925517, 0.0003036203596801665,
                0.00018987350633146126, 0.0)),
            "pols_lapse": (0.8096889032152703, 0.007828169487105094, (
                0.007828169487105094, 0.0008030823753735715, 0.00030796233922960106,
                2.939058284802561e-05, 0.0)),
            "diag_first": (0.08853528568596775, 0.00019045293237808953, (
                0.0, 0.00016553364511158502, 0.00011804174840532513, 7.198846282643111e-07,
                0.0)),
            "diag_rep": (0.04090829706846181, 8.437836628683903e-05, (
                0.0, 6.91605915474958e-05, 8.127233445124323e-05, 7.4676898938389685e-06,
                0.0)),
            "insitu_ev": (0.010638746704443267, 2.3059088651931123e-05, (
                0.0, 2.0011296495025548e-05, 1.3923037900169467e-05, 8.350529296743223e-08,
                0.0)),
            "insitu_avail": (978.6491468572099, 1.0, (
                1.0, 0.9908983780334183, 0.9668042283220751, 0.9508045978665365,
                0.9506269554250604)),
            "treat_months": (17765.099399144063, 49.96066552622448, (
                0.0, 8.85316197076728, 13.07879823993041, 26.065648588569395, 0.0)),
            "adv_paid": (106590596.39486381, 299763.9931573433, (
                0.0, 53118.9718246038, 78472.78943958273, 156393.89153141525, 0.0)),
            "inc_rate": (4.985881545499714, 0.0121282059141, (
                0.0019149997113000001, 0.0062661840624, 0.011635366977714287,
                0.0007351497561571405, 0.0)),
            "mort_rate": (106.54830015, 1.0, (
                0.00038446250000000003, 0.0017594875, 0.0138342625, 0.1485439875, 1.0)),
            "lapse_rate": (35.04000000000001, 0.09, (
                0.09, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    3: {"rows": 804, "months": (0, 200, 401, 602, 803),
        "result_cf": {
            "pols_if": (173.72020324927288, 1.0, (
                1.0, 0.3660519921683573, 0.09817198305073897, 0.0019419827039312602, 0.0)),
            "pols_healthy": (158.98488201111152, 1.0, (
                1.0, 0.32902874066539484, 0.06594190112481974, 0.0009736760050067793, 0.0)),
            "pols_cancer": (14.735321238161356, 0.04440054109398244, (
                0.0, 0.03702325150296249, 0.03223008192591924, 0.000968306698924481, 0.0)),
            "premiums": (667736.5044466684, 4200.0, (
                4200.0, 1381.9207107946584, 276.9559847242429, 4.089439221028473, 0.0)),
            "claims_diag": (170774.19595464205, 583.7129572842214, (
                0.0, 499.012304727072, 231.58954477759312, 3.5055719804711054, 0.0)),
            "claims_insitu": (1954.1632429444442, 6.765044054502863, (
                0.0, 5.828807144750435, 2.4612016209952214, 0.03167141428999486, 0.0)),
            "claims_hosp": (44205.963714484074, 133.20162328194732, (
                0.0, 111.06975450888747, 96.69024577775771, 2.9049200967734428, 0.0)),
            "claims_surgery": (24615.67132769642, 73.35809323776317, (
                0.0, 63.318333206754325, 50.940125402224574, 1.4627881987955265, 0.0)),
            "claims_treat": (147353.21238161356, 444.0054109398244, (
                0.0, 370.2325150296249, 322.3008192591924, 9.683066989244809, 0.0)),
            "claims_outpatient": (13507.377801647912, 40.70049600281724, (
                0.0, 33.937980544382285, 29.54424176542597, 0.8876144740141076, 0.0)),
            "claims_advanced": (9725.312017186496, 29.30435712202841, (
                0.0, 24.435345991955245, 21.2718540711067, 0.6390824212901575, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (69123.0211815368, 20250.0, (
                20250.0, 107.3061872370982, 34.08261487960293, 0.7984616380889445, 0.0)),
            "claim_expenses": (1872.5367193055172, 5.775917686300778, (
                0.0, 5.100455099808038, 3.295387925307679, 0.07963059929963533, 0.0)),
            "commissions": (94186.63877487507, 75600.0, (
                75600.0, 41.45762132383975, 8.308679541727287, 0.1226831766308542, 0.0)),
            "net_cf": (90418.41133073613, 91650.0, (
                -91650.0, 120.2214059804858, -523.5287302966907, -16.0260517678701, 0.0)),
        },
        "result_pols": {
            "pols_if": (173.72020324927288, 1.0, (
                1.0, 0.3660519921683573, 0.09817198305073897, 0.0019419827039312602, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (158.98488201111152, 1.0, (
                1.0, 0.32902874066539484, 0.06594190112481974, 0.0009736760050067793, 0.0)),
            "pols_locked": (3.487373903607624, 0.011250392397237557, (
                0.0, 0.010601362616472812, 0.005191496613108904, 9.057508458780846e-05,
                0.0)),
            "pols_open": (11.247947334553734, 0.03509955653414851, (
                0.0, 0.02642188888648968, 0.027038585312810334, 0.0008777316143366724,
                0.0)),
            "pols_cancer": (14.735321238161356, 0.04440054109398244, (
                0.0, 0.03702325150296249, 0.03223008192591924, 0.000968306698924481, 0.0)),
            "pols_death": (0.3356835961046185, 0.0009204112310066624, (
                0.00021283020517126605, 0.0006429190937491727, 0.0008460134809626942,
                5.906273965036059e-05, 0.0)),
            "pols_lapse": (0.66431640389538, 0.007826754218175554, (
                0.007826754218175554, 0.0012569746125065406, 0.00016559470804186507,
                2.3948434232851947e-06, 0.0)),
            "diag_first": (0.1651502222873652, 0.0005679094825608057, (
                0.0, 0.0004858013602838272, 0.00021807025212118794, 3.066706173302769e-06,
                0.0)),
            "diag_rep": (0.005623973667276867, 1.7549778267074254e-05, (
                0.0, 1.3210944443244841e-05, 1.3519292656405166e-05, 4.3886580716833625e-07,
                0.0)),
            "insitu_ev": (0.019541632429444445, 6.765044054502863e-05, (
                0.0, 5.828807144750435e-05, 2.4612016209952215e-05, 3.1671414289994866e-07,
                0.0)),
            "insitu_avail": (734.0454863456589, 1.0, (
                1.0, 0.9834700280777823, 0.9251048037234441, 0.8465165614343252,
                0.783585376067902)),
            "treat_months": (9210.191917478493, 24.6647090660537, (
                0.0, 6.393963682983584, 10.531345273184941, 17.11975347477081, 0.0)),
            "adv_paid": (55261151.504870966, 147988.25439632108, (
                0.0, 38363.78209790162, 63188.07163910994, 102718.520848625, 0.0)),
            "inc_rate": (24.03339061331657, 0.04476745024384286, (
                0.0041057283192857145, 0.017717650779128572, 0.03968407008012857, 0.0377954,
                0.0377954)),
            "mort_rate": (141.4775943, 1.0, (
                0.0025509749999999996, 0.011645137500000001, 0.0709319875, 0.2773024, 1.0)),
            "lapse_rate": (28.92000000000001, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
        },
    },
    4: {"rows": 708, "months": (0, 176, 353, 530, 707),
        "result_cf": {
            "pols_if": (168.52532094637553, 1.0, (
                1.0, 0.41174776771087085, 0.12931005141676605, 0.007081068675789098, 0.0)),
            "pols_healthy": (155.41806956378136, 1.0, (
                1.0, 0.3650151392473569, 0.10976058366881591, 0.006426707333170928, 0.0)),
            "pols_cancer": (13.10725138259417, 0.04676779008768123, (
                0.0, 0.04673262846351394, 0.01954946774795012, 0.0006543613426181698, 0.0)),
            "premiums": (746006.7339061506, 4800.0, (
                4800.0, 1752.0726683873131, 526.8508016103164, 30.848195199220452, 0.0)),
            "claims_diag": (84529.48555140883, 334.7885404091938, (
                0.0, 271.6026129457002, 71.6051859100861, 1.4671617357553228, 0.0)),
            "claims_insitu": (3648.132913563351, 20.42210096496082, (
                0.0, 11.05086120470725, 1.8051689982732697, 0.0, 0.0)),
            "claims_hosp": (19660.877073891257, 70.15168513152184, (
                0.0, 70.0989426952709, 29.32420162192518, 0.9815420139272548, 0.0)),
            "claims_surgery": (10724.773332148523, 37.65239420632595, (
                0.0, 37.612150506818566, 14.83247431232774, 0.47713847899241546, 0.0)),
            "claims_treat": (54236.61327252198, 233.83895043840613, (
                0.0, 233.6631423175697, 36.64463382454907, 0.0, 0.0)),
            "claims_outpatient": (6007.4902170223295, 21.435237123520565, (
                0.0, 21.419121379110557, 8.960172717810472, 0.2999156153666612, 0.0)),
            "claims_advanced": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (67338.55746434636, 20250.0, (
                20250.0, 118.32336033545016, 43.14119122369565, 2.7427060311269664, 0.0)),
            "claim_expenses": (1737.4607251974912, 6.105491005485257, (
                0.0, 5.857832632520768, 1.9739969733132088, 0.05556920127118884, 0.0)),
            "commissions": (107129.95604224144, 86400.0, (
                86400.0, 52.56218005161939, 15.80552404830949, 0.9254458559766136, 0.0)),
            "net_cf": (390993.387313809, 101850.0, (
                -101850.0, 929.8824643185458, 302.75825198002616, 23.898716266804026, 0.0)),
        },
        "result_pols": {
            "pols_if": (168.52532094637553, 1.0, (
                1.0, 0.41174776771087085, 0.12931005141676605, 0.007081068675789098, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (155.41806956378136, 1.0, (
                1.0, 0.3650151392473569, 0.10976058366881591, 0.006426707333170928, 0.0)),
            "pols_locked": (3.523929086519316, 0.013540761549831224, (
                0.0, 0.011874562794497695, 0.003166539917315498, 6.749664831604071e-05,
                0.0)),
            "pols_open": (9.583322296074854, 0.03540744375612989, (
                0.0, 0.034858065669016246, 0.016382927830634622, 0.0005868646943021291,
                0.0)),
            "pols_cancer": (13.10725138259417, 0.04676779008768123, (
                0.0, 0.04673262846351394, 0.01954946774795012, 0.0006543613426181698, 0.0)),
            "pols_death": (0.3492592108803379, 0.0011132116521896107, (
                0.0002179694523204434, 0.0006816477330487749, 0.0010566883785233742,
                0.00015914580797463053, 0.0)),
            "pols_lapse": (0.6507407891196624, 0.007826713985988627, (
                0.007826713985988627, 0.001395221096270494, 0.000276100733975475,
                1.5935709990697706e-05, 0.0)),
            "diag_first": (0.12114235962244338, 0.0006695770808183875, (
                0.0, 0.0003689148975463191, 6.12957326669991e-05, 0.0, 0.0)),
            "diag_rep": (0.04791661148037429, 0.00017703721878064947, (
                0.0, 0.00017429032834508123, 8.191463915317311e-05, 2.934323471510646e-06,
                0.0)),
            "insitu_ev": (0.014592531654253402, 8.168840385984328e-05, (
                0.0, 4.4203444818829e-05, 7.2206759930930786e-06, 0.0, 0.0)),
            "insitu_avail": (688.6407656447324, 1.0, (
                1.0, 0.9821325205269908, 0.9655789436009122, 0.9625998536478018,
                0.9625998536478018)),
            "treat_months": (6690.279747729679, 12.000000000000009, (
                0.0, 7.451957456190887, 11.962510862907363, 12.0, 0.0)),
            "adv_paid": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "inc_rate": (3.773771642096571, 0.0121282059141, (
                0.00823200257, 0.0121282059141, 0.0067013928627, 0.0, 0.0)),
            "mort_rate": (106.21912725000001, 1.0, (
                0.0026125, 0.010635675, 0.0826617, 0.23306381250000002, 1.0)),
            "lapse_rate": (26.040000000000003, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
        },
    },
    5: {"rows": 1164, "months": (0, 290, 581, 872, 1163),
        "result_cf": {
            "pols_if": (235.7790172827117, 1.0, (
                1.0, 0.3090613068623113, 0.12063285682276503, 0.007104590025978915, 0.0)),
            "pols_healthy": (229.5448895374959, 1.0, (
                1.0, 0.3062325120803883, 0.10645010902246402, 0.0040096570736821826, 0.0)),
            "pols_cancer": (6.2341277452158135, 0.01644197322820516, (
                0.0, 0.002828794781922982, 0.014182747800301019, 0.0030949329522967327,
                0.0)),
            "premiums": (317964.41774099437, 1500.0, (
                1500.0, 459.34876812058246, 0.0, 0.0, 0.0)),
            "claims_diag": (89485.91759331356, 267.4421779769533, (
                0.0, 46.84687985680531, 206.030151614895, 27.067155382139735, 0.0)),
            "claims_insitu": (3988.03094992536, 12.7863061652008, (
                0.0, 2.2925147248044024, 9.36133124439287, 0.7818601509238635, 0.0)),
            "claims_hosp": (18702.383235647438, 49.325919684615485, (
                0.0, 8.486384345768945, 42.548243400903054, 9.284798856890198, 0.0)),
            "claims_surgery": (10367.60619908251, 27.23146592749871, (
                0.0, 4.858930435575091, 23.678799873644703, 4.763639137061705, 0.0)),
            "claims_treat": (62341.27745215813, 164.41973228205163, (
                0.0, 28.28794781922982, 141.82747800301019, 30.949329522967325, 0.0)),
            "claims_outpatient": (5714.617099781162, 15.071808792521399, (
                0.0, 2.5930618834294004, 13.000852150275936, 2.837021872938672, 0.0)),
            "claims_advanced": (4114.524311842437, 10.851702330615407, (
                0.0, 1.8670045560691682, 9.360613548198673, 2.0426557485158434, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (92108.54535521475, 20250.0, (
                20250.0, 98.10646246090776, 48.621859398749216, 3.6359503387337244, 0.0)),
            "claim_expenses": (876.9428815418098, 2.376107590503195, (
                0.0, 0.433959220402257, 2.0101858080372175, 0.3365876879384831, 0.0)),
            "commissions": (36021.72299106681, 27000.0, (
                27000.0, 13.780463043617473, 0.0, 0.0, 0.0)),
            "net_cf": (-5757.150328579606, 45750.0, (
                -45750.0, 251.79515977397284, -496.43951504210685, -81.69899869810955,
                0.0)),
        },
        "result_pols": {
            "pols_if": (235.7790172827117, 1.0, (
                1.0, 0.3090613068623113, 0.12063285682276503, 0.007104590025978915, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (229.5448895374959, 1.0, (
                1.0, 0.3062325120803883, 0.10645010902246402, 0.0040096570736821826, 0.0)),
            "pols_locked": (1.826114190144133, 0.005234677428070769, (
                0.0, 0.00098714443299584, 0.004410815094991698, 0.000599463196567394, 0.0)),
            "pols_open": (4.408013555071681, 0.01185342129671853, (
                0.0, 0.001841650348927142, 0.00977193270530932, 0.0024954697557293386,
                0.0)),
            "pols_cancer": (6.2341277452158135, 0.01644197322820516, (
                0.0, 0.002828794781922982, 0.014182747800301019, 0.0030949329522967327,
                0.0)),
            "pols_death": (0.14027686596060307, 0.0003465845502451211, (
                4.653586721414804e-05, 5.8204386338211124e-05, 0.0002524577351268979,
                0.0001298281231006953, 0.0)),
            "pols_lapse": (0.8597231340393962, 0.007828056040153656, (
                0.007828056040153656, 0.0007761276045545294, 0.00026913784476360767,
                9.975916879046145e-06, 0.0)),
            "diag_first": (0.06744584981795516, 0.0002154095619747578, (
                0.0, 3.7638628112169604e-05, 0.00015717048808834843, 1.4589806603493043e-05,
                0.0)),
            "diag_rep": (0.022040067775358406, 5.926710648359265e-05, (
                0.0, 9.20825174463571e-06, 4.88596635265466e-05, 1.2477348778646693e-05,
                0.0)),
            "insitu_ev": (0.007976061899850721, 2.5572612330401602e-05, (
                0.0, 4.585029449608805e-06, 1.872266248878574e-05, 1.563720301847727e-06,
                0.0)),
            "insitu_avail": (1091.2791622259265, 1.0, (
                1.0, 0.9985010211145154, 0.9764202459123634, 0.87851606753124,
                0.7809170963234273)),
            "treat_months": (11424.806046469492, 24.610546362536567, (
                0.0, 5.729477766788927, 7.6822601174809915, 13.905268858941827, 0.0)),
            "adv_paid": (68548836.27881694, 147663.27817521812, (
                0.0, 34376.866600733665, 46093.560704886106, 83431.61315365121, 0.0)),
            "inc_rate": (24.3567257088, 0.04476745024384286, (
                4.8153390771428567e-05, 0.0014749039358285714, 0.017717650779128572,
                0.04366400318647143, 0.0377954)),
            "mort_rate": (141.80959454999999, 1.0, (
                0.0005582875, 0.0014103124999999999, 0.0141546875, 0.16572505, 1.0)),
            "lapse_rate": (39.72, 0.09, (
                0.09, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    6: {"rows": 504, "months": (0, 125, 251, 377, 503),
        "result_cf": {
            "pols_if": (92.61713887838685, 1.0, (
                1.0, 0.2998701812717347, 0.029735678040158257, 0.00038729607984619126,
                0.0)),
            "pols_healthy": (77.80187696569398, 1.0, (
                1.0, 0.21848788187952392, 0.01646842658529014, 0.00019134670815844427,
                0.0)),
            "pols_cancer": (14.81526191269285, 0.09192521941368581, (
                0.0, 0.08138229939221076, 0.013267251454868116, 0.00019594937168774702,
                0.0)),
            "premiums": (762458.394263801, 9800.0, (
                9800.0, 2141.1812424193345, 161.39058053584338, 1.875197739952754, 0.0)),
            "claims_diag": (280593.69346956996, 2788.43303415015, (
                0.0, 1080.673658494175, 115.08033795595027, 1.4238017629635622, 0.0)),
            "claims_insitu": (13904.072705417917, 170.09441508315913, (
                0.0, 45.85329940686745, 3.3834399104457455, 0.03151113856771934, 0.0)),
            "claims_hosp": (44445.78573807856, 275.77565824105744, (
                0.0, 244.14689817663228, 39.80175436460435, 0.5878481150632411, 0.0)),
            "claims_surgery": (26054.89355507747, 158.2116811820603, (
                0.0, 133.3555757571716, 20.430775809691976, 0.29584306471963456, 0.0)),
            "claims_treat": (148152.61912692848, 919.2521941368581, (
                0.0, 813.8229939221076, 132.67251454868116, 1.9594937168774702, 0.0)),
            "claims_outpatient": (13580.656753301779, 84.26478446254534, (
                0.0, 74.60044110952653, 12.16164716696244, 0.17962025738043477, 0.0)),
            "claims_advanced": (9778.07286237728, 60.67064481303264, (
                0.0, 53.7123175988591, 8.756385960212956, 0.12932658531391303, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (44538.72623937262, 20250.0, (
                20250.0, 82.81080924595669, 9.070794543925148, 0.1318091917861773, 0.0)),
            "claim_expenses": (2467.963063945332, 15.678675353811165, (
                0.0, 10.948294998552722, 1.438439304813466, 0.019680955930979193, 0.0)),
            "commissions": (195964.3296987421, 176400.0, (
                176400.0, 64.23543727258003, 4.841717416075301, 0.05625593219858262, 0.0)),
            "net_cf": (-17022.418949010524, 186850.0, (
                -186850.0, -462.97848356309476, -186.2472264455195, -2.9399929808489604,
                0.0)),
        },
        "result_pols": {
            "pols_if": (92.61713887838685, 1.0, (
                1.0, 0.2998701812717347, 0.029735678040158257, 0.00038729607984619126,
                0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (77.80187696569398, 1.0, (
                1.0, 0.21848788187952392, 0.01646842658529014, 0.00019134670815844427,
                0.0)),
            "pols_locked": (5.487231399702554, 0.04934750099256746, (
                0.0, 0.02272783259884581, 0.00253867499286732, 3.1722775320562294e-05,
                0.0)),
            "pols_open": (9.328030512990296, 0.061512495692209485, (
                0.0, 0.058654466793364946, 0.010728576462000795, 0.00016422659636718473,
                0.0)),
            "pols_cancer": (14.81526191269285, 0.09192521941368581, (
                0.0, 0.08138229939221076, 0.013267251454868116, 0.00019594937168774702,
                0.0)),
            "pols_death": (0.619013854694818, 0.003276738223878091, (
                0.0023659629385472947, 0.0029386969904463952, 0.00065068486894844,
                1.798901515520729e-05, 0.0)),
            "pols_lapse": (0.38098614530518227, 0.0078098985900855265, (
                0.0078098985900855265, 0.0008272736229006873, 4.0821923942241516e-05,
                4.62877360893353e-07, 0.0)),
            "diag_first": (0.2339535409046185, 0.00278843303415015, (
                0.0, 0.0007874013245273503, 6.143745564594628e-05, 6.026687811276388e-07,
                0.0)),
            "diag_rep": (0.04664015256495148, 0.0003075624784610474, (
                0.0, 0.00029327233396682476, 5.364288231000398e-05, 8.211329818359236e-07,
                0.0)),
            "insitu_ev": (0.02780814541083583, 0.0003401888301663183, (
                0.0, 9.17065988137349e-05, 6.766879820891491e-06, 6.302227713543868e-08,
                0.0)),
            "insitu_avail": (456.3919642035606, 1.0, (
                1.0, 0.9546509632183844, 0.9028080257707405, 0.8571475050146233,
                0.8166289334702002)),
            "treat_months": (5635.021766261346, 22.450382990622014, (
                0.0, 5.7934794575613955, 11.629553819942222, 17.622950553958287, 0.0)),
            "adv_paid": (33810130.59756805, 134702.29794373122, (
                0.0, 34760.876745368405, 69777.32291965348, 105737.70332374967, 0.0)),
            "inc_rate": (20.062207420201716, 0.04476745024384286, (
                0.03450383302228571, 0.0432464071373, 0.04476745024384286, 0.0377954,
                0.0377954)),
            "mort_rate": (138.44386064999998, 1.0, (
                0.028024999999999998, 0.088875, 0.2010135, 0.40796951249999996, 1.0)),
            "lapse_rate": (19.920000000000005, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
        },
    },
    7: {"rows": 888, "months": (0, 221, 443, 665, 887),
        "result_cf": {
            "pols_if": (200.87120763350532, 1.0, (
                1.0, 0.35707603713647185, 0.14091319446296777, 0.010281010519041024, 0.0)),
            "pols_healthy": (191.4166928703877, 1.0, (
                1.0, 0.3361150901717157, 0.12451774856256638, 0.009653208320318655, 0.0)),
            "pols_cancer": (9.45451476311763, 0.02265467217880229, (
                0.0, 0.020960946964756158, 0.016395445900401387, 0.0006278021987223693,
                0.0)),
            "premiums": (682962.105953918, 3400.0, (
                3400.0, 1214.0585262640043, 479.1048611740904, 34.955435764739484, 0.0)),
            "claims_diag": (139988.236735675, 348.89459989006656, (
                0.0, 303.49847661814755, 163.19580522467842, 2.7745976521697546, 0.0)),
            "claims_insitu": (6423.094139104601, 20.491340872163953, (
                0.0, 13.88795303562337, 5.793619385300473, 0.0, 0.0)),
            "claims_hosp": (28363.54428935289, 67.96401653640687, (
                0.0, 62.882840894268476, 49.18633770120416, 1.8834065961671078, 0.0)),
            "claims_surgery": (15843.224154060013, 37.429462187074236, (
                0.0, 35.012192628335534, 25.763983474714834, 0.9155448731367885, 0.0)),
            "claims_treat": (94545.1476311763, 226.5467217880229, (
                0.0, 209.60946964756158, 163.95445900401387, 6.278021987223693, 0.0)),
            "claims_outpatient": (8666.638532857827, 20.76678283056877, (
                0.0, 19.214201384359814, 15.029158742034605, 0.5754853488288386, 0.0)),
            "claims_advanced": (6239.9797436576355, 14.952083638009512, (
                0.0, 13.834224996739064, 10.820994294264915, 0.41434945115676375, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (78606.42029738353, 20250.0, (
                20250.0, 106.77890011224717, 50.40354995844608, 4.4427448305721295, 0.0)),
            "claim_expenses": (1355.0792977642727, 3.1817112894271675, (
                0.0, 2.9664310987442315, 1.8986305887514836, 0.05311062568099686, 0.0)),
            "commissions": (80516.66038199195, 61200.0, (
                61200.0, 36.42175578792013, 14.373145835222711, 1.0486630729421844, 0.0)),
            "net_cf": (222414.08075089395, 78050.0, (
                -78050.0, 409.9520800600573, -21.31482303454117, 16.569511326861228, 0.0)),
        },
        "result_pols": {
            "pols_if": (200.87120763350532, 1.0, (
                1.0, 0.35707603713647185, 0.14091319446296777, 0.010281010519041024, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (191.4166928703877, 1.0, (
                1.0, 0.3361150901717157, 0.12451774856256638, 0.009653208320318655, 0.0)),
            "pols_locked": (2.8286660875574494, 0.006784398813237585, (
                0.0, 0.006376256409615749, 0.003474355021674692, 7.288266828841839e-05,
                0.0)),
            "pols_open": (6.62584867556018, 0.016349985405758036, (
                0.0, 0.014584690555140408, 0.012921090878726693, 0.000554919530433951,
                0.0)),
            "pols_cancer": (9.45451476311763, 0.02265467217880229, (
                0.0, 0.020960946964756158, 0.016395445900401387, 0.0006278021987223693,
                0.0)),
            "pols_death": (0.21660042149891756, 0.0005870692587794533, (
                6.6531631787492e-05, 0.00024173943429810002, 0.00043516319411950565,
                0.0001729359447981568, 0.0)),
            "pols_lapse": (0.7833995785010827, 0.007827899504903507, (
                0.007827899504903507, 0.0013665479761721816, 0.0003561186384426007,
                2.5624460437992252e-05, 0.0)),
            "diag_first": (0.1068589933578741, 0.0003359236208551467, (
                0.0, 0.00023057502384244547, 9.859035083104494e-05, 0.0, 0.0)),
            "diag_rep": (0.033129243377800904, 8.174992702879018e-05, (
                0.0, 7.292345277570204e-05, 6.460545439363347e-05, 2.7745976521697548e-06,
                0.0)),
            "insitu_ev": (0.012846188278209204, 4.09826817443279e-05, (
                0.0, 2.7775906071246742e-05, 1.1587238770600947e-05, 0.0, 0.0)),
            "insitu_avail": (861.3995888227748, 1.0, (
                1.0, 0.9874068641332888, 0.9633535753909871, 0.953505442990789,
                0.953505442990789)),
            "treat_months": (13761.759212094286, 44.74582279552241, (
                0.0, 7.110532739128812, 11.38530701978761, 23.54582279552208, 0.0)),
            "adv_paid": (82570555.27256541, 268474.9367731317, (
                0.0, 42663.196434773, 68311.84211872582, 141274.93677313183, 0.0)),
            "inc_rate": (4.695139798971429, 0.0121282059141, (
                0.0041280802048, 0.00823200257, 0.009501329919871427, 0.0, 0.0)),
            "mort_rate": (106.48379430000001, 1.0, (
                0.0007980875, 0.0033543125, 0.0273315375, 0.180174, 1.0)),
            "lapse_rate": (31.44000000000001, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
        },
    },
    8: {"rows": 744, "months": (0, 185, 371, 557, 743),
        "result_cf": {
            "pols_if": (159.25382802620868, 1.0, (
                1.0, 0.3696134765998187, 0.08464082750821078, 0.0014349762323318288, 0.0)),
            "pols_healthy": (142.90184891047568, 1.0, (
                1.0, 0.3193295196257517, 0.05395619717903987, 0.0007120363097938973, 0.0)),
            "pols_cancer": (16.351979115732988, 0.05486611316380849, (
                0.0, 0.05028395697406703, 0.030684630329170903, 0.0007229399225379314,
                0.0)),
            "premiums": (467718.6322685896, 5600.0, (
                5600.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag": (245091.67345525656, 914.5124579644985, (
                0.0, 889.4567961725737, 314.1517142361303, 5.26175790162449, 0.0)),
            "claims_insitu": (11136.988207888091, 44.295023380669434, (
                0.0, 42.60164960223173, 10.864769972069736, 0.11543614341986287, 0.0)),
            "claims_hosp": (49055.93734719897, 164.59833949142546, (
                0.0, 150.8518709222011, 92.05389098751272, 2.1688197676137944, 0.0)),
            "claims_surgery": (27410.47243696813, 90.47020701359885, (
                0.0, 86.96329845989524, 48.22514562110321, 1.0912269529288394, 0.0)),
            "claims_treat": (163519.7911573299, 548.6611316380848, (
                0.0, 502.83956974067036, 306.84630329170903, 7.229399225379314, 0.0)),
            "claims_outpatient": (14989.31418942191, 50.293937066824455, (
                0.0, 46.093627226228115, 28.127577801739996, 0.6626949289931038, 0.0)),
            "claims_advanced": (10792.306216383773, 36.211634688113605, (
                0.0, 33.18741160288424, 20.251856017252795, 0.4771403488750347, 0.0)),
            "claims_discharge": (20439.973894666236, 68.5826414547606, (
                0.0, 62.854946217583795, 38.35578791146363, 0.9036749031724143, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (64422.12145146305, 20250.0, (
                20250.0, 107.27744295469124, 28.520761887455375, 0.5669802231692741, 0.0)),
            "claim_expenses": (2358.8269440884756, 8.072050352923945, (
                0.0, 8.016047787764375, 3.597195666474531, 0.0726468961009418, 0.0)),
            "commissions": (112906.85502853824, 100800.0, (
                100800.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-254405.6280606137, 115450.0, (
                -115450.0, -1930.142660686724, -890.9950033929113, -18.54977729127707,
                0.0)),
        },
        "result_pols": {
            "pols_if": (159.25382802620868, 1.0, (
                1.0, 0.3696134765998187, 0.08464082750821078, 0.0014349762323318288, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (142.90184891047568, 1.0, (
                1.0, 0.3193295196257517, 0.05395619717903987, 0.0007120363097938973, 0.0)),
            "pols_locked": (4.9758156865379854, 0.01771010552847801, (
                0.0, 0.015271237661655925, 0.006744481995031444, 0.00011911662793277123,
                0.0)),
            "pols_open": (11.376163429195005, 0.0397731888663168, (
                0.0, 0.03501271931241111, 0.02394014833413946, 0.0006038232946051601, 0.0)),
            "pols_cancer": (16.351979115732988, 0.05486611316380849, (
                0.0, 0.05028395697406703, 0.030684630329170903, 0.0007229399225379314,
                0.0)),
            "pols_death": (0.3858354608235531, 0.0011191101324865755, (
                0.0003490202460462166, 0.0009225348296054586, 0.0008876354607595748,
                4.668968831496507e-05, 0.0)),
            "pols_lapse": (0.6141645391764468, 0.007825688065289124, (
                0.007825688065289124, 0.0012184188021621383, 0.00013523563835612373,
                1.747551065888208e-06, 0.0)),
            "diag_first": (0.18821085630928155, 0.0007417765178971953, (
                0.0, 0.0007143931996105181, 0.000194450972565433, 2.242641428598689e-06,
                0.0)),
            "diag_rep": (0.056880817145975024, 0.00019886594433158399, (
                0.0, 0.00017506359656205555, 0.0001197007416706973, 3.0191164730258006e-06,
                0.0)),
            "insitu_ev": (0.02227397641577618, 8.859004676133886e-05, (
                0.0, 8.520329920446347e-05, 2.172953994413947e-05, 2.3087228683972574e-07,
                0.0)),
            "insitu_avail": (675.8528931310318, 1.0, (
                1.0, 0.9775956696928209, 0.9159685899166673, 0.8438245051732164,
                0.7856093858204344)),
            "treat_months": (8712.245211324884, 24.672786892997294, (
                0.0, 6.395610275777414, 11.246519680328278, 17.775962290491638, 0.0)),
            "adv_paid": (52273471.26794925, 148036.72135798252, (
                0.0, 38373.66165466458, 67479.1180819699, 106655.7737429498, 0.0)),
            "inc_rate": (23.78704691415943, 0.04476745024384286, (
                0.0065690159375999995, 0.0268459940859, 0.0432464071373, 0.0377954,
                0.0377954)),
            "mort_rate": (141.28927994999998, 1.0, (
                0.0041802125, 0.0172050625, 0.088875, 0.2957326625, 1.0)),
            "lapse_rate": (27.120000000000005, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
        },
    },
    9: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (187.77356850284056, 0.9091365238169161, (
                0.9091365238169161, 0.3333710983949312, 0.11186204345451548,
                0.0030455161886929786, 0.0)),
            "pols_healthy": (176.25494119466296, 0.9081303286329424, (
                0.9081303286329424, 0.3156528045485376, 0.08254097209847147,
                0.0015785401808301185, 0.0)),
            "pols_cancer": (11.518627308177551, 0.03100320682011311, (
                0.001006195183973723, 0.017718293846393583, 0.029321071356043997,
                0.0014669760078628604, 0.0)),
            "premiums": (528764.8235839889, 2724.3909858988272, (
                2724.3909858988272, 946.9584136456128, 247.62291629541443,
                4.735620542490356, 0.0)),
            "claims_diag": (164995.77753443067, 502.85996256485976, (
                111.61708299550175, 235.97769611190571, 346.22378784082474,
                11.901091112858461, 0.0)),
            "claims_insitu": (7352.133902244828, 23.977681161708542, (
                6.8077232663285665, 10.446671488176612, 13.642900249253723,
                0.30700297908654584, 0.0)),
            "claims_hosp": (34555.88192453266, 93.00962046033933, (
                3.018585551921169, 53.15488153918075, 87.96321406813199, 4.400928023588581,
                0.0)),
            "claims_surgery": (19150.681006477273, 51.34387863615747, (
                3.6458394218534873, 29.182113402207154, 47.12562380732535,
                2.2375809647743656, 0.0)),
            "claims_treat": (115186.27308177552, 310.0320682011311, (
                10.061951839737231, 177.18293846393584, 293.21071356043996,
                14.669760078628604, 0.0)),
            "claims_outpatient": (10558.741699162758, 28.419606251770354, (
                0.9223455853092463, 16.24176935919412, 26.877648743040332,
                1.3447280072076222, 0.0)),
            "claims_advanced": (7602.294023397184, 20.462116501274654, (
                0.6640888214226572, 11.694073938619765, 19.351907094989038,
                0.9682041651894878, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (54488.85482147583, 227.28413095422903, (
                227.28413095422903, 99.69024945299694, 40.41230176048014,
                1.3292230166934558, 0.0)),
            "claim_expenses": (1618.4144334556986, 4.485318636356553, (
                0.689049846639152, 2.3917485608408935, 3.700114901449411,
                0.15426148584658655, 0.0)),
            "commissions": (15862.944707519668, 81.73172957696481, (
                81.73172957696481, 28.408752409368383, 7.428687488862432,
                0.14206861627471065, 0.0)),
            "net_cf": (97392.82644951693, 2277.94845803892, (
                2277.94845803892, 282.5875189191867, -638.3139832193827, -32.71922790765807,
                0.0)),
        },
        "result_pols": {
            "pols_if": (187.77356850284056, 0.9091365238169161, (
                0.9091365238169161, 0.3333710983949312, 0.11186204345451548,
                0.0030455161886929786, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (176.25494119466296, 0.9081303286329424, (
                0.9081303286329424, 0.3156528045485376, 0.08254097209847147,
                0.0015785401808301185, 0.0)),
            "pols_locked": (3.382897715497874, 0.009840893183447925, (
                0.001006195183973723, 0.005081559687803795, 0.00754264576759245,
                0.00026454476867815267, 0.0)),
            "pols_open": (8.135729592679677, 0.02240093680686297, (
                0.0, 0.012636734158589787, 0.021778425588451545, 0.0012024312391847077,
                0.0)),
            "pols_cancer": (11.518627308177551, 0.03100320682011311, (
                0.001006195183973723, 0.017718293846393583, 0.029321071356043997,
                0.0014669760078628604, 0.0)),
            "pols_death": (0.2512546635138906, 0.0006507955553799866, (
                8.800767427561155e-05, 0.0003092677779778411, 0.0006039449570821305,
                7.61634649181115e-05, 0.0)),
            "pols_lapse": (0.6578818603030266, 0.005474245900569029, (
                0.005474245900569029, 0.0012075492343171057, 0.00020793629429384015,
                3.9014348158572314e-06, 0.0)),
            "diag_first": (0.1243171295710323, 0.0004036283360208264, (
                0.00011161708299550175, 0.00017279402531895677, 0.00023733165989856696,
                5.888934916934921e-06, 0.0)),
            "diag_rep": (0.04067864796339839, 0.00011200468403431486, (
                0.0, 6.318367079294893e-05, 0.00010889212794225774, 6.012156195923539e-06,
                0.0)),
            "insitu_ev": (0.014704267804489657, 4.795536232341708e-05, (
                1.3615446532657132e-05, 2.0893342976353225e-05, 2.7285800498507443e-05,
                6.140059581730917e-07, 0.0)),
            "insitu_avail": (840.0053760620816, 0.9998650543840351, (
                0.9998650543840351, 0.991104347075196, 0.9423694358450521,
                0.8546258013919019, 0.7815384379285866)),
            "treat_months": (10137.444671551933, 24.639542364787285, (
                0.4002176409593126, 7.244919104285032, 9.338303363599165,
                16.130278373033903, 0.0)),
            "adv_paid": (60824668.029311575, 147837.2541887224, (
                2401.305845755875, 43469.51462571036, 56029.82018159515, 96781.67023820383,
                0.0)),
            "inc_rate": (24.265077189948343, 0.04476745024384286, (
                0.0014749039358285714, 0.0065690159375999995, 0.03450383302228571,
                0.04476745024384286, 0.0377954)),
            "mort_rate": (141.6512427, 1.0, (
                0.0010486249999999999, 0.006205725, 0.0399374, 0.22862123750000002, 1.0)),
            "lapse_rate": (31.440000000000012, 0.07, (
                0.07, 0.045, 0.03, 0.03, 0.03)),
        },
    },
    10: {"rows": 897, "months": (0, 224, 448, 672, 896),
        "result_cf": {
            "pols_if": (174.7032202430778, 0.8313573623826015, (
                0.8313573623826015, 0.319659694073026, 0.10519157597610666,
                0.0027240288255465936, 0.0)),
            "pols_healthy": (163.2098456272256, 0.8289550214321418, (
                0.8289550214321418, 0.30050897343445987, 0.0766870377153483,
                0.0014048043831742054, 0.0)),
            "pols_cancer": (11.493374615852181, 0.03100320682011305, (
                0.0024023409504596617, 0.019150720638566134, 0.028504538260758366,
                0.0013192244423723882, 0.0)),
            "premiums": (489629.5368816769, 2486.8650642964253, (
                2486.8650642964253, 901.5269203033796, 230.06111314604487,
                4.214413149522616, 0.0)),
            "claims_diag": (163392.42230145782, 502.85996256485925, (
                102.3840888455818, 339.3979262349819, 327.32622234004765,
                10.652797260257302, 0.0)),
            "claims_insitu": (7254.352525693768, 23.977681161708507, (
                6.2127946123677775, 16.553862282854293, 12.639797230673116,
                0.27271684913341104, 0.0)),
            "claims_hosp": (34480.12384755654, 93.00962046033915, (
                7.207022851378985, 57.4521619156984, 85.5136147822751, 3.9576733271171647,
                0.0)),
            "claims_surgery": (19082.564123006436, 51.34387863615739, (
                5.4915081620446955, 33.225370195088985, 45.61385341075467,
                2.011138370182424, 0.0)),
            "claims_treat": (114933.7461585218, 310.03206820113047, (
                24.023409504596618, 191.50720638566133, 285.04538260758363,
                13.192244423723881, 0.0)),
            "claims_outpatient": (10535.593397864499, 28.419606251770297, (
                2.20214587125469, 17.554827252018956, 26.129160072361838,
                1.2092890721746894, 0.0)),
            "claims_advanced": (7585.627246462439, 20.46211650127461, (
                1.5855450273033767, 12.639475621453649, 18.81299525210052,
                0.8706881319657762, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (50584.21542224798, 207.83934059565038, (
                207.83934059565038, 95.59003403605543, 38.00246785886242,
                1.1889090678604812, 0.0)),
            "claim_expenses": (1607.8415502549883, 4.485318636356549, (
                0.7241946997553156, 3.059448293913836, 3.5445627253043672,
                0.13844268244089486, 0.0)),
            "commissions": (14688.886106450305, 74.60595192889275, (
                74.60595192889275, 27.045807609101388, 6.901833394381346,
                0.12643239448567847, 0.0)),
            "net_cf": (65484.16420216026, 2054.589062197599, (
                2054.589062197599, 107.50080047655138, -619.4687765282997,
                -29.405918429819092, 0.0)),
        },
        "result_pols": {
            "pols_if": (174.7032202430778, 0.8313573623826015, (
                0.8313573623826015, 0.319659694073026, 0.10519157597610666,
                0.0027240288255465936, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (163.2098456272256, 0.8289550214321418, (
                0.8289550214321418, 0.30050897343445987, 0.0766870377153483,
                0.0014048043831742054, 0.0)),
            "pols_locked": (3.3576450231725095, 0.009840893183447906, (
                0.0023026735769286944, 0.006103993205776493, 0.0071392395311505735,
                0.0002368234957556549, 0.0)),
            "pols_open": (8.13572959267967, 0.022400936806862934, (
                9.966737353096745e-05, 0.01304672743278964, 0.021365298729607792,
                0.0010824009466167334, 0.0)),
            "pols_cancer": (11.493374615852181, 0.03100320682011305, (
                0.0024023409504596617, 0.019150720638566134, 0.028504538260758366,
                0.0013192244423723882, 0.0)),
            "pols_death": (0.2498842673492323, 0.0006507955553799866, (
                9.933043168615638e-05, 0.00033110585816824734, 0.0006205531388962225,
                7.257589828875516e-05, 0.0)),
            "pols_lapse": (0.5814730950333696, 0.0042623909113908755, (
                0.0042623909113908755, 0.0007606739998398985, 0.00019310499646032112,
                3.466287250995402e-06, 0.0)),
            "diag_first": (0.12271377433805947, 0.00040362833602082586, (
                0.00010188575197792697, 0.0002741642890710337, 0.0002204997286920087,
                5.240792527173634e-06, 0.0)),
            "diag_rep": (0.04067864796339836, 0.00011200468403431466, (
                4.983368676548373e-07, 6.52336371639482e-05, 0.00010682649364803897,
                5.4120047330836675e-06, 0.0)),
            "insitu_ev": (0.014508705051387539, 4.7955362323417014e-05, (
                1.2425589224735556e-05, 3.3107724565708586e-05, 2.527959446134623e-05,
                5.454336982668221e-07, 0.0)),
            "insitu_avail": (825.0089743915197, 0.9996401854902561, (
                0.9996401854902561, 0.989825452620821, 0.9397280980612926,
                0.8530709802762599, 0.7815384379285866)),
            "treat_months": (10126.2106545608, 24.639542364787275, (
                1.1457491947354033, 7.164144602733629, 9.53854596840091, 16.270880432791106,
                0.0)),
            "adv_paid": (60757263.92736481, 147837.25418872226, (
                6874.495168412419, 42984.867616401905, 57231.27581040567, 97625.28259674697,
                0.0)),
            "inc_rate": (24.242953630910915, 0.04476745024384286, (
                0.0014749039358285714, 0.010947997429999998, 0.03450383302228571,
                0.04476745024384286, 0.0377954)),
            "mort_rate": (141.63518669999996, 1.0, (
                0.0011575, 0.006849999999999999, 0.044942562500000005, 0.24381603750000003,
                1.0)),
            "lapse_rate": (30.42000000000001, 0.06, (
                0.06, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    11: {"rows": 873, "months": (0, 218, 436, 654, 872),
        "result_cf": {
            "pols_if": (155.8747891202537, 0.7383832156244619, (
                0.7383832156244619, 0.30008809413519966, 0.09546408694310227,
                0.002298343367113608, 0.0)),
            "pols_healthy": (144.45960395553254, 0.7342985820919374, (
                0.7342985820919374, 0.27918673068168387, 0.06818704550980767,
                0.0011764572366187792, 0.0)),
            "pols_cancer": (11.41518516472114, 0.03100320682011303, (
                0.004084633532524424, 0.020901363453515776, 0.0272770414332946,
                0.0011218861304948288, 0.0)),
            "premiums": (433378.8118665976, 2202.895746275812, (
                2202.895746275812, 837.5601920450516, 204.561136529423, 3.5293717098563375,
                0.0)),
            "claims_diag": (160959.74653255893, 502.8599625648587, (
                100.04932564314929, 324.44900069038164, 328.1767801236654,
                8.997931517903355, 0.0)),
            "claims_insitu": (7113.848231601022, 23.97768116170848, (
                5.50138990215363, 15.348520399328397, 12.867087249662935,
                0.22776448958851117, 0.0)),
            "claims_hosp": (34245.55549416342, 93.0096204603391, (
                12.25390059757327, 62.704090360547326, 81.8311242998838, 3.3656583914844864,
                0.0)),
            "claims_surgery": (18923.57646599732, 51.343878636157356, (
                7.717202003620612, 35.39268156416225, 43.89648667678009, 1.708968576973282,
                0.0)),
            "claims_treat": (114151.8516472114, 310.0320682011303, (
                40.84633532524424, 209.01363453515776, 272.770414332946, 11.218861304948287,
                0.0)),
            "claims_outpatient": (10463.919734327714, 28.419606251770283, (
                3.7442474048140553, 19.159583165722797, 25.00395464718672,
                1.0283956196202597, 0.0)),
            "claims_advanced": (7534.022208715953, 20.4621165012746, (
                2.6958581314661196, 13.794899879320413, 18.002847345974438,
                0.740444846126587, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (44950.76213306197, 184.59580390611546, (
                184.59580390611546, 89.73740407086035, 34.14675888806584,
                0.9833522248348253, 0.0)),
            "claim_expenses": (1589.3862877738761, 4.485318636356544, (
                0.8105501230200591, 3.0820654232899285, 3.474369862695869,
                0.11738518564132869, 0.0)),
            "commissions": (13001.364355997928, 66.08687238827436, (
                66.08687238827436, 25.126805761351548, 6.13683409588269,
                0.10588115129569012, 0.0)),
            "net_cf": (20444.778775188148, 1778.5942608503813, (
                1778.5942608503813, 39.75150619492925, -621.7455209933208,
                -24.965271598560275, 0.0)),
        },
        "result_pols": {
            "pols_if": (155.8747891202537, 0.7383832156244619, (
                0.7383832156244619, 0.30008809413519966, 0.09546408694310227,
                0.002298343367113608, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (144.45960395553254, 0.7342985820919374, (
                0.7342985820919374, 0.27918673068168387, 0.06818704550980767,
                0.0011764572366187792, 0.0)),
            "pols_locked": (3.305077305165941, 0.009840893183447904, (
                0.0021250995505735313, 0.006953823481992386, 0.00674067695136358,
                0.0002000830069864924, 0.0)),
            "pols_open": (8.1101078595552, 0.022400936806862927, (
                0.0019595339819508924, 0.01394753997152339, 0.02053636448193102,
                0.0009218031235083364, 0.0)),
            "pols_cancer": (11.41518516472114, 0.03100320682011303, (
                0.004084633532524424, 0.020901363453515776, 0.0272770414332946,
                0.0011218861304948288, 0.0)),
            "pols_death": (0.24731328327009977, 0.0006507955553799857, (
                0.00011867120089131707, 0.00036569909871054704, 0.0006208221188317214,
                6.129987727283035e-05, 0.0)),
            "pols_lapse": (0.491069932354362, 0.0031312642919515306, (
                0.0031312642919515306, 0.0007066244462515482, 0.00017154232532418277,
                2.902851649294194e-06, 0.0)),
            "diag_first": (0.1204092072347829, 0.0004036283360208255, (
                9.025165573339483e-05, 0.0002547113008327647, 0.00022549495771401033,
                4.388915900361672e-06, 0.0)),
            "diag_rep": (0.040550539297776, 0.00011200468403431464, (
                9.797669909754461e-06, 6.973769985761694e-05, 0.00010268182240965511,
                4.6090156175416814e-06, 0.0)),
            "insitu_ev": (0.014227696463202044, 4.795536232341697e-05, (
                1.1002779804307259e-05, 3.069704079865679e-05, 2.5734174499325872e-05,
                4.555289791770223e-07, 0.0)),
            "insitu_avail": (801.021746576188, 0.9992805004469935, (
                0.9992805004469935, 0.9878442287049631, 0.935434914777013,
                0.8507440507819363, 0.7815384379285866)),
            "treat_months": (10085.219333719871, 24.63954236478727, (
                2.313038342741139, 7.251174188258095, 9.79196416492516, 16.48261554470666,
                0.0)),
            "adv_paid": (60511316.0023192, 147837.2541887223, (
                13878.230056446828, 43507.045129548686, 58751.78498955112, 98895.6932682402,
                0.0)),
            "inc_rate": (24.20755593645103, 0.04476745024384286, (
                0.0014749039358285714, 0.010947997429999998, 0.03968407008012857,
                0.04476745024384286, 0.0377954)),
            "mort_rate": (141.60520616249997, 1.0, (
                0.0014103124999999999, 0.0081455625, 0.050575, 0.24381603750000003, 1.0)),
            "lapse_rate": (29.070000000000007, 0.05, (
                0.05, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    12: {"rows": 502, "months": (0, 125, 250, 375, 501),
        "result_cf": {
            "pols_if": (90.62731473991545, 0.9797518251005842, (
                0.9797518251005842, 0.2923834605918849, 0.029044171247267554,
                0.0003872960798461911, 0.0)),
            "pols_healthy": (75.81205282722259, 0.9797518251005842, (
                0.9797518251005842, 0.21194425228900116, 0.016062192321792172,
                0.00019134670815844422, 0.0)),
            "pols_cancer": (14.81526191269285, 0.0919252194136858, (
                0.0, 0.08043920830288377, 0.012981978925475384, 0.00019594937168774688,
                0.0)),
            "premiums": (742958.1177067814, 9601.567885985725, (
                9601.567885985725, 2077.0536724322114, 157.40948475356328,
                1.8751977399527533, 0.0)),
            "claims_diag": (280593.69346956996, 2788.43303415015, (
                0.0, 1054.4149821503177, 112.42675769350485, 1.423801762963562, 0.0)),
            "claims_insitu": (13904.072705417911, 170.09441508315916, (
                0.0, 44.440905783190786, 3.298477101436514, 0.03151113856771933, 0.0)),
            "claims_hosp": (44445.78573807855, 275.7756582410574, (
                0.0, 241.3176249086513, 38.94593677642615, 0.5878481150632406, 0.0)),
            "claims_surgery": (26054.893555077473, 158.21168118206023, (
                0.0, 131.52826862565988, 19.987565272111283, 0.2958430647196344, 0.0)),
            "claims_treat": (148152.6191269285, 919.252194136858, (
                0.0, 804.3920830288378, 129.81978925475383, 1.9594937168774689, 0.0)),
            "claims_outpatient": (13580.656753301782, 84.26478446254532, (
                0.0, 73.73594094431013, 11.900147348352435, 0.17962025738043466, 0.0)),
            "claims_advanced": (9778.072862377281, 60.670644813032624, (
                0.0, 53.089877479903286, 8.568106090813753, 0.12932658531391295, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (24003.435006116677, 244.93795627514606, (
                244.93795627514606, 80.74330991852277, 8.859852118614748,
                0.13180919178617725, 0.0)),
            "claim_expenses": (2467.9630639453317, 15.678675353811155, (
                0.0, 10.743934487513734, 1.4064922423241009, 0.019680955930979183, 0.0)),
            "commissions": (19564.32969874214, 253.38973121102435, (
                0.0, 62.31161017296634, 4.722284542606898, 0.056255932198582596, 0.0)),
            "net_cf": (160412.59572722582, 9356.62992971058, (
                9356.62992971058, -479.6648650676623, -182.5259236873813,
                -2.9399929808489587, 0.0)),
        },
        "result_pols": {
            "pols_if": (90.62731473991545, 0.9797518251005842, (
                0.9797518251005842, 0.2923834605918849, 0.029044171247267554,
                0.0003872960798461911, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (75.81205282722259, 0.9797518251005842, (
                0.9797518251005842, 0.21194425228900116, 0.016062192321792172,
                0.00019134670815844422, 0.0)),
            "pols_locked": (5.4872313997025515, 0.04934750099256749, (
                0.0, 0.022320002287833086, 0.0024810173129888465, 3.172277532056223e-05,
                0.0)),
            "pols_open": (9.3280305129903, 0.06151249569220948, (
                0.0, 0.05811920601505068, 0.010500961612486537, 0.00016422659636718465,
                0.0)),
            "pols_cancer": (14.81526191269285, 0.0919252194136858, (
                0.0, 0.08043920830288377, 0.012981978925475384, 0.00019594937168774688,
                0.0)),
            "pols_death": (0.6143060045289679, 0.003276738223878089, (
                0.0023180565071620534, 0.002873537294810723, 0.000675618152746661,
                1.7989015155207283e-05, 0.0)),
            "pols_lapse": (0.36544582057161645, 0.007651762397486773, (
                0.007651762397486773, 0.0008024970901625609, 3.975904195350829e-05,
                4.628773608933528e-07, 0.0)),
            "diag_first": (0.23395354090461848, 0.00278843303415015, (
                0.0, 0.0007638189520750644, 5.992194963107217e-05, 6.026687811276386e-07,
                0.0)),
            "diag_rep": (0.0466401525649515, 0.0003075624784610474, (
                0.0, 0.0002905960300752534, 5.2504808062432685e-05, 8.211329818359233e-07,
                0.0)),
            "insitu_ev": (0.02780814541083582, 0.00034018883016631834, (
                0.0, 8.888181156638157e-05, 6.596954202873028e-06, 6.302227713543867e-08,
                0.0)),
            "insitu_avail": (454.3919642035606, 1.0, (
                1.0, 0.9538116815372032, 0.9023971255681106, 0.8571475050146233,
                0.8166289334702002)),
            "treat_months": (5635.021766261349, 22.450382990622014, (
                0.0, 5.88064075404964, 11.675487441216033, 17.62295055395831, 0.0)),
            "adv_paid": (33810130.597568095, 134702.2979437313, (
                0.0, 35283.84452429791, 70052.92464729642, 105737.70332374987, 0.0)),
            "inc_rate": (19.993199754157143, 0.04476745024384286, (
                0.03450383302228571, 0.0432464071373, 0.04476745024384286, 0.0377954,
                0.0377954)),
            "mort_rate": (138.38781065, 1.0, (
                0.028024999999999998, 0.088875, 0.2143734, 0.40796951249999996, 1.0)),
            "lapse_rate": (19.740000000000002, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
        },
    },
    13: {"rows": 684, "months": (0, 170, 341, 512, 683),
        "result_cf": {
            "pols_if": (86.84936568168467, 0.5395836568259478, (
                0.5395836568259478, 0.22790816793706287, 0.0462326106679356,
                0.0006951593949487422, 0.0)),
            "pols_healthy": (73.63578233448986, 0.5164892278396692, (
                0.5164892278396692, 0.18357023701575576, 0.0281018262805018,
                0.00034256342857291646, 0.0)),
            "pols_cancer": (13.21358334719482, 0.044400541093982504, (
                0.023094428986278562, 0.044337930921307125, 0.018130784387433808,
                0.00035259596637582575, 0.0)),
            "premiums": (309270.2858048574, 2169.2547569266108, (
                2169.2547569266108, 770.9949954661741, 118.02767037810756,
                1.4387664000062492, 0.0)),
            "claims_diag": (134769.133003119, 583.7129572842219, (
                479.5518975690079, 428.10795602414277, 109.11322316988966,
                1.241328058318105, 0.0)),
            "claims_insitu": (1521.2725560914862, 6.765044054502869, (
                5.712166986371328, 4.82574667605101, 1.1140219068748771,
                0.011015054556963798, 0.0)),
            "claims_hosp": (39640.750041584455, 133.20162328194752, (
                69.28328695883569, 133.01379276392137, 54.392353162301426,
                1.0577878991274772, 0.0)),
            "claims_surgery": (21703.845137738823, 73.35809323776324, (
                42.81884278318369, 72.3806772752545, 28.223162282674107, 0.531826538255888,
                0.0)),
            "claims_treat": (132135.83347194822, 444.005410939825, (
                230.94428986278564, 443.3793092130713, 181.3078438743381,
                3.5259596637582575, 0.0)),
            "claims_outpatient": (12112.451401595252, 40.700496002817296, (
                21.169893237422016, 40.64310334453153, 16.61988568848099,
                0.3232129691778403, 0.0)),
            "claims_advanced": (8720.965009148582, 29.304357122028453, (
                15.242323130943852, 29.2630344080627, 11.966317695706314,
                0.23271333780804498, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (24000.01983176516, 134.89591420648694, (
                134.89591420648694, 65.49364050747081, 15.271682712916759,
                0.2639502660518949, 0.0)),
            "claim_expenses": (1575.7582520198453, 5.7759176863007795, (
                4.1267696488060155, 5.152947796504959, 1.7344412354078051,
                0.028794640917927824, 0.0)),
            "commissions": (9278.108574145721, 65.07764270779832, (
                65.07764270779832, 23.129849863985225, 3.540830111343227,
                0.04316299200018747, 0.0)),
            "net_cf": (-76187.85147429912, 1100.4317298349695, (
                1100.4317298349695, -474.3950624068221, -305.2560914618257,
                -5.820985019966338, 0.0)),
        },
        "result_pols": {
            "pols_if": (86.84936568168467, 0.5395836568259478, (
                0.5395836568259478, 0.22790816793706287, 0.0462326106679356,
                0.0006951593949487422, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (73.63578233448986, 0.5164892278396692, (
                0.5164892278396692, 0.18357023701575576, 0.0281018262805018,
                0.00034256342857291646, 0.0)),
            "pols_locked": (2.807702369069147, 0.011250392397237576, (
                0.006411090350159836, 0.009476268418394999, 0.0024548414856974425,
                2.7826817787083813e-05, 0.0)),
            "pols_open": (10.405880978125674, 0.03509955653414855, (
                0.016683338636118726, 0.03486166250291213, 0.015675942901736364,
                0.00032476914858874193, 0.0)),
            "pols_cancer": (13.21358334719482, 0.044400541093982504, (
                0.023094428986278562, 0.044337930921307125, 0.018130784387433808,
                0.00035259596637582575, 0.0)),
            "pols_death": (0.2951663559044475, 0.0009204112310066633, (
                0.0004886028272898872, 0.0008290358585933199, 0.0006255931420019606,
                2.422035127277814e-05, 0.0)),
            "pols_lapse": (0.2444173009215003, 0.001975033179474944, (
                0.001975033179474944, 0.0004633231764473853, 7.023348930595584e-05,
                8.387727611664736e-07, 0.0)),
            "diag_first": (0.12956619251405616, 0.0005679094825608062, (
                0.0004712102282509485, 0.0004106771247726867, 0.00010127525171902148,
                1.0789434840237338e-06, 0.0)),
            "diag_rep": (0.005202940489062837, 1.7549778267074275e-05, (
                8.341669318059364e-06, 1.7430831251456066e-05, 7.837971450868181e-06,
                1.6238457429437097e-07, 0.0)),
            "insitu_ev": (0.015212725560914863, 6.76504405450287e-05, (
                5.7121669863713277e-05, 4.82574667605101e-05, 1.1140219068748771e-05,
                1.1015054556963798e-07, 0.0)),
            "insitu_avail": (614.37242079006, 0.993633797926836, (
                0.993633797926836, 0.9631727271214128, 0.9016345998196851,
                0.8368124352298643, 0.7835853760679021)),
            "treat_months": (8913.804661637218, 24.664709066053728, (
                4.821622129032711, 8.081732200774002, 12.26449481008841, 18.455678449056265,
                0.0)),
            "adv_paid": (53482827.969823256, 147988.25439632116, (
                28929.732774196294, 48490.393204644184, 73586.96886053072,
                110734.07069433738, 0.0)),
            "inc_rate": (23.392905957903427, 0.04476745024384286, (
                0.010947997429999998, 0.0268459940859, 0.0432464071373, 0.0377954,
                0.0377954)),
            "mort_rate": (140.9806947, 1.0, (
                0.006849999999999999, 0.0254195375, 0.1195666125, 0.3153878625, 1.0)),
            "lapse_rate": (22.32, 0.045, (
                0.045, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    14: {"rows": 432, "months": (0, 107, 215, 323, 431),
        "result_cf": {
            "pols_if": (23.256672361575433, 0.23704645954460657, (
                0.23704645954460657, 0.0918449513047038, 0.016822064370937775,
                0.0009024885193266199, 0.0)),
            "pols_healthy": (19.856394666262208, 0.2010702924073729, (
                0.2010702924073729, 0.07857737350583892, 0.015021987848008584,
                0.0008384884243307129, 0.0)),
            "pols_cancer": (3.4002776953132234, 0.035976167137233686, (
                0.035976167137233686, 0.013267577798864873, 0.0018000765229291915,
                6.400009499590705e-05, 0.0)),
            "premiums": (95310.69439805858, 965.1374035553899, (
                965.1374035553899, 377.1713928280268, 72.1055416704412, 4.024744436787422,
                0.0)),
            "claims_diag": (11916.831097790027, 152.79136078698698, (
                152.79136078698698, 40.33064113836452, 4.015277715067611,
                0.14349797082928045, 0.0)),
            "claims_insitu": (282.2112186064458, 4.7164347895019345, (
                4.7164347895019345, 0.6834284311247611, 0.0, 0.0, 0.0)),
            "claims_hosp": (5100.416542969835, 53.96425070585053, (
                53.96425070585053, 19.90136669829731, 2.7001147843937874,
                0.09600014249386057, 0.0)),
            "claims_surgery": (2569.676742786621, 27.74188100354018, (
                27.74188100354018, 9.892972576298892, 1.3125557979692022,
                0.046666735934515556, 0.0)),
            "claims_treat": (5762.683438496552, 95.19904887264416, (
                95.19904887264416, 13.887974611560024, 0.0, 0.0, 0.0)),
            "claims_outpatient": (1558.460610351894, 16.48907660456544, (
                16.48907660456544, 6.080973157813067, 0.8250350730092129,
                0.029333376873124067, 0.0)),
            "claims_advanced": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (6159.572124510435, 59.26161488615164, (
                59.26161488615164, 24.86373034959575, 4.980611344835595,
                0.29223848846084716, 0.0)),
            "claim_expenses": (337.32989130710564, 3.8707527497370138, (
                3.8707527497370138, 1.2461985924351948, 0.15265755983375057,
                0.005434985645536996, 0.0)),
            "commissions": (2859.320831941758, 28.954122106661696, (
                28.954122106661696, 11.315141784840803, 2.163166250113236,
                0.12074233310362266, 0.0)),
            "net_cf": (58764.191899297926, 522.1488610497505, (
                522.1488610497505, 248.96896548769652, 55.956123145218804,
                3.290830403446635, 0.0)),
        },
        "result_pols": {
            "pols_if": (23.256672361575433, 0.23704645954460657, (
                0.23704645954460657, 0.0918449513047038, 0.016822064370937775,
                0.0009024885193266199, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (19.856394666262208, 0.2010702924073729, (
                0.2010702924073729, 0.07857737350583892, 0.015021987848008584,
                0.0008384884243307129, 0.0)),
            "pols_locked": (0.545435380071791, 0.006700209243230046, (
                0.006700209243230046, 0.001782644964156805, 0.00019396543690214743,
                6.600906664194866e-06, 0.0)),
            "pols_open": (2.854842315241432, 0.029275957894003644, (
                0.029275957894003644, 0.011484932834708068, 0.0016061110860270441,
                5.739918833171219e-05, 0.0)),
            "pols_cancer": (3.4002776953132234, 0.035976167137233686, (
                0.035976167137233686, 0.013267577798864873, 0.0018000765229291915,
                6.400009499590705e-05, 0.0)),
            "pols_death": (0.18709262132782797, 0.0011132116521896098, (
                0.0009690161831523373, 0.0008991880539076666, 0.0002880493982268649,
                2.9120781314459683e-05, 0.0)),
            "pols_lapse": (0.04995383821677843, 0.0005077553196218858, (
                0.0005077553196218858, 0.0001973800742943879, 3.7456210670126365e-05,
                2.0579981103814255e-06, 0.0)),
            "diag_first": (0.009559450619372897, 0.00015920293210395573, (
                0.00015920293210395573, 2.3236618103188704e-05, 0.0, 0.0, 0.0)),
            "diag_rep": (0.014274211576207159, 0.00014637978947001822, (
                0.00014637978947001822, 5.7424664173540335e-05, 8.03055543013522e-06,
                2.869959416585609e-07, 0.0)),
            "insitu_ev": (0.001128844874425783, 1.8865739158007736e-05, (
                1.8865739158007736e-05, 2.7337137244990447e-06, 0.0, 0.0, 0.0)),
            "insitu_avail": (416.4008982545857, 0.9713213454649425, (
                0.9713213454649425, 0.9643180193248179, 0.9625998536478018,
                0.9625998536478018, 0.9625998536478018)),
            "treat_months": (5058.877876556592, 12.000000000000005, (
                11.947076602958008, 11.97906479265153, 12.0, 12.0, 0.0)),
            "adv_paid": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "inc_rate": (0.8871402840200573, 0.009501329919871427, (
                0.009501329919871427, 0.0035485968135285724, 0.0, 0.0, 0.0)),
            "mort_rate": (103.28245290000001, 1.0, (
                0.036234499999999996, 0.1009673625, 0.180174, 0.32151648749999995, 1.0)),
            "lapse_rate": (12.960000000000004, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    15: {"rows": 227, "months": (0, 56, 113, 169, 226),
        "result_cf": {
            "pols_if": (0.8827864090462723, 0.02045402649641113, (
                0.02045402649641113, 0.005942931800860713, 0.001075956696857572,
                0.0001019987920232942, 0.0)),
            "pols_healthy": (0.7965715713251138, 0.01818233080310652, (
                0.01818233080310652, 0.005408144067327867, 0.0009981614838757238,
                9.607249105699674e-05, 0.0)),
            "pols_cancer": (0.08621483772115843, 0.0022716956933046136, (
                0.0022716956933046136, 0.0005347877335328453, 7.779521298184808e-05,
                5.92630096629745e-06, 0.0)),
            "premiums": (3823.5435423605463, 87.2751878549113, (
                87.2751878549113, 25.959091523173765, 4.791175122603474,
                0.46114795707358436, 0.0)),
            "claims_diag": (192.84754995607216, 5.04402182466754, (
                5.04402182466754, 1.1990739393347645, 0.1744287286686085,
                0.013287670328021106, 0.0)),
            "claims_insitu": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_hosp": (129.32225658173763, 3.4075435399569205, (
                3.4075435399569205, 0.8021816002992679, 0.11669281947277213,
                0.008889451449446174, 0.0)),
            "claims_surgery": (62.86498583834467, 1.6564447763679473, (
                1.6564447763679473, 0.38994938903436627, 0.056725676132597554,
                0.004321261121258557, 0.0)),
            "claims_treat": (1.7960597403412757e-13, 1.7960597403412757e-13, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_outpatient": (39.51513395553095, 1.0411938594312813, (
                1.0411938594312813, 0.24511104453588742, 0.035656139283347044,
                0.0027162212762196648, 0.0)),
            "claims_advanced": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (226.48114423838578, 5.113506624102783, (
                5.113506624102783, 1.546059665783045, 0.29418949834980945,
                0.029311245303040995, 0.0)),
            "claim_expenses": (7.3169028571331225, 0.19242119907821376, (
                0.19242119907821376, 0.045414972739150475, 0.00660648809805159,
                0.0005032705136738017, 0.0)),
            "commissions": (114.70630627081638, 2.6182556356473388, (
                2.6182556356473388, 0.7787727456952129, 0.14373525367810422,
                0.01383443871220753, 0.0)),
            "net_cf": (3050.489262662525, 68.20180039565926, (
                68.20180039565926, 20.95252816575207, 3.963140518920184,
                0.38828439836971657, 0.0)),
        },
        "result_pols": {
            "pols_if": (0.8827864090462723, 0.02045402649641113, (
                0.02045402649641113, 0.005942931800860713, 0.001075956696857572,
                0.0001019987920232942, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (0.7965715713251138, 0.01818233080310652, (
                0.01818233080310652, 0.005408144067327867, 0.0009981614838757238,
                9.607249105699674e-05, 0.0)),
            "pols_locked": (0.00907581773872956, 0.0002540869634375977, (
                0.0002540869634375977, 5.5158157798939445e-05, 8.023721514404683e-06,
                6.112328350890067e-07, 0.0)),
            "pols_open": (0.07713901998242885, 0.002017608729867016, (
                0.002017608729867016, 0.00047962957573390583, 6.97714914674434e-05,
                5.315068131208443e-06, 0.0)),
            "pols_cancer": (0.08621483772115843, 0.0022716956933046136, (
                0.0022716956933046136, 0.0005347877335328453, 7.779521298184808e-05,
                5.92630096629745e-06, 0.0)),
            "pols_death": (0.018475756921657146, 0.0003507867517222831, (
                0.0003507867517222831, 0.00013347212958465901, 3.4727791630918507e-05,
                4.90032499403145e-06, 0.0)),
            "pols_lapse": (0.001978269574753982, 4.53362910372324e-05, (
                4.53362910372324e-05, 1.3410073148970805e-05, 2.449901976060608e-06,
                2.319378259079347e-07, 0.0)),
            "diag_first": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "diag_rep": (0.0003856950999121443, 1.0088043649335081e-05, (
                1.0088043649335081e-05, 2.398147878669529e-06, 3.48857457337217e-07,
                2.6575340656042212e-08, 0.0)),
            "insitu_ev": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "insitu_avail": (218.5101667780511, 0.9625998536478018, (
                0.9625998536478018, 0.9625998536478018, 0.9625998536478018,
                0.9625998536478018, 0.9625998536478018)),
            "treat_months": (2604.0000000000005, 12.00000000000001, (
                12.0, 12.000000000000002, 12.000000000000009, 12.000000000000005, 0.0)),
            "adv_paid": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "inc_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (82.87890600000001, 1.0, (
                0.180174, 0.23306381250000002, 0.32151648749999995, 0.4435388375, 1.0)),
            "lapse_rate": (6.810000000000002, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    16: {"rows": 624, "months": (0, 155, 311, 467, 623),
        "result_cf": {
            "pols_if": (21.810563520643615, 0.1424865383841786, (
                0.1424865383841786, 0.06501548078737329, 0.010621203860037686,
                0.00014747937005756893, 0.0)),
            "pols_healthy": (17.568611043499676, 0.13078037093909448, (
                0.13078037093909448, 0.04894639986009458, 0.006180307422441699,
                7.220500296753087e-05, 0.0)),
            "pols_cancer": (4.241952477143942, 0.01644197322820517, (
                0.011706167445084133, 0.016069080927278708, 0.004440896437595988,
                7.527436709003805e-05, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag": (55013.23363692267, 267.44217797695336, (
                234.46582763072925, 199.36464649254464, 40.25324127148305,
                0.5432428372719144, 0.0)),
            "claims_insitu": (2296.346174688397, 12.78630616520081, (
                11.58621956047849, 8.117848383585372, 1.2164140654986053,
                0.011502649645901846, 0.0)),
            "claims_hosp": (12725.857431431825, 49.325919684615506, (
                35.1185023352524, 48.20724278183612, 13.322689312787963,
                0.22582310127011415, 0.0)),
            "claims_surgery": (6921.0114717352, 27.23146592749872, (
                20.77908445010081, 26.031787835028766, 6.8655598057870355,
                0.11345596655966074, 0.0)),
            "claims_treat": (42419.52477143941, 164.41973228205168, (
                117.06167445084132, 160.69080927278708, 44.408964375959876,
                0.7527436709003805, 0.0)),
            "claims_outpatient": (3888.456437381946, 15.071808792521406, (
                10.730653491327123, 14.729990850005484, 4.07082173446299,
                0.06900150316586821, 0.0)),
            "claims_advanced": (2799.6886349150013, 10.851702330615412, (
                7.726070513755528, 10.605593412003948, 2.930991648813352,
                0.049681082279425116, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5957.184011545611, 35.62163459604465, (
                35.62163459604465, 18.315267774319103, 3.4052429139282188,
                0.053812539342013285, 0.0)),
            "claim_expenses": (563.1516597529937, 2.376107590503195, (
                2.0198267990761893, 2.0823192742534964, 0.4909863743621505,
                0.007535888625945968, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-132584.45422981307, 549.5606196127769, (
                -475.1094938276058, -488.14550607636403, -116.96491150308324,
                -1.8267992390612242, 0.0)),
        },
        "result_pols": {
            "pols_if": (21.810563520643615, 0.1424865383841786, (
                0.1424865383841786, 0.06501548078737329, 0.010621203860037686,
                0.00014747937005756893, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (17.568611043499676, 0.13078037093909448, (
                0.13078037093909448, 0.04894639986009458, 0.006180307422441699,
                7.220500296753087e-05, 0.0)),
            "pols_locked": (1.1448594229092932, 0.005234677428070775, (
                0.0034316842700011395, 0.004343458425681983, 0.0008878642330805024,
                1.2109415788305469e-05, 0.0)),
            "pols_open": (3.097093054234648, 0.011853421296718535, (
                0.008274483175082994, 0.011725622501596724, 0.0035530322045154855,
                6.316495130173259e-05, 0.0)),
            "pols_cancer": (4.241952477143942, 0.01644197322820517, (
                0.011706167445084133, 0.016069080927278708, 0.004440896437595988,
                7.527436709003805e-05, 0.0)),
            "pols_death": (0.09816844137900427, 0.0003465845502451213, (
                0.00021669795983905255, 0.0003187334899856082, 0.00017207748019080446,
                5.510232653470286e-06, 0.0)),
            "pols_lapse": (0.04431809700517443, 0.0003307522879790403, (
                0.0003307522879790403, 0.00012335272637570754, 1.5406840025792633e-05,
                1.7633770601664787e-07, 0.0)),
            "diag_first": (0.039527768365749436, 0.00021540956197475797, (
                0.00019309341175531428, 0.00014073653398456103, 2.2488080248905613e-05,
                2.2741808076325136e-07, 0.0)),
            "diag_rep": (0.01548546527117324, 5.9267106483592675e-05, (
                4.137241587541497e-05, 5.8628112507983624e-05, 1.7765161022577427e-05,
                3.1582475650866295e-07, 0.0)),
            "insitu_ev": (0.004592692349376793, 2.557261233040162e-05, (
                2.317243912095698e-05, 1.6235696767170744e-05, 2.4328281309972106e-06,
                2.3005299291803693e-08, 0.0)),
            "insitu_avail": (553.0600020431208, 0.9836587579813542, (
                0.9836587579813542, 0.9455930022599522, 0.8867459546473367,
                0.829169019231598, 0.7809170963234273)),
            "treat_months": (8664.054198451307, 24.610546362536613, (
                7.756252154566503, 8.989093427216478, 13.198618890284235, 19.04714436472182,
                0.0)),
            "adv_paid": (51984325.19070781, 147663.27817521835, (
                46537.512927399206, 53934.56056329906, 79191.71334170575,
                114282.86618833053, 0.0)),
            "inc_rate": (22.736026112103428, 0.04476745024384286, (
                0.017717650779128572, 0.03450383302228571, 0.04366400318647143, 0.0377954,
                0.0377954)),
            "mort_rate": (140.4882867, 1.0, (
                0.010562499999999999, 0.03548965, 0.1457125, 0.3363494, 1.0)),
            "lapse_rate": (18.720000000000002, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    17: {"rows": 624, "months": (0, 155, 311, 467, 623),
        "result_cf": {
            "pols_if": (73.32332063778503, 0.5232326173127002, (
                0.5232326173127002, 0.20878029663183573, 0.03399465052908001,
                0.00047125861102192143, 0.0)),
            "pols_healthy": (59.380664576799006, 0.4868469813842846, (
                0.4868469813842846, 0.15591469292152071, 0.019686856166845634,
                0.000230003042047194, 0.0)),
            "pols_cancer": (13.942656060986016, 0.05486611316380849, (
                0.036385635928415636, 0.05286560371031502, 0.014307794362234377,
                0.00024125556897472742, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag": (182161.07035046746, 914.5124579644981, (
                839.9890612941736, 642.5887430826423, 128.9484139208635, 1.7370707500542022,
                0.0)),
            "claims_insitu": (7691.339529850487, 44.29502338066942, (
                43.39037500256996, 26.014109161327298, 3.898068403105447,
                0.03686089828162509, 0.0)),
            "claims_hosp": (41827.968182958044, 164.59833949142546, (
                109.1569077852469, 158.59681113094507, 42.92338308670313,
                0.7237667069241822, 0.0)),
            "claims_surgery": (22794.268738490093, 90.47020701359888, (
                66.94730572976185, 85.42018700916745, 22.112915333918874,
                0.3636265255382642, 0.0)),
            "claims_treat": (139426.56060986014, 548.6611316380848, (
                363.8563592841564, 528.6560371031502, 143.07794362234375, 2.412555689747274,
                0.0)),
            "claims_outpatient": (12780.768055903849, 50.293937066824455, (
                33.353499601047666, 48.46013673445544, 13.115478165381512,
                0.2211509382268335, 0.0)),
            "claims_advanced": (9202.15300025077, 36.211634688113605, (
                24.014519712754318, 34.891298448807916, 9.443144279074689,
                0.1592286755233201, 0.0)),
            "claims_discharge": (17428.320076232518, 68.5826414547606, (
                45.48204491051955, 66.08200463789377, 17.88474295279297, 0.3015694612184093,
                0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (19970.863923764442, 130.80815432817505, (
                130.80815432817505, 58.81471601078247, 10.898956874480437,
                0.17195369451320883, 0.0)),
            "claim_expenses": (1859.1347508624685, 8.072050352923942, (
                6.907951302022545, 6.777185038921173, 1.5779599012750205,
                0.024132435794007725, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-455142.44721864036, 1926.3406210032297, (
                -1663.9061789504278, -1656.3012283580929, -393.88100653993934,
                -6.151915775821328, 0.0)),
        },
        "result_pols": {
            "pols_if": (73.32332063778503, 0.5232326173127002, (
                0.5232326173127002, 0.20878029663183573, 0.03399465052908001,
                0.00047125861102192143, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (59.380664576799006, 0.4868469813842846, (
                0.4868469813842846, 0.15591469292152071, 0.019686856166845634,
                0.000230003042047194, 0.0)),
            "pols_locked": (3.803040534406714, 0.017710105528478005, (
                0.012150903653575325, 0.014008763931871601, 0.0028448940847408837,
                3.872570188706225e-05, 0.0)),
            "pols_open": (10.1396155265793, 0.03977318886631679, (
                0.024234732274840312, 0.03885683977844342, 0.011462900277493493,
                0.00020252986708766516, 0.0)),
            "pols_cancer": (13.942656060986016, 0.05486611316380849, (
                0.036385635928415636, 0.05286560371031502, 0.014307794362234377,
                0.00024125556897472742, 0.0)),
            "pols_death": (0.32130086063801844, 0.0011191101324865755, (
                0.0007455233563530349, 0.001033112352357987, 0.0005514636656960145,
                1.7612817552980155e-05, 0.0)),
            "pols_lapse": (0.20193175667468158, 0.001860050667334016, (
                0.001860050667334016, 0.00039292986836363505, 4.907720973102467e-05,
                5.61709121869173e-07, 0.0)),
            "diag_first": (0.131462992717571, 0.000741776517897195, (
                0.000718815399919972, 0.0004483045441904252, 7.163391253339604e-05,
                7.244214146158762e-07, 0.0)),
            "diag_rep": (0.0506980776328965, 0.00019886594433158396, (
                0.00012117366137420157, 0.00019428419889221707, 5.731450138746747e-05,
                1.012649335438326e-06, 0.0)),
            "insitu_ev": (0.015382679059700975, 8.859004676133884e-05, (
                8.678075000513992e-05, 5.2028218322654596e-05, 7.796136806210894e-06,
                7.372179656325018e-08, 0.0)),
            "insitu_avail": (556.3831686776055, 0.9895692594679296, (
                0.9895692594679296, 0.9512747783842486, 0.8920741370486354,
                0.834151239621574, 0.7856093858204344)),
            "treat_months": (8417.064347953212, 24.672786892997294, (
                4.799646220600711, 8.517858747341453, 13.159653692928504,
                19.085690986782712, 0.0)),
            "adv_paid": (50502386.087719254, 148036.7213579828, (
                28797.87732360429, 51107.1524840489, 78957.92215757127, 114514.14592069598,
                0.0)),
            "inc_rate": (22.736026112103428, 0.04476745024384286, (
                0.017717650779128572, 0.03450383302228571, 0.04366400318647143, 0.0377954,
                0.0377954)),
            "mort_rate": (140.4882867, 1.0, (
                0.010562499999999999, 0.03548965, 0.1457125, 0.3363494, 1.0)),
            "lapse_rate": (20.520000000000003, 0.045, (
                0.045, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    18: {"rows": 828, "months": (0, 206, 413, 620, 827),
        "result_cf": {
            "pols_if": (150.97174319384686, 0.708446992809638, (
                0.708446992809638, 0.3001862661849781, 0.11668969821403824,
                0.007600531906690102, 0.0)),
            "pols_healthy": (141.8938017071115, 0.6970224530470327, (
                0.6970224530470327, 0.2781589490764751, 0.10308858873179447,
                0.007178409419158847, 0.0)),
            "pols_cancer": (9.077941486735346, 0.02265467217880228, (
                0.01142453976260522, 0.022027317108503048, 0.01360110948224377,
                0.0004221224875312554, 0.0)),
            "premiums": (513303.92685907934, 2408.719775552769, (
                2408.719775552769, 1020.6333050289256, 396.74497392773003,
                25.841808482746348, 0.0)),
            "claims_diag": (123430.78304025755, 348.89459989006633, (
                317.61246147487213, 317.90004140070977, 135.14612664615177,
                1.8898172575014625, 0.0)),
            "claims_insitu": (5447.425591636312, 17.53888316555511, (
                17.53888316555511, 14.476892527381391, 4.782673019352305, 0.0, 0.0)),
            "claims_hosp": (27233.82446020604, 67.96401653640683, (
                34.273619287815656, 66.08195132550914, 40.80332844673131,
                1.2663674625937662, 0.0)),
            "claims_surgery": (14981.840857479332, 37.42946218707422, (
                22.273229766776915, 36.75577639199565, 21.365406694464898,
                0.615595294316414, 0.0)),
            "claims_treat": (90779.41486735347, 226.54672178802278, (
                114.2453976260522, 220.27317108503047, 136.01109482243768,
                4.221224875312554, 0.0)),
            "claims_outpatient": (8321.446362840736, 20.766782830568758, (
                10.472494782388118, 20.19170734946113, 12.46768369205679,
                0.3869456135703175, 0.0)),
            "claims_advanced": (5991.441381245329, 14.952083638009505, (
                7.5401962433194445, 14.53802929161201, 8.976732258280888,
                0.2786008417706286, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (43669.14780467067, 177.1117482024095, (
                177.1117482024095, 88.8779813200413, 40.91657130952068, 3.1562693507622814,
                0.0)),
            "claim_expenses": (1238.99951403861, 3.1817112894271675, (
                2.477484874192738, 3.1109764515588036, 1.5736267060645175,
                0.03583174175821077, 0.0)),
            "commissions": (15399.11780577238, 72.26159326658306, (
                72.26159326658306, 30.61899915086777, 11.902349217831901,
                0.7752542544823904, 0.0)),
            "net_cf": (176810.4851735788, 1632.9126668628044, (
                1632.9126668628044, 207.80777873475816, -17.20061888516269,
                13.21590179067832, 0.0)),
        },
        "result_pols": {
            "pols_if": (150.97174319384686, 0.708446992809638, (
                0.708446992809638, 0.3001862661849781, 0.11668969821403824,
                0.007600531906690102, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (141.8938017071115, 0.6970224530470327, (
                0.6970224530470327, 0.2781589490764751, 0.10308858873179447,
                0.007178409419158847, 0.0)),
            "pols_locked": (2.5611212945002597, 0.006784398813237583, (
                0.005544313644232038, 0.006727122208414224, 0.0028965290282587405,
                4.415903603096294e-05, 0.0)),
            "pols_open": (6.516820192235086, 0.01634998540575803, (
                0.005880226118373182, 0.015300194900088824, 0.010704580453985028,
                0.0003779634515002925, 0.0)),
            "pols_cancer": (9.077941486735346, 0.02265467217880228, (
                0.01142453976260522, 0.022027317108503048, 0.01360110948224377,
                0.0004221224875312554, 0.0)),
            "pols_death": (0.21010189697185067, 0.0005870692587794546, (
                0.00014837095255783154, 0.0002691164004787846, 0.0005049087905971053,
                0.00013672909673546072, 0.0)),
            "pols_lapse": (0.49834509583778736, 0.0027125308706513434, (
                0.0027125308706513434, 0.0007603045548270454, 0.0002945340893768019,
                1.8921102967325893e-05, 0.0)),
            "diag_first": (0.09084668207908213, 0.0002882113308830062, (
                0.0002882113308830062, 0.00024139906690026565, 8.16232243762266e-05, 0.0,
                0.0)),
            "diag_rep": (0.03258410096117543, 8.174992702879015e-05, (
                2.940113059186591e-05, 7.650097450044411e-05, 5.352290226992514e-05,
                1.8898172575014625e-06, 0.0)),
            "insitu_ev": (0.010894851183272623, 3.507776633111022e-05, (
                3.507776633111022e-05, 2.8953785054762784e-05, 9.565346038704609e-06, 0.0,
                0.0)),
            "insitu_avail": (801.4665195433436, 0.9976105865243722, (
                0.9976105865243722, 0.9831276899852472, 0.9605657743401137,
                0.953505442990789, 0.953505442990789)),
            "treat_months": (13687.943477202425, 44.74582279552241, (
                2.6279521073367413, 7.7885907310536115, 12.250654181451727,
                25.04582279552211, 0.0)),
            "adv_paid": (82127660.86321424, 268474.9367731318, (
                15767.712644020436, 46731.544386321824, 73503.92508871057,
                150274.9367731318, 0.0)),
            "inc_rate": (4.447454986683429, 0.0121282059141, (
                0.004961871680714286, 0.010414149220871426, 0.009501329919871427, 0.0,
                0.0)),
            "mort_rate": (106.42735545000001, 1.0, (
                0.0011849999999999999, 0.004792625, 0.041720675000000006,
                0.19214886250000002, 1.0)),
            "lapse_rate": (27.540000000000006, 0.045, (
                0.045, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    19: {"rows": 204, "months": (0, 50, 101, 152, 203),
        "result_cf": {
            "pols_if": (0.04143794146995513, 0.0014699301756188037, (
                0.0014699301756188037, 0.00024431175292897295, 2.0618346807055653e-05,
                6.20631112979109e-07, 0.0)),
            "pols_healthy": (0.020544305795776145, 0.0007388716044570451, (
                0.0007388716044570451, 0.00011936349752547157, 9.819305014038283e-06,
                2.8897237113994916e-07, 0.0)),
            "pols_cancer": (0.020893635674178984, 0.0007310585711617588, (
                0.0007310585711617588, 0.00012494825540350135, 1.0799041793017368e-05,
                3.3165874183915986e-07, 0.0)),
            "premiums": (61.63291738732845, 2.216614813371135, (
                2.216614813371135, 0.35809049257641473, 0.02945791504211485,
                0.0008669171134198474, 0.0)),
            "claims_diag": (151.84056750191618, 5.3404874916684255, (
                5.3404874916684255, 0.9003401456921397, 0.0763992535864831,
                0.0023104781549273053, 0.0)),
            "claims_insitu": (3.304762992307804, 0.11994711679755249, (
                0.11994711679755249, 0.019008454867127718, 0.0015333579993793238,
                4.424932667196056e-05, 0.0)),
            "claims_hosp": (62.68090702253696, 2.1931757134852763, (
                2.1931757134852763, 0.37484476621050405, 0.0323971253790521,
                0.0009949762255174795, 0.0)),
            "claims_surgery": (31.527409515716183, 1.1045101603194483, (
                1.1045101603194483, 0.18829891135425367, 0.01623927717461838,
                0.0004978287830504688, 0.0)),
            "claims_treat": (208.93635674178984, 7.310585711617588, (
                7.310585711617588, 1.2494825540350134, 0.10799041793017368,
                0.0033165874183915985, 0.0)),
            "claims_outpatient": (19.152499367997404, 0.6701370235649456, (
                0.6701370235649456, 0.11453590078654291, 0.009899121643599256,
                0.0003040205133525632, 0.0)),
            "claims_advanced": (13.78979954495813, 0.4824986569667608, (
                0.4824986569667608, 0.0824658485663109, 0.007127367583391463,
                0.00021889476961384552, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (10.526470753875207, 0.3674825439047009, (
                0.3674825439047009, 0.06355794744700463, 0.005581678774746382,
                0.0001748356681458806, 0.0)),
            "claim_expenses": (2.0981026970688457, 0.07359306932392758, (
                0.07359306932392758, 0.01250105123985081, 0.001072269959989794,
                3.272355540630362e-05, 0.0)),
            "commissions": (1.848987521619853, 0.06649844440113406, (
                0.06649844440113406, 0.010742714777292441, 0.0008837374512634454,
                2.600751340259542e-05, 0.0)),
            "net_cf": (-444.07294627245795, 15.512301118678625, (
                -15.512301118678625, -2.657687802399626, -0.2296656924405821,
                -0.007053684815060153, 0.0)),
        },
        "result_pols": {
            "pols_if": (0.04143794146995513, 0.0014699301756188037, (
                0.0014699301756188037, 0.00024431175292897295, 2.0618346807055653e-05,
                6.20631112979109e-07, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (0.020544305795776145, 0.0007388716044570451, (
                0.0007388716044570451, 0.00011936349752547157, 9.819305014038283e-06,
                2.8897237113994916e-07, 0.0)),
            "pols_locked": (0.003466859761690377, 0.00012839353681300364, (
                0.00012839353681300364, 2.007007850464357e-05, 1.7046004211804584e-06,
                5.159355012341277e-08, 0.0)),
            "pols_open": (0.017426775912488607, 0.0006026650343487551, (
                0.0006026650343487551, 0.0001048781768988578, 9.09444137183691e-06,
                2.800651917157471e-07, 0.0)),
            "pols_cancer": (0.020893635674178984, 0.0007310585711617588, (
                0.0007310585711617588, 0.00012494825540350135, 1.0799041793017368e-05,
                3.3165874183915986e-07, 0.0)),
            "pols_death": (0.0014195948345891623, 4.4692039810525636e-05, (
                4.4692039810525636e-05, 9.800573285643212e-06, 1.1225520314584623e-06,
                4.8000459413327756e-08, 0.0)),
            "pols_lapse": (5.033534102964143e-05, 1.817320950179741e-06, (
                1.817320950179741e-06, 2.90676114756251e-07, 2.3557399310715788e-08,
                6.765378532006338e-10, 0.0)),
            "diag_first": (6.470668793947316e-05, 2.32716231992465e-06, (
                2.32716231992465e-06, 3.759492611978507e-07, 3.0927046727298545e-08,
                9.101521963485695e-10, 0.0)),
            "diag_rep": (8.713387956244304e-05, 3.0133251717437758e-06, (
                3.0133251717437758e-06, 5.24390884494289e-07, 4.5472206859184546e-08,
                1.4003259585787356e-09, 0.0)),
            "insitu_ev": (6.6095259846156085e-06, 2.39894233595105e-07, (
                2.39894233595105e-07, 3.8016909734255437e-08, 3.0667159987586475e-09,
                8.849865334392112e-11, 0.0)),
            "insitu_avail": (165.81858874408667, 0.8449544581285265, (
                0.8449544581285265, 0.8288725271658813, 0.8127842469057925,
                0.7970082375356704, 0.7815384379285866)),
            "treat_months": (4075.556900481027, 24.63954236478727, (
                17.015725438312653, 19.20894711491937, 21.27490406655919,
                23.192723024963808, 0.0)),
            "adv_paid": (24453341.40288604, 147837.25418872255, (
                102094.35262987587, 115253.68268951579, 127649.42439935442,
                139156.33814978192, 0.0)),
            "inc_rate": (7.710261599999999, 0.0377954, (
                0.0377954, 0.0377954, 0.0377954, 0.0377954, 0.0377954)),
            "mort_rate": (102.11290905, 1.0, (
                0.2773024, 0.35870409999999997, 0.4640011625, 0.6002080125, 1.0)),
            "lapse_rate": (6.120000000000001, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    20: {"rows": 12, "months": (0, 2, 5, 8, 11),
        "result_cf": {
            "pols_if": (1.1491975553420115e-08, 1.1491975553420115e-08, (
                1.1491975553420115e-08, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (5.266473342927077e-09, 5.266473342927077e-09, (
                5.266473342927077e-09, 0.0, 0.0, 0.0, 0.0)),
            "pols_cancer": (6.2255022104930375e-09, 6.2255022104930375e-09, (
                6.2255022104930375e-09, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (1.5799420028781232e-05, 1.5799420028781232e-05, (
                1.5799420028781232e-05, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag": (4.2920083522352435e-05, 4.2920083522352435e-05, (
                4.2920083522352435e-05, 0.0, 0.0, 0.0, 0.0)),
            "claims_insitu": (7.941339997753288e-07, 7.941339997753288e-07, (
                7.941339997753288e-07, 0.0, 0.0, 0.0, 0.0)),
            "claims_hosp": (1.867650663147911e-05, 1.867650663147911e-05, (
                1.867650663147911e-05, 0.0, 0.0, 0.0, 0.0)),
            "claims_surgery": (9.332980270230451e-06, 9.332980270230451e-06, (
                9.332980270230451e-06, 0.0, 0.0, 0.0, 0.0)),
            "claims_treat": (6.225502210493037e-05, 6.225502210493037e-05, (
                6.225502210493037e-05, 0.0, 0.0, 0.0, 0.0)),
            "claims_outpatient": (5.7067103596186186e-06, 5.7067103596186186e-06, (
                5.7067103596186186e-06, 0.0, 0.0, 0.0, 0.0)),
            "claims_advanced": (4.108831458925405e-06, 4.108831458925405e-06, (
                4.108831458925405e-06, 0.0, 0.0, 0.0, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2.872993888355029e-06, 2.872993888355029e-06, (
                2.872993888355029e-06, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (6.116356457653303e-07, 6.116356457653303e-07, (
                6.116356457653303e-07, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (4.739826008634369e-07, 4.739826008634369e-07, (
                4.739826008634369e-07, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-0.0001319534604535143, 0.0001319534604535143, (
                -0.0001319534604535143, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (1.1491975553420115e-08, 1.1491975553420115e-08, (
                1.1491975553420115e-08, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (5.266473342927077e-09, 5.266473342927077e-09, (
                5.266473342927077e-09, 0.0, 0.0, 0.0, 0.0)),
            "pols_locked": (9.589599491103184e-10, 9.589599491103184e-10, (
                9.589599491103184e-10, 0.0, 0.0, 0.0, 0.0)),
            "pols_open": (5.266542261382719e-09, 5.266542261382719e-09, (
                5.266542261382719e-09, 0.0, 0.0, 0.0, 0.0)),
            "pols_cancer": (6.2255022104930375e-09, 6.2255022104930375e-09, (
                6.2255022104930375e-09, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (1.1491975553420115e-08, 1.1491975553420115e-08, (
                1.1491975553420115e-08, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "diag_first": (1.658737221543884e-11, 1.658737221543884e-11, (
                1.658737221543884e-11, 0.0, 0.0, 0.0, 0.0)),
            "diag_rep": (2.6332711306913594e-11, 2.6332711306913594e-11, (
                2.6332711306913594e-11, 0.0, 0.0, 0.0, 0.0)),
            "insitu_ev": (1.5882679995506575e-12, 1.5882679995506575e-12, (
                1.5882679995506575e-12, 0.0, 0.0, 0.0, 0.0)),
            "insitu_avail": (9.398314674764071, 0.7848494620585005, (
                0.7848494620585005, 0.7842464160550013, 0.783342715730447,
                0.7824400567549634, 0.7815384379285866)),
            "treat_months": (49.24473489667811, 24.639542364787246, (
                24.605192531890864, 0.0, 0.0, 0.0, 0.0)),
            "adv_paid": (295468.40938006656, 147837.2541887224, (
                147631.15519134412, 0.0, 0.0, 0.0, 0.0)),
            "inc_rate": (0.4535447999999999, 0.0377954, (
                0.0377954, 0.0377954, 0.0377954, 0.0377954, 0.0377954)),
            "mort_rate": (12.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "lapse_rate": (0.3600000000000001, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    21: {"rows": 901, "months": (0, 225, 450, 675, 900),
        "result_cf": {
            "pols_if": (200.87120763350532, 1.0, (
                0.0, 0.37181751021460885, 0.14575545501662615, 0.010900633313744844, 0.0)),
            "pols_healthy": (191.41669287038764, 1.0, (
                0.0, 0.3509321870158263, 0.12880329698410584, 0.010222292957906543, 0.0)),
            "pols_cancer": (9.45451476311763, 0.02265467217880229, (
                0.0, 0.020885323198782578, 0.016952158032520318, 0.0006783403558383004,
                0.0)),
            "premiums": (682962.105953918, 3400.0, (
                0.0, 1264.1795347296702, 495.5685470565289, 37.06215326673247, 0.0)),
            "claims_diag": (139988.236735675, 348.89459989006656, (
                0.0, 312.3113228186543, 168.23149152662114, 2.9906162873575215, 0.0)),
            "claims_insitu": (6423.094139104601, 20.491340872163953, (
                0.0, 14.51110777849579, 5.996493979545207, 0.0, 0.0)),
            "claims_hosp": (28363.54428935289, 67.96401653640687, (
                0.0, 62.65596959634773, 50.856474097560955, 2.035021067514901, 0.0)),
            "claims_surgery": (15843.224154060013, 37.429462187074236, (
                0.0, 35.101317487343245, 26.640775204213263, 0.9892463522641879, 0.0)),
            "claims_treat": (94545.14763117628, 226.5467217880229, (
                0.0, 208.85323198782578, 169.5215803252032, 6.783403558383004, 0.0)),
            "claims_outpatient": (8666.638532857827, 20.76678283056877, (
                0.0, 19.14487959888403, 15.53947819647696, 0.6218119928517754, 0.0)),
            "claims_advanced": (6239.979743657636, 14.952083638009512, (
                0.0, 13.7843133111965, 11.18842430146341, 0.44770463485327827, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (79240.44498611921, 20252.5, (
                0.0, 111.1871440648263, 52.65694465668384, 4.757608168677441, 0.0)),
            "claim_expenses": (1355.079297764273, 3.1817112894271675, (
                0.0, 3.0120003918021405, 1.9606322744610778, 0.05734935367668138, 0.0)),
            "commissions": (80516.66038199194, 61200.0, (
                0.0, 37.92538604189011, 14.867056411695867, 1.1118645980019741, 0.0)),
            "net_cf": (221780.0560621583, 78052.5, (
                0.0, 445.6928616524043, -21.890803917395964, 17.267527253151705, 0.0)),
        },
        "result_pols": {
            "pols_if": (200.87120763350532, 1.0, (
                0.0, 0.37181751021460885, 0.14575545501662615, 0.010900633313744844, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (191.41669287038764, 1.0, (
                0.0, 0.3509321870158263, 0.12880329698410584, 0.010222292957906543, 0.0)),
            "pols_locked": (2.8286660875574494, 0.006784398813237585, (
                0.0, 0.006570969725218442, 0.003702570050748926, 8.021709836679613e-05,
                0.0)),
            "pols_open": (6.62584867556018, 0.016349985405758036, (
                0.0, 0.014314353473564136, 0.013249587981771394, 0.0005981232574715043,
                0.0)),
            "pols_cancer": (9.45451476311763, 0.02265467217880229, (
                0.0, 0.020885323198782578, 0.016952158032520318, 0.0006783403558383004,
                0.0)),
            "pols_death": (0.2166004214989176, 0.0005870692587794533, (
                0.0, 0.00023709925009642228, 0.0004500722521787795, 0.00018344216527710637,
                0.0)),
            "pols_lapse": (0.7833995785010825, 0.007827899504903507, (
                0.0, 0.0014230203258448963, 0.00036835620916002174, 2.7168600565145962e-05,
                0.0)),
            "diag_first": (0.10685899335787409, 0.0003359236208551467, (
                0.0, 0.00024073955545083356, 0.00010198355161776415, 0.0, 0.0)),
            "diag_rep": (0.0331292433778009, 8.174992702879018e-05, (
                0.0, 7.157176736782068e-05, 6.624793990885697e-05, 2.9906162873575217e-06,
                0.0)),
            "insitu_ev": (0.012846188278209202, 4.09826817443279e-05, (
                0.0, 2.902221555699158e-05, 1.1992987959090413e-05, 0.0, 0.0)),
            "insitu_avail": (861.3995888227748, 1.0, (
                0.0, 0.9881509181851501, 0.9639121057578592, 0.953505442990789,
                0.953505442990789)),
            "treat_months": (13761.759212094286, 44.74582279552241, (
                0.0, 6.924191322346697, 11.193324068141461, 23.245822795522074, 0.0)),
            "adv_paid": (82570555.27256542, 268474.9367731317, (
                0.0, 41545.147934080305, 67159.94440884894, 139474.93677313183, 0.0)),
            "inc_rate": (4.695139798971429, 0.0121282059141, (
                0.0, 0.00823200257, 0.009501329919871427, 0.0, 0.0)),
            "mort_rate": (106.48379430000001, 1.0, (
                0.0, 0.0030861875000000004, 0.0273315375, 0.180174, 1.0)),
            "lapse_rate": (31.440000000000005, 0.09, (
                0.0, 0.045, 0.03, 0.03, 0.03)),
        },
    },
    22: {"rows": 684, "months": (0, 170, 341, 512, 683),
        "result_cf": {
            "pols_if": (58.92189563040784, 0.33185428138263523, (
                0.33185428138263523, 0.16138772289962916, 0.03279372150511909,
                0.0004934586385530719, 0.0)),
            "pols_healthy": (49.66713057789931, 0.3141088468832306, (
                0.3141088468832306, 0.1304682376063066, 0.019972713485252924,
                0.0002434689169707087, 0.0)),
            "pols_cancer": (9.254765052508533, 0.031003206820113018, (
                0.017745434499404626, 0.030919485293322564, 0.012821008019866164,
                0.00024998972158236314, 0.0)),
            "premiums": (149001.3917336979, 942.3265406496918, (
                942.3265406496918, 391.4047128189198, 59.918140455758774, 0.730406750912126,
                0.0)),
            "claims_diag": (122907.32634882025, 502.8599625648583, (
                349.95666424699226, 402.9383525789548, 122.56299745260887,
                1.8148602655177992, 0.0)),
            "claims_insitu": (5227.040475131316, 23.977681161708457, (
                17.324225174576963, 17.104133281808824, 3.9484830956015355,
                0.03904120416923292, 0.0)),
            "claims_hosp": (27764.2951575256, 93.00962046033905, (
                53.23630349821388, 92.7584558799677, 38.463024059598496, 0.7499691647470894,
                0.0)),
            "claims_surgery": (15169.185320283634, 51.34387863615731, (
                31.422510700829708, 50.56423870294089, 19.960817952897315,
                0.37706152930843406, 0.0)),
            "claims_treat": (92547.65052508535, 310.0320682011302, (
                177.45434499404627, 309.19485293322566, 128.21008019866164,
                2.4998972158236312, 0.0)),
            "claims_outpatient": (8483.534631466158, 28.41960625177027, (
                16.26664829112091, 28.34286151887902, 11.752590684877319,
                0.2291572447838329, 0.0)),
            "claims_advanced": (6098.388670396658, 20.462116501274593, (
                3.770520371025142, 20.406860293592892, 8.461865293111668,
                0.16499321624435967, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (16334.25914711914, 82.96357034565881, (
                82.96357034565881, 46.377756451565666, 10.832511998922694,
                0.18736499841348342, 0.0)),
            "claim_expenses": (1245.229852277198, 4.485318636356541, (
                3.0321152291935203, 4.118200926545522, 1.453612819460695,
                0.02508907096817902, 0.0)),
            "commissions": (4470.041752010937, 28.26979621949075, (
                28.26979621949075, 11.742141384567594, 1.797544213672763,
                0.02191220252736378, 0.0)),
            "net_cf": (-151245.5601464183, 676.4113802936323, (
                178.62984157854356, -592.1431411331289, -287.5253873136543,
                -5.37893936159128, 0.0)),
        },
        "result_pols": {
            "pols_if": (58.92189563040784, 0.33185428138263523, (
                0.33185428138263523, 0.16138772289962916, 0.03279372150511909,
                0.0004934586385530719, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (49.66713057789931, 0.3141088468832306, (
                0.3141088468832306, 0.1304682376063066, 0.019972713485252924,
                0.0002434689169707087, 0.0)),
            "pols_locked": (2.5423739495033106, 0.00984089318344789, (
                0.005068482456970709, 0.008707640363809992, 0.0027042101796758955,
                4.038442022004869e-05, 0.0)),
            "pols_open": (6.712391103005224, 0.022400936806862913, (
                0.01267695204243392, 0.022211844929512572, 0.010116797840190268,
                0.00020960530136231447, 0.0)),
            "pols_cancer": (9.254765052508533, 0.031003206820113018, (
                0.017745434499404626, 0.030919485293322564, 0.012821008019866164,
                0.00024998972158236314, 0.0)),
            "pols_death": (0.2064240001943114, 0.0006507955553799845, (
                0.00032747225344754766, 0.0005834372938289562, 0.00044344865134101567,
                1.7190594620227693e-05, 0.0)),
            "pols_lapse": (0.12543028118832386, 0.0007950991619751953, (
                0.0007950991619751953, 0.0003292960735680582, 4.9916804159832095e-05,
                5.96138054188887e-07, 0.0)),
            "diag_first": (0.08934537083379414, 0.000403628336020825, (
                0.00028657190403482265, 0.000291879127931392, 7.19790082516575e-05,
                7.668337587062269e-07, 0.0)),
            "diag_rep": (0.033561955515026116, 0.00011200468403431456, (
                6.33847602121696e-05, 0.00011105922464756288, 5.058398920095134e-05,
                1.0480265068115723e-06, 0.0)),
            "insitu_ev": (0.010454080950262632, 4.795536232341691e-05, (
                3.464845034915393e-05, 3.420826656361765e-05, 7.896966191203071e-06,
                7.808240833846585e-08, 0.0)),
            "insitu_avail": (612.767512916243, 0.9910381561759698, (
                0.9910381561759698, 0.9606566579729717, 0.8992792849982684,
                0.8346264535341343, 0.7815384379285866)),
            "treat_months": (9139.47873008334, 24.63954236478727, (
                7.2739810961118065, 8.415399631218603, 12.287268123398878,
                18.440027662106733, 0.0)),
            "adv_paid": (1781119004.5202587, 19806837.87754219, (
                19806837.87754219, 2598649.5280837356, 747923.1761760722,
                434805.73919693264, 0.0)),
            "inc_rate": (23.392905957903427, 0.04476745024384286, (
                0.010947997429999998, 0.0268459940859, 0.0432464071373, 0.0377954,
                0.0377954)),
            "mort_rate": (140.9806947, 1.0, (
                0.006849999999999999, 0.0254195375, 0.1195666125, 0.3153878625, 1.0)),
            "lapse_rate": (20.520000000000003, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    23: {"rows": 228, "months": (0, 56, 113, 170, 227),
        "result_cf": {
            "pols_if": (0.49220045724780875, 0.011334474352605251, (
                0.011334474352605251, 0.0033231537834998567, 0.0006109404859410618,
                5.623662002601114e-05, 0.0)),
            "pols_healthy": (0.467093928229244, 0.010620201402897536, (
                0.010620201402897536, 0.0031764716841229585, 0.0005922874603495698,
                5.505414656629679e-05, 0.0)),
            "pols_cancer": (0.02510652901856473, 0.000714272949707715, (
                0.000714272949707715, 0.00014668209937689802, 1.865302559149197e-05,
                1.1824734597143506e-06, 0.0)),
            "premiums": (1673.4815546425498, 38.53721279885785, (
                38.53721279885785, 11.298722863899513, 2.0771976521996103,
                0.19120450808843786, 0.0)),
            "claims_diag": (112.0178370879384, 3.143961812382339, (
                3.143961812382339, 0.6577645102748623, 0.0836458546914967,
                0.005302571568225727, 0.0)),
            "claims_insitu": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_hosp": (75.31958705569419, 2.142818849123145, (
                2.142818849123145, 0.44004629813069407, 0.05595907677447591,
                0.003547420379143052, 0.0)),
            "claims_surgery": (36.613688152073564, 1.0416480516570843, (
                1.0416480516570843, 0.2139113949246429, 0.027202328987592454,
                0.001724440462083428, 0.0)),
            "claims_treat": (251.06529018564729, 7.14272949707715, (
                7.14272949707715, 1.4668209937689802, 0.1865302559149197,
                0.011824734597143506, 0.0)),
            "claims_outpatient": (23.014318267017675, 0.6547502038987388, (
                0.6547502038987388, 0.13445859109548985, 0.017098606792200974,
                0.001083934004738155, 0.0)),
            "claims_advanced": (0.4849458733563851, 0.014218721655611718, (
                0.014218721655611718, 0.002760837257679969, 0.0003316238866615248,
                1.9857325266052614e-05, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (126.29931620396991, 2.833618588151313, (
                2.833618588151313, 0.8645217882391557, 0.16704415299009154,
                0.01616063613988557, 0.0)),
            "claim_expenses": (2.129247249099988, 0.06036186841864388, (
                0.06036186841864388, 0.012456453762430438, 0.0015840433729257316,
                0.00010041744907327555, 0.0)),
            "commissions": (50.2044466392765, 1.1561163839657356, (
                1.1561163839657356, 0.3389616859169854, 0.062315929565988304,
                0.005736135242653135, 0.0)),
            "net_cf": (996.3328779284758, 20.346988822528093, (
                20.346988822528093, 7.167020310528593, 1.4754857792232574,
                0.14570436092022596, 0.0)),
        },
        "result_pols": {
            "pols_if": (0.49220045724780875, 0.011334474352605251, (
                0.011334474352605251, 0.0033231537834998567, 0.0006109404859410618,
                5.623662002601114e-05, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (0.467093928229244, 0.010620201402897536, (
                0.010620201402897536, 0.0031764716841229585, 0.0005922874603495698,
                5.505414656629679e-05, 0.0)),
            "pols_locked": (0.0027029616009770457, 8.548058723124723e-05, (
                8.548058723124723e-05, 1.512919732192554e-05, 1.923854653192635e-06,
                1.2195914606920515e-07, 0.0)),
            "pols_open": (0.022403567417587682, 0.0006287923624764678, (
                0.0006287923624764678, 0.00013155290205497247, 1.6729170938299338e-05,
                1.0605143136451454e-06, 0.0)),
            "pols_cancer": (0.02510652901856473, 0.000714272949707715, (
                0.000714272949707715, 0.00014668209937689802, 1.865302559149197e-05,
                1.1824734597143506e-06, 0.0)),
            "pols_death": (0.010112357583804854, 0.00019080190384820753, (
                0.00019080190384820753, 7.363732584366193e-05, 1.9553489034542808e-05,
                2.68848688062217e-06, 0.0)),
            "pols_lapse": (0.001222116768800396, 2.8249751394271632e-05, (
                2.8249751394271632e-05, 8.23768219162084e-06, 1.4991947867489128e-06,
                1.3574712070376073e-07, 0.0)),
            "diag_first": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "diag_rep": (0.0001120178370879384, 3.143961812382339e-06, (
                3.143961812382339e-06, 6.577645102748623e-07, 8.36458546914967e-08,
                5.3025715682257265e-09, 0.0)),
            "insitu_ev": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "insitu_avail": (217.39924100189987, 0.953505442990789, (
                0.953505442990789, 0.953505442990789, 0.953505442990789, 0.953505442990789,
                0.953505442990789)),
            "treat_months": (7389.289369423844, 44.74582279552237, (
                23.04582279552207, 28.645822795522154, 34.34582279552222,
                40.045822795522305, 0.0)),
            "adv_paid": (4356453694.811739, 19985434.861817054, (
                19981903.121766966, 19982889.172822736, 19983837.675066564,
                19984733.599109624, 0.0)),
            "inc_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (83.05908, 1.0, (
                0.180174, 0.23306381250000002, 0.32151648749999995, 0.4435388375, 1.0)),
            "lapse_rate": (6.840000000000002, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    24: {"rows": 188, "months": (0, 46, 93, 140, 187),
        "result_cf": {
            "pols_if": (0.17808339407946838, 0.004893044395940421, (
                0.004893044395940421, 0.001460990989478462, 0.0002918641526466111,
                3.359422387534968e-05, 0.0)),
            "pols_healthy": (0.17082675311025444, 0.004653771171145889, (
                0.004653771171145889, 0.0014078409085536616, 0.0002840428441805957,
                3.293281558193547e-05, 0.0)),
            "pols_cancer": (0.007256640969213936, 0.00023927322479453167, (
                0.00023927322479453167, 5.3150080924800455e-05, 7.821308466015397e-06,
                6.614082934142073e-07, 0.0)),
            "premiums": (605.4835398701925, 16.63635094619743, (
                16.63635094619743, 4.96736936422677, 0.9923381189984777, 0.1142203611761889,
                0.0)),
            "claims_diag": (32.540732246328055, 1.072997978549407, (
                1.072997978549407, 0.23834115538156292, 0.03507313213447802,
                0.0029659564727094892, 0.0)),
            "claims_insitu": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_hosp": (21.769922907641806, 0.7178196743835951, (
                0.7178196743835951, 0.15945024277440137, 0.023463925398046193,
                0.001984224880242622, 0.0)),
            "claims_surgery": (10.582601413436988, 0.34894011949202536, (
                0.34894011949202536, 0.07751053468200066, 0.011406074846272454,
                0.0009645537612290522, 0.0)),
            "claims_treat": (72.56640969213936, 2.392732247945317, (
                2.392732247945317, 0.5315008092480046, 0.07821308466015398,
                0.006614082934142073, 0.0)),
            "claims_outpatient": (6.651920888446108, 0.21933378939498738, (
                0.21933378939498738, 0.04872090751440042, 0.0071695327605141145,
                0.00060629093562969, 0.0)),
            "claims_advanced": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (45.47992120852844, 1.2232610989851054, (
                1.2232610989851054, 0.37631511936266226, 0.07822946901629713,
                0.00937000305212897, 0.0)),
            "claim_expenses": (0.6162437218075112, 0.020319566442405262, (
                0.020319566442405262, 0.004513585834707843, 0.0006641974397983524,
                5.61678007019354e-05, 0.0)),
            "commissions": (18.16450619610577, 0.49909052838592294, (
                0.49909052838592294, 0.1490210809268031, 0.02977014356995433,
                0.003426610835285667, 0.0)),
            "net_cf": (397.11128159575844, 10.141855942618667, (
                10.141855942618667, 3.381995928502227, 0.728348559172963,
                0.0882324705041194, 0.0)),
        },
        "result_pols": {
            "pols_if": (0.17808339407946838, 0.004893044395940421, (
                0.004893044395940421, 0.001460990989478462, 0.0002918641526466111,
                3.359422387534968e-05, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (0.17082675311025444, 0.004653771171145889, (
                0.004653771171145889, 0.0014078409085536616, 0.0002840428441805957,
                3.293281558193547e-05, 0.0)),
            "pols_locked": (0.000748494519948324, 2.467362908465029e-05, (
                2.467362908465029e-05, 5.481849848487872e-06, 8.06682039119794e-07,
                6.821699887230934e-08, 0.0)),
            "pols_open": (0.00650814644926561, 0.00021459959570988138, (
                0.00021459959570988138, 4.766823107631258e-05, 7.014626426895604e-06,
                5.93191294541898e-07, 0.0)),
            "pols_cancer": (0.007256640969213936, 0.00023927322479453167, (
                0.00023927322479453167, 5.3150080924800455e-05, 7.821308466015397e-06,
                6.614082934142073e-07, 0.0)),
            "pols_death": (0.00445288260851623, 0.0001010906520769499, (
                0.0001010906520769499, 4.0242111497580014e-05, 1.0914250432067257e-05,
                1.7505089052138945e-06, 0.0)),
            "pols_lapse": (0.00044016178742419237, 1.2147835695950618e-05, (
                1.2147835695950618e-05, 3.6016674737354645e-06, 7.122216601665322e-07,
                8.07253654944533e-08, 0.0)),
            "diag_first": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "diag_rep": (3.2540732246328056e-05, 1.072997978549407e-06, (
                1.072997978549407e-06, 2.3834115538156291e-07, 3.5073132134478016e-08,
                2.9659564727094894e-09, 0.0)),
            "insitu_ev": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "insitu_avail": (179.25902328226832, 0.953505442990789, (
                0.953505442990789, 0.953505442990789, 0.953505442990789, 0.953505442990789,
                0.953505442990789)),
            "treat_months": (6389.456457602962, 44.745822795522386, (
                27.04582279552213, 31.6458227955222, 36.34582279552227, 41.04582279552233,
                0.0)),
            "adv_paid": (3560000000.0000005, 20000000.00000001, (
                20000000.0, 20000000.000000004, 20000000.00000001, 20000000.000000007,
                0.0)),
            "inc_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (75.258014, 1.0, (
                0.2185391125, 0.2826909375, 0.36567445, 0.47301765, 1.0)),
            "lapse_rate": (5.640000000000001, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    25: {"rows": 559, "months": (0, 139, 279, 418, 558),
        "result_cf": {
            "pols_if": (36.16523460829468, 0.28731506772188875, (
                0.28731506772188875, 0.1160265918123485, 0.014656204748016887,
                0.00019698243919200146, 0.0)),
            "pols_healthy": (27.153379907596104, 0.24607373327629342, (
                0.24607373327629342, 0.08018670818705621, 0.00811627412510037,
                9.54761555284569e-05, 0.0)),
            "pols_cancer": (9.011854700698574, 0.04440054109398243, (
                0.0412413344455953, 0.03583988362529229, 0.0065399306229165155,
                0.00010150628366354456, 0.0)),
            "premiums": (125733.72566212376, 1139.4444219358768, (
                1139.4444219358768, 371.3045522601638, 37.582407336277264,
                0.44210233817451966, 0.0)),
            "claims_diag": (78626.99140941104, 566.4511673326452, (
                566.4511673326452, 279.95847022800973, 32.4372107026512,
                0.34756890189729767, 0.0)),
            "claims_insitu": (864.726269237645, 6.548808046972052, (
                6.548808046972052, 3.013473825123652, 0.3159191394863423,
                0.0030336560106062078, 0.0)),
            "claims_hosp": (27035.56410209572, 133.2016232819473, (
                123.7240033367859, 107.51965087587688, 19.619791868749548,
                0.3045188509906337, 0.0)),
            "claims_surgery": (14525.850135965651, 73.35809323776313, (
                70.6217056083151, 57.0880550737491, 10.042869448264732, 0.15288384662630575,
                0.0)),
            "claims_treat": (90118.54700698574, 444.0054109398243, (
                412.413344455953, 358.39883625292293, 65.39930622916515, 1.0150628366354455,
                0.0)),
            "claims_outpatient": (8260.866808973693, 40.70049600281723, (
                37.80455657512903, 32.85322665651794, 5.99493640434014, 0.09304742669158252,
                0.0)),
            "claims_advanced": (5947.824102461059, 29.304357122028403, (
                27.219280734092898, 23.654323192692914, 4.3163542111249, 0.0669941472179394,
                0.0)),
            "claims_discharge": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (9724.285880287009, 71.82876693047218, (
                71.82876693047218, 32.3617989641236, 4.606309649637376, 0.06907075897256212,
                0.0)),
            "claim_expenses": (999.6121893025983, 5.7372796418615355, (
                5.7372796418615355, 3.7904587689769995, 0.5867276744198554,
                0.008233670038988334, 0.0)),
            "commissions": (3772.0117698637127, 34.1833326580763, (
                34.1833326580763, 11.139136567804913, 1.1274722200883178,
                0.01326307014523559, 0.0)),
            "net_cf": (-114142.55401246011, 585.1762358976937, (
                -217.08782338442631, -538.4728781456349, -106.8644902116503,
                -1.631574827052077, 0.0)),
        },
        "result_pols": {
            "pols_if": (36.16523460829468, 0.28731506772188875, (
                0.28731506772188875, 0.1160265918123485, 0.014656204748016887,
                0.00019698243919200146, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (27.153379907596104, 0.24607373327629342, (
                0.24607373327629342, 0.08018670818705621, 0.00811627412510037,
                9.54761555284569e-05, 0.0)),
            "pols_locked": (1.681459836982108, 0.011250392397237548, (
                0.009354664485422553, 0.006278767700932586, 0.0007303457610571316,
                7.795061312322502e-06, 0.0)),
            "pols_open": (7.330394863716465, 0.035099556534148486, (
                0.031886669960172746, 0.029561115924359706, 0.005809584861859384,
                9.371122235122205e-05, 0.0)),
            "pols_cancer": (9.011854700698574, 0.04440054109398243, (
                0.0412413344455953, 0.03583988362529229, 0.0065399306229165155,
                0.00010150628366354456, 0.0)),
            "pols_death": (0.21893037999476975, 0.0009204112310066627, (
                0.0007334867430464358, 0.0009051085013105489, 0.0002849133053214446,
                8.50351997516377e-06, 0.0)),
            "pols_lapse": (0.06838468772711907, 0.0006215138085968498, (
                0.0006215138085968498, 0.00020150267382281135, 2.017071529131879e-05,
                2.3177237153617272e-07, 0.0)),
            "diag_first": (0.07496179397755282, 0.0005505078323525589, (
                0.0005505078323525589, 0.00026517791226582984, 2.9532418271721513e-05,
                3.0071329072168665e-07, 0.0)),
            "diag_rep": (0.0036651974318582326, 1.754977826707424e-05, (
                1.5943334980086373e-05, 1.4780557962179854e-05, 2.904792430929692e-06,
                4.6855611175611024e-08, 0.0)),
            "insitu_ev": (0.008647262692376452, 6.548808046972052e-05, (
                6.548808046972052e-05, 3.013473825123652e-05, 3.159191394863423e-06,
                3.033656010606208e-08, 0.0)),
            "insitu_avail": (491.16275861989186, 0.975077034853162, (
                0.975077034853162, 0.9314729463290679, 0.8768334240376878,
                0.8269016914465266, 0.783585376067902)),
            "treat_months": (8154.727681809293, 24.66470906605366, (
                7.379385734567421, 10.073780521458216, 14.363141833404585,
                19.769082048822323, 0.0)),
            "adv_paid": (48928366.0908557, 147988.2543963207, (
                44276.31440740472, 60442.6831287495, 86178.85100042779, 118614.49229293347,
                0.0)),
            "inc_rate": (21.538737094926212, 0.04476745024384286, (
                0.0268459940859, 0.03968407008012857, 0.04366400318647143, 0.0377954,
                0.0377954)),
            "mort_rate": (139.6245823375, 1.0, (
                0.0172050625, 0.0633684875, 0.1767396, 0.38254455, 1.0)),
            "lapse_rate": (16.77, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
}
# END generated fingerprint: Cancer_JP_SEC


# ---------------------------------------------------------------------------
# Compiled (JPLIB-SEC-PLAN.md J2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_jp CI job, which sets JPLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_jp.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points, where the mortality cap,
# the sex clamp and the treatment cap bind and a 先進医療 ledger opens flagged at its cap,
# at the shipped References; these hold what is Cancer's own: the comparison on the splice
# grid, at the contract's longest covers, where each ledger binds from the valuation date,
# on histories of their own, on keys written as floats and on tables past the contract;
# the refusals; the checks on a residual that is not a number and the NaNs sent to a
# bound; the deepest calls on a 1 MiB stack; a Reference set late; and the runner.
#
# Every compiled case carries a pipeline of its own, the committed pipeline's rows of the
# case's points or the generator's (_compiled_case): Data refuses a row on a point its
# table does not hold.  Every C4 comparison here passes the model's also, _cancer_c4_also,
# the spec's c4_also, which the conventions' C4 passes on the committed points: every cell
# of a code at every code it takes, in every month of the frame and the month after it,
# the count at AFT_DECR, which no swept cell reads, among them (UKLIB-SEC-PLAN.md, M15).
# TestTheSplice's test_the_c4_comparisons_ask_every_code_on_every_row, which needs no
# compiler, holds it to the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (jp_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


def _compiled_case(build, dest, table=None, pipeline=None, edits=None):
    """A directory where modelx and the compiled model read the same inputs
    (``jp_sec_support.compiled_case``); its model folder.

    Its SEC table is ``table``, by default the committed one, and its pipeline the rows of
    ``pipeline``, by default the committed one, on the points ``table`` labels, since
    ``Data`` refuses a row on a point its table does not hold; every other input is
    changed by ``edits``, as :func:`jp_sec_support.temp_inputs` takes them.  ``table`` is
    indexed by ``point_id``, or holds it as a column on a default index, as the generator
    writes it.
    """
    table = _committed() if table is None else table
    labels = table["point_id"] if "point_id" in table.columns else table.index
    pipeline = _committed_pipeline() if pipeline is None else pipeline
    held = pipeline[pipeline["point_id"].isin(labels)].reset_index(drop=True)
    return compiled_case(build, dest, model_points=table,
                         edits={**(edits or {}), PIPELINE: held})


# How many rows of a grid C4 compares at once, counting both processes, the pytest process
# and its child, which each hold a chunk at once (JPLIB-SEC-PLAN.md §4, *Decided at the
# reviews of M10, M4 and Term's pool*).  compiled_mismatches sweeps every row of its case
# in one modelx read and keeps every value of every row, in the parent and in the child,
# until it compares them.  A Cancer row runs at most 1,308 months, as a Medical row does,
# and caches about as many cells a month, so ten rows hold about what Medical's ten do.
# Measured at M12, the splice grid's core, compared ten rows at a time, peaks at 1,564 MiB
# in its largest process, far inside a runner's 7 GB; the shard's peaks, the process
# tree's among them, are in the record.
C4_CHUNK = 10


def _chunked_mismatches(build, root, table, *, pipeline=None, refs=None, edits=None,
                        size=C4_CHUNK):
    """C4 on the rows of ``table``, ``size`` at a time: each chunk beside the build in a
    directory of its own under ``root``, with the rows of ``pipeline`` on its points and
    the other inputs changed by ``edits`` (:func:`_compiled_case`), compared under
    ``refs`` with the model's ``also`` (``jp_sec_support.compiled_mismatches``), and
    removed, and collected, before the next, so that no comparison holds more than a
    chunk's values.  The mismatches, each naming the chunk's first row."""
    found = []
    for start in range(0, len(table), size):
        chunk = table.iloc[start:start + size]
        case = _compiled_case(build, root / f"chunk{start}", chunk, pipeline, edits)
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs=refs, also=_cancer_c4_also)]
        shutil.rmtree(case.parent)
        gc.collect()
    return found


def _compiled_grid(tmp_path):
    """The splice grid this run selects, built from S as the splice builds it
    (:func:`spliced`), S closed and its points released before any comparison: the
    generated SEC table, indexed by ``point_id``, and its pipeline."""
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table_with_variants()),
                      name=_name("grid_s"))
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(s.Projection, ref, value)
        derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)]
        spec = dataclasses.replace(SPEC, derived=tuple(derived),
                                   future=tuple(_selected(FUTURES, CORE_FUTURES)),
                                   derived_refs={})
        table, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
        gc.collect()
    assert set(companions) == {PIPELINE}
    return table.set_index("point_id"), companions[PIPELINE]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(sec_build,
                                                                             tmp_path):
    """C4 on the branches: compiled, every cell of the splice grid is modelx's.

    The sample traces the committed points alone, and they leave branches untaken, which
    are typed all the same, because every branch of a cell returns the one type the
    others return (sample_sec.py).  What the compiled model computes on them is held
    here: the splice grid's rows, S's points and its variants as twins, restated in force
    at T2's months, a 12-month cycle, the disability trigger and repeats conditioned on
    treatment among them, each opened with S's state and its locked cohorts, and issued
    later, under the splice's References, every switch that ships off on, the incidence
    loading, the age offset, the 定期 repricing and the 先進医療 cap lowered so that its
    room binds (:data:`SPLICED_REFS`).  The grid is the one this run selects, the core by
    default and the full grid under ``JPLIB_SEC_FULL=1``, and the test carries no
    ``sec_full`` mark, since a skipped compile test fails the cython_jp job.  The grid's
    table and pipeline are generated first, its S released (:func:`_compiled_grid`); they
    then go beside the build :data:`C4_CHUNK` rows at a time, modelx sweeps every point
    fully, and the compiled model must agree at every argument modelx caches, identically
    on x86-64 and to 1e-12 relative elsewhere, with every raise and every ``Data`` array
    (``jp_sec_support.compiled_mismatches``).
    """
    build = sec_build(SEC)
    table, pipeline = _compiled_grid(tmp_path / "grid")
    found = _chunked_mismatches(build, tmp_path / "chunks", table, pipeline=pipeline,
                                refs=SPLICED_REFS)
    assert not found, _mismatch_lines(found)


# The contract's extremes (product-spec.md, held by proj_len() and Data): each design and
# each chassis at the contract's longest cover, 1,188 months, from the youngest issue age,
# 20, a female to her terminal age, 118, both riders on: S point 2, the composite 終身,
# its premium waived on diagnosis; S point 7, the no-waiver design, its diagnosed lives
# lapsing; and S point 3, the 定期 chassis, repriced at each renewal, made female.  Each
# under a label and a policy_id of its own, as (S point, policy_id).
EXTREMES = {31: (2, "CA-009031"), 32: (7, "CA-009032"), 33: (3, "CA-009033")}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, built by the generator: ``(rows, pipeline)``.

    Each of :data:`EXTREMES` in a copy of S's table, a female issued at 20 with both
    riders, read with :data:`SWITCHED_ON` set, its twin issued at the valuation date, the
    same issued ``future_horizon_mth``, 120 months, after it, and the same restated in
    force in its last covered month, 1,187, opened with S's state there and its 23 locked
    cohorts; so ``t`` reaches 1,309, the attained age ``x`` 118 and the lag 24, the
    furthest ``spec_sec.py`` sizes for.  S's tables serve: the mortality table runs from 20
    to 118.  S is closed, its points released, before the rows are returned.
    """
    s_table = _s_table()
    rows = []
    for point_id, (base, policy) in EXTREMES.items():
        row = s_table.loc[[base]].assign(sex="F", issue_age=YOUNGEST, adv_rider=True,
                                         disch_rider=True, policy_id=policy)
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=pd.concat(rows)),
                      name=_name("extremes_s"))
    try:
        for ref, value in SWITCHED_ON.items():
            setattr(s.Projection, ref, value)
        last = {p: s.Projection[p].proj_len() - 1 for p in EXTREMES}
        assert set(last.values()) == {1187}, last
        spec = dataclasses.replace(SPEC, derived=tuple(last.items()),
                                   future=tuple((p, 120) for p in EXTREMES),
                                   derived_refs={})
        table, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    return table.set_index("point_id"), companions[PIPELINE]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest covers, every cell compiled.

    The rows of :func:`_contract_extremes`, each design and chassis at the contract's
    longest cover from the youngest issue age, issued now and 120 months on and in force
    in its last month, both riders and every switch that ships off on
    (:data:`SWITCHED_ON`), read every cache as far as ``spec_sec.py`` sizes it for: ``t``
    to 1,309, the count the residuals read in the month after the month after the
    1,308-month frame, beside it the timings and the kinds at every code; the attained
    age ``x`` to 118, the terminal age; and the lag to 24, the cycle, which the last
    cohort's unlocking asks of the row in force.  The reach is asserted in modelx first,
    each row released once read.  modelx then sweeps every row fully, and the compiled
    model must agree everywhere.  A cache one too small for the contract raises
    ``IndexError`` compiled where modelx reads on, and fails here, though the spec check
    passes it, which holds the caches to the spec and not the spec to the contract.
    """
    build = sec_build(SEC)
    rows, pipeline = _contract_extremes(tmp_path / "rows")
    folder = _compiled_case(build, tmp_path / "extremes", rows, pipeline)
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        for ref, value in SWITCHED_ON.items():
            setattr(model.Projection, ref, value)
        reach = {"t": set(), "x": set(), "lag": set()}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _cancer_c4_also(p)
            reach["t"] |= {args[0] for args in _cached_args(p.cells["pols_if_at"])}
            reach["x"] |= {args[0] for args in _cached_args(p.cells["inc_band_at_age"])}
            reach["lag"] |= {args[0] for args in _cached_args(p.cells["pols_locked_init"])}
            del p
            _release(model, key, collect=True)
        top = {name: max(values) for name, values in reach.items()}
        assert top == {"t": 1309, "x": 118, "lag": 24}, top
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, refs=SWITCHED_ON, also=_cancer_c4_also)
    assert not found, _mismatch_lines(found)


def _ledger_cases():
    """Each row where a ledger binds from the valuation date, as (case, the row, the
    References set): the anchor cell at ``C + W``, 27, its treatment ledger at its cap,
    its 上皮内 allowance used up and its 先進医療 ledger at its cap, flagged, the
    interface's edge (:func:`test_the_edges_of_the_in_force_interface_are_accepted`); and
    each ledger of :data:`LEDGER_CAPS` the frame accepts, within half its check's
    tolerance past its cap or at it, under its own References."""
    committed = _committed()
    anchor = _label(committed, "derived", 1, 27)
    edge = _then(_set("treat_months_init", [anchor], 60.0),
                 _set("insitu_avail_init", [anchor], 0.0),
                 _set("adv_paid_init", [anchor], 2e7),
                 _set("adv_capped_init", [anchor], 1))
    cases = [("the anchor cell at C + W, every ledger at its cap",
              edge(committed).loc[[anchor]], {})]
    for case, edit, refs, point, _, outcome in LEDGER_CAPS:
        if outcome in ("edge", "closes"):
            table = committed if edit is None else edit(committed)
            cases.append((case, table.loc[[point]], refs))
    return cases


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_each_ledger_binds(
        sec_build, tmp_path):
    """C4 where a ledger opens at its cap, or past it by what the frame accepts, so that
    it binds from the valuation date.

    The committed rows open two ledgers at their caps at the shipped References, point
    15's treatment ledger and point 24's 先進医療 ledger, flagged, which the conventions'
    C4 holds compiled.  The draws at a cap are the cells the C step brought to their form,
    each taking its room where the room is NaN and S's ``min`` where it is a number, and
    the ledgers' residuals floor their excursion past the cap, so each is compared here
    where it binds as the frame allows (:func:`_ledger_cases`): the anchor cell at 27 with
    every ledger at its cap, its allowance used up and its 先進医療 ledger flagged; the
    12-month treatment ledger past its cap by half what its check allows, and a float
    past it; the 先進医療 ledger past a cap lowered below it by half what its check
    allows, and at a cap lowered to it; and the flagged ledger past a cap lowered below
    it, which draws on itself.  Each row goes beside the build with its pipeline, under
    its References, and the compiled model must agree with modelx everywhere, each draw of
    0, each residual and each check's verdict among it.
    """
    build = sec_build(SEC)
    cases = _ledger_cases()
    assert len(cases) == 6, [case for case, *_ in cases]
    found = []
    for n, (case, row, refs) in enumerate(cases):
        folder = _compiled_case(build, tmp_path / f"ledger{n}", row)
        found += [f"{case}: {line}" for line in compiled_mismatches(
            build, folder, refs=refs, also=_cancer_c4_also)]
        shutil.rmtree(folder.parent)
    assert not found, _mismatch_lines(found)


def _histories(tmp_path):
    """The rows whose history the References they are projected under would not rebuild,
    as (case, the rows, their pipeline, the References they are projected under): the
    four committed rows read from S under References of their own, their
    ``source_refs``, projected under them, as
    :func:`test_the_committed_rows_continue_their_s_points` projects them; the rows of
    :data:`HISTORY_ROWS`, read from S under :data:`HISTORY_REFS` and projected at the
    shipped References (:class:`TestHistory`); and :data:`K14_ROW` read from S under the
    incidence loading, its lapsed share and the cohort's share opened where the loading
    left them, and projected under it.  Each S is closed, its points released, before the
    rows are returned.
    """
    committed, s_table = _committed(), _s_table()
    groups = {}
    for label in committed.index[~_shipped_refs(committed)]:
        policy = committed.at[label, "source_policy_id"]
        s_point = int(s_table.index[s_table["policy_id"] == policy][0])
        refs = SPEC.derived_refs[(s_point, int(committed.at[label, "source_mth"]))]
        groups.setdefault(tuple(sorted(refs.items())), []).append(label)
    cases = [(f"the committed rows under {dict(refs)}", committed.loc[labels], None,
              dict(refs)) for refs, labels in groups.items()]
    for n, (case, s_refs, rows, refs) in enumerate((
            ("the history rows", HISTORY_REFS, HISTORY_ROWS, {}),
            ("the lapse ratio's row", {"sel_lapse_lambda": 0.3}, (K14_ROW,),
             {"sel_lapse_lambda": 0.3}))):
        s = mx.read_model(model_path(TWIN), name=_name("histories_s"))
        try:
            for ref, value in s_refs.items():
                setattr(s.Projection, ref, value)
            spec = dataclasses.replace(SPEC, derived=rows, future=(), derived_refs={})
            table, companions = build_sec_table(spec, s)
        finally:
            _release_all(s)
            s.close()
        table = table[table["row_kind"] == "derived"].set_index("point_id")
        assert len(table) == len(rows), (case, list(table.index))
        cases.append((case, table, companions[PIPELINE], refs))
    return cases


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_histories_of_their_own(
        sec_build, tmp_path):
    """C4 on history the References a row is projected under would not rebuild, each
    opening column read and none recomputed (JPLIB-SEC-PLAN.md §4, *Decided at the review
    of M5*), compiled as in modelx.

    The rows of :func:`_histories`: the committed rows read under References of their
    own, the 先進医療 frequency of 12 and the 定期 repricing, each projected under them;
    the anchor cell at 27 and 51 and point 4 at 276 read from S under the relapse rate,
    the in-situ share, the treatment and 先進医療 frequencies and the incidence loading of
    :data:`HISTORY_REFS`, projected at the shipped References, their three states, their
    locked cohorts, their ledgers and their lapsed and cohort's shares all other than the
    shipped References would rebuild; and the anchor cell at 51 read and projected under
    the loading, whose lapse ratio its first month reads.  Each goes beside the build
    with its pipeline, under its References, and the compiled model must agree with
    modelx everywhere.
    """
    build = sec_build(SEC)
    cases = _histories(tmp_path / "s")
    assert len(cases) == 4, [case for case, *_ in cases]
    found = []
    for n, (case, rows, pipeline, refs) in enumerate(cases):
        found += [f"{case}: {line}" for line in _chunked_mismatches(
            build, tmp_path / f"history{n}", rows, pipeline=pipeline, refs=refs)]
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the age, the cycle, the waiting period and the treatment cap, the
# amounts and the multiple, the premium, the flags written 0 and 1, and the 先進医療 cap's
# flag.  And the assumption tables' keys.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "cycle_months", "wait_months", "treat_cap",
                 "base_amount", "diag_benefit", "daily_amount", "surg_mult",
                 "treat_benefit", "outp_daily", "premium", "adv_rider", "disch_rider",
                 "repeat_conditioned", "adv_capped_init")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              LAPSE: lambda t: t.assign(policy_year=t["policy_year"].astype(float)),
              INC: lambda t: t.assign(band_start=t["band_start"].astype(float)),
              STAY: lambda t: t.assign(age_from=t["age_from"].astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 60.0 as 60, as modelx does.

    The committed table with its labels written ``1.0`` to ``25.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), the flags as ``1.0`` and ``0.0``; the pipeline with
    its points and lags as floats; and the four assumption tables' keys as floats
    (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first, in seconds, modelx's
    ``Data`` on the floats is held to its ``Data`` on the same rows as written: every array
    of the same dtype and values, and every number of the same type, so that a key read as
    a float fails here, naming its cell, and not in the compiled sweep.  Then, a chunk at a
    time (:func:`_chunked_mismatches`), modelx sweeps every point, and the compiled model
    must agree everywhere, every ``Data`` array included, in dtype and shape.
    """
    build = sec_build(SEC)
    rows, pipeline = _committed(), _committed_pipeline()
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows), name=_name("ints"))
    floats = rows.assign(**{c: rows[c].astype(float) for c in FLOAT_COLUMNS})
    floats.index = pd.Index(rows.index.astype(float), name="point_id")
    lines = pipeline.assign(point_id=pipeline["point_id"].astype(float),
                            lag=pipeline["lag"].astype(float))
    folder = _compiled_case(build, tmp_path / "floats", floats, lines, FLOAT_KEYS)
    written = pd.read_csv(folder.parent / TABLE)
    assert all(written[c].dtype == float for c in ("point_id", *FLOAT_COLUMNS))
    written = pd.read_csv(folder.parent / PIPELINE)
    assert all(written[c].dtype == float for c in ("point_id", "lag"))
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
    found = _chunked_mismatches(build, tmp_path / "chunks", floats, pipeline=lines,
                                edits=FLOAT_KEYS)
    assert not found, _mismatch_lines(found)


def _tables_past_the_contract(table, file):
    """Each assumption table reshaped past what the contract reads, an edit of ``file``.

    The mortality table from age 0, each sex's ages below 20 at its rate at 20, and to
    125, each sex's ages past its last at its last rate; the lapse table to policy year
    40, every year past 21 at its rate; the incidence table with bands from 0, below every
    issue age, and to 125, above every attained age, each at its nearer edge's rate, its
    rows out of order, the bands added first and the rest descending; the sex factor table
    with two rows between its first and its last, which the line between those two passes
    over, first; and the stay table's age_band basis with four rows more, at 45, 55, 85
    and 105, first and descending, which widen the stay arrays.
    """
    if file == MORT:
        parts = []
        for sex in ("M", "F"):
            rows = table[table["sex"] == sex]
            first, last = int(rows["age"].min()), int(rows["age"].max())
            parts += [rows[rows["age"] == first].assign(age=a) for a in range(first)]
            parts.append(rows)
            parts += [rows[rows["age"] == last].assign(age=a)
                      for a in range(last + 1, 126)]
        return pd.concat(parts, ignore_index=True)
    if file == LAPSE:
        last = table[table["policy_year"] == 21]
        return pd.concat([table, *(last.assign(policy_year=y) for y in range(22, 41))],
                         ignore_index=True)
    if file == INC:
        low = table[table["band_start"] == 15]
        high = table[table["band_start"] == 100]
        return pd.concat([*(high.assign(band_start=b) for b in (125, 120, 115, 110, 105)),
                          *(low.assign(band_start=b) for b in (10, 5, 0)),
                          table.iloc[::-1]], ignore_index=True)
    if file == SEXF:
        between = table.iloc[[0, 0]].assign(age=[60.0, 50.0], f_male=[1.0, 0.9])
        return pd.concat([between, table], ignore_index=True)
    top = table[(table["basis"] == "age_band") & (table["age_from"] == 75)]
    added = top.iloc[[0, 0, 0, 0]].assign(age_from=[105, 85, 55, 45],
                                          days=[20.0, 18.5, 13.0, 12.0])
    return pd.concat([added, table], ignore_index=True)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_tables_past_the_contract(
        sec_build, tmp_path):
    """C4 where the assumption tables' keys lie past what the contract reads: each table's
    lookup reads the table, not a cache (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*).

    The mortality table from age 0 and to 125, past the ages any frame reads, and so read
    between the last two ages a sex's frame reaches under the age offset; the lapse table
    to policy year 40; the incidence table with bands below every issue age and above
    every attained age, its rows out of order, which the bands' positions must place; the
    sex factor table with rows between its first and its last, out of order, which the
    line between those two passes over; and the stay table's age_band basis with four rows
    more, out of order, which the scan of the basis's rows must pass over and which widen
    the stay arrays (:func:`_tables_past_the_contract`).  The bands and the stay rows are a
    table's keys, which no rule of the contract bounds, so the model holds them by their
    positions and scans them, rather than sizing a cache by them.  The committed points go
    beside the build with those tables, under :data:`SWITCHED_ON`, whose age offset reads
    the mortality table between ages and whose gradient reads the age_band basis, and the
    compiled model must agree with modelx everywhere, every ``Data`` array, its padding
    among them, included.
    """
    build = sec_build(SEC)
    edits = {file: (lambda t, f=file: _tables_past_the_contract(t, f))
             for file in (MORT, LAPSE, INC, SEXF, STAY)}
    folder = _compiled_case(build, tmp_path / "past", edits=edits)
    model = mx.read_model(folder, name=_name("past"))
    try:
        data = model.Data
        facts = (data.mort_age_first(), list(data.mort_age_last()),
                 data.lapse_last_year(), data.inc_band_first(), data.inc_band_last(),
                 data.sex_factor_age_first(), data.sex_factor_age_last(),
                 list(data.hosp_stay_count()))
        assert facts == (0, [125, 125], 40, 0, 125, 37.5, 72.5, [1, 8]), facts
    finally:
        _release_all(model)
        model.close()
    shutil.rmtree(folder.parent)
    found = _chunked_mismatches(build, tmp_path / "chunks", _committed(), refs=SWITCHED_ON,
                                edits=edits)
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
    for their values, and another for their flags (``spec_sec.py``).  That is why the
    counts' cache of the timings and the claims' cache of the kinds, both 1,310 months
    long, take one inner width, the kinds' 10, and there is no other 2-D cache.  Were two
    widths of one outer size apart, a cache would be read into a temporary of another's
    shape: gcc and clang refuse the build under ``-Werror=incompatible-pointer-types``,
    which the library's ``build_sec_cy.py`` passes on Linux and macOS, and the spec test
    holds the sizes, but MSVC, on the ``cython_jp`` job's Windows legs, only warns, and the
    build would write past the narrower array.  So this reads the generated C, which Cython
    writes alike for every compiler: in ``__pyx_unpickle__c_Projection__set_state``, every
    2-D member of the compiled ``Projection``'s struct, values and flags, the caches
    ``spec_sec.py`` sizes in two dimensions among them, at its sizes
    (:func:`_two_d_caches`), is read through a 2-D temporary declared with the member's own
    shape, by a converter of that width called with that length
    (:func:`_unpickle_faults`), so that a 2-D cache added later is held too.  A layout this
    cannot read fails here, rather than passing unread.
    """
    build = sec_build(SEC)
    caches = _two_d_caches()
    assert caches == {"pols_if_at": (1310, 10), "claims": (1310, 10)}, caches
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


# The compiled refusals' child: one process, which imports the compiled package once and
# runs each case on a fresh instance of the model, whose Data reads the case's own copies
# of the eight files by absolute path.  A refusal names a file by its Reference, so the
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
CASE_FILES = {"model_point_file": TABLE, "locked_pipeline_file": PIPELINE,
              "mort_table_file": MORT, "incidence_table_file": INC,
              "sex_factor_file": SEXF, "survival_table_file": SURV,
              "lapse_table_file": LAPSE, "hosp_stay_file": STAY}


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
INT_REFERENCES = ("issue_age_min", "issue_age_max", "omega_age_max", "cycle_months_max",
                  "Data.future_horizon_mth")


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


# Timings no cell takes, inside the caches spec_sec.py sizes, which pols_if_at refuses by
# its own formula, ValueError("invalid timing"), in both engines, as (call, arguments), on
# the anchor cell's twin: the timings 4 and 9, inside the width the kinds' 10 gives every
# cache of t and a code, in the first month and in the cache's last.  Every kind inside its
# cache is a code claims takes.
CODES_IN_CACHE = [("pols_if_at", (0, 4)), ("pols_if_at", (0, 9)), ("pols_if_at", (1309, 9))]

# Projection's idx past the extract's last row, 25, and -1, beside the last row, 24, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(25, "point_id", ()), (25, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (24, "point_id", ()),
             (24, "proj_len", ()), (24, "net_cf", (0,))]

# The edges of the incidence loading, of the in-situ share at the shipped loading and of the
# diagnosed lapse loading, each the largest value the frame admits on the shipped tables,
# found one float at a time and asserted by TestOnTheExtract's loading tests.  One float
# past each, and the whole number past each written as an int, the frame refuses on every
# point that reads it, as (case, the References, the points that read them).
LOADING_EDGE, INSITU_EDGE, LAPSE_LOADING_EDGE = (333.81487231899115, 268.0518978551929,
                                                 127.73969156628034)
LOADINGS = [
    ("a loading one float past its edge",
     {"sel_lapse_lambda": math.nextafter(LOADING_EDGE, math.inf)}, "all"),
    ("a loading of 334 written as an int", {"sel_lapse_lambda": 334}, "all"),
    ("an in-situ share one float past its edge",
     {"insitu_share": math.nextafter(INSITU_EDGE, math.inf)}, "all"),
    ("an in-situ share of 269 written as an int", {"insitu_share": 269}, "all"),
    ("a diagnosed lapse loading one float past its edge",
     {"lapse_canc_factor": math.nextafter(LAPSE_LOADING_EDGE, math.inf)}, "no_waiver"),
    ("a diagnosed lapse loading of 128 written as an int", {"lapse_canc_factor": 128},
     "no_waiver"),
]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (the committed point, call, arguments, what modelx does): a month either side
# of the t cache, on the anchor cell's twin; a timing and a kind past their codes; a lag
# either side of its cache, on the anchor cell in force at 27; an attained age either side
# of the x cache; and the month before the valuation date, of the anchor cell in force,
# which modelx's cash flow residual refuses by name (R7, as M6's review decided), and of
# its twin, issued at the valuation date, which it answers with zero, the month being
# before issue.  modelx answers a month outside cover and a lag outside the pipeline with
# zero, refuses a code it does not take, and reads an age outside the bands at the nearer
# band.
COMPILED_ONLY = [
    (1, "net_cf", (1310,), ("ok", 0.0)), (1, "net_cf", (-1,), ("ok", 0.0)),
    (1, "pols_if_at", (0, 10), ("raised", "ValueError: invalid timing")),
    (1, "claims", (0, 10), ("raised", "ValueError: invalid kind")),
    (10, "pols_locked_init", (-1,), ("ok", 0.0)),
    (10, "pols_locked_init", (25,), ("ok", 0.0)),
    (1, "inc_band_at_age", (119,), ("ok", 100)), (1, "inc_band_at_age", (-1,), ("ok", 15)),
    (10, "check_net_cf_resid", (-1,),
     ("raised", f"ValueError: point_id {_extract_label(10)}: result_cf has no row at "
                f"month -1")),
    (1, "check_net_cf_resid", (-1,), ("ok", 0.0)),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    pipeline, the edits of the assumption tables, the References, [(position, cell,
    arguments)], the Data cells to read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    and its pipeline with it, so that a refusal naming a point by ``idx + 1`` names
    another; a case that edits the committed table or pipeline edits it first, by its own
    labels, and is then relabelled.  A position, not a label, since a table ``Data``
    refuses has no keys to give: each is the row's place in the table written,
    ``Projection``'s ``idx``, which the test indexes ``Projection`` by in modelx too.  A
    case that sets an int Reference to a value the compiled model cannot hold as set is
    left out (:func:`_held_compiled`), and held by itself instead (:data:`UNHELD`).
    """
    committed = _committed()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def lines(edit=None):
        pipeline = _committed_pipeline()
        return _relabel_pipeline(edit(pipeline) if edit is not None else pipeline)

    def at(point):
        return list(committed.index).index(point)

    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), lines(), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, _ in PIPELINE_MALFORMED:
        cases.append((case, extract(), lines(edit), None, {}, [(at(10), "result_cf", ())],
                      ("locked_pipeline",)))
    cases.append(("shares summing past 1 by twice the tolerance", extract(),
                  lines(_moved_share(10, 2e-10)), None, {}, [(at(10), "result_cf", ())],
                  ("locked_pipeline",)))
    for case, edit, pipeline_edit, point, lag, _ in PIPELINE_LAGS:
        cases.append((case, extract(edit), lines(pipeline_edit), None, {},
                      [(at(point), "pols_locked_init", (lag,)), (at(point), "net_cf", (0,)),
                       *[(at(point), cell, ()) for cell in ("result_cf", "proj_len")]], ()))
    for case, file, edit, cell, _, point in UNREADABLE:
        cases.append((case, extract(), lines(), {file: edit}, {},
                      [(at(point), "result_cf", ())], (cell,)))
    for case, edit, refs, point, _, _ in NOT_ISSUED:
        if _held_compiled(refs):
            cases.append((case, extract(edit), lines(), None, refs,
                          [(at(point), cell, ()) for cell in ("result_cf", "proj_len")],
                          ()))
    for case, edit, refs, point, _, outcome in LEDGER_CAPS:
        if outcome not in ("edge", "closes"):
            cases.append((case, extract(edit), lines(), None, refs,
                          [(at(point), "result_cf", ())], ()))
    for case, refs, reads, outcome, _ in DOMAINS:
        if outcome == "refused" and _held_compiled(refs):
            cases.append((case, extract(), lines(), None, refs,
                          [(at(p), "result_cf", ()) for p in _reading(committed, reads)],
                          ()))
    for case, refs, point, _ in OFF_THE_RIDER:
        cases.append((case, extract(), lines(), None, refs, [(at(point), "result_cf", ())],
                      ()))
    for case, refs, reads in LOADINGS:
        cases.append((case, extract(), lines(), None, refs,
                      [(at(p), "result_cf", ()) for p in _reading(committed, reads)], ()))
    moved = _label(committed, "derived", 1, 912)
    cases.append(("past its cover", extract(_set("duration_mth", [moved], 924)), lines(),
                  None, {}, [(at(moved), "result_cf", ()), (at(moved), "proj_len", ())],
                  ()))
    youngest = at(_label(committed, "twin", 5, 0))
    for case, file, edit, refs, cell in (
            ("a read below the mortality table", MORT, _dropped(lambda t: t["age"] < 21),
             {}, "mort_rate"),
            ("a read below the stay table's all_ages rows", STAY,
             _written("age_from", 21, _stay("all_ages", 0)), {}, "hosp_stay_days"),
            ("a read below the stay table's age_band rows", STAY,
             _dropped(_stay("age_band", 0)), {"hosp_age_gradient": True},
             "hosp_stay_days")):
        calls = [(youngest, "result_cf", ()), (youngest, cell, (0,))]
        if file == MORT:
            calls.append((youngest, "mort_rate_at_age", (20.0,)))
        cases.append((case, extract(), lines(), {file: edit}, refs, calls, ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            table = edit(committed)
            pipeline = _committed_pipeline()
            cases.append((case, table, pipeline[pipeline["point_id"].isin(table.index)],
                          None, {}, [(NOT_HELD_POINT - 1, cell, args)], ("point_id",)))
    cases.append(("a timing no cell takes, inside the caches", extract(), lines(), None,
                  {}, [(0, cell, args) for cell, args in CODES_IN_CACHE], ()))
    for case, refs, s_point, cell, args in OVERFLOWS:
        twin = at(_label(committed, "twin", s_point, 0))
        cases.append((case, extract(), lines(), None, refs,
                      [(twin, cell, args), (twin, "result_cf", ())], ()))
    for tol in (math.nan, math.inf, -math.inf):
        cases.append((f"state_sum_tol at {tol}", extract(), lines(), None,
                      {"Data.state_sum_tol": tol}, [(at(10), "result_cf", ())],
                      ("locked_pipeline",)))
    future = at(_label(committed, "future", 7, -13))
    for horizon, kind in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), lines(), None,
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
# the compiled model does as it is set): each bound written with a fraction, from
# NOT_ISSUED, and the horizon written with one, from HORIZONS, held truncated toward 0,
# 12.5 as 12 and -0.5 as 0, which modelx refuses as not whole; and each not finite, from
# NONFINITE_DOMAINS, and the horizon not finite, which modelx refuses by name, raising as
# it is set.  The refusal test holds it to every value of an int Reference its cases leave
# out, and to no other.
UNHELD = [("issue_age_min", 20.5, ("ok", 20)), ("issue_age_max", 75.5, ("ok", 75)),
          ("omega_age_max", 118.5, ("ok", 118)), ("cycle_months_max", 24.5, ("ok", 24)),
          ("Data.future_horizon_mth", 12.5, ("ok", 12)),
          ("Data.future_horizon_mth", -0.5, ("ok", 0)),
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
    case of :data:`MALFORMED` and :data:`PIPELINE_MALFORMED`, refused by a projection and
    by the ``Data`` reader that checks the file, the shares summing past
    ``Data.state_sum_tol`` among them; every case of :data:`PIPELINE_LAGS`, by
    ``pols_locked_init`` at its lag, ``net_cf(0)``, ``result_cf`` and ``proj_len``; every
    case of :data:`UNREADABLE`, by a projection and by the ``Data`` cell that checks the
    table, so that a compiled ``Data`` cell refuses each value its modelx cell refuses;
    every case of :data:`NOT_ISSUED` the compiled model can hold, by ``result_cf`` and
    ``proj_len``, each bound written as a float among them; every ledger past its cap of
    :data:`LEDGER_CAPS`; every Reference of :data:`DOMAINS` outside its domain that the
    compiled model can hold, by the frame on every point that reads it, each switch at 2,
    0.5 and NaN, which the compiled model holds as the float it ships as, among them, and
    the bounds not finite held by :data:`UNHELD` instead; each rider's Reference not finite
    on a point without the rider (:data:`OFF_THE_RIDER`); the loadings one float past their
    edges and the whole numbers past them written as ints (:data:`LOADINGS`); a point past
    its cover; a read below each table, by the one cell that reads it, the mortality's
    engine cell among them; a label the vectors cannot hold, by ``Data.point_id``
    (:data:`NOT_HELD`); the timings of :data:`CODES_IN_CACHE`, inside the caches, which
    ``pols_if_at`` refuses by its own formula; the powers of :data:`OVERFLOWS` past the
    largest float, where the cell calls Python's own power where C's gives an infinity, so
    that it raises the platform's ``OverflowError`` as modelx does, where it would carry an
    infinity on; and ``Data``'s ``state_sum_tol`` not finite and ``future_horizon_mth``
    below the future point and below 0, by a projection and by the ``Data`` cell that reads
    each, a ``Data`` Reference set as a ``Projection`` one is.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, a timing and a kind past their codes, a lag past its
    cache either side, an age past the ``x`` cache either side, and the cash flow
    residual's month before the valuation date, on a point in force and on one not yet
    issued, each raising ``IndexError`` compiled, beside what modelx does.  And
    ``Projection``'s ``idx`` at the table's edges (:data:`IDX_EDGES`): one past the last row
    raises ``IndexError`` in both engines, compared by its type, the words being each
    engine's own, and ``-1`` is the last row in both, its every outcome the last row's and
    modelx's, which a build without bounds checks, or without Python's negative indices,
    would part from.  And the bounds and the horizon of :data:`UNHELD`, set as the compiled
    model cannot hold them, which it truncates or refuses as they are set, as the Projection
    and ``Data`` docstrings say: every value of an int Reference the cases above leave out,
    the horizons of :data:`HORIZONS` among them, and no other.

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the eight files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    committed = _committed()
    extract = committed.rename(index=dict(zip(committed.index, EXTRACT_LABELS)))
    lines = _relabel_pipeline(_committed_pipeline())
    position = {point: list(committed.index).index(point) for point in committed.index}
    cases.append(("compiled only", extract, lines, None, {},
                  [(position[point], cell, args) for point, cell, args, _ in COMPILED_ONLY],
                  ()))
    cases.append((IDX_CASE, extract, lines, None, {}, IDX_EDGES, ()))
    root = tmp_path / "refused"
    compiled_case(build, root / "base")
    jobs, wants = [], []
    for i, (case, table, pipeline, edits, refs, calls, data) in enumerate(cases):
        folder = temp_inputs(root / f"case{i:03d}", model_path(SEC), model_points=table,
                             model_point_file=TABLE,
                             edits={**(edits or {}), PIPELINE: pipeline})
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
        for (idx, cell, args), modelx_did, compiled_did in zip(calls, want, have,
                                                              strict=True):
            where = f"{case}: idx {idx}: {cell}{args}"
            if case == IDX_CASE:
                edges[idx, cell, args] = (modelx_did, compiled_did)
                if idx == 25:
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
        if idx == -1 and outcomes != edges[24, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[24, cell, args]}")
    assert edges[-1, "point_id", ()][0] == ("ok", EXTRACT_LABELS[-1]), edges
    assert not found, "\n".join(found[:40])
    assert refused == sum(len(calls) + len(data) for *_, calls, data in cases[:plain])
    left_out = {case for case, _, refs, *_ in NOT_ISSUED if not _held_compiled(refs)}
    left_out |= {case for case, refs, *_ in DOMAINS if not _held_compiled(refs)}
    bounds = ("issue_age_min", "issue_age_max", "omega_age_max", "cycle_months_max")
    assert left_out == {
        *(f"{ref} at {fraction}"
          for ref, fraction in zip(bounds, (20.5, 75.5, 118.5, 24.5))),
        *(f"{ref} at {case}" for ref in bounds
          for case in ("NaN", "infinity", "minus infinity"))}, left_out
    unheld = {(ref, repr(value))
              for refs in (*(refs for _, _, refs, *_ in NOT_ISSUED),
                           *(refs for _, refs, *_ in DOMAINS),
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

    With ``treat_prob`` NaN, set on the base ``Projection`` before any ItemSpace is made,
    the anchor cell's twin's treatment ledger and cash flow residuals are NaN in the
    compiled model as in modelx, the ledger's ``max`` written value first; and each of the
    seven compiled checks, a ``bint``, asking ``proj_len()`` for the frame, is refused the
    Reference with modelx's words, before it compares one.

    And each input of :data:`NAN_INPUTS`, a NaN and an infinite expense inflation, which
    the frame accepts: on the twin of S's anchor cell the inflation factor is E's in the
    last month before the valuation date's first anniversary and in that month, 1 and
    then NaN or an infinity, Python's power of the base, in the compiled model as in
    modelx; each residual is NaN in the months modelx's is, the cash flow statement's
    alone in some month; and each compiled check is modelx's bool, the cash flow
    statement's False and every other True.
    """
    build = sec_build(SEC)
    folder = _compiled_case(build, tmp_path / "nan")
    model = mx.read_model(folder, name=_name("nan_compiled"))
    try:
        model.Projection.treat_prob = math.nan
        key = _row_key(model, "twin", 1, 0)
        p = projection(model, key)
        calls = ([("check_treat_cap_resid", (0,)), ("check_net_cf_resid", (0,))]
                 + [(check, ()) for check, _ in CHECKS])
        want = [_did(lambda: p.cells[cell](*args)) for cell, args in calls]
    finally:
        _release_all(model)
        model.close()
    got = run_compiled(folder.parent, build.package.name,
                       {"refs": {"treat_prob": math.nan}, "calls": {key: calls}})
    assert got["exit"] == 0, got["stderr"]
    refusal = ("raised", "ValueError: point_id 1: treat_prob must be a number from 0 to 1, "
                         "not nan")
    for (cell, args), modelx_did, compiled_did in zip(calls, want, got["values"][key],
                                                      strict=True):
        if cell.endswith("_resid"):
            assert modelx_did[0] == compiled_did[0] == "ok", (cell, compiled_did)
            assert math.isnan(modelx_did[1]) and math.isnan(compiled_did[1]), cell
        else:
            assert compiled_did == modelx_did == refusal, (cell, compiled_did, modelx_did)
    for case, refs, s_point, failing in NAN_INPUTS:
        model = mx.read_model(folder, name=_name("nan_input_compiled"))
        try:
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            rate = refs["inflation_rate"]
            key = _row_key(model, "twin", s_point, 0)
            p = projection(model, key)
            calls = ([("inflation_factor", (t,)) for t in (11, 12)]
                     + [(resid, args) for check, resid in CHECKS
                        for args in _check_args(p, check)]
                     + [(check, ()) for check, _ in CHECKS])
            want = [_did(lambda: p.cells[cell](*args)) for cell, args in calls]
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
            if cell == "inflation_factor":
                e = (1.0 + rate) ** (args[0] // 12)
                assert repr(c) == repr(m) == repr(e), (case, args, m, c, e)
            elif cell in nan:
                assert math.isnan(c) == math.isnan(m), (case, cell, args, m, c)
                nan[cell] = nan[cell] or math.isnan(c)
            else:
                assert type(c) is bool and c == m == (cell not in failing), (case, cell, m,
                                                                            c)
        assert [check for check, resid in CHECKS if nan[resid]] == list(failing), (case,
                                                                                   nan)


# Where the NaN build of nan_build makes each residual NaN, by the formula
# test_a_check_fails_a_residual_that_is_not_a_number puts in its place, as an expression of
# the cell's month: either end of the frame, and either end of the months that hold a
# never-diagnosed policy, where the in-situ ledger's check starts and ends.  And the index
# each is NaN at on a point.
NAN_WHERE = {_nan_at_the_first_month: "t == 0",
             _nan_in_the_last_month: "t == proj_len() - 1",
             _nan_where_the_insitu_check_starts:
                 "pols_healthy_frac(t) > 0.0 and (t == 0 or not pols_healthy_frac(t - 1) > "
                 "0.0)",
             _nan_where_the_insitu_check_ends:
                 "pols_healthy_frac(t) > 0.0 and (t == proj_len() - 1 or not "
                 "pols_healthy_frac(t + 1) > 0.0)"}
NAN_INDEX = {_nan_at_the_first_month: lambda p: 0,
             _nan_in_the_last_month: lambda p: p.proj_len() - 1,
             _nan_where_the_insitu_check_starts:
                 lambda p: _check_args(p, "check_insitu_ledger")[0][0],
             _nan_where_the_insitu_check_ends:
                 lambda p: _check_args(p, "check_insitu_ledger")[-1][0]}


def _nan_ends(check):
    """The two formulas that make ``check``'s residual NaN at either end of its range."""
    if check == "check_insitu_ledger":
        return (_nan_where_the_insitu_check_starts, _nan_where_the_insitu_check_ends)
    return (_nan_at_the_first_month, _nan_in_the_last_month)


# The cells the NaN build feeds a NaN through, each at a place of its own, from 1: the two
# ledgers NAN_BOUNDS sets NaN in month 4, and each check's residual at either end of its
# range, as (cell, where, as an expression of its month).
NAN_FEEDS = (("treat_months", "t == 4"), ("adv_paid", "t == 4"),
             *((resid, formula) for check, resid in CHECKS for formula in _nan_ends(check)))


@pytest.fixture(scope="module")
def nan_build(tmp_path_factory):
    """``Cancer_JP_SEC`` compiled with a switch that sends a NaN through one cell of
    :data:`NAN_FEEDS`, in a copy of the product directory of its own: the compiled form of
    :func:`test_a_nan_that_reaches_a_bound_stays_nan`'s and
    :func:`test_a_check_fails_a_residual_that_is_not_a_number`'s models.

    The copy is the product directory's, its sample and spec among them, outside the
    tree, with an int Reference of ``Projection``'s, ``nan_feed``, 0, and at the head of
    each cell of :data:`NAN_FEEDS` a branch that returns NaN where ``nan_feed`` is the
    cell's place there, from 1, in the month its feed names, a residual's at the end of
    its check's range the formula names (:data:`NAN_WHERE`); built by the library's
    ``build_sec_cy.py`` in place.  The sample runs at ``nan_feed`` 0, so no branch is
    taken where the cells are typed, and each returns the float its cell returns.  The
    session's own build is the committed model's and is left as it is.  Returns the copy's
    directory and its package, or skips, as every compile test does, where nothing can
    compile.
    """
    tool = require_cython()
    root = tmp_path_factory.mktemp("nan_build")
    product = root / "products" / "cancer"
    shutil.copytree(model_path(SEC).parent, product,
                    ignore=shutil.ignore_patterns("__pycache__", "*_nomx*", "build", "*.so",
                                                  "setup.py"))
    source = product / SEC / "Projection" / "__init__.py"
    text = source.read_text(encoding="utf-8")
    cells = {node.name: node for node in ast.parse(text).body
             if isinstance(node, ast.FunctionDef)}
    branches = {}
    for place, (cell, where) in enumerate(NAN_FEEDS, start=1):
        where = where if isinstance(where, str) else NAN_WHERE[where]
        body = cells[cell].body
        first = body[1] if isinstance(body[0], ast.Expr) else body[0]
        branches.setdefault(first.lineno - 1, []).append(
            f"    if nan_feed == {place} and {where}:\n        return float(\"nan\")\n")
    lines = text.splitlines(keepends=True)
    for line in sorted(branches, reverse=True):
        lines[line:line] = branches[line]
    text = "".join(lines)
    assert text.count("\nidx = 0\n") == 1
    source.write_text(text.replace("\nidx = 0\n", "\nidx = 0\n\nnan_feed = 0\n"),
                      encoding="utf-8")
    package = tool.build(product, model=SEC)
    return product, package


def _fed_compiled(product, package, rows, tmp_path):
    """What the NaN build of :func:`nan_build` gives ``rows`` that is not as each row
    expects, or, compiled, not what modelx computes on the same copy: each row ``(case,
    the feed's place, the References set, the S point whose twin is read, the calls)``, a
    call ``(cell, arguments or a formula of NAN_INDEX, expect)``, ``expect`` None for the
    float NaN or False for the bool.  The compiled calls run in one child
    (:data:`REFUSALS_CHILD`), on a fresh instance of the compiled model a row, its
    References set first; the lines found, in the rows' order.
    """
    committed = _committed()
    position = {p: list(committed.index).index(_label(committed, "twin", p, 0))
                for p in S_POINTS}
    models, jobs, asked, found = [], [], [], []
    try:
        for case, feed, refs, s_point, calls in rows:
            model = mx.read_model(product / SEC, name=_name("nan_build"))
            models.append(model)
            model.Projection.nan_feed = feed
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            p = projection(model, position[s_point])
            these = []
            for name, args, expect in calls:
                args = ((NAN_INDEX[args](p),) if callable(args)
                        else tuple(_code(p, a) if isinstance(a, str) else a for a in args))
                these.append((name, args, expect, _did(lambda: p.cells[name](*args))))
            asked.append((case, these))
            jobs.append(({}, {"nan_feed": feed, **refs},
                         [(position[s_point], name, args) for name, args, *_ in these], ()))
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
    either end of its range, as in modelx
    (:func:`test_a_nan_that_reaches_a_bound_stays_nan`,
    :func:`test_a_check_fails_a_residual_that_is_not_a_number`).

    ``min`` and ``max`` keep their first argument unless a later one compares past it, and
    no comparison with NaN holds, so each bound, written second, keeps a NaN that reaches
    it: the mortality cap, the loading's floor, the treatment and 先進医療 draws, the
    top-up's cap, the 先進医療 residual's floor and the sex clamp; and a draw whose room is
    NaN is NaN (:data:`NAN_BOUNDS`).  Compiled, each is a C comparison of two doubles,
    which must keep Python's order: a ``fmin`` or a bound first would turn the NaN into
    the bound.  The References that feed a NaN run on a fresh instance with the Reference
    NaN, set before any ItemSpace is made; the sex clamp is asked at NaN; and no input the
    model accepts sends a NaN into a ledger, nor makes a residual NaN at one index, so the
    build of :func:`nan_build` feeds each ledger NaN in month 4 and each residual NaN at
    either end of its check's range (:data:`NAN_FEEDS`), all in one child
    (:func:`_fed_compiled`): every call of each row of :data:`NAN_BOUNDS` must give the
    float NaN, and each check of :data:`CHECKS` must be the bool False with its residual
    NaN at the first and at the last index of its range, on the twin of S's anchor cell,
    so that a compiled loop a month short, or late, fails; and each in modelx on the same
    copy at the same feed alike.
    """
    product, package = nan_build
    feeds = {feed: place for place, feed in enumerate(NAN_FEEDS, start=1)}
    rows = []
    for bound, ref, s_point, calls, put in NAN_BOUNDS:
        (feed,) = [feeds[(name, f"t == {month}")] for name, month in put] or [0]
        rows.append((bound, feed, {} if ref is None else {ref: math.nan}, s_point,
                     [(name, args, None) for name, args in calls]))
    rows += [(f"{check}, its residual NaN where {NAN_WHERE[formula]}",
              feeds[(resid, formula)], {}, 1, [(resid, formula, None), (check, (), False)])
             for check, resid in CHECKS for formula in _nan_ends(check)]
    assert len(rows) == len(NAN_BOUNDS) + 2 * len(CHECKS)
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
    """Each design at the contract's longest cover, and each chain head on a row of its
    own.

    The rows of :func:`_longest_rows`: the female composite and the female no-waiver
    design, each issued at 20 with both riders, now and 120 months on, 1,188 and 1,308
    months, each copied once for each of :data:`CHAIN_HEADS` under a label of its own, so
    that each head runs cold on an ItemSpace of its own: the count's chain through the
    three states, the locked and open shares, the cohort's share and the lapse ratio
    beside it, the 上皮内 allowance and its use, the treatment and 先進医療 ledgers, and
    ``net_cf`` over them.  Returns ``(rows, heads)``, each head ``(label, cell, its timing
    or None, the row's proj_len(), its t_entry())``.
    """
    rows, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for label, months, entry in frames:
        for cell, timing in CHAIN_HEADS:
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, timing, months, entry))
    return pd.concat(copies), heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7, K15).

    On the rows of :func:`_every_shape_rows`: the contract's longest cover, 1,188 months,
    on either design, the female composite and the female no-waiver design from 20 to her
    terminal age, both riders on, each issued now and 120 months on, its frame 1,308
    months, the longest ``proj_len()`` admits (JPLIB-SEC-PLAN.md §4, *Decided at the
    reviews of M10, M4 and Term's pool*).  Each chain head of :data:`CHAIN_HEADS`, cold in
    the last month, on a row of its own, runs its chain one cell a month from the end of
    the frame back to ``t_entry()``, as many cells deep and at most
    :data:`CHAIN_OVERHEAD` more in modelx on a model just read
    (:class:`TestTheColdChains`), with every switch that ships off on
    (:data:`SWITCHED_ON`).  The frame ends where cover ends on either design, so the
    chains are deepest in the frame's last month.  Compiled each runs on the C stack,
    which the interpreter's recursion limit does not count.  1 MiB is the stack MSVC gives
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
    rows, heads = _every_shape_rows()
    folder = _compiled_case(build, tmp_path / "longest", rows)
    model = mx.read_model(folder, name=_name("longest"))
    calls, want = {}, {}
    try:
        for ref, value in SWITCHED_ON.items():
            setattr(model.Projection, ref, value)
        for label, cell, timing, months, entry in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
            args = (months - 1,) if timing is None else (months - 1, _code(proj, timing))
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            del proj
            _release(model, key, collect=True)
    finally:
        _release_all(model)
        model.close()
    assert {cell for _, cell, *_ in heads} == {cell for cell, _ in CHAIN_HEADS}
    assert {months for *_, months, _ in heads} == {1188, 1308}
    job = {"refs": SWITCHED_ON, "calls": calls}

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
    ``Projection``, the anchor cell's twin at ``idx`` 0, the anchor cell in force 27
    months, at ``idx`` 9, made before, and the anchor cell in force 51 months, at ``idx``
    10, made after, so that a modelx-cython that began to clear caches would be seen here,
    and the advice changed with it.  A compiled value meets modelx's as C4 holds it
    (:func:`_as_modelx`), and one the compiled model kept, its own value of before,
    identically.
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
        before = (p.expenses(12), projection(model, 9).expenses(12))
        p.inflation_rate = 0.0
        fresh = (p.expenses(12), projection(model, 9).expenses(12),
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
    modelx's: point 10's description, the anchor cell in force 27 months with its state and
    its locked cohorts at the valuation date, its first twelve rows of cash flows, counts
    and ledgers; point 3's, the 定期 point; and the block's lines for each point, its first
    twelve rows and its first twelve projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("10",), ("3",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "10", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
