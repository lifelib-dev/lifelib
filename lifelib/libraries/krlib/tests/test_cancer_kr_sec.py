"""In-force tests for Cancer_KR_SEC: the splice, future business, counts, regeneration.

``Cancer_KR_SEC`` is ``Cancer_KR_S`` taught to run in force at a valuation date
(KRLIB-SEC-PLAN.md, milestone M11, after Term's M1, Medical's M9 and JPLIB-SEC-PLAN.md's
Cancer), and represented so that it compiles under modelx-cython (milestone M12, the C
step, after Term's M2 and Medical's M10), which left the numbers as the E step made them.
It runs on two clocks: ``t`` counts months from the valuation date, the same month for every model
point, and ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t``.  A model point may be a policy already in force at the
valuation date, in any month, one issued at it, or one to be issued after it, as in
``basiclife/BasicTerm_SE``.  A policy in force opens with its state beside its count, each
measured at the valuation instant: the share never diagnosed with an invasive cancer; the
**diagnosed cohorts** of the last five select years, by the months since their diagnosis,
the 일반암 (general, premium waived) and the 특정소액암 (named small-amount, still paying)
lives of each, in the companion ``diag_cohorts_sec.csv``; each diagnosed state's ultimate
bucket; the probability the once-only 유사암 (cancer-like) benefit is unused; the
계약자적립액 (policyholder's account); and on the 10년 갱신형 (ten-year renewable) flag the
repricing its renewals have given.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Cancer_KR_S``, and ``test_model_conventions_kr.py``
asserts that cell by cell on the twins of S's ten new-business points (T1), so every golden
of ``test_cancer_kr.py`` holds on this model with no number copied.  The conventions also
hold the SEC family's other rules: every frame opens at ``t = 0``, ``pols_if`` is the
``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new business, new business
enters once, and nothing happens before issue.  This module holds the rest of the plan's
tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``.  The months straddle the product's events (KRLIB-SEC-PLAN.md §6.5,
  *Splice months*): the 면책기간 (waiting period) and the first stock, the 감액기간 (reduced
  benefit period) and the anniversary, the thirteen-month delay to the first graduation,
  each select bucket first entered, the cohorts full and the ultimate opened, the
  surrender charge run off, the payment ends, the 갱신 (renewal), the account exhausted,
  and the frame's last two rows.  A graduation at the valuation instant is in the opening
  state, so the graduation flows read 0 at ``t = 0`` on a point in force and are compared
  from ``t = 1`` (§6.5, *Decided* 2); the 유사암 ledger's use is compared by its increments;
  and ``treat_cum_pp``, keyed by the months since a diagnosis, at its own months (*Decided*
  3).  Every assumption that ships off or at zero is on in both models:
  :data:`SPLICED_REFS`.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to
  ``t_entry()``, at the contract's longest cover, where ``Cancer_KR_S``'s buckets ran two;
  and no cell a chain recurses through formats a refusal.
* T4, the count algebra: the count rolls forward through new business, deaths, lapses and
  the maturity at the 100세 계약해당일, ``result_pols`` is S's report with the new business
  beside it, multiplying ``policy_count`` by 2.5 multiplies every flow and every counted
  cell by 2.5 and moves no value per policy, the account among them, and the checks, whose
  tolerances scale with the policies, close on ten million.
* T5, validation: each malformed row of the table and each malformed cohort is refused as it
  is read, naming its point or its lines, a code, a menu or a state no policy can hold
  among them; each assumption table, malformed or holding a value that is not a number in
  its range, is refused before a value of it is read, naming its lines; the future horizon
  and the state sum's tolerance are References held to their domains; a point past its
  frame, one the contract does not issue, cohorts that do not hold their point's lags, and
  a point under a Reference outside its domain are refused by the frame, each value just
  past a bound and written as an int, each loading's bound at its edge found float by
  float; a grid's far age is refused, and a grid moved whole to far ages read at its own
  span; each Reference that
  some point would read as another is refused on every point; the edges of the interface
  are accepted; and so is every state ``Cancer_KR_S`` reaches, on each set of inputs on
  which those states differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` and
  ``diag_cohorts_sec.csv`` are what the generator makes of ``Cancer_KR_S`` and its table as
  they stand.
* Then the product's own facts: the two clocks on the shipped points; expense inflation on
  the valuation clock; acquisition and the initial commission on new business alone,
  renewal commission, the 면책기간, the 감액기간 and the premium's end on the policy clock;
  the validity adjustment made on new business alone; the committed rows continuing their S
  points; the state read rather than recomputed, each column by value and in each of its
  readers, from rows read from ``Cancer_KR_S`` under References of their own
  (UKLIB-SEC-PLAN.md K14); the mortality cap binding in both models; each floor written
  value first and each check failing a NaN; the values outside cover; the block; an
  in-force extract; the runner; the docstrings; the shared input tables; and what the
  default grid reaches.
* The C step's representation, in modelx: the claims total, a code of its own, the risk
  premium's seven kinds and the two diagnosed states' six buckets, the sums S takes with
  ``sum``, are S's bits, written out as ``sum`` compensates from Python 3.12: Python
  3.11's ``sum`` adds left to right, and there S's sums part from these, so their bits
  skip, naming 3.11, and the rest is held; each sum is S's order written out on rows where
  the reverse parts from it, and the claims total and the risk premium S's infinity where
  each passes the largest float; each decode is S's reading of its text, on every value a
  column can hold; each array holds its table as S reads it on tables that move every
  array, the tier table's four ratios apart among them; the padded arrays hold
  NaN where no file does, and each reader refuses a key outside its array, the mortality
  array held from the table's first age; each ``Data`` vector is the int64 or float64 its
  docstring states, of the shape and from the source it states, and each code the value
  the *Codes* table states; each parameterless cell returns a Python number; the spec's
  sizes and the sample's recursion limit are what their comments derive; the runner
  rebuilds exactly when a source is newer; what the vectors cannot hold, or a cell cannot
  take, is refused; and a power past the largest float raises Python's own error.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid's
  core, where the mortality cap binds, at the contract's extremes, at the in-force
  interface's edges, where the claims total and the risk premium pass the largest float
  and where a sum's order shows, on tables that move every array and on keys written as
  floats, each with the model's ``also``, every code no swept cell reads, which a test
  holds to the codes each cell takes in modelx, row by row, and each row projecting in its
  chunk; the mortality array from the table's first age; a residual NaN reaching its
  check; the refusals, message for message, each naming its point's label on an extract;
  the deepest cold call of each chain on a 1 MiB stack, the row in force at 4 among them;
  a Reference set late; and the runner.  ``test_compiled_conventions_kr.py`` holds C3, C4
  on the committed points, with the same ``also``, and the release.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``kr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (KRLIB-SEC-PLAN.md KR6).  T2 and T3 over every S point
at every month, about 400 cases, run by default on a core, chosen so that between them they
reach every branch, every opening-state column, every kind of valuation month and both
sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The core's rows are taken where the
frames are short, on the oldest point and late in cover, as far as each event allows.  The
other cases, and the rules test's scan of their rows, carry the ``sec_full`` marker and are
skipped, with the reason shown, unless ``KRLIB_SEC_FULL=1`` is set.  So do the other cases
of the tests over the committed points and of the Reference tests beyond one a Reference
(``GRIDS``).  They are never dropped: one leg of the CI matrix sets it, and
``KRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/krlib/tests/test_cancer_kr_sec.py`` runs them alone.

**Memory.**  A point of this model holds about 170 cached values a month, its twelve select
buckets and their graduations among them, and its committed points run 1 to 1,021 months:
swept together they hold 5.2 GiB, past KR6's 4.5.  So no fixture holds the committed model
swept.  One pass, ``committed``, sweeps each committed point once, in table order, under a
lowered recursion limit, records what the tests over the committed points read of it, its
reports among them, and its comparison with S, and releases it before the next; the tests
assert on the record.  The splice's models, the cold chains' and the history's are scoped
to the classes that read them, and each row is released once read (``_release``), as
``run_sec.py --block`` releases its points.  The compiled comparisons take a few rows at a
time (``C4_CHUNK``), each removed before the next.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest`` reads S under its default name, and reading a model under a name in use
renames the open one.  No test writes inside the library tree: every changed input goes
through ``kr_sec_support.temp_inputs`` into a temporary directory, because a CSV added
beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``kr_registry.point_keys`` and the ItemSpaces from
``kr_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing, a kind, a tier or a share is passed
through ``_code``, which gives the model's int Reference of its name, as at stage ``"EC"``,
where the string was at stage ``"E"``; every comparison with S passes
``kr_sec_support.codes`` and the spec's ``twin_arg_map``, which maps S's total and its
lower-case tiers and shares to their codes' names.

What jplib's Cancer module holds that this one does not, and why: the 先進医療 and
treatment-month ledgers and their caps, the cycle of repeat payments and its pipeline, and
the selective lapse and the issued cohort's share it reads, none of which ``Cancer_KR_S``
has.  What it holds in their place: the diagnosed cohorts, two columns of 60 lags fixed by
S's formulas, read at twelve different months a bucket; the twelve buckets, each one cell a
month; the floored account; and the bounds on the incidence loading's two paths.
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
import types
import warnings

import modelx as mx
import numpy as np
import pandas as pd
import pytest

import kr_registry
from kr_registry import model_path, point_keys, projection
from kr_sec_support import (
    _CANCER_CODED, SEC_SPECS, TWIN_EXEMPT_DEFAULT, _cancer_c4_also, _float_texts,
    build_sec_table, check_generated, codes, compiled_case, compiled_mismatches,
    exact_here, fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns,
    reporting_cells, run_compiled, sweep, temp_inputs, twin_mismatches)

SEC, TWIN = "Cancer_KR_SEC", "Cancer_KR_S"
TABLE, COHORTS = "model_point_table_sec.csv", "diag_cohorts_sec.csv"
MORT, INC, SHARE = "mort_table.csv", "incidence_table.csv", "tier_share_table.csv"
TIER, SURV, CARE, LAPSE = ("tier_table.csv", "survival_table.csv", "care_table.csv",
                           "lapse_table.csv")
SPEC = SEC_SPECS[SEC]

# S's ten new-business points: the anchor cell, male 40, 20년납, every module on (1); its
# female twin (2); the 10년 갱신형 flag, 전기납, no 면책기간 and no 감액기간 (3); female 30 on
# the two-year 감액기간 (4); the youngest issue age, 15, the longest cover (5); the oldest,
# 65, on a 10년납 (6); the diagnosis-only shape, female 55, 전기납 (7); the
# treatment-cost-only shape, no diagnosis module (8); the 표준형 surrender basis, no
# 감액기간 and no premium waiver, female 50 (9); and the 30년납 at the 70% 유사암 ratio on the
# two-year 감액기간 (10).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)

# Each S point's frame from issue, Cancer_KR_S's proj_len(), 12 (100 - x) + 1 months, its
# last row the 100세 계약해당일.
FRAME = {1: 721, 2: 721, 3: 721, 4: 841, 5: 1021, 6: 421, 7: 541, 8: 661, 9: 601, 10: 781}

# T2's months (KRLIB-SEC-PLAN.md §6.5, *Splice months*): 1 to 4, inside the 면책기간, cover
# attaching at 3 and the first stock at 4; 11 to 13, the 감액기간's end, the anniversary and
# renewal commission; 15 to 17, the thirteen-month delay, the first graduation, of the
# month-3 cohort, at 16; 23 to 25, the 24-month 감액기간's end; 27 to 29 and 52, buckets 3 and 5
# first entered; 60 to 65, the cohorts full at W + 60, 63, the ultimate opened at 64, and 60
# to 62 on the point without a 면책기간; 83 to 85, the surrender charge run off; 119 to 121, the
# 10년납 end and the first 갱신; 239 to 241, the 20년납 end, premiums stopping, the lapse stepping
# and the 미지급형 value jumping; 359 to 361, the 30년납 end; 446 to 448, the anchor's account
# exhausted at 447; and 599 to 601, the fifth 갱신, the last that leaves the 갱신형 point a frame
# of more than ten years.  Then each point's own: the frame's last two rows, its last
# covered month and the 100세 계약해당일, a frame of two rows and of one.  A month at or past a
# point's frame is left out.  T3's: issued one month on, which puts the policy anniversaries
# a month off the valuation years, and twelve, which puts them back on; and later, more than
# a year after the valuation date and at the horizon itself (USLIB-SEC-PLAN.md §7.1, *Record
# — M14*, *Splice grid*).
SPLICE_MTHS = (1, 2, 3, 4, 11, 12, 13, 15, 16, 17, 23, 24, 25, 27, 28, 29, 52, 60, 61, 62,
               63, 64, 65, 83, 84, 85, 119, 120, 121, 239, 240, 241, 359, 360, 361, 446,
               447, 448, 599, 600, 601)
END_MTHS = (2, 1)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((9, 13), (6, 13), (6, 120), (3, 13))

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input Cancer reads on the valuation clock (D7): S steps it
# on the policy anniversaries from issue and SEC on the valuation date's, so at the shipped
# 2% the maintenance expense of a point opened at d differs between the two by design, and
# at 0 both factors are 1; the inflation test holds the clock on its own.  Every assumption
# that ships off or at zero is on: the validity adjustment, made on new business alone; the
# 갱신형 repricing at 5%, so that a point in force carries the factor its renewals gave;
# the diagnosed lapse loading at 1.5, which reaches the no-waiver point's diagnosed lives;
# and the incidence loading at 1.2, which moves every state the cohorts hold.  The identity
# does not depend on the values, only on both models having the same ones.
SPLICED_REFS = {"inflation_rate": 0.0, "void_adjust": 1.0, "renew_reprice_rate": 0.05,
                "lapse_canc_factor": 1.5, "inc_be_factor": 1.2}

# The References the K14 row was read from S under (SPEC.derived_refs): the 갱신형 point at
# 245 under a 5% repricing, its two renewals' 1.1025 carried.
K14_REFS = {"renew_reprice_rate": 0.05}
assert list(SPEC.derived_refs.values()) == [K14_REFS]


def _s_table():
    """S's committed table, indexed by point_id."""
    return pd.read_csv(model_path(TWIN).parent / "model_point_table.csv",
                       index_col="point_id")


# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own last ones.  T3's cases, as (S point, k).
SPLICES = tuple(("derived", p, d) for p in S_POINTS
                for d in sorted({*SPLICE_MTHS, *(FRAME[p] - e for e in END_MTHS)})
                if 0 < d < FRAME[p])
FUTURES = tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS) + LATE_FUTURES

# The default run's cases (the module docstring), each with what it is there for, on the
# shortest frames each event allows.  The rest of SPLICES and FUTURES run with
# KRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 6, 2): "the oldest point inside its 면책기간, cover attaching at t = 1",
    ("derived", 6, 16): "the first graduation at the valuation instant, held in bucket 2",
    ("derived", 6, 64): "the cohorts full and the ultimate opened at the instant",
    ("derived", 6, 120): "the 10년납 end at t = 0, the 미지급형 value jumping",
    ("derived", 3, 599): "the 갱신형 point a month before a 갱신, its repricing carried",
    ("derived", 3, 600): "the 갱신형 point's 갱신 at t = 0, at today's rate",
    ("derived", 1, 447): "the anchor's account exhausted at t = 0",
    ("derived", 9, 239): "the no-waiver 표준형 point's last paying month",
    ("derived", 8, 600): "the point without the diagnosis module",
    ("derived", 7, 540): "the diagnosis-only point's 100세 계약해당일, a one-row frame",
    ("derived", 10, 779): "the 30년납 70% 유사암 point's last covered month",
}
CORE_FUTURES = {
    (6, 1): "issued a month off the valuation anniversaries",
    (6, 12): "issued on them, a year on",
    (6, 13): "more than a year on, no renewal commission before issue",
    (6, 120): "issued at the horizon",
    (3, 1): "the 갱신형 point before its first 갱신, its duration below 1 at the instant",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("KRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "KRLIB_SEC_FULL=1 (KRLIB-SEC-PLAN.md KR6)"))

# The tests below that would run over every committed point, T4's two and the float keys',
# run the core's by default and the rest on the full grid (GRIDS), so that the default run
# stays near KR6's five minutes: the anchor's account exhausted, 447; the oldest point at
# its 10년납 end, 120; the no-waiver 표준형 point at 84, its surrender charge run off; and
# the no-waiver point issued 13 months on; each by what it is, among which every counted
# cell is nonzero (CORE_POINTS, below the helpers).
CORE_ROWS = (("derived", 1, 447), ("derived", 6, 120), ("derived", 9, 84),
             ("future", 9, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  The graduation flows are 0 at t = 0 on a row in force, their
# cohorts in the opening state, and are compared from t = 1 (_grad_steps); similar_used
# opens at the tier consumed before the valuation date and is compared by its increments
# (_similar_steps); and treat_cum_pp and its check are keyed by the months since a
# diagnosis, a clock no valuation date moves, and are compared at their own months
# (_clockless_steps).  void_prob, the validity adjustment's share voided at issue, is S's
# on new business and 0 on a point in force, made on new business alone by design (§6.5);
# T3 compares it, and the validity adjustment's test holds it in force.  Both tests compare
# result_pols column by column too.
GRADUATIONS = frozenset({"waived_grad", "minor_grad"})
CLOCKLESS = frozenset({"treat_cum_pp", "check_treat_ledger_resid"})
FUTURE_EXEMPT = (TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len", "similar_used"}
                 | GRADUATIONS | CLOCKLESS)
SPLICE_EXEMPT = FUTURE_EXEMPT | {"void_prob"}

# The cells the shipped expense inflation moves on a row restated in force, and the
# result_cf columns made of them: at the shipped References the only places a committed row
# departs from S, by design (D7).  The factor, the maintenance expense, the expenses and the
# net cash flow; the account, which is charged no expense, and every count are not among
# them (_continues_s).
INFLATION_CELLS = frozenset({"inflation_factor", "maint_expenses", "expenses", "net_cf",
                             "result_cf"})
INFLATED = ("expenses", "net_cf")

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds each at its floor, a tenth of the tolerance its
# check holds it to (RESIDUAL_SCALES, FLOOR_SHARE), and every other cell at none
# (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_cancer_roll_fwd_resid",
                       "check_canc_dur_ledger_resid", "check_similar_ledger_resid",
                       "check_treat_ledger_resid", "check_tier_shares_resid",
                       "check_waiting_period_resid", "check_cv_floor_resid",
                       "check_net_cf_resid", "check_hosp_cap_resid"})

# Each residual's check and the tolerance it holds the residual to, as the check states it,
# by what it scales with: the counts' roll-forwards, roll_fwd_tol times the policies,
# max(policy_count(), 1); the cash-flow statement's, a residual of money, times the sum
# assured too; the surrender value's bounds, money per policy, roll_fwd_tol of the sum
# assured; and the ledgers, the tier shares, the claims inside the 면책기간 and the stay cap,
# roll_fwd_tol, as Cancer_KR_S holds them.  A comparison with S holds each residual to a
# floor of FLOOR_SHARE of that tolerance, ten times inside it, so that the floor compares
# what the check would not (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, refined),
# and the splice's floor test holds it at least ten times above the largest parting the
# grid it runs measures.  On the full grid, 449 rows, the three figures, each at the row
# where the parting is the largest share of its tolerance:
#
#   residual                       tolerance    floor        largest parting
#   check_net_cf_resid             5.0e-3 won   5.0e-4 won   5.8e-11 won, point 6 at 1
#   check_cv_floor_resid           3.0e-3 won   3.0e-4 won   0
#   check_waiting_period_resid     1e-10 won    1e-11 won    0
#   check_pols_roll_fwd_resid      1e-10        1e-11        3.4e-16, point 10 at 13
#   check_cancer_roll_fwd_resid    1e-10        1e-11        6.9e-17, point 1 at 121
#   check_canc_dur_ledger_resid    1e-10        1e-11        3.1e-17, point 6 at 2
#   check_similar_ledger_resid     1e-10        1e-11        6.0e-15, point 5 at 1019
#   the treatment ledger's, the tier shares' and the stay cap's: 1e-10, 1e-11 and 0.
#
# The statement's tolerance is roll_fwd_tol of point 6's sum assured, 50,000,000 won, the
# surrender value's of the anchor's, 30,000,000; every count on the grid is one policy or
# less, so the counts' tolerances are roll_fwd_tol itself.
RESIDUAL_SCALES = {
    "check_pols_roll_fwd_resid": "count", "check_cancer_roll_fwd_resid": "count",
    "check_canc_dur_ledger_resid": "count", "check_net_cf_resid": "money",
    "check_cv_floor_resid": "sum assured", "check_similar_ledger_resid": "one",
    "check_treat_ledger_resid": "one", "check_tier_shares_resid": "one",
    "check_waiting_period_resid": "one", "check_hosp_cap_resid": "one"}
assert set(RESIDUAL_SCALES) == RESIDUALS
FLOOR_SHARE = 0.1

# The decrement rates, none of which a count may evaluate before issue (R1, D4).  Each
# guards itself, answering 0 outside the frame before any table is read, and the guard test
# holds those values (OUTSIDE_COVER); a recursion based at t == 0 rather than at t_entry()
# would still evaluate them before issue, and give the right numbers.
DECREMENT_RATES = ("mort_rate", "mort_rate_mth", "lapse_rate", "lapse_rate_mth",
                   "inc_rate", "inc_rate_gen_mth", "inc_rate_minor_mth")

# The cells that scale with policy_count.  Every other cell is a value per policy, a share
# per policy counted, a rate, a clock or a flag, and must not move when the count does: the
# account, the surrender value, the 유사암 ledger and its use, the risk premium and every
# *_frac share among them.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_new_biz", "pols_healthy", "pols_waived_dur",
    "pols_minor_dur", "waived_grad", "minor_grad", "pols_waived_exp", "pols_minor_exp",
    "pols_waived", "pols_minor", "pols_cancer", "pols_if", "pols_if_at", "pols_death",
    "pols_lapse", "pols_maturity", "pols_payer", "pols_diag_dur", "diag_gen_h",
    "diag_minor", "diag_first", "diag_gen_m", "diag_gen", "diag_high", "diag_similar",
    "premiums", "claims", "maint_expenses", "expenses", "claim_expenses", "commissions",
    "net_cf", "check_pols_roll_fwd_resid", "check_cancer_roll_fwd_resid",
    "check_canc_dur_ledger_resid", "check_waiting_period_resid", "check_net_cf_resid",
    "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the three
# states, the month's deaths, lapses and maturities, the diagnoses, the 유사암 ledger, S's
# rates and the account; and the outflows the count leaves by.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_healthy", "pols_minor", "pols_waived",
               "pols_death", "pols_lapse", "pols_maturity", "diag_gen", "diag_high",
               "diag_minor", "diag_similar", "similar_avail", "inc_rate", "mort_rate",
               "lapse_rate", "av_pp", "cv_pp", "cv_std_pp", "surr_chg_pp"]
OUTFLOWS = ["pols_death", "pols_lapse", "pols_maturity"]
PER_POLICY = ["similar_avail", "inc_rate", "mort_rate", "lapse_rate", "av_pp", "cv_pp",
              "cv_std_pp", "surr_chg_pp"]

# S's three timings and BEF_NB, the one running in force adds; and the kinds, in result_cf's
# order, and the seven claims_frac takes.  S's total, claims(t), its kind None, is the code
# ALL here, as from the C step (M12).
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("DIAG_GEN", "DIAG_HIGH", "DIAG_MINOR", "DIAG_SIMILAR", "HOSP", "SURGERY", "TREAT",
         "DEATH", "LAPSE", "MATURITY")
FRAC_KINDS = KINDS[:7]

# What each cell holds outside the frame, before issue and from t = proj_len() on, as its
# docstring says: no flow, no count and no rate read at an age or a policy year the policy
# does not have.  The type is part of the value: a count is a float in every branch and a
# flag a bool, because the C step types a cell by the values it returns (USLIB-SEC-PLAN.md
# F3).  The guard test also calls pols_if_at at each timing, and claims at each kind and at
# None, its total, all 0.0.  The survival factors are 1 there, no rate being read.
OUTSIDE_COVER = {
    "is_active": False, "in_force": 0.0, "cover": 0.0, "cover_similar": 0.0,
    "mort_rate": 0.0, "mort_rate_mth": 0.0, "lapse_rate": 0.0, "lapse_rate_mth": 0.0,
    "lapse_rate_canc_mth": 0.0, "inc_rate": 0.0, "inc_rate_gen_mth": 0.0,
    "inc_rate_minor_mth": 0.0, "inc_rate_high_mth": 0.0, "inc_rate_similar_mth": 0.0,
    "minor_share": 0.0, "high_share": 0.0, "similar_share": 0.0, "surv_healthy": 1.0,
    "pols_healthy": 0.0, "pols_healthy_frac": 0.0, "pols_waived": 0.0, "pols_minor": 0.0,
    "pols_if": 0.0, "pols_if_frac": 0.0, "pols_death": 0.0, "pols_lapse": 0.0,
    "pols_maturity": 0.0, "diag_gen": 0.0, "diag_minor": 0.0, "diag_high": 0.0,
    "diag_similar": 0.0, "prem_payable": 0.0, "premiums": 0.0, "surr_chg_pp": 0.0,
    "prem_alloc_pp": 0.0, "risk_prem_pp": 0.0, "maint_expenses": 0.0,
    "claim_expenses": 0.0, "commissions": 0.0, "net_cf": 0.0, "premium_factor": 1.0}

# The clocks of the contract, which no guarded cell may evaluate at a month outside the
# frame: the policy year and the attained age the policy does not have there, at which a
# compiled model would read a table by an index past its bounds.  The reads that guard
# themselves are held by their values in OUTSIDE_COVER instead.
IN_COVER_ONLY = ("policy_year", "age")

# The opening state's scalars, in the table's order; the companion's columns; and the cells
# running in force and compiling add to Cancer_KR_S's, each of which the symbol map must
# name.
STATE = ("pols_healthy_init", "pols_waived_ult_init", "pols_minor_ult_init",
         "similar_avail_init", "av_pp_init", "premium_factor_init")
COHORT_COLUMNS = ("pols_waived_init", "pols_minor_init")
FRACS = ("pols_healthy_frac", "pols_waived_dur_frac", "pols_minor_dur_frac",
         "waived_grad_frac", "minor_grad_frac", "pols_waived_frac", "pols_minor_frac",
         "pols_if_frac", "diag_gen_h_frac", "diag_minor_frac", "diag_first_frac",
         "diag_gen_m_frac", "diag_gen_frac", "diag_high_frac", "diag_similar_frac",
         "claims_frac")
# And the cells compiling adds (the C step, M12): the label, the decoded sex and the three
# flags of a text, the month's excess survival, formed in Data, and the care table's five
# readers by select year.
COMPILED_CELLS = ("point_id", "sex_code", "is_gaengsin", "is_diag_waiver", "is_pyojun",
                  "excess_surv_mth", "hosp_adm_yr", "hosp_days_adm", "surg_open_yr",
                  "surg_closed_yr", "treat_hazard_yr")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "end_mth",
             "is_active", "pols_new_biz", *STATE, *COHORT_COLUMNS, *FRACS, *COMPILED_CELLS)

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached: the committed points'
# sweep runs about three dozen cells deep, the account read through the risk premium, the
# care claims and the twelve buckets into the graduations, and passes under this limit.  A
# backward recursion over the frame, through t + 1, opens a chain as long as the frame,
# and every committed frame but three runs 274 months or more.
CALL_DEPTH = 60

# The reads beyond t + 1 the model makes, as (reader, cell read): none.  The rules test
# admits no other.
LOOK_AHEAD = frozenset()

# The cells whose t is not a month from the valuation date, each admitted by name by the
# rules test: treat_cum_pp's is the months since a diagnosis at month 0, a function of the
# care table alone, read by check_treat_ledger over range(proj_len()) (§6.5, *Decided* 3).
OWN_CLOCK = frozenset({"treat_cum_pp", "check_treat_ledger_resid"})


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
    the S policy is the twin's.  A row read from S under References of its own, a K14
    row, is not among them: it records them in ``source_refs``, and :func:`_k14_label`
    finds it.
    """
    policy = table.at[s_point, "policy_id"]
    plain = (table["source_refs"].isna() if "source_refs" in table.columns
             else pd.Series(True, index=table.index))
    hit = table.index[(table["row_kind"] == kind) & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month) & plain].tolist()
    assert len(hit) == 1, f"{kind} rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


def _k14_label(table, s_point, month):
    """The ``point_id`` of the row generated from S point ``s_point`` at ``month`` under
    :data:`K14_REFS`, the spec's ``derived_refs``."""
    policy = table.at[s_point, "policy_id"]
    hit = table.index[(table["row_kind"] == "derived")
                      & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month)
                      & table["source_refs"].notna()].tolist()
    assert len(hit) == 1, f"K14 rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


def _row_key(model, kind, s_point, month):
    """The registry's key for that row of ``model``'s table (:func:`_label`)."""
    return _key(model, _label(model.Data.model_point_table(), kind, s_point, month))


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
    """The argument that selects timing, kind, tier or share ``label``: the model's int
    Reference of that name, as at stage ``"EC"``, else the string, as it was at ``"E"``."""
    value = proj.refs.get(label) if label in proj.refs else None
    return value if isinstance(value, int) and not isinstance(value, bool) else label


def _cohorts_held(model, point_id):
    """The number of lags ``model``'s companion holds for the row labelled ``point_id``:
    ``Data.diag_cohorts_count()`` read at the row's position, which the vector is held by
    at stage ``"EC"``, as every point vector is."""
    position = list(model.Data.model_point_table().index).index(point_id)
    return int(model.Data.diag_cohorts_count()[position])


def _committed():
    """The committed SEC table as the file holds it, unvalidated, indexed by point_id."""
    return pd.read_csv(model_path(SEC).parent / TABLE, index_col="point_id")


def _committed_cohorts():
    """The committed cohorts as the file holds them, unvalidated, on a default index."""
    return pd.read_csv(model_path(SEC).parent / COHORTS)


def _spec(derived=(), future=(), derived_refs=None):
    """The registered spec with its rows replaced: ``derived`` and ``future`` as given, and
    no row read under References of its own unless ``derived_refs`` names some.

    ``build_sec_table`` reads a ``derived_refs`` row by setting its References on S's
    ``Projection``, which drops every ItemSpace S holds, a swept point among them: a test
    that builds rows of its own builds none of the committed table's K14 row unless it
    asks.
    """
    return dataclasses.replace(SPEC, derived=tuple(derived), future=tuple(future),
                               derived_refs=dict(derived_refs or {}))


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is
# read, not how a flow is made: the oldest point at its 10년납 end, whose frame reads the
# mortality table from attained age 75, and the no-waiver point issued 13 months on, whose
# duration_mth is below 0 and whose policy years read every table from its issue.  The full
# grid compares the rest.
KEYED_POINTS = CORE_POINTS[1], CORE_POINTS[3]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, edits=None, cohorts=None):
    """A copy of the product directory whose SEC table is ``table``, its cohorts
    ``cohorts`` where given, other inputs changed by ``edits``, as
    :func:`kr_sec_support.temp_inputs` takes them; its SEC folder."""
    edits = dict(edits or {})
    if cohorts is not None:
        edits[COHORTS] = lambda _: cohorts
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, edits=None, cohorts=None):
    """Cancer_KR_SEC read from a copy whose SEC table is ``edit(_committed())``, other
    inputs changed by ``edits`` and its cohorts ``cohorts`` where given."""
    folder = _sec_inputs(tmp_path, edit(_committed()), edits, cohorts)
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


# The cells of Cancer_KR_S that its sweep reaches nowhere, and so that no comparison with S
# would see: S's pols_if_at at every timing, no S formula reading the count by a timing,
# S's pols_if being a sum of its states; and prem_int_rate_used, the 예정이율 the account is
# credited at, which no formula reads but the page and the statement name.  Every other S
# cell but policy_id is cached by S's sweep on every S point, the statement's cells, claims
# of each kind among them (KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 5; §6.5,
# *Review and rework*, finding 7).  policy_id, the row's label, is the generator's on a row
# restated, and T6 holds it.
STATEMENT_CELLS = ("prem_int_rate_used",)


def _sweep_s(proj):
    """Evaluate on an S point what the splice compares: the sweep, and the counts and
    :data:`STATEMENT_CELLS` more.

    :func:`kr_sec_support.sweep` reaches ``Cancer_KR_S``'s ``pols_if_at`` at no timing,
    since S's ``pols_if`` is a sum of its states and no S formula reads the count by a
    timing, nor ``prem_int_rate_used``; a cell S never evaluates is compared nowhere.  So
    the count at ``"BEF_DECR"``, ``"BEF_LAPSE"`` and ``"AFT_DECR"`` is evaluated here over
    the frame, and the statement's cells, so that the splice, the future comparison and the
    committed rows' compare them with S.  The timing is passed through :func:`_code`, so the
    same sweep serves an SEC point.
    """
    sweep(proj)
    timings = [_code(proj, timing) for timing in ("BEF_DECR", "BEF_LAPSE", "AFT_DECR")]
    for t in range(proj.proj_len()):
        for timing in timings:
            proj.pols_if_at(t, timing)
    for name in STATEMENT_CELLS:
        proj.cells[name]()


def _clock_map(sec_proj, month):
    """The ``arg_map`` a comparison of SEC row ``sec_proj`` with S from S month ``month``
    takes: the graduation flows' keys at the valuation instant skipped on a row in force,
    their cohorts held in the opening state (:func:`_grad_steps`), and every other key as
    the spec's ``twin_arg_map`` maps it (``kr_sec_support._cancer_args``)."""
    base = SPEC.twin_arg_map
    in_force = sec_proj.duration_mth_init() > 0

    def amap(name, args):
        if name in GRADUATIONS and in_force and args and args[0] == month:
            return None
        return args if base is None else base(name, args)
    return amap


def _mismatches(s_proj, sec_proj, month=0, **kwargs):
    """:func:`kr_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`kr_sec_support.codes`, which map S's timing, kind,
    tier and share names to the int codes the C step gave them, and the row's
    :func:`_clock_map`, which carries the spec's ``twin_arg_map``.  Every comparison of a
    row with S goes through here, so each took the C step's codes and map when they came
    (USLIB-SEC-PLAN.md §7.1, *Record -- M14*, *Carried into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=_clock_map(sec_proj, month), t_offset=month, **kwargs)


def _close(a, b, rtol=1e-9):
    """Whether two numbers agree to ``rtol`` relative with no absolute floor, NaNs
    together."""
    return a == b or (a != a and b != b) or abs(a - b) <= rtol * max(abs(a), abs(b))


def _tolerance(proj, name):
    """The tolerance the check of residual ``name`` holds it to on ``proj``
    (:data:`RESIDUAL_SCALES`)."""
    scale = RESIDUAL_SCALES[name]
    tol = proj.roll_fwd_tol
    if scale in ("count", "money"):
        tol = tol * max(proj.policy_count(), 1.0)
    if scale in ("money", "sum assured"):
        tol = tol * max(proj.sum_assured(), 1.0)
    return tol


def _floor(proj, name):
    """The floor a comparison holds residual ``name`` to on ``proj``: :data:`FLOOR_SHARE`
    of its check's tolerance (:func:`_tolerance`)."""
    return FLOOR_SHARE * _tolerance(proj, name)


def _grad_steps(s_proj, sec_proj, month):
    """Where SEC's graduation flows depart from S's from S month ``month`` on.

    A graduation at the valuation instant is in the opening state: S's
    ``pols_*_dur(month, k)`` holds ``*_grad(month, k - 1)`` already, so a row in force
    opens with each such cohort in the bucket it enters, and has none to graduate at
    ``t = 0`` (KRLIB-SEC-PLAN.md §6.5, *Decided* 2).  On a row in force each of
    ``waived_grad`` and ``minor_grad`` must be the float 0.0 at ``t = 0`` in each bucket
    1 to 5; and from ``t = 1``, or from ``t_entry()`` on a row not yet in force, each
    month must be S's at ``t + month``, to 1e-9 relative with no absolute floor, as
    :func:`_compare` holds every other cell.
    """
    found, first = [], sec_proj.t_entry()
    if sec_proj.duration_mth_init() > 0:
        for name in sorted(GRADUATIONS):
            for k in range(1, 6):
                got = sec_proj.cells[name](0, k)
                if got != 0.0 or type(got) is not float:
                    found.append(f"{name}(0, {k}) on a row in force: {got!r}, not 0.0")
        first = 1
    for name in sorted(GRADUATIONS):
        for t in range(first, sec_proj.proj_len()):
            for k in range(1, 6):
                a, b = s_proj.cells[name](t + month, k), sec_proj.cells[name](t, k)
                if not _close(a, b):
                    found.append(f"{name}({t}, {k}): S {a!r}, SEC {b!r}")
    return found[:20]


def _similar_steps(s_proj, sec_proj, month):
    """Where SEC's ``similar_used`` departs from S's, step by step, from S month ``month``
    on.

    S's ledger of the 유사암 tier used opens at 0 at issue; this model's opens at the tier
    consumed before the valuation date, ``1 - similar_avail_init()``, so the two are
    compared by their increments, each month's use, to 1e-9 relative, and the level at
    ``t_entry()`` by the identity with ``similar_avail``, which :func:`_compare` holds.
    """
    found = []
    first = sec_proj.t_entry()
    for t in range(first + 1, sec_proj.proj_len()):
        a = s_proj.similar_used(t + month) - s_proj.similar_used(t + month - 1)
        b = sec_proj.similar_used(t) - sec_proj.similar_used(t - 1)
        if not (_close(a, b) or abs(a - b) <= 1e-15):
            found.append(f"similar_used's step at t = {t}: S {a!r}, SEC {b!r}")
    if first < sec_proj.proj_len():
        level = sec_proj.similar_used(first) + sec_proj.similar_avail(first)
        if abs(level - 1.0) > 1e-12:
            found.append(f"similar_used and similar_avail at t_entry() sum to {level!r}")
    return found[:20]


def _clockless_steps(s_proj, sec_proj, month):
    """Where :data:`CLOCKLESS`'s cells depart from S's at their own months.

    ``treat_cum_pp(t)`` and ``check_treat_ledger_resid(t)`` take the months since a
    diagnosis at month 0, a cohort's own clock, which no valuation date moves
    (KRLIB-SEC-PLAN.md §6.5, *Decided* 3): each is compared at the same ``t`` in both
    models, over the SEC frame's months, exactly.
    """
    found = []
    for t in range(sec_proj.proj_len()):
        for name in sorted(CLOCKLESS):
            a, b = s_proj.cells[name](t), sec_proj.cells[name](t)
            if a != b:
                found.append(f"{name}({t}): S {a!r}, SEC {b!r}")
    return found[:20]


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in two passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock (:func:`_mismatches`).  Both
    to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11):
    a floor of 1e-9 passes an error of 1% in any value below 1e-7, and the diagnosed
    counts of a late bucket fall below 1e-8.  Then the cells of :data:`RESIDUALS` alone:
    their exact value is 0, and the computed one moves by an ulp of what it closes when an
    opening state comes back from the CSV one ulp off, each to its floor, a tenth of the
    tolerance its check holds it to (:func:`_floor`), as KRLIB-SEC-PLAN.md §4's *Decided at
    the review of M15* has it.  Then the
    graduation flows from ``t = 1`` (:func:`_grad_steps`), ``similar_used``'s increments
    (:func:`_similar_steps`) and the cells on a cohort's own clock at their own months
    (:func:`_clockless_steps`).  Returns the mismatch lines, empty when the row is S's.
    """
    found = []
    for report, keep in (("result_cf", columns), ("result_pols", None)):
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, month, exempt=exempt | RESIDUALS, atol=0.0)
    for name in sorted(RESIDUALS - exempt - CLOCKLESS):
        found += _mismatches(s_proj, sec_proj, month,
                             exempt=set(s_proj.cells) - {name},
                             atol=_floor(sec_proj, name))
    return (found + _grad_steps(s_proj, sec_proj, month)
            + _similar_steps(s_proj, sec_proj, month)
            + _clockless_steps(s_proj, sec_proj, month))


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions: frame by frame, then cell by cell over every cell of S's but
    :data:`SPLICE_EXEMPT`.  The shipped 2% expense inflation runs from issue in S and from
    the valuation date here (D7), so :data:`INFLATED`'s two columns, and
    :data:`INFLATION_CELLS`, differ by design and are left out; the inflation test holds
    them.  Every other column and cell must agree, to 1e-9 relative, with no absolute
    floor but on the residuals.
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
# default run's among them.
GRID = (*SPLICES, *(("future", p, -k) for p, k in FUTURES))
CORE_GRID = frozenset({*CORE_SPLICES, *(("future", p, -k) for p, k in CORE_FUTURES)})


# ---------------------------------------------------------------------------
# Memory: models scoped to the classes that read them
#
# A module's models are scoped to classes, each fixture releasing its points as it closes,
# since pytest holds a fixture's value through its teardown (JPLIB-SEC-PLAN.md §4, *Settled
# by WholeLife's E step*): the splice's two models are read for the class of tests that
# read them (TestTheSplice) and closed as it ends, and S as shipped, swept, for its own
# class (TestBesideS).  The committed model is the module's, read once and never held swept
# (the module docstring's *Memory*): the committed pass sweeps each point and releases it.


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

    Each fixture that sweeps a model calls this once its sweep is done, and the splice's
    S once more for each point it sweeps (:func:`_swept`), so that the collections after it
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
def sec_model():
    """Cancer_KR_SEC read in place, as committed, and never held swept.

    The committed pass (:func:`committed`) sweeps its points one at a time, and every
    other test that reads a point releases it once read, so that the model holds one point
    at a time (the module docstring's *Memory*).
    """
    model = mx.read_model(model_path(SEC), name=_name("sec"))
    try:
        yield model
    finally:
        _release_all(model)
        model.close()


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both.

    S is read from a copy of the product directory, as shipped, with the References set.
    SEC runs on the same assumption tables, and on a model point table and cohorts of its
    own, built by the generator from the registered spec with its rows replaced by the
    cases this run selects, the core or the full grid (:func:`_selected`), out of this S
    model, so each row opens with the state of the very run it is compared with.  No input
    table moves with ``d``: Cancer's one valuation-clock input is expense inflation, a
    Reference.  Each S point is swept by the first case that compares a row of it
    (:func:`_swept`), and stays swept, frozen out of the collector; each SEC row is
    projected by the case that compares it and released once compared (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its two
    models are closed as the class ends, their points released first
    (:func:`_release_all`).
    """
    root = tmp_path_factory.mktemp("spliced")
    s_folder = temp_inputs(root / "s", model_path(TWIN))
    s = mx.read_model(s_folder, name=_name("s_spliced"))
    for ref, value in SPLICED_REFS.items():
        setattr(s.Projection, ref, value)
    derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)]
    spec = _spec(derived, _selected(FUTURES, CORE_FUTURES))
    table, companions = build_sec_table(spec, s)
    sec = mx.read_model(_sec_inputs(root / "sec", table, cohorts=companions[COHORTS]),
                        name=_name("sec_spliced"))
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
    precedent is a call's as modelx's dependency graph records it.  :data:`OWN_CLOCK`'s
    cells, whose ``t`` is the months since a diagnosis, are no month from the valuation
    date, and are admitted by name: neither their arguments nor their precedents are read.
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
        if name in OWN_CLOCK:
            continue
        t_pos = cells.parameters.index("t") if "t" in cells.parameters else None
        for args in _cached_args(cells):
            if any(_month(a) and a < 0 for a in args):
                negative.append(f"{name}{args}")
            if t_pos is None:
                continue
            t = args[t_pos]
            for node in cells.preds(*args):
                if node.obj.name in OWN_CLOCK:
                    continue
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


def _wait(x):
    """The point's 면책기간, ``W``, the shorter of its own and the 일반암 tier's."""
    return x.tier_wait_months(_code(x, "GENERAL"))


def _floor_binds(x, t):
    """Whether the account's floor binds in month ``t``: its value before the floor,
    S's own expression, below 0."""
    if t <= x.t_entry():
        return False
    before = ((x.av_pp(t - 1) + x.prem_alloc_pp(t - 1) - x.risk_prem_pp(t - 1))
              * (1.0 + x.prem_int_rate) ** (1.0 / 12.0))
    return before < 0.0


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use: a
# point inside its 면책기간 and one without one, inside its 감액기간, the cohorts sparse and
# full, the ultimate opened, a cohort graduated at the instant, the repricing carried, a
# 갱신 and the 납입완료 at t = 0, the account exhausted at t = 0, the 유사암 tier partly used,
# and the 100세 계약해당일 alone.  In the frame, every branch and both sides of each min and
# max the full grid reaches: cover attaching and the 감액기간 ending inside the frame, a
# graduation from the cohorts held, from the frame's own diagnoses and into the ultimate,
# the account's floor binding and slack, the surrender charge running off and run off,
# premiums payable and stopped, the lapse past the payment term, the 미지급형's nil value
# and its value after paying, the 표준형's, a 갱신 and renewal commission's start in the
# frame, the validity adjustment, diagnosed lapses and the maturity; and on a 갱신형 row
# before its first 갱신, issued later, the two paths of the formulas' own that M12's review
# found the full grid alone reached (finding 8): proj_len()'s refusal of a repricing
# carried before the first 갱신, its second operand evaluated, and the second side of
# max(duration_mth_init() - 1, 0) there and in premium_factor.
AT_VALUATION = {
    "inside the 면책기간": lambda x: 0 < x.duration_mth_init() < _wait(x),
    "no 면책기간": lambda x: x.duration_mth_init() > 0 and _wait(x) == 0,
    "inside the 감액기간": lambda x: 0 < x.duration_mth_init() < x.reduction_months(),
    "the cohorts sparse": lambda x: 0 < x.duration_mth_init() - _wait(x) < 60,
    "the cohorts full": lambda x: x.duration_mth_init() - _wait(x) >= 60,
    "the ultimate opened": lambda x: (
        x.duration_mth_init() > 0 and x.pols_waived_ult_init() > 0.0),
    "a cohort graduated at the instant": lambda x: (
        x.duration_mth_init() > 0 and x.pols_waived_init(13) > 0.0),
    "the repricing carried": lambda x: x.premium_factor_init() > 1.0,
    "a 갱신 at t = 0": lambda x: (
        x.chassis() == "gaengsin" and x.duration_mth_init() > 0
        and x.duration_mth_init() % 120 == 0),
    "the 납입완료 at t = 0": lambda x: (
        x.pay_term() > 0 and x.duration_mth_init() == x.pay_months()),
    "the account exhausted at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.av_pp_init() == 0.0),
    "the 유사암 tier partly used": lambda x: x.similar_avail_init() < 1.0,
    "the 100세 계약해당일 alone": lambda x: x.proj_len() == 1,
}
IN_FRAME = {
    "cover attaching in the frame": lambda x, t: (
        t > x.t_entry() and x.duration_mth(t) == _wait(x) > 0),
    "the 감액기간 ending in the frame": lambda x, t: (
        t > x.t_entry() and x.duration_mth(t) == x.reduction_months() > 0),
    "a graduation from the cohorts held": lambda x, t: (
        x.duration_mth_init() > 0 and 1 <= t <= 12
        and any(x.waived_grad_frac(t, k) > 0.0 for k in range(1, 6))),
    "a graduation from the frame's own diagnoses": lambda x, t: (
        t - 13 >= x.t_entry() and x.waived_grad_frac(t, 1) > 0.0),
    "a graduation into the ultimate": lambda x, t: x.waived_grad_frac(t, 5) > 0.0,
    "the account's floor binding": lambda x, t: _floor_binds(x, t),
    "the account above its floor": lambda x, t: x.av_pp(t) > 0.0,
    "the surrender charge running off": lambda x, t: x.surr_chg_pp(t) > 0.0,
    "the surrender charge run off": lambda x, t: (
        x.is_active(t) and x.duration_mth(t) >= x.surr_chg_months()),
    "premiums payable": lambda x, t: x.prem_payable(t) == 1.0,
    "premiums stopped in cover": lambda x, t: (
        x.in_force(t) == 1.0 and x.prem_payable(t) == 0.0),
    "the lapse past the payment term": lambda x, t: (
        x.is_active(t) and x.policy_year(t) > max(x.pay_months() // 12, 2)),
    "the 미지급형's nil value while paying": lambda x, t: (
        x.cv_form() == "mijigeup" and x.pay_term() > 0
        and x.duration_mth(t) < x.pay_months() and x.cv_std_pp(t) > 0.0),
    "the 미지급형's value after paying": lambda x, t: (
        x.cv_form() == "mijigeup" and x.pay_term() > 0 and x.cv_pp(t) > 0.0),
    "the 표준형's value": lambda x, t: x.cv_form() == "pyojun" and x.cv_pp(t) > 0.0,
    "a 갱신 in the frame": lambda x, t: (
        x.chassis() == "gaengsin" and t > x.t_entry() and x.is_active(t)
        and x.duration_mth(t) % 120 == 0),
    "renewal commission starting in the frame": lambda x, t: (
        t > x.t_entry() and x.duration_mth(t) == x.comm_renewal_start),
    "the validity adjustment": lambda x, t: x.void_prob() > 0.0,
    "diagnosed lapses": lambda x, t: x.lapse_rate_canc_mth(t) > 0.0,
    "the maturity": lambda x, t: x.pols_maturity(t) > 0.0,
    "the 갱신형 refusal's second operand, before the first 갱신": lambda x, t: (
        x.chassis() == "gaengsin"
        and max(x.duration_mth_init() - 1, 0) // x.renewal_months == 0),
    "the second side of max(duration_mth_init() - 1, 0)": lambda x, t: (
        x.chassis() == "gaengsin" and x.duration_mth_init() - 1 < 0),
}


def _branches(x):
    """The names in :data:`AT_VALUATION` and :data:`IN_FRAME` that hold of row ``x``, the
    latter in some month of its frame on the books."""
    reached = {what for what, holds in AT_VALUATION.items() if holds(x)}
    frame = range(x.t_entry(), x.proj_len())
    return reached | {what for what, holds in IN_FRAME.items()
                      if any(holds(x, t) for t in frame)}


def _partings(s_proj, sec_proj, month):
    """``{residual: (parting, tolerance)}``: the largest absolute parting of each residual
    of :data:`RESIDUALS` between S point ``s_proj`` and SEC row ``sec_proj``, at every
    argument S cached inside the row's frame, on SEC's clock, or at the same month for
    those on a cohort's own clock (:data:`CLOCKLESS`); and the tolerance the row's check
    holds the residual to (:func:`_tolerance`)."""
    found = {}
    end = sec_proj.proj_len()
    for name in sorted(RESIDUALS):
        shift = 0 if name in CLOCKLESS else month
        parting = 0.0
        for (t_s,) in _cached_args(s_proj.cells[name]):
            t = t_s - shift
            if 0 <= t < end:
                parting = max(parting, abs(s_proj.cells[name](t_s)
                                           - sec_proj.cells[name](t)))
        found[name] = (parting, _tolerance(sec_proj, name))
    return found


def _settle(records, case, model, key, s_proj=None):
    """Record what the rules and the core grid's reach need of a row, and release it.

    ``case`` is the row's (row_kind, S point, source_mth) and ``key`` its registry key in
    ``model``, the splice's SEC model, and ``s_proj`` the S point it was compared with.  A
    T2 or T3 case calls this once it has compared the row, whatever the comparison found,
    so the row is released either way.  The record is :func:`_rule_breaches`'s, with the
    row's :func:`_branches` and its residuals' :func:`_partings` from S, and a row that
    raises is recorded as raising, which the rules test reports.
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
        s, sec = spliced
        _settle(records, case, sec, _row_key(sec, *case), _swept(s, case[1]))
    return records[case]


# ---------------------------------------------------------------------------
# Helpers of the every-state test, which TestTheSplice holds


def _every_state_months(end):
    """The S months a point whose S frame runs to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first 66, through which the 면책기간 ends, the cohorts fill and the ultimate opens and
    ``Data``'s rules for each hold; each anniversary and the months either side of it; and
    the last 13 months of the frame.  With ``KRLIB_SEC_FULL=1``, every month.  Each after
    the twin's month, 0, and before ``end``.
    """
    if SEC_FULL:
        return list(range(1, end))
    months = {*range(1, 67), *range(end - 13, end),
              *(m for a in range(12, end, 12) for m in (a - 1, a, a + 1))}
    return sorted(m for m in months if 0 < m < end)


def _states(s, points=None):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``,
    or on ``points``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        if points is not None and point_id not in points:
            continue
        end = projection(s, key).proj_len()
        found += [(point_id, d) for d in _every_state_months(end)]
    return found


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
            model.Data.diag_cohorts()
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

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each timing, ``claims`` at each
    kind of :data:`KINDS` and at ``ALL``, its total, and ``claims_frac`` at each of its kinds,
    in every month before issue and at ``t = proj_len()``, the first month after the frame,
    which the count's look-ahead reads, against :data:`OUTSIDE_COVER`, the counts all 0.0;
    the buckets and the graduations at each bucket, 0.0.  Then whether any of
    :data:`IN_COVER_ONLY` was evaluated at a month outside the frame on the way.  A cell
    that raises is reported as a fault too, so the scan goes on.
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
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        calls += [("claims", (t, _code(p, "ALL")), 0.0)]
        calls += [("claims_frac", (t, _code(p, kind)), 0.0) for kind in FRAC_KINDS]
        for k in range(1, 7):
            calls += [(name, (t, k), 0.0) for name in (
                "pols_waived_dur", "pols_minor_dur", "pols_waived_dur_frac",
                "pols_minor_dur_frac", "mort_rate_waived_mth", "mort_rate_minor_mth")]
            calls += [(name, (t, k), 1.0) for name in ("surv_waived", "surv_minor")]
        for k in range(1, 6):
            calls += [(name, (t, k), 0.0) for name in (
                "waived_grad", "minor_grad", "waived_grad_frac", "minor_grad_frac")]
        for name, args, want in calls:
            ask(name, args, want)
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside the frame: {read}")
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
        coincide and the opening state is the issue value.  For the same reason it is the
        test that catches a policy month passed as ``t`` (R1a) and a recursion that opens at
        the wrong month.  The frame comparisons read SEC row ``t`` against S row ``t + d``
        in every column of ``result_cf`` and every column of ``result_pols`` both reports
        hold, failing frames that end apart.  The cell comparison then evaluates every cell
        of S's but :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame
        from month ``d`` on, moved onto SEC's clock: the counts at ``"BEF_DECR"``,
        ``"BEF_LAPSE"`` and ``"AFT_DECR"``, which :func:`_sweep_s` evaluates on S, the
        twelve buckets, their exposures, the diagnoses, the 유사암 ledger, the account and
        the surrender value among them.  Each compares to 1e-9 relative with no absolute
        floor, but the residuals, each held to its floor, a tenth of its check's tolerance
        (:func:`_floor`), and the graduation flows, compared from ``t = 1``, 0 at ``t = 0``
        on a row in force, their cohorts in the opening state; ``similar_used`` by its
        increments; and ``treat_cum_pp`` at its own months (:func:`_compare`).  An S cell
        this model lacked would fail it.

        The months straddle each event the cohorts carry: a cohort held at each lag
        graduates out of its bucket on a month of its own, and the companion read a month
        early or late, or a bucket's twelve vintages read as one, parts from S in the first
        year.  The row is then recorded for the rules test and released (:func:`_settle`).
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
        finally:
            del sec_proj
            _settle(splice_records, (kind, s_point, month), sec, key, s_proj)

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

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the 100세 계약해당일, in
        ``result_cf`` and in every column of ``result_pols`` S's has, and every cell of S's
        but :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own frame,
        moved ``k`` later, the validity adjustment of the splice's References among them.
        Each compares as the splice compares (:func:`_compare`).  Before issue every column
        of ``result_cf`` and ``result_pols`` is an exact zero, and the policies arrive in
        month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate has been evaluated at a month before issue.  A recursion based at
        ``t == 0`` rather than at ``t_entry()`` still gives the right numbers, each rate
        answering 0 outside the frame, and this is the only test that sees it.  The
        pre-issue rows are asserted present before they are asserted zero, in both reports:
        a frame that opened at issue would have none, and its zeros would hold of nothing.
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
            del sec_proj
            _settle(splice_records, ("future", s_point, -k), sec, key, s_proj)

    def test_each_residual_floor_is_inside_its_check_and_above_its_partings(
            self, spliced, splice_records):
        """Each residual's floor in the comparisons with S is ten times inside its check's
        tolerance and at least ten times above the largest parting the grid measures
        (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, refined).

        A floor looser than the check's tolerance compares nothing the check's bool does
        not, and one tighter than the parting the two models' roundings leave fails rows
        that continue S.  So on every row this run compares, the core by default and the
        full grid under ``KRLIB_SEC_FULL=1``, each residual's largest parting from S is
        recorded with the tolerance its check holds it to (:func:`_partings`), and the
        floor, :data:`FLOOR_SHARE` of that tolerance (:func:`_floor`), is held to at least
        ten times the parting, for the row where the parting is the largest share of its
        tolerance.  The three figures, the tolerance, the floor and the largest parting,
        are printed, a line a residual, which ``pytest -rP`` shows; the module's
        :data:`RESIDUAL_SCALES` states the full grid's.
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

        * R1: no cell holds a negative argument.  modelx evaluates one without complaint,
          and a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A
          policy month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes
          negative on a point in force past it, and a graduation's look-back, 13 months to
          bucket 1's entry and 12 to a later bucket's, goes negative in the first year of a
          point in force, where the cohorts held are its own.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion
          based at ``t == 0`` reads the pre-issue zeros, so no number shows it and no
          argument goes negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`).
        * And no call of the full sweep raised.

        :data:`OWN_CLOCK`'s cells, ``treat_cum_pp`` and its check's residual, take the
        months since a diagnosis, not a month from the valuation date, and are admitted by
        name (KRLIB-SEC-PLAN.md §6.5, *Decided* 3).  Each row was scanned by the T2 or T3
        case that compared it (:func:`_settle`), and a row no case has scanned is scanned
        here.  The core case covers the core's rows, the full case every other row of the
        full grid, with ``KRLIB_SEC_FULL=1``.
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
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, spliced, tmp_path):
        """Every state ``Cancer_KR_S`` reaches is a valid opening state (T5).

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in
        force can be, so they must accept each state the S model reaches: a rule exercised
        only on the rows the other tests choose could refuse a state S reaches elsewhere
        (D6).  So each point of S is restated in force by the generator, its cohorts with
        it, at the edges of its windows, or with ``KRLIB_SEC_FULL=1`` at every month of its
        frame (:func:`_every_state_months`), into one table beside the twins: ``Data``
        reads it and its cohorts, and no row's ``proj_len()`` refuses it
        (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  The inputs move the states S
        reaches: the incidence loading moves the healthy share, the cohorts, the ultimates,
        the 유사암 tier and the account; the 예정이율 the account; the diagnosed lapse
        loading the no-waiver point's states; the repricing the factor; a mortality factor
        that takes the cap to 1 at 99 leaves rows that hold no life at all, written with
        every share 0 (:func:`kr_sec_support._cancer_healthy_share`); and a tier table
        whose general wait is 0 takes every point's 면책기간 to 0, its cohorts to
        ``min(60, d)`` lags, which ``Data``'s lag range and ``proj_len()``'s count must read
        alike (§6.5, *Review and rework*, finding 9).  So the test runs on each set of
        inputs on which those states differ (precised at M9):

        * the splice's, its points under :data:`SPLICED_REFS` (``spliced``), by default;
        * S and this model on a tier table whose general wait is 0 (:data:`NO_WAIT`), by
          default on the anchor, a point whose own wait is 3 months, and with
          ``KRLIB_SEC_FULL=1`` on every point;
        * and with ``KRLIB_SEC_FULL=1``: S as shipped; S under :data:`MOVED_REFS`, its
          incidence loaded by 1.3, its 예정이율 4% and its diagnosed lapse tripled; and S
          under :data:`CAPPED_REFS`, its mortality 3.5 times the table, on the male points,
          the cap binding at 99 and the frame's last rows holding no life.

        ``Cancer_KR_SEC`` refuses no state ``Cancer_KR_S`` reaches on these inputs, so none
        is set aside.
        """
        no_wait = {TIER: _written("wait_months", 0, _key_is("tier", "general"))}
        sets = {"spliced": (spliced[0], SPLICED_REFS, None, None),
                "no wait": (None, {}, None if SEC_FULL else NO_WAIT, no_wait)}
        if SEC_FULL:
            sets["shipped"] = (None, {}, None, None)
            sets["moved"] = (None, MOVED_REFS, None, None)
            sets["capped"] = (None, CAPPED_REFS, CAPPED_POINTS, None)
        found, states = {}, {}
        for number, (tag, (s, refs, points, edits)) in enumerate(sets.items()):
            own = s is None
            if own:
                folder = model_path(TWIN)
                if edits:
                    folder = temp_inputs(tmp_path / f"s{number}", folder, edits=edits)
                s = mx.read_model(folder, name=_name(f"every_{number}"))
                for ref, value in refs.items():
                    setattr(s.Projection, ref, value)
            try:
                reached = _states(s, points)
                table, companions = build_sec_table(_spec(reached), s)
                assert len(table) == len(s.Data.model_point_table()) + len(reached)
                folder = _sec_inputs(tmp_path / f"sec{number}", table, edits=edits,
                                     cohorts=companions[COHORTS])
                states[tag] = table.set_index(["source_policy_id", "source_mth"])
                if edits:
                    lags = companions[COHORTS].groupby("point_id")["lag"].count()
                    held = table.set_index("point_id")["duration_mth"].clip(0, 60)
                    assert (lags.reindex(held.index, fill_value=0) == held).all(), tag
                refused = _refused_in_force(folder, refs)
                if refused:
                    found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
            finally:
                if own:
                    _release_all(s)
                    s.close()
        assert not found, found
        if SEC_FULL:
            both = states["shipped"].index.intersection(states["moved"].index)
            apart = [c for c in ("pols_healthy_init", "pols_waived_ult_init",
                                 "similar_avail_init", "av_pp_init")
                     if not (states["shipped"].loc[both, c]
                             == states["moved"].loc[both, c]).all()]
            assert len(apart) == 4, apart
            empty = states["capped"]
            empty = empty[empty["policy_count"] == 0.0]
            assert len(empty), "no row holds no life"
            assert (empty[["pols_healthy_init", "pols_waived_ult_init",
                           "pols_minor_ult_init"]] == 0.0).all().all()

    # ---------------------------------------------------------------------------
    # The guards outside cover, on the committed points and the splice's future rows

    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced):
        """Outside the frame each cell holds :data:`OUTSIDE_COVER`'s value, and reads no
        rate.

        On every committed point, in every month before issue and in the first month after
        the frame, ``t = proj_len()``, which the count's look-ahead reads, on a model that
        evaluates nothing else; the counts, the buckets and the graduations are 0, the
        survival factors 1.  So afterwards none of :data:`IN_COVER_ONLY` may hold a value
        from outside the frame: ``is_active``'s docstring promises that outside it no count
        evaluates a rate, and no table is read at an attained age or a policy year the
        policy does not have.  The committed table's one point issued after the valuation
        date is the no-waiver point 13 months on, so the same scan runs on the splice's
        future rows, the core's or, with ``KRLIB_SEC_FULL=1``, all of them.  Each row is
        made afresh first and released after.

        Several of these guards change no number the frame shows: once the counts are zero
        outside the frame, every cash flow is too, and an unguarded value multiplies a
        zero count.  They are held here because they are what the docstrings promise a
        caller, and because the C step needs them: a table read at an age or a policy year
        the policy does not have would wrap round in a compiled model rather than fail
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
            f"{len(faults)} faults outside the frame, first:\n  "
            + "\n  ".join(faults[:20]))

    # ---------------------------------------------------------------------------
    # The block

    def test_the_points_sum_row_by_row_into_a_block(self, spliced):
        """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

        S point 6's twin, the point restated at month 120 and the point issued 12 months
        on, summed as ``run_sec.py --block`` sums them, are indexed 0..432 and equal S's
        frame added to itself moved 120 months earlier and 12 months later.  A model whose
        frames sat on the policy clock would fail it.
        """
        s, sec = spliced
        cases = (("derived", 6, 120), ("future", 6, -12))
        keys = [_row_key(sec, *case) for case in cases if SEC_FULL or case in CORE_GRID]
        assert len(keys) == 2, "the block's rows are the core's"
        twin = _row_key(sec, "twin", 6, 0)
        try:
            frames = [projection(sec, key).result_cf() for key in (twin, *keys)]
        finally:
            for key in (twin, *keys):
                _release(sec, key)
        block = pd.concat(frames).groupby(level="t").sum()
        sdf = _swept(s, 6).result_cf()
        expected = pd.concat([sdf, sdf.set_axis(sdf.index - 120).loc[0:],
                              sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
        assert list(block.index) == list(range(433))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # What the core reaches

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table,
        each property below holds of some core case: both sexes; the two envelope ages'
        neighbours, the oldest point and the youngest's frame; each payment term, 면책기간,
        감액기간, chassis, waiver trigger and surrender form; each module on and off; the
        pre-2022 유사암 ratio; and each kind of valuation month: inside the 면책기간, an
        anniversary, the month before one and the months between, the frame's last covered
        month and its 100세 계약해당일 alone.  And of some core future case: issued off the
        valuation anniversaries and on them, more than a year on, and the horizon itself.

        Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, the cohorts sparse and full and a cohort graduating at the instant, the
        repricing carried, a 갱신 and the 납입완료 at ``t = 0``, the account exhausted at
        ``t = 0``; and every branch and both sides of every ``min`` and ``max`` the full
        grid reaches: cover attaching and the 감액기간 ending in the frame, a graduation
        from the cohorts held, from the frame's own diagnoses and into the ultimate, the
        account's floor binding and slack, the surrender charge running off and run off,
        the surrender value's three forms, a 갱신 and renewal commission's start in the
        frame, the validity adjustment, diagnosed lapses and the maturity; and on the
        갱신형 point issued later, before its first 갱신, ``proj_len()``'s refusal of a
        repricing carried there, its second operand evaluated, and the second side of
        ``max(duration_mth_init() - 1, 0)`` there and in ``premium_factor``, which M12's
        review found the full grid alone reached (finding 8).  The list is named by hand:
        a path a later change makes, reached by the full grid alone, joins it only as
        named, which the full grid's run below then asks.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``KRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = _s_table()

        def at(p, column):
            return s_table.at[p, column]

        splices = {
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "issue age 65": lambda k, p, d: at(p, "issue_age") == 65,
            **{f"pay_term_y {v}": (lambda k, p, d, v=v: at(p, "pay_term_y") == v)
               for v in (0, 10, 20, 30)},
            **{f"wait_months {v}": (lambda k, p, d, v=v: at(p, "wait_months") == v)
               for v in (0, 3)},
            **{f"reduction_months {v}":
               (lambda k, p, d, v=v: at(p, "reduction_months") == v)
               for v in (0, 12, 24)},
            **{f"{c} {v}": (lambda k, p, d, c=c, v=v: at(p, c) == v)
               for c, vs in (("chassis", ("bi_gaengsin", "gaengsin")),
                             ("waiver_trigger", ("cancer_diag", "none")),
                             ("cv_form", ("mijigeup", "pyojun")))
               for v in vs},
            **{f"{m} {v}": (lambda k, p, d, m=m, v=v: at(p, m) == v)
               for m in ("diag_module", "hosp_module", "surg_module", "treat_module")
               for v in (0, 1)},
            "the 70% 유사암 ratio": lambda k, p, d: at(p, "similar_ratio") == 0.7,
            "inside the 면책기간": lambda k, p, d: d < at(p, "wait_months"),
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "in the month before one": lambda k, p, d: (d + 1) % 12 == 0,
            "between them": lambda k, p, d: d % 12 not in (0, 11),
            "in the last covered month": lambda k, p, d: d == FRAME[p] - 2,
            "at the 100세 계약해당일 alone": lambda k, p, d: d == FRAME[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            "issued at the horizon": lambda p, k: k == 120,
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
    # C4 on the splice grid (the compiled section, after the fingerprint, holds the rest)

    def test_the_c4_comparisons_ask_every_code_on_every_row(self, spliced):
        """C4's ``also`` asks every code its cells take, in every month of every row.

        Nothing in a comparison shows what it leaves out: dropped from
        :func:`_cancer_c4_also`, a code is simply not compared.  So the cells of a code
        beside a month are read from the model, each of a month and a timing or a kind
        (:func:`_coded_cells`); and what each takes is derived in modelx, not read from
        :data:`CODED`: on a fresh read of the committed model, and on every row of the
        splice grid this run selects, the twins, the rows restated in force and the future
        rows among them, each such cell is asked every code in the caches' one inner width,
        0 to 10, in the row's first month on the books, and the codes it takes are those it
        does not refuse, ``invalid timing`` or ``invalid kind`` (:func:`_codes_taken`): the
        count's four timings, the claims' ten kinds and their total, ``ALL``, and the seven
        kinds of a share.  :data:`CODED` must name exactly the codes each takes, by the
        model's own References, row by row.  Then :func:`_cancer_c4_also` is run on a
        stand-in of each of those rows (:class:`_Asked`), one at a time: it must ask each
        cell of a code at every code the cell takes on the row, in every month of the frame
        and the month after it, and no other, and beyond the codes what
        :func:`_also_beyond_codes` names, the graduations at each bucket that graduates in
        every month, the excess hazard at each diagnosed tier and bucket, and each tier's
        면책기간, so that a code left out on one kind of row fails here, where a union over
        the rows would pass it.  And it must be the spec's ``c4_also``, which the
        conventions' C4 on the committed points passes (``kr_sec_support.spec_c4_also``).
        Needs no compiler.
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
                    if named != taken:
                        found.append(f"{where}: the cells of a code take {taken} in "
                                     f"modelx, CODED names {named}")
                    stand_in = _Asked(p)
                    _cancer_c4_also(stand_in)
                    months = range(p.proj_len() + 1)
                    want = {cell: {(t, code) for t in months for code in codes}
                            for cell, codes in taken.items()}
                    want.update(_also_beyond_codes(p))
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
        assert SPEC.c4_also is _cancer_c4_also, SPEC.c4_also

    @pytest.mark.cython
    def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(
            self, spliced, sec_build, tmp_path):
        """C4 on the branches: compiled, every cell of the splice grid's core is modelx's.

        The sample traces the committed points alone, and they leave branches untaken,
        which are typed all the same, because every branch of a cell returns the one type
        the others return (sample_sec.py).  What the compiled model computes on them is
        held here: the core's rows of the splice grid (:data:`CORE_GRID`), S's points
        restated in force at T2's months, with the cohorts S carries, and issued later,
        under the splice's References (:data:`SPLICED_REFS`): the validity adjustment, the
        갱신형 repricing, the diagnosed lapse loading and the incidence loading among them.
        The core reaches every branch the full grid reaches, which
        :meth:`test_the_core_grid_reaches_every_branch` holds, and it is compared in both
        runs, from the grid this run's ``spliced`` selects: the full grid's 452 rows, each
        up to 1,020 months, modelx sweeping each in about seven seconds here, would add
        about an hour to the shard's twenty minutes, past the cython_kr job's hour
        (KRLIB-SEC-PLAN.md §6.5, *Record — M12*).  The test carries no ``sec_full`` mark,
        since a skipped compile test fails the cython_kr job.  The rows
        and their cohorts go beside the build :data:`C4_CHUNK` rows at a time
        (:func:`_chunked_mismatches`), modelx sweeps every point fully, and the compiled
        model must agree at every argument modelx caches, identically on x86-64 and to
        1e-12 relative elsewhere, with every raise and every ``Data`` array
        (``kr_sec_support.compiled_mismatches``).
        """
        build = sec_build(SEC)
        folder = spliced[1].Data.input_dir()
        table = pd.read_csv(folder / TABLE, index_col="point_id")
        table = table.loc[[_label(table, *case) for case in sorted(CORE_GRID)]]
        assert len(table) == len(CORE_GRID), table.index
        cohorts = pd.read_csv(folder / COHORTS)
        found = _chunked_mismatches(build, tmp_path / "grid", table, cohorts,
                                    refs=SPLICED_REFS)
        assert not found, _mismatch_lines(found)


# The every-state test's other sets of inputs, on the full grid (its docstring): the
# incidence loaded by 1.3, the 예정이율 at 4% and the diagnosed lapse tripled, on which the
# healthy share, the cohorts, the ultimates, the 유사암 tier and the account each reach
# states the shipped References do not; and the mortality factor at 3.5, which takes the cap
# to 1 at attained age 99 on the male points, where every life dies in the month, and leaves
# the frame's last rows holding none.
MOVED_REFS = {"inc_be_factor": 1.3, "prem_int_rate": 0.04, "lapse_canc_factor": 3.0}
CAPPED_REFS = {"mort_be_factor": 3.5}
CAPPED_POINTS = (1, 3, 5, 6, 8, 10)

# The S points the every-state test restates on a tier table whose general wait is 0 by
# default: the anchor, whose own wait is 3 months, so that its 면책기간 W, the shorter of the
# two, is 0 there only by the tier's wait.  The full grid restates every point.
NO_WAIT = (1,)


# ---------------------------------------------------------------------------
# T2 under the mortality cap (§6.5, *Splice months*; *Review and rework*, findings 1, 12)
#
# S and SEC under SPLICED_REFS and CAPPED_REFS: the anchor restated at 707 and 708, holding
# lives in the months before and in which the cap takes every one, at attained age 99,
# and at 709, holding none; and the 30년납 point at 769, the month after its cap, holding
# none.  A row S holds no life at is written with every share 0, so that this model holds
# none either, in any state, and charges its account no 위험보험료 and uses no 유사암 tier,
# as S does.  By default the anchor's 708 and 709; the full grid all four.
CAPPED_GRID = (("derived", 1, 707), ("derived", 1, 708), ("derived", 1, 709),
               ("derived", 10, 769))
CAPPED_CORE = frozenset({("derived", 1, 708), ("derived", 1, 709)})


@pytest.fixture(scope="class")
def capped(tmp_path_factory):
    """S and SEC on the capped splice's inputs: :func:`spliced`'s, with
    :data:`CAPPED_REFS` set in both beside :data:`SPLICED_REFS`, and the rows this run
    selects of :data:`CAPPED_GRID` (:func:`_selected`).  Scoped to
    :class:`TestTheCappedSplice`, so that its two models are closed as the class ends."""
    refs = {**SPLICED_REFS, **CAPPED_REFS}
    root = tmp_path_factory.mktemp("capped")
    s = mx.read_model(temp_inputs(root / "s", model_path(TWIN)), name=_name("s_capped"))
    for ref, value in refs.items():
        setattr(s.Projection, ref, value)
    spec = _spec([(p, d) for kind, p, d in _selected(CAPPED_GRID, CAPPED_CORE)])
    table, companions = build_sec_table(spec, s)
    sec = mx.read_model(_sec_inputs(root / "sec", table, cohorts=companions[COHORTS]),
                        name=_name("sec_capped"))
    for ref, value in refs.items():
        setattr(sec.Projection, ref, value)
    try:
        _freeze()
        yield s, sec
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


class TestTheCappedSplice:
    """T2 on the rows the mortality cap leaves holding few lives or none."""

    @pytest.mark.parametrize(
        "kind, s_point, month",
        [_case(case, CAPPED_CORE, _case_id(*case)) for case in CAPPED_GRID])
    def test_a_point_the_cap_empties_continues_its_s_projection(self, capped, kind,
                                                               s_point, month):
        """A row restated where the cap leaves S few lives, or none, is S from ``d`` on, in
        every cell of S's, as T2 holds every other row (§6.5, *Review and rework*, findings
        1 and 12).

        Where S's count is 0 the row counts 0, and the generator writes every share 0,
        the healthy share, the cohorts and the ultimates, which ``Data``'s rule 7 admits on
        a point counting 0: S's values per policy read its count, its 위험보험료 and its
        유사암 use 0 where no policy is in force, and this model's read the shares, which
        a split as at issue would make 1, charging a healthy policy's 위험보험료 to the
        account at ``t = 0``.  Every cell is compared as T2 compares it
        (:func:`_compare`), the account and the surrender value among them.
        """
        s, sec = capped
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        table = sec.Data.model_point_table()
        row = table.loc[_label(table, kind, s_point, month)]
        if s_proj.pols_if(month) == 0.0:
            assert row["policy_count"] == 0.0
            assert (row[["pols_healthy_init", "pols_waived_ult_init",
                         "pols_minor_ult_init"]] == 0.0).all()
        else:
            assert row["policy_count"] > 0.0 and row["pols_healthy_init"] > 0.0
        sec_proj = projection(sec, key)
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
        finally:
            del sec_proj
            _release(sec, key)

    @pytest.mark.cython
    def test_the_compiled_model_computes_what_modelx_computes_where_the_cap_binds(
            self, capped, sec_build, tmp_path):
        """C4 where the mortality cap binds: compiled, every cell is modelx's.

        The sample traces the committed points alone, at the shipped References, and no
        committed point reaches the mortality cap, nor holds no life where S's points did:
        the capped splice's rows do (:data:`CAPPED_GRID`), the anchor restated in the
        months the cap takes every life, and after them, counting 0, every share 0, under
        :data:`SPLICED_REFS` and :data:`CAPPED_REFS`.  The rows this run's ``capped``
        selects, the anchor's 708 and 709 by default and all four on the full grid, with
        their cohorts, go beside the build; modelx sweeps every row fully, and the compiled
        model must agree everywhere.
        """
        build = sec_build(SEC)
        folder = capped[1].Data.input_dir()
        table = pd.read_csv(folder / TABLE, index_col="point_id")
        cohorts = pd.read_csv(folder / COHORTS)
        found = _chunked_mismatches(build, tmp_path / "capped", table, cohorts,
                                    refs={**SPLICED_REFS, **CAPPED_REFS})
        assert not found, _mismatch_lines(found)


def _cohorts_for(table):
    """The committed cohorts of the points ``table`` holds, those of every other point
    dropped, so that a table of the test's own making reads with the cohorts its rows
    have."""
    cohorts = _committed_cohorts()
    return cohorts[cohorts["point_id"].isin(table.index)].reset_index(drop=True)


# ---------------------------------------------------------------------------
# D5's chains, called cold at the contract's longest cover
#
# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5): the cells above the chain and those below it, the first month's rates,
# a graduation's look-back and Data's first reads of its tables.  KRLIB-SEC-PLAN.md §6.5
# measured T + 10 on its prototype's composite design and T + 12 on the no-waiver one, and
# M11 measured on a model just read, at the contract's longest cover, issued at 15 and run
# to the 100세 계약해당일, a frame of 1,021 months, and 120 months on: a cold net_cf in the
# last month runs 12 cells beyond its chain on both designs, each head below it fewer.
# Term's 16, as for uslib's, uklib's and jplib's Term (USLIB-SEC-PLAN.md D5).  Any chain of
# two cells a month, as Cancer_KR_S's buckets ran through their exposures, runs a frame's
# length beyond.
CHAIN_OVERHEAD = 16

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, each on a read of its own: (cell, the timing or bucket it takes, or None).  The
# count's head; the never-diagnosed share; the ultimate buckets of both diagnosed states,
# which read every graduation below them; the 유사암 ledger's use, through the ledger; the
# account; and net_cf over them all.  Each runs back to t_entry().
CHAIN_HEADS = (("net_cf", None), ("pols_if_at", "BEF_NB"), ("pols_healthy_frac", None),
               ("pols_waived_dur_frac", 6), ("pols_minor_dur_frac", 6),
               ("similar_used", None), ("av_pp", None))

# The rows the default run calls cold, of the four the full grid does (_longest_rows): the
# composite design issued now and the no-waiver design 120 months on.
COLD_CORE = ("composite now", "no-waiver later")


def _chain_args(p, cell, timing):
    """The arguments the chain head ``cell`` is called at on ``p``: the last month of the
    frame, with the timing or the bucket where it takes one."""
    last = p.proj_len() - 1
    if timing is None:
        return (last,)
    return (last, _code(p, timing) if isinstance(timing, str) else timing)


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
    """The contract's longest cover, every module on, issued now and 120 months on, on the
    composite design and the no-waiver one, and each row's frame and ``t_entry()``.

    S point 5's twin, issued at 15, the youngest age the contract issues, which holds every
    module, its premium waived on a 일반암, and the same point on the no-waiver 표준형
    design, whose diagnosed lives keep paying and lapsing, each issued now and 120 months
    on, the shipped ``future_horizon_mth``: frames of 1,021 and 1,141 months, the longest
    ``proj_len()`` admits, whose chains stop at ``t_entry()``.  Returns ``(rows,
    frames)``, ``frames`` as ``(name, label, months, t_entry)``.
    """
    committed = _committed()
    youngest = _label(committed, "twin", 5, 0)
    top = committed.index.max()
    labels = [youngest, top + 1, top + 2, top + 3]
    rows = committed.loc[[youngest] * 4].set_axis(labels).rename_axis("point_id")
    rows = _then(_set("duration_mth", [top + 1, top + 3], -120),
                 _set("waiver_trigger", [top + 2, top + 3], "none"),
                 _set("cv_form", [top + 2, top + 3], "pyojun"),
                 _set("policy_id", [top + 1, top + 2, top + 3], "KR-CA-COLD"))(rows)
    frames = (("composite now", youngest, 1021, 0),
              ("composite later", top + 1, 1141, 120),
              ("no-waiver now", top + 2, 1021, 0),
              ("no-waiver later", top + 3, 1141, 120))
    return rows, frames


@pytest.fixture(scope="class")
def cold_folder(tmp_path_factory):
    """The inputs of :func:`_longest_rows`'s rows, in a folder of their own."""
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path_factory.mktemp("cold"), rows,
                         cohorts=_cohorts_for(rows))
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
    """Each place ``cells``' formula builds text, or raises other than a constant, as
    ``(line, what)``.

    Every ``raise`` must call one exception on one string constant, ``raise
    ValueError("invalid timing")``, nothing else: a message built anywhere, at the raise
    or into a local before it, is code in the cell's frame.  And nothing else in the
    formula may build text, the docstring and those constants apart: no f-string, no other
    string constant, no call of :data:`TEXT_CALLS` or :data:`TEXT_METHODS` and no name of
    the first, and no ``+`` or ``%`` with text either side (:func:`_is_text`).  A ``%``
    or ``+`` on numbers builds none.  This is uklib's form whole (UKLIB-SEC-PLAN.md, M10):
    at stage E this model's timings, kinds, tiers and shares were strings, which its chain
    cells compared, and the half that refuses every other string constant waited for the C
    step, which made them int codes (JPLIB-SEC-PLAN.md §4, *Settled by Term's E step*).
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


# The cells the chains recurse through, one a chain: the never-diagnosed share, the twelve
# buckets' two cells, the 유사암 ledger and its use, and the account.  Each must be among
# those the chain-refusal test checks.
CHAIN_CELLS = frozenset({"pols_healthy_frac", "pols_waived_dur_frac", "pols_minor_dur_frac",
                         "similar_avail", "similar_used", "av_pp"})


class TestTheColdChains:
    """D5's chains, called cold, each head on a model read for it: their depth, and what
    the cells they recurse through hold."""

    # modelx warns as its stack trace starts and stops, which is all the test does with it.
    @pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
    @pytest.mark.parametrize("grid", GRIDS)
    def test_every_chain_runs_one_cell_a_month_from_a_cold_start(self, cold_folder, grid):
        """Called cold, each chain runs one cell a month back to ``t_entry()``, no more
        (D5).

        No number shows how deep a chain runs, and a compiled model runs it on the C stack,
        so a chain of two cells a month, which gives the same numbers, needs twice the
        stack on every platform (F7); ``Cancer_KR_S``'s buckets run two cells a month,
        through their exposures, its cold ``net_cf`` ``2T + 10`` deep, 2,050 at the
        longest cover (KRLIB-SEC-PLAN.md §6.5, *Measurements*).  On a model just read,
        nothing is cached, so modelx's stack trace counts how deep a call runs, against one
        cell a month back to ``t_entry()`` and :data:`CHAIN_OVERHEAD` more: each of
        :data:`CHAIN_HEADS` in the last month of the frame, each on a read of its own, at
        the contract's longest cover, issued at 15 and run to the 100세 계약해당일, issued now
        and 120 months on, on the composite design and the no-waiver one, every module on
        (:func:`_longest_rows`), each row's frame asserted first, as uslib's §7.5 *Record —
        M5* and uklib's M1 ask.  The default run takes :data:`COLD_CORE`'s two rows, the
        full grid the other two.
        """
        folder, frames = cold_folder
        found = []
        for name, label, months, entry in frames:
            if (name in COLD_CORE) != (grid == "core"):
                continue
            for cell, timing in CHAIN_HEADS:
                fresh = mx.read_model(folder, name=_name("cold"))
                try:
                    p = _point(fresh, label)
                    assert p.proj_len() == months and p.t_entry() == entry, label
                    assert p.age(p.proj_len() - 1) == 100, label
                    args = _chain_args(p, cell, timing)
                    depth, chain = _cold_depth(p, cell, args), args[0] - entry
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
        recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB
        of C stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So
        every refusal of this model whose message is formatted sits in a cell no chain
        recurses through: ``proj_len()``, which every report reads first, and
        ``mort_rate``, which names an age below the table, held once at a chain's foot.  On
        a model just read, at the contract's longest cover, issued now on the composite
        design (:func:`_longest_rows`), each of :data:`CHAIN_HEADS` is called cold in the
        last month, under modelx's stack trace, and the cells on each stack it builds are
        counted.  A cell some stack holds twice or more is one a chain recurses through;
        none of them may format text anywhere in its formula, at a raise, in an error
        branch or into a local, nor raise other than one exception on one string constant
        (:func:`_text_faults`): the frame holds a message's code whether or not its branch
        runs.  :data:`CHAIN_CELLS` must be among the cells checked, or the test would check
        less than it says.
        """
        folder, frames = cold_folder
        found, checked = [], set()
        for name, label, months, entry in frames:
            if name != "composite now":
                continue
            for cell, timing in CHAIN_HEADS:
                fresh = mx.read_model(folder, name=_name("deepest"))
                try:
                    p = _point(fresh, label)
                    args = _chain_args(p, cell, timing)
                    stack, held = _deepest_stack(p, cell, args)
                    assert len(stack) > args[0] - entry, (label, cell, len(stack))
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
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 10 the twins of S's points; 11 to 18, the
# anchor cell at 2, 12, 16, 63, 64, 240, 447 and 720; 19, the female anchor at 64; 20, the
# 갱신형 point at 120; 21, female 30 at 24; 22, the youngest at 1020; 23, the oldest at
# 120; 24, the diagnosis-only point at 540; 25, the point without the diagnosis module at
# 64; 26 and 27, the no-waiver 표준형 point at 84 and 240; 28, the 30년납 point at 360;
# 29, the no-waiver point issued 13 months on; and the K14 row, 30, the 갱신형 point at 245
# under a 5% repricing.  A {file} in a message is the table's filename: every case is read
# by one model, from a file of its own (the malformed fixture).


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


def _menu(column, what, points):
    return (f"{{file}}: {column} must be {what}, the contract's menu; it is not at "
            f"point_id "
            f"{points}")


def _unit(column, points):
    return (f"{{file}}: {column} must be a number from 0 to 1; it is not at point_id "
            f"{points}")


def _above_0(column, points):
    return f"{{file}}: {column} must be a number above 0; it is not at point_id {points}"


def _issued(column, value, points):
    return (f"{{file}}: {column} must be {value} on a policy not yet in force, "
            f"duration_mth 0 or less; it is not at point_id {points}")


def _ultimate(column, points):
    return (f"{{file}}: {column} must be 0 before duration_mth reaches the 면책기간 plus 61 "
            f"months, when the first cohort leaves its fifth select year; it is not at "
            f"point_id {points}")


NAN = float("nan")
EXPIRY = "100, the 100세 계약해당일"
PAY = "0 (전기납), 10, 20 or 30 years"
WAIT = "0 or 3 months"
REDUCTION = "0, 12 or 24 months"
FACTOR_ONE = ("{file}: premium_factor_init must be 1 unless the chassis is gaengsin; it is "
              "not at point_id {points}")
HORIZON_121 = ("{file}: duration_mth must be -120 or more, a policy issued at most 120 "
               "months after the valuation date; it is not at point_id [29]")

MALFORMED = [
    ("no point_id column", _drop("point_id"), "{file} has no point_id column"),
    ("no policy_count column", _drop("policy_count"), "{file} has no policy_count column"),
    ("no duration_mth column", _drop("duration_mth"), "{file} has no duration_mth column"),
    *[(f"no {c} column", _drop(c), f"{{file}} has no {c} column")
      for c in ("pols_healthy_init", "pols_waived_ult_init", "pols_minor_ult_init",
                "similar_avail_init", "av_pp_init", "premium_factor_init", "policy_id",
                "issue_age", "pay_term_y", "wait_months", "diag_module", "cv_form")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[16]]]),
     "{file}: point_id [16] appears more than once"),
    ("a negative count", _set("policy_count", [16], -0.1), _count([16])),
    ("a count one float below 0", _set("policy_count", [17], math.nextafter(0.0, -1.0)),
     _count([17])),
    ("a blank count", _set("policy_count", [17], NAN), _count([17])),
    ("two bad counts", _set("policy_count", [16, 18], -1.0), _count([16, 18])),
    ("a text count", _set("policy_count", [19], "abc"), _count([19])),
    ("an infinite count", _set("policy_count", [19], float("inf")), _count([19])),
    ("a fractional duration", _set("duration_mth", [16], 240.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [16]"),
    ("a blank duration", _set("duration_mth", [29], NAN),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [29]"),
    ("a duration at 2**53", _set("duration_mth", [16], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [16]"),
    ("a policy issued 121 months on", _set("duration_mth", [29], -121), HORIZON_121),
    *[(f"{m} at {name}", _set(m, [p], value), _flag(m, [p]))
      for m, p in (("hosp_module", 16), ("surg_module", 20), ("treat_module", 23),
                   ("diag_module", 1))
      for name, value in (("0.5", 0.5), ("2", 2), ("a blank", NAN), ("a text", "on"))],
    ("a blank policy_id", _set("policy_id", [16], NAN),
     "{file}: policy_id must be text; it is not at point_id [16]"),
    ("an unknown sex", _set("sex", [16], "X"), _code_set("sex", ("M", "F"), [16])),
    ("a blank sex", _set("sex", [2], NAN), _code_set("sex", ("M", "F"), [2])),
    ("an unknown chassis", _set("chassis", [20], "renewable"),
     _code_set("chassis", ("bi_gaengsin", "gaengsin"), [20])),
    ("the disability waiver trigger", _set("waiver_trigger", [16], "disability"),
     _code_set("waiver_trigger", ("cancer_diag", "none"), [16])),
    ("an unknown surrender form", _set("cv_form", [26], "standard"),
     _code_set("cv_form", ("mijigeup", "pyojun"), [26])),
    ("an issue age of 40.5", _set("issue_age", [16], 40.5), _whole("issue_age", [16])),
    ("a blank issue age", _set("issue_age", [1], NAN), _whole("issue_age", [1])),
    ("a text issue age", _set("issue_age", [1], "forty"), _whole("issue_age", [1])),
    ("an infinite issue age", _set("issue_age", [1], float("inf")),
     _whole("issue_age", [1])),
    ("an issue age at 2**53", _set("issue_age", [1], 2.0 ** 53), _below("issue_age", [1])),
    ("an expiry of 100.5", _set("expiry_age", [16], 100.5), _whole("expiry_age", [16])),
    ("an expiry at 2**53", _set("expiry_age", [16], 2.0 ** 53),
     _below("expiry_age", [16])),
    ("a payment term of 20.5", _set("pay_term_y", [16], 20.5), _whole("pay_term_y", [16])),
    ("a payment term at 2**53", _set("pay_term_y", [16], 2.0 ** 53),
     _below("pay_term_y", [16])),
    ("a wait of 2.5 months", _set("wait_months", [11], 2.5), _whole("wait_months", [11])),
    ("a wait at 2**53", _set("wait_months", [11], 2.0 ** 53), _below("wait_months", [11])),
    ("a 감액기간 of 12.5 months", _set("reduction_months", [12], 12.5),
     _whole("reduction_months", [12])),
    ("a 감액기간 at 2**53", _set("reduction_months", [12], 2.0 ** 53),
     _below("reduction_months", [12])),
    ("an expiry at 90", _set("expiry_age", [1], 90), _menu("expiry_age", EXPIRY, [1])),
    ("an expiry at 110", _set("expiry_age", [16], 110),
     _menu("expiry_age", EXPIRY, [16])),
    ("a 15-year payment term", _set("pay_term_y", [16], 15),
     _menu("pay_term_y", PAY, [16])),
    ("a negative payment term", _set("pay_term_y", [1], -5), _menu("pay_term_y", PAY, [1])),
    ("a one-year payment term", _set("pay_term_y", [1], 1), _menu("pay_term_y", PAY, [1])),
    ("a 90-year payment term", _set("pay_term_y", [1], 90), _menu("pay_term_y", PAY, [1])),
    ("a one-month wait", _set("wait_months", [16], 1), _menu("wait_months", WAIT, [16])),
    ("a six-month 감액기간", _set("reduction_months", [16], 6),
     _menu("reduction_months", REDUCTION, [16])),
    ("a sum assured of 0", _set("sum_assured", [16], 0.0), _above_0("sum_assured", [16])),
    ("a negative sum assured", _set("sum_assured", [1], -1.0),
     _above_0("sum_assured", [1])),
    ("a blank sum assured", _set("sum_assured", [1], NAN), _above_0("sum_assured", [1])),
    ("a premium of 0", _set("premium", [16], 0.0), _above_0("premium", [16])),
    ("an infinite premium", _set("premium", [16], float("inf")), _above_0("premium", [16])),
    ("a 유사암 ratio one float below 0",
     _set("similar_ratio", [16], math.nextafter(0.0, -1.0)),
     _unit("similar_ratio", [16])),
    ("a 유사암 ratio one float past 1", _set("similar_ratio", [16], math.nextafter(1.0, 2.0)),
     _unit("similar_ratio", [16])),
    ("a blank 유사암 ratio", _set("similar_ratio", [16], NAN),
     _unit("similar_ratio", [16])),
    *[(f"{c} one float past 1", _set(c, [16], math.nextafter(1.0, 2.0)), _unit(c, [16]))
      for c in ("pols_healthy_init", "pols_waived_ult_init", "pols_minor_ult_init",
                "similar_avail_init")],
    *[(f"{c} one float below 0", _set(c, [16], math.nextafter(0.0, -1.0)), _unit(c, [16]))
      for c in ("pols_healthy_init", "pols_waived_ult_init", "pols_minor_ult_init",
                "similar_avail_init")],
    ("a blank healthy share", _set("pols_healthy_init", [16], NAN),
     _unit("pols_healthy_init", [16])),
    ("an account one float below 0", _set("av_pp_init", [16], math.nextafter(0.0, -1.0)),
     "{file}: av_pp_init must be a number, zero or more; it is not at point_id [16]"),
    ("an infinite account", _set("av_pp_init", [16], float("inf")),
     "{file}: av_pp_init must be a number, zero or more; it is not at point_id [16]"),
    ("a blank account", _set("av_pp_init", [16], NAN),
     "{file}: av_pp_init must be a number, zero or more; it is not at point_id [16]"),
    ("a repricing factor of 0", _set("premium_factor_init", [30], 0.0),
     _above_0("premium_factor_init", [30])),
    ("a blank repricing factor", _set("premium_factor_init", [30], NAN),
     _above_0("premium_factor_init", [30])),
    ("a twin partly diagnosed", _set("pols_healthy_init", [1], 0.99),
     _issued("pols_healthy_init", 1, [1])),
    ("a twin with an ultimate", _set("pols_waived_ult_init", [2], 0.01),
     _issued("pols_waived_ult_init", 0, [2])),
    ("a future point with an ultimate", _set("pols_minor_ult_init", [29], 0.01),
     _issued("pols_minor_ult_init", 0, [29])),
    ("a twin with the 유사암 tier used", _set("similar_avail_init", [3], 0.99),
     _issued("similar_avail_init", 1, [3])),
    ("a twin with an account", _set("av_pp_init", [4], 1.0), _issued("av_pp_init", 0, [4])),
    ("a future point repriced", _set("premium_factor_init", [29], 1.05),
     _issued("premium_factor_init", 1, [29])),
    ("a 비갱신형 point repriced", _set("premium_factor_init", [16], 1.05),
     FACTOR_ONE.replace("{points}", "[16]")),
    # S never uses the 유사암 tier on a point without the diagnosis module, which pays it.
    ("the 유사암 tier used without the diagnosis module",
     _set("similar_avail_init", [25], math.nextafter(1.0, 0.0)),
     "{file}: similar_avail_init must be 1 where diag_module is 0, the 유사암 benefit never "
     "paid without the module; it is not at point_id [25]"),
    ("an ultimate at W + 60", _set("pols_waived_ult_init", [14], 1e-9),
     _ultimate("pols_waived_ult_init", [14])),
    ("a 특정소액암 ultimate at W + 60", _set("pols_minor_ult_init", [14], 1e-9),
     _ultimate("pols_minor_ult_init", [14])),
    ("an ultimate on the 갱신형 point at 60",
     _then(_set("duration_mth", [20], 60), _set("pols_waived_ult_init", [20], 1e-9)),
     _ultimate("pols_waived_ult_init", [20])),
    # Each row below breaks two rules and is named by the first, one in each stretch of the
    # list (JPLIB-SEC-PLAN.md §4, *Decided at the review of M17*).
    ("no premium column and a repeated point_id (rules 1, 2)",
     _then(lambda t: pd.concat([t, t.loc[[16]]]), _drop("premium")),
     "{file} has no premium column"),
    ("a repeated point_id and a negative count (rules 2, 3)",
     _then(_set("policy_count", [17], -1.0), lambda t: pd.concat([t, t.loc[[16]]])),
     "{file}: point_id [16] appears more than once"),
    ("a negative count and a fractional duration (rules 3, 4)",
     _then(_set("policy_count", [16], -1.0), _set("duration_mth", [17], 0.5)),
     _count([16])),
    ("a fractional duration and a policy issued 121 months on (rules 4, 5)",
     _then(_set("duration_mth", [16], 240.5), _set("duration_mth", [29], -121)),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [16]"),
    ("a policy issued 121 months on and a flag of 2 (rules 5, 6)",
     _then(_set("duration_mth", [29], -121), _set("diag_module", [16], 2)), HORIZON_121),
    ("a flag of 2 and an unknown sex (rules 6, 7)",
     _then(_set("diag_module", [16], 2), _set("sex", [17], "X")),
     _flag("diag_module", [16])),
    ("an unknown code and an issue age of 40.5 (rules 7, 8)",
     _then(_set("cv_form", [16], "x"), _set("issue_age", [17], 40.5)),
     _code_set("cv_form", ("mijigeup", "pyojun"), [16])),
    ("a wait of 2.5 and an expiry at 90 (rules 8, 9)",
     _then(_set("wait_months", [16], 2.5), _set("expiry_age", [17], 90)),
     _whole("wait_months", [16])),
    ("a 15-year term and a premium of 0 (rules 9, 10)",
     _then(_set("pay_term_y", [16], 15), _set("premium", [17], 0.0)),
     _menu("pay_term_y", PAY, [16])),
    ("a premium of 0 and a healthy share past 1 (rules 10, 11)",
     _then(_set("premium", [16], 0.0), _set("pols_healthy_init", [17], 1.1)),
     _above_0("premium", [16])),
    ("a healthy share past 1 and a twin's account (rules 11, 12)",
     _then(_set("pols_healthy_init", [16], 1.1), _set("av_pp_init", [1], 1.0)),
     _unit("pols_healthy_init", [16])),
    ("a twin's account and a 비갱신형 point repriced (rules 12, 13)",
     _then(_set("av_pp_init", [1], 1.0), _set("premium_factor_init", [16], 1.05)),
     _issued("av_pp_init", 0, [1])),
    ("a 비갱신형 point repriced and the 유사암 tier used without the module (rule 13)",
     _then(_set("premium_factor_init", [16], 1.05),
           _set("similar_avail_init", [25], 0.5)),
     FACTOR_ONE.replace("{points}", "[16]")),
    ("a 비갱신형 point repriced and an early ultimate (rules 13, 14)",
     _then(_set("premium_factor_init", [16], 1.05),
           _set("pols_waived_ult_init", [14], 1e-9)),
     FACTOR_ONE.replace("{points}", "[16]")),
]


def _cohort_set(column, lines, value):
    """An edit of the cohorts that writes ``value`` into ``column`` on ``lines``, the
    file's lines, the header line 1."""
    def edit(cohorts):
        cells = cohorts[column].astype(object)
        at = cohorts.index.isin([line - 2 for line in lines])
        return cohorts.assign(**{column: cells.where(~at, value)})
    return edit


def _lines_of(point, lags):
    """The committed cohorts' lines, the header line 1, of ``point``'s ``lags``."""
    cohorts = _committed_cohorts()
    at = cohorts.index[(cohorts["point_id"] == point) & cohorts["lag"].isin(lags)]
    return (at + 2).tolist()


def _read_back(x):
    """``x`` as ``Data`` reads it back from a table ``kr_sec_support.temp_inputs`` writes:
    the house writer's text for it (``_float_texts``), read by pandas' default parser, which
    the models read their tables with and which cannot produce every double."""
    text = _float_texts([x])[0]
    return float(pd.read_csv(io.StringIO(f"x\n{text}\n"))["x"].iloc[0])


def _states_edge(tol=1e-10):
    """``(edge, past)``: the healthy share at which a point's states, its healthy share
    alone, sum to 1 within ``tol`` by the most ``Data`` admits, and the first below it
    that they do not, each one a table holds as itself (:func:`_read_back`).

    ``Data``'s rule 7 holds ``abs(total - 1) <= state_sum_tol``; on a point in force that
    holds no cohort and no ultimate, the anchor at 2, inside its 면책기간, the total is its
    healthy share, ``h``, and ``1 - h`` is exact, so the edge is the smallest ``h`` whose
    ``1 - h`` is ``tol`` or less, found float by float (JPLIB-SEC-PLAN.md §4, *Settled by
    Medical's E step*), and the share is held at or below 1 by the table's own rule.
    """
    edge = 1.0 - tol
    while 1.0 - math.nextafter(edge, 0.0) <= tol:
        edge = math.nextafter(edge, 0.0)
    while not (1.0 - edge <= tol and _read_back(edge) == edge):
        edge = math.nextafter(edge, 1.0)
    past = math.nextafter(edge, 0.0)
    while _read_back(past) != past:
        past = math.nextafter(past, 0.0)
    assert 1.0 - past > tol
    return edge, past


STATES_EDGE, STATES_PAST = _states_edge()
_AT_2 = _label(_committed(), "derived", 1, 2)

# The cohorts' faults that read a table of their own beside them, as {case: the edit of
# the committed table}: the anchor at 2, which holds no cohort, its states off 1 by the
# first float past state_sum_tol, which the edges test holds at its edge.
COHORTS_TABLES = {
    "the states off 1 by the first float past the tolerance":
        _set("pols_healthy_init", [_AT_2], STATES_PAST),
}

# The cohorts' faults, each read with the committed table but where COHORTS_TABLES gives one
# of its own, as (case, the edit of the cohorts, the message after the file's name).  The
# committed cohorts hold point 12's lags 1 to 9 on lines 2 to 10, then point 13's 1 to 13,
# point 14's 1 to 60 and so on.
COHORTS_MALFORMED = [
    ("no lag column", lambda c: c.drop(columns="lag"), "{file} has no lag column"),
    ("no pols_minor_init column", lambda c: c.drop(columns="pols_minor_init"),
     "{file} has no pols_minor_init column"),
    ("a fractional lag", _cohort_set("lag", [2], 1.5),
     "{file}: lag must be a whole number; it is not on line [2]"),
    ("a blank point_id", _cohort_set("point_id", [3], NAN),
     "{file}: point_id must be a whole number; it is not on line [3]"),
    ("a lag at 2**53", _cohort_set("lag", [2], 2.0 ** 53),
     "{file}: lag must be below 2**53 in size; it is not on line [2]"),
    ("a point the table lacks", _cohort_set("point_id", [2], 99),
     "{file}: point_id [99] on line [2] is no point of model_point_table_sec.csv"),
    ("a lag twice", _cohort_set("lag", [3], 1),
     "{file}: each point_id and lag must have one row; point_id 12 lag 1 is on line "
     "[2, 3]"),
    ("a lag of 0", _cohort_set("lag", [2], 0),
     "{file}: lag must be from 1 to its point's min(60, duration_mth - W), W the "
     "면책기간; it is not on line [2]"),
    ("a lag past the 면책기간", _cohort_set("lag", [10], 10),
     "{file}: lag must be from 1 to its point's min(60, duration_mth - W), W the "
     "면책기간; it is not on line [10]"),
    ("a lag of 61", lambda c: _cohort_set("lag", _lines_of(14, [60]), 61)(c),
     "{file}: lag must be from 1 to its point's min(60, duration_mth - W), W the "
     "면책기간; it is not on line " + str(_lines_of(14, [60]))),
    ("a cohort on a twin", _cohort_set("point_id", [2], 1),
     "{file}: lag must be from 1 to its point's min(60, duration_mth - W), W the "
     "면책기간; it is not on line [2]"),
    ("a share one float below 0",
     _cohort_set("pols_waived_init", [2], math.nextafter(0.0, -1.0)),
     "{file}: pols_waived_init must be a number from 0 to 1; it is not on line [2]"),
    ("a share one float past 1",
     _cohort_set("pols_minor_init", [2], math.nextafter(1.0, 2.0)),
     "{file}: pols_minor_init must be a number from 0 to 1; it is not on line [2]"),
    ("a blank share", _cohort_set("pols_minor_init", [4], NAN),
     "{file}: pols_minor_init must be a number from 0 to 1; it is not on line [4]"),
    ("a text share", _cohort_set("pols_waived_init", [4], "some"),
     "{file}: pols_waived_init must be a number from 0 to 1; it is not on line [4]"),
    ("the states off 1 by twice the tolerance",
     lambda c: c.assign(pols_waived_init=c["pols_waived_init"].where(
         c.index != 1, c["pols_waived_init"] + 2e-10)),
     "{file}: pols_healthy_init, the point's pols_waived_init and pols_minor_init and the "
     "two ultimates must sum to 1 within 1e-10, or to 0 on a point counting 0; they do not "
     "at point_id [12]"),
    ("the states off 1 by the first float past the tolerance", lambda c: c,
     "{file}: pols_healthy_init, the point's pols_waived_init and pols_minor_init and the "
     "two ultimates must sum to 1 within 1e-10, or to 0 on a point counting 0; they do not "
     f"at point_id [{_AT_2}]"),
    # Rules held in their order, each case breaking two and named by the first, one in
    # each stretch of the list (JPLIB-SEC-PLAN.md §4, *Decided at the review of M17*).
    ("no lag column and a blank point_id (rules 1, 2)",
     _then(_cohort_set("point_id", [3], NAN), lambda c: c.drop(columns="lag")),
     "{file} has no lag column"),
    ("a fractional lag and a point the table lacks (rules 2, 3)",
     _then(_cohort_set("lag", [2], 1.5), _cohort_set("point_id", [3], 99)),
     "{file}: lag must be a whole number; it is not on line [2]"),
    ("a fractional lag and a lag twice (rules 2, 4)",
     _then(_cohort_set("lag", [2], 1.5), _cohort_set("lag", [4], 2)),
     "{file}: lag must be a whole number; it is not on line [2]"),
    ("a point the table lacks and a lag twice (rules 3, 4)",
     _then(_cohort_set("point_id", [2], 99), _cohort_set("lag", [4], 2)),
     "{file}: point_id [99] on line [2] is no point of model_point_table_sec.csv"),
    ("a lag twice and a lag of 0 (rules 4, 5)",
     _then(_cohort_set("lag", [3], 1), _cohort_set("lag", [5], 0)),
     "{file}: each point_id and lag must have one row; point_id 12 lag 1 is on line "
     "[2, 3]"),
    ("a lag of 0 and a share past 1 (rules 5, 6)",
     _then(_cohort_set("lag", [2], 0), _cohort_set("pols_minor_init", [3], 1.1)),
     "{file}: lag must be from 1 to its point's min(60, duration_mth - W), W the "
     "면책기간; it is not on line [2]"),
    ("a share past 1 and the states off 1 (rules 6, 7)",
     _then(_cohort_set("pols_minor_init", [2], 1.1),
           lambda c: c.assign(pols_waived_init=c["pols_waived_init"].where(
               c.index != 11, c["pols_waived_init"] + 2e-10))),
     "{file}: pols_minor_init must be a number from 0 to 1; it is not on line [2]"),
]
assert set(COHORTS_TABLES) <= {c[0] for c in COHORTS_MALFORMED}


# Point labels as an extract would give them, no row's position plus one, so that a
# refusal naming a row by its position names another (JPLIB-SEC-PLAN.md §4, *Decided at the
# reviews of M10, M4 and Term's pool*): the committed points relabelled 130 down to 101.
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
    """One model, and beside it every table of :data:`MALFORMED` and every cohorts file of
    :data:`COHORTS_MALFORMED`, each a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points ``Data.model_point_file``, or ``Data.diag_cohorts_file``, at its own
    file, which clears the table, and reads it afresh.  Each table is edited by its
    committed labels and then relabelled as an extract is, :data:`EXTRACT_LABELS`, no row's
    position plus one, so that a refusal naming a row by its position names another
    (:func:`_relabelled`); the cohorts, each a file of the model point table's kind, keep
    the committed labels, read with the committed table, or with a table of their own
    where :data:`COHORTS_TABLES` gives one, its file under ``(case, TABLE)``.  Returns
    ``(model, {case: filename})``.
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
    for number, (case, edit, _) in enumerate(COHORTS_MALFORMED):
        files[case] = f"cohorts_{number:03d}_sec.csv"
        temp_inputs(root, model_path(SEC), model_points=edit(_committed_cohorts()),
                    model_point_file=files[case])
        if case in COHORTS_TABLES:
            files[case, TABLE] = f"cohorts_{number:03d}_table_sec.csv"
            temp_inputs(root, model_path(SEC),
                        model_points=COHORTS_TABLES[case](_committed()),
                        model_point_file=files[case, TABLE])
    model = mx.read_model(root / SEC, name=_name("malformed"))
    try:
        yield model, files
    finally:
        model.close()


class TestMalformed:
    """T5's malformed tables and cohorts, on the one model the class's fixture reads."""

    @pytest.mark.parametrize("case, edit, message", MALFORMED,
                             ids=[c[0] for c in MALFORMED])
    def test_a_malformed_in_force_row_is_refused_naming_its_point(self, malformed, case,
                                                                   edit, message):
        """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5).

        Each table is relabelled off its positions (:func:`malformed`), and each message
        names the rows at fault by the labels the file gives them.  The last cases hold the
        rules' order, each breaking two rules and named by the first.
        """
        model, files = malformed
        model.Data.diag_cohorts_file = COHORTS
        model.Data.model_point_file = files[case]
        _refused(model.Data.model_point_table,
                 _relabelled(message.format(file=files[case])))

    @pytest.mark.parametrize("case, edit, message", COHORTS_MALFORMED,
                             ids=[c[0] for c in COHORTS_MALFORMED])
    def test_malformed_cohorts_are_refused_naming_their_lines(self, malformed, case, edit,
                                                              message):
        """``Data.diag_cohorts()`` refuses the cohorts, naming the lines or the points.

        Each file is the committed cohorts with one fault, read with the committed table:
        a column missing; a key that is not whole or not below ``2**53``; a point the table
        lacks; a lag held twice; a lag outside 1 to its point's ``min(60, duration_mth -
        W)``, a cohort on a point not in force among them; a share outside 0 to 1; and the
        states off 1 by twice ``state_sum_tol``, and, on a table of its own, by the first
        float past it (:data:`COHORTS_TABLES`), which the edges test holds at its edge.
        The last cases hold the rules' order, one in each stretch of the list.
        """
        model, files = malformed
        model.Data.model_point_file = files.get((case, TABLE), TABLE)
        model.Data.diag_cohorts_file = files[case]
        _refused(model.Data.diag_cohorts, message.format(file=files[case]))


def test_the_state_sum_tolerance_is_a_finite_reference(tmp_path):
    """``Data.state_sum_tol`` is refused unless a finite number (T5; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    It holds a point's states to a sum of 1, the healthy share, its cohorts and the two
    ultimates: at infinity no sum could fail the rule, and at NaN or minus infinity every
    sum would, each then named as off 1.  So each value not finite is refused by name,
    before the sums are compared, by the cell that reads it, and every point reads it
    alike.  The tolerance is pinned from both sides as well: states off 1 by twice it are
    refused (:data:`COHORTS_MALFORMED`), and off by half of it read (the edges test).
    Restored, the cohorts read again.
    """
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("tolerance"))
    try:
        assert model.Data.state_sum_tol == 1e-10
        for value in (math.nan, math.inf, -math.inf):
            model.Data.state_sum_tol = value
            _refused(model.Data.diag_cohorts,
                     f"state_sum_tol must be a finite number, not {float(value)}")
        model.Data.state_sum_tol = 1e-10
        assert len(model.Data.diag_cohorts()) == len(_committed_cohorts())
    finally:
        _release_all(model)
        model.close()


# Each horizon the horizon test sets, as (horizon, what modelx does, the future points it
# refuses): None, the committed table read; or the refusal's kind, "later" the future
# points issued past it, "no future" every future point at 0, and "negative", "not finite"
# and "not whole" the horizon itself.  The committed future point is issued 13 months on,
# point 29.
HORIZONS = [(120, None, []), (13, None, []), (12, "later", [29]), (0, "no future", [29]),
            (-1, "negative", []), (12.0, "later", [29]), (-1.0, "negative", []),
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

    The committed table's future point is issued 13 months on.  It reads at the shipped
    120 months and at 13, and is refused at 12, by name.  At 0 the model takes no future
    new business, D4's fallback for a product that cannot support it, and the message says
    so.  A negative horizon is itself refused, and so is one that is not a finite number, at
    NaN or plus infinity admitting any issue date and at minus infinity raising
    ``OverflowError`` from the message's ``int()``, as jplib's W1 probe found
    (JPLIB-SEC-PLAN.md §4): refused by name, printed as ``float()`` prints it.  And one
    that is not a whole number of months is refused by name, printed as a float, before its
    sign is read: 12.5, which a compiled model would hold as 12, and -0.5, which it would
    hold as 0 (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).  Setting the
    Reference clears the table, so each value is read afresh.
    """
    committed = _committed()
    assert [_label(committed, "future", 9, -13)] == [29]
    model = mx.read_model(_sec_inputs(tmp_path, committed), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        for horizon, kind, points in HORIZONS:
            model.Data.future_horizon_mth = horizon
            if kind is None:
                assert len(model.Data.model_point_table()) == len(committed), horizon
                continue
            _refused(model.Data.model_point_table, _horizon_refusal(horizon, kind, points))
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
    """A point whose frame has ended has none, and ``proj_len()`` refuses it by name.

    The anchor cell at its 100세 계약해당일, the frame's last row, is moved on to
    ``duration_mth`` 721, the month after it.  That is a rule of the product, not of the
    table: it needs the frame the point's own columns and the References give, read where
    the frame is defined, so the table reads, and the point is refused on its first
    projection, rather than projecting nothing.  A loop over the block would meet the point
    only when it reached it, after projecting the points before it, so ``run_sec.py
    --block``, run beside the table, asks every point for its frame first: it fails naming
    the point, and prints nothing but its header before.  The point's cohorts read as they
    are, its 60 lags still ``min(60, duration_mth - W)``.
    """
    moved = _label(_committed(), "derived", 1, 720)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 721))
    message = (f"point_id {moved}: duration_mth 721 is at or past the end of the frame, "
               f"policy month 721")
    try:
        assert len(model.Data.model_point_table()) == len(_committed())
        assert len(model.Data.diag_cohorts()) == len(_committed_cohorts())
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
# Cancer_KR_S does, but whole, so each reads.  product-spec.md writes issue ages from 15 to
# 65 and cover to the 100세 계약해당일 [std] (3) (5), and the compiled caches will be sized
# from them; each bound is refused just outside it here, and accepted at it in the edges
# test.  And each bound, moved past a committed twin, refuses it, which at the shipped
# bound projects its frame: the Reference is what refuses it.  Point 5 is the youngest,
# issued at 15; point 6 the oldest, 65; point 1 the anchor at 40.
def _age_bounds(point, age, low, high):
    return (f"point_id {point}: the issue age, {age}, is outside issue_age_min to "
            f"issue_age_max, {low} to {high}")


def _expiry(point, age, bound):
    return (f"point_id {point}: the expiry age, {age}, is above expiry_age_max, {bound}: a "
            f"frame would outrun the contract's longest cover")


NOT_ISSUED = [
    ("an issue age of 14", _set("issue_age", [5], 14), {}, 5, _age_bounds(5, 14, 15, 65),
     None),
    ("an issue age of 66", _set("issue_age", [6], 66), {}, 6, _age_bounds(6, 66, 15, 65),
     None),
    ("an issue age below a bound raised to 16", None, {"issue_age_min": 16}, 5,
     _age_bounds(5, 15, 16, 65), 1021),
    ("an issue age above a bound lowered to 64", None, {"issue_age_max": 64}, 6,
     _age_bounds(6, 65, 15, 64), 421),
    ("an expiry past a bound lowered to 99", None, {"expiry_age_max": 99}, 1,
     _expiry(1, 100, 99), 721),
    ("an expiry at the issue age", _set("issue_age", [1], 100), {"issue_age_max": 100}, 1,
     "point_id 1: the expiry age, 100, is at or below the issue age, 100, which leaves no "
     "cover", None),
    # Each bound written as a float too, which a message prints as an int either way: a
    # refusal printing a bound as set would print 16.0 here, and 16 above.
    ("an issue age below a bound raised to 16, written as a float", None,
     {"issue_age_min": 16.0}, 5, _age_bounds(5, 15, 16, 65), 1021),
    ("an issue age above a bound lowered to 64, written as a float", None,
     {"issue_age_max": 64.0}, 6, _age_bounds(6, 65, 15, 64), 421),
    ("an expiry past a bound lowered to 99, written as a float", None,
     {"expiry_age_max": 99.0}, 1, _expiry(1, 100, 99), 721),
    ("a bound of half a year", None, {"issue_age_min": 15.5}, 1,
     "point_id 1: issue_age_min must be a whole number of years, not 15.5", 721),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.5).

    ``Cancer_KR_S`` enforces the issue age, 15 to 65, in its own words, and nothing else:
    an expiry of 110 projects on tables clamped at 100, an expiry at the issue age a
    one-row frame charging the outset strain, and one before it an empty frame, each with
    its checks True (KRLIB-SEC-PLAN.md §6.5, *Caches and bounds*).  The compiled model's
    caches will be sized from the contract: a frame of at most 1,021 months from issue at
    15.  So the frame refuses such a point, naming it, as it refuses a point past its
    frame, and every report with it (:data:`NOT_ISSUED`): each value just past a bound, and
    each bound moved past a committed twin, which projects at the shipped bound, on a model
    read afresh.  A bound off by one, or a refusal lost, lets a point through.  The table
    reads either way.  Each message is asserted whole, so that a bound printed as set,
    ``16.0`` where the message ends ``16``, fails, as a substring would not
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


def test_a_mortality_table_short_of_the_contract_s_ages_is_refused(tmp_path):
    """The mortality table is held to every age of the contract, 15 to 100 for each sex
    (KRLIB-SEC-PLAN.md §6.5, *Decided* 8).

    ``Cancer_KR_S`` reads the rate at ``min(age, the table's last age)``, so a table cut at
    90 reads q(90) at ages 91 to 100 without a word, and one starting at 20 raises
    ``KeyError`` at 19 on a point issued below it.  This model's ``Data`` checks the table's
    ages, each sex from the first to the last, and ``proj_len()`` refuses, on every point
    whatever its ages, a table that does not hold every age from ``issue_age_min`` to
    ``expiry_age_max``, naming both ends, each held one year past its edge too, a table
    cut at 99 and one from 16 (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*: each
    threshold one past it); ``mort_rate``'s own refusal of an age below the table, asked
    directly at a month the frame would read, names the point and the age.  The shipped
    table, 15 to 100, is the edge, which every other test reads.
    """
    def cut(low, high):
        return lambda m: m[(m["age"] >= low) & (m["age"] <= high)]

    for low, high in ((15, 90), (20, 100), (15, 99), (16, 100)):
        model = _read_edited(tmp_path / f"m{low}_{high}", lambda t: t,
                             {MORT: cut(low, high)})
        try:
            for point in (1, 6, 16):
                _refused_exactly(
                    _point(model, point).result_cf,
                    f"point_id {point}: mort_table.csv holds ages {low} to {high}, where a "
                    f"frame of the contract reads every age from issue_age_min, 15, to "
                    f"expiry_age_max, 100")
            if low > 15:
                _refused_exactly(
                    lambda: _point(model, 5).mort_rate(0),
                    "point_id 5: mort_table.csv has no rate at attained age 15")
        finally:
            _release_all(model)
            model.close()


def _without(point, lags):
    """``(table edit, cohorts)``: the committed cohorts without ``point``'s ``lags``, and
    an edit of the table that moves their shares into the point's healthy share, so that
    its states still sum to 1 and ``Data`` reads both."""
    cohorts = _committed_cohorts()
    gone = (cohorts["point_id"] == point) & cohorts["lag"].isin(lags)
    moved = float((cohorts.loc[gone, "pols_waived_init"]
                   + cohorts.loc[gone, "pols_minor_init"]).sum())
    healthy = float(_committed().at[point, "pols_healthy_init"]) + moved
    return (_set("pols_healthy_init", [point], healthy),
            cohorts[~gone].reset_index(drop=True))


def test_cohorts_that_do_not_hold_their_point_s_lags_are_refused_by_proj_len(tmp_path):
    """A point in force must hold each of its lags once, 1 to ``min(60, duration_mth -
    W)``, and ``proj_len()`` refuses one that does not, naming it (D8, R7).

    ``Data`` refuses a lag outside that range or held twice, and states that do not sum to
    1 (:data:`COHORTS_MALFORMED`), so the count of the lags a point holds is the one thing
    left to hold: the anchor at 12 without its lag 9, the oldest, or its lag 5, one inside
    the range, and the anchor at 64 without any cohort, each lag's shares moved into the
    healthy share so that the states still sum to 1 (:func:`_without`).  Each reads, and
    the frame refuses it, by the whole message.  The lag each accessor reads,
    ``pols_waived_init(lag)`` and ``pols_minor_init(lag)``, asks ``proj_len()`` first, so
    each reader's own refusal is held by asking it (JPLIB-SEC-PLAN.md §4, *Decided at the
    review of M12*).
    """
    at_12 = _label(_committed(), "derived", 1, 12)
    at_64 = _label(_committed(), "derived", 1, 64)
    cases = ((at_12, (9,), 8, 12, 9), (at_12, (5,), 8, 12, 9),
             (at_64, tuple(range(1, 61)), 0, 64, 60))
    for number, (point, lags, held, months, most) in enumerate(cases):
        edit, cohorts = _without(point, lags)
        model = _read_edited(tmp_path / str(number), edit, cohorts=cohorts)
        message = (f"point_id {point}: diag_cohorts_sec.csv holds {held} lags, where a "
                   f"point in force {months} months holds one for each of its lags 1 to "
                   f"{most}, min(60, duration_mth - W), W = 3")
        try:
            assert len(model.Data.diag_cohorts()) == len(cohorts)
            _refused_exactly(_point(model, point).result_cf, message)
            _refused_exactly(lambda: _point(model, point).pols_waived_init(1), message)
            _refused_exactly(lambda: _point(model, point).pols_minor_init(1), message)
        finally:
            _release_all(model)
            model.close()


def test_cohorts_that_fill_a_wait_the_tier_table_shortens_are_read(tmp_path):
    """``Data`` and the frame read a point's 면책기간 alike, ``W`` the shorter of its own wait
    and the tier table's general wait (§6.5, *Review and rework*, finding 9).

    On a tier table whose general wait is 0, the anchor at 12, whose own wait is 3 months,
    has a 면책기간 of 0 and holds a lag for each of its months, 1 to 12: its lags 10 to 12,
    which the shipped tier table's 면책기간 refuses (:data:`COHORTS_MALFORMED`), are read,
    each with shares of 0, and the frame accepts the twelve, the point projecting with
    every check True; with its lag 12 dropped, the frame refuses the eleven, by the whole
    message, ``W = 0``.  ``Data``'s lag range and ``proj_len()``'s count each read the
    tier table's wait, which only a tier table whose wait is the shorter shows: the
    shipped one's, 3 months, is every point's own or longer.
    """
    at_12 = _label(_committed(), "derived", 1, 12)
    no_wait = {TIER: _written("wait_months", 0, _key_is("tier", "general"))}
    held = _committed_cohorts()
    more = pd.DataFrame({"point_id": at_12, "lag": [10, 11, 12], "pols_waived_init": 0.0,
                         "pols_minor_init": 0.0})
    cohorts = pd.concat([held, more], ignore_index=True)
    for number, (kept, count) in enumerate(((cohorts, 12), (cohorts.iloc[:-1], 11))):
        model = _read_edited(tmp_path / str(number), lambda t: t, edits=no_wait,
                             cohorts=kept)
        try:
            assert _cohorts_held(model, at_12) == count
            p = _point(model, at_12)
            assert p.tier_wait_months(_code(p, "GENERAL")) == 0
            if count == 12:
                assert p.proj_len() == 709
                failed = [c for c in CHECK_CELLS if p.cells[c]() is not True]
                assert not failed, failed
            else:
                _refused_exactly(
                    p.result_cf,
                    f"point_id {at_12}: diag_cohorts_sec.csv holds 11 lags, where a point "
                    f"in force 12 months holds one for each of its lags 1 to 12, min(60, "
                    f"duration_mth - W), W = 0")
            del p
        finally:
            _release_all(model)
            model.close()


# Each Reference the frame holds to a domain, at the edges of it, as (case, the Reference,
# its value, the points that read it, what the model does, and the refusal after the
# point's label, or None): "accepted", every such point projected and the twin of the S
# point that reads it S's in every cell; "refused", proj_len() refusing the Reference on
# every such point.  Cancer_KR_S takes each without a word: a negative mortality or
# incidence factor, a negative amount, a zero sa_ref (ZeroDivisionError), an interest rate
# below -1 (a complex account), loadings past 1 (a negative allocation), a surrender charge
# period of 0 (ZeroDivisionError), a void switch read as on at 0.5, a cv_floor_ratio or
# cv_post_pay_ratio that fails check_cv_floor, a stay cap below the longest stay that fails
# check_hosp_cap, and on the readers, a negative diagnosed lapse loading or a renewal period
# of 0 (ZeroDivisionError) (§6.5, *S's own defects met*; *Decided* 4 and 5).  A value
# written as an int, which a compiled model will hold as a float, is refused in the same
# words.  NaN and the infinities are refused on every point, whether it reads the
# Reference or not (NONFINITE_DOMAINS).  The readers: "all" every point; "nowaiver" the
# points whose waiver does not fire on diagnosis, the only ones to read the diagnosed lapse
# loading; "gaengsin" the 갱신형 points, the only ones to reprice.
def _from_0(ref, value):
    return f"{ref} must be a finite number, 0 or more, not {float(value)}"


def _zero_or_more(ref, readers="all"):
    return [(f"{ref} at {case}", ref, value, readers, outcome,
             None if outcome == "accepted" else _from_0(ref, value))
            for case, value, outcome in (
                ("0", 0.0, "accepted"), ("the int 0", 0, "accepted"),
                ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
                ("the int -1", -1, "refused"))]


def _acq_edge(maint=0.05):
    """The largest acquisition loading the frame accepts beside ``maint``, the shipped
    maintenance loading, found float by float in the bound's own sum, ``acq + maint <=
    1.0``: 0.9500000000000001, the float above 0.95, since the sum rounds to 1."""
    acq = 1.0 - maint
    while not acq + maint <= 1.0:
        acq = math.nextafter(acq, 0.0)
    while math.nextafter(acq, 2.0) + maint <= 1.0:
        acq = math.nextafter(acq, 2.0)
    return acq


ACQ_EDGE = _acq_edge()

DOMAINS = [
    ("mort_be_factor at 0", "mort_be_factor", 0.0, "all", "accepted", None),
    ("mort_be_factor at the float below 0", "mort_be_factor", math.nextafter(0.0, -1.0),
     "all", "refused", "mort_be_factor must be NaN or a finite number, 0 or more, not "
     f"{math.nextafter(0.0, -1.0)}"),
    ("mort_be_factor at the int -1", "mort_be_factor", -1, "all", "refused",
     "mort_be_factor must be NaN or a finite number, 0 or more, not -1.0"),
    *_zero_or_more("inc_be_factor"), *_zero_or_more("hosp_daily_base"),
    *_zero_or_more("surg_open_base"), *_zero_or_more("surg_closed_base"),
    *_zero_or_more("treat_base"), *_zero_or_more("prem_load_maint"),
    *_zero_or_more("surr_chg_coef"), *_zero_or_more("surr_chg_cap_months"),
    *_zero_or_more("notional_sa_ratio"), *_zero_or_more("lapse_canc_factor", "nowaiver"),
    *[(f"void_adjust at {case}", "void_adjust", value, "all", outcome,
       None if outcome == "accepted"
       else f"void_adjust must be 0 or 1, not {float(value)}")
      for case, value, outcome in (("1", 1.0, "accepted"), ("the int 1", 1, "accepted"),
                                   ("0.5", 0.5, "refused"), ("the int 2", 2, "refused"))],
    *[(f"sa_ref at {case}", "sa_ref", value, "all", outcome,
       None if outcome == "accepted"
       else f"sa_ref must be a finite number above 0, not {float(value)}")
      for case, value, outcome in (("1", 1.0, "accepted"), ("0", 0.0, "refused"),
                                   ("the int -1", -1, "refused"))],
    *[(f"hosp_day_cap_days at {case}", "hosp_day_cap_days", value, "all", outcome,
       None if outcome == "accepted" else message)
      for case, value, outcome, message in (
          ("15, the longest stay", 15.0, "accepted", None),
          ("the int 15", 15, "accepted", None),
          ("14", 14.0, "refused",
           "hosp_day_cap_days, 14.0, is below care_table.csv's longest mean stay, 15.0 "
           "days, where check_hosp_cap would fail"),
          ("14.5", 14.5, "refused",
           "hosp_day_cap_days must be a whole number of days, not 14.5"),
          ("the int 14", 14, "refused",
           "hosp_day_cap_days, 14.0, is below care_table.csv's longest mean stay, 15.0 "
           "days, where check_hosp_cap would fail"))],
    *[(f"prem_int_rate at {case}", "prem_int_rate", value, "all", outcome,
       None if outcome == "accepted"
       else f"prem_int_rate must be a finite number above -1, not {float(value)}")
      for case, value, outcome in (
          ("the float above -1", math.nextafter(-1.0, 0.0), "accepted"),
          ("0", 0.0, "accepted"), ("-1", -1.0, "refused"), ("the int -2", -2, "refused"))],
    ("prem_load_acq at the float below 0", "prem_load_acq", math.nextafter(0.0, -1.0),
     "all", "refused", _from_0("prem_load_acq", math.nextafter(0.0, -1.0))),
    ("prem_load_acq at the int -1", "prem_load_acq", -1, "all", "refused",
     _from_0("prem_load_acq", -1)),
    ("prem_load_acq at its edge, the loadings at 1", "prem_load_acq", ACQ_EDGE, "all",
     "accepted", None),
    ("prem_load_acq one float past its edge", "prem_load_acq",
     math.nextafter(ACQ_EDGE, 2.0), "all", "refused",
     f"prem_load_acq, {math.nextafter(ACQ_EDGE, 2.0)}, and prem_load_maint, 0.05, together "
     f"pass 1, where the premium allocated to the account would be negative"),
    ("prem_load_acq at the int 1, the loadings past 1", "prem_load_acq", 1, "all", "refused",
     "prem_load_acq, 1.0, and prem_load_maint, 0.05, together pass 1, where the premium "
     "allocated to the account would be negative"),
    ("prem_load_maint at the int 1, the loadings past 1", "prem_load_maint", 1, "all",
     "refused", "prem_load_acq, 0.1, and prem_load_maint, 1.0, together pass 1, where the "
     "premium allocated to the account would be negative"),
    *[(f"surr_chg_period_y at {case}", "surr_chg_period_y", value, "all", outcome,
       None if outcome == "accepted"
       else f"surr_chg_period_y must be a whole number of years, 1 or more, not "
            f"{float(value)}")
      for case, value, outcome in (("1", 1.0, "accepted"), ("the int 7", 7, "accepted"),
                                   ("0", 0.0, "refused"), ("6.5", 6.5, "refused"),
                                   ("the int 0", 0, "refused"))],
    *[(f"cv_floor_ratio at {case}", "cv_floor_ratio", value, "all", outcome,
       None if outcome == "accepted"
       else f"cv_floor_ratio must be 0, the 미지급형's nil value during the 납입기간, where "
            f"check_cv_floor would fail, not {float(value)}")
      for case, value, outcome in (("-0.0", -0.0, "accepted"),
                                   ("the float above 0", 5e-324, "refused"),
                                   ("0.5", 0.5, "refused"), ("the int 1", 1, "refused"))],
    *[(f"cv_post_pay_ratio at {case}", "cv_post_pay_ratio", value, "all", outcome,
       None if outcome == "accepted"
       else f"cv_post_pay_ratio must be a number from 0 to 1, where check_cv_floor would "
            f"fail outside it, not {float(value)}")
      for case, value, outcome in (("0", 0.0, "accepted"), ("1", 1.0, "accepted"),
                                   ("the float above 1", math.nextafter(1.0, 2.0),
                                    "refused"),
                                   ("the float below 0", math.nextafter(0.0, -1.0),
                                    "refused"), ("the int 2", 2, "refused"))],
    *[(f"comm_renewal_start at {case}", "comm_renewal_start", value, "all", outcome,
       None if outcome == "accepted"
       else f"comm_renewal_start must be a whole number of months, 0 or more, not "
            f"{float(value)}")
      for case, value, outcome in (("0", 0.0, "accepted"), ("11.5", 11.5, "refused"),
                                   ("the int -1", -1, "refused"))],
    *[(f"renew_reprice_rate at {case}", "renew_reprice_rate", value, "gaengsin", outcome,
       None if outcome == "accepted"
       else f"renew_reprice_rate must be a finite number above -1, not {float(value)}")
      for case, value, outcome in (
          ("the float above -1", math.nextafter(-1.0, 0.0), "accepted"),
          ("-1", -1.0, "refused"), ("the int -2", -2, "refused"))],
    *[(f"renewal_months at {case}", "renewal_months", value, "gaengsin", outcome,
       None if outcome == "accepted"
       else f"renewal_months must be a whole number of months, 1 or more, not "
            f"{float(value)}")
      for case, value, outcome in (("1", 1.0, "accepted"), ("0", 0.0, "refused"),
                                   ("60.5", 60.5, "refused"), ("the int 0", 0, "refused"))],
]

# The twin of an S point that reads each kind of Reference, which an accepted value
# compares with S: the oldest point, the shortest frame, the no-waiver point and the 갱신형
# point.
DOMAIN_TWIN = {"all": 6, "nowaiver": 9, "gaengsin": 3}

# The accepted cases whose twin the default run compares with S, the first of each kind of
# reader: a twin's comparison costs most, and the frame's acceptance, asked of every point
# that reads the value, costs little.  The full grid compares every accepted case's twin
# (KR6).
DOMAINS_COMPARED = frozenset({"mort_be_factor at 0", "lapse_canc_factor at 0",
                              "renew_reprice_rate at the float above -1"})


def _readers(table, readers):
    """The labels of ``table``'s points that read a Reference of ``readers``
    (:data:`DOMAINS`)."""
    if readers == "all":
        return list(table.index)
    if readers == "nowaiver":
        return [label for label in table.index
                if table.at[label, "waiver_trigger"] != "cancer_diag"]
    return [label for label in table.index if table.at[label, "chassis"] == "gaengsin"]


@pytest.mark.parametrize("case, ref, value, readers, outcome, message", DOMAINS,
                         ids=[c[0] for c in DOMAINS])
def test_a_reference_outside_its_domain_is_refused(case, ref, value, readers, outcome,
                                                   message):
    """A Reference outside its domain is refused on the points that read it, and inside it
    every such point projects (§6.5, T5).

    This model keeps S's formulas, and its frame refuses such a value on every point that
    reads it, naming the point and the Reference, the message whole; the float next outside
    an edge is refused, and so is a value written as an int, which the message prints as
    the float a compiled model holds (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C
    step*); NaN and the infinities are refused on every point (:data:`NONFINITE_DOMAINS`).
    Inside it the frame refuses no such point, and the twin of S's point that reads it is
    S's in every cell.  A point that does not read the Reference takes whatever finite
    number it is.  The value is set in both models as each is read, before either computes
    anything, the form that runs compiled unchanged (K7).  Every case runs by default; the
    twin's comparison with S runs by default on :data:`DOMAINS_COMPARED`, one case for
    each kind of reader, and on every accepted case with the full grid.
    """
    sec = mx.read_model(model_path(SEC), name=_name("domain"))
    s = mx.read_model(model_path(TWIN), name=_name("domain_s"))
    try:
        setattr(sec.Projection, ref, value)
        setattr(s.Projection, ref, value)
        table = sec.Data.model_point_table()
        reads = _readers(table, readers)
        others = [label for label in table.index if label not in reads]
        assert reads and (others or readers == "all")
        if outcome == "refused":
            for label in reads:
                _refused_exactly(_point(sec, label).result_cf,
                                 f"point_id {label}: {message}")
                _release(sec, _key(sec, label))
        else:
            for label in reads:
                assert _point(sec, label).proj_len() > 0, label
                _release(sec, _key(sec, label))
        if outcome == "accepted" and (SEC_FULL or case in DOMAINS_COMPARED):
            s_proj = _point(s, DOMAIN_TWIN[readers])
            _sweep_s(s_proj)
            twin = _label(table, "twin", DOMAIN_TWIN[readers], 0)
            assert _compare(s_proj, _point(sec, twin), 0,
                            TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], case
            del s_proj
        for label in others[:1]:
            assert _point(sec, label).proj_len() > 0
    finally:
        for model in (s, sec):
            _release_all(model)
            model.close()


def test_a_gaengsin_point_repriced_before_its_first_renewal_is_refused(tmp_path):
    """A 갱신형 point not past its first 갱신 carries a repricing factor of 1, and the frame
    refuses any other, naming the point (KRLIB-SEC-PLAN.md §6.5; §6.4's review: a state
    ``Data`` accepts on a point ``Cancer_KR_S`` never brings to it).

    ``Cancer_KR_S``'s factor is ``(1 + rho)^n``, ``n`` the 갱신 made, so a point valued at or
    before its first, policy month 120, holds 1, whatever the repricing rate; the 갱신 at
    the valuation instant is month 0's, made at today's rate.  The 갱신형 row at 120 with a
    factor one float above 1 is refused by ``proj_len()``, the message whole; the same row a
    month later, past its first 갱신, reads any factor, and projects.  ``Data`` reads both,
    since ``renewal_months`` is the frame's Reference.
    """
    at_120 = _label(_committed(), "derived", 3, 120)
    above = math.nextafter(1.0, 2.0)
    model = _read_edited(tmp_path / "at", _set("premium_factor_init", [at_120], above))
    try:
        _refused_exactly(_point(model, at_120).result_cf,
                         f"point_id {at_120}: premium_factor_init, {above!r}, must be 1 "
                         f"before the first 갱신, at policy month 120: no renewal has "
                         f"repriced the premium")
    finally:
        _release_all(model)
        model.close()
    model = _read_edited(tmp_path / "after", _then(
        _set("premium_factor_init", [at_120], 1.05), _set("duration_mth", [at_120], 121)))
    try:
        p = _point(model, at_120)
        assert (p.proj_len(), p.premium_factor(0)) == (600, 1.05)
        del p
    finally:
        _release_all(model)
        model.close()


# proj_len()'s refusals in the order it makes them, each as (case, the References that
# break it, the point it is asked of, the message after the point's label).  A pair of
# consecutive refusals broken together must give the first's message, so that the order
# the docstring states is the order the frame keeps (§6.4's review: proj_len()'s order of
# refusals held by no test).  The References each refusal reads are disjoint from its
# neighbour's, but the stay cap's two, whose second is the cap below the longest stay, and
# the loadings' sum, which follows its two parts.  The no-waiver block is asked of the
# no-waiver point, the 갱신형 block of the 갱신형 point, and the rest of the anchor.
_NW = _label(_committed(), "twin", 9, 0)
_GS = _label(_committed(), "twin", 3, 0)
ORDER = [
    ("issue_age_min not whole", {"issue_age_min": 15.5}, 1,
     "issue_age_min must be a whole number of years, not 15.5"),
    ("issue_age_max not whole", {"issue_age_max": 64.5}, 1,
     "issue_age_max must be a whole number of years, not 64.5"),
    ("expiry_age_max not whole", {"expiry_age_max": 99.5}, 1,
     "expiry_age_max must be a whole number of years, not 99.5"),
    ("roll_fwd_tol not finite", {"roll_fwd_tol": math.nan}, 1,
     "roll_fwd_tol must be a finite number, not nan"),
    ("mort_be_factor infinite", {"mort_be_factor": math.inf}, 1,
     "mort_be_factor must be NaN or a finite number, 0 or more, not inf"),
    ("inc_be_factor below 0", {"inc_be_factor": -1.0}, 1,
     "inc_be_factor must be a finite number, 0 or more, not -1.0"),
    ("void_adjust at 0.5", {"void_adjust": 0.5}, 1, "void_adjust must be 0 or 1, not 0.5"),
    ("lapse_canc_factor not finite", {"lapse_canc_factor": math.nan}, 1,
     "lapse_canc_factor must be a finite number, not nan"),
    ("renew_reprice_rate not finite", {"renew_reprice_rate": math.nan}, 1,
     "renew_reprice_rate must be a finite number, not nan"),
    ("renewal_months not finite", {"renewal_months": math.nan}, 1,
     "renewal_months must be a finite number, not nan"),
    ("sa_ref at 0", {"sa_ref": 0.0}, 1, "sa_ref must be a finite number above 0, not 0.0"),
    *[(f"{ref} below 0", {ref: -1.0}, 1, _from_0(ref, -1.0))
      for ref in ("hosp_daily_base", "surg_open_base", "surg_closed_base", "treat_base")],
    ("hosp_day_cap_days not whole", {"hosp_day_cap_days": 14.5}, 1,
     "hosp_day_cap_days must be a whole number of days, not 14.5"),
    ("hosp_day_cap_days below the longest stay", {"hosp_day_cap_days": 14.0}, 1,
     "hosp_day_cap_days, 14.0, is below care_table.csv's longest mean stay, 15.0 days, "
     "where check_hosp_cap would fail"),
    ("prem_int_rate at -1", {"prem_int_rate": -1.0}, 1,
     "prem_int_rate must be a finite number above -1, not -1.0"),
    ("prem_load_acq below 0", {"prem_load_acq": -1.0}, 1, _from_0("prem_load_acq", -1.0)),
    ("prem_load_maint below 0", {"prem_load_maint": -1.0}, 1,
     _from_0("prem_load_maint", -1.0)),
    ("the loadings past 1", {"prem_load_acq": 0.96}, 1,
     "prem_load_acq, 0.96, and prem_load_maint, 0.05, together pass 1, where the premium "
     "allocated to the account would be negative"),
    ("surr_chg_period_y at 0", {"surr_chg_period_y": 0.0}, 1,
     "surr_chg_period_y must be a whole number of years, 1 or more, not 0.0"),
    *[(f"{ref} below 0", {ref: -1.0}, 1, _from_0(ref, -1.0))
      for ref in ("surr_chg_coef", "surr_chg_cap_months", "notional_sa_ratio")],
    ("cv_floor_ratio at 0.5", {"cv_floor_ratio": 0.5}, 1,
     "cv_floor_ratio must be 0, the 미지급형's nil value during the 납입기간, where "
     "check_cv_floor would fail, not 0.5"),
    ("cv_post_pay_ratio past 1", {"cv_post_pay_ratio": 1.5}, 1,
     "cv_post_pay_ratio must be a number from 0 to 1, where check_cv_floor would fail "
     "outside it, not 1.5"),
    ("comm_renewal_start below 0", {"comm_renewal_start": -1.0}, 1,
     "comm_renewal_start must be a whole number of months, 0 or more, not -1.0"),
    ("the issue age above its bound", {"issue_age_max": 39}, 1,
     "the issue age, 40, is outside issue_age_min to issue_age_max, 15 to 39"),
    ("the expiry above its bound", {"expiry_age_max": 99}, 1,
     "the expiry age, 100, is above expiry_age_max, 99: a frame would outrun the "
     "contract's longest cover"),
    ("lapse_canc_factor below 0, no waiver", {"lapse_canc_factor": -1.0}, _NW,
     "lapse_canc_factor must be a finite number, 0 or more, not -1.0"),
    ("renew_reprice_rate at -1, 갱신형", {"renew_reprice_rate": -1.0}, _GS,
     "renew_reprice_rate must be a finite number above -1, not -1.0"),
    ("renewal_months at 0, 갱신형", {"renewal_months": 0.0}, _GS,
     "renewal_months must be a whole number of months, 1 or more, not 0.0"),
]

# The pairs of consecutive refusals that can be broken together: neither the stay cap's two
# nor the loadings' sum beside its parts, which read the same References, and each pair on
# one point, the first refusal's.
ORDER_PAIRS = [(a, b) for a, b in zip(ORDER, ORDER[1:])
               if not set(a[1]) & set(b[1]) and (a[2] == b[2] or b[2] == 1 or a[2] == 1)]


@pytest.mark.parametrize("first, second", ORDER_PAIRS,
                         ids=[f"{a[0]} before {b[0]}" for a, b in ORDER_PAIRS])
def test_proj_len_refuses_in_the_order_it_states(first, second):
    """``proj_len()``'s refusals come in the order its docstring states, each pair of
    consecutive ones broken together giving the first's message, whole (§6.4's review).

    A refusal moved later would let the one after it speak first: so each pair of
    :data:`ORDER`'s neighbours is broken at once, on the point that reads the first, and
    its message is the first's.  The References are set on a model read for the test, and
    restored after it.
    """
    case, refs, point, message = first
    model = mx.read_model(model_path(SEC), name=_name("order"))
    try:
        for ref, value in {**second[1], **refs}.items():
            setattr(model.Projection, ref, value)
        label = point if point != 1 or second[2] == 1 else second[2]
        _refused_exactly(_point(model, label).result_cf, f"point_id {label}: {message}")
    finally:
        _release_all(model)
        model.close()


# proj_len()'s later stretches in their order, past the References' domains, each case
# breaking two neighbours and named by the earlier (JPLIB-SEC-PLAN.md §4, *Decided at the
# review of M11*: a refusal decided first is held first, each case setting a later
# refusal's input at fault too), as (case, the table's edit, the point and lags its cohorts
# lack, or None, the mortality table's ages kept, or None, the References set, the point,
# the message after its label).  The stretches: the contract's bounds, the issue age, the
# expiry and the mortality table; a frame ended; the cohorts' count; on a point whose
# waiver does not fire on diagnosis, the diagnosed lapse loading; on a 갱신형 point, the
# repricing rate, the renewal period and a factor before the first 갱신; and the incidence
# loading on every point.  Row 18 is the anchor at its 100세 계약해당일, 720; row 27 the
# no-waiver point at 240; row 20 the 갱신형 point at 120, its first 갱신, made both
# no-waiver and 갱신형 where a case needs it; row 12 the anchor at 12.  The incidence
# loading past its edge is 400.
_AT_720 = _label(_committed(), "derived", 1, 720)
_NW_240 = _label(_committed(), "derived", 9, 240)
_GS_120 = _label(_committed(), "derived", 3, 120)
_AT_12 = _label(_committed(), "derived", 1, 12)
_LOADED = {"inc_be_factor": 400.0}
LATER_ORDER = [
    ("the expiry above its bound before a mortality table cut short", None, None,
     (15, 90), {"expiry_age_max": 99}, 1,
     "the expiry age, 100, is above expiry_age_max, 99: a frame would outrun the "
     "contract's longest cover"),
    ("the mortality table before a frame ended", _set("duration_mth", [_AT_720], 721), None,
     (15, 90), {}, _AT_720,
     "mort_table.csv holds ages 15 to 90, where a frame of the contract reads every age "
     "from issue_age_min, 15, to expiry_age_max, 100"),
    ("a frame ended before the cohorts' count", _set("duration_mth", [_AT_720], 721),
     (_AT_720, (1,)), None, {}, _AT_720,
     "duration_mth 721 is at or past the end of the frame, policy month 721"),
    ("the cohorts' count before the diagnosed lapse loading", None, (_NW_240, (1,)), None,
     {"lapse_canc_factor": -1.0}, _NW_240,
     "diag_cohorts_sec.csv holds 59 lags, where a point in force 240 months holds one for "
     "each of its lags 1 to 60, min(60, duration_mth - W), W = 3"),
    ("the diagnosed lapse loading before the repricing rate",
     _set("waiver_trigger", [_GS_120], "none"), None, None,
     {"lapse_canc_factor": -1.0, "renew_reprice_rate": -1.0}, _GS_120,
     "lapse_canc_factor must be a finite number, 0 or more, not -1.0"),
    ("the repricing rate before the incidence loading", None, None, None,
     {"renew_reprice_rate": -1.0, **_LOADED}, _GS_120,
     "renew_reprice_rate must be a finite number above -1, not -1.0"),
    ("the renewal period before a factor before the first 갱신",
     _set("premium_factor_init", [_GS_120], 1.05), None, None, {"renewal_months": 0.0},
     _GS_120, "renewal_months must be a whole number of months, 1 or more, not 0.0"),
    ("a factor before the first 갱신 before the incidence loading",
     _set("premium_factor_init", [_GS_120], 1.05), None, None, dict(_LOADED), _GS_120,
     "premium_factor_init, 1.05, must be 1 before the first 갱신, at policy month 120: no "
     "renewal has repriced the premium"),
    ("the cohorts' count before the incidence loading", None, (_AT_12, (1,)), None,
     dict(_LOADED), _AT_12,
     "diag_cohorts_sec.csv holds 8 lags, where a point in force 12 months holds one for "
     "each of its lags 1 to 9, min(60, duration_mth - W), W = 3"),
]


@pytest.mark.parametrize("case, edit, short, ages, refs, point, message", LATER_ORDER,
                         ids=[c[0] for c in LATER_ORDER])
def test_proj_len_refuses_in_the_order_it_states_past_the_domains(
        tmp_path, case, edit, short, ages, refs, point, message):
    """``proj_len()``'s refusals past the References' domains come in the order its
    docstring states, each case breaking two neighbours and naming the earlier, whole
    (§6.5, *Review and rework*, finding 2; JPLIB-SEC-PLAN.md §4, *Decided at the review of
    M11*).

    :data:`ORDER` holds the domains' neighbours; these hold the stretches after them, each
    boundary by a case (:data:`LATER_ORDER`): the expiry before a mortality table cut
    short, that table before a frame ended, a frame ended before its cohorts' count, the
    count before the diagnosed lapse loading, that loading before the repricing rate on a
    point both no-waiver and 갱신형, the rate and a factor before the first 갱신 each before
    the incidence loading, the renewal period before that factor, and the count before the
    loading.  A cohort dropped moves its shares into the healthy share, so that ``Data``
    reads the point (:func:`_without`), and every input is set on a model read for the
    case.
    """
    edits = [edit] if edit is not None else []
    cohorts = None
    if short is not None:
        moved, cohorts = _without(*short)
        edits.append(moved)
    mort = None
    if ages is not None:
        low, high = ages
        mort = {MORT: lambda m: m[(m["age"] >= low) & (m["age"] <= high)]}
    model = _read_edited(tmp_path, _then(*edits), mort, cohorts=cohorts)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        _refused_exactly(_point(model, point).result_cf, f"point_id {point}: {message}")
    finally:
        _release_all(model)
        model.close()


def _worst(rate):
    """The largest month's rate a loading gives, and where: ``(worst, (sex, age))``, over
    ``rate``'s ``{(sex, age): rate}``, the first such where two are equal, as the frame
    scans them."""
    worst, at = 0.0, None
    for key, value in rate.items():
        if value > worst:
            worst, at = value, key
    return worst, at


def _edge(holds, start):
    """The largest float at which ``holds`` is true, found a float at a time from
    ``start``: the bound's own arithmetic, in its own order, decides it."""
    f = start
    while not holds(f):
        f = math.nextafter(f, 0.0)
    while holds(math.nextafter(f, math.inf)):
        f = math.nextafter(f, math.inf)
    return f


def _largest_lapse(table):
    """The largest annual rate the lapse table ``table``, as the file holds it, gives a
    month of any point: its post-payment rate, and its log-linear curve at either end,
    ``first (completion / first)`` to the power 0 and to 1, each formed as
    ``Projection.lapse_rate`` forms it, read here from the file rather than from ``Data``,
    so that a branch ``Data.lapse_rate_max`` dropped would show."""
    rate = {k: float(v) for k, v in zip(table["segment"], table["lapse_rate"])}
    first, completion = rate["first_year"], rate["at_completion"]
    return max(rate["post_payment"], first * (completion / first) ** 0.0,
               first * (completion / first) ** 1.0)


# The lapse tables the diagnosed lapse loading's edge is found on, as (case, the segment
# written, its rate): the shipped one, its first year's rate the largest; one whose
# post-payment rate is; and one whose rate at 납입완료 is, the curve rising to it.  Each
# branch of the bound is met by an input (JPLIB-SEC-PLAN.md §4, *Decided at the review of
# M17*; §6.5, *Review and rework*, finding 5).
LAPSE_TABLES = [
    ("the first year's rate the largest", None, None),
    ("the post-payment rate the largest", "post_payment", 0.3),
    ("the rate at 납입완료 the largest", "at_completion", 0.3),
]


# Each loading's refused value written as an int, past its edge, which the message prints as
# the float a compiled model holds (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*;
# M12's review, finding 5): the incidence loading at 400, past the invasive path's edge,
# 374.11148522259634; at 188, the first int past the 유사암 path's edge, 187.05574261129817,
# on the share table of 2.0 at 80, where the invasive path at 188 takes a month to 0.5025;
# and the diagnosed lapse loading at 1,000,000.  The edge test holds each, and the compiled
# refusal test runs each compiled.
INVASIVE_INT, SIMILAR_INT, LAPSE_INT = 400, 188, 1_000_000


def _at_age(data, name, age):
    """The column of ``Data``'s array ``name`` that a reader takes at ``age``: the age held to
    its own table's first and last, less the first, as ``Projection.inc_rate``,
    ``Projection.tier_share`` and ``proj_len()``'s bound read it."""
    first, last = ((data.inc_age_first(), data.inc_age_last()) if name == "inc_rate_by_age"
                   else (data.share_age_first(), data.share_age_last()))
    return min(max(age, first), last) - first


def _by_age(model):
    """The incidence rate and the 유사암 share ``model`` reads at each sex and age of its
    two grids, a frame by (sex, age), from ``Data``'s arrays: ``inc_rate_by_age`` and
    ``tier_share_by_age``'s ``SIMILAR_SHARE`` row, each by sex code, ``M`` 0 and ``F`` 1,
    and each array at its own table's clamp (:func:`_at_age`), at every age from the first
    of either table to the last, as ``proj_len()``'s bound reads them (``Data``'s
    ``incidence_by_age`` rows at stage ``"E"``)."""
    data = model.Data
    first = min(data.inc_age_first(), data.share_age_first())
    last = max(data.inc_age_last(), data.share_age_last())
    rate = data.inc_rate_by_age()
    share = data.tier_share_by_age()[_code(model.Projection, "SIMILAR_SHARE")]
    keys = [(sex, age) for sex in ("M", "F") for age in range(first, last + 1)]
    return pd.DataFrame(
        {"inc_rate": [float(rate[("M", "F").index(s), _at_age(data, "inc_rate_by_age", a)])
                      for s, a in keys],
         "similar_share": [float(share[("M", "F").index(s),
                                       _at_age(data, "tier_share_by_age", a)])
                           for s, a in keys]},
        index=pd.MultiIndex.from_tuples(keys, names=["sex", "age"]))


def _past_the_grid(table):
    """The shipped tier share table with a row at age 100 for each sex, past the ages of
    an incidence table cut at 80: the male 유사암 ratio rising from 0.05 at 80 to 3.0
    there, the female one at its value at 80."""
    rows = table[table["age"] == 80].assign(age=100)
    rows = rows.assign(similar_share=rows["similar_share"].where(rows["sex"] != "M", 3.0))
    return pd.concat([table, rows], ignore_index=True)


def test_each_loading_is_bounded_at_its_edge_found_float_by_float(tmp_path):
    """Each loading the frame bounds is accepted at its edge and refused one float past
    it, the edge found float by float in the bound's own arithmetic (§6.5, *Decided* 4;
    KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 3; §6.5, *Review and rework*,
    finding 5).

    The incidence loading may not take a month's invasive incidence, ``(r f) / 12``, past
    1 at any sex and age of the contract, 15 to 100, nor a month's 유사암 incidence, ``(r f)
    z / 12``: a month's incidence past 1 is refused, past which the never-diagnosed lives,
    or the 유사암 ledger, would go below 0 by the month's own exit.  The diagnosed lapse
    loading may not take the lapse table's largest monthly rate past 1 on a point whose
    waiver does not fire on diagnosis.  At the shipped tables the invasive path binds
    first, so the 유사암 path is held on a share table whose male share at 80, which every
    older age reads, is 2.0; and on one whose ages run past the incidence grid's, the grid
    cut at 80 and the male share rising to 3.0 at 100 (:func:`_past_the_grid`), where the
    edge is found at age 100, past the grid, and the arrays ``Data`` gives the bound, each
    read at its own table's clamp (:func:`_by_age`), give every age from the first of the
    two tables to the last of either.  The lapse loading is held on three lapse tables,
    each branch of the largest rate the largest on one (:data:`LAPSE_TABLES`), the largest
    read from the file here (:func:`_largest_lapse`).  At each edge the anchor, or the
    no-waiver point, has its
    frame; one float past, ``proj_len()`` refuses it, the message whole, naming the
    largest rate and where; and so it refuses each loading past its edge written as an
    int, the message printing it as the float a compiled model holds: the incidence
    loading at 400 on the invasive path and at 188 on the 유사암 path's share table of 2.0,
    and the diagnosed lapse loading at 1,000,000 on the shipped lapse table
    (:data:`INVASIVE_INT`).
    """
    model = mx.read_model(model_path(SEC), name=_name("loading"))
    try:
        rows = _by_age(model)
        inside = [(key, r, z) for key, r, z in zip(rows.index, rows["inc_rate"].tolist(),
                                                    rows["similar_share"].tolist())
                  if 15 <= key[1] <= 100]

        def invasive(f):
            return {key: r * f / 12.0 for key, r, _ in inside}

        f = _edge(lambda f: _worst(invasive(f))[0] <= 1.0,
                  12.0 / max(r for _, r, _ in inside))
        model.Projection.inc_be_factor = f
        assert _point(model, 1).proj_len() == 721
        past = math.nextafter(f, math.inf)
        model.Projection.inc_be_factor = past
        worst, (s, a) = _worst(invasive(past))
        _refused_exactly(_point(model, 1).result_cf,
                         f"point_id 1: inc_be_factor, {past}, takes a month's invasive "
                         f"incidence to {worst!r} at sex {s}, age {a}, past 1, where the "
                         f"never-diagnosed lives would go below 0")
        model.Projection.inc_be_factor = INVASIVE_INT
        worst, (s, a) = _worst(invasive(INVASIVE_INT))
        _refused_exactly(_point(model, 1).result_cf,
                         f"point_id 1: inc_be_factor, {float(INVASIVE_INT)}, takes a month's "
                         f"invasive incidence to {worst!r} at sex {s}, age {a}, past 1, where "
                         f"the never-diagnosed lives would go below 0")
    finally:
        _release_all(model)
        model.close()
    nowaiver = _label(_committed(), "twin", 9, 0)
    shipped = pd.read_csv(model_path(SEC).parent / LAPSE)
    for number, (case, segment, rate) in enumerate(LAPSE_TABLES):
        edit = (_written("lapse_rate", rate, _key_is("segment", segment)) if segment
                else (lambda t: t))
        lapse = _largest_lapse(edit(shipped))
        assert segment is None or lapse > 0.046, case
        model = _read_edited(tmp_path / f"lapse{number}", lambda t: t, edits={LAPSE: edit})
        try:
            def monthly(f):
                return (1.0 - (1.0 - lapse) ** (1.0 / 12.0)) * f

            f = _edge(lambda f: monthly(f) <= 1.0,
                      1.0 / (1.0 - (1.0 - lapse) ** (1.0 / 12.0)))
            model.Projection.lapse_canc_factor = f
            assert _point(model, nowaiver).proj_len() == 601, case
            past = math.nextafter(f, math.inf)
            model.Projection.lapse_canc_factor = past
            _refused_exactly(
                _point(model, nowaiver).result_cf,
                f"point_id {nowaiver}: lapse_canc_factor, {past}, takes the lapse table's "
                f"largest monthly rate to {monthly(past)!r}, past 1, where the diagnosed "
                f"lives would go below 0")
            if segment is None:
                model.Projection.lapse_canc_factor = LAPSE_INT
                _refused_exactly(
                    _point(model, nowaiver).result_cf,
                    f"point_id {nowaiver}: lapse_canc_factor, {float(LAPSE_INT)}, takes the "
                    f"lapse table's largest monthly rate to {monthly(LAPSE_INT)!r}, past 1, "
                    f"where the diagnosed lives would go below 0")
            assert _point(model, 1).proj_len() == 721, case
        finally:
            _release_all(model)
            model.close()
    shares = [
        ("a share of 2.0 at 80", {SHARE: _written("similar_share", 2.0, _sex_age("M", 80))},
         None),
        ("shares past the grid",
         {INC: _dropped(lambda t: t["age"] > 80), SHARE: _past_the_grid}, ("M", 100)),
    ]
    for number, (case, edits, where) in enumerate(shares):
        model = _read_edited(tmp_path / f"share{number}", lambda t: t, edits=edits)
        try:
            rows = _by_age(model)
            for sex in ("M", "F"):
                assert list(rows.loc[sex].index) == list(range(0, 101)), (case, sex)
            inside = [(key, r, z) for key, r, z in zip(rows.index,
                                                        rows["inc_rate"].tolist(),
                                                        rows["similar_share"].tolist())
                      if 15 <= key[1] <= 100]

            def similar(f):
                return {key: r * f * z / 12.0 for key, r, z in inside}

            f = _edge(lambda f: _worst(similar(f))[0] <= 1.0,
                      12.0 / max(r * z for _, r, z in inside))
            assert _worst({key: r * f / 12.0 for key, r, _ in inside})[0] <= 1.0, case
            model.Projection.inc_be_factor = f
            assert _point(model, 1).proj_len() == 721, case
            past = math.nextafter(f, math.inf)
            model.Projection.inc_be_factor = past
            worst, (s, a) = _worst(similar(past))
            assert where is None or (s, a) == where, (case, s, a)
            _refused_exactly(
                _point(model, 1).result_cf,
                f"point_id 1: inc_be_factor, {past}, takes a month's 유사암 incidence to "
                f"{worst!r} at sex {s}, age {a}, past 1, where the 유사암 ledger would go "
                f"below 0")
            if where is None:
                assert math.floor(f) + 1 == SIMILAR_INT, (case, f)
                assert _worst({key: r * SIMILAR_INT / 12.0
                               for key, r, _ in inside})[0] <= 1.0, case
                model.Projection.inc_be_factor = SIMILAR_INT
                worst, (s, a) = _worst(similar(SIMILAR_INT))
                _refused_exactly(
                    _point(model, 1).result_cf,
                    f"point_id 1: inc_be_factor, {float(SIMILAR_INT)}, takes a month's 유사암 "
                    f"incidence to {worst!r} at sex {s}, age {a}, past 1, where the 유사암 "
                    f"ledger would go below 0")
        finally:
            _release_all(model)
            model.close()


def test_hosp_day_cap_days_below_a_later_year_s_stay_is_outside_its_domain(tmp_path):
    """``hosp_day_cap_days`` is held to the care table's longest mean stay in whichever
    select year it falls (§6.5, *Review and rework*, finding 5; JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M17*: each branch of a bound is met by an input).

    The shipped table's longest stay is the first year's, 15 days, which the domains hold
    (:data:`DOMAINS`); on a care table whose longest, 30 days, is in the fourth, a cap of 30
    is accepted, the anchor projecting with ``check_hosp_cap`` True, and one of 29, a day
    below, is refused, whole, where ``Cancer_KR_S``'s check would fail.
    """
    later = _written("hosp_days_adm", 30.0, _key_is("dur_year", 4))
    model = _read_edited(tmp_path, lambda t: t, edits={CARE: later})
    try:
        assert model.Data.care_longest_stay() == 30.0
        model.Projection.hosp_day_cap_days = 30.0
        p = _point(model, 1)
        assert p.proj_len() == 721 and p.check_hosp_cap() is True
        del p
        _release_all(model)
        model.Projection.hosp_day_cap_days = 29.0
        _refused_exactly(_point(model, 1).result_cf,
                         "point_id 1: hosp_day_cap_days, 29.0, is below care_table.csv's "
                         "longest mean stay, 30.0 days, where check_hosp_cap would fail")
    finally:
        _release_all(model)
        model.close()


# The References refused by name on every point, first in the frame, at each value read as
# another, a check vacuous at, or a refusal unformable at (JPLIB-SEC-PLAN.md §4, *Decided at
# the reviews of M10, M4 and Term's pool*, *of M5* and *of M7*; KRLIB-SEC-PLAN.md §4,
# *Settled by Term's E step*), as (case, the Reference, the value, the message after the
# point's label).  A contract bound, which only refusals read, not finite, at NaN bounding
# nothing and at an infinity bounding nothing or its refusal's int() raising OverflowError;
# the tolerance not finite, at infinity passing every check and at NaN or minus infinity
# failing each; mortality's factor at an infinity, which the cap would read as certain
# death, its NaN held as the cap's and the NaN tests' route; and every other Reference the
# projection reads but the expenses, the two commission rates and the inflation, not finite,
# on every point, its range refused on the points that read it (DOMAINS): a NaN diagnosed
# lapse loading or repricing on the points that never read it among them.  Data's horizon
# and tolerance not finite are Data's, in their own tests.
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
_WHOLE_YEARS = ("issue_age_min", "issue_age_max", "expiry_age_max")
_NONFINITE_MESSAGES = {
    **{ref: f"{ref} must be a whole number of years, not {{}}" for ref in _WHOLE_YEARS},
    "roll_fwd_tol": "roll_fwd_tol must be a finite number, not {}",
    "inc_be_factor": "inc_be_factor must be a finite number, 0 or more, not {}",
    "void_adjust": "void_adjust must be 0 or 1, not {}",
    "lapse_canc_factor": "lapse_canc_factor must be a finite number, not {}",
    "renew_reprice_rate": "renew_reprice_rate must be a finite number, not {}",
    "renewal_months": "renewal_months must be a finite number, not {}",
    "sa_ref": "sa_ref must be a finite number above 0, not {}",
    **{ref: f"{ref} must be a finite number, 0 or more, not {{}}"
       for ref in ("hosp_daily_base", "surg_open_base", "surg_closed_base", "treat_base",
                   "prem_load_acq", "prem_load_maint", "surr_chg_coef",
                   "surr_chg_cap_months", "notional_sa_ratio")},
    "hosp_day_cap_days": "hosp_day_cap_days must be a whole number of days, not {}",
    "prem_int_rate": "prem_int_rate must be a finite number above -1, not {}",
    "surr_chg_period_y": "surr_chg_period_y must be a whole number of years, 1 or more, "
                         "not {}",
    "cv_floor_ratio": "cv_floor_ratio must be 0, the 미지급형's nil value during the "
                      "납입기간, where check_cv_floor would fail, not {}",
    "cv_post_pay_ratio": "cv_post_pay_ratio must be a number from 0 to 1, where "
                         "check_cv_floor would fail outside it, not {}",
    "comm_renewal_start": "comm_renewal_start must be a whole number of months, 0 or "
                          "more, not {}",
}
NONFINITE_DOMAINS = [
    *[(f"{ref} at {name}", ref, value, message.format(float(value)))
      for ref, message in _NONFINITE_MESSAGES.items() for name, value in _VALUES],
    *[(f"mort_be_factor at {name}", "mort_be_factor", value,
       f"mort_be_factor must be NaN or a finite number, 0 or more, not {float(value)}")
      for name, value in _VALUES[1:]],
    *[(f"{ref} at {half}", ref, half,
       f"{ref} must be a whole number of years, not {half}")
      for ref, half in zip(_WHOLE_YEARS, (15.5, 64.5, 99.5))],
]

# The default run asks each Reference of NONFINITE_DOMAINS at two values, and the full grid
# at every one (KR6): each bound at a value at which it would bound nothing; the tolerance
# at infinity, the value at which it would be vacuous, and at NaN, at which a check that
# read a residual before proj_len() would answer False rather than refuse; mortality's
# factor at infinity; and
# the rest at NaN, which only the points reading them would otherwise refuse, and at
# infinity, which a range's bound alone, ``x >= 0`` or ``x > -1``, admits, so that a
# refusal that dropped its finiteness, refusing NaN by the bound, fails by default.
NONFINITE_CORE = frozenset({
    "issue_age_min at NaN", "issue_age_max at infinity",
    "expiry_age_max at minus infinity", "roll_fwd_tol at infinity", "roll_fwd_tol at NaN",
    "mort_be_factor at infinity",
    *[f"{ref} at {name}" for ref in _NONFINITE_MESSAGES
      if ref not in (*_WHOLE_YEARS, "roll_fwd_tol") for name in ("NaN", "infinity")],
    "issue_age_min at 15.5"})

# The checks, each reading proj_len() first.
CHECK_CELLS = ("check_pols_roll_fwd", "check_cancer_roll_fwd", "check_canc_dur_ledger",
               "check_similar_ledger", "check_treat_ledger", "check_tier_shares",
               "check_waiting_period", "check_cv_floor", "check_net_cf", "check_hosp_cap")


def _extract():
    """The committed table relabelled as an extract is, :data:`EXTRACT_LABELS`, and its
    cohorts with it: ``(table, cohorts)``."""
    table, relabel = _relabel(_committed())
    cohorts = _committed_cohorts()
    return table, cohorts.assign(point_id=cohorts["point_id"].map(relabel))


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
    whose waiver fires on diagnosis the diagnosed lapse loading, the 비갱신형 points the
    repricing.  Under the tolerance each of the ten checks of every point is refused with
    the same message, each reading ``proj_len()`` first, so that no check answers on a
    point whose reports are refused.  By default each Reference at NaN and at infinity, or
    a bound at one value (:data:`NONFINITE_CORE`), and every value with the full grid.
    """
    table, cohorts = _extract()
    model = mx.read_model(_sec_inputs(tmp_path, table, cohorts=cohorts),
                          name=_name("nonfinite"))
    try:
        setattr(model.Projection, ref, value)
        for position, label in enumerate(table.index):
            assert label != position + 1, label
            p = _point(model, label)
            _refused_exactly(p.result_cf, f"point_id {label}: {message}")
            for check in (CHECK_CELLS if ref == "roll_fwd_tol" else ()):
                _refused_exactly(p.cells[check], f"point_id {label}: {message}")
            del p
    finally:
        _release_all(model)
        model.close()


# The values of the References every point reads that no point refuses, as (case, the
# Reference, the value, the committed points whose numbers it leaves as they are): NaN and
# the infinities of the four expenses, the two commission rates and the inflation
# (JPLIB-SEC-PLAN.md §4).  Each fails check_net_cf on every committed point it reaches: a
# NaN or an infinity times a count, a premium or a factor, or an infinity less itself, is
# NaN in the statement's residual, and the expenses and commissions are read on every
# point, a point in force reading the acquisition expense and the initial commission
# times a new business of 0.  The inflation alone leaves the one-row frames as they are,
# the 100세 계약해당일 alone, whose factor is its power 0, 1, and whose maintenance expense
# is nil there.  No cap, floor or switch reads any of them as another value.  The default
# run asks each Reference at NaN on the oldest point at its 10년납 end and the one-row
# frames, and the full grid every value on the core's points and the one-row frames (KR6).
_HELD = ("expense_acq", "expense_maint", "expense_claim_diag", "expense_claim_hosp",
         "comm_init_rate", "comm_renewal_rate", "inflation_rate")
ONE_ROW = tuple(_label(_committed(), "derived", p, d)
                for p, d in ((1, 720), (5, 1020), (7, 540)))
HELD_NONFINITE = [
    (f"{ref} at {name}", ref, value, ONE_ROW if ref == "inflation_rate" else ())
    for ref in _HELD for name, value in _VALUES]


@pytest.mark.parametrize(
    "case, ref, value, unchanged",
    [pytest.param(*c, id=c[0]) for c in HELD_NONFINITE if c[0].endswith(" NaN")]
    + [pytest.param(*c, id=f"{c[0]}, full", marks=FULL_ONLY) for c in HELD_NONFINITE])
def test_a_value_no_point_refuses_fails_a_check_or_changes_no_number(
        sec_model, case, ref, value, unchanged, request):
    """Each value of a Reference that no point refuses fails a check, or changes no number,
    on every committed point (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
    Term's pool*).

    A Reference is held alike on every point: where any point refuses a value every point
    refuses it (:data:`NONFINITE_DOMAINS`), and a value no point refuses must show where it
    reaches a number.  On a model read for the case, the value is set; on each point
    ``check_net_cf`` is the bool False, or else every check is True and ``result_cf`` and
    ``result_pols`` are the shipped model's, bit for bit, on the points the case names and
    no other.  So a value read silently as a number on a point, a check made vacuous, or a
    refusal of it on some points alone fails here.  By default each Reference at NaN on the
    oldest point at its 10년납 end and the one-row frames, and on the full grid every value
    on :data:`CORE_POINTS` and the one-row frames, each case a sweep of five points, where
    every committed point would cost the full grid an hour; each point is released once
    read.
    """
    full = request.node.callspec.id.endswith(", full")
    points = sorted({*CORE_POINTS, *ONE_ROW} if full else {KEYED_POINTS[0], *ONE_ROW})
    model = mx.read_model(model_path(SEC), name=_name("held"))
    try:
        setattr(model.Projection, ref, value)
        left = []
        for label in points:
            p = _point(model, label)
            if p.check_net_cf() is False:
                pass
            else:
                assert all(p.cells[c]() is True for c in CHECK_CELLS), (case, label)
                q = _point(sec_model, label)
                for report in ("result_cf", "result_pols"):
                    assert frame_mismatches(q.cells[report](), p.cells[report](), rtol=0,
                                            atol=0) == [], (case, label, report)
                del q
                _release(sec_model, _key(sec_model, label))
                left.append(label)
            del p
            _release(model, _key(model, label))
        assert left == [label for label in points if label in unchanged], (case, left)
    finally:
        _release_all(model)
        model.close()


def _interface_edges():
    """The edges test's edit of the committed table, and its rows by what each is:
    ``(edit, {name: label, "edited": the labels edited one by one})``
    (:func:`test_the_edges_of_the_in_force_interface_are_accepted`), which the compiled
    section compares too."""
    committed = _committed()
    zero = _label(committed, "derived", 1, 720)
    at_240 = _label(committed, "derived", 1, 240)
    future = _label(committed, "future", 9, -13)
    first = _label(committed, "derived", 1, 2)
    late = _label(committed, "derived", 1, 447)
    renewing = _k14_label(committed, 3, 245)
    healthy = float(committed.at[at_240, "pols_healthy_init"])
    edges = {
        at_240: _then(_set("pols_healthy_init", [at_240], healthy + 5e-11),
                      _set("similar_avail_init", [at_240], 0.0)),
        late: _set("similar_avail_init", [late], 1.0),
        renewing: _then(_set("premium_factor_init", [renewing], 1e-300),
                        _set("av_pp_init", [renewing], 0.0)),
        1: _set("similar_ratio", [1], 0.0),
        2: _set("similar_ratio", [2], 1.0),
        7: _set("premium", [7], math.nextafter(0.0, 1.0)),
        8: _set("sum_assured", [8], math.nextafter(0.0, 1.0)),
    }

    def edit(table):
        for each in edges.values():
            table = each(table)
        table = _set("policy_count", [zero], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        table = _set("pols_healthy_init", [first], STATES_EDGE)(table)
        return _set("duration_mth", [first], 1.0)(table)

    return edit, {"zero": zero, "at_240": at_240, "future": future, "first": first,
                  "late": late, "renewing": renewing, "edited": tuple(edges)}


def test_the_edges_of_the_in_force_interface_are_accepted(tmp_path):
    """A zero count, whole numbers in any type, the horizon and each range's edge are read.

    A count of 0 is a point that projects zeros, here the anchor's one-row frame at its
    100세 계약해당일; ``240.0`` is a whole number of months, read back as the int the policy
    clock counts in; a policy issued 120 months after the valuation date, the shipped
    ``future_horizon_mth``, is the last one the table admits.  A row valued in its first
    month, 1, inside the 면책기간, holds no cohort, ``min(60, 1 - W)`` below 1.  Each
    range's edge is read too, as one float past it is refused (:data:`MALFORMED`,
    :data:`COHORTS_MALFORMED`; JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*): states
    off 1 by half their tolerance, and on that row, whose states are its healthy share
    alone, by the most the tolerance admits (:func:`_states_edge`); a 유사암 benefit all
    used, ``similar_avail_init`` 0, and one unused on a
    point in force, 1; an account of 0 on a point in force paying premiums, and a 갱신형
    repricing of 1e-300, a premium of its own still a normal float, on the 갱신형 row
    past its second 갱신; 유사암 ratios of 0
    and 1; and a premium and a sum assured each one float above 0, the bound ``Data``
    refuses at 0.  Each such point projects, every number finite and every check True.  The
    contract's bounds at their edges, issue ages of 15 and 65 and the 100세 계약해당일, are
    the committed twins 5 and 6, which the committed pass projects.
    """
    edit, edges = _interface_edges()
    zero, at_240, future, first, late, renewing = (
        edges[name] for name in ("zero", "at_240", "future", "first", "late", "renewing"))
    model = _read_edited(tmp_path, edit)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, zero).result_cf()
        assert len(df) == 1 and (df == 0.0).all().all()
        p = _point(model, at_240)
        assert p.duration_mth(0) == 240 and type(p.duration_mth(0)) is int
        assert p.similar_avail(0) == 0.0 and p.diag_similar(0) == 0.0
        q = _point(model, future)
        assert (q.t_entry(), q.proj_len(), q.pols_new_biz(120)) == (120, 721, 1.0)
        one = _point(model, first)
        assert (one.duration_mth_init(), one.proj_len()) == (1, 720)
        assert _cohorts_held(model, first) == 0
        assert one.pols_healthy_init() == STATES_EDGE and 1.0 - STATES_EDGE <= 1e-10
        assert _point(model, late).similar_avail(0) == 1.0
        r = _point(model, renewing)
        assert r.premium_factor(0) == 1e-300 and r.av_pp(0) == 0.0
        for label in (*edges["edited"], zero, future, first):
            x = _point(model, label)
            assert np.isfinite(x.result_cf().to_numpy(dtype=float)).all(), label
            failed = [c for c in CHECK_CELLS if x.cells[c]() is not True]
            assert not failed, (label, failed)
            del x
            _release(model, _key(model, label))
        del p, q, one, r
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
# the anchor, which reads every table.  The lines are the shipped files': mort_table.csv
# holds M at ages 15 to 100 on lines 2 to 87, then F on lines 88 to 173, so age a of M is
# on line a - 13 and of F on line a + 73; incidence_table.csv M at ages 0 to 100 by tens on
# lines 2 to 12 and F on 13 to 23; tier_share_table.csv M at 20, 40, 60 and 80 on lines 2
# to 5 and F on 6 to 9; tier_table.csv high, general, minor and similar on lines 2 to 5;
# survival_table.csv M general years 1 to 6 on lines 2 to 7, F general 8 to 13, M minor 14
# to 19 and F minor 20 to 25; care_table.csv years 1 to 6 on lines 2 to 7; and
# lapse_table.csv first_year, at_completion and post_payment on lines 2 to 4.


def _written(column, value, where):
    """An edit of a table that writes ``value`` into ``column`` on the rows ``where``
    picks."""
    def edit(table):
        cells = table[column].astype(object)
        return table.assign(**{column: cells.where(~where(table), value)})
    return edit


def _key_is(column, value):
    """The rows whose ``column`` is ``value``."""
    return lambda t: t[column] == value


def _sex_age(sex, age):
    """The row of ``sex`` at ``age``."""
    return lambda t: (t["sex"] == sex) & (t["age"] == age)


def _dropped(where):
    """An edit that drops the rows ``where`` picks."""
    return lambda t: t[~where(t)].reset_index(drop=True)


def _appended(where, **columns):
    """An edit that appends a copy of the rows ``where`` picks, ``columns`` written on it."""
    return lambda t: pd.concat([t, t[where(t)].assign(**columns)], ignore_index=True)


# An age far past a grid's others, which the grid's array would hold every age up to (M12's
# review, finding 2): a row for M at 10**9, the last row's rates, appended to each grid.
FAR_AGE = 10 ** 9
GRID_GAPS = "the ages of each sex must lie at most 20 years apart, one row to the next"


NAN = float("nan")
MORT_AGES = (f"{MORT}: the ages of each sex must run from 15 to 100, the table's first and "
             f"last, one row an age, none below 0; ")

UNREADABLE = [
    ("a mortality age not whole", MORT, _written("age", 40.5, _sex_age("M", 40)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [27]"),
    ("a mortality age of 2**53", MORT, _written("age", 2.0 ** 53, _sex_age("M", 40)),
     "mort_age_first", f"{MORT}: age must be below 2**53 in size; it is not on line [27]"),
    ("a mortality sex code", MORT, _written("sex", "X", _sex_age("F", 40)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [113]"),
    ("a mortality age twice", MORT, _written("age", 40, _sex_age("M", 41)),
     "mort_age_first",
     MORT_AGES + "sex M, age 40 repeats on lines [27, 28]; no line holds sex M, age 41"),
    # A rate the table lacks raises an unnamed KeyError in Cancer_KR_S where a frame reads
    # it, and nowhere else.
    ("a mortality age missing", MORT, _dropped(_sex_age("F", 50)), "mort_age_first",
     MORT_AGES + "no line holds sex F, age 50"),
    ("a negative mortality age", MORT, _written("age", -1, _sex_age("M", 15)),
     "mort_age_first",
     MORT_AGES + "age -1, below 0, is on lines [2]; no line holds sex M, age 15"),
    # A rate past 1 gives Cancer_KR_S a complex monthly rate.
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", math.nextafter(1.0, 2.0), _sex_age("M", 40)),
     "mort_age_first",
     f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line [27]"),
    ("a mortality rate one float below 0", MORT,
     _written("mort_rate", math.nextafter(0.0, -1.0), _sex_age("F", 99)),
     "mort_age_first",
     f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line [172]"),
    ("a blank mortality rate", MORT, _written("mort_rate", NAN, _sex_age("M", 60)),
     "mort_age_first",
     f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line [47]"),
    ("an incidence sex code", INC, _written("sex", "X", _sex_age("M", 40)),
     "incidence_grid", f"{INC}: sex must be M or F; it is not on line [6]"),
    ("an incidence sex missing", INC, _dropped(_key_is("sex", "F")), "incidence_grid",
     f"{INC}: each sex must hold an age; no line holds sex F"),
    ("an incidence age not whole", INC, _written("age", 40.5, _sex_age("M", 40)),
     "incidence_grid", f"{INC}: age must be a whole number; it is not on line [6]"),
    ("a negative incidence age", INC, _written("age", -10, _sex_age("F", 0)),
     "incidence_grid",
     f"{INC}: age must be 0 or more, below 2**53 in size; it is not on line [13]"),
    ("an incidence age twice", INC, _written("age", 40, _sex_age("M", 50)),
     "incidence_grid",
     f"{INC}: each sex and age must have one row; sex M age 40 is on line [6, 7]"),
    # A rate of 0 leaves the interpolation's weights at 0/0 nowhere, but no rate is 0 on
    # the published grid, and the incidence loading's bound reads rates above 0.
    ("an incidence rate of 0", INC, _written("inc_rate", 0.0, _sex_age("M", 40)),
     "incidence_grid",
     f"{INC}: inc_rate must be a finite number above 0; it is not on line [6]"),
    ("an infinite incidence rate", INC, _written("inc_rate", math.inf, _sex_age("F", 90)),
     "incidence_grid",
     f"{INC}: inc_rate must be a finite number above 0; it is not on line [22]"),
    ("a blank incidence rate", INC, _written("inc_rate", NAN, _sex_age("M", 100)),
     "incidence_grid",
     f"{INC}: inc_rate must be a finite number above 0; it is not on line [12]"),
    # A far age stretches the incidence array past any memory, unnamed, in both engines.
    ("an incidence age far past the grid", INC,
     _appended(_sex_age("M", 100), age=FAR_AGE), "incidence_grid",
     f"{INC}: {GRID_GAPS}; sex M age {FAR_AGE} on line 24 lies {FAR_AGE - 100} years past "
     f"age 100 on line 12"),
    ("a share age twice", SHARE, _written("age", 40, _sex_age("M", 60)),
     "tier_share_grid",
     f"{SHARE}: each sex and age must have one row; sex M age 40 is on line [3, 4]"),
    ("a minor share one float past 1", SHARE,
     _written("minor_share", math.nextafter(1.0, 2.0), _sex_age("M", 40)),
     "tier_share_grid",
     f"{SHARE}: minor_share must be a number from 0 to 1; it is not on line [3]"),
    ("a high share one float below 0", SHARE,
     _written("high_share", math.nextafter(0.0, -1.0), _sex_age("F", 60)),
     "tier_share_grid",
     f"{SHARE}: high_share must be a number from 0 to 1; it is not on line [8]"),
    ("an infinite similar share", SHARE,
     _written("similar_share", math.inf, _sex_age("F", 20)), "tier_share_grid",
     f"{SHARE}: similar_share must be a finite number, zero or more; it is not on line "
     f"[6]"),
    ("a share age far past the grid", SHARE, _appended(_sex_age("M", 80), age=FAR_AGE),
     "tier_share_grid",
     f"{SHARE}: {GRID_GAPS}; sex M age {FAR_AGE} on line 10 lies {FAR_AGE - 80} years past "
     f"age 80 on line 5"),
    # A 고액암 share past the 일반암 tier's makes the 고액암 rate pass the 일반암 rate, which
    # check_tier_shares fails in Cancer_KR_S after the whole projection.
    ("a high share past 1 - minor_share", SHARE,
     _written("high_share", math.nextafter(1.0 - 0.18, 2.0), _sex_age("M", 40)),
     "tier_share_grid",
     f"{SHARE}: high_share must be at most 1 - minor_share, the 고액암 tier a subset of the "
     f"일반암 tier; it is not on line [3]"),
    ("a tier misnamed", TIER, _written("tier", "small", _key_is("tier", "minor")),
     "tier_ladder",
     f"{TIER}: the tiers must be high, general, minor and similar, one line each; lines "
     f"[4] name no tier; tier minor is on 0 lines"),
    ("a tier twice", TIER, _written("tier", "general", _key_is("tier", "similar")),
     "tier_ladder",
     f"{TIER}: the tiers must be high, general, minor and similar, one line each; tier "
     f"general is on 2 lines, [3, 5]; tier similar is on 0 lines"),
    ("a benefit ratio one float below 0", TIER,
     _written("benefit_ratio", math.nextafter(0.0, -1.0), _key_is("tier", "minor")),
     "tier_ladder",
     f"{TIER}: benefit_ratio must be a finite number, zero or more; it is not on line [4]"),
    ("a wait not whole", TIER, _written("wait_months", 2.5, _key_is("tier", "general")),
     "tier_ladder",
     f"{TIER}: wait_months must be a whole number, zero or more, below 2**53 in size; it "
     f"is not on line [3]"),
    ("a survival sex code", SURV, _written("sex", "X", lambda t: t.index == 0),
     "excess_hazards", f"{SURV}: sex must be M or F; it is not on line [2]"),
    ("a survival tier code", SURV, _written("tier", "high", lambda t: t.index == 12),
     "excess_hazards", f"{SURV}: tier must be general or minor; it is not on line [14]"),
    ("a survival year of 7", SURV, _written("dur_year", 7, lambda t: t.index == 5),
     "excess_hazards",
     f"{SURV}: dur_year must be a whole number from 1 to 6; it is not on line [7]"),
    ("a survival year twice", SURV, _written("dur_year", 1, lambda t: t.index == 1),
     "excess_hazards",
     f"{SURV}: each sex, tier and dur_year 1 to 6 must be on one line; sex M, tier "
     f"general, dur_year 1 is on 2 lines, [2, 3]; sex M, tier general, dur_year 2 is on 0 "
     f"lines"),
    ("an excess hazard one float below 0", SURV,
     _written("excess_hazard", math.nextafter(0.0, -1.0), lambda t: t.index == 18),
     "excess_hazards",
     f"{SURV}: excess_hazard must be a finite number, zero or more; it is not on line "
     f"[20]"),
    ("a care year missing", CARE, _dropped(_key_is("dur_year", 4)), "care_rows",
     f"{CARE}: dur_year must be 1 to 6, one line each; dur_year 4 is on 0 lines"),
    ("a care year of 7", CARE, _written("dur_year", 7, _key_is("dur_year", 6)),
     "care_rows",
     f"{CARE}: dur_year must be 1 to 6, one line each; lines [7] hold no dur_year 1 to 6; "
     f"dur_year 6 is on 0 lines"),
    ("an admission rate one float below 0", CARE,
     _written("hosp_adm_yr", math.nextafter(0.0, -1.0), _key_is("dur_year", 2)),
     "care_rows",
     f"{CARE}: hosp_adm_yr must be a finite number, zero or more; it is not on line [3]"),
    ("a blank stay", CARE, _written("hosp_days_adm", NAN, _key_is("dur_year", 1)),
     "care_rows",
     f"{CARE}: hosp_days_adm must be a finite number, zero or more; it is not on line "
     f"[2]"),
    # A treatment hazard in the ultimate pays the once-only benefit past its cap, which
    # check_treat_ledger fails in Cancer_KR_S after the whole projection.
    ("an ultimate treatment hazard one float above 0", CARE,
     _written("treat_hazard_yr", math.nextafter(0.0, 1.0), _key_is("dur_year", 6)),
     "care_rows",
     f"{CARE}: the ultimate's treat_hazard_yr, dur_year 6, must be 0, the once-only "
     f"treatment benefit's cap; it is not on line [7]"),
    ("a lapse segment misnamed", LAPSE,
     _written("segment", "post", _key_is("segment", "post_payment")), "lapse_rate_first",
     f"{LAPSE}: the segments must be first_year, at_completion and post_payment, one line "
     f"each; lines [4] name no segment; segment post_payment is on 0 lines"),
    ("a lapse rate one float past 1", LAPSE,
     _written("lapse_rate", math.nextafter(1.0, 2.0), _key_is("segment", "at_completion")),
     "lapse_rate_first",
     f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line [3]"),
    # The log-linear curve divides by the first year's rate: ZeroDivisionError in S.
    ("a first-year lapse rate of 0", LAPSE,
     _written("lapse_rate", 0.0, _key_is("segment", "first_year")), "lapse_rate_first",
     f"{LAPSE}: first_year's lapse_rate must be above 0, the log-linear curve's base, "
     f"which it divides by; it is not on line [2]"),
]


@pytest.mark.parametrize("case, file, edit, cell, message", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file,
                                                                  edit, cell, message):
    """``Data`` refuses an assumption table before a value of it is read (§6.5, T5).

    ``Cancer_KR_S`` reads a blank rate as NaN, which every flow would carry; a rate past
    1 as a complex count; a 고액암 share past the 일반암 tier's, or a treatment hazard in
    the ultimate, with a check failing only after the whole projection; a first-year lapse
    rate of 0 as ``ZeroDivisionError``; and a key that is not whole, missing or repeated,
    as a ``KeyError`` only where a projection reaches it, or as a wrong row.  Here the cell
    the projection asks first refuses each, naming the file, the column and its lines
    (:data:`UNREADABLE`), the message whole, and so does a projection of the anchor, which
    reads every table: the tier table's refusal comes as the model point table is read,
    which holds the ultimates to the 면책기간 the tier table gives.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused_exactly(model.Data.cells[cell], message)
        _refused_exactly(lambda: _point(model, 1).result_cf(), message)
    finally:
        _release_all(model)
        model.close()


# Each grid moved whole to far ages, every age 2**40 past its own (M12's review, finding 2):
# far, and no age apart from the others.
MOVED_WHOLE = 2 ** 40


@pytest.mark.parametrize("file", (INC, SHARE))
def test_a_grid_moved_whole_to_far_ages_is_read_at_its_own_span(tmp_path, file):
    """A grid whose every age is moved by ``2**40`` is read as it stands (M12's review,
    finding 2).

    ``Data`` sizes each grid's array from its own first age to its last, and refuses a far
    age among the others (:data:`UNREADABLE`), which would stretch the array past any
    memory; a table far as a whole stretches nothing.  So, each grid moved by
    :data:`MOVED_WHOLE` alone: its array is the shipped one, element for element, at ages
    ``2**40`` on; and every attained age a frame reads lies below the grid's first, held
    there as :mod:`~.Cancer_KR_S`'s clamp holds it, so that the anchor's twin projects its
    721 months and its incidence and three tier shares are S's on the same table, in the
    months it reads them at a new age.
    """
    def moved(table):
        return table.assign(age=table["age"] + MOVED_WHOLE)

    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits={file: moved}),
                      name=_name("moved_whole_s"))
    sec = _read_edited(tmp_path / "sec", lambda t: t, edits={file: moved})
    shipped = mx.read_model(model_path(SEC), name=_name("moved_whole_shipped"))
    try:
        cell, first = (("inc_rate_by_age", "inc_age_first") if file == INC
                       else ("tier_share_by_age", "share_age_first"))
        assert sec.Data.cells[first]() == shipped.Data.cells[first]() + MOVED_WHOLE
        assert np.array_equal(sec.Data.cells[cell](), shipped.Data.cells[cell]())
        p, sp = _point(sec, 1), _point(s, 1)
        assert p.proj_len() == 721
        found = []
        for t in range(0, 721, 12):
            if p.inc_rate(t) != sp.inc_rate(t):
                found.append(f"inc_rate({t}): {p.inc_rate(t)!r}, S {sp.inc_rate(t)!r}")
            for col in ("minor_share", "high_share", "similar_share"):
                if p.tier_share(_code(p, col.upper()), t) != sp.tier_share(col, t):
                    found.append(f"tier_share({col}, {t})")
        assert not found, found[:10]
        del p, sp
    finally:
        for model in (shipped, sec, s):
            _release_all(model)
            model.close()


# A table's value at either edge of its range, as (case, the file, its edit, the Data cell
# that reads it): each refused one float past the edge (UNREADABLE).  The male rate at 40,
# the anchor's at issue, at 0 and at 1, where every policy in force dies in the year; the
# incidence rate one float above 0; the 고액암 share at 1 - minor_share, every 일반암
# diagnosis a 고액암 one, and the shares at 0; an excess hazard of 0; a benefit ratio of 0;
# a stay of 0 and an admission rate of 0; and the lapse rates at 1 and at 0, where
# post_payment is 0 and first_year 1.  The anchor and its row in force at 240 project on
# each, every number finite and every check closing.
TABLE_EDGES = [
    ("a mortality rate of 0", MORT, _written("mort_rate", 0.0, _sex_age("M", 40)),
     "mort_age_first"),
    ("a mortality rate of 1", MORT, _written("mort_rate", 1.0, _sex_age("M", 40)),
     "mort_age_first"),
    ("an incidence rate one float above 0", INC,
     _written("inc_rate", math.nextafter(0.0, 1.0), _sex_age("M", 40)), "incidence_grid"),
    ("a high share at 1 - minor_share", SHARE,
     _written("high_share", 1.0 - 0.18, _sex_age("M", 40)), "tier_share_grid"),
    ("shares of 0", SHARE, _then(_written("minor_share", 0.0, _sex_age("M", 40)),
                                 _written("similar_share", 0.0, _sex_age("M", 40))),
     "tier_share_grid"),
    ("an excess hazard of 0", SURV, _written("excess_hazard", 0.0, lambda t: t.index == 0),
     "excess_hazards"),
    ("a benefit ratio of 0", TIER, _written("benefit_ratio", 0.0, _key_is("tier", "minor")),
     "tier_ladder"),
    ("a stay of 0", CARE, _then(_written("hosp_days_adm", 0.0, _key_is("dur_year", 2)),
                                _written("hosp_adm_yr", 0.0, _key_is("dur_year", 3))),
     "care_rows"),
    ("lapse rates of 1 and 0", LAPSE,
     _then(_written("lapse_rate", 1.0, _key_is("segment", "first_year")),
           _written("lapse_rate", 0.0, _key_is("segment", "post_payment"))),
     "lapse_rate_first"),
]


@pytest.mark.parametrize("case, file, edit, cell", TABLE_EDGES,
                         ids=[c[0] for c in TABLE_EDGES])
def test_a_table_value_at_the_edge_of_its_range_is_read(tmp_path, case, file, edit, cell):
    """A value at the edge of its range is read, and a point projects on it (§4, *Settled
    by Medical's E step*).

    Each range :data:`UNREADABLE` refuses one float past its edge is held at the edge too:
    the cell that checks the table reads a copy of it holding the edge's value, and the
    anchor and its row in force at 240 project on it, every number finite and every check
    closing.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        model.Data.cells[cell]()
        for label in (1, _label(_committed(), "derived", 1, 240)):
            p = _point(model, label)
            assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all(), label
            failed = [check for check in CHECK_CELLS if p.cells[check]() is not True]
            assert not failed, (label, failed)
            del p
            _release(model, _key(model, label))
    finally:
        _release_all(model)
        model.close()


def test_a_key_written_as_a_float_reads_as_cancer_kr_s_reads_it(sec_model, tmp_path):
    """A table's key written as a float, ``40.0`` for 40, reads as the whole number it is.

    ``Cancer_KR_S`` looks an age up in a float index as it would in an int one, and the
    checks of ``Data`` read a key by its value, so a table an extract writes with float
    keys, every age, policy year of a select bucket and ``dur_year``, reads as the shipped
    one: on the points the default run compares, :data:`KEYED_POINTS`, the oldest point at
    its 10년납 end, whose frame reads the tables from attained age 75, and the no-waiver
    point issued 13 months on, both reports are the shipped model's, bit for bit.
    """
    def floated(column):
        return lambda t: t.assign(**{column: t[column].astype(float)})

    edits = {MORT: floated("age"), INC: floated("age"), SHARE: floated("age"),
             SURV: floated("dur_year"), CARE: floated("dur_year")}
    model = _read_edited(tmp_path, lambda t: t, edits=edits)
    try:
        assert model.Data.mort_table().index.get_level_values("age").dtype == float
        for label in KEYED_POINTS:
            p, q = _point(model, label), _point(sec_model, label)
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(q.cells[report](), p.cells[report](), rtol=0,
                                        atol=0) == [], (label, report)
            del p, q
            _release(model, _key(model, label))
            _release(sec_model, _key(sec_model, label))
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The bounds written value first, and the checks that NaN fails


def _nan_allocation_at_the_first_month(t):
    """``prem_alloc_pp``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    load = prem_load_acq + prem_load_maint                           # noqa: F821
    return (premium_mth_pp() * premium_factor(t) * (1.0 - load)      # noqa: F821
            * prem_payable(t) * in_force(t))                         # noqa: F821


def _nan_charge_at_the_first_month(t):
    """``surr_chg_pp``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    if not is_active(t):                                             # noqa: F821
        return 0.0
    n = surr_chg_months()                                            # noqa: F821
    return surr_chg_cap_pp() * max(1.0 - duration_mth(t) / n, 0.0)  # noqa: F821


def _nan_treatment_in_the_last_month(t):
    """``treat_cum_pp``'s own formula, but NaN in the frame's last month: a recursion, so
    that no other month it holds reads the NaN."""
    if t == proj_len() - 1:                                          # noqa: F821
        return float("nan")
    if t <= 0:
        return 0.0
    k = min(6, (t - 1) // 12 + 1)
    rate = float(data.care_rows().loc[k, "treat_hazard_yr"]) / 12.0  # noqa: F821
    return treat_cum_pp(t - 1) + rate * treat_avail(k)               # noqa: F821


def _nan_high_rate_at_the_first_month(t):
    """``inc_rate_high_mth``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    return inc_rate(t) * high_share(t) / 12.0                        # noqa: F821


def _nan_similar_rate_at_the_first_month(t):
    """``inc_rate_similar_mth``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    return inc_rate(t) * similar_share(t) / 12.0                     # noqa: F821


def _nan_cash_value_at_the_first_month(t):
    """``cv_pp``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    if cv_form() == "pyojun":                                        # noqa: F821
        return cv_std_pp(t)                                          # noqa: F821
    if pay_term() == 0:                                              # noqa: F821
        return 0.0
    if duration_mth(t) < pay_months():                               # noqa: F821
        return cv_floor_ratio * cv_std_pp(t)                         # noqa: F821
    return cv_post_pay_ratio * cv_std_pp(t)                          # noqa: F821


def _nan_standard_value_at_the_first_month(t):
    """``cv_std_pp``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    return max(av_pp(t) - surr_chg_pp(t), 0.0)                       # noqa: F821


def _nan_months():
    """``surr_chg_months``' own value, a number of months, NaN: the surrender charge's
    run-off period, which ``proj_len()`` holds whole and 1 year or more, so that no input
    the frame accepts reaches the run-off's floor with a NaN."""
    return float("nan")


def _nan_cap():
    """``hosp_day_cap``'s own value, the stay cap in days, NaN, which ``proj_len()`` holds
    whole and at or above the longest stay, so that no input the frame accepts reaches the
    stay cap's residual with a NaN."""
    return float("nan")


# Each bound written value first that a NaN can reach, as (case, the point, the cell made
# NaN, its formula, which is the cell's own but NaN at one month, the month, or None where
# the cell takes no month, the References set, the calls whose value must then be NaN, the
# check that must fail).  Each NaN reaches one bound alone, so that the check's False is
# that bound's order (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*): the account's
# floor, max(V, 0.0), by a NaN allocation; the 표준형 value's, max(av - charge, 0.0), by a
# NaN charge; the surrender charge's run-off, max(1 - d / n, 0.0), by a NaN run-off period,
# and the stay cap's residual, max(stay - cap, 0.0), by a NaN cap, neither of which an
# accepted input reaches (*Settled by WholeLife's E step*: the cell set so as to reach it,
# on a model read for the test); the cap on mortality, min(f q, 1.0), by the NaN factor the
# frame holds; the treatment ledger's max(cum - 1, 0.0); the tier shares' max(i_h - i_g,
# 0.0) and min(i_z, 0.0); and the cash value's max(CV - CV_std, 0.0), by a NaN 표준형 value
# on a 전기납 미지급형 point, whose CV is 0 and reads no CV_std, the residual's other
# terms reading none.  The cash value's min(CV, 0.0) takes a NaN only with the max beside
# it, CV - CV_std NaN whatever its other operand: its order is unobservable while the max
# is written value first (§6.5, *Review and rework*: its fault F08 is equivalent), and the
# case that sends CV a NaN holds the pair.  Cancer_KR_S writes the account's floor, the
# run-off's and the stay cap's residual bound first, max(0.0, V), which reads a NaN as 0
# and passes every check; on numbers the two orders agree bit for bit, which T1 and T2
# assert.  A recursion's NaN is put in the frame's last month, which no other month reads.
_STANDARD = _label(_committed(), "derived", 9, 84)
_WHOLE_TERM = _label(_committed(), "derived", 3, 120)
FLOORS = [
    ("the account", KEYED_POINTS[0], "prem_alloc_pp", _nan_allocation_at_the_first_month, 0,
     {}, (("av_pp", 1), ("cv_std_pp", 1), ("cv_pp", 1)), "check_cv_floor"),
    ("the 표준형 value under a NaN charge", KEYED_POINTS[0], "surr_chg_pp",
     _nan_charge_at_the_first_month, 0, {}, (("cv_std_pp", 0), ("cv_pp", 0)),
     "check_cv_floor"),
    ("the run-off", _STANDARD, "surr_chg_months", _nan_months, None, {},
     (("surr_chg_pp", 0), ("cv_std_pp", 0), ("cv_pp", 0)), "check_cv_floor"),
    ("the stay cap", KEYED_POINTS[0], "hosp_day_cap", _nan_cap, None, {},
     (("check_hosp_cap_resid", 0),), "check_hosp_cap"),
    ("the mortality cap", KEYED_POINTS[0], None, None, None, {"mort_be_factor": math.nan},
     (("mort_rate", 0), ("net_cf", 0)), "check_net_cf"),
    ("the treatment ledger", KEYED_POINTS[0], "treat_cum_pp",
     _nan_treatment_in_the_last_month, "last", {}, (), "check_treat_ledger"),
    ("the 고액암 subset", KEYED_POINTS[0], "inc_rate_high_mth",
     _nan_high_rate_at_the_first_month, 0, {}, (("check_tier_shares_resid", 0),),
     "check_tier_shares"),
    ("the 유사암 rate", KEYED_POINTS[0], "inc_rate_similar_mth",
     _nan_similar_rate_at_the_first_month, 0, {}, (("check_tier_shares_resid", 0),),
     "check_tier_shares"),
    ("the cash value", KEYED_POINTS[0], "cv_pp", _nan_cash_value_at_the_first_month, 0, {},
     (("check_cv_floor_resid", 0),), "check_cv_floor"),
    ("the 표준형 bound alone", _WHOLE_TERM, "cv_std_pp",
     _nan_standard_value_at_the_first_month, 0, {}, (("check_cv_floor_resid", 0),),
     "check_cv_floor"),
]


@pytest.mark.parametrize("case, point, cell, formula, at, refs, calls, check", FLOORS,
                         ids=[c[0] for c in FLOORS])
def test_a_nan_that_reaches_a_bound_written_value_first_stays_nan(case, point, cell,
                                                                   formula, at, refs,
                                                                   calls, check):
    """Each ``max`` and ``min`` that a NaN can reach is written value first, so that the
    NaN stays NaN and a check fails, and that alone (JPLIB-SEC-PLAN.md §4, *Settled by
    Medical's E step*; KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 2; §6.5,
    *Review and rework*, finding 6).

    Python's ``max(0.0, nan)`` is 0.0 and ``max(nan, 0.0)`` NaN: a bound written bound
    first reads a NaN as the bound, and every check passes on numbers no input gave.  On
    the point :data:`FLOORS` names, the oldest point at its 10년납 end but where a case
    needs the 표준형 or the 전기납 미지급형 form, the check is True on the shipped model; on
    a model read for the case, the cell takes its own formula but NaN at one month, and
    every other month of the frame is asserted the shipped value, bit for bit and in type,
    so that the check's False is the NaN's alone; or a cell of no month takes NaN; or the
    Reference is set to the NaN the frame holds.  Each call named is then NaN, and the
    check is the bool False.  The cash value's ``max`` is sent its NaN through the 표준형
    value on a point whose cash value reads none, so that the residual's other terms hold
    no NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("floor"))
    try:
        p = _point(model, point)
        assert p.cells[check]() is True
        months = range(p.proj_len())
        shipped = {t: p.cells[cell](t) for t in months} if cell and at is not None else {}
        nan_at = (p.proj_len() - 1) if at == "last" else at
        del p
        _release_all(model)
        if cell:
            model.Projection.cells[cell].formula = formula
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        p = _point(model, point)
        if cell and at is None:
            assert math.isnan(p.cells[cell]()), cell
        for t, want in shipped.items():
            got = p.cells[cell](t)
            if t == nan_at:
                assert math.isnan(got), (cell, t, got)
            else:
                assert got == want and type(got) is type(want), (cell, t, got, want)
        for name, t in calls:
            assert math.isnan(p.cells[name](t)), (name, t)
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


def _nan_in_the_last_month_but_one(t):
    """A residual NaN in the frame's last month but one and 0 in every other."""
    return float("nan") if t == proj_len() - 2 else 0.0          # noqa: F821


def _check_months(p, check):
    """The months ``check`` reads its residual at on ``p``, as its formula ranges them:
    every month of the frame, but ``check_cancer_roll_fwd``'s, every month but the last,
    whose roll-forward leaves the frame, and ``check_similar_ledger``'s, every month a
    policy is in force, as ``Cancer_KR_S``'s read them."""
    if check == "check_cancer_roll_fwd":
        return list(range(p.proj_len() - 1))
    if check == "check_similar_ledger":
        return [t for t in range(p.proj_len()) if p.pols_if(t) > 0.0]
    return list(range(p.proj_len()))


# The checks and their residuals.
CHECKS = [(check, f"{check}_resid") for check in CHECK_CELLS]

# The committed points the NaN-residual test reads by default, a row of each kind: the
# core's four, in force, issued 13 months on among them; the anchor's one-row frame at its
# 100세 계약해당일; and the oldest point's twin, the shortest frame issued now.  The full grid
# reads the rest (§6.5, *Review and rework*, decision 1: a kind-keeping cut of the default
# run, as jplib's Cancer rework ran the test on six rows by default).
NAN_ROWS = (*CORE_POINTS, ONE_ROW[0], _label(_committed(), "twin", 6, 0))


@pytest.mark.parametrize("check, resid", CHECKS, ids=[c[0] for c in CHECKS])
@pytest.mark.parametrize("grid", GRIDS)
def test_a_check_fails_a_residual_that_is_not_a_number(committed, grid, check, resid):
    """Each check returns False where its residual is NaN in one month of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4).

    A check is ``abs(resid) <= tolerance`` over its months (:func:`_check_months`), which
    no NaN passes; but no input the frame accepts gives most residuals a NaN, so each
    residual's formula is replaced, on a model read for the test, by one that is NaN in
    one month and 0 in every other: the first month on the books, then the last month of
    the check's range.  On each committed point whose range holds a month the residual is
    NaN in that month and no other of the range, and the check is the bool False each time,
    where the committed pass found it True with its own formula; the one-row frames hold
    no month of ``check_cancer_roll_fwd``'s range, which is then True.  A check that asked
    whether any residual was past its tolerance, ``not abs(r) > tol``, would pass NaN, and
    a loop that stopped a month short, or started one late, would pass the month it skips.
    By default on :data:`NAN_ROWS`, a row of each kind; the full grid on every other
    committed point.
    """
    last = (_nan_in_the_last_month_but_one if check == "check_cancer_roll_fwd"
            else _nan_in_the_last_month)
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        labels = dict(zip(point_keys(model), model.Data.model_point_table().index))
        for formula in (_nan_on_the_books, last):
            model.Projection.cells[resid].formula = formula
            for key in point_keys(model):
                if not _on_grid(grid, labels[key], NAN_ROWS):
                    continue
                p = projection(model, key)
                months = _check_months(p, check)
                assert committed[labels[key]]["checks"][check] is True, labels[key]
                if not months:
                    assert p.proj_len() == 1 and p.cells[check]() is True, labels[key]
                else:
                    month = p.t_entry() if formula is _nan_on_the_books else months[-1]
                    where = (labels[key], formula.__name__, month)
                    assert month in months, where
                    assert math.isnan(p.cells[resid](month)), where
                    assert sum(math.isnan(p.cells[resid](t)) for t in months) == 1, where
                    assert p.cells[check]() is False, where
                del p
                _release(model, key)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The committed pass
#
# The committed model swept whole would hold 5.2 GiB (the module docstring's *Memory*), so
# one pass sweeps each committed point once, cold, and keeps what the tests over the
# committed points read: its checks, its two reports, where its count fails to roll
# forward, and, on the rows the run compares, where it departs from its S point.  The
# tests assert on the record.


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
    """Where SEC point ``p``'s count fails to roll forward, a line a fault (T4).

    At every ``t`` of the frame the count weighting month ``t``, ``pols_if_at(t,
    "BEF_DECR")``, less the count carried into ``t + 1``, ``pols_if_at(t + 1, "BEF_NB")``,
    is the month's deaths, lapses and maturities, to 1e-12 of the larger of the count and
    1; and the count carried is exactly the end-of-month count, ``pols_if_at(t,
    "AFT_DECR")``.  The count carried into ``t = proj_len()`` is 0.0, the survivors of the
    last month having matured; and ``result_pols()`` sets the same movement out row by row,
    in :data:`RESULT_POLS`'s columns, row 0 opening from ``pols_if_init()``.
    """
    found = []
    bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
    tol = 1e-12 * max(p.policy_count(), 1.0)
    end = p.proj_len()
    for t in range(end):
        out = p.pols_death(t) + p.pols_lapse(t) + p.pols_maturity(t)
        moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
        if not abs(moved - out) <= tol:
            found.append(f"t = {t}: {moved!r} left, the outflows {out!r}")
        if p.pols_if_at(t, aft) != p.pols_if_at(t + 1, bef_nb):
            found.append(f"t = {t}: AFT_DECR is not the count carried")
    if not p.pols_if_at(end, bef_nb) == 0.0 == p.pols_if(end):
        found.append(f"the count carried into t = {end} is not 0.0")
    if not p.pols_if_at(end - 1, aft) == 0.0 < p.pols_maturity(end - 1):
        found.append("the last month's survivors do not mature")
    pols = p.result_pols()
    if list(pols.columns) != RESULT_POLS or list(pols.index) != list(range(end)):
        found.append(f"result_pols is {list(pols.columns)} over {len(pols)} rows")
    else:
        carried = (pols["pols_if"] - pols[OUTFLOWS].sum(axis=1)).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        if not ((pols["pols_if"] - expected).abs() <= tol).all():
            found.append("result_pols does not roll forward")
    return found[:20]


def _compared(table, label):
    """Whether the pass compares committed row ``label`` with its S point: the core's rows
    by default, and every row but the one read under References of its own with the full
    grid."""
    if label in CORE_POINTS:
        return True
    return SEC_FULL and pd.isna(table.at[label, "source_refs"])


@pytest.fixture(scope="module")
def committed(sec_model):
    """Each committed point swept once, cold, and released; what the tests read of it.

    First ``duration_mth(500)`` is asked of the anchor's twin on the model just read, and
    the keys it leaves in ``duration_mth`` kept (D3).  Then every committed point is swept
    (:func:`kr_sec_support.sweep`: ``result_cf``, the other reports and the checks) under a
    recursion limit lowered to :data:`CALL_DEPTH`, whatever that raises kept rather than
    raised (R2); the counts at the timings :func:`_sweep_s` asks are evaluated over the
    frame, its roll-forward is read (:func:`_roll_faults`), and on the rows
    :func:`_compared` names, the point is compared with its S point from its month on
    (:func:`_continues_s`), S's point swept once for all its rows and released after them.
    The four sums written out are compared with their own terms in every month
    (:func:`_sums_faults`), and on each twin whose S point is swept, its twin first in its
    group, with S's own (:func:`_against_s_sums`).  The points are taken grouped by S
    point, each released once read.  Returns a :class:`_Pass`.  The pass reads
    ``sec_model`` at the shipped References, which no test sets: a test that set one on it
    would change what the pass records, C2's frames among them, so every test that moves a
    Reference reads a model of its own.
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
    order = sorted(table.index, key=lambda label: (_s_point(table, label), label))
    held = None
    limit = mx.get_recursion()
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
            entry["frames"] = {name: p.cells[name]() for name in ("result_cf",
                                                                  "result_pols")}
            entry["roll"] = _roll_faults(p)
            entry["sums"] = _sums_faults(p)
            if table.at[label, "row_kind"] == "twin":
                entry["held_sums"] = _held_sums(p)
            entry["vs_s"] = None
            record[label] = entry
            if _compared(table, label):
                s_point = _s_point(table, label)
                if held != s_point:
                    if held is not None:
                        _release(s, _key(s, held))
                    _sweep_s(_point(s, s_point))
                    held = s_point
                s_proj = _point(s, s_point)
                month = int(table.at[label, "source_mth"])
                entry["vs_s"] = _continues_s(s_proj, p, month)
                if month == 0:
                    entry["s_pols"] = s_proj.result_pols()
                twin = record.get(s_point)
                if twin is not None and "held_sums" in twin and "s_sums" not in twin:
                    twin["s_sums"] = _against_s_sums(s_proj, twin["held_sums"])
                del s_proj
            del p
            _release(model, key)
            gc.collect()
    finally:
        _release_all(s)
        s.close()
    return record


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
    """The count leaves month t by its deaths, lapses and maturities, on every committed
    point, and every check closes (T4).

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t`` less the count carried into ``t + 1`` is the month's three outflows, the count
    carried is exactly the end-of-month count, and nothing is carried past the 100세
    계약해당일, where every survivor matures (:func:`_roll_faults`); ``result_pols`` sets
    the movement out row by row.  And each of the ten checks is the bool True.
    """
    for label, entry in committed.items():
        assert entry["roll"] == [], (label, entry["roll"])
        assert entry["checks"] is not None, label
        failed = [c for c in CHECK_CELLS if entry["checks"][c] is not True]
        assert not failed, (label, failed)


def test_result_pols_is_s_report_with_the_new_business_beside_it(committed):
    """``result_pols`` is ``Cancer_KR_S``'s report with ``pols_new_biz`` beside the count.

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
    1e-9 relative with no absolute floor but on the residuals.  The default run compares
    :data:`CORE_POINTS`; the full grid every row but the one read under References of its
    own, which the history tests hold.
    """
    table = _committed()
    rows = [label for label in table.index if _on_grid(grid, label)
            and (grid == "core" or pd.isna(table.at[label, "source_refs"]))]
    for label in rows:
        assert committed[label]["vs_s"] == [], (label, committed[label]["vs_s"])


# What T4 multiplies policy_count by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value: net_cf, premiums less outgo.
CANCELLING = frozenset({"net_cf"})


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(sec_model, tmp_path,
                                                                     grid):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same
    per policy (T4).

    The committed table, and a copy with every count multiplied by :data:`COUNT_FACTOR`,
    are each read at the shipped References.  On every point ``result_cf`` and the counts
    of ``result_pols`` are 2.5 times the committed table's, element by element, to 1e-12
    relative: a scaled count is a computed float, which may come back from the CSV within
    two ulps.  ``result_pols``'s values per policy, :data:`PER_POLICY`, are the committed
    table's exactly.  So is every other cell of :data:`COUNTED`, at every argument the sweep
    of the committed table's point cached, :data:`CANCELLING`'s ``net_cf`` to 1e-12 of its
    largest magnitude on the point: the count at each timing and the claims of each kind
    among them, and the residuals to their floor, a tenth of the scaled point's check
    tolerance (:func:`_floor`).  And every cell
    outside :data:`COUNTED`, every ``*_frac`` share, the account, the surrender value, the
    유사암 ledger, the risk premium, every rate, both clocks and the flags, agrees bit for
    bit at every argument that sweep cached.  The sweep is the reports' and the checks',
    then every cell of a month at every month of the frame
    (``kr_sec_support.full_sweep``), and the buckets and graduations at each bucket, so
    that a count no report reads, the month's diagnoses from each state and the
    graduations among them, is compared too.  So
    a flow that dropped the count, or read it as whole policies, fails, and so does a share
    or a value per policy that read the count.  The default run takes :data:`CORE_POINTS`,
    on which each counted cell but the residuals is nonzero somewhere, and the full grid
    the other committed points.
    """
    table = _committed()
    scaled = mx.read_model(_sec_inputs(tmp_path, table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled"))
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
            for t in range(one.proj_len()):
                for k in range(1, 7):
                    one.pols_waived_dur(t, k)
                    one.pols_minor_dur(t, k)
                    if k < 6:
                        one.waived_grad(t, k)
                        one.minor_grad(t, k)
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
def test_the_checks_close_on_ten_million_policies(tmp_path, grid):
    """The checks scale their tolerances with the policies, and close at 1e7 (T4).

    A residual is rounding on that many lives, so each check whose residual carries a
    count holds it to ``roll_fwd_tol`` times ``max(policy_count(), 1)``, and
    ``check_net_cf`` to ``roll_fwd_tol`` times ``max(sum_assured(), 1)`` times it, where
    ``Cancer_KR_S``'s tolerances are absolute (§6.5, *Decided* 6): at the counts the other
    tests use, one policy or less, the two are one.  So every committed point is projected
    from a copy where each counts ten million policies: every check closes on each, and on
    some point the largest roll-forward residual exceeds its unscaled tolerance, so the
    scaling is what closes it.  The default run takes :data:`CORE_POINTS`, and the full
    grid the other committed points.
    """
    table = _committed()
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e7)),
                          name=_name("ten_million"))
    past = set()
    try:
        for label in table.index:
            if not _on_grid(grid, label):
                continue
            p = _point(model, label)
            assert p.policy_count() == 1e7
            for check in CHECK_CELLS:
                assert p.cells[check]() is True, (label, check)
            frame = range(p.proj_len())
            resid = ("check_pols_roll_fwd_resid", "check_cancer_roll_fwd_resid",
                     "check_canc_dur_ledger_resid")
            if max(abs(p.cells[r](t)) for r in resid for t in frame) > p.roll_fwd_tol:
                past.add(label)
            del p
            _release(model, _key(model, label))
    finally:
        _release_all(model)
        model.close()
    assert past, "no point's roll-forward residual passes its unscaled tolerance"


# ---------------------------------------------------------------------------
# The product's own facts on the committed model


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On each kind of committed row: the anchor's twin, issued at ``t = 0``; the anchor in
    force 240 months; and the no-waiver point issued 13 months on.  ``duration_mth(t)`` is
    ``duration_mth_init() + t``, an int; ``t_entry()`` is 0 on a point in force or issued
    now and ``-duration_mth_init()`` on one issued later; the frame runs from the valuation
    date to the 100세 계약해당일, ``end_mth() - duration_mth_init()`` months; and the
    policy year and the attained 만나이 read the policy clock, the age stepping on the
    policy's own anniversaries, which on the point in force fall on the valuation date's.
    """
    table = sec_model.Data.model_point_table()
    for kind, s_point, month, entry, frame in (("twin", 1, 0, 0, 721),
                                               ("derived", 1, 240, 0, 481),
                                               ("future", 9, -13, 13, 614)):
        label = _label(table, kind, s_point, month)
        p = _point(sec_model, label)
        d0 = p.duration_mth_init()
        assert d0 == month and type(d0) is int
        assert [p.duration_mth(t) for t in (0, 1, 12)] == [d0, d0 + 1, d0 + 12]
        assert (p.t_entry(), p.proj_len()) == (entry, frame)
        assert p.end_mth() == 12 * (p.expiry_age() - p.issue_age()) + 1
        assert p.proj_len() == p.end_mth() - d0
        t = max(entry, 0)
        assert p.policy_year(t) == p.duration_mth(t) // 12 + 1
        assert p.age(t) == p.issue_age() + p.duration_mth(t) // 12
        del p
        _release(sec_model, _key(sec_model, label))


def test_expense_inflation_runs_on_the_valuation_clock(sec_model):
    """The maintenance expense inflates from the valuation date, every point alike (D7).

    ``inflation_factor(t)`` is ``(1 + 0.02)^(t // 12)`` on every point, whatever its
    duration: on the anchor in force 240 months as on its twin, so that a block's
    maintenance charge is in valuation-date won, the rate times that factor times the count
    in force.  ``Cancer_KR_S`` inflates from issue, so its factor at its month 240 + t is
    ``1.02^((240 + t) // 12)``, and the committed rows depart from S there alone, by design
    (:data:`INFLATION_CELLS`).
    """
    table = sec_model.Data.model_point_table()
    twin, late = (_point(sec_model, _label(table, *row))
                  for row in (("twin", 1, 0), ("derived", 1, 240)))
    for t in (0, 11, 12, 13, 120):
        want = 1.02 ** (t // 12)
        assert twin.inflation_factor(t) == want == late.inflation_factor(t), t
        assert late.maint_expenses(t) == (late.expense_maint * want * late.pols_if(t)
                                          * late.in_force(t)), t
    del twin, late
    _release_all(sec_model)


def test_acquisition_and_the_initial_commission_are_paid_on_new_business_alone(sec_model):
    """The acquisition expense and the initial commission are paid on the policies issued
    in the month, ``pols_new_biz(t)``, and never on a point already in force (D4).

    On the anchor's twin both fall at ``t = 0``, the issue month, as S pays them; on the
    no-waiver point issued 13 months on at ``t = 13`` and nowhere before; and on every
    point in force they are 0 in every month, ``pols_new_biz`` being 0 there: its
    commission is the renewal commission alone, which starts at policy month 12 on the
    policy clock, ``comm_renewal_start``, so the anchor in force at 2 months pays none
    until ``t = 10``, and the point issued later pays none until its own policy month 12,
    ``t = 25``.
    """
    table = sec_model.Data.model_point_table()
    twin, early, future = (_point(sec_model, _label(table, *row)) for row in
                           (("twin", 1, 0), ("derived", 1, 2), ("future", 9, -13)))
    acq, init = twin.expense_acq, twin.comm_init_rate
    p0 = twin.premium_mth_pp()
    assert twin.pols_new_biz(0) == 1.0 and twin.expenses(0) == pytest.approx(
        twin.maint_expenses(0) + acq, rel=1e-15)
    assert twin.commissions(0) == init * 12.0 * p0
    assert future.pols_new_biz(13) == 1.0 and future.expenses(12) == 0.0
    assert future.commissions(13) == pytest.approx(
        init * 12.0 * future.premium_mth_pp(), rel=1e-15)
    assert [future.commissions(t) for t in (24, 25)][0] == 0.0
    assert future.commissions(25) == pytest.approx(
        future.comm_renewal_rate * future.premiums(25), rel=1e-15)
    for t in range(0, 14):
        assert early.pols_new_biz(t) == 0.0
        assert early.expenses(t) == early.maint_expenses(t), t
        assert early.commissions(t) == (early.comm_renewal_rate * early.premiums(t)
                                        if t >= 10 else 0.0), t
    del twin, early, future
    _release_all(sec_model)


def test_the_contract_s_months_run_on_the_policy_clock(sec_model):
    """The 면책기간, the 감액기간 and the premium's end read the policy clock (D3).

    The anchor in force 2 months is inside its 90-day 면책기간 until policy month 3, so its
    cover attaches at ``t = 1``; inside its one-year 감액기간 until policy month 12, so its
    general diagnosis benefit is halved until ``t = 10``; and its 20년납 premium stops at
    policy month 240, ``t = 238``.  The oldest point at its 10년납 end, 120, pays no premium
    from ``t = 0``.
    """
    table = sec_model.Data.model_point_table()
    early = _point(sec_model, _label(table, "derived", 1, 2))
    assert [early.cover(t) for t in (0, 1)] == [0.0, 1.0]
    assert [early.reduction_factor(t) for t in (9, 10)] == [0.5, 1.0]
    assert [early.prem_payable(t) for t in (237, 238)] == [1.0, 0.0]
    ended = _point(sec_model, _label(table, "derived", 6, 120))
    assert ended.prem_payable(0) == 0.0 and ended.premiums(0) == 0.0
    del early, ended
    _release_all(sec_model)


def test_the_validity_adjustment_is_made_on_new_business_alone(tmp_path):
    """The validity adjustment voids the policies diagnosed in the 면책기간 at issue, on
    new business alone (§6.5).

    With ``void_adjust`` on, a point issued at ``t = 0`` or later opens its healthy share
    at ``1 - void_prob()``, ``void_prob()`` the chance of a diagnosis inside the 면책기간
    at the issue age's incidence, as ``Cancer_KR_S`` opens it; ``BEF_NB`` is the count less
    the new business left after the voids.  A point in force at the valuation date passed
    its 면책기간 long ago or carries its own state, so ``void_prob()`` is 0 there and its
    opening state is the table's, exactly.  ``Cancer_KR_S``'s twin agrees at ``t = 0``.
    """
    model = mx.read_model(model_path(SEC), name=_name("void"))
    s = mx.read_model(model_path(TWIN), name=_name("void_s"))
    try:
        model.Projection.void_adjust = 1.0
        s.Projection.void_adjust = 1.0
        table = model.Data.model_point_table()
        twin = _point(model, _label(table, "twin", 1, 0))
        future = _point(model, _label(table, "future", 9, -13))
        late = _point(model, _label(table, "derived", 1, 240))
        assert 0.0 < twin.void_prob() < 0.01
        assert twin.pols_healthy_frac(0) == 1.0 - twin.void_prob()
        assert twin.pols_if(0) == pytest.approx(_point(s, 1).pols_if(0), rel=1e-15)
        assert future.pols_healthy_frac(13) == 1.0 - future.void_prob()
        assert future.pols_if_at(13, _code(future, "BEF_NB")) == pytest.approx(
            0.0, abs=1e-15)
        assert late.void_prob() == 0.0
        assert late.pols_healthy_frac(0) == late.pols_healthy_init()
        del twin, future, late
    finally:
        for each in (s, model):
            _release_all(each)
            each.close()


def test_the_mortality_cap_binds_alike_in_both_models(tmp_path):
    """Under a mortality loading of 3.5 the cap at 1 binds late in cover, in both models
    alike, written with the bound second (§6.5, KRLIB-SEC-PLAN.md §4).

    ``min(f q, 1.0)``: at 3.5 the male rate passes 1 at attained age 99, so on the oldest
    point's twin the cap binds in the frame's last thirteen months, every life dying in
    its month there.  Both models cap alike: the twin is ``Cancer_KR_S``'s on both reports,
    bit for bit, and every check closes.
    """
    sec = mx.read_model(model_path(SEC), name=_name("cap"))
    s = mx.read_model(model_path(TWIN), name=_name("cap_s"))
    try:
        sec.Projection.mort_be_factor = 3.5
        s.Projection.mort_be_factor = 3.5
        p, q = _point(sec, _label(sec.Data.model_point_table(), "twin", 6, 0)), _point(s, 6)
        capped = [t for t in range(p.proj_len()) if p.mort_rate(t) == 1.0]
        assert capped == [t for t in range(q.proj_len()) if q.mort_rate(t) == 1.0]
        assert p.age(capped[0]) == 99 and len(capped) == 13
        for report in ("result_cf", "result_pols"):
            assert frame_mismatches(q.cells[report](), p.cells[report](), rtol=0,
                                    atol=0) == [], report
        assert all(p.cells[c]() is True for c in CHECK_CELLS)
        del p, q
    finally:
        for each in (s, sec):
            _release_all(each)
            each.close()


# ---------------------------------------------------------------------------
# K14: the state read, not recomputed
#
# Each opening-state column is history: set at the valuation date by everything the
# policy met before it, at the References then in force.  A model that recomputed a column
# from today's References would pass the splice, since S and the splice recompute alike.
# So rows are read from S under References of their own and projected at the shipped
# References (UKLIB-SEC-PLAN.md K14): the anchor at 64, the ultimate just opened, and at
# 240, under a 30% incidence loading, which moves the healthy share, the cohorts, the
# ultimates and the 유사암 ledger; the anchor at 240 and the no-waiver point at 240 under
# a 4% crediting rate, which moves the account, and the no-waiver point's under a
# diagnosed lapse loading of 3 too, which moves its cohorts; and the committed row of the
# 갱신형 point at 245, read under a 5% repricing, carrying its two renewals' 1.1025.
HISTORY_REFS = {(1, 64): {"inc_be_factor": 1.3},
                (1, 240): {"inc_be_factor": 1.3, "prem_int_rate": 0.04},
                (9, 240): {"prem_int_rate": 0.04, "lapse_canc_factor": 3.0}}


@pytest.fixture(scope="class")
def history(tmp_path_factory):
    """The K14 rows of :data:`HISTORY_REFS`, read from S under their References, and the
    committed model's rows at the same months; the model reading them at the shipped
    References.  Returns ``(model, {(s_point, month): (row, committed row)})``."""
    root = tmp_path_factory.mktemp("history")
    s = mx.read_model(model_path(TWIN), name=_name("history_s"))
    try:
        table, companions = build_sec_table(_spec(derived_refs=HISTORY_REFS), s)
    finally:
        _release_all(s)
        s.close()
    built = table.set_index("point_id") if "point_id" in table.columns else table
    labels = {}
    for (s_point, month) in HISTORY_REFS:
        labels[(s_point, month)] = _k14_label(built, s_point, month)
    folder = _sec_inputs(root, built, cohorts=companions[COHORTS])
    model = mx.read_model(folder, name=_name("history"))
    try:
        yield model, labels
    finally:
        _release_all(model)
        model.close()


class TestHistory:
    def test_each_column_is_read_by_value_and_in_each_of_its_readers(self, history,
                                                                      sec_model):
        """Each opening-state column is read as the row holds it, and each reader reads
        it, at the shipped References (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md §6.5).

        On each row of :data:`HISTORY_REFS`, projected at the shipped References: the
        healthy share at ``t = 0`` is ``pols_healthy_init``, and the healthy count is the
        count times it; each select bucket at ``t = 0`` is its twelve cohorts summed in
        lag order, and the sixth each state's ultimate; the 유사암 tier unused is
        ``similar_avail_init`` and the tier used its complement; the account is
        ``av_pp_init``, and the 표준형 surrender value reads it; and the premium factor is
        ``premium_factor_init``.  Each reader of a column is held at the months it reads
        it (KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 1): the first diagnoses
        from the healthy share, the 유사암 diagnoses from the tier unused, the death claim
        from the account, and each cohort's graduation, in each of the twelve months its
        bucket's cohorts leave it, from the companion's lag.  Each column differs from what
        the same S point carries at the same month under the shipped References, the
        committed row's, so a model that recomputed it would fail.  The 갱신형 row at 245,
        committed, carries 1.1025 into every month to the frame's end, its next 갱신 at
        policy month 360 repricing it at the shipped 0%, and both cells that read it, the
        premium and the allocation to the account, read it in every month of the frame.
        """
        model, labels = history
        shipped = sec_model.Data.model_point_table()
        moved = {(1, 64): ("pols_healthy_init", "pols_waived_ult_init",
                           "similar_avail_init"),
                 (1, 240): ("pols_healthy_init", "pols_minor_ult_init",
                            "similar_avail_init", "av_pp_init"),
                 (9, 240): ("av_pp_init", "pols_waived_ult_init")}
        for (s_point, month), label in labels.items():
            p = _point(model, label)
            base = _point(sec_model, _label(shipped, "derived", s_point, month))
            for column in moved[(s_point, month)]:
                assert p.cells[column]() != base.cells[column](), (label, column)
            assert p.pols_healthy_frac(0) == p.pols_healthy_init()
            assert p.pols_healthy(0) == p.policy_count() * p.pols_healthy_init()
            for k in range(1, 6):
                for cell, column in (("pols_waived_dur_frac", "pols_waived_init"),
                                     ("pols_minor_dur_frac", "pols_minor_init")):
                    total = 0.0
                    for lag in range(12 * k - 11, 12 * k + 1):
                        total += p.cells[column](lag)
                    assert p.cells[cell](0, k) == total, (label, cell, k)
            assert p.pols_waived_dur_frac(0, 6) == p.pols_waived_ult_init()
            assert p.pols_minor_dur_frac(0, 6) == p.pols_minor_ult_init()
            assert p.similar_avail(0) == p.similar_avail_init()
            assert p.similar_used(0) == 1.0 - p.similar_avail_init()
            assert p.av_pp(0) == p.av_pp_init()
            assert p.cv_std_pp(0) == max(p.av_pp_init() - p.surr_chg_pp(0), 0.0)
            assert p.claims(0, _code(p, "DEATH")) == p.av_pp_init() * p.pols_death(0)
            assert p.premium_factor(0) == p.premium_factor_init() == 1.0
            # Each reader of the shares at the months it reads them: the first diagnoses
            # from the healthy share, the 유사암 diagnoses from the tier unused, and each
            # cohort's graduation in the month it leaves its bucket, from the companion.
            assert p.diag_gen_h_frac(0) == (p.pols_healthy_init() * p.inc_rate_gen_mth(0)
                                             * p.cover(0))
            assert p.diag_similar_frac(0) == (
                p.pols_if_frac(0) * p.similar_avail_init() * p.inc_rate_similar_mth(0)
                * p.cover_similar(0) * p.diag_module())
            for k in range(1, 6):
                for grad, cohort, surv in (("waived_grad_frac", "pols_waived_init",
                                            "surv_waived"),
                                           ("minor_grad_frac", "pols_minor_init",
                                            "surv_minor")):
                    for t in range(1, 13):
                        held = p.cells[cohort](12 * k + 1 - t)
                        factor = 1.0
                        for u in range(0, t):
                            factor = factor * p.cells[surv](u, k)
                        want = 0.0 if held == 0.0 else held * factor
                        assert p.cells[grad](t, k) == want, (label, grad, t, k)
            assert all(p.cells[c]() is True for c in CHECK_CELLS), label
            del p, base
            _release(model, _key(model, label))
        renewing = _point(sec_model, _k14_label(shipped, 3, 245))
        factor = renewing.premium_factor_init()
        assert factor == pytest.approx(1.1025, rel=1e-12)
        load = renewing.prem_load_acq + renewing.prem_load_maint
        pay = renewing.premium_mth_pp()
        for t in range(renewing.proj_len()):
            assert renewing.premium_factor(t) == factor, t
            assert renewing.premiums(t) == (pay * factor * renewing.pols_payer(t)
                                            * renewing.prem_payable(t)
                                            * renewing.in_force(t)), t
            assert renewing.prem_alloc_pp(t) == (pay * factor * (1.0 - load)
                                                 * renewing.prem_payable(t)
                                                 * renewing.in_force(t)), t
        assert renewing.premiums(0) > 0.0
        del renewing
        _release_all(sec_model)


# Each menu of the contract and each code, every member of which a committed point holds,
# so that the committed pass projects it, every check True (KRLIB-SEC-PLAN.md §6.10,
# *Review and rework*, finding 3: a menu member no test accepts).
MENUS = {"expiry_age": (100,), "pay_term_y": (0, 10, 20, 30), "wait_months": (0, 3),
         "reduction_months": (0, 12, 24), "sex": ("M", "F"),
         "chassis": ("bi_gaengsin", "gaengsin"), "waiver_trigger": ("cancer_diag", "none"),
         "cv_form": ("mijigeup", "pyojun"),
         **{m: (0, 1) for m in ("hosp_module", "surg_module", "treat_module",
                                "diag_module")}}


def test_every_menu_member_is_a_committed_point_that_projects(committed):
    """Each member of each menu and code the contract offers is a committed point's, and
    projects with every check True, so that ``Data``'s menus refuse no member the contract
    sells (KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 3).

    ``MALFORMED`` refuses a value one past each menu; this holds every value on it: the
    expiry at the 100세 계약해당일, the four payment terms, both 면책기간, the three
    감액기간, both sexes, both chassis, both waiver triggers, both surrender forms and each
    module on and off, each on a point the committed pass swept.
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


# ---------------------------------------------------------------------------
# The extract, the page, the runner and the docstrings


def _plain_extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`; its cohorts relabelled."""
    table, cohorts = _extract()
    return table.drop(columns=list(generated_columns(SPEC))), cohorts


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path,
                                                                 grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs`` record how the
    generator made each shipped row, and an administration extract carries none of them.
    Read without them, and with every label changed, its cohorts' with it, every point
    projects what the committed table projects, in ``result_cf`` and ``result_pols``, to
    1e-12: by default the core's points, and every point on the full grid.  On every
    shipped row in force ``source_mth`` equals ``duration_mth``, so a formula that read the
    one for the other would pass every test that leaves ``duration_mth`` as generated.
    """
    extract, cohorts = _plain_extract()
    absent = ("row_kind", "source_policy_id", "source_mth", "source_refs")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    model = mx.read_model(_sec_inputs(tmp_path, extract, cohorts=cohorts),
                          name=_name("extract"))
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    try:
        table = model.Data.model_point_table()
        assert list(table.index) == list(EXTRACT_LABELS)
        for label in _committed().index:
            if not _on_grid(grid, label):
                continue
            mine, base = _point(model, relabel[label]), _point(sec_model, label)
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (label, report)
            del mine, base
            _release(model, _key(model, relabel[label]))
            _release(sec_model, _key(sec_model, label))
    finally:
        _release_all(model)
        model.close()


def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path):
    """``Data`` accepts a table without the columns nothing reads, and the page names them
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of the Close's first part*).

    The table's ``note``, and the four columns that record where the generator took each
    shipped row from, are read by no cell and no check: an extract without them reads and
    projects, and ``model-sec.md`` names each.  ``run_sec.py`` reads ``policy_id`` and the
    generator's columns where the table carries them.
    """
    unread = ("note", *generated_columns(SPEC))
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    for column in unread:
        assert f"`{column}`" in page, column
    table = _committed().drop(columns=list(unread))
    model = mx.read_model(_sec_inputs(tmp_path, table), name=_name("unread"))
    try:
        assert not set(unread) & set(model.Data.model_point_table().columns)
        assert len(_point(model, CORE_POINTS[1]).result_cf()) == 301
    finally:
        _release_all(model)
        model.close()


HEADER = ("Cancer_KR_SEC - am boheom (cancer insurance), KRW, monthly grid, man nai, t = 0 "
          "the valuation date")
ANCHOR = ("M40 (man nai), bi-gaengsin (non-renewable), to man nai 100, 20-year pay, "
          "mijigeuphyeong (no surrender value while paying), sum insured 30,000,000 KRW, "
          "premium waived on ilban-am, modules: diagnosis, hospital, surgery, treatment")


# The rows the block runs on by default, a copy of the runner beside them, as (row_kind, S
# point, source_mth): the oldest point's twin, the shortest frame issued now; the anchor's
# one-row frame at its 100세 계약해당일; and the no-waiver point issued 13 months on.  And the
# 갱신형 point at 245, read under References of its own (K14).  The full grid runs the block
# on the committed table (§6.5, *Review and rework*, decision 1: a kind-keeping cut of the
# default run, as jplib's Cancer rework ran the block on four rows by default).
BLOCK_CORE = (("twin", 6, 0), ("derived", 1, 720), ("future", 9, -13))


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_a_point_and_the_block(sec_model, committed, grid, tmp_path):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page: the product
    romanized "am boheom", its tiers "ilban-am", "teukjeong soaek-am" and "yusa-am", the
    account "gyeyakja jeoklipaek", the age basis "man nai", amounts in KRW, as ``run.py``
    prints ``Cancer_KR_S``.  The numbers are the model's.  The anchor cell, the runner's
    default, with its lines at the valuation date, each asserted whole, and its first
    twelve rows of cash flows and counts; the anchor in force 240 months, with its opening
    state; and the point issued 13 months on.  And the block: a line for each point, in
    table order, its first twelve rows, which must be the points' frames summed row by row,
    as the committed pass recorded them, and those frames summed into projection years,
    each year's count the one in force in its first month.  The default run runs the
    anchor cell and the anchor at 240, and the block on four rows of the committed table, a
    copy of the runner beside them, a row of each kind (:data:`BLOCK_CORE` and the K14
    row); ``KRLIB_SEC_FULL=1`` runs the point issued 13 months on, and the block on the
    committed table, its 30 points.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    table = sec_model.Data.model_point_table()
    labels = list(table.index)
    if grid == "core":
        out = _run_sec(runner)
        assert out.splitlines()[:4] == [
            HEADER, f"model point 1: KR-CA-0001 (S's KR-CA-0001) - {ANCHOR}",
            "at the valuation date: issued at the valuation date, t = 0",
            "proj_len = 721 months from the valuation date (t = 0..720); the frame ends at "
            "the 100-se gyeyak haedangil, policy month 720"]
        frames = committed[1]["frames"]
        assert frames["result_cf"].head(12).round(2).to_string() in out
        assert frames["result_pols"].head(12).round(6).to_string() in out
        late = _label(table, "derived", 1, 240)
        p = _point(sec_model, late)
        lines = _run_sec(runner, str(late)).splitlines()
        assert lines[:4] == [
            HEADER, f"model point {late}: KR-CA-0001-M240 (S's KR-CA-0001 at its month "
                    f"240) - {ANCHOR}",
            f"at the valuation date: in force 240 months: policy year 21, man nai 60, "
            f"{p.pols_if(0):.6f} in force",
            "proj_len = 481 months from the valuation date (t = 0..480); the frame ends at "
            "the 100-se gyeyak haedangil, policy month 720"]
        assert lines[4].startswith(
            f"opening state: never diagnosed {p.pols_healthy_init():.6f}")
        del p
        _release_all(sec_model)
        labels = [_label(table, *row) for row in BLOCK_CORE] + [_k14_label(table, 3, 245)]
        rows = _committed().loc[labels]
        folder = _sec_inputs(tmp_path, rows, cohorts=_cohorts_for(rows))
        runner = shutil.copy(runner, folder.parent / "run_sec.py")
    else:
        future = _label(table, "future", 9, -13)
        assert _run_sec(runner, str(future)).splitlines()[2] == (
            "at the valuation date: to be issued at t = 13, 13 months after the valuation "
            "date")
    out = _run_sec(runner, "--block")
    assert out.splitlines()[:2] == [HEADER,
                                    "model points, t = 0 the valuation date for each:"]
    assert len([line for line in out.splitlines() if "; proj_len " in line]) == len(labels)
    block = pd.concat([committed[label]["frames"]["result_cf"]
                       for label in labels]).groupby(level="t").sum()
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.drop(columns="pols_if").groupby(years).sum()
    annual.insert(0, "pols_if", block["pols_if"].groupby(years).first())
    assert annual.head(12).round(2).to_string() in out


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
    (KRLIB-SEC-PLAN.md §6.1, *Record — M1*), so that the C step changed nothing in it.
    ``--cython`` builds with the ``build_sec_cy.py`` the library carries at its root,
    beside ``products/``, so that lifelib and every ``lifelib.create()`` copy of the library
    build as the source repository does; at stage ``"E"`` it stopped there with the tool's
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
    outside the parentheses of the column, ``pols_waived_dur`` of ``pols_waived_dur(t, k)``.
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


# What only Cancer_KR_S's docstrings may say: a reference into its Spaces, which the SEC
# pages would link to the wrong model; its clock, t counting policy months from issue and
# t = 0 the issue month; its frame read from issue; and its buckets' two cells a month
# through their exposures.
STALE = re.compile(r"~\.Cancer_KR_S\.|``t`` counts \*\*policy months\*\*"
                   r"|``t = 0`` is the (?:first policy|issue) month"
                   r"|``t`` is the policy month"
                   r"|policy month t\b|``t == 0``|``t // 12 \+ 1``")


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
    """The docstrings say what this model is, and none says what only Cancer_KR_S is.

    Whitespace is collapsed first, so that a phrase split across a line break still
    matches.  The Projection docstring names the valuation date, BasicTerm_SE, the policy
    clock, the SEC table and its companion, and the 계약해당일.  The symbol map in it maps
    every cell running in force adds, which are exactly the cells ``Cancer_KR_S`` lacks,
    and names nothing the model lacks.  No row of a simple table in any docstring puts text
    between two of its columns.  And no docstring says what :data:`STALE` matches.
    """
    s = mx.read_model(model_path(TWIN), name=_name("doc_s"))
    try:
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, COHORTS,
                       "계약해당일"):
            assert phrase in flat["Projection"], phrase
        assert set(NEW_CELLS) == (set(sec_model.Projection.cells)
                                  - set(s.Projection.cells))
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
        assert not stale, f"docstrings that describe Cancer_KR_S: {stale}"
    finally:
        s.close()


def test_the_sec_model_reads_the_s_tables_in_place(sec_model):
    """One copy of each assumption table serves both models (D1).

    The two ``input_dir()`` s are one directory, and SEC's filename References are S's
    with ``model_point_file`` changed, to ``model_point_table_sec.csv``, and the
    companion's added, ``diag_cohorts_sec.csv``: an edit to a table reaches both models,
    and the two can never drift apart.
    """
    s = mx.read_model(model_path(TWIN), name=_name("tables_s"))
    try:
        assert sec_model.Data.input_dir() == s.Data.input_dir()
        files = {r: v for r, v in s.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE, "diag_cohorts_file": COHORTS}
    finally:
        s.close()


# ---------------------------------------------------------------------------
# T6 -- regeneration


def test_the_committed_sec_inputs_are_what_s_generates():
    """``model_point_table_sec.csv`` and ``diag_cohorts_sec.csv`` are what Cancer_KR_S and
    its table generate today (T6).

    Every row and column of both, the text cells and the opening state included, the K14
    row read under its References: ``kr_sec_support.check_generated`` rebuilds them from S
    as it stands, writes them as the generator writes them, and compares the text, so that
    a change to S or to its table that the committed inputs do not follow fails here, and
    ``python tools/gen_sec_points.py Cancer_KR_SEC --check`` says the same from the command
    line.  It reads S afresh, and runs alone.
    """
    assert check_generated(SEC) == []


# ---------------------------------------------------------------------------
# The C step's representation (KRLIB-SEC-PLAN.md §6.5, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8); a timing, a kind,
# a tier and a tier share are int codes, and the claims total is a code of its own (R9,
# R12); every value Cancer_KR_S formed with math is formed in Data (R14); and every sum
# Cancer_KR_S takes with Python's sum is written out as the loop sum runs.  These tests
# hold the representation in modelx, with no compiler: the compiled section after the
# fingerprint holds the compiled model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_kr.py's SUM_COMPENSATES reads
# it.  The claims total, the risk premium's seven kinds and the two diagnosed states' six
# buckets sum their terms as Cancer_KR_S's sum() does, written out, so they are S's bits
# only where sum() compensates.  Python 3.11's sum() adds left to right, and there S's sums
# part from these in many of their months: the bit tests hold the rest and skip the bits
# there, with this reason.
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


# The four sums Cancer_KR_S takes with Python's sum (KRLIB-SEC-PLAN.md §6.5, *C*, *Sums*),
# each written out here as sum's loop: the claims total over the ten kinds, claims(t, ALL),
# S's claims(t); the risk premium's seven kinds, risk_prem_pp(t), S's sum over the same
# seven divided by the lives; and each diagnosed state's six buckets, pols_waived_frac(t)
# and pols_minor_frac(t), S's pols_waived(t) and pols_minor(t), the share being the count
# on a twin, which counts 1.0.
SUMS = ("claims", "risk_prem_pp", "pols_waived_frac", "pols_minor_frac")


def _sum_terms(p, cell, t):
    """The terms of sum ``cell`` (:data:`SUMS`) in month ``t`` of SEC point ``p``, in
    ``Cancer_KR_S``'s order."""
    if cell == "claims":
        return [p.claims(t, _code(p, kind)) for kind in KINDS]
    if cell == "risk_prem_pp":
        return [p.claims_frac(t, _code(p, kind)) for kind in FRAC_KINDS]
    bucket = {"pols_waived_frac": p.pols_waived_dur_frac,
              "pols_minor_frac": p.pols_minor_dur_frac}[cell]
    return [bucket(t, k) for k in range(1, 7)]


def _sum_of(p, cell, t, terms):
    """Sum ``cell`` in month ``t`` of SEC point ``p`` as ``Cancer_KR_S`` forms it from
    ``terms``, :func:`_compensated`: the risk premium divided by the lives, 0.0 where none
    is in force."""
    if cell != "risk_prem_pp":
        return float(_compensated(terms))
    lives = p.pols_if_frac(t)
    return 0.0 if lives <= 0.0 else float(_compensated(terms)) / lives


def _sum_cell(p, cell, t):
    """Sum ``cell`` in month ``t`` as SEC point ``p`` holds it."""
    if cell == "claims":
        return p.claims(t, _code(p, "ALL"))
    return p.cells[cell](t)


def _sums_faults(p):
    """Where SEC point ``p``'s four sums (:data:`SUMS`) part from their own terms summed as
    ``sum`` sums them from Python 3.12 (:func:`_sum_of`), by ``float.hex``, in every month
    of the frame and the month after it; and how many of the claims' ten kinds are
    non-zero in each month, ``{n: months}``."""
    found, nonzero = [], {}
    for t in range(p.proj_len() + 1):
        for cell in SUMS:
            terms = _sum_terms(p, cell, t)
            have, want = _sum_cell(p, cell, t), _sum_of(p, cell, t, terms)
            if have.hex() != want.hex():
                found.append(f"{cell}({t}): {have!r}, its terms' sum {want!r}")
            if cell == "claims":
                n = sum(x != 0.0 for x in terms)
                nonzero[n] = nonzero.get(n, 0) + 1
    return found, nonzero


def _s_sum(sp, cell, t):
    """``Cancer_KR_S``'s value of sum ``cell`` in month ``t`` of S point ``sp``, its own
    ``sum``, and its terms summed left to right (:func:`_plain`), as Python 3.11 sums
    them: ``(S's, plain)``."""
    if cell == "claims":
        return sp.claims(t), float(_plain(sp.claims(t, k) for k in KINDS))
    if cell == "risk_prem_pp":
        lives = sp.pols_if(t)
        plain = (0.0 if lives <= 0.0
                 else float(_plain(sp.claims(t, k) for k in FRAC_KINDS)) / lives)
        return sp.risk_prem_pp(t), plain
    bucket = {"pols_waived_frac": sp.pols_waived_dur,
              "pols_minor_frac": sp.pols_minor_dur}[cell]
    whole = {"pols_waived_frac": sp.pols_waived, "pols_minor_frac": sp.pols_minor}[cell]
    return whole(t), float(_plain(bucket(t, k) for k in range(1, 7)))


def _held_sums(p):
    """The four sums of SEC twin ``p`` (:data:`SUMS`) as the comparison with S reads them,
    in every month of its frame, ``{cell: [value, ...]}``: the claims total, the risk
    premium and the two diagnosed states' counts, which on a twin counting 1.0 are their
    shares, so that the pass can compare them with S once S's point is swept, after the
    twin is released."""
    cells = {"claims": lambda t: _sum_cell(p, "claims", t), "risk_prem_pp": p.risk_prem_pp,
             "pols_waived_frac": p.pols_waived, "pols_minor_frac": p.pols_minor}
    return {cell: [get(t) for t in range(p.proj_len())] for cell, get in cells.items()}


def _against_s_sums(sp, held):
    """Where the four sums of an SEC twin, ``held`` (:func:`_held_sums`), part from S
    point ``sp``'s by ``float.hex``, in every month of S's frame, and in how many months of
    each S's own sum parts from its terms summed left to right: ``(lines, {cell:
    months})``."""
    found, plain = [], dict.fromkeys(SUMS, 0)
    if len(held["claims"]) != sp.proj_len():
        return [f"the twin's frame is {len(held['claims'])} months, S's {sp.proj_len()}"], plain
    for t in range(sp.proj_len()):
        for cell in SUMS:
            want, left = _s_sum(sp, cell, t)
            have = held[cell][t]
            if float(have).hex() != float(want).hex():
                found.append(f"{cell}({t}): {have!r}, S {want!r}")
            plain[cell] += left != want
    return found, plain


# A row on which the order of the two diagnosed states' buckets shows, of the test's own
# making, since none of the committed points is one (JPLIB-SEC-PLAN.md §4, *Decided at the
# reviews of M10, M4 and Term's pool* and *at the review of M5*; M2's review, finding 4):
# S point 1 restated at 64, the cohorts full and the ultimate opened, its companion holding
# 0 at every lag but four of each state, 0.25 at lag 1, 2^-55 at lag 13 and 2^-108 at lags
# 25 and 37, so that the buckets open at 0.25, 2^-55, 2^-108, 2^-108, 0 and the ultimate
# 0, which sum in S's order, compensated, to 0.25 and in the reverse to 0.25 + 2^-54; the
# healthy share the rest, every check True.
ORDER_BUCKETS = {1: 0.25, 13: 2.0 ** -55, 25: 2.0 ** -108, 37: 2.0 ** -108}
ORDER_BUCKET_ROW = (1, 64)


def _order_bucket_inputs():
    """:data:`ORDER_BUCKET_ROW`'s committed row with its companion of
    :data:`ORDER_BUCKETS`, the healthy share the rest and the ultimates 0: ``(table,
    cohorts)``."""
    label = _label(_committed(), "derived", *ORDER_BUCKET_ROW)
    row = _committed().loc[[label]]
    lags = range(1, 61)
    shares = [ORDER_BUCKETS.get(lag, 0.0) for lag in lags]
    cohorts = pd.DataFrame({"point_id": label, "lag": list(lags),
                            "pols_waived_init": shares, "pols_minor_init": shares})
    row = row.assign(pols_healthy_init=1.0 - 2.0 * math.fsum(shares),
                     pols_waived_ult_init=0.0, pols_minor_ult_init=0.0)
    return row, cohorts


# Rows on which the claims total's order, and the risk premium's, shows, of the test's own
# making, since none of the committed points is one (M2's review, finding 4;
# JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*), as {sum: (the
# References, S point, source_mth, t)}: the twin of S point 1 under References every
# point accepts, the mortality loading and the treatment benefit so small that the death
# claim and the treatment claim, each near 2^-106 of the total, are terms whose half ulps
# the compensation carries.  In month 51 the claims' eight kinds paid sum in S's order to
# 0x1.49a3e8f24a62cp+12 and in the reverse to ...2dp+12; in month 44 the risk premium's
# seven to 0x1.59b0f96dbfa1fp+12 a policy and in the reverse to ...1ep+12.  Every check
# is True.  M12's search on the compiled model found 122 months of five points where the
# total's order shows and 104 where the risk premium's does, in 40 draws of the two
# References.
ORDER_ROW_REFS = {"mort_be_factor": 1.49461192839484e-31,
                  "treat_base": 8.009427008218966e-25}
ORDER_REFS = {"claims": (ORDER_ROW_REFS, 1, 0, 51),
              "risk_prem_pp": (ORDER_ROW_REFS, 1, 0, 44)}


def test_the_four_sums_are_s_sums_bit_for_bit(committed, tmp_path):
    """The four sums ``Cancer_KR_S`` takes with ``sum`` are S's floats to the last bit.

    S sums with Python's ``sum``, which compensates from Python 3.12, Neumaier's
    improvement of Kahan's summation, and up to nine of the claims' ten kinds are non-zero
    in a month, where a total added left to right parts from ``sum``'s in its last bit
    (KRLIB-SEC-PLAN.md §6.5, *C*, *Sums*); a compiled cell cannot call ``sum``, so each sum
    here is that loop written out (``Projection.claims``, ``Projection.risk_prem_pp``,
    ``Projection.pols_waived_frac``, ``Projection.pols_minor_frac``, USLIB-SEC-PLAN.md
    R12).  Nothing else sees the loops: T1 and T2 compare to 1e-9, the fingerprint covers
    the reports alone, and C4 compares two engines that run the same loop; and a plain sum
    leaves every check closing.

    First what rests on no ``sum``: in every month of every committed point's frame and
    the month after it, as the committed pass reads them, each of the four sums is
    compared by ``float.hex`` with its own terms added as ``sum`` adds them from 3.12,
    written out in this test (:func:`_compensated`); and none, one, eight and nine of the
    claims' kinds are non-zero in some month each, which is asserted, so that the count is
    no vacuous one.  On the row of :data:`ORDER_BUCKET_ROW`, whose buckets' order shows,
    and on the rows of :data:`ORDER_REFS`, whose kinds' does, each sum is S's order written
    out, by ``float.hex``, the same terms in the reverse order asserted to part from it,
    every check True, so that a sum taken in another order fails here.  Then, where
    ``sum()`` compensates, each sum on each twin the pass compares with S, the three of the
    default run's S points and every twin on the full grid, is compared with S's own by
    ``float.hex`` in every month of S's frame, and S's sum must part from its terms summed
    left to right in some month of each, so that the comparison can fail.  On Python 3.11
    (:data:`SUM_COMPENSATES`) S's ``sum`` adds left to right and parts from these: there
    the rest is held, and the twins' bits skip, naming Python 3.11 (:data:`SUM_311`).
    """
    faults, nonzero = [], {}
    for label, entry in committed.items():
        lines, counts = entry["sums"]
        faults += [f"point {label}: {line}" for line in lines]
        for n, months in counts.items():
            nonzero[n] = nonzero.get(n, 0) + months
    assert not faults, faults[:10]
    assert all(nonzero.get(n, 0) > 0 for n in (0, 1, 8, 9)), nonzero
    table, cohorts = _order_bucket_inputs()
    model = mx.read_model(_sec_inputs(tmp_path / "buckets", table, cohorts=cohorts),
                          name=_name("order_buckets"))
    try:
        p = projection(model, point_keys(model)[0])
        for cell in ("pols_waived_frac", "pols_minor_frac"):
            terms = _sum_terms(p, cell, 0)
            in_order, reverse = float(_compensated(terms)), float(_compensated(terms[::-1]))
            assert terms == [0.25, 2.0 ** -55, 2.0 ** -108, 2.0 ** -108, 0.0, 0.0], terms
            assert p.cells[cell](0).hex() == in_order.hex() != reverse.hex(), (
                cell, p.cells[cell](0), in_order, reverse)
        assert all(p.cells[c]() is True for c in CHECK_CELLS)
        del p
    finally:
        _release_all(model)
        model.close()
    for cell, (refs, s_point, month, t) in ORDER_REFS.items():
        model = mx.read_model(model_path(SEC), name=_name("order"))
        try:
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            p = _row(model, "twin" if month == 0 else "derived", s_point, month)
            terms = _sum_terms(p, cell, t)
            in_order = _sum_of(p, cell, t, terms)
            reverse = _sum_of(p, cell, t, terms[::-1])
            assert sum(x != 0.0 for x in terms) >= 6, terms
            assert _sum_cell(p, cell, t).hex() == in_order.hex() != reverse.hex(), (
                cell, _sum_cell(p, cell, t), in_order, reverse)
            assert all(p.cells[c]() is True for c in CHECK_CELLS), cell
            del p
        finally:
            _release_all(model)
            model.close()
    assert set(ORDER_REFS) == {"claims", "risk_prem_pp"}, set(ORDER_REFS)
    _hold_the_sums_bits()
    compared = [label for label, entry in committed.items() if "s_sums" in entry]
    assert len(compared) >= 3 and (not SEC_FULL or len(compared) == len(S_POINTS)), compared
    apart, plain = [], dict.fromkeys(SUMS, 0)
    for label in compared:
        lines, counts = committed[label]["s_sums"]
        apart += [f"twin {label}: {line}" for line in lines]
        for cell, months in counts.items():
            plain[cell] += months
    assert not apart, f"{len(apart)} sums apart, first: {apart[:10]}"
    assert all(plain.values()), f"a plain sum of S's terms parts from S's in none: {plain}"


# The claims total past the largest float: S point 1 and its twin at a count of 1.1e304,
# which Data accepts, every other column as committed, so that in 373 of the 721 months
# the ten kinds, each finite, sum past the largest float, and in one a kind is infinite
# (M2's review, finding 3; JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*: a total's
# compensation is held at an infinite total).  The two states' buckets sum shares of a
# policy, which no input takes past 1; the risk premium sums money a policy, a sum assured
# times a share, which an accepted sum assured takes past the largest float
# (_risk_infinite_row, M12's review, finding 4).
INFINITE_COUNT = 1.1e304


def _infinite_total_row():
    """S point 1's twin at :data:`INFINITE_COUNT`, as committed but for its count, and no
    cohorts: ``(table, cohorts)``."""
    return (_committed().loc[[1]].assign(policy_count=INFINITE_COUNT),
            _committed_cohorts().iloc[0:0])


# The risk premium past the largest float (M12's review, finding 4): S point 6's committed
# row restated in force at 120, taken in force at 400 instead, at attained age 98, every
# life healthy, its cohorts' sixty lags and the ultimates at 0, its sum assured the largest
# float and its 유사암 ratio 1, under the incidence loading at its edge, as the frame's own
# bound finds it (test_each_loading_is_bounded_at_its_edge_found_float_by_float), and the
# four module bases at 0: every value one Data and proj_len() accept.  In month 0 its kinds
# are 1.565e308, 4.890e306, 3.883e307, 8.988e306, 0, 0 and 0, each finite, their sum not.
RISK_INF_LABEL = 501
RISK_INF_REFS = {"inc_be_factor": 374.11148522259634, "hosp_daily_base": 0.0,
                 "surg_open_base": 0.0, "surg_closed_base": 0.0, "treat_base": 0.0}


def _risk_infinite_row():
    """The row of :data:`RISK_INF_LABEL` and its cohorts, every lag 0: ``(table,
    cohorts)``, read under :data:`RISK_INF_REFS`."""
    row = _committed().loc[[_label(_committed(), "derived", 6, 120)]]
    row = row.set_axis(pd.Index([RISK_INF_LABEL], name="point_id")).assign(
        policy_id="KR-CA-RISK", duration_mth=400, sum_assured=1.7976931348623157e308,
        similar_ratio=1.0, policy_count=1.0, pols_healthy_init=1.0,
        pols_waived_ult_init=0.0, pols_minor_ult_init=0.0, similar_avail_init=1.0,
        av_pp_init=0.0)
    cohorts = pd.DataFrame({"point_id": RISK_INF_LABEL, "lag": range(1, 61),
                            "pols_waived_init": 0.0, "pols_minor_init": 0.0})
    return row, cohorts


def test_the_risk_premium_is_s_sum_at_an_infinite_total(tmp_path):
    """Where the risk premium's seven kinds pass the largest float, ``risk_prem_pp`` is
    ``Cancer_KR_S``'s ``sum()`` of them over the lives in force, an infinity, and the
    account takes it at its floor (M12's review, finding 4).

    The sum adds back its carried error unless that is not a finite number, as Python's
    ``sum`` does: past the largest float the error is NaN, and added back it would turn the
    infinite premium into NaN, and the account with it.  So on the row of
    :func:`_risk_infinite_row`, under :data:`RISK_INF_REFS`, which the frame accepts, the
    premium is compared in every month with ``sum()`` of its seven kinds over
    ``pols_if_frac``: by ``float.hex`` and by ``repr`` where either is not a finite number,
    and elsewhere by ``float.hex`` where ``sum()`` compensates and to 1e-15 where it adds
    left to right, Python 3.11's; it must pass the largest float in some month whose kinds
    are each finite, so that the case is the one it names; and the account in month 1 is
    0.0, its floor taking the infinite charge, as ``Cancer_KR_S``'s formula would, where an
    error added back would make it NaN.  The compiled section holds the compiled loop on
    the same row.
    """
    table, cohorts = _risk_infinite_row()
    sec = mx.read_model(_sec_inputs(tmp_path, table, cohorts=cohorts),
                        name=_name("risk_infinite"))
    try:
        for ref, value in RISK_INF_REFS.items():
            setattr(sec.Projection, ref, value)
        p = _point(sec, RISK_INF_LABEL)
        kinds = range(_code(p, "DIAG_GEN"), _code(p, "TREAT") + 1)
        apart, past = [], 0
        for t in range(p.proj_len()):
            terms = [p.claims_frac(t, k) for k in kinds]
            lives = p.pols_if_frac(t)
            want, have = (sum(terms) / lives if lives > 0.0 else 0.0), p.risk_prem_pp(t)
            past += math.isinf(have) and all(math.isfinite(x) for x in terms)
            if not (math.isfinite(want) and math.isfinite(have)):
                same = (float(want).hex(), repr(want)) == (float(have).hex(), repr(have))
            elif SUM_COMPENSATES:
                same = float(want).hex() == float(have).hex()
            else:
                same = have == pytest.approx(want, rel=1e-15, abs=0.0)
            if not same:
                apart.append(f"t = {t}: {have!r}, the kinds' sum() {want!r}")
        av = p.av_pp(1)
        assert past > 0 and not apart and av == 0.0, (past, apart[:10], av)
        del p
    finally:
        _release_all(sec)
        sec.close()


def test_the_all_total_is_s_total_at_an_infinite_total(tmp_path):
    """Where the claims pass the largest float, ``claims(t, ALL)`` is ``Cancer_KR_S``'s
    ``claims(t)``, an infinity.

    The total adds back its carried error unless that is not a finite number, as Python's
    ``sum`` does: past the largest float the error is NaN or infinite, and added back it
    would turn the infinite total into NaN.  So on the twin of :func:`_infinite_total_row`,
    and on S's point at the same count, the total is compared with S's ``claims(t)`` in
    every month, by ``float.hex`` and by ``repr`` where either is not a finite number, and
    to 1e-12 elsewhere, where S's kinds, made of counts, and these, a count times a share,
    round apart; and the total must be infinite in some month whose ten kinds are each
    finite, and some kind infinite in another, so that the case is the one it names.  On
    any Python: S's ``sum`` gives the infinity whether it adds left to right or
    compensates.  The compiled section holds the compiled loop on the same row.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().loc[[1]].assign(
                                      pols_if_init=INFINITE_COUNT)),
                      name=_name("infinite_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _infinite_total_row()[0],
                                    cohorts=_infinite_total_row()[1]),
                        name=_name("infinite"))
    try:
        sp, p = _point(s, 1), _point(sec, 1)
        total = _code(p, "ALL")
        apart, past, kind = [], 0, 0
        for t in range(sp.proj_len()):
            want, have = sp.claims(t), p.claims(t, total)
            kinds = [p.claims(t, _code(p, k)) for k in KINDS]
            past += math.isinf(have) and all(math.isfinite(k) for k in kinds)
            kind += any(math.isinf(k) for k in kinds)
            if math.isfinite(want) and math.isfinite(have):
                if have != pytest.approx(want, rel=1e-12, abs=0.0):
                    apart.append(f"t = {t}: {have!r}, S {want!r}")
            elif (float(want).hex(), repr(want)) != (float(have).hex(), repr(have)):
                apart.append(f"t = {t}: {have!r}, S {want!r}")
        assert past > 0 and kind > 0 and not apart, (past, kind, apart[:10])
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each sex; each chassis, waiver trigger and surrender-value form; each module
# flag both ways; and the numbers Cancer_KR_S reads with int, the issue age, the expiry,
# the payment term, the 면책기간 and the 감액기간, written as floats, which Data reads by
# value, each value of the menus among them: a fraction Data refuses since M11 (Data's
# rules), so the decodes meet none.
DECODED = [
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    (1, {"chassis": "bi_gaengsin"}), (3, {"chassis": "gaengsin"}),
    (1, {"waiver_trigger": "cancer_diag"}), (9, {"waiver_trigger": "none"}),
    (1, {"cv_form": "mijigeup"}), (9, {"cv_form": "pyojun"}),
    (1, {"hosp_module": 1}), (1, {"hosp_module": 0}), (1, {"surg_module": 1}),
    (1, {"surg_module": 0}), (1, {"treat_module": 1}), (7, {"treat_module": 0}),
    (1, {"diag_module": 1}), (8, {"diag_module": 0}),
    (1, {"issue_age": 40.0, "expiry_age": 100.0, "pay_term_y": 20.0, "wait_months": 3.0,
         "reduction_months": 12.0}),
    (3, {"wait_months": 0.0, "reduction_months": 0.0}), (4, {"reduction_months": 24.0}),
    (6, {"pay_term_y": 10.0}), (10, {"pay_term_y": 30.0}), (5, {"issue_age": 15.0}),
]

# The cells each decoded point is compared on, Cancer_KR_S's own, which read the text or the
# number themselves, and the amounts read beside them, and their decodes here, each against
# S's reading of the text.  The surrender charge's period is not among them: it reads
# surr_chg_period_y, a float here, 7.0, as at stage "E", where S's is the int 7, so that
# its months are the float 84.0 here and the int 84 in S, which T1 compares as equal.
DECODING_CELLS = ("sex", "chassis", "waiver_trigger", "cv_form", "hosp_module",
                  "surg_module", "treat_module", "diag_module", "issue_age", "expiry_age",
                  "pay_term", "pay_months", "wait_months", "reduction_months",
                  "similar_ratio", "sum_assured", "premium_mth_pp", "hosp_daily",
                  "hosp_day_cap", "surg_open_amt", "surg_closed_amt", "treat_benefit")
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex()),
           "is_gaengsin": lambda s: s.chassis() == "gaengsin",
           "is_diag_waiver": lambda s: s.waiver_trigger() == "cancer_diag",
           "is_pyojun": lambda s: s.cv_form() == "pyojun"}


def _twins_of(table):
    """The SEC rows of the S points of ``table``, each issued at the valuation date, as the
    generator writes a twin, its count S's ``pols_if_init`` and its state at issue, and
    none of the generator's own columns, which ``Data`` does not read: so that a test of
    the decodes reads S's rows with no S projection run."""
    state = {"duration_mth": 0, "pols_healthy_init": 1.0, "pols_waived_ult_init": 0.0,
             "pols_minor_ult_init": 0.0, "similar_avail_init": 1.0, "av_pp_init": 0.0,
             "premium_factor_init": 1.0}
    return (table.rename(columns={"pols_if_init": "policy_count"})
            .assign(**state))


def test_every_decode_is_cancer_kr_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``Cancer_KR_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin,
    written as the generator writes one (:func:`_twins_of`), into a copy of SEC's.  On each
    pair every cell of :data:`DECODING_CELLS` agrees exactly, in value and in type, the
    labels and each module flag, read as ``int`` by S and as ``int`` of ``Data``'s here,
    among them; each decode is S's comparison of the text, the sex's an int, the
    chassis', the waiver trigger's and the surrender-value form's a bool; each number S
    reads with ``int``, written as a float, is S's ``int`` of its column; and the sex's
    row, ``sex_code()``, of the mortality array holds S's rate for that sex at every age
    of the table, at the age less the table's first, and of the survival arrays S's
    excess hazard at each diagnosed tier and select year.  T1 and the splice see these
    through the cells that use them, at the values their points carry; this sees every
    value, on its own.
    """
    s_table = _s_table()
    rows = []
    for i, (base, changes) in enumerate(DECODED, start=1):
        row = s_table.loc[[base]].assign(**changes, policy_id=f"KR-CA-8{i:03d}")
        row.index = pd.Index([i], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("decoded_s"))
    sec = None
    found = []
    try:
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", _twins_of(table),
                                        cohorts=_committed_cohorts().iloc[0:0]),
                            name=_name("decoded"))
        mort = s.Data.mort_table()
        array = sec.Data.mort_table_array()
        hazard = sec.Data.excess_hazard_array()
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
            row = p.sex_code()
            for a in range(first, last + 1):
                want = mort.loc[(sp.sex(), a), "mort_rate"]
                if array[row, a - first] != want:
                    found.append(f"{case}: mort_rate row {row} at age {a} is "
                                 f"{array[row, a - first]!r}, S's rate {want!r}")
            for tier in ("general", "minor"):
                for k in range(1, 7):
                    want = sp.excess_hazard(tier, k)
                    if hazard[row, _code(p, tier.upper()), k] != want:
                        found.append(f"{case}: excess_hazard row {row} at {tier}, {k} is "
                                     f"{hazard[row, _code(p, tier.upper()), k]!r}, S's "
                                     f"{want!r}")
            del sp, p
    finally:
        if sec is not None:
            _release_all(sec)
            sec.close()
        _release_all(s)
        s.close()
    assert not found, found[:20]


# Tables on which each array is read as Cancer_KR_S reads its table, each moved so that an
# array filled in another order, by another key or by position where S reads by key, would
# hold another value (M2's review, finding 5; M16's moved tables): the mortality, tier,
# survival, care and lapse tables with their rows reversed, every key read by value, so
# that the mortality table's ages and sexes, the tier table's tiers, the survival table's
# sexes, tiers and select years, the care table's years and the lapse table's segments
# come in the file in the reverse of their order; and the incidence and tier share grids
# with their sexes swapped, F's rows first, each sex's anchors in the order of their ages.
# Cancer_KR_S reads a grid in the file's order and takes its first and last rows as its
# ends, so that it misreads a grid whose ages run down; Data holds each in the order of its
# ages, as at stage "E" (Data.incidence_grid), which the test holds on the grids reversed
# whole.
def _reversed(table):
    """A table with its rows in the reverse order."""
    return table.iloc[::-1].reset_index(drop=True)


def _sexes_swapped(table):
    """A grid with F's rows before M's, each sex's rows in their order."""
    return pd.concat([table[table["sex"] == "F"], table[table["sex"] != "F"]],
                     ignore_index=True)


# The shipped tier table gives 고액암 and 일반암 one benefit ratio, 1.0, and 고액암, 일반암 and
# 특정소액암 one wait, 3 months, so that a vector filled from the wrong tier's row passes on
# it (M12's review, finding 3).  The moved table, beside its rows reversed, gives 고액암 a
# ratio of 2.0 and a wait of 1, so that its four ratios differ, and no two waits but
# 일반암's and 특정소액암's, which the wait test's table moves apart
# (test_cohorts_that_fill_a_wait_the_tier_table_shortens_are_read); 일반암's wait, the
# cohorts' window, stays 3, which the committed cohorts are held to.
_tiers_apart = _then(_written("benefit_ratio", 2.0, _key_is("tier", "high")),
                     _written("wait_months", 1, _key_is("tier", "high")))

MOVED_TABLES = {MORT: _reversed, INC: _sexes_swapped, SHARE: _sexes_swapped,
                TIER: _then(_reversed, _tiers_apart), SURV: _reversed, CARE: _reversed,
                LAPSE: _reversed}

# S's own point issued at the youngest age the contract issues, 15, and so reading every
# age a frame of the contract reads, to the 100세 계약해당일, of each sex: S point 5, and the
# same of the other sex.  S refuses an issue age below 15, so no S point reads the grids'
# ages below it, which no frame of the contract reads either.  The twins compared on the
# moved tables in the default run: the oldest point, 6, the shortest frame, and the
# no-waiver 표준형 point, 9, of the other sex; the full grid compares all ten.
YOUNGEST = 5
MOVED_TWINS = (6, 9)


def _every_age(proj, cell, *args):
    """``cell`` of S point ``proj`` at each age its frame reads, ``{age: value}``, the
    first month of each policy year."""
    return {proj.age(t): proj.cells[cell](*args, t) for t in range(0, proj.proj_len(), 12)}


@pytest.mark.parametrize("grid", GRIDS)
def test_each_array_is_s_reading_on_tables_that_move_it(tmp_path, grid):
    """Each ``Data`` array holds its table as ``Cancer_KR_S`` reads it, on tables that move
    every array (:data:`MOVED_TABLES`), and the twins on them are S's.

    The shipped tables are in key order, so an array filled by position where S reads by
    key passes on them.  On the moved tables: the mortality array at each sex and age is
    S's ``loc`` of the table; the incidence array and the three tier shares' at each sex
    and every age a frame of the contract reads, 15 to the 100세 계약해당일, are S's
    ``inc_rate`` and ``tier_share`` there, on S's point issued at 15 of each sex
    (:data:`YOUNGEST`), at an incidence loading of 1, and on the two grids reversed whole,
    which S misreads, the shipped arrays, bit for bit, each array read at its own table's
    clamp (:func:`_at_age`); the tier table's two vectors at each tier's code are S's
    ``benefit_ratio`` and the tier's wait as S's table holds it, on a table whose four
    ratios differ, 고액암's 2.0 and its wait a month (:data:`_tiers_apart`); the
    survival arrays at each sex, diagnosed tier and select year are S's ``excess_hazard``
    and its month's survival, ``exp(-mu / 12)`` with ``math`` as S forms it; the care
    vectors at each select year are S's rows by year, and the treatment benefit unused S's
    ``treat_avail``; and the lapse curve's three rates are the table's by segment.  And
    the twins of :data:`MOVED_TWINS`, every twin on the full grid, on the same tables are
    S's in every cell and report, as the splice compares a row (:func:`_compare`).  The
    compiled section holds the compiled model on the same tables.
    """
    young = _s_table().loc[[YOUNGEST, YOUNGEST]].assign(sex=["M", "F"])
    young.index = pd.Index([101, 102], name="point_id")
    young = young.assign(policy_id=["KR-CA-9101", "KR-CA-9102"])
    s_rows = pd.concat([_s_table(), young])
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=s_rows,
                                  edits=MOVED_TABLES), name=_name("moved_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _committed(), MOVED_TABLES,
                                    cohorts=_committed_cohorts()), name=_name("moved"))
    found = []
    try:
        data, sd = sec.Data, s.Data
        mort, first = sd.mort_table(), data.mort_age_first()
        for (sex, age), rate in mort["mort_rate"].items():
            if data.mort_table_array()[("M", "F").index(sex), age - first] != rate:
                found.append(f"mort_table_array at {sex}, {age}")
        spans = ((data.inc_age_first(), data.inc_age_last()),
                 (data.share_age_first(), data.share_age_last()))
        assert spans == ((0, 100), (20, 80)), spans
        p0 = _row(sec, "twin", 1, 0)
        for label, sex in ((101, "M"), (102, "F")):
            sp = _point(s, label)
            row = ("M", "F").index(sex)
            for age, rate in _every_age(sp, "inc_rate").items():
                at = _at_age(data, "inc_rate_by_age", age)
                if data.inc_rate_by_age()[row, at] != rate:
                    found.append(f"inc_rate_by_age at {sex}, {age}: "
                                 f"{data.inc_rate_by_age()[row, at]!r}, S {rate!r}")
            for col in ("minor_share", "high_share", "similar_share"):
                code = _code(p0, col.upper())
                for age, share in _every_age(sp, "tier_share", col).items():
                    at = _at_age(data, "tier_share_by_age", age)
                    if data.tier_share_by_age()[code, row, at] != share:
                        found.append(f"tier_share_by_age at {col}, {sex}, {age}")
            for tier in ("general", "minor"):
                code = _code(p0, tier.upper())
                for k in range(1, 7):
                    mu = sp.excess_hazard(tier, k)
                    if data.excess_hazard_array()[row, code, k] != mu:
                        found.append(f"excess_hazard_array at {sex}, {tier}, {k}")
                    if data.excess_surv_array()[row, code, k] != math.exp(-mu / 12.0):
                        found.append(f"excess_surv_array at {sex}, {tier}, {k}")
            del sp
        tiers = sd.tier_table()
        assert tiers["benefit_ratio"].nunique() == 4, tiers
        for tier in ("high", "general", "minor", "similar"):
            code = _code(p0, tier.upper())
            if data.tier_benefit_ratio()[code] != float(tiers.loc[tier, "benefit_ratio"]):
                found.append(f"tier_benefit_ratio at {tier}")
            if data.tier_wait()[code] != int(tiers.loc[tier, "wait_months"]):
                found.append(f"tier_wait at {tier}")
        care = sd.care_table()
        sp = _point(s, 1)
        for k in range(1, 7):
            for column in ("hosp_adm_yr", "hosp_days_adm", "surg_open_yr", "surg_closed_yr",
                           "treat_hazard_yr"):
                if data.cells[column]()[k] != float(care.loc[k, column]):
                    found.append(f"{column} at {k}")
            if data.treat_avail()[k] != sp.treat_avail(k):
                found.append(f"treat_avail at {k}")
        lapse = sd.lapse_table()["lapse_rate"]
        for cell, segment in (("lapse_rate_first", "first_year"),
                              ("lapse_rate_completion", "at_completion"),
                              ("lapse_rate_post", "post_payment")):
            if data.cells[cell]() != float(lapse.loc[segment]):
                found.append(f"{cell}: {data.cells[cell]()!r}, the table's "
                             f"{lapse.loc[segment]!r}")
        del sp, p0
        reversed_grids = mx.read_model(
            _sec_inputs(tmp_path / "reversed", _committed(), {INC: _reversed, SHARE: _reversed},
                        cohorts=_committed_cohorts()), name=_name("reversed_grids"))
        try:
            shipped = mx.read_model(model_path(SEC), name=_name("shipped_grids"))
            try:
                for name in ("inc_rate_by_age", "tier_share_by_age"):
                    if not np.array_equal(reversed_grids.Data.cells[name](),
                                          shipped.Data.cells[name]()):
                        found.append(f"{name} on the grids reversed whole")
            finally:
                shipped.close()
        finally:
            reversed_grids.close()
        twins = MOVED_TWINS if grid == "core" else tuple(
            p for p in S_POINTS if p not in MOVED_TWINS)
        for s_point in twins:
            sp, p = _point(s, s_point), _row(sec, "twin", s_point, 0)
            _sweep_s(sp)
            lines = _compare(sp, p, 0, TWIN_EXEMPT_DEFAULT | SPEC.exempt)
            found += [f"twin {s_point}: {line}" for line in lines[:5]]
            del p, sp
            _release(sec, _row_key(sec, "twin", s_point, 0))
            _release(s, _key(s, s_point))
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    assert not found, found[:20]


def test_every_padded_array_holds_nan_and_no_reader_reads_it(sec_model, tmp_path):
    """Each array's reader refuses a key outside it, by name, or holds it at the edge
    ``Cancer_KR_S`` holds it at; the padded arrays hold NaN, which no reader reads.

    ``Data`` holds each table from its first key, so that no element is padding but these,
    NaN, as its docstring says, so that a read past a table's keys, were its guard lost,
    would make every number after it NaN rather than another key's value: the cohorts' at
    lag 0 and past each point's last lag; the survival arrays' at the two tiers the table
    does not hold, 고액암 and 유사암, and at select year 0; and the care vectors' and the
    treatment benefit's at year 0.  Inside, nothing is NaN, and no other array holds a
    NaN.  Each reader refuses a key outside its array before it reads it: a lag outside the
    point's own is 0.0, without a read, as the companion holds no cohort there; a tier the
    survival table does not hold, ``invalid tier``, a select year outside 1 to 6,
    ``invalid bucket``, a tier code outside 0 to 3 and a share code outside 0 to 2,
    ``invalid tier`` and ``invalid share``; and the mortality rate at an attained age below
    the table's first, asked directly at a month the frame would read, naming the point and
    the age, on a table cut to ages 41 and up, on the anchor's twin, issued at 40, on the
    extract labelled otherwise than by position (:func:`_extract`), where a label read as
    ``idx + 1`` would name another point.  Past
    their last keys the mortality, incidence and tier share readers hold the last, as
    ``Cancer_KR_S`` does.  In modelx: compiled, a code past a cache raises ``IndexError``
    first, which the compiled refusal test holds.
    """
    data = sec_model.Data
    table = data.model_point_table()
    counts = data.diag_cohorts_count()
    for name in ("pols_waived_init", "pols_minor_init"):
        array = data.cells[name]()
        assert array.shape == (len(table), 61), (name, array.shape)
        for i in range(len(table)):
            n = int(counts[i])
            assert np.isnan(array[i, 0]) and not np.isnan(array[i, 1:n + 1]).any() and (
                np.isnan(array[i, n + 1:]).all()), (name, i, n)
    general, minor = _code(sec_model.Projection, "GENERAL"), _code(sec_model.Projection,
                                                                    "MINOR")
    for name in ("excess_hazard_array", "excess_surv_array"):
        array = data.cells[name]()
        assert array.shape == (2, 4, 7), (name, array.shape)
        for code in range(4):
            held = code in (general, minor)
            assert np.isnan(array[:, code, 0]).all(), (name, code)
            assert (not np.isnan(array[:, code, 1:]).any() if held
                    else np.isnan(array[:, code, 1:]).all()), (name, code)
    for name in ("hosp_adm_yr", "hosp_days_adm", "surg_open_yr", "surg_closed_yr",
                 "treat_hazard_yr", "treat_avail"):
        vector = data.cells[name]()
        assert vector.shape == (7,) and np.isnan(vector[0]) and not np.isnan(
            vector[1:]).any(), (name, vector)
    for name in ("mort_table_array", "inc_rate_by_age", "tier_share_by_age",
                 "tier_benefit_ratio", "sum_assured", "premium", "similar_ratio",
                 "policy_count", "pols_healthy_init", "pols_waived_ult_init",
                 "pols_minor_ult_init", "similar_avail_init", "av_pp_init",
                 "premium_factor_init"):
        assert not np.isnan(data.cells[name]()).any(), name
    p = _row(sec_model, "derived", 1, 64)
    assert p.pols_waived_init(0) == 0.0 == p.pols_waived_init(61)
    assert p.pols_minor_init(0) == 0.0 == p.pols_minor_init(61)
    held = p.duration_mth_init() - _wait(p)
    assert p.pols_waived_init(60) == float(data.pols_waived_init()[
        list(table.index).index(p.point_id()), 60]) and held >= 60
    q = _row(sec_model, "derived", 1, 12)
    last = q.duration_mth_init() - _wait(q)
    assert q.pols_waived_init(last + 1) == 0.0 == q.pols_minor_init(last + 1)
    high, similar = _code(p, "HIGH"), _code(p, "SIMILAR")
    for tier in (high, similar):
        for cell in ("excess_hazard", "excess_surv_mth"):
            _refused_exactly(lambda: p.cells[cell](tier, 1), "invalid tier")
    for k in (0, 7):
        for cell in ("excess_hazard", "excess_surv_mth"):
            _refused_exactly(lambda: p.cells[cell](_code(p, "GENERAL"), k),
                             "invalid bucket")
        for cell in ("treat_avail", "hosp_adm_yr", "hosp_days_adm", "surg_open_yr",
                     "surg_closed_yr", "treat_hazard_yr"):
            _refused_exactly(lambda: p.cells[cell](k), "invalid bucket")
    for tier in (-1, 4):
        for cell in ("benefit_ratio", "tier_wait_months"):
            _refused_exactly(lambda: p.cells[cell](tier), "invalid tier")
    for col in (-1, 3):
        _refused_exactly(lambda: p.tier_share(col, 0), "invalid share")
    del p, q
    _release(sec_model, _row_key(sec_model, "derived", 1, 64))
    _release(sec_model, _row_key(sec_model, "derived", 1, 12))
    extract, cohorts = _extract()
    anchor = list(_committed().index).index(_label(_committed(), "twin", 1, 0))
    label = EXTRACT_LABELS[anchor]
    cut = {MORT: _dropped(lambda t: t["age"] < 41)}
    model = mx.read_model(_sec_inputs(tmp_path / "cut", extract, cut, cohorts=cohorts),
                          name=_name("padded"))
    try:
        p = _point(model, label)
        assert p.point_id() == label != anchor + 1
        _refused_exactly(lambda: p.mort_rate(0),
                         f"point_id {label}: mort_table.csv has no rate at attained age 40")
        assert p.mort_rate(12) == float(model.Data.mort_table().loc[("M", 41), "mort_rate"])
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


def test_the_mortality_array_is_held_from_the_table_s_first_age(sec_model, tmp_path):
    """``Data.mort_table_array()`` holds the table's ages alone, from its first, and pads
    nothing below it (KRLIB-SEC-PLAN.md §4, *Decided at M2*).

    Asked directly on the table moved whole by ``2**40`` (:data:`MOVED_AGES`), it is the
    shipped table's array, every rate in its place, where an array padded from age 0 would
    ask for 16 TiB and raise an unnamed ``MemoryError``; ``Data.mort_age_first()`` is the
    shipped first age moved; and the first point's frame is refused by name, by
    ``proj_len()``'s hold of the table to the contract's ages, its whole message held.
    The compiled model's array and the first point's frame are held alike
    (:func:`test_the_compiled_mortality_array_is_held_from_the_table_s_first_age`).
    """
    shipped = sec_model.Data
    model = mx.read_model(_sec_inputs(tmp_path, _committed(), {MORT: _moved_mortality},
                                      cohorts=_committed_cohorts()),
                          name=_name("moved_mortality"))
    try:
        data = model.Data
        assert data.mort_age_first() == shipped.mort_age_first() + MOVED_AGES
        np.testing.assert_array_equal(data.mort_table_array(), shipped.mort_table_array())
        p = projection(model, point_keys(model)[0])
        _refused_exactly(p.result_cf, MOVED_MORTALITY_REFUSAL.format(
            point=p.point_id(), first=MOVED_AGES + shipped.mort_age_first(),
            last=MOVED_AGES + shipped.mort_age_last()))
        del p
    finally:
        _release_all(model)
        model.close()


# proj_len()'s refusal of a mortality table that does not hold the contract's ages, 15 to
# 100, as it words it.
MOVED_MORTALITY_REFUSAL = ("point_id {point}: mort_table.csv holds ages {first} to {last}, "
                           "where a frame of the contract reads every age from "
                           "issue_age_min, 15, to expiry_age_max, 100")


# Data's readers and checks, each a DataFrame or a path, which only the label accessors,
# the reports and Data's own cells read.  Every other Data cell is a vector, an int or a
# float in the Data docstring's table of its vectors, the two checks that return a number,
# mort_age_first and lapse_rate_first, among them.
READERS = ("input_dir", "model_point_table", "diag_cohorts", "mort_table",
           "incidence_table", "tier_share_table", "tier_table", "survival_table",
           "care_table", "lapse_table", "incidence_grid", "tier_share_grid", "tier_ladder",
           "excess_hazards", "care_rows")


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
    each vector is of R5's kind, int64 for ages, months, codes, flags and counts, float64
    for counts of policies, amounts, rates and shares, as the table states it.  Every cell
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


# The tiers' codes and the tier shares', in the order Data numbers its arrays' rows by,
# which is Projection's References; and the cells each family of codes is a code of.
TIER_CODES = ("HIGH", "GENERAL", "MINOR", "SIMILAR")
SHARE_CODES = ("MINOR_SHARE", "HIGH_SHARE", "SIMILAR_SHARE")


def test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code(sec_model):
    """The ``Data`` docstring's table of its vectors states each vector's shape and source,
    and the ``Projection`` docstring's *Codes* table each code's value, as the model holds
    them.

    The dtype column is held by the dtype test.  The Shape column must name, for every
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points,
    ``[point, lag]`` those by the 61 lags, ``[sex, age]`` the two sexes by the mortality
    table's ages, ``[sex, grid age]`` the two sexes by the grids' ages,
    ``[share, sex, grid age]`` the three shares by those, ``[tier]`` the four tiers,
    ``[sex, tier, k]`` the two sexes by the four tiers by the seven select years 0 to 6,
    ``[k]`` the select years, and ``scalar`` an int or a float, and the vector must have
    that shape.  The From column must name only columns of the table the vector reads, or
    their values, and only files ``Data`` reads; and where it names one column of the model
    point table alone, as read, the vector must be that column, element by element.  And
    the *Codes* table must list exactly the timings, the kinds, ``ALL``, the tiers and the
    shares, each with the value the model's Reference of that name holds and the cell it is
    a code of, the tiers and the shares numbered as ``Data``'s arrays number their rows.  A
    table the docutils build renders without a fault can still say what the model does not
    do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    n = len(table)
    grid = data.inc_age_last() - data.inc_age_first() + 1
    anchors = data.share_age_last() - data.share_age_first() + 1
    sources = {"[point]": [table], "[point, lag]": [data.diag_cohorts().reset_index()],
               "[sex, age]": [data.mort_table().reset_index()],
               "[sex, grid age]": [data.incidence_table().reset_index()],
               "[share, sex, share age]": [data.tier_share_table().reset_index()],
               "[tier]": [data.tier_table().reset_index()],
               "[sex, tier, k]": [data.survival_table().reset_index()],
               "[k]": [data.care_table().reset_index()],
               "scalar": [data.lapse_table().reset_index(),
                          data.care_table().reset_index(),
                          data.incidence_table().reset_index(),
                          data.tier_share_table().reset_index()]}
    shapes = {"[point]": (n,), "[point, lag]": (n, 61),
              "[sex, age]": (2, data.mort_age_last() - data.mort_age_first() + 1),
              "[sex, grid age]": (2, grid), "[share, sex, share age]": (3, 2, anchors),
              "[tier]": (4,), "[sex, tier, k]": (2, 4, 7), "[k]": (7,), "scalar": ()}
    files = {data.model_point_file, data.diag_cohorts_file, data.mort_table_file,
             data.incidence_table_file, data.tier_share_file, data.tier_table_file,
             data.survival_table_file, data.care_table_file, data.lapse_table_file}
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
        known = set()
        for frame in sources.get(shape, [table]):
            known |= set(frame.columns) | {
                v for c in frame.columns if not pd.api.types.is_numeric_dtype(frame[c])
                for v in frame[c].dropna().unique() if isinstance(v, str)}
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"``(\w+)``", came)
        if alone and shape == "[point]":
            cells = pd.to_numeric(table[alone.group(1)], errors="coerce")
            if not np.array_equal(value, cells.to_numpy(dtype=dtype)):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
    proj_source = (model_path(SEC) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    codes_table = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = _references("Projection")
    assert [c[0] for c in codes_table] == [*TIMINGS, *KINDS, "ALL", *TIER_CODES,
                                           *SHARE_CODES], [c[0] for c in codes_table]
    cells_of = {**dict.fromkeys(TIMINGS, ":func:`pols_if_at`"),
                **dict.fromkeys((*FRAC_KINDS,), ":func:`claims`, :func:`claims_frac`"),
                **dict.fromkeys((*KINDS[7:], "ALL"), ":func:`claims`"),
                **dict.fromkeys(TIER_CODES, ":func:`benefit_ratio`, "
                                            ":func:`tier_wait_months`"),
                **dict.fromkeys(SHARE_CODES, ":func:`tier_share`")}
    for code, value, meaning in codes_table:
        if int(value) != refs[code] or not meaning.startswith(cells_of[code]):
            found.append(f"*Codes*: {code} {value} {meaning!r}, the model's {code} "
                         f"{refs[code]}, a code of {cells_of[code]}")
    assert [refs[code] for code in TIER_CODES] == list(range(4))
    assert [refs[code] for code in SHARE_CODES] == list(range(3))
    tiers = list(data.tier_table().index)
    assert tiers == [code.lower() for code in TIER_CODES], tiers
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
    assert {"point_id", "sex_code", "is_gaengsin", "is_diag_waiver", "is_pyojun",
            "issue_age", "duration_mth_init", "hosp_module", "diag_module",
            *STATE} <= set(names)
    found = []
    for key in point_keys(sec_model):
        proj = projection(sec_model, key)
        found += [f"{key}: {name} {type(value).__name__}" for name in names
                  if type(value := proj.cells[name]()) not in (int, float, bool)]
        del proj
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
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References, and holds each size to the comment's
    derivation from them: ``t`` to ``12 * (expiry_age_max - issue_age_min) + 1 +
    future_horizon_mth + 2``; ``k`` to the select buckets 1 to 6 and ``lag`` to the 60
    lags, each plus 0, which Cancer_KR_S's formulas fix; ``tier`` to the four tiers, ``col``
    to the three shares.  The three 2-D caches of ``t`` share one inner width, the codes'
    11, since gcc refuses two widths of one outer size and MSVC, which builds the Windows
    leg, accepts them (UKLIB-SEC-PLAN.md §6.3, *Record -- M8*); the survival's, of a tier
    and a bucket, takes the same width, so that a bucket a cell of ``t`` and ``k`` takes
    inside it reaches the survival's own refusal in both engines; and the codes are dense
    from 0, ints, as the caches index them.  A change to a bound or a size is derived again
    in the comment and here.  And each cell takes the parameters the comment sizes it by,
    read from the model's source: ``(t, timing)`` the count, ``(t, kind)`` the claims and
    their shares, ``(t, k)`` the buckets' cells, ``(col, t)`` the tier share, ``(tier,
    k)`` the survival, ``k`` the care table's readers and the treatment benefit unused,
    ``lag`` the cohorts, ``tier`` the ratio and the wait, and ``t`` every other cell of a
    month, so that a cell renamed off its cache is held here as well as by C3 on a build.
    """
    source, comment = _comment("spec_sec.py")
    assert ("12 * (expiry_age_max - issue_age_min) + 1 + future_horizon_mth + 2"
            in comment.replace("\n", " ")), comment
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names in (TIMINGS, (*KINDS, "ALL"), TIER_CODES, SHARE_CODES):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    youngest, ceiling = proj["issue_age_min"], proj["expiry_age_max"]
    t = 12 * (ceiling - youngest) + 1 + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS), len(KINDS) + 1, 7)
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     ("t", "k"): (t, width), ("col", "t"): (len(SHARE_CODES), t),
                     ("tier", "k"): (len(TIER_CODES), width), "k": 7, "lag": 61,
                     "tier": len(TIER_CODES)}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).add(size[1])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width) == (1143, 11)
    source = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    taking = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and node.args.args:
            params = tuple(a.arg for a in node.args.args)
            key = params[0] if len(params) == 1 else params
            taking.setdefault(key, set()).add(node.name)
    cells = {("t", "timing"): {"pols_if_at"}, ("t", "kind"): {"claims", "claims_frac"},
             ("col", "t"): {"tier_share"}, ("tier", "k"): {"excess_hazard",
                                                          "excess_surv_mth"},
             "k": {"treat_avail", "hosp_adm_yr", "hosp_days_adm", "surg_open_yr",
                   "surg_closed_yr", "treat_hazard_yr"},
             "lag": {"pols_waived_init", "pols_minor_init"},
             "tier": {"benefit_ratio", "tier_wait_months"}}
    assert {key: names for key, names in taking.items()
            if key not in ("t", ("t", "k"))} == cells, taking
    assert set(taking) == set(sizes), (set(taking), set(sizes))
    for names in cells.values():
        assert all(name in comment for name in names), names


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: the deepest call the contract allows,
    in the last month of the longest cover, a point issued at 15 and covered to 100, needs
    the limit the comment states in the export, every cell the last month reads bisected,
    and the reports and checks the sample runs in ascending ``t`` less, from a script's top
    level (measured at M12).  The limit is four times the first, rounded up to the
    thousand (KRLIB-SEC-PLAN.md §4, M18's rule).  No build can tell a lower limit above the
    reports' need: a limit of 1,000 builds the same model.  So this holds the limit, read
    from the sample's code, to the value derived from its comment's need, and holds the
    call before the import of the export.  A change to the need is measured again and
    written in the comment.
    """
    source, comment = _comment("sample_sec.py")
    need = re.search(r"needs? a limit of ([\d,]+) in the export", comment)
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
# which Data.point_id refuses when a refusal first names a point, here a point issued past
# the contract's oldest age; a timing, a kind, a tier, a share and a bucket no cell takes,
# each the first past its codes, refused by the cell, ValueError and its message.  The
# point moved past the contract is the oldest twin, point 6, issued at 65, moved to 66.
NOT_HELD_POINT = 6


def _past_the_contract(table):
    """The committed table with :data:`NOT_HELD_POINT` issued at 66, past
    ``issue_age_max``."""
    return _set("issue_age", [NOT_HELD_POINT], 66)(table)


NOT_HELD = [
    ("a label with a fraction",
     lambda t: _past_the_contract(t).rename(index={NOT_HELD_POINT: 6.5}),
     "result_cf", (), "model_point_table_sec.csv: point_id must be a whole number; [6.5] "
     "is not"),
    ("a label of 2**53", lambda t: _past_the_contract(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"model_point_table_sec.csv: point_id must be below 2**53 in size; [{2 ** 53}] is "
     f"not"),
    ("a timing no cell takes", None, "pols_if_at", (0, 4), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, 11), "invalid kind"),
    ("a kind no share takes", None, "claims_frac", (0, 7), "invalid kind"),
    ("a tier no cell takes", None, "benefit_ratio", (4,), "invalid tier"),
    ("a share no cell takes", None, "tier_share", (3, 0), "invalid share"),
    ("a bucket no cell takes", None, "treat_avail", (7,), "invalid bucket"),
]


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole
    number, or is ``2**53`` or more in size, naming every such label, when a refusal first
    names a point: here the oldest twin, the table's sixth row, issued past the contract's
    oldest age, a refusal of ``proj_len()``'s, which meets the label's own first.  A
    projection that names no point reads no label, and runs.  And a timing, a kind, a tier,
    a share or a bucket no cell takes is refused by the cell, as ``Cancer_KR_S``'s are, by
    ``ValueError`` and its message (:data:`NOT_HELD`), on point 1: compiled, a code past a
    cache raises ``IndexError`` instead, which the compiled refusal test holds.
    """
    model = mx.read_model(_sec_inputs(tmp_path, (edit or (lambda t: t))(_committed()),
                                      cohorts=_committed_cohorts()),
                          name=_name("not_held"))
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused_exactly(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[0]).result_cf()) == 721
        del p
    finally:
        _release_all(model)
        model.close()


# A power an input the model accepts pushes past the largest float, as (case, the
# References, the S point and the call that meets it): the 갱신형 repricing at 1e60 a 갱신 on
# the 갱신형 point, whose factor (1 + 1e60)^6 at its sixth 갱신, in month 720, passes the
# largest float; and expense inflation at 1e38 a year on the anchor, whose factor
# (1 + 1e38)^9 in month 108 does.  Python's float power raises OverflowError past the
# largest float, where C's pow gives an infinity, so each cell calls Python's own power
# where its is infinite from a finite base and power, and raises the platform's message in
# both engines (USLIB-SEC-PLAN.md, *Record -- M22*; KRLIB-SEC-PLAN.md §6.5, *C*).  No other
# power of this model can pass the largest float: each other raises a base from 0 to 1,
# which Data and the frame hold, or the 예정이율's 1 + i, above 0, to a fraction of 1 or
# less, or an int of the waiting period's months.
OVERFLOWS = [
    ("the 갱신형 repricing past the largest float", {"renew_reprice_rate": 1e60}, 3,
     "premium_factor", (720,)),
    ("expense inflation past the largest float", {"inflation_rate": 1e38}, 1,
     "inflation_factor", (108,)),
]

# A power from a base that is not finite, which the frame accepts for expense inflation
# alone, holding the repricing rate finite: an inflation of infinity and of NaN, (1 +
# inf)^n and (1 + NaN)^n from the second valuation year, an infinity and NaN in Python's
# power as in C's, so no overflow, and 1 in the first, the power 0.  inflation_factor calls
# Python's own power only from a finite base, the finite-base half of M22's test
# (USLIB-SEC-PLAN.md, *Record -- M22*; JPLIB-SEC-PLAN.md §4), and returns S's value; without
# that half it would raise the float Python's power returns, which is no exception, a
# TypeError in both engines.
INFINITE_BASES = [
    ("an infinite inflation", math.inf),
    ("an inflation not a number", NAN),
]


@pytest.mark.parametrize("case, refs, s_point, cell, args", OVERFLOWS,
                         ids=[c[0] for c in OVERFLOWS])
def test_a_power_past_the_largest_float_raises_python_s_overflow(case, refs, s_point, cell,
                                                                 args):
    """Each power an accepted input pushes past the largest float raises what
    ``Cancer_KR_S`` raises: Python's ``OverflowError``, on the twin of the S point, through
    the same call and through its report (:data:`OVERFLOWS`).  The compiled refusal test
    holds the compiled model, whose C power gives an infinity there, to the same.
    """
    s = mx.read_model(model_path(TWIN), name=_name("overflow_s"))
    sec = mx.read_model(model_path(SEC), name=_name("overflow"))
    try:
        for model in (s, sec):
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
        outcomes = []
        for proj in (_point(s, s_point), _row(sec, "twin", s_point, 0)):
            for call in (lambda: proj.cells[cell](*args), proj.result_cf):
                try:
                    call()
                    outcomes.append("returned")
                except Exception as err:            # the outcome compared
                    outcomes.append(_raised(err))
        assert outcomes[0].startswith("OverflowError"), outcomes
        assert outcomes == [outcomes[0]] * 4, outcomes
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


@pytest.mark.parametrize("case, rate", INFINITE_BASES, ids=[c[0] for c in INFINITE_BASES])
def test_a_power_from_a_base_not_finite_returns_what_s_returns(case, rate):
    """Expense inflation from a base that is not finite returns what ``Cancer_KR_S``
    returns, in every valuation year of the anchor's twin: 1 in the first, and the
    infinity or the NaN Python's power gives, which C's gives too, after it
    (:data:`INFINITE_BASES`).  The twin's clocks are S's, so its factor is S's by ``repr``
    in every month of the frame, and an infinity or a NaN from month 12 on, so that the
    case is the one it names.
    """
    s = mx.read_model(model_path(TWIN), name=_name("base_s"))
    sec = mx.read_model(model_path(SEC), name=_name("base"))
    try:
        for model in (s, sec):
            model.Projection.inflation_rate = rate
        sp, p = _point(s, 1), _row(sec, "twin", 1, 0)
        mine = [repr(p.inflation_factor(t)) for t in range(p.proj_len())]
        theirs = [repr(sp.inflation_factor(t)) for t in range(p.proj_len())]
        assert mine == theirs, (case, mine[:24], theirs[:24])
        assert set(mine[:12]) == {"1.0"} and set(mine[12:]) == {repr(1.0 + rate)}, (
            case, sorted(set(mine)))
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


class _Recorded:
    """A model whose points are the committed pass's frames, for
    ``kr_sec_support.fingerprint_mismatches``: its ``Data`` gives the committed table, and
    each point's ``cells`` its two recorded reports."""

    def __init__(self, record):
        table = _committed()
        self.name = SEC
        self.Data = type("Data", (), {"model_point_table": staticmethod(lambda: table)})
        self.record = record


def test_the_phase_1_fingerprint_is_reproduced(committed, monkeypatch):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (KRLIB-SEC-PLAN.md KR2), so before it changes anything the model as M11 commits it is
    frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each column of ``result_cf()``
    and ``result_pols()``, its sum, its largest absolute value and its values at five fixed
    months.  Every later version must reproduce it, to 1e-10 relative, floored at 1e-10 of
    the column's own magnitude (``kr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  The comparison reads the committed pass's frames
    (:class:`_Recorded`), so that no point is projected twice and none held swept;
    ``python tools/gen_sec_fingerprint.py Cancer_KR_SEC --check`` runs the same comparison
    on the model itself.  Until the freeze, the block below is empty, and the test says so.
    """
    if not FINGERPRINT:
        pytest.fail("Cancer_KR_SEC's fingerprint is not frozen: run python "
                    "tools/gen_sec_fingerprint.py Cancer_KR_SEC in a commit of its own")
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


# Cancer_KR_SEC's fingerprint, frozen from the model as M11 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Cancer_KR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 721, "months": (0, 180, 360, 540, 720),
        "result_cf": {
            "pols_if": (366.4984840894276, 1.0, (
                1.0, 0.7517378424909982, 0.5768966301165015, 0.2485067984505906,
                0.01034460758469151)),
            "pols_healthy": (331.1710420032607, 1.0, (
                1.0, 0.727700686734685, 0.49638133447258176, 0.16298112286481448,
                0.004852251330238223)),
            "pols_minor": (11.994224653619403, 0.03588092800235168, (
                0.0, 0.0069279281319866975, 0.028551012907025893, 0.029373083539636743,
                0.0016895926758361316)),
            "pols_waived": (23.33321743254748, 0.06567230228787693, (
                0.0, 0.01710922762432651, 0.05196428273689386, 0.056152592046139385,
                0.0038027635786171553)),
            "premiums": (8586707.275634924, 45000.0, (
                45000.0, 33058.28766900023, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (5914035.49623628, 16391.68552463774, (
                0.0, 7096.5249634785305, 16391.68552463774, 9212.588464748773, 0.0)),
            "claims_diag_high": (185529.46607827052, 504.35955460423816, (
                0.0, 228.10258811180995, 504.35955460423816, 287.89338952339915, 0.0)),
            "claims_diag_minor": (1673333.4821757083, 5005.087452687212, (
                0.0, 1807.3646701239513, 5005.087452687212, 2632.4552430753934, 0.0)),
            "claims_diag_similar": (236970.63031290402, 533.2638961763427, (
                177.9475, 500.3392122518862, 533.2638961763427, 174.5388782074697, 0.0)),
            "claims_hosp": (824790.0641291471, 2261.403937695446, (
                0.0, 769.4887355215018, 2093.0881672495666, 1576.8131776244206, 0.0)),
            "claims_surgery": (1408120.3468910458, 3853.946159099961, (
                0.0, 1364.581651745675, 3627.599850083163, 2587.6027030230393, 0.0)),
            "claims_treat": (1959782.9114945314, 5492.338820541539, (
                0.0, 2119.907188744779, 5277.922499538142, 3153.1841157654517, 0.0)),
            "claims_death": (1262932.839837636, 6037.953797256708, (
                0.0, 2232.6871484292483, 5792.0554759601855, 0.0, 0.0)),
            "claims_lapse": (211242.12852618413, 1891.7076416341533, (
                0.0, 0.0, 889.365059074725, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1712032.6226109765, 302500.0, (
                302500.0, 2529.3504023218156, 2612.420984479283, 1514.5583591218656, 0.0)),
            "claim_expenses": (98964.80803861549, 265.87655410378386, (
                8.897375, 105.35899229227677, 258.45273967459923, 174.47592900193467, 0.0)),
            "commissions": (565757.9682646699, 323999.99999999994, (
                323999.99999999994, 991.7486300700069, 0.0, 0.0, 0.0)),
            "net_cf": (-7466785.488961047, 581686.844875, (
                -581686.844875, 13312.833485908748, -42985.301204165204, -21314.11026009175,
                0.0)),
        },
        "result_pols": {
            "pols_if": (366.4984840894276, 1.0, (
                1.0, 0.7517378424909982, 0.5768966301165015, 0.2485067984505906,
                0.01034460758469151)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (331.1710420032607, 1.0, (
                1.0, 0.727700686734685, 0.49638133447258176, 0.16298112286481448,
                0.004852251330238223)),
            "pols_minor": (11.994224653619403, 0.03588092800235168, (
                0.0, 0.0069279281319866975, 0.028551012907025893, 0.029373083539636743,
                0.0016895926758361316)),
            "pols_waived": (23.33321743254748, 0.06567230228787693, (
                0.0, 0.01710922762432651, 0.05196428273689386, 0.056152592046139385,
                0.0038027635786171553)),
            "pols_death": (0.6692399807144378, 0.0019767530885723677, (
                9.228182323739453e-05, 0.00035494285365240177, 0.0011407263360907467,
                0.0019767530885723677, 0.0)),
            "pols_lapse": (0.32041541170087395, 0.0039162491907290395, (
                0.0039162491907290395, 0.00013711683151284939, 0.00035031506500453807,
                0.00012756765079015303, 0.0)),
            "pols_maturity": (0.01034460758469151, 0.01034460758469151, (
                0.0, 0.0, 0.0, 0.0, 0.01034460758469151)),
            "diag_gen": (0.1975359224376011, 0.0005463895174879247, (
                0.0, 0.00023655083211595102, 0.0005463895174879247, 0.0003070862821582924,
                0.0)),
            "diag_high": (0.006199001117517661, 1.6811985153474604e-05, (
                0.0, 7.603419603726998e-06, 1.6811985153474604e-05, 9.596446317446638e-06,
                0.0)),
            "diag_minor": (0.0930510759893746, 0.0002780604140381785, (
                0.0, 0.00010040914834021952, 0.0002780604140381785, 0.0001462475135041885,
                0.0)),
            "diag_similar": (0.03984314217547179, 8.887731602939044e-05, (
                5.931583333333333e-05, 8.33898687086477e-05, 8.887731602939044e-05,
                2.9089813034578283e-05, 0.0)),
            "similar_avail": (693.1818095674489, 1.0, (
                1.0, 0.9844225388962318, 0.9625809233677447, 0.9392559754852314,
                0.9172290909029082)),
            "inc_rate": (12.620483125506123, 0.032076, (
                0.001343, 0.005519255384560495, 0.019206, 0.02991093097849012, 0.032076)),
            "mort_rate": (40.89262776, 0.33205248, (
                0.00110682, 0.00410852, 0.01817694, 0.08203944, 0.33205248)),
            "lapse_rate": (6.818863476467338, 0.046, (
                0.046, 0.0022390009629164064, 0.008, 0.008, 0.008)),
            "av_pp": (2075289409.5733705, 8157073.574228178, (
                0.0, 6290272.153544288, 5077515.34501209, 0.0, 0.0)),
            "cv_pp": (537171284.8926079, 4078536.787114089, (
                0.0, 0.0, 2538757.672506045, 0.0, 0.0)),
            "cv_std_pp": (2054591222.564777, 8157073.574228178, (
                0.0, 6290272.153544288, 5077515.34501209, 0.0, 0.0)),
            "surr_chg_pp": (24862500.0, 585000.0, (
                585000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    2: {"rows": 721, "months": (0, 180, 360, 540, 720),
        "result_cf": {
            "pols_if": (411.22851990752844, 1.0, (
                1.0, 0.7660621736030093, 0.6432241480918451, 0.38581721122643325,
                0.04328948790087525)),
            "pols_healthy": (371.32467391363076, 1.0, (
                1.0, 0.7251742475552205, 0.5633972043488044, 0.30053328231701637,
                0.029311323614445568)),
            "pols_minor": (16.541448730650007, 0.036824747907426486, (
                0.0, 0.020599447029525868, 0.035538422384106455, 0.03021559952947699,
                0.004164555675010704)),
            "pols_waived": (23.36239726324763, 0.056964526642502115, (
                0.0, 0.02028847901826293, 0.044288521358934366, 0.055068329379939884,
                0.009813608611418983)),
            "premiums": (10392145.81485732, 54000.0, (
                54000.0, 40271.779507576306, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (4340819.84760276, 9264.331295992197, (
                0.0, 5758.548775876104, 8526.550697327555, 7516.37883748252, 0.0)),
            "claims_diag_high": (141623.56617866227, 261.0791448558206, (
                0.0, 220.4849756529139, 258.380324161441, 203.14537398601405, 0.0)),
            "claims_diag_minor": (1412812.4388261111, 2717.4666205876415, (
                0.0, 2693.267657408509, 2478.530785203521, 1439.430626249923, 0.0)),
            "claims_diag_similar": (294867.25001882744, 1064.8893940305834, (
                558.0300000000001, 650.0744107703989, 355.4639389626803, 155.15361880550986,
                0.0)),
            "claims_hosp": (757776.1067297116, 1548.270505230401, (
                0.0, 997.615032718534, 1457.6435564958779, 1344.358956570274, 0.0)),
            "claims_surgery": (1252134.3745294597, 2513.4316816050464, (
                0.0, 1696.0013498583767, 2391.793658285646, 2148.358814148794, 0.0)),
            "claims_treat": (1559907.5658014189, 2943.023173989333, (
                0.0, 2378.384422512127, 2901.9856531889036, 2321.7063876509915, 0.0)),
            "claims_death": (2972388.48702972, 10005.63449216748, (
                0.0, 1349.879785481521, 5611.217857956388, 9930.468650621562, 0.0)),
            "claims_lapse": (499328.831549495, 2281.392251658337, (
                0.0, 0.0, 1775.8314054268876, 600.0602206009496, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1966170.9501304831, 302500.0, (
                302500.0, 2577.5470616001335, 2912.778779552939, 2351.4152771649947, 0.0)),
            "claim_expenses": (89721.5817303488, 172.47597933638642, (
                27.901500000000002, 126.80262343974252, 166.81018259213977,
                145.51093531330483, 0.0)),
            "commissions": (681549.084755318, 388799.99999999994, (
                388799.99999999994, 1208.1533852272892, 0.0, 0.0, 0.0)),
            "net_cf": (-5576954.270024996, 637885.9315, (
                -637885.9315, 20615.02002703066, -28836.986839153982, -28155.987698594836,
                0.0)),
        },
        "result_pols": {
            "pols_if": (411.22851990752844, 1.0, (
                1.0, 0.7660621736030093, 0.6432241480918451, 0.38581721122643325,
                0.04328948790087525)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (371.32467391363076, 1.0, (
                1.0, 0.7251742475552205, 0.5633972043488044, 0.30053328231701637,
                0.029311323614445568)),
            "pols_minor": (16.541448730650007, 0.036824747907426486, (
                0.0, 0.020599447029525868, 0.035538422384106455, 0.03021559952947699,
                0.004164555675010704)),
            "pols_waived": (23.36239726324763, 0.056964526642502115, (
                0.0, 0.02028847901826293, 0.044288521358934366, 0.055068329379939884,
                0.009813608611418983)),
            "pols_death": (0.6070004119591748, 0.0021493660434165323, (
                3.517347032055973e-05, 0.00019538720154517518, 0.0006323408571086906,
                0.001821780443615841, 0.0)),
            "pols_lapse": (0.34971010013994946, 0.003916472861910719, (
                0.003916472861910719, 0.00013923189073880332, 0.000400244931283827,
                0.0002201664419562301, 0.0)),
            "pols_maturity": (0.04328948790087525, 0.04328948790087525, (
                0.0, 0.0, 0.0, 0.0, 0.04328948790087525)),
            "diag_gen": (0.1452859094501113, 0.0003088110431997399, (
                0.0, 0.00019195162586253678, 0.00028421835657758515, 0.0002505459612494173,
                0.0)),
            "diag_high": (0.004751614421060582, 8.702638161860686e-06, (
                0.0, 7.3494991884304635e-06, 8.612677472048035e-06, 6.7715124662004686e-06,
                0.0)),
            "diag_minor": (0.07913035786648928, 0.00015097036781042453, (
                0.0, 0.00014962598096713938, 0.00013769615473352895, 7.996836812499573e-05,
                0.0)),
            "diag_similar": (0.050235542439093187, 0.00018601000000000002, (
                0.00018601000000000002, 0.00010834573512839981, 5.924398982711338e-05,
                2.5858936467584978e-05, 0.0)),
            "similar_avail": (687.2691870702821, 1.0, (
                1.0, 0.9683505904431298, 0.9491175020111057, 0.9355752202051331,
                0.92290007022868)),
            "inc_rate": (6.254631538042951, 0.013170000000000003, (
                0.003382, 0.005563984004290453, 0.008626, 0.012280995073690078, 0.01317)),
            "mort_rate": (27.568337379999996, 0.26026582, (
                0.000422, 0.00171811, 0.00916224, 0.05103425, 0.26026582)),
            "lapse_rate": (6.818863476467338, 0.046, (
                0.046, 0.0022390009629164064, 0.008, 0.008, 0.008)),
            "av_pp": (4011495011.2776012, 9494761.757903427, (
                0.0, 6908742.101869028, 8873723.395975184, 5450968.960294537, 0.0)),
            "cv_pp": (1456014174.690287, 4747380.878951713, (
                0.0, 0.0, 4436861.697987592, 2725484.4801472686, 0.0)),
            "cv_std_pp": (3986800106.1797185, 9494761.757903427, (
                0.0, 6908742.101869028, 8873723.395975184, 5450968.960294537, 0.0)),
            "surr_chg_pp": (29835000.0, 702000.0, (
                702000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    3: {"rows": 721, "months": (0, 180, 360, 540, 720),
        "result_cf": {
            "pols_if": (301.5527136600997, 1.0, (
                1.0, 0.6045794167771075, 0.4270379420689633, 0.1926334703409136,
                0.00859362775659787)),
            "pols_healthy": (273.9676124477088, 1.0, (
                1.0, 0.5837318245984824, 0.3657110250313279, 0.12690578588004475,
                0.004158481654684642)),
            "pols_minor": (9.193582681994265, 0.02706427296193637, (
                0.0, 0.005585881645300683, 0.02105184293948679, 0.022877341124023294,
                0.0014482197943353635)),
            "pols_waived": (18.391518530396638, 0.04997378126776972, (
                0.0, 0.015261710533324369, 0.04027507409814856, 0.042850343336845564,
                0.0029869263075778664)),
            "premiums": (17555646.48255175, 62000.0, (
                62000.0, 36537.69778711455, 23979.29781419051, 9286.553874252219, 0.0)),
            "claims_diag_gen": (4594092.823287347, 12077.166115869872, (
                2753.2054622067503, 5692.819067251148, 12077.166115869872,
                7173.694262255624, 0.0)),
            "claims_diag_high": (144603.60748923084, 371.6051112575345, (
                100.72702910512498, 182.9834700187869, 371.6051112575345,
                224.17794569548823, 0.0)),
            "claims_diag_minor": (1285096.7054407806, 3687.519122044634, (
                362.61, 1449.7942572245236, 3687.519122044634, 2049.769909203695, 0.0)),
            "claims_diag_similar": (192180.63667944167, 412.89788270100496, (
                355.895, 402.3939890156388, 394.739551099189, 135.29621735962226, 0.0)),
            "claims_hosp": (639367.9864078313, 1690.6760201982695, (
                0.0, 635.2967626192509, 1557.9088091164954, 1218.212749050554, 0.0)),
            "claims_surgery": (1090720.6884151436, 2873.337071611592, (
                0.0, 1119.6474104990086, 2693.581025018135, 2001.6781767897123, 0.0)),
            "claims_treat": (1513564.1735950797, 4051.5535599605228, (
                0.0, 1713.7732343430805, 3887.111527416463, 2449.1223710926615, 0.0)),
            "claims_death": (10250615.469479052, 34315.66056514162, (
                0.0, 2713.2742350045314, 15190.595418782159, 34067.9023088332, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1436683.7801029338, 302500.0, (
                302500.0, 2034.2107376069432, 1933.800308045685, 1174.0307893809706, 0.0)),
            "claim_expenses": (76857.50856634835, 198.11320914420816, (
                25.685152311033754, 85.98346896545799, 191.94729757684513,
                135.06364577019633, 0.0)),
            "commissions": (951245.9286234069, 446399.99999999994, (
                446399.99999999994, 1096.1309336134364, 719.3789344257153,
                278.5966162275665, 0.0)),
            "net_cf": (-4619382.825534847, 690498.1226436228, (
                -690498.1226436228, 19411.390220952744, -18726.055406462212,
                -41620.99111740708, 0.0)),
        },
        "result_pols": {
            "pols_if": (301.5527136600997, 1.0, (
                1.0, 0.6045794167771075, 0.4270379420689633, 0.1926334703409136,
                0.00859362775659787)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (273.9676124477088, 1.0, (
                1.0, 0.5837318245984824, 0.3657110250313279, 0.12690578588004475,
                0.004158481654684642)),
            "pols_minor": (9.193582681994265, 0.02706427296193637, (
                0.0, 0.005585881645300683, 0.02105184293948679, 0.022877341124023294,
                0.0014482197943353635)),
            "pols_waived": (18.391518530396638, 0.04997378126776972, (
                0.0, 0.015261710533324369, 0.04027507409814856, 0.042850343336845564,
                0.0029869263075778664)),
            "pols_death": (0.5199062515914117, 0.001531080842876478, (
                9.347248056807168e-05, 0.00028890782403320525, 0.0008467401774259557,
                0.001531080842876478, 0.0)),
            "pols_lapse": (0.4715001206519917, 0.003915889464584916, (
                0.003915889464584916, 0.0008597635304805999, 0.00021169510004005252,
                3.072282035181898e-05, 0.0)),
            "pols_maturity": (0.00859362775659787, 0.00859362775659787, (
                0.0, 0.0, 0.0, 0.0, 0.00859362775659787)),
            "diag_gen": (0.15313642744291156, 0.00040257220386232906, (
                9.177351540689168e-05, 0.00018976063557503826, 0.00040257220386232906,
                0.00023912314207518746, 0.0)),
            "diag_high": (0.004820120249641028, 1.2386837041917817e-05, (
                3.3575676368374993e-06, 6.09944900062623e-06, 1.2386837041917817e-05,
                7.4725981898496074e-06, 0.0)),
            "diag_minor": (0.07139426141337671, 0.0002048621734469241, (
                2.0145e-05, 8.054412540136242e-05, 0.0002048621734469241,
                0.00011387610606687194, 0.0)),
            "diag_similar": (0.032030106113240274, 6.881631378350082e-05, (
                5.931583333333333e-05, 6.70656648359398e-05, 6.578992518319816e-05,
                2.2549369559937045e-05, 0.0)),
            "similar_avail": (693.1818095674489, 1.0, (
                1.0, 0.9844225388962318, 0.9625809233677447, 0.9392559754852314,
                0.9172290909029082)),
            "inc_rate": (12.620483125506123, 0.032076, (
                0.001343, 0.005519255384560495, 0.019206, 0.02991093097849012, 0.032076)),
            "mort_rate": (40.89262776, 0.33205248, (
                0.00110682, 0.00410852, 0.01817694, 0.08203944, 0.33205248)),
            "lapse_rate": (8.61440965942846, 0.046, (
                0.046, 0.017378920227435136, 0.00656580148416422, 0.0024805769613579394,
                0.008)),
            "av_pp": (11376221762.438126, 26687925.840086006, (
                0.0, 9391487.558650142, 17940090.506819632, 22250884.051836886,
                26687925.840086006)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_std_pp": (11347898754.141535, 26687925.840086006, (
                0.0, 9391487.558650142, 17940090.506819632, 22250884.051836886,
                26687925.840086006)),
            "surr_chg_pp": (34255000.0, 806000.0, (
                806000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    4: {"rows": 841, "months": (0, 210, 420, 630, 840),
        "result_cf": {
            "pols_if": (481.222032810236, 1.0, (
                1.0, 0.7687666060796888, 0.6394817587319508, 0.403656345346897,
                0.039553736387653415)),
            "pols_healthy": (439.2007296530892, 1.0, (
                1.0, 0.7392542990639012, 0.5690993206255553, 0.31729526018414744,
                0.02645961243698024)),
            "pols_minor": (17.81305945627715, 0.036454177142453185, (
                0.0, 0.015358170369122015, 0.033187958788820776, 0.03207868273452464,
                0.003935648472484775)),
            "pols_waived": (24.208243700869723, 0.054541826147357766, (
                0.0, 0.01415413664666569, 0.03719447931757463, 0.054282402428224935,
                0.0091584754781884)),
            "premiums": (12698530.636239145, 65000.0, (
                65000.0, 49049.810513146505, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (7023194.075226795, 14029.350749436402, (
                0.0, 7163.212348539565, 11416.728640654972, 12689.18836408762, 0.0)),
            "claims_diag_high": (241063.14821029233, 395.417886402161, (
                0.0, 323.3877419486308, 368.2815690533862, 342.95103686723303, 0.0)),
            "claims_diag_minor": (2366839.152064523, 4238.6758603912895, (
                0.0, 3964.490842428703, 3966.1934425931404, 2428.8414603583255, 0.0)),
            "claims_diag_similar": (578533.9341319809, 1458.7354507962434, (
                473.18750000000006, 1368.25546850818, 615.2949022744983, 255.83355653093088,
                0.0)),
            "claims_hosp": (1280446.1214245614, 2424.387231314256, (
                0.0, 1291.0399661673957, 2106.772562964972, 2274.200808794944, 0.0)),
            "claims_surgery": (2103089.3116996605, 3913.232593161002, (
                0.0, 2217.3637414216205, 3447.8300726127904, 3637.877500628697, 0.0)),
            "claims_treat": (2556988.1946410183, 4448.227062263934, (
                0.0, 3203.485125821081, 4136.902698833418, 3943.444073888499, 0.0)),
            "claims_death": (1819650.517165299, 6269.751534060761, (
                0.0, 1210.5426605744722, 4189.269559870139, 3931.1540679595482, 0.0)),
            "claims_lapse": (750739.6321092295, 3063.7116685690767, (
                0.0, 0.0, 2136.3870261659476, 331.01751844658486, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2447763.645603852, 302500.0, (
                302500.0, 2691.1471088119183, 3197.232221015605, 2825.9256027748015, 0.0)),
            "claim_expenses": (91720.39320931624, 161.29195089888947, (
                14.195625000000003, 106.92802702539447, 145.84731752789148,
                147.37724816423284, 0.0)),
            "commissions": (826059.283653909, 467999.99999999994, (
                467999.99999999994, 1471.494315394395, 0.0, 0.0, 0.0)),
            "net_cf": (-9387556.772901293, 705987.3831249999, (
                -705987.3831249999, 24038.46316650515, -35726.74001356676,
                -32807.81123850142, 0.0)),
        },
        "result_pols": {
            "pols_if": (481.222032810236, 1.0, (
                1.0, 0.7687666060796888, 0.6394817587319508, 0.403656345346897,
                0.039553736387653415)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (439.2007296530892, 1.0, (
                1.0, 0.7392542990639012, 0.5690993206255553, 0.31729526018414744,
                0.02645961243698024)),
            "pols_minor": (17.81305945627715, 0.036454177142453185, (
                0.0, 0.015358170369122015, 0.033187958788820776, 0.03207868273452464,
                0.003935648472484775)),
            "pols_waived": (24.208243700869723, 0.054541826147357766, (
                0.0, 0.01415413664666569, 0.03719447931757463, 0.054282402428224935,
                0.0091584754781884)),
            "pols_death": (0.5650728255619762, 0.001966232693412505, (
                1.9548768378618853e-05, 0.00011299132418119587, 0.00039478945893223704,
                0.0013827858505282113, 0.0)),
            "pols_lapse": (0.3953734380503685, 0.003916534057784321, (
                0.003916534057784321, 9.413408898329128e-05, 0.0004026587767038081,
                0.00023287122960432836, 0.0)),
            "pols_maturity": (0.039553736387653415, 0.039553736387653415, (
                0.0, 0.0, 0.0, 0.0, 0.039553736387653415)),
            "diag_gen": (0.14098776749495412, 0.00028058701498872803, (
                0.0, 0.0001432642469707913, 0.00022833457281309943, 0.0002537837672817524,
                0.0)),
            "diag_high": (0.00485849175051945, 7.90835772804322e-06, (
                0.0, 6.467754838972616e-06, 7.365631381067723e-06, 6.85902073734466e-06,
                0.0)),
            "diag_minor": (0.07926845098361515, 0.00014128919534637632, (
                0.0, 0.00013214969474762344, 0.00013220644808643802, 8.096138201194419e-05,
                0.0)),
            "diag_similar": (0.05898358140783368, 0.00014587354507962434, (
                9.463750000000002e-05, 0.000136825546850818, 6.152949022744983e-05,
                2.558335565309309e-05, 0.0)),
            "similar_avail": (795.464600662041, 1.0, (
                1.0, 0.9677018470792256, 0.9396354024027491, 0.9225856686564651,
                0.9081809903790506)),
            "inc_rate": (6.475717466081848, 0.013170000000000003, (
                0.001005, 0.0044229477909748785, 0.007336048936587047, 0.011776662429856017,
                0.01317)),
            "mort_rate": (27.60448678, 0.26026582, (
                0.00023456, 0.00076613, 0.0051851, 0.03626571, 0.26026582)),
            "lapse_rate": (7.778863476467339, 0.046, (
                0.046, 0.0014963291626231198, 0.008, 0.008, 0.008)),
            "av_pp": (5203692704.451235, 12285284.077880966, (
                0.0, 10713589.466685195, 10611401.761335272, 2842923.2671551304, 0.0)),
            "cv_pp": (1866792859.6598704, 6142642.038940483, (
                0.0, 0.0, 5305700.880667636, 1421461.6335775652, 0.0)),
            "cv_std_pp": (5173782377.938485, 12285284.077880966, (
                0.0, 10713589.466685195, 10611401.761335272, 2842923.2671551304, 0.0)),
            "surr_chg_pp": (35912500.0, 845000.0, (
                845000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 1021, "months": (0, 255, 510, 765, 1020),
        "result_cf": {
            "pols_if": (539.831312822274, 1.0, (
                1.0, 0.7601342958959668, 0.6011741859500496, 0.3196882067861946,
                0.008288259306859683)),
            "pols_healthy": (508.6248462791044, 1.0, (
                1.0, 0.7554586219805738, 0.5713181372234979, 0.2366493987438771,
                0.0038620348135137853)),
            "pols_minor": (10.069826786887514, 0.028902828505045348, (
                0.0, 0.0007688009556587224, 0.008554796833738844, 0.028833012846892207,
                0.00135046156824941)),
            "pols_waived": (21.136639756281983, 0.05422995328855839, (
                0.0, 0.003906872959734329, 0.02130125189281279, 0.05420579519542523,
                0.003075762925096486)),
            "premiums": (7685849.462463701, 39000.0, (
                39000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (5008609.078054957, 13063.55328497249, (
                0.0, 1464.4940722855092, 6518.001233387965, 11037.755445455417, 0.0)),
            "claims_diag_high": (162115.85360437678, 401.95548569146115, (
                0.0, 63.064338041002785, 204.87869373953396, 343.85530982727147, 0.0)),
            "claims_diag_minor": (1365622.16901959, 3983.6811144755766, (
                0.0, 172.19843704158396, 1779.7860378339517, 3289.658387258084, 0.0)),
            "claims_diag_similar": (233318.1812814106, 423.86103555380333, (
                41.51234756069572, 211.3235754027989, 397.66734731823846, 233.2322542462206,
                0.0)),
            "claims_hosp": (703603.0309357143, 1824.369720951562, (
                0.0, 138.11303898872376, 809.5969219464424, 1735.8325471376775, 0.0)),
            "claims_surgery": (1195981.5064996814, 3101.744032678006, (
                0.0, 243.8371276956616, 1412.7458931182675, 2910.094718668647, 0.0)),
            "claims_treat": (1639392.097746656, 4375.197179846476, (
                0.0, 371.5550931306895, 2090.231070787849, 3828.9661141656943, 0.0)),
            "claims_death": (3795910.509772576, 12604.009173469336, (
                0.0, 730.7928092366799, 4925.842410215103, 10738.620473837263, 0.0)),
            "claims_lapse": (1249425.6129842894, 2809.622969299627, (
                0.0, 2561.52816233414, 2700.8853790125636, 712.5107579386444, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2945250.1106597325, 302500.0, (
                302500.0, 2880.2749228301527, 3452.6101794769293, 2782.770848912921, 0.0)),
            "claim_expenses": (84857.54998134299, 214.01949322349589, (
                2.0756173780347864, 21.768423993100814, 103.75146260333321,
                196.1648225683885, 0.0)),
            "commissions": (497636.82645327086, 280800.0, (
                280800.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-11195873.064529896, 544343.5879649387, (
                -544343.5879649387, -8858.950000980043, -24395.99662944018,
                -37809.46168001623, 0.0)),
        },
        "result_pols": {
            "pols_if": (539.831312822274, 1.0, (
                1.0, 0.7601342958959668, 0.6011741859500496, 0.3196882067861946,
                0.008288259306859683)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (508.6248462791044, 1.0, (
                1.0, 0.7554586219805738, 0.5713181372234979, 0.2366493987438771,
                0.0038620348135137853)),
            "pols_minor": (10.069826786887514, 0.028902828505045348, (
                0.0, 0.0007688009556587224, 0.008554796833738844, 0.028833012846892207,
                0.00135046156824941)),
            "pols_waived": (21.136639756281983, 0.05422995328855839, (
                0.0, 0.003906872959734329, 0.02130125189281279, 0.05420579519542523,
                0.003075762925096486)),
            "pols_death": (0.5556011142425045, 0.0015852673809417651, (
                3.005246683163154e-05, 7.217138197925466e-05, 0.00035353279237599304,
                0.001331991784066968, 0.0)),
            "pols_lapse": (0.4361106264506369, 0.003916492918887383, (
                0.003916492918887383, 0.0005059410139722992, 0.00038769066097187917,
                0.00017675612578837562, 0.0)),
            "pols_maturity": (0.008288259306859683, 0.008288259306859683, (
                0.0, 0.0, 0.0, 0.0, 0.008288259306859683)),
            "diag_gen": (0.16701420438584114, 0.0004354517761657497, (
                0.0, 4.881646907618364e-05, 0.00021726670777959882, 0.00036792518151518056,
                0.0)),
            "diag_high": (0.0054078996835242865, 1.3398516189715371e-05, (
                0.0, 2.1021446013667594e-06, 6.829289791317798e-06, 1.146184366090905e-05,
                0.0)),
            "diag_minor": (0.07587462805580528, 0.00022131561747086538, (
                0.0, 9.566579835643553e-06, 9.88770021018862e-05, 0.00018275879929211577,
                0.0)),
            "diag_similar": (0.03896760338161467, 7.064350592563389e-05, (
                1.3837449186898575e-05, 3.522059590046648e-05, 6.627789121970641e-05,
                3.88720423743701e-05, 0.0)),
            "similar_avail": (986.082558879471, 1.0, (
                1.0, 0.9934986090046459, 0.9724511992480387, 0.939441258039569,
                0.9091551167039104)),
            "inc_rate": (12.774201410058522, 0.032076, (
                0.00018449932249198098, 0.0009265810544002288, 0.006572210157507593,
                0.025886367364032537, 0.032076)),
            "mort_rate": (41.06470584000001, 0.33205248, (
                0.00036057, 0.00083324, 0.00498291, 0.04076323, 0.33205248)),
            "lapse_rate": (9.21886347646734, 0.046, (
                0.046, 0.008, 0.008, 0.008, 0.008)),
            "av_pp": (8038579781.65206, 14085622.894834429, (
                0.0, 10125797.638830625, 13933198.041148946, 8062077.110602779, 0.0)),
            "cv_pp": (3472653763.5962954, 7042811.4474172145, (
                0.0, 5062898.819415312, 6966599.020574473, 4031038.5553013897, 0.0)),
            "cv_std_pp": (8020557457.192114, 14085622.894834429, (
                0.0, 10125797.638830625, 13933198.041148946, 8062077.110602779, 0.0)),
            "surr_chg_pp": (21547500.0, 507000.0, (
                507000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    6: {"rows": 421, "months": (0, 105, 210, 315, 420),
        "result_cf": {
            "pols_if": (191.54885313998972, 1.0, (
                1.0, 0.7342936615913453, 0.45370810757811497, 0.16088507817448444,
                0.015247140766548914)),
            "pols_healthy": (163.29766277724698, 1.0, (
                1.0, 0.6516694105444149, 0.3409768239030954, 0.09958967660278627,
                0.007738955996403622)),
            "pols_minor": (10.26296845291455, 0.0420411989236184, (
                0.0, 0.031122222395937787, 0.041321905235404036, 0.021168251194870827,
                0.0024142979099421613)),
            "pols_waived": (17.988221909828155, 0.07182437156902868, (
                0.0, 0.05150202865099275, 0.07140937843961552, 0.04012715037682736,
                0.005093886860203131)),
            "premiums": (31770908.577557802, 331000.0, (
                331000.0, 226004.0305032567, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (10054728.751769468, 41082.20096229946, (
                0.0, 39563.32771771225, 29263.383185976865, 10337.347296761056, 0.0)),
            "claims_diag_high": (311792.3648247029, 1264.3526639753857, (
                0.0, 1222.9776728813677, 914.480724561777, 323.042103023783, 0.0)),
            "claims_diag_minor": (3072195.8388963277, 12960.51212863124, (
                0.0, 12353.550468661551, 8802.11699456147, 2874.994620039875, 0.0)),
            "claims_diag_similar": (254385.2048615581, 1307.8584006312694, (
                667.0312316994612, 1099.8599892243803, 526.4486813756971, 205.9970118312622,
                0.0)),
            "claims_hosp": (1317490.4071744466, 5061.531995792869, (
                0.0, 4954.442935587991, 4385.795002449705, 1827.3596473049815, 0.0)),
            "claims_surgery": (2299334.769300595, 8866.636917977752, (
                0.0, 8771.38804611252, 7429.109911475746, 2983.6844622274484, 0.0)),
            "claims_treat": (3426445.9785252837, 13968.989681569981, (
                0.0, 13876.512867927562, 10247.54651866366, 3561.4346817003006, 0.0)),
            "claims_death": (11943548.45765103, 59166.8457501285, (
                0.0, 43347.476212887916, 51643.79131894667, 17243.110761788404, 0.0)),
            "claims_lapse": (492861.3653286096, 5681.1289468013365, (
                0.0, 0.0, 2426.896033968892, 302.91390856108603, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (894635.5440325789, 302500.0, (
                302500.0, 2150.8551425350074, 1588.2522111357227, 673.0700103661143, 0.0)),
            "claim_expenses": (95156.61032309057, 364.8811637990535, (
                20.010936950983833, 357.35287051987905, 297.9943525885967,
                120.22657852916726, 0.0)),
            "commissions": (3220525.5700887423, 2383199.9999999995, (
                2383199.9999999995, 6780.120915097701, 0.0, 0.0, 0.0)),
            "net_cf": (-5612192.285218626, 2355387.04216865, (
                -2355387.04216865, 91526.16566410859, -117525.8149357048,
                -40453.18108213348, 0.0)),
        },
        "result_pols": {
            "pols_if": (191.54885313998972, 1.0, (
                1.0, 0.7342936615913453, 0.45370810757811497, 0.16088507817448444,
                0.015247140766548914)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (163.29766277724698, 1.0, (
                1.0, 0.6516694105444149, 0.3409768239030954, 0.09958967660278627,
                0.007738955996403622)),
            "pols_minor": (10.26296845291455, 0.0420411989236184, (
                0.0, 0.031122222395937787, 0.041321905235404036, 0.021168251194870827,
                0.0024142979099421613)),
            "pols_waived": (17.988221909828155, 0.07182437156902868, (
                0.0, 0.05150202865099275, 0.07140937843961552, 0.04012715037682736,
                0.005093886860203131)),
            "pols_death": (0.8146370594668839, 0.002881780282028696, (
                0.0009205254145355779, 0.0018775860657748384, 0.0027029890932812294,
                0.002265180471239976, 0.0)),
            "pols_lapse": (0.17011579976656793, 0.00391300528308118, (
                0.00391300528308118, 8.68399996489096e-05, 0.00025404306472513966,
                7.958594938218421e-05, 0.0)),
            "pols_maturity": (0.015247140766548914, 0.015247140766548914, (
                0.0, 0.0, 0.0, 0.0, 0.015247140766548914)),
            "diag_gen": (0.20412826078397941, 0.0008216440192459892, (
                0.0, 0.000791266554354245, 0.0005852676637195373, 0.0002067469459352211,
                0.0)),
            "diag_high": (0.006328478922405204, 2.528705327950771e-05, (
                0.0, 2.4459553457627355e-05, 1.828961449123554e-05, 6.4608420604756595e-06,
                0.0)),
            "diag_minor": (0.10400153838426732, 0.0004320170709543747, (
                0.0, 0.0004117850156220517, 0.00029340389981871566, 9.583315400132916e-05,
                0.0)),
            "diag_similar": (0.02621739783490469, 0.00013340624633989223, (
                0.00013340624633989223, 0.00010998599892243802, 5.264486813756971e-05,
                2.059970118312622e-05, 0.0)),
            "similar_avail": (408.9613360254942, 1.0, (
                1.0, 0.9844194828865257, 0.9708921233241824, 0.9580235646717982,
                0.9446723875936599)),
            "inc_rate": (11.099723083781205, 0.032076, (
                0.012806999648629655, 0.021480765009173463, 0.02868268254131158, 0.032076,
                0.032076)),
            "mort_rate": (39.71230836, 0.33205248, (
                0.01099055, 0.02461052, 0.060889, 0.14707316, 0.33205248)),
            "lapse_rate": (3.9784655027412397, 0.046, (
                0.046, 0.001530209416564989, 0.008, 0.008, 0.008)),
            "av_pp": (5342521794.035518, 26364070.461561747, (
                0.0, 23086811.83943457, 19106178.21112068, 7612245.903016019, 0.0)),
            "cv_pp": (1871547871.695634, 13182035.230780873, (
                0.0, 0.0, 9553089.10556034, 3806122.9515080093, 0.0)),
            "cv_std_pp": (5209820034.448444, 26364070.461561747, (
                0.0, 23086811.83943457, 19106178.21112068, 7612245.903016019, 0.0)),
            "surr_chg_pp": (156238500.00000003, 3676200.0, (
                3676200.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    7: {"rows": 541, "months": (0, 135, 270, 405, 540),
        "result_cf": {
            "pols_if": (265.275845125514, 1.0, (
                1.0, 0.6739696312603218, 0.5088556420283297, 0.28875407025127026,
                0.045410309828084375)),
            "pols_healthy": (240.45999760009383, 1.0, (
                1.0, 0.6332991029388321, 0.44108470761323454, 0.22754898124583142,
                0.032526125789664385)),
            "pols_minor": (8.793448152122227, 0.02450715477022588, (
                0.0, 0.01670250750433809, 0.024312502502124914, 0.01930713503072728,
                0.0038067971780114166)),
            "pols_waived": (16.02239937329804, 0.047519654767342615, (
                0.0, 0.023968020817151655, 0.043458431912970254, 0.04189795397471156,
                0.009077386860408572)),
            "premiums": (12959289.867120914, 52000.0, (
                52000.0, 33800.08374304485, 24200.65492599869, 12836.518046381052, 0.0)),
            "claims_diag_gen": (3541618.8446187545, 8969.903160882637, (
                0.0, 7734.729622242291, 8764.739928209327, 5850.211649445681, 0.0)),
            "claims_diag_high": (106044.9277866011, 284.029267604262, (
                0.0, 246.32896886121952, 244.82513765947843, 158.11382836339683, 0.0)),
            "claims_diag_minor": (1002076.0885720726, 3563.3991513434307, (
                0.0, 2677.7790429690476, 1976.475220459838, 1136.5391238864636, 0.0)),
            "claims_diag_similar": (146748.14209425513, 790.1091341577752, (
                438.1637403378731, 404.77226502769304, 232.88867068036637,
                124.64050235906483, 0.0)),
            "claims_hosp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_surgery": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_treat": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (8487883.062039614, 41806.68110130582, (
                0.0, 2073.1844981373133, 10399.861248192896, 31654.45710502236, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1223201.569594895, 302500.0, (
                302500.0, 2094.9913103682543, 1966.701194838516, 1387.6303546334977, 0.0)),
            "claim_expenses": (63115.859216152596, 151.4826488941577, (
                21.908187016893656, 135.7711389604458, 150.73516589088234,
                109.81964413716268, 0.0)),
            "commissions": (744885.1151293364, 374399.99999999994, (
                374399.99999999994, 1014.0025122913455, 726.0196477799607,
                385.09554139143154, 0.0)),
            "net_cf": (-2356283.7419307656, 625360.0719273547, (
                -625360.0719273547, 17418.52438418724, -261.5912877125747,
                -27969.989702858005, 0.0)),
        },
        "result_pols": {
            "pols_if": (265.275845125514, 1.0, (
                1.0, 0.6739696312603218, 0.5088556420283297, 0.28875407025127026,
                0.045410309828084375)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (240.45999760009383, 1.0, (
                1.0, 0.6332991029388321, 0.44108470761323454, 0.22754898124583142,
                0.032526125789664385)),
            "pols_minor": (8.793448152122227, 0.02450715477022588, (
                0.0, 0.01670250750433809, 0.024312502502124914, 0.01930713503072728,
                0.0038067971780114166)),
            "pols_waived": (16.02239937329804, 0.047519654767342615, (
                0.0, 0.023968020817151655, 0.043458431912970254, 0.04189795397471156,
                0.009077386860408572)),
            "pols_death": (0.571125665800943, 0.002137501406654002, (
                0.00014328870350388545, 0.0004286936618528488, 0.0010089261211602546,
                0.0018892476479385877, 0.0)),
            "pols_lapse": (0.38346402437097377, 0.003916049416639957, (
                0.003916049416639957, 0.0009637091385351095, 0.0002632294116217916,
                5.326133137248509e-05, 0.0)),
            "pols_maturity": (0.045410309828084375, 0.045410309828084375, (
                0.0, 0.0, 0.0, 0.0, 0.045410309828084375)),
            "diag_gen": (0.1191785916664192, 0.00029899677202942124, (
                0.0, 0.0002578243207414097, 0.0002921579976069776, 0.00019500705498152272,
                0.0)),
            "diag_high": (0.0035778910907361752, 9.735394440529732e-06, (
                0.0, 8.210965628707317e-06, 8.160837921982615e-06, 5.2704609454465616e-06,
                0.0)),
            "diag_minor": (0.0565717085159933, 0.00020382855682497862, (
                0.0, 0.0001487655023871693, 0.00010980417891443545, 6.314106243813687e-05,
                0.0)),
            "diag_similar": (0.025314349868988964, 0.00014605458011262437, (
                0.00014605458011262437, 6.746204417128218e-05, 3.881477844672773e-05,
                2.0773417059844138e-05, 0.0)),
            "similar_avail": (526.8761367858075, 1.0, (
                1.0, 0.9845615521079696, 0.9723014970088449, 0.9629819433174875,
                0.9530639825461872)),
            "inc_rate": (5.457616161968231, 0.013170000000000003, (
                0.005563984004290453, 0.007577599828438667, 0.010518644408855686,
                0.01280692563774574, 0.01317)),
            "mort_rate": (27.41577562, 0.26026582, (
                0.00171811, 0.00580733, 0.02045116, 0.07161415, 0.26026582)),
            "lapse_rate": (6.499771897903167, 0.046, (
                0.046, 0.017663158812165004, 0.006782329983125268, 0.002604290687140218,
                0.008)),
            "av_pp": (5958287012.834644, 25114052.680543162, (
                0.0, 4836051.200703182, 10307852.111345043, 16755059.687151892,
                25114052.680543162)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_std_pp": (5934616026.107946, 25114052.680543162, (
                0.0, 4836051.200703182, 10307852.111345043, 16755059.687151892,
                25114052.680543162)),
            "surr_chg_pp": (28730000.0, 676000.0, (
                676000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    8: {"rows": 661, "months": (0, 165, 330, 495, 660),
        "result_cf": {
            "pols_if": (329.1668853760193, 1.0, (
                1.0, 0.7438583378502787, 0.5582260180385679, 0.22943882317778536,
                0.010878827552288632)),
            "pols_healthy": (293.86124097308806, 1.0, (
                1.0, 0.7113532313515352, 0.4654305723364683, 0.14720996019200752,
                0.0051272896561351455)),
            "pols_minor": (12.208518336359198, 0.03748111417887187, (
                0.0, 0.010390219983736034, 0.033461501894252635, 0.028229878100627964,
                0.0017782033459720196)),
            "pols_waived": (23.097126066572045, 0.06766437720180192, (
                0.0, 0.02211488651500742, 0.059333943807846894, 0.053998984885149856,
                0.003973334550181467)),
            "premiums": (6354577.295369681, 34000.0, (
                34000.0, 24539.27734539922, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag_high": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag_minor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag_similar": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_hosp": (838186.0499582293, 2366.06030154735, (
                0.0, 1049.557529164831, 2344.039119657899, 1484.3787704239276, 0.0)),
            "claims_surgery": (1433983.4996508793, 4039.2129719118225, (
                0.0, 1861.4851379824947, 4027.7238302567575, 2428.1788870458868, 0.0)),
            "claims_treat": (2009892.2102313424, 5798.987105362568, (
                0.0, 2896.6452986401514, 5766.405789918053, 2918.2861681279883, 0.0)),
            "claims_death": (3503443.7905692835, 11558.735228939448, (
                0.0, 2294.973768041405, 9337.893758584656, 9270.635765284242, 0.0)),
            "claims_lapse": (252724.5061680433, 1570.1397675684684, (
                0.0, 0.0, 1160.8688893435622, 268.60507091098003, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1511174.3752777935, 302500.0, (
                302500.0, 2405.650194903652, 2382.071102748114, 1291.855555971646, 0.0)),
            "claim_expenses": (94686.34827541659, 266.7359134594186, (
                0.0, 122.02057516502728, 263.54964152325164, 159.51191148913014, 0.0)),
            "commissions": (423471.6396880401, 244799.99999999997, (
                244799.99999999997, 736.1783203619766, 0.0, 0.0, 0.0)),
            "net_cf": (-3712985.124449347, 513300.0, (
                -513300.0, 13172.766521139683, -25282.55213203229, -17821.4521292538, 0.0)),
        },
        "result_pols": {
            "pols_if": (329.1668853760193, 1.0, (
                1.0, 0.7438583378502787, 0.5582260180385679, 0.22943882317778536,
                0.010878827552288632)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (293.86124097308806, 1.0, (
                1.0, 0.7113532313515352, 0.4654305723364683, 0.14720996019200752,
                0.0051272896561351455)),
            "pols_minor": (12.208518336359198, 0.03748111417887187, (
                0.0, 0.010390219983736034, 0.033461501894252635, 0.028229878100627964,
                0.0017782033459720196)),
            "pols_waived": (23.097126066572045, 0.06766437720180192, (
                0.0, 0.02211488651500742, 0.059333943807846894, 0.053998984885149856,
                0.003973334550181467)),
            "pols_death": (0.6924612898275103, 0.002077463060866059, (
                0.000137917068067539, 0.00047018778435394914, 0.0013384651136197458,
                0.0020062412919352366, 0.0)),
            "pols_lapse": (0.2966598826202012, 0.003916070455244369, (
                0.003916070455244369, 0.00020163447770969237, 0.00033279078773934686,
                0.00011625666203018557, 0.0)),
            "pols_maturity": (0.010878827552288632, 0.010878827552288632, (
                0.0, 0.0, 0.0, 0.0, 0.010878827552288632)),
            "diag_gen": (0.2017195438890947, 0.0005766456734151367, (
                0.0, 0.00029164739236757953, 0.0005578169560633569, 0.00028402620123079314,
                0.0)),
            "diag_high": (0.006303116545594718, 1.7742943797388814e-05, (
                0.0, 9.060052129762087e-06, 1.7216572718004842e-05, 8.875818788462286e-06,
                0.0)),
            "diag_minor": (0.0964710447978827, 0.0002938216072596989, (
                0.0, 0.00013774504689574346, 0.0002825281953162125, 0.00013395484786591844,
                0.0)),
            "diag_similar": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "similar_avail": (661.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "inc_rate": (12.521580441292413, 0.032076, (
                0.0021887167473202194, 0.007171779333669633, 0.020694048897116107,
                0.030331925840525034, 0.032076)),
            "mort_rate": (40.814444040000005, 0.33205248, (
                0.00165375, 0.00549254, 0.02224541, 0.09054338, 0.33205248)),
            "lapse_rate": (6.338863476467338, 0.046, (
                0.046, 0.003350282435953066, 0.008, 0.008, 0.008)),
            "av_pp": (2924975840.6238856, 7237370.435723978, (
                0.0, 4880972.761116629, 6976568.655817446, 4620897.696877583,
                533074.9978971467)),
            "cv_pp": (1040033725.5698831, 3618685.217861989, (
                0.0, 0.0, 3488284.327908723, 2310448.8484387915, 266537.49894857337)),
            "cv_std_pp": (2909270955.0727286, 7237370.435723978, (
                0.0, 4880972.761116629, 6976568.655817446, 4620897.696877583,
                533074.9978971467)),
            "surr_chg_pp": (18785000.000000004, 442000.0, (
                442000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    9: {"rows": 601, "months": (0, 150, 300, 450, 600),
        "result_cf": {
            "pols_if": (336.4404199705986, 1.0, (
                1.0, 0.7612664091843478, 0.6322652998879463, 0.3533877418666504,
                0.04647117224045111)),
            "pols_healthy": (305.18584993121834, 1.0, (
                1.0, 0.718862690576386, 0.5538668263603015, 0.28079659529898565,
                0.03329794237775439)),
            "pols_minor": (12.539072933510393, 0.032989624974936925, (
                0.0, 0.01996738252434278, 0.03260294236402316, 0.02559218524104907,
                0.004213069248288398)),
            "pols_waived": (18.71549710586988, 0.05209695098591616, (
                0.0, 0.022436336083619102, 0.04579553116362169, 0.046998961326615685,
                0.008960160614408323)),
            "premiums": (37305481.11231999, 194000.0, (
                194000.0, 147685.6833817635, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (14230663.979794078, 34546.372508912566, (
                0.0, 24431.950786088513, 34010.24195737595, 23867.485803780153, 0.0)),
            "claims_diag_high": (437659.5331076938, 973.2307554176033, (
                0.0, 819.8641203385408, 971.7211987821697, 645.06718388595, 0.0)),
            "claims_diag_minor": (4218743.402610723, 11521.271474372708, (
                0.0, 9666.097973785005, 8257.37503022956, 4610.092444107722, 0.0)),
            "claims_diag_similar": (703518.7510732221, 3556.0999999999995, (
                3556.0999999999995, 1546.7274130956573, 1036.0228037225502,
                496.99571679871076, 0.0)),
            "claims_hosp": (2198648.0194601007, 5230.6395148312595, (
                0.0, 3780.8417242490164, 5175.410323661024, 4040.895246125281, 0.0)),
            "claims_surgery": (3692226.5926219956, 8645.268448071703, (
                0.0, 6499.99753086215, 8593.98497915928, 6526.60152355297, 0.0)),
            "claims_treat": (4884714.839212416, 10982.118637541349, (
                0.0, 9443.192197144646, 10954.617638708318, 7410.326685001165, 0.0)),
            "claims_death": (10132541.689995186, 37637.102728471735, (
                0.0, 6136.588794048, 28074.524585219187, 33197.63361819015, 0.0)),
            "claims_lapse": (3294661.3314876724, 14268.594932171894, (
                0.0, 4782.651242216639, 11704.017325483217, 3773.603633201801, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1538789.8102586009, 302500.0, (
                302500.0, 2413.674692310356, 2593.2456027205135, 1838.2215142480352, 0.0)),
            "claim_expenses": (77970.19018827484, 177.8766385803715, (
                26.670749999999998, 138.1515957222694, 177.56077376948218,
                132.30979659008975, 0.0)),
            "commissions": (2447642.9651144454, 1396799.9999999998, (
                1396799.9999999998, 4430.570501452905, 0.0, 0.0, 0.0)),
            "net_cf": (-10552299.99260442, 1508882.7707499997, (
                -1508882.7707499997, 73595.3748104498, -111548.72221883126,
                -86539.23316548204, 0.0)),
        },
        "result_pols": {
            "pols_if": (336.4404199705986, 1.0, (
                1.0, 0.7612664091843478, 0.6322652998879463, 0.3533877418666504,
                0.04647117224045111)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (305.18584993121834, 1.0, (
                1.0, 0.718862690576386, 0.5538668263603015, 0.28079659529898565,
                0.03329794237775439)),
            "pols_minor": (12.539072933510393, 0.032989624974936925, (
                0.0, 0.01996738252434278, 0.03260294236402316, 0.02559218524104907,
                0.004213069248288398)),
            "pols_waived": (18.71549710586988, 0.05209695098591616, (
                0.0, 0.022436336083619102, 0.04579553116362169, 0.046998961326615685,
                0.008960160614408323)),
            "pols_death": (0.6378941564238095, 0.002323635666718346, (
                8.542679279255339e-05, 0.0003340682694362649, 0.0010131802199924921,
                0.0020680438612793867, 0.0)),
            "pols_lapse": (0.3156346713357369, 0.003916276039214099, (
                0.003916276039214099, 0.00026036159133787604, 0.00042238574023341536,
                0.0002350763285810981, 0.0)),
            "pols_maturity": (0.04647117224045111, 0.04647117224045111, (
                0.0, 0.0, 0.0, 0.0, 0.04647117224045111)),
            "diag_gen": (0.14230663979794075, 0.00034546372508912563, (
                0.0, 0.00024431950786088513, 0.0003401024195737595, 0.00023867485803780153,
                0.0)),
            "diag_high": (0.004376595331076937, 9.732307554176033e-06, (
                0.0, 8.198641203385408e-06, 9.717211987821698e-06, 6.4506718388595e-06,
                0.0)),
            "diag_minor": (0.07031239004351204, 0.00019202119123954512, (
                0.0, 0.00016110163289641675, 0.00013762291717049266, 7.683487406846204e-05,
                0.0)),
            "diag_similar": (0.03517593755366111, 0.00017780499999999998, (
                0.00017780499999999998, 7.733637065478286e-05, 5.180114018612751e-05,
                2.484978583993554e-05, 0.0)),
            "similar_avail": (581.3570968604295, 1.0, (
                1.0, 0.9793386180738027, 0.96505475669002, 0.954508787867689,
                0.9436259069440956)),
            "inc_rate": (5.769452986901056, 0.013170000000000003, (
                0.004962, 0.006656621743560605, 0.009939061927566405, 0.012629159385746833,
                0.01317)),
            "mort_rate": (27.4919665, 0.26026582, (
                0.00102464, 0.00369908, 0.0162553, 0.06399171, 0.26026582)),
            "lapse_rate": (5.858863476467337, 0.046, (
                0.046, 0.004098217378547205, 0.008, 0.008, 0.008)),
            "av_pp": (9785062872.352634, 30190955.234210115, (
                0.0, 18369265.672562677, 27709309.786394395, 16052673.852696998, 0.0)),
            "cv_pp": (9698125826.669243, 30190955.234210115, (
                0.0, 18369265.672562677, 27709309.786394395, 16052673.852696998, 0.0)),
            "cv_std_pp": (9698125826.669243, 30190955.234210115, (
                0.0, 18369265.672562677, 27709309.786394395, 16052673.852696998, 0.0)),
            "surr_chg_pp": (107185000.00000001, 2522000.0, (
                2522000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 781, "months": (0, 195, 390, 585, 780),
        "result_cf": {
            "pols_if": (383.4181566711995, 1.0, (
                1.0, 0.6945982169380909, 0.5668185575568024, 0.2556374416765179,
                0.009484291167023096)),
            "pols_healthy": (350.1976563672731, 1.0, (
                1.0, 0.678220229663588, 0.5022374897190458, 0.17188968146303618,
                0.004442371843799955)),
            "pols_minor": (11.166708678131407, 0.03304133222161621, (
                0.0, 0.004116291206526085, 0.02271296663678965, 0.02893767407647561,
                0.0015500209206046115)),
            "pols_waived": (22.053791625794943, 0.06050550201710428, (
                0.0, 0.012261696067976868, 0.041868101200967005, 0.05481008613700612,
                0.0034918984026185303)),
            "premiums": (5932299.339594564, 23000.0, (
                23000.0, 15693.739980012624, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (1826501.3847821886, 5005.494496765282, (
                0.0, 1620.2594432351302, 4304.020952282528, 3117.709553426594, 0.0)),
            "claims_diag_high": (57587.06761240115, 154.0152152850856, (
                0.0, 54.229995026312416, 131.823000069909, 97.42842354458105, 0.0)),
            "claims_diag_minor": (511465.94222799316, 1527.4325299278123, (
                0.0, 353.7481061125067, 1312.3564654218903, 899.9370520726537, 0.0)),
            "claims_diag_similar": (265972.7891005386, 568.81003299737, (
                153.32445193074477, 499.31337905731124, 552.0864380704077,
                203.46388029590514, 0.0)),
            "claims_hosp": (255759.12926455098, 692.2473518129171, (
                0.0, 172.22741585884611, 568.0000978237142, 529.1448815280105, 0.0)),
            "claims_surgery": (436055.8413382614, 1179.1578050655853, (
                0.0, 305.5022492394484, 986.3626994539463, 872.0657757382045, 0.0)),
            "claims_treat": (604088.893249305, 1676.8154221337088, (
                0.0, 473.4570679989448, 1443.1184758500756, 1081.5543898507865, 0.0)),
            "claims_death": (3916008.082344937, 12061.45055723079, (
                0.0, 945.7978798652933, 6806.5482922892115, 11031.724524256824, 0.0)),
            "claims_lapse": (254534.65122297505, 1505.7861323141176, (
                0.0, 0.0, 1404.973054990819, 435.33655668442816, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1847790.9735395068, 302500.0, (
                302500.0, 2383.836257485098, 2670.4814501800124, 1653.3801369653936, 0.0)),
            "claim_expenses": (92174.10857145762, 244.04049964385774, (
                6.571047939889061, 72.32410411908403, 207.6594652269216, 175.46945243103175,
                0.0)),
            "commissions": (335469.3322155685, 165599.99999999997, (
                165599.99999999997, 470.8121994003787, 0.0, 0.0, 0.0)),
            "net_cf": (-4471108.85587512, 445259.89549987065, (
                -445259.89549987065, 8342.23188261427, -20387.43039165944,
                -20097.21462679441, 0.0)),
        },
        "result_pols": {
            "pols_if": (383.4181566711995, 1.0, (
                1.0, 0.6945982169380909, 0.5668185575568024, 0.2556374416765179,
                0.009484291167023096)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (350.1976563672731, 1.0, (
                1.0, 0.678220229663588, 0.5022374897190458, 0.17188968146303618,
                0.004442371843799955)),
            "pols_minor": (11.166708678131407, 0.03304133222161621, (
                0.0, 0.004116291206526085, 0.02271296663678965, 0.02893767407647561,
                0.0015500209206046115)),
            "pols_waived": (22.053791625794943, 0.06050550201710428, (
                0.0, 0.012261696067976868, 0.041868101200967005, 0.05481008613700612,
                0.0034918984026185303)),
            "pols_death": (0.6178429596749909, 0.001812697007685845, (
                6.508912954983348e-05, 0.00023020558327835474, 0.0008491410967055331,
                0.0016898552472852247, 0.0)),
            "pols_lapse": (0.3726727491579824, 0.003916355693921996, (
                0.003916355693921996, 0.00031702361235201777, 0.0003505507665634691,
                0.00013337094540942984, 0.0)),
            "pols_maturity": (0.009484291167023096, 0.009484291167023096, (
                0.0, 0.0, 0.0, 0.0, 0.009484291167023096)),
            "diag_gen": (0.1832706563269626, 0.0005005494496765282, (
                0.0, 0.00016202594432351302, 0.00043040209522825283, 0.0003117709553426594,
                0.0)),
            "diag_high": (0.005785836444382353, 1.5401521528508558e-05, (
                0.0, 5.422999502631242e-06, 1.31823000069909e-05, 9.742842354458105e-06,
                0.0)),
            "diag_minor": (0.08536456351385421, 0.00025457208832130204, (
                0.0, 5.895801768541779e-05, 0.00021872607757031506, 0.00014998950867877562,
                0.0)),
            "diag_similar": (0.03851467439136258, 8.125857614248142e-05, (
                4.3806986265927076e-05, 7.133048272247303e-05, 7.886949115291538e-05,
                2.9066268613700736e-05, 0.0)),
            "similar_avail": (751.0324736148636, 1.0, (
                1.0, 0.9862775033368616, 0.964062468019702, 0.9381801518924874,
                0.9144956670750205)),
            "inc_rate": (12.682010038508034, 0.032076, (
                0.0008444720244034135, 0.0038924100523439506, 0.015060632399536297,
                0.029086389867838954, 0.032076)),
            "mort_rate": (40.94649372000001, 0.33205248, (
                0.00078079, 0.00281847, 0.01343449, 0.06727353, 0.33205248)),
            "lapse_rate": (7.746163027938848, 0.046, (
                0.046, 0.005563834465132495, 0.008, 0.008, 0.008)),
            "av_pp": (4068765386.716677, 8015947.391267306, (
                0.0, 4108492.3588568005, 8015803.638166863, 6528206.804683086,
                3414316.2713421136)),
            "cv_pp": (1343966610.3764608, 4007973.695633653, (
                0.0, 0.0, 4007901.8190834313, 3264103.402341543, 1707158.1356710568)),
            "cv_std_pp": (4058291720.5065346, 8015947.391267306, (
                0.0, 4108492.3588568005, 8015803.638166863, 6528206.804683086,
                3414316.2713421136)),
            "surr_chg_pp": (12520500.0, 294600.0, (
                294600.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    11: {"rows": 719, "months": (0, 179, 359, 538, 718),
        "result_cf": {
            "pols_if": (364.502492620441, 0.991999006292957, (
                0.991999006292957, 0.7512457828058318, 0.5754055887154043,
                0.2485067984505901, 0.010344607584691492)),
            "pols_healthy": (329.1750505342742, 0.991999006292957, (
                0.991999006292957, 0.7269806789495857, 0.4944987583695958,
                0.1629811228648142, 0.004852251330238217)),
            "pols_minor": (11.994224653619375, 0.03588092800235159, (
                0.0, 0.007009967473380066, 0.02869399696717979, 0.02937308353963666,
                0.0016895926758361266)),
            "pols_waived": (23.333217432547436, 0.06567230228787678, (
                0.0, 0.01725513638286591, 0.05221283337862873, 0.05615259204613925,
                0.0038027635786171484)),
            "premiums": (8496887.65953054, 44639.955283183066, (
                44639.955283183066, 33029.57908903346, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (5914035.496236267, 16391.68552463768, (
                0.0, 7090.362060065303, 16337.360378948346, 9212.588464748755, 0.0)),
            "claims_diag_high": (185529.4660782701, 504.3595546042362, (
                0.0, 227.90449478781338, 502.68801165994915, 287.8933895233986, 0.0)),
            "claims_diag_minor": (1673333.4821757046, 5005.087452687194, (
                0.0, 1805.5764120437757, 4986.10515545439, 2632.4552430753884, 0.0)),
            "claims_diag_similar": (236615.45913376994, 533.2638961763407, (
                176.5028024875327, 499.95536505936315, 531.8004992189547,
                174.53887820746937, 0.0)),
            "claims_hosp": (824790.0641291451, 2261.403937695438, (
                0.0, 775.3871244031304, 2101.882969136721, 1576.813177624417, 0.0)),
            "claims_surgery": (1408120.3468910425, 3853.9461590999485, (
                0.0, 1374.8474811291494, 3642.607055711312, 2587.602703023034, 0.0)),
            "claims_treat": (1959782.9114945265, 5492.338820541518, (
                0.0, 2134.89100490715, 5298.560716644144, 3153.1841157654444, 0.0)),
            "claims_death": (1262929.3333546878, 6037.953797256697, (
                6.9920489979583245, 2247.5711459683366, 5731.630401992887, 0.0, 0.0)),
            "claims_lapse": (211242.12852618378, 1891.7076416341504, (
                0.0, 0.0, 878.1049751919226, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1402447.891673874, 2683.478155188881, (
                2479.9975157323925, 2478.1321406320953, 2554.5773987192597,
                1484.8611363939829, 0.0)),
            "claim_expenses": (98947.0494796586, 265.87655410378306, (
                8.825140124376635, 105.64543856940361, 258.5179373210045,
                174.47592900193433, 0.0)),
            "commissions": (241757.9682646698, 1285.4076882258819, (
                0.0, 990.8873726710038, 0.0, 0.0, 0.0)),
            "net_cf": (-6922643.93790726, 42934.0772632929, (
                41967.637775840805, 13298.419048796939, -42823.83549999889,
                -21284.41303736382, 0.0)),
        },
        "result_pols": {
            "pols_if": (364.502492620441, 0.991999006292957, (
                0.991999006292957, 0.7512457828058318, 0.5754055887154043,
                0.2485067984505901, 0.010344607584691492)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (329.1750505342742, 0.991999006292957, (
                0.991999006292957, 0.7269806789495857, 0.4944987583695958,
                0.1629811228648142, 0.004852251330238217)),
            "pols_minor": (11.994224653619375, 0.03588092800235159, (
                0.0, 0.007009967473380066, 0.02869399696717979, 0.02937308353963666,
                0.0016895926758361266)),
            "pols_waived": (23.333217432547436, 0.06567230228787678, (
                0.0, 0.01725513638286591, 0.05221283337862873, 0.05615259204613925,
                0.0038027635786171484)),
            "pols_death": (0.669055786982512, 0.0019767530885723633, (
                9.154347695039769e-05, 0.00035545694212465784, 0.0011395114330185556,
                0.0019767530885723633, 0.0)),
            "pols_lapse": (0.312598611725755, 0.0038849153055988046, (
                0.0038849153055988046, 0.00013699773107348894, 0.00034915393646937134,
                0.00012756765079015279, 0.0)),
            "pols_maturity": (0.010344607584691492, 0.010344607584691492, (
                0.0, 0.0, 0.0, 0.0, 0.010344607584691492)),
            "diag_gen": (0.1975359224376007, 0.0005463895174879227, (
                0.0, 0.00023634540200217677, 0.0005445786792982782, 0.00030708628215829183,
                0.0)),
            "diag_high": (0.006199001117517648, 1.681198515347454e-05, (
                0.0, 7.596816492927113e-06, 1.675626705533164e-05, 9.59644631744662e-06,
                0.0)),
            "diag_minor": (0.0930510759893744, 0.00027806041403817745, (
                0.0, 0.00010030980066909865, 0.00027700584196968834, 0.00014624751350418827,
                0.0)),
            "diag_similar": (0.039724751782427174, 8.887731602939013e-05, (
                5.8834267495844234e-05, 8.332589417656052e-05, 8.863341653649246e-05,
                2.9089813034578226e-05, 0.0)),
            "similar_avail": (691.1818688832823, 0.9998813718517015, (
                0.9998813718517015, 0.984311609441846, 0.9624268622909598,
                0.9392559754852314, 0.9172290909029082)),
            "inc_rate": (12.617797125506122, 0.032076, (
                0.001343, 0.005519255384560495, 0.019206, 0.02991093097849012, 0.032076)),
            "mort_rate": (40.89041412, 0.33205248, (
                0.00110682, 0.00410852, 0.01817694, 0.08203944, 0.33205248)),
            "lapse_rate": (6.726863476467338, 0.046, (
                0.046, 0.0022390009629164064, 0.008, 0.008, 0.008)),
            "av_pp": (2075251259.0986767, 8157073.57422818, (
                76379.54369754741, 6323047.547008153, 5029901.619161336, 0.0, 0.0)),
            "cv_pp": (537171284.8926083, 4078536.78711409, (
                0.0, 0.0, 2514950.809580668, 0.0, 0.0)),
            "cv_std_pp": (2054591222.5647779, 8157073.57422818, (
                0.0, 6323047.547008153, 5029901.619161336, 0.0, 0.0)),
            "surr_chg_pp": (23699464.285714287, 571071.4285714285, (
                571071.4285714285, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    12: {"rows": 709, "months": (0, 177, 354, 531, 708),
        "result_cf": {
            "pols_if": (354.7596389310538, 0.9529090613270107, (
                0.9529090613270107, 0.7472955598205565, 0.5679862690664379,
                0.24224636462040014, 0.010344607584691475)),
            "pols_healthy": (319.4359919706915, 0.9519846703635747, (
                0.9519846703635747, 0.7212462038114488, 0.48519243570651566,
                0.15802275786807077, 0.004852251330238207)),
            "pols_minor": (11.993533942204625, 0.03588092800235158, (
                0.00016917276670835573, 0.007655836503682692, 0.02938389440252593,
                0.02888462148169724, 0.0016895926758361234)),
            "pols_waived": (23.330113018157707, 0.06567230228787672, (
                0.0007552181967276696, 0.018393519505425, 0.05340993895739637,
                0.05533898527063213, 0.003802763578617144)),
            "premiums": (8058598.942155664, 42846.922940862736, (
                42846.922940862736, 32800.591814180916, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (5901993.3193445075, 16391.685524637676, (
                2862.2789611635208, 7041.205113457446, 16068.281199986586,
                8951.704064471485, 0.0)),
            "claims_diag_high": (185088.8986310107, 504.3595546042361, (
                103.98673565803428, 226.32445007541799, 494.4086523072795,
                279.74075201473386, 0.0)),
            "claims_diag_minor": (1671747.596542669, 5005.087452687193, (
                397.53721028104235, 1791.3338972910701, 4892.268108094154,
                2552.3682139561615, 0.0)),
            "claims_diag_similar": (234882.4075729768, 533.2638961763407, (
                360.27319242220926, 496.8783325509052, 524.5234750951561,
                170.07825343444716, 0.0)),
            "claims_hosp": (824315.6734035884, 2261.4039376954374, (
                115.54887042950318, 820.7839356206566, 2143.281399217649,
                1543.8123112264163, 0.0)),
            "claims_surgery": (1407076.6872948178, 3853.946159099947, (
                254.20751494490702, 1453.5688918466099, 3712.886982117651,
                2531.2655460826586, 0.0)),
            "claims_treat": (1957700.1022926024, 5492.338820541518, (
                507.3165170338584, 2248.8867962407066, 5393.944705404535,
                3073.0162257149573, 0.0)),
            "claims_death": (1262696.2708911623, 6037.953797256696, (
                47.126802193836, 2366.8482613295905, 5426.840375303216, 0.0, 0.0)),
            "claims_lapse": (211242.12852618366, 1891.7076416341495, (
                0.0, 0.0, 822.2700524103531, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1355574.0291323927, 2639.5453062531433, (
                2382.272653317527, 2465.1015522860116, 2521.6385002086695,
                1447.4542125215823, 0.0)),
            "claim_expenses": (98694.56807646183, 265.87655410378295, (
                31.252989519228315, 107.84929567582293, 258.73167717231365,
                170.450784303813, 0.0)),
            "commissions": (241757.96826466994, 1285.407688225882, (
                1285.407688225882, 984.0177544254275, 0.0, 0.0, 0.0)),
            "net_cf": (-7294170.7078173775, 42934.07726329289, (
                34499.713805673186, 12797.793533381251, -42259.07512731756,
                -20719.890363726252, 0.0)),
        },
        "result_pols": {
            "pols_if": (354.7596389310538, 0.9529090613270107, (
                0.9529090613270107, 0.7472955598205565, 0.5679862690664379,
                0.24224636462040014, 0.010344607584691475)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (319.4359919706915, 0.9519846703635747, (
                0.9519846703635747, 0.7212462038114488, 0.48519243570651566,
                0.15802275786807077, 0.004852251330238207)),
            "pols_minor": (11.993533942204625, 0.03588092800235158, (
                0.00016917276670835573, 0.007655836503682692, 0.02938389440252593,
                0.02888462148169724, 0.0016895926758361234)),
            "pols_waived": (23.330113018157707, 0.06567230228787672, (
                0.0007552181967276696, 0.018393519505425, 0.05340993895739637,
                0.05533898527063213, 0.003802763578617144)),
            "pols_death": (0.6681059695286958, 0.00197675308857236, (
                0.00010598491431793646, 0.00035936521334804474, 0.0011331993818421888,
                0.0019281215735770154, 0.0)),
            "pols_lapse": (0.27445848421362407, 0.0030358917829762726, (
                0.0030358917829762726, 0.00013604775753946457, 0.0003434027355362166,
                0.00012395519898736026, 0.0)),
            "pols_maturity": (0.010344607584691475, 0.010344607584691475, (
                0.0, 0.0, 0.0, 0.0, 0.010344607584691475)),
            "diag_gen": (0.19673311064481694, 0.0005463895174879225, (
                9.540929870545068e-05, 0.0002347068371152482, 0.0005356093733328861,
                0.00029839013548238285, 0.0)),
            "diag_high": (0.006169629954367022, 1.6811985153474537e-05, (
                3.466224521934476e-06, 7.544148335847266e-06, 1.648028841024265e-05,
                9.324691733824462e-06, 0.0)),
            "diag_minor": (0.09287486647459271, 0.0002780604140381774, (
                2.2085400571169018e-05, 9.951854984950389e-05, 0.00027179267267189743,
                0.00014179823410867564, 0.0)),
            "diag_similar": (0.039147067928829465, 8.887731602939011e-05, (
                6.004553207036821e-05, 8.281305542515086e-05, 8.742057918252602e-05,
                2.8346375572407863e-05, 0.0)),
            "similar_avail": (681.1857236385113, 0.9992884421663872, (
                0.9992884421663872, 0.9834246236907321, 0.9616569266902459,
                0.9389048439918187, 0.9172290909029083)),
            "inc_rate": (12.604367125506123, 0.032076, (
                0.0014808078988267069, 0.005519255384560495, 0.019206, 0.02991093097849012,
                0.032076)),
            "mort_rate": (40.879345920000006, 0.33205248, (
                0.00119481, 0.00410852, 0.01817694, 0.08203944, 0.33205248)),
            "lapse_rate": (6.266863476467339, 0.03760488471416157, (
                0.03760488471416157, 0.0022390009629164064, 0.008, 0.008, 0.008)),
            "av_pp": (2072821190.3084981, 8157073.57422818, (
                444655.755935828, 6586191.911227928, 4788954.584921373, 0.0, 0.0)),
            "cv_pp": (537171284.8926083, 4078536.78711409, (
                0.0, 0.0, 2394477.2924606865, 0.0, 0.0)),
            "cv_std_pp": (2054591222.5647779, 8157073.57422818, (
                0.0, 6586191.911227928, 4788954.584921373, 0.0, 0.0)),
            "surr_chg_pp": (18302142.85714286, 501428.5714285715, (
                501428.5714285715, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    13: {"rows": 705, "months": (0, 176, 352, 528, 704),
        "result_cf": {
            "pols_if": (350.9668159843323, 0.9403984512038844, (
                0.9403984512038844, 0.7458082900907257, 0.5650355124632033,
                0.24019428784783656, 0.010344607584691516)),
            "pols_healthy": (315.64749453357285, 0.9390606441951149, (
                0.9390606441951149, 0.7191074567376619, 0.4815191324669138,
                0.15640372087265858, 0.004852251330238226)),
            "pols_minor": (11.992734149593128, 0.03588092800235165, (
                0.0002504872623133106, 0.00789330965611886, 0.02964839561305003,
                0.02872238010069132, 0.00168959267583613)),
            "pols_waived": (23.326587301166356, 0.06567230228787688, (
                0.001087319746456182, 0.01880752369694493, 0.053867984383239476,
                0.055068186874486655, 0.0038027635786171605)),
            "premiums": (7888080.566817789, 42269.00091558427, (
                42269.00091558427, 32715.034487720135, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (5890602.275966283, 16391.685524637713, (
                2823.6723544248825, 7576.058841858893, 15961.829120786631,
                8866.387025457325, 0.0)),
            "claims_diag_high": (184675.0614639446, 504.3595546042373, (
                102.58415573341628, 240.85736202441575, 491.13320371651173,
                277.0745945455414, 0.0)),
            "claims_diag_minor": (1670165.5661285336, 5005.087452687205, (
                392.14029427120096, 2000.9292545820872, 4855.229640533762,
                2526.2176858926077, 0.0)),
            "claims_diag_similar": (233448.56293881207, 533.2638961763417, (
                355.4535454222053, 498.99462888291663, 521.6314985674907,
                168.61649795630336, 0.0)),
            "claims_hosp": (823774.9847032251, 2261.4039376954433, (
                159.2865841338825, 837.0170832670751, 2158.677293641209, 1532.9290035767872,
                0.0)),
            "claims_surgery": (1405887.1721540177, 3853.9461590999576, (
                346.46083911338945, 1481.5889358013446, 3738.854242932006,
                2512.7002347089815, 0.0)),
            "claims_treat": (1955326.2122904875, 5492.338820541531, (
                686.2453624735322, 2289.0546267182417, 5428.587982749043, 3046.676815154444,
                0.0)),
            "claims_death": (1262483.4344452654, 6037.953797256703, (
                63.31500182660082, 2586.4365873233087, 5303.773029648006, 0.0, 0.0)),
            "claims_lapse": (211242.12852618395, 1891.7076416341517, (
                0.0, 0.0, 800.1563313379633, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1337299.0391407465, 2622.1885019793604, (
                2350.996128009711, 2460.1955002273667, 2508.5382865931338,
                1435.192781174535, 0.0)),
            "claim_expenses": (98566.95560891763, 265.8765541037836, (
                32.72339247825123, 113.27570512789549, 258.7665488592423,
                169.12793420797215, 0.0)),
            "commissions": (236642.41700453367, 1268.070027467528, (
                1268.070027467528, 981.451034631604, 0.0, 0.0, 0.0)),
            "net_cf": (-7422033.243553162, 42883.85771341833, (
                33688.05323022968, 11649.174927274986, -42027.17717936499,
                -20534.922572674495, 0.0)),
        },
        "result_pols": {
            "pols_if": (350.9668159843323, 0.9403984512038844, (
                0.9403984512038844, 0.7458082900907257, 0.5650355124632033,
                0.24019428784783656, 0.010344607584691516)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (315.64749453357285, 0.9390606441951149, (
                0.9390606441951149, 0.7191074567376619, 0.4815191324669138,
                0.15640372087265858, 0.004852251330238226)),
            "pols_minor": (11.992734149593128, 0.03588092800235165, (
                0.0002504872623133106, 0.00789330965611886, 0.02964839561305003,
                0.02872238010069132, 0.00168959267583613)),
            "pols_waived": (23.326587301166356, 0.06567230228787688, (
                0.001087319746456182, 0.01880752369694493, 0.053867984383239476,
                0.055068186874486655, 0.0038027635786171605)),
            "pols_death": (0.6676773300414829, 0.001976753088572366, (
                0.00010877781831153083, 0.00038688252092383414, 0.0011305682531858945,
                0.0019121708860940156, 0.0)),
            "pols_lapse": (0.26237651357771274, 0.00299494247206119, (
                0.00299494247206119, 0.0001109010592540362, 0.00034112747311754117,
                0.00012277381844936575, 0.0)),
            "pols_maturity": (0.010344607584691516, 0.010344607584691516, (
                0.0, 0.0, 0.0, 0.0, 0.010344607584691516)),
            "diag_gen": (0.19635340919887612, 0.0005463895174879238, (
                9.412241181416276e-05, 0.0002525352947286298, 0.0005320609706928877,
                0.00029554623418191083, 0.0)),
            "diag_high": (0.006155835382131488, 1.6811985153474577e-05, (
                3.419471857780543e-06, 8.02857873414719e-06, 1.637110679055039e-05,
                9.235819818184714e-06, 0.0)),
            "diag_minor": (0.09278697589602965, 0.0002780604140381781, (
                2.178557190395561e-05, 0.00011116273636567151, 0.00026973498002965345,
                0.00014034542699403377, 0.0)),
            "diag_similar": (0.03890809382313535, 8.887731602939029e-05, (
                5.9242257570367554e-05, 8.316577148048611e-05, 8.693858309458179e-05,
                2.8102749659383896e-05, 0.0)),
            "similar_avail": (677.1889479311549, 0.9990364145375488, (
                0.9990364145375488, 0.9830922101379611, 0.9613491249418185,
                0.9387878293335518, 0.917229090902908)),
            "inc_rate": (12.598443893910817, 0.032076, (
                0.0014808078988267069, 0.006022765668717896, 0.019206, 0.02991093097849012,
                0.032076)),
            "mort_rate": (40.87456668000001, 0.33205248, (
                0.00119481, 0.0045232, 0.01817694, 0.08203944, 0.33205248)),
            "lapse_rate": (6.1164439376106925, 0.03760488471416157, (
                0.03760488471416157, 0.0018303776757688745, 0.008, 0.008, 0.008)),
            "av_pp": (2070836279.6617239, 8157073.574228178, (
                582058.0225765496, 6685328.096878542, 4691245.322608514, 0.0, 0.0)),
            "cv_pp": (537171284.8926079, 4078536.787114089, (
                0.0, 0.0, 2345622.661304257, 0.0, 0.0)),
            "cv_std_pp": (2054498065.3760095, 8157073.574228178, (
                108486.59400512098, 6685328.096878542, 4691245.322608514, 0.0, 0.0)),
            "surr_chg_pp": (16338214.285714284, 473571.4285714286, (
                473571.4285714286, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    14: {"rows": 658, "months": (0, 164, 328, 492, 657),
        "result_cf": {
            "pols_if": (309.42947512165057, 0.8391837315741181, (
                0.8391837315741181, 0.7277603249564195, 0.5295077254196476,
                0.21821349367145867, 0.010344607584691485)),
            "pols_healthy": (274.2782175965503, 0.8332017744458469, (
                0.8332017744458469, 0.6921532446948131, 0.43858712735372907,
                0.13931331621011028, 0.00485225133023821)),
            "pols_minor": (11.95825057227089, 0.03588092800235163, (
                0.0012986570533832177, 0.011291090722481611, 0.03234492904360091,
                0.026901049238375028, 0.001689592675836129)),
            "pols_waived": (23.193006952829414, 0.06567230228787681, (
                0.004683300074887979, 0.024315989539124793, 0.058575669022317714,
                0.05199912822297337, 0.0038027635786171453)),
            "premiums": (6024911.343672279, 37552.51941746535, (
                37552.51941746535, 31654.99509377826, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (5744729.718606242, 16391.685524637705, (
                3561.7885805156034, 8527.58580546332, 15796.620732614152, 8072.715138330639,
                0.0)),
            "claims_diag_high": (179447.75672583317, 504.35955460423696, (
                125.57587944125525, 264.91020993303226, 487.5500226115479,
                252.27234807283247, 0.0)),
            "claims_diag_minor": (1647881.9851979765, 5005.087452687201, (
                601.8020836167611, 2412.4895833128357, 4792.2037464067835,
                2281.8462349766464, 0.0)),
            "claims_diag_similar": (216039.99174767788, 533.2638961763416, (
                397.79068259031806, 480.4172271004156, 472.3227917910385, 155.1284104980689,
                0.0)),
            "claims_hosp": (812371.5624640498, 2261.4039376954415, (
                312.4208459253286, 1063.7890234442284, 2244.2170732758827,
                1414.1227954384256, 0.0)),
            "claims_surgery": (1384085.830607994, 3853.9461590999545, (
                572.2435923409538, 1874.5131427807673, 3845.9501160843206,
                2310.738496928387, 0.0)),
            "claims_treat": (1916276.5505482084, 5492.338820541529, (
                974.3482051310983, 2857.6777113596763, 5457.724985589871, 2763.811569039951,
                0.0)),
            "claims_death": (1253722.5089862372, 6037.953797256699, (
                345.8522206700105, 3622.043043807301, 4437.936648698381, 0.0, 0.0)),
            "claims_lapse": (211242.12852618386, 1891.7076416341515, (
                0.0, 0.0, 547.3075950422469, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1138633.1762608034, 2426.501452076773, (
                2097.959328935295, 2353.5889543620847, 2259.523939489471,
                1228.6513253645016, 0.0)),
            "claim_expenses": (96679.91762861316, 265.8765541037834, (
                48.40889691761646, 134.21643161968342, 263.2210174792082,
                155.71500137273011, 0.0)),
            "commissions": (180747.34031016837, 1126.5755825239605, (
                1126.5755825239605, 949.6498528133477, 0.0, 0.0, 0.0)),
            "net_cf": (-8756947.123937707, 42692.63529212611, (
                27387.75351885715, 7114.1141077815655, -40604.578669082905,
                -18635.001320022184, 0.0)),
        },
        "result_pols": {
            "pols_if": (309.42947512165057, 0.8391837315741181, (
                0.8391837315741181, 0.7277603249564195, 0.5295077254196476,
                0.21821349367145867, 0.010344607584691485)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (274.2782175965503, 0.8332017744458469, (
                0.8332017744458469, 0.6921532446948131, 0.43858712735372907,
                0.13931331621011028, 0.00485225133023821)),
            "pols_minor": (11.95825057227089, 0.03588092800235163, (
                0.0012986570533832177, 0.011291090722481611, 0.03234492904360091,
                0.026901049238375028, 0.001689592675836129)),
            "pols_waived": (23.193006952829414, 0.06567230228787681, (
                0.004683300074887979, 0.024315989539124793, 0.058575669022317714,
                0.05199912822297337, 0.0038027635786171453)),
            "pols_death": (0.6615381449865202, 0.001976753088572362, (
                0.00015595434666206573, 0.0004656267355636407, 0.0012736263987642357,
                0.001908835503808012, 0.0)),
            "pols_lapse": (0.167300979002908, 0.0011767337305271853, (
                0.0011767337305271853, 7.16834758775839e-05, 0.00031413941048230896,
                0.00011014326641182802, 0.0)),
            "pols_maturity": (0.010344607584691485, 0.010344607584691485, (
                0.0, 0.0, 0.0, 0.0, 0.010344607584691485)),
            "diag_gen": (0.19149099062020808, 0.0005463895174879235, (
                0.00011872628601718678, 0.00028425286018211074, 0.0005265540244204718,
                0.0002690905046110213, 0.0)),
            "diag_high": (0.005981591890861105, 1.6811985153474567e-05, (
                4.185862648041842e-06, 8.830340331101075e-06, 1.625166742038493e-05,
                8.409078269094416e-06, 0.0)),
            "diag_minor": (0.09154899917766536, 0.0002780604140381779, (
                3.343344908982007e-05, 0.00013402719907293532, 0.00026623354146704356,
                0.00012676923527648036, 0.0)),
            "diag_similar": (0.036006665291279646, 8.887731602939026e-05, (
                6.629844709838634e-05, 8.006953785006927e-05, 7.872046529850642e-05,
                2.5854735083011483e-05, 0.0)),
            "similar_avail": (630.3069933042464, 0.995746361491638, (
                0.995746361491638, 0.9792090633830031, 0.9578745121113772,
                0.9374966960492525, 0.9172290909029082)),
            "inc_rate": (12.515014291050452, 0.032076, (
                0.0021887167473202194, 0.007171779333669633, 0.020694048897116107,
                0.030331925840525034, 0.032076)),
            "mort_rate": (40.809482790000004, 0.33205248, (
                0.00165375, 0.00549254, 0.02224541, 0.09054338, 0.33205248)),
            "lapse_rate": (4.848200282747212, 0.01679538568182632, (
                0.01679538568182632, 0.0012232453403234857, 0.008, 0.008, 0.008)),
            "av_pp": (2006008992.6955922, 8157073.574228178, (
                2217650.409061253, 7778855.39459589, 3484488.5855101524, 0.0, 0.0)),
            "cv_pp": (537171284.892608, 4078536.787114089, (
                0.0, 0.0, 1742244.2927550762, 0.0, 0.0)),
            "cv_std_pp": (2004400242.6955922, 8157073.574228178, (
                2071400.409061253, 7778855.39459589, 3484488.5855101524, 0.0, 0.0)),
            "surr_chg_pp": (1608750.0, 146250.0, (
                146250.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    15: {"rows": 657, "months": (0, 164, 328, 492, 656),
        "result_cf": {
            "pols_if": (308.59029139007663, 0.8378510434969288, (
                0.8378510434969288, 0.7272230147449786, 0.5279199596104014,
                0.21619451490123937, 0.010344607584691513)),
            "pols_healthy": (273.44501582210455, 0.8317600522470198, (
                0.8317600522470198, 0.6913516422338262, 0.43671832913590314,
                0.13777422073617313, 0.004852251330238228)),
            "pols_minor": (11.956951915217514, 0.035880928002351646, (
                0.0013264019815694638, 0.011395070551419355, 0.03244637472283934,
                0.026723869104898032, 0.0016895926758361307)),
            "pols_waived": (23.18832365275454, 0.06567230228787685, (
                0.004764589268339641, 0.024476301959733087, 0.05875525575165893,
                0.051696425060168215, 0.0038027635786171536)),
            "premiums": (5987358.824254815, 37488.890440286516, (
                37488.890440286516, 31623.602075336046, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (5741167.930025732, 16391.685524637713, (
                3555.7534819281636, 9186.502289167707, 15737.333340951001,
                7989.354458860438, 0.0)),
            "claims_diag_high": (179322.18084639212, 504.3595546042372, (
                125.3631035295186, 281.9211031855359, 485.7201648441667, 249.66732683938875,
                0.0)),
            "claims_diag_minor": (1647280.1831143615, 5005.087452687203, (
                600.7607615146477, 2694.4537669810757, 4771.784401509959, 2256.637020897094,
                0.0)),
            "claims_diag_similar": (215642.2010650877, 533.2638961763417, (
                397.127449519417, 470.8616754989805, 470.8334117738887, 153.67369023860135,
                0.0)),
            "claims_hosp": (812059.1416181251, 2261.403937695443, (
                315.0159134568988, 1070.3732084237251, 2245.9535301851797,
                1402.9834547369942, 0.0)),
            "claims_surgery": (1383513.587015654, 3853.9461590999554, (
                576.7483235283939, 1885.8634747919582, 3847.2769488834533,
                2291.901057168532, 0.0)),
            "claims_treat": (1915302.2023430793, 5492.338820541533, (
                980.7668071887026, 2873.925844162403, 5453.812288715773, 2737.919656215259,
                0.0)),
            "claims_death": (1253376.6567655671, 6037.953797256702, (
                351.62989772920105, 3911.372881429452, 4358.381033223062, 0.0, 0.0)),
            "claims_lapse": (211242.12852618392, 1891.7076416341522, (
                0.0, 0.0, 536.5756185547505, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1134680.4956125324, 2422.4968537329487, (
                2094.627608742322, 2351.8512842317587, 2252.748599519782,
                1217.2834630926682, 0.0)),
            "claim_expenses": (96631.5087316956, 265.8765541037835, (
                48.50679197607707, 140.00850182913842, 262.9199252594996, 154.3801691933337,
                0.0)),
            "commissions": (179620.76472764442, 1124.6667132085954, (
                1124.6667132085954, 948.7080622600813, 0.0, 0.0, 0.0)),
            "net_cf": (-8782480.156137241, 42692.63529212612, (
                27317.92358796458, 5807.759983374231, -40423.33926342052,
                -18453.800297242306, 0.0)),
        },
        "result_pols": {
            "pols_if": (308.59029139007663, 0.8378510434969288, (
                0.8378510434969288, 0.7272230147449786, 0.5279199596104014,
                0.21619451490123937, 0.010344607584691513)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (273.44501582210455, 0.8317600522470198, (
                0.8317600522470198, 0.6913516422338262, 0.43671832913590314,
                0.13777422073617313, 0.004852251330238228)),
            "pols_minor": (11.956951915217514, 0.035880928002351646, (
                0.0013264019815694638, 0.011395070551419355, 0.03244637472283934,
                0.026723869104898032, 0.0016895926758361307)),
            "pols_waived": (23.18832365275454, 0.06567230228787685, (
                0.004764589268339641, 0.024476301959733087, 0.05875525575165893,
                0.051696425060168215, 0.0038027635786171536)),
            "pols_death": (0.6613821906398591, 0.0019767530885723673, (
                0.00015609051437802455, 0.00050087133100441, 0.001271023407677619,
                0.0018915157962649835, 0.0)),
            "pols_lapse": (0.1661242452723809, 0.0011747398046362642, (
                0.0011747398046362642, 5.853230550471225e-05, 0.00031296032447527416,
                0.00010900591513414667, 0.0)),
            "pols_maturity": (0.010344607584691513, 0.010344607584691513, (
                0.0, 0.0, 0.0, 0.0, 0.010344607584691513)),
            "diag_gen": (0.19137226433419108, 0.0005463895174879238, (
                0.00011852511606427212, 0.0003062167429722569, 0.0005245777780317001,
                0.000266311815295348, 0.0)),
            "diag_high": (0.005977406028213069, 1.6811985153474574e-05, (
                4.17877011765062e-06, 9.397370106184532e-06, 1.6190672161472223e-05,
                8.322244227979624e-06, 0.0)),
            "diag_minor": (0.09151556572857564, 0.000278060414038178, (
                3.337559786192487e-05, 0.00014969187594339307, 0.00026509913341721996,
                0.00012536872338317188, 0.0)),
            "diag_similar": (0.03594036684418128, 8.887731602939029e-05, (
                6.618790825323617e-05, 7.847694591649675e-05, 7.847223529564812e-05,
                2.5612281706433562e-05, 0.0)),
            "similar_avail": (629.3112469427549, 0.9956673579974042, (
                0.9956673579974042, 0.9790990415322586, 0.9577258448464452,
                0.9373782123815012, 0.9172290909029082)),
            "inc_rate": (12.512825574303132, 0.032076, (
                0.0021887167473202194, 0.007826045969040732, 0.020694048897116107,
                0.030331925840525034, 0.032076)),
            "mort_rate": (40.80782904, 0.33205248, (
                0.00165375, 0.00605746, 0.02224541, 0.09054338, 0.33205248)),
            "lapse_rate": (4.831404897065385, 0.01679538568182632, (
                0.01679538568182632, 0.001, 0.008, 0.008, 0.008)),
            "av_pp": (2003791342.2865307, 8157073.574228178, (
                2252730.725696845, 7809137.076354273, 3429032.8619412156, 0.0, 0.0)),
            "cv_pp": (537171284.8926079, 4078536.787114089, (
                0.0, 0.0, 1714516.4309706078, 0.0, 0.0)),
            "cv_std_pp": (2002328842.2865307, 8157073.574228178, (
                2113445.0114111304, 7809137.076354273, 3429032.8619412156, 0.0, 0.0)),
            "surr_chg_pp": (1462500.0, 139285.71428571432, (
                139285.71428571432, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    16: {"rows": 481, "months": (0, 120, 240, 360, 480),
        "result_cf": {
            "pols_if": (173.0462481502666, 0.7204769810803305, (
                0.7204769810803305, 0.5768966301165005, 0.3697699074599686,
                0.13423573332115799, 0.010344607584691518)),
            "pols_healthy": (141.3892466121731, 0.6811234743646006, (
                0.6811234743646006, 0.4963813344725808, 0.26904512251799495,
                0.07885849385570447, 0.0048522513302382345)),
            "pols_minor": (10.96030280837532, 0.035880928002351646, (
                0.012786942418197625, 0.02855101290702587, 0.035401604874831724,
                0.018417227625268873, 0.0016895926758361314)),
            "pols_waived": (20.69669872971815, 0.06567230228787688, (
                0.02656656429753229, 0.05196428273689383, 0.06532318006714197,
                0.03696001184018465, 0.0038027635786171523)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (4675518.746939206, 16391.685524637713, (
                9780.214008995014, 16391.685524637713, 13596.651744511337,
                4996.240153361554, 0.0)),
            "claims_diag_high": (144535.44005872443, 504.3595546042372, (
                296.3701214846974, 504.3595546042372, 424.8953670159793, 156.13250479254856,
                0.0)),
            "claims_diag_minor": (1390898.346600957, 5005.087452687203, (
                2966.565180247582, 5005.087452687203, 4052.271540926834, 1365.9111264144115,
                0.0)),
            "claims_diag_similar": (133421.5402423702, 533.2638961763416, (
                451.22321860681484, 533.2638961763416, 243.92155153814736,
                100.33024064751989, 0.0)),
            "claims_hosp": (695462.4003542268, 2261.403937695442, (
                1159.0123272870212, 2093.088167249564, 2089.8888224794323,
                921.9265410749774, 0.0)),
            "claims_surgery": (1175929.8348416372, 3853.946159099955, (
                2039.3514505628577, 3627.599850083157, 3499.843779269444,
                1488.7256935145008, 0.0)),
            "claims_treat": (1589235.1683726986, 5492.338820541528, (
                3095.888707260132, 5277.922499538132, 4586.81150067773, 1687.0211372292983,
                0.0)),
            "claims_death": (942960.593762003, 6037.953797256703, (
                4450.535298447393, 5792.055475960178, 0.0, 0.0, 0.0)),
            "claims_lapse": (211242.12852618398, 1891.707641634153, (
                1891.707641634153, 889.3650590747235, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (558453.8674533968, 1811.8650900192645, (
                1801.1924527008264, 1758.084432564484, 1373.6465777532442,
                607.8736263797206, 0.0)),
            "claim_expenses": (80764.81773453316, 265.8765541037835, (
                149.92232837277822, 258.4527396745988, 237.86435002799885,
                100.72826797949428, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-11598422.884885937, 42130.96465225033, (
                -28081.982735599267, -42130.96465225033, -30105.795234200144,
                -11424.889291394024, 0.0)),
        },
        "result_pols": {
            "pols_if": (173.0462481502666, 0.7204769810803305, (
                0.7204769810803305, 0.5768966301165005, 0.3697699074599686,
                0.13423573332115799, 0.010344607584691518)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (141.3892466121731, 0.6811234743646006, (
                0.6811234743646006, 0.4963813344725808, 0.26904512251799495,
                0.07885849385570447, 0.0048522513302382345)),
            "pols_minor": (10.96030280837532, 0.035880928002351646, (
                0.012786942418197625, 0.02855101290702587, 0.035401604874831724,
                0.018417227625268873, 0.0016895926758361314)),
            "pols_waived": (20.69669872971815, 0.06567230228787688, (
                0.02656656429753229, 0.05196428273689383, 0.06532318006714197,
                0.03696001184018465, 0.0038027635786171523)),
            "pols_death": (0.6085880487816799, 0.001976753088572366, (
                0.0005456044079960996, 0.0011407263360907452, 0.0018431636313515985,
                0.0017209272516495312, 0.0)),
            "pols_lapse": (0.10154432471395956, 0.00046382017384540914, (
                0.00046382017384540914, 0.0003503150650045374, 0.0002025152638340089,
                6.419298176122006e-05, 0.0)),
            "pols_maturity": (0.010344607584691518, 0.010344607584691518, (
                0.0, 0.0, 0.0, 0.0, 0.010344607584691518)),
            "diag_gen": (0.15585062489797352, 0.0005463895174879237, (
                0.0003260071336331671, 0.0005463895174879237, 0.0004532217248170445,
                0.00016654133844538514, 0.0)),
            "diag_high": (0.004817848001957482, 1.681198515347457e-05, (
                9.879004049489913e-06, 1.681198515347457e-05, 1.4163178900532641e-05,
                5.204416826418285e-06, 0.0)),
            "diag_minor": (0.07727213036671983, 0.00027806041403817793, (
                0.00016480917668042122, 0.00027806041403817793, 0.00022512619671815744,
                7.588395146746729e-05, 0.0)),
            "diag_similar": (0.022236923373728366, 8.887731602939029e-05, (
                7.520386976780246e-05, 8.887731602939029e-05, 4.065359192302456e-05,
                1.672170677458665e-05, 0.0)),
            "similar_avail": (455.5540175598097, 0.9778048681136755, (
                0.9778048681136755, 0.9625809233677447, 0.946017007083177,
                0.9320592069073663, 0.9172290909029082)),
            "inc_rate": (11.706254831497626, 0.032076, (
                0.00854, 0.019206, 0.027892, 0.032076, 0.032076)),
            "mort_rate": (40.20612708, 0.33205248, (
                0.00668365, 0.01817694, 0.04984053, 0.13364563, 0.33205248)),
            "lapse_rate": (3.8480000000000016, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "av_pp": (1074342569.7852159, 8157073.574228178, (
                8157073.574228178, 5077515.345012091, 0.0, 0.0, 0.0)),
            "cv_pp": (537171284.8926079, 4078536.787114089, (
                4078536.787114089, 2538757.6725060456, 0.0, 0.0, 0.0)),
            "cv_std_pp": (1074342569.7852159, 8157073.574228178, (
                8157073.574228178, 5077515.345012091, 0.0, 0.0, 0.0)),
            "surr_chg_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    17: {"rows": 274, "months": (0, 68, 136, 204, 273),
        "result_cf": {
            "pols_if": (50.344029797237624, 0.432785648165269, (
                0.432785648165269, 0.29930139694399427, 0.1643156075846955,
                0.060142254277176566, 0.01034460758469151)),
            "pols_healthy": (33.85282834983207, 0.3317604070821705, (
                0.3317604070821705, 0.20510102815224254, 0.09965498870299758,
                0.032079268488340494, 0.004852251330238225)),
            "pols_minor": (5.640037882322201, 0.03588092800235167, (
                0.03579285837662543, 0.03270361578972663, 0.021718436884528486,
                0.009040081993060278, 0.0016895926758361303)),
            "pols_waived": (10.851163565083352, 0.06567230228787693, (
                0.06523238270647305, 0.061496753002025124, 0.04294218199716943,
                0.01902290379577579, 0.0038027635786171553)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (1818036.9361432395, 14744.458887265135, (
                14744.458887265135, 10921.499495375901, 6062.018147471031,
                2111.8951163758825, 0.0)),
            "claims_diag_high": (56770.213626725264, 458.61458436283476, (
                458.61458436283476, 341.2968592304969, 189.4380671084697, 65.99672238674633,
                0.0)),
            "claims_diag_minor": (522881.850056324, 4430.480886907129, (
                4430.480886907129, 3176.737746869186, 1678.544654127688, 555.6462926572852,
                0.0)),
            "claims_diag_similar": (35711.56907413881, 333.24717249228235, (
                333.24717249228235, 202.1978646514482, 119.69377278622417,
                44.64604601889345, 0.0)),
            "claims_hosp": (307988.99271203723, 2214.9168236107807, (
                2214.9168236107807, 1827.9248141113485, 1105.015549367069,
                429.4668843283668, 0.0)),
            "claims_surgery": (507124.079984219, 3736.2035136233403, (
                3736.2035136233403, 3023.6735969451433, 1792.109041110029,
                682.1340763799554, 0.0)),
            "claims_treat": (624397.3602737775, 5031.635753980247, (
                5031.635753980247, 3804.695941145476, 2072.05423886789, 716.3803277830369,
                0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (143095.49320950636, 1081.9641204131724, (
                1081.9641204131724, 826.1323168420181, 510.76451234766967,
                210.53418870626348, 0.0)),
            "claim_expenses": (34183.15543398563, 254.44800411109918, (
                254.44800411109918, 202.49127155546205, 120.74340233851385,
                46.052131723644536, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-4050189.6505139535, 32285.96974676602, (
                -32285.96974676602, -24326.64990672648, -13650.381385524584,
                -4862.751786360074, 0.0)),
        },
        "result_pols": {
            "pols_if": (50.344029797237624, 0.432785648165269, (
                0.432785648165269, 0.29930139694399427, 0.1643156075846955,
                0.060142254277176566, 0.01034460758469151)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (33.85282834983207, 0.3317604070821705, (
                0.3317604070821705, 0.20510102815224254, 0.09965498870299758,
                0.032079268488340494, 0.004852251330238225)),
            "pols_minor": (5.640037882322201, 0.03588092800235167, (
                0.03579285837662543, 0.03270361578972663, 0.021718436884528486,
                0.009040081993060278, 0.0016895926758361303)),
            "pols_waived": (10.851163565083352, 0.06567230228787693, (
                0.06523238270647305, 0.061496753002025124, 0.04294218199716943,
                0.01902290379577579, 0.0038027635786171553)),
            "pols_death": (0.3962438380860041, 0.0019767530885723664, (
                0.0016367498487865502, 0.0018038833277571609, 0.0017398089824856436,
                0.0011371684048531753, 0.0)),
            "pols_lapse": (0.026197202494572386, 0.0002448115073831019, (
                0.0002448115073831019, 0.00015802183257418128, 8.027859359142765e-05,
                2.6968814283866372e-05, 0.0)),
            "pols_maturity": (0.01034460758469151, 0.01034460758469151, (
                0.0, 0.0, 0.0, 0.0, 0.01034460758469151)),
            "diag_gen": (0.060601231204774654, 0.0004914819629088378, (
                0.0004914819629088378, 0.0003640499831791967, 0.00020206727158236768,
                7.039650387919608e-05, 0.0)),
            "diag_high": (0.0018923404542241754, 1.5287152812094492e-05, (
                1.5287152812094492e-05, 1.1376561974349897e-05, 6.31460223694899e-06,
                2.1998907462248775e-06, 0.0)),
            "diag_minor": (0.029048991669795774, 0.00024613782705039606, (
                0.00024613782705039606, 0.00017648543038162147, 9.325248078487156e-05,
                3.0869238480960286e-05, 0.0)),
            "diag_similar": (0.005951928179023135, 5.5541195415380386e-05, (
                5.5541195415380386e-05, 3.36996441085747e-05, 1.9948962131037367e-05,
                7.441007669815574e-06, 0.0)),
            "similar_avail": (255.87398418683398, 0.950043355422632, (
                0.950043355422632, 0.9421239540462341, 0.9341414334221266,
                0.9257273324268622, 0.9172290909029082)),
            "inc_rate": (8.305911314967712, 0.032076, (
                0.024938299533151152, 0.02868268254131158, 0.031191775410525792, 0.032076,
                0.032076)),
            "mort_rate": (36.67765584, 0.33205248, (
                0.03685636, 0.060889, 0.11012968, 0.19501552, 0.33205248)),
            "lapse_rate": (2.192, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_std_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "surr_chg_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    18: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.01034460758469151, 0.01034460758469151, (
                0.01034460758469151,)),
            "pols_healthy": (0.004852251330238222, 0.004852251330238222, (
                0.004852251330238222,)),
            "pols_minor": (0.0016895926758361318, 0.0016895926758361318, (
                0.0016895926758361318,)),
            "pols_waived": (0.0038027635786171553, 0.0038027635786171553, (
                0.0038027635786171553,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_diag_gen": (0.0, 0.0, (
                0.0,)),
            "claims_diag_high": (0.0, 0.0, (
                0.0,)),
            "claims_diag_minor": (0.0, 0.0, (
                0.0,)),
            "claims_diag_similar": (0.0, 0.0, (
                0.0,)),
            "claims_hosp": (0.0, 0.0, (
                0.0,)),
            "claims_surgery": (0.0, 0.0, (
                0.0,)),
            "claims_treat": (0.0, 0.0, (
                0.0,)),
            "claims_death": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (0.0, 0.0, (
                0.0,)),
            "expenses": (0.0, 0.0, (
                0.0,)),
            "claim_expenses": (0.0, 0.0, (
                0.0,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (0.0, 0.0, (
                0.0,)),
        },
        "result_pols": {
            "pols_if": (0.01034460758469151, 0.01034460758469151, (
                0.01034460758469151,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_healthy": (0.004852251330238222, 0.004852251330238222, (
                0.004852251330238222,)),
            "pols_minor": (0.0016895926758361318, 0.0016895926758361318, (
                0.0016895926758361318,)),
            "pols_waived": (0.0038027635786171553, 0.0038027635786171553, (
                0.0038027635786171553,)),
            "pols_death": (0.0, 0.0, (
                0.0,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.01034460758469151, 0.01034460758469151, (
                0.01034460758469151,)),
            "diag_gen": (0.0, 0.0, (
                0.0,)),
            "diag_high": (0.0, 0.0, (
                0.0,)),
            "diag_minor": (0.0, 0.0, (
                0.0,)),
            "diag_similar": (0.0, 0.0, (
                0.0,)),
            "similar_avail": (0.9172290909029082, 0.9172290909029082, (
                0.9172290909029082,)),
            "inc_rate": (0.032076, 0.032076, (
                0.032076,)),
            "mort_rate": (0.33205248, 0.33205248, (
                0.33205248,)),
            "lapse_rate": (0.008, 0.008, (
                0.008,)),
            "av_pp": (0.0, 0.0, (
                0.0,)),
            "cv_pp": (0.0, 0.0, (
                0.0,)),
            "cv_std_pp": (0.0, 0.0, (
                0.0,)),
            "surr_chg_pp": (0.0, 0.0, (
                0.0,)),
        },
    },
    19: {"rows": 657, "months": (0, 164, 328, 492, 656),
        "result_cf": {
            "pols_if": (353.2169595093629, 0.8411506473840065, (
                0.8411506473840065, 0.7504502248832716, 0.6091676704945119,
                0.3536297951122725, 0.04328948790087525)),
            "pols_healthy": (313.7554490509732, 0.8269462741019435, (
                0.8269462741019435, 0.6981439240184661, 0.5241169828859044,
                0.27216461655651647, 0.029311323614445585)),
            "pols_minor": (16.31150339579, 0.03682474790742653, (
                0.007363600647554969, 0.02594749339886682, 0.03653795666255766,
                0.02832355203891404, 0.004164555675010705)),
            "pols_waived": (23.150007062599702, 0.0569645266425021, (
                0.0068407726345079845, 0.026358807465938716, 0.0485127309460499,
                0.05314162651684198, 0.009813608611418962)),
            "premiums": (7270990.624191367, 45052.733236472915, (
                45052.733236472915, 39100.93654053598, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (4110058.9192763884, 9264.331295992195, (
                4315.654671268004, 6348.349626599783, 8651.795526346063, 6924.831882913146,
                0.0)),
            "claims_diag_high": (130201.04149757093, 261.07914485582063, (
                202.96395731210907, 223.572312936775, 255.97028184455814,
                187.15761845711205, 0.0)),
            "claims_diag_minor": (1270798.4039710057, 2717.466620587644, (
                2515.2950397241493, 2713.9029609668955, 2325.3500135024155,
                1321.9050775116832, 0.0)),
            "claims_diag_similar": (236856.45268662754, 927.83370989647, (
                927.83370989647, 490.90568442593803, 320.9866748053515, 144.04561281741422,
                0.0)),
            "claims_hosp": (728104.9886126505, 1548.2705052304009, (
                668.5450824199246, 1129.5133853531509, 1511.7949257364542,
                1264.566518272049, 0.0)),
            "claims_surgery": (1195366.271491821, 2513.431681605046, (
                1196.4956500365895, 1893.9130200178886, 2469.5306881536358,
                2015.3014916358463, 0.0)),
            "claims_treat": (1458239.7732212406, 2943.023173989331, (
                1979.9963790009945, 2519.809230179717, 2941.1849620863495,
                2147.8275939918017, 0.0)),
            "claims_death": (2966200.4229438067, 10005.63449216748, (
                231.95170316975407, 2381.342744927075, 6251.525178887267, 9305.91426221711,
                0.0)),
            "claims_lapse": (499328.8315494952, 2281.3922516583393, (
                0.0, 0.0, 1592.9749617555394, 499.09623755486524, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1363106.4362800498, 2621.5093947095943, (
                2102.8766184600163, 2426.9684668363575, 2599.450146935119,
                1991.1129653019243, 0.0)),
            "claim_expenses": (84187.07934658254, 172.47597933638644, (
                100.18393585926812, 136.18219422183336, 169.73703851458805,
                136.32964787574687, 0.0)),
            "commissions": (218129.718725741, 1351.5819970941875, (
                1351.5819970941875, 1173.0280962160793, 0.0, 0.0, 0.0)),
            "net_cf": (-6989587.715411613, 31323.819681481575, (
                29459.354492231447, 17663.448817854485, -29090.300398567342,
                -25938.088908548696, 0.0)),
        },
        "result_pols": {
            "pols_if": (353.2169595093629, 0.8411506473840065, (
                0.8411506473840065, 0.7504502248832716, 0.6091676704945119,
                0.3536297951122725, 0.04328948790087525)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (313.7554490509732, 0.8269462741019435, (
                0.8269462741019435, 0.6981439240184661, 0.5241169828859044,
                0.27216461655651647, 0.029311323614445585)),
            "pols_minor": (16.31150339579, 0.03682474790742653, (
                0.007363600647554969, 0.02594749339886682, 0.03653795666255766,
                0.02832355203891404, 0.004164555675010705)),
            "pols_waived": (23.150007062599702, 0.0569645266425021, (
                0.0068407726345079845, 0.026358807465938716, 0.0485127309460499,
                0.05314162651684198, 0.009813608611418962)),
            "pols_death": (0.6025246752177703, 0.0021493660434165323, (
                9.681778806650403e-05, 0.00026572522431442437, 0.0007349933785977808,
                0.0018637394517027712, 0.0)),
            "pols_lapse": (0.1953364842653611, 0.00117651253213684, (
                0.00117651253213684, 6.0335479809714134e-05, 0.00037457292921621866,
                0.00019991272687823073, 0.0)),
            "pols_maturity": (0.04328948790087525, 0.04328948790087525, (
                0.0, 0.0, 0.0, 0.0, 0.04328948790087525)),
            "diag_gen": (0.1370019639758796, 0.00030881104319973983, (
                0.00014385515570893346, 0.00021161165421999277, 0.0002883931842115354,
                0.0002308277294304382, 0.0)),
            "diag_high": (0.0043400347165856975, 8.702638161860687e-06, (
                6.765465243736969e-06, 7.452410431225834e-06, 8.532342728151939e-06,
                6.238587281903735e-06, 0.0)),
            "diag_minor": (0.07059991133172255, 0.00015097036781042467, (
                0.00013973861331800831, 0.0001507723867203831, 0.0001291861118612453,
                7.343917097287129e-05, 0.0)),
            "diag_similar": (0.03947607544777126, 0.00015463895164941166, (
                0.00015463895164941166, 8.181761407098967e-05, 5.349777913422525e-05,
                2.4007602136235704e-05, 0.0)),
            "similar_avail": (623.6436495948378, 0.9881313438078628, (
                0.9881313438078628, 0.9621264154770345, 0.9462295166960193,
                0.9344996457486967, 0.92290007022868)),
            "inc_rate": (6.0188339063612375, 0.013170000000000003, (
                0.004096520962963573, 0.0060977436563023615, 0.009129013113313546,
                0.012453860614331758, 0.01317)),
            "mort_rate": (27.535889140000002, 0.26026582, (
                0.00063777, 0.00265108, 0.01152086, 0.05715715, 0.26026582)),
            "lapse_rate": (4.831404897065385, 0.01679538568182632, (
                0.01679538568182632, 0.001, 0.008, 0.008, 0.008)),
            "av_pp": (3934223233.221467, 9494761.757903427, (
                2395755.0342962462, 8961673.665234378, 8505553.057925388, 4993141.210653095,
                0.0)),
            "cv_pp": (1456014174.690287, 4747380.878951713, (
                0.0, 0.0, 4252776.528962694, 2496570.6053265473, 0.0)),
            "cv_std_pp": (3932468233.221467, 9494761.757903427, (
                2228612.177153389, 8961673.665234378, 8505553.057925388, 4993141.210653095,
                0.0)),
            "surr_chg_pp": (1755000.0, 167142.85714285716, (
                167142.85714285716, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    20: {"rows": 601, "months": (0, 150, 300, 450, 600),
        "result_cf": {
            "pols_if": (203.12748721992787, 0.6866016885007263, (
                0.6866016885007263, 0.51324244592095, 0.3597905843089143,
                0.1479813803083388, 0.008593627756597853)),
            "pols_healthy": (176.24551588169598, 0.6742823696200612, (
                0.6742823696200612, 0.4747485099151674, 0.2858373686262278,
                0.09263818937445452, 0.004158481654684633)),
            "pols_minor": (9.039643694988886, 0.027064272961936347, (
                0.002925730883812568, 0.012195356423165144, 0.025885853462652816,
                0.019112665870051636, 0.0014482197943353594)),
            "pols_waived": (17.842327643243017, 0.04997378126776967, (
                0.009393587996852575, 0.02629857958261743, 0.0480673622200337,
                0.036230525063832626, 0.0029869263075778607)),
            "premiums": (11487332.278264621, 41986.90223124017, (
                41986.90223124017, 30190.51971297662, 19326.839769510596, 6928.553025159381,
                0.0)),
            "claims_diag_gen": (4192950.1229284843, 12077.166115869864, (
                4469.206278727907, 8046.734215691998, 11641.253761141152, 5503.930776875578,
                0.0)),
            "claims_diag_high": (130459.22187575951, 371.6051112575342, (
                150.98669860567256, 244.58158710310028, 360.9691088725939,
                171.99783677736178, 0.0)),
            "claims_diag_minor": (1217395.648408442, 3687.5191220446327, (
                938.0144328495558, 2445.877246265103, 3522.8723568446026,
                1538.6996615884088, 0.0)),
            "claims_diag_similar": (147335.1905282262, 412.89788270100496, (
                412.4911064734973, 351.6264833825114, 297.8126542922634, 106.47775092072457,
                0.0)),
            "claims_hosp": (605414.7691938399, 1690.6760201982677, (
                442.08158161867067, 1046.200995555093, 1690.177132454414, 974.7156716561425,
                0.0)),
            "claims_surgery": (1027881.3899826851, 2873.337071611591, (
                790.5772188696349, 1822.6006928589775, 2866.5650067322877,
                1589.2304658209043, 0.0)),
            "claims_treat": (1406601.3735494097, 4051.55355996052, (
                1261.0492903529148, 2693.5849730942214, 3935.121030771259,
                1879.4793427273783, 0.0)),
            "claims_death": (10192256.809251033, 34315.660565141545, (
                1259.8371968465399, 6773.5938039260445, 22291.337604481872,
                32505.49674369203, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (712801.0542602795, 1716.5042212518158, (
                1716.5042212518158, 1627.2888016511397, 1475.686473422932,
                769.7566292312302, 0.0)),
            "claim_expenses": (71462.77143468984, 198.11320914420799, (
                64.1856436156282, 129.3816256703334, 197.10273667826272, 107.10131240819686,
                0.0)),
            "commissions": (344619.96834793856, 1259.6070669372052, (
                1259.6070669372052, 905.7155913892985, 579.8051930853179,
                207.85659075478142, 0.0)),
            "net_cf": (-8561846.041496167, 41410.074490095794, (
                29222.361495091132, 4103.3336963888, -29531.863289266363,
                -38426.18975729336, 0.0)),
        },
        "result_pols": {
            "pols_if": (203.12748721992787, 0.6866016885007263, (
                0.6866016885007263, 0.51324244592095, 0.3597905843089143,
                0.1479813803083388, 0.008593627756597853)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (176.24551588169598, 0.6742823696200612, (
                0.6742823696200612, 0.4747485099151674, 0.2858373686262278,
                0.09263818937445452, 0.004158481654684633)),
            "pols_minor": (9.039643694988886, 0.027064272961936347, (
                0.002925730883812568, 0.012195356423165144, 0.025885853462652816,
                0.019112665870051636, 0.0014482197943353594)),
            "pols_waived": (17.842327643243017, 0.04997378126776967, (
                0.009393587996852575, 0.02629857958261743, 0.0480673622200337,
                0.036230525063832626, 0.0029869263075778607)),
            "pols_death": (0.5024979636347062, 0.0015310808428764754, (
                0.00020462757267284036, 0.00048020488033296405, 0.0011316947003882191,
                0.0014227946894825219, 0.0)),
            "pols_lapse": (0.17551009710942342, 0.0013712476730076873, (
                0.0013712476730076873, 0.0004494667703763796, 0.00012308757551328874,
                2.0095014371710476e-05, 0.0)),
            "pols_maturity": (0.008593627756597853, 0.008593627756597853, (
                0.0, 0.0, 0.0, 0.0, 0.008593627756597853)),
            "diag_gen": (0.13976500409761616, 0.00040257220386232884, (
                0.00014897354262426358, 0.00026822447385639993, 0.00038804179203803834,
                0.00018346435922918594, 0.0)),
            "diag_high": (0.004348640729191984, 1.2386837041917808e-05, (
                5.032889953522419e-06, 8.152719570103343e-06, 1.203230362908646e-05,
                5.733261225912059e-06, 0.0)),
            "diag_minor": (0.06763309157824679, 0.00020486217344692402, (
                5.2111912936086425e-05, 0.00013588206923695017, 0.00019571513093581124,
                8.548331453268938e-05, 0.0)),
            "diag_similar": (0.0245558650880377, 6.881631378350082e-05, (
                6.874851774558288e-05, 5.860441389708524e-05, 4.9635442382043895e-05,
                1.7746291820120764e-05, 0.0)),
            "similar_avail": (573.6844125930581, 0.9907354238997752, (
                0.9907354238997752, 0.9745571000358184, 0.9536824602939049,
                0.9357110242999455, 0.9172290909029082)),
            "inc_rate": (12.360396553508744, 0.032076, (
                0.003567, 0.010042773812818998, 0.023145058911136947, 0.030758846184250475,
                0.032076)),
            "mort_rate": (40.695470400000005, 0.33205248, (
                0.00257099, 0.00814691, 0.03012076, 0.09988308, 0.33205248)),
            "lapse_rate": (4.420337820147859, 0.024040000390186417, (
                0.024040000390186417, 0.011034341908548918, 0.0047465282184040915,
                0.002178652844857136, 0.008)),
            "av_pp": (11015936273.035038, 26687925.840085994, (
                6156732.352295329, 14105632.994044907, 19697306.70015067, 22846231.42325226,
                26687925.840085994)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_std_pp": (11015936273.035038, 26687925.840085994, (
                6156732.352295329, 14105632.994044907, 19697306.70015067, 22846231.42325226,
                26687925.840085994)),
            "surr_chg_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    21: {"rows": 817, "months": (0, 204, 408, 612, 816),
        "result_cf": {
            "pols_if": (458.2335414447078, 0.9176066035829232, (
                0.9176066035829232, 0.76514749483797, 0.6299580034304185,
                0.39405609910229505, 0.039553736387653526)),
            "pols_healthy": (416.22889203628233, 0.915953249774457, (
                0.915953249774457, 0.7318932550851477, 0.5575130541688615,
                0.308417882452932, 0.026459612436980307)),
            "pols_minor": (17.80612151245898, 0.03645417714245325, (
                0.0006960999960271787, 0.017311631686135295, 0.033827130336691574,
                0.03156674259810639, 0.003935648472484781)),
            "pols_waived": (24.198527895966386, 0.054541826147357884, (
                0.000957253812439045, 0.015942608066687007, 0.03861781892486542,
                0.054071474051256674, 0.00915847547818844)),
            "premiums": (11204910.224798486, 59582.20773508147, (
                59582.20773508147, 48698.31764013339, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (6996999.775705898, 14029.350749436433, (
                2779.251904061209, 7827.756291562386, 11727.721191067174,
                12522.018896055055, 0.0)),
            "claims_diag_high": (239201.70889461256, 395.41788640216214, (
                190.82891594786472, 339.2027726343701, 373.49430544799924,
                338.4329431366231, 0.0)),
            "claims_diag_minor": (2355624.7746205954, 4238.67586039129, (
                1267.2568090733473, 4150.3985952393405, 3928.8880659687225,
                2394.11814249831, 0.0)),
            "claims_diag_similar": (567232.0541856254, 1458.7354507962445, (
                1012.4548711098302, 1330.4013729899864, 601.0541254585684,
                253.1600698362213, 0.0)),
            "claims_hosp": (1277340.436118137, 2424.387231314262, (
                254.95973309472262, 1385.5857048638804, 2150.2881067149196,
                2242.979830359277, 0.0)),
            "claims_surgery": (2096438.7268641416, 3913.2325931610117, (
                516.1669243071862, 2368.0019641643703, 3514.582314103316,
                3583.4760964620264, 0.0)),
            "claims_treat": (2543953.1167033403, 4448.227062263944, (
                971.7257612566917, 3361.6469089364045, 4193.090618800761,
                3864.0226094320747, 0.0)),
            "claims_death": (1819268.4290035707, 6269.751534060782, (
                38.25350349036658, 1497.8214267271844, 4428.697790628282, 3745.219879461222,
                0.0)),
            "claims_lapse": (750739.6321092306, 3063.711668569077, (
                0.0, 0.0, 2051.4467332976737, 282.6183465531446, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2008583.4010129047, 3124.5274471280172, (
                2294.016508957308, 2678.478035158619, 3087.8588962661615,
                2704.6235317743103, 0.0)),
            "claim_expenses": (91035.30771794329, 161.29195089888984, (
                36.5168302804856, 113.21788321927761, 148.32780338214684,
                145.57975205097526, 0.0)),
            "commissions": (336147.30674395454, 1787.4662320524442, (
                1787.4662320524442, 1460.9495292040017, 0.0, 0.0, 0.0)),
            "net_cf": (-9877654.444881465, 48433.309741450015, (
                48433.309741450015, 22184.857155433572, -36205.44995113572,
                -32076.250097619242, 0.0)),
        },
        "result_pols": {
            "pols_if": (458.2335414447078, 0.9176066035829232, (
                0.9176066035829232, 0.76514749483797, 0.6299580034304185,
                0.39405609910229505, 0.039553736387653526)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (416.22889203628233, 0.915953249774457, (
                0.915953249774457, 0.7318932550851477, 0.5575130541688615,
                0.308417882452932, 0.026459612436980307)),
            "pols_minor": (17.80612151245898, 0.03645417714245325, (
                0.0006960999960271787, 0.017311631686135295, 0.033827130336691574,
                0.03156674259810639, 0.003935648472484781)),
            "pols_waived": (24.198527895966386, 0.054541826147357884, (
                0.000957253812439045, 0.015942608066687007, 0.03861781892486542,
                0.054071474051256674, 0.00915847547818844)),
            "pols_death": (0.5644978499918518, 0.0019662326934125124, (
                2.9844075321123498e-05, 0.0001285241082278719, 0.0004267031781196607,
                0.001500934944800229, 0.0)),
            "pols_lapse": (0.31355501720341805, 0.002381846134020639, (
                0.002381846134020639, 6.244281620649476e-05, 0.000395312067892142,
                0.00022652435159256884, 0.0)),
            "pols_maturity": (0.039553736387653526, 0.039553736387653526, (
                0.0, 0.0, 0.0, 0.0, 0.039553736387653526)),
            "diag_gen": (0.13993999551411795, 0.0002805870149887287, (
                5.558503808122418e-05, 0.00015655512583124772, 0.00023455442382134346,
                0.0002504403779211011, 0.0)),
            "diag_high": (0.004784034177892251, 7.908357728043244e-06, (
                3.816578318957294e-06, 6.7840554526874026e-06, 7.469886108959985e-06,
                6.768658862732462e-06, 0.0)),
            "diag_minor": (0.07852082582068651, 0.00014128919534637634, (
                4.224189363577824e-05, 0.00013834661984131133, 0.00013096293553229075,
                7.980393808327701e-05, 0.0)),
            "diag_similar": (0.056723205418562544, 0.00014587354507962445, (
                0.000101245487110983, 0.00013304013729899865, 6.010541254585684e-05,
                2.531600698362213e-05, 0.0)),
            "similar_avail": (771.4912141196228, 0.9976381870056686, (
                0.9976381870056686, 0.9645219677775678, 0.9384814395607363,
                0.9222054596605466, 0.9081809903790506)),
            "inc_rate": (6.450041512507365, 0.013170000000000003, (
                0.0012810543929137278, 0.004775385586587443, 0.007577599828438667,
                0.01194242905590514, 0.01317)),
            "mort_rate": (27.59873158, 0.26026582, (
                0.00025682, 0.00092824, 0.00580733, 0.04064964, 0.26026582)),
            "lapse_rate": (6.775604859897401, 0.030741899007943087, (
                0.030741899007943087, 0.001, 0.008, 0.008, 0.008)),
            "av_pp": (5188889759.30474, 12285284.077880966, (
                1281778.8146812152, 11654011.433182346, 10378872.288095167,
                2495257.967332956, 0.0)),
            "cv_pp": (1866792859.6598706, 6142642.038940483, (
                0.0, 0.0, 5189436.144047583, 1247628.983666478, 0.0)),
            "cv_std_pp": (5170480830.733311, 12285284.077880966, (
                678207.3861097866, 11654011.433182346, 10378872.288095167,
                2495257.967332956, 0.0)),
            "surr_chg_pp": (18408928.57142857, 603571.4285714286, (
                603571.4285714286, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    22: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.008288259306859683, 0.008288259306859683, (
                0.008288259306859683,)),
            "pols_healthy": (0.0038620348135137853, 0.0038620348135137853, (
                0.0038620348135137853,)),
            "pols_minor": (0.00135046156824941, 0.00135046156824941, (
                0.00135046156824941,)),
            "pols_waived": (0.003075762925096486, 0.003075762925096486, (
                0.003075762925096486,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_diag_gen": (0.0, 0.0, (
                0.0,)),
            "claims_diag_high": (0.0, 0.0, (
                0.0,)),
            "claims_diag_minor": (0.0, 0.0, (
                0.0,)),
            "claims_diag_similar": (0.0, 0.0, (
                0.0,)),
            "claims_hosp": (0.0, 0.0, (
                0.0,)),
            "claims_surgery": (0.0, 0.0, (
                0.0,)),
            "claims_treat": (0.0, 0.0, (
                0.0,)),
            "claims_death": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (0.0, 0.0, (
                0.0,)),
            "expenses": (0.0, 0.0, (
                0.0,)),
            "claim_expenses": (0.0, 0.0, (
                0.0,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (0.0, 0.0, (
                0.0,)),
        },
        "result_pols": {
            "pols_if": (0.008288259306859683, 0.008288259306859683, (
                0.008288259306859683,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_healthy": (0.0038620348135137853, 0.0038620348135137853, (
                0.0038620348135137853,)),
            "pols_minor": (0.00135046156824941, 0.00135046156824941, (
                0.00135046156824941,)),
            "pols_waived": (0.003075762925096486, 0.003075762925096486, (
                0.003075762925096486,)),
            "pols_death": (0.0, 0.0, (
                0.0,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.008288259306859683, 0.008288259306859683, (
                0.008288259306859683,)),
            "diag_gen": (0.0, 0.0, (
                0.0,)),
            "diag_high": (0.0, 0.0, (
                0.0,)),
            "diag_minor": (0.0, 0.0, (
                0.0,)),
            "diag_similar": (0.0, 0.0, (
                0.0,)),
            "similar_avail": (0.9091551167039104, 0.9091551167039104, (
                0.9091551167039104,)),
            "inc_rate": (0.032076, 0.032076, (
                0.032076,)),
            "mort_rate": (0.33205248, 0.33205248, (
                0.33205248,)),
            "lapse_rate": (0.008, 0.008, (
                0.008,)),
            "av_pp": (0.0, 0.0, (
                0.0,)),
            "cv_pp": (0.0, 0.0, (
                0.0,)),
            "cv_std_pp": (0.0, 0.0, (
                0.0,)),
            "surr_chg_pp": (0.0, 0.0, (
                0.0,)),
        },
    },
    23: {"rows": 301, "months": (0, 75, 150, 225, 300),
        "result_cf": {
            "pols_if": (91.96955304531836, 0.7036575778928631, (
                0.7036575778928631, 0.49807136466075924, 0.27744383650306437,
                0.09900754208432458, 0.015247140766548897)),
            "pols_healthy": (69.43696433314389, 0.6119354396386237, (
                0.6119354396386237, 0.38427780747000356, 0.1870799487644521,
                0.05787281987273217, 0.007738955996403621)),
            "pols_minor": (8.139048837930524, 0.042041198923618364, (
                0.03466272342895456, 0.04198575200179442, 0.03210016282647396,
                0.013927276947643395, 0.0024142979099421556)),
            "pols_waived": (14.39353987424394, 0.07182437156902863, (
                0.05705941482528484, 0.07180780518896125, 0.05826372491213833,
                0.02720744526394901, 0.00509388686020312)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (5738406.109365871, 40245.985149765314, (
                40245.985149765314, 32175.754616648457, 17992.099377077535,
                6146.256569245161, 0.0)),
            "claims_diag_high": (178992.76593886054, 1247.9375240237307, (
                1247.9375240237307, 1005.4923317702641, 562.2531055336729,
                192.07051778891127, 0.0)),
            "claims_diag_minor": (1715562.083269256, 12569.912597720484, (
                12569.912597720484, 9782.222233250592, 5178.927031382918, 1670.695713213981,
                0.0)),
            "claims_diag_similar": (115086.84109049088, 999.7855905931372, (
                999.7855905931372, 570.9172025087904, 342.672321684873, 126.26181084225462,
                0.0)),
            "claims_hosp": (859208.011917977, 5061.531995792868, (
                5039.962649441361, 4661.436514739726, 2963.8263724722656,
                1149.2942605700193, 0.0)),
            "claims_surgery": (1453628.7893755126, 8866.63691797775, (
                8860.47396510324, 7959.99889216271, 4908.654031715488, 1854.4072205379487,
                0.0)),
            "claims_treat": (1990647.2738252454, 13729.623521831956, (
                13729.623521831956, 11239.386716607436, 6220.344363906843,
                2106.289472094632, 0.0)),
            "claims_death": (9273065.191620147, 59166.84575012844, (
                56823.682924682726, 55376.40657822943, 34192.34107476401, 6596.908829290784,
                0.0)),
            "claims_lapse": (492861.365328609, 5681.1289468013365, (
                5681.1289468013365, 2908.9223860872817, 934.2582341035175,
                91.83488498678257, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (265371.2108862528, 1759.1439447321577, (
                1759.1439447321577, 1402.2731324812064, 879.6646727424096,
                353.51787615921637, 0.0)),
            "claim_expenses": (58691.12593037239, 364.8811637990536, (
                364.8811637990536, 319.6188023980907, 197.7391775620871, 74.88082168029021,
                0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-22141520.768548593, 147322.5179784945, (
                -147322.5179784945, -127402.42940688398, -74372.77976294562,
                -20362.417976409983, 0.0)),
        },
        "result_pols": {
            "pols_if": (91.96955304531836, 0.7036575778928631, (
                0.7036575778928631, 0.49807136466075924, 0.27744383650306437,
                0.09900754208432458, 0.015247140766548897)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (69.43696433314389, 0.6119354396386237, (
                0.6119354396386237, 0.38427780747000356, 0.1870799487644521,
                0.05787281987273217, 0.007738955996403621)),
            "pols_minor": (8.139048837930524, 0.042041198923618364, (
                0.03466272342895456, 0.04198575200179442, 0.03210016282647396,
                0.013927276947643395, 0.0024142979099421556)),
            "pols_waived": (14.39353987424394, 0.07182437156902863, (
                0.05705941482528484, 0.07180780518896125, 0.05826372491213833,
                0.02720744526394901, 0.00509388686020312)),
            "pols_death": (0.6369006775885615, 0.0028817802820286917, (
                0.0021553455869999455, 0.002697619066958559, 0.0026554750682178585,
                0.00169442034223985, 0.0)),
            "pols_lapse": (0.0515097595377514, 0.00043097509962160827, (
                0.00043097509962160827, 0.0002834118346746124, 0.00014511433671736423,
                4.717570040014947e-05, 0.0)),
            "pols_maturity": (0.015247140766548897, 0.015247140766548897, (
                0.0, 0.0, 0.0, 0.0, 0.015247140766548897)),
            "diag_gen": (0.11476812218731741, 0.0008049197029953064, (
                0.0008049197029953064, 0.0006435150923329692, 0.0003598419875415507,
                0.0001229251313849032, 0.0)),
            "diag_high": (0.003579855318777211, 2.4958750480474613e-05, (
                2.4958750480474613e-05, 2.0109846635405283e-05, 1.1245062110673457e-05,
                3.841410355778225e-06, 0.0)),
            "diag_minor": (0.05718540277564186, 0.0004189970865906828, (
                0.0004189970865906828, 0.00032607407444168636, 0.00017263090104609728,
                5.5689857107132706e-05, 0.0)),
            "diag_similar": (0.011508684109049089, 9.997855905931372e-05, (
                9.997855905931372e-05, 5.709172025087904e-05, 3.42672321684873e-05,
                1.2626181084225462e-05, 0.0)),
            "similar_avail": (290.0001896255372, 0.9822164339392976, (
                0.9822164339392976, 0.9726197534464539, 0.9637072964541495,
                0.9541898038607921, 0.9446723875936599)),
            "inc_rate": (8.946766367785614, 0.032076, (
                0.023145058911136947, 0.028284578509185223, 0.030758846184250475, 0.032076,
                0.032076)),
            "mort_rate": (37.54951632, 0.33205248, (
                0.03012076, 0.0550951, 0.09988308, 0.17767609, 0.33205248)),
            "lapse_rate": (2.4080000000000004, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "av_pp": (3743095743.3912673, 26364070.461561747, (
                26364070.461561747, 20527882.256060626, 12876167.238019358,
                3893313.049210886, 0.0)),
            "cv_pp": (1871547871.6956336, 13182035.230780873, (
                13182035.230780873, 10263941.128030313, 6438083.619009679,
                1946656.524605443, 0.0)),
            "cv_std_pp": (3743095743.3912673, 26364070.461561747, (
                26364070.461561747, 20527882.256060626, 12876167.238019358,
                3893313.049210886, 0.0)),
            "surr_chg_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    24: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.045410309828084375, 0.045410309828084375, (
                0.045410309828084375,)),
            "pols_healthy": (0.032526125789664385, 0.032526125789664385, (
                0.032526125789664385,)),
            "pols_minor": (0.0038067971780114166, 0.0038067971780114166, (
                0.0038067971780114166,)),
            "pols_waived": (0.009077386860408572, 0.009077386860408572, (
                0.009077386860408572,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_diag_gen": (0.0, 0.0, (
                0.0,)),
            "claims_diag_high": (0.0, 0.0, (
                0.0,)),
            "claims_diag_minor": (0.0, 0.0, (
                0.0,)),
            "claims_diag_similar": (0.0, 0.0, (
                0.0,)),
            "claims_hosp": (0.0, 0.0, (
                0.0,)),
            "claims_surgery": (0.0, 0.0, (
                0.0,)),
            "claims_treat": (0.0, 0.0, (
                0.0,)),
            "claims_death": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (0.0, 0.0, (
                0.0,)),
            "expenses": (0.0, 0.0, (
                0.0,)),
            "claim_expenses": (0.0, 0.0, (
                0.0,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (0.0, 0.0, (
                0.0,)),
        },
        "result_pols": {
            "pols_if": (0.045410309828084375, 0.045410309828084375, (
                0.045410309828084375,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_healthy": (0.032526125789664385, 0.032526125789664385, (
                0.032526125789664385,)),
            "pols_minor": (0.0038067971780114166, 0.0038067971780114166, (
                0.0038067971780114166,)),
            "pols_waived": (0.009077386860408572, 0.009077386860408572, (
                0.009077386860408572,)),
            "pols_death": (0.0, 0.0, (
                0.0,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.045410309828084375, 0.045410309828084375, (
                0.045410309828084375,)),
            "diag_gen": (0.0, 0.0, (
                0.0,)),
            "diag_high": (0.0, 0.0, (
                0.0,)),
            "diag_minor": (0.0, 0.0, (
                0.0,)),
            "diag_similar": (0.0, 0.0, (
                0.0,)),
            "similar_avail": (0.9530639825461872, 0.9530639825461872, (
                0.9530639825461872,)),
            "inc_rate": (0.01317, 0.01317, (
                0.01317,)),
            "mort_rate": (0.26026582, 0.26026582, (
                0.26026582,)),
            "lapse_rate": (0.008, 0.008, (
                0.008,)),
            "av_pp": (25114052.68054316, 25114052.68054316, (
                25114052.68054316,)),
            "cv_pp": (0.0, 0.0, (
                0.0,)),
            "cv_std_pp": (25114052.68054316, 25114052.68054316, (
                25114052.68054316,)),
            "surr_chg_pp": (0.0, 0.0, (
                0.0,)),
        },
    },
    25: {"rows": 597, "months": (0, 149, 298, 447, 596),
        "result_cf": {
            "pols_if": (271.3659277919113, 0.8340894363898488, (
                0.8340894363898488, 0.7103570768432519, 0.5022137443112591,
                0.19652461054196924, 0.01087882755228865)),
            "pols_healthy": (236.35690831350723, 0.8241838479994398, (
                0.8241838479994398, 0.6623054482379265, 0.4012721856562685,
                0.12246696973484529, 0.0051272896561351585)),
            "pols_minor": (12.1355436847076, 0.03748111417887189, (
                0.002571182825608554, 0.01659522207258095, 0.03629943207693803,
                0.025206144637860695, 0.00177820334597202)),
            "pols_waived": (22.873475793696436, 0.06766437720180193, (
                0.007334405564800493, 0.03145640653274442, 0.06464212657805254,
                0.048851496169263264, 0.003973334550181471)),
            "premiums": (4396948.846787775, 28109.67104805164, (
                28109.67104805164, 23082.622790557252, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag_high": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag_minor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag_similar": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_hosp": (817476.4546147602, 2366.0603015473507, (
                511.1712415158181, 1427.2866774329418, 2362.3450709511662,
                1299.281232178534, 0.0)),
            "claims_surgery": (1393966.2141086115, 4039.212971911823, (
                935.3150974714521, 2510.068099599675, 4016.5762728165005, 2116.021220778716,
                0.0)),
            "claims_treat": (1937571.7012141538, 5798.987105362572, (
                1589.4590469145874, 3815.1172044981445, 5568.019547854544,
                2493.7048256339467, 0.0)),
            "claims_death": (3491656.391607126, 11558.735228939464, (
                441.62058982195015, 4196.584797038598, 10572.66879410398, 8109.23149025615,
                0.0)),
            "claims_lapse": (252724.5061680436, 1570.1397675684677, (
                0.0, 0.0, 976.8641936656792, 209.6446329721198, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (954210.5058497371, 2300.5386165340437, (
                2085.223590974622, 2252.2613347897245, 2019.4482338716402,
                1022.2645677217141, 0.0)),
            "claim_expenses": (91846.60234773823, 266.7359134594187, (
                62.480610463170166, 164.4939028666988, 264.6604869749728, 138.8939888074744,
                0.0)),
            "commissions": (131908.46540363328, 843.2901314415492, (
                843.2901314415492, 692.4786837167176, 0.0, 0.0, 0.0)),
            "net_cf": (-4674411.994526029, 25951.65053774688, (
                21641.11073944849, 8024.332090614753, -25780.582600238482,
                -15389.041958348655, 0.0)),
        },
        "result_pols": {
            "pols_if": (271.3659277919113, 0.8340894363898488, (
                0.8340894363898488, 0.7103570768432519, 0.5022137443112591,
                0.19652461054196924, 0.01087882755228865)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (236.35690831350723, 0.8241838479994398, (
                0.8241838479994398, 0.6623054482379265, 0.4012721856562685,
                0.12246696973484529, 0.0051272896561351585)),
            "pols_minor": (12.1355436847076, 0.03748111417887189, (
                0.002571182825608554, 0.01659522207258095, 0.03629943207693803,
                0.025206144637860695, 0.00177820334597202)),
            "pols_waived": (22.873475793696436, 0.06766437720180193, (
                0.007334405564800493, 0.03145640653274442, 0.06464212657805254,
                0.048851496169263264, 0.003973334550181471)),
            "pols_death": (0.6804292772504434, 0.002077463060866062, (
                0.00024261753129783617, 0.000657749811393655, 0.0015782632144564835,
                0.0018909082715738022, 0.0)),
            "pols_lapse": (0.1427813315871181, 0.0011656273271120926, (
                0.0011656273271120926, 8.460522882976698e-05, 0.0002916479939751857,
                9.776975069816718e-05, 0.0)),
            "pols_maturity": (0.01087882755228865, 0.01087882755228865, (
                0.0, 0.0, 0.0, 0.0, 0.01087882755228865)),
            "diag_gen": (0.1922112428936039, 0.000576645673415137, (
                0.00018187118147674746, 0.0003739605711633736, 0.0005447014289832327,
                0.0002424389661257612, 0.0)),
            "diag_high": (0.005974544420110085, 1.7742943797388827e-05, (
                6.144296671511738e-06, 1.136658271013294e-05, 1.6889966790177764e-05,
                7.576217691430037e-06, 0.0)),
            "diag_minor": (0.09348066448122891, 0.00029382160725969906, (
                6.36970486926367e-05, 0.00018956443863205906, 0.00027475427280227756,
                0.00011300828054176094, 0.0)),
            "diag_similar": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "similar_avail": (597.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "inc_rate": (12.346128553508743, 0.032076, (
                0.003567, 0.010042773812818998, 0.023145058911136947, 0.030758846184250475,
                0.032076)),
            "mort_rate": (40.68518644, 0.33205248, (
                0.00257099, 0.00814691, 0.03012076, 0.09988308, 0.33205248)),
            "lapse_rate": (4.351404897065384, 0.01679538568182632, (
                0.01679538568182632, 0.0014963291626231198, 0.008, 0.008, 0.008)),
            "av_pp": (2867780063.789876, 7237370.43572398, (
                1820233.630519547, 6380214.36774992, 6698926.197646288, 4288537.742503416,
                533074.9978971559)),
            "cv_pp": (1040033725.5698842, 3618685.21786199, (
                0.0, 0.0, 3349463.098823144, 2144268.871251708, 266537.49894857797)),
            "cv_std_pp": (2866675063.789876, 7237370.43572398, (
                1714995.535281452, 6380214.36774992, 6698926.197646288, 4288537.742503416,
                533074.9978971559)),
            "surr_chg_pp": (1105000.0, 105238.09523809525, (
                105238.09523809525, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    26: {"rows": 517, "months": (0, 129, 258, 387, 516),
        "result_cf": {
            "pols_if": (262.08462674045666, 0.8115696218615167, (
                0.8115696218615167, 0.7246199446005672, 0.568738138862156,
                0.30417121498857685, 0.04647117224045104)),
            "pols_healthy": (231.88031138978337, 0.7869277910995822, (
                0.7869277910995822, 0.6649155857093726, 0.4857272040838353,
                0.23816082437262195, 0.033297942377754325)),
            "pols_minor": (12.032877588619545, 0.03298962497493697, (
                0.011874442261702069, 0.02694348732768424, 0.032901558008318184,
                0.02286905267130997, 0.004213069248288399)),
            "pols_waived": (18.171437762053735, 0.05209695098591609, (
                0.012767388500232367, 0.032760871563510444, 0.050109376770002524,
                0.04314133794464491, 0.008960160614408316)),
            "premiums": (22880457.225672454, 157444.50664113424, (
                157444.50664113424, 140576.26925251004, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (12517977.735024877, 34546.37250891256, (
                21911.611427502543, 28707.38990286753, 33867.41894739308, 20910.64883908953,
                0.0)),
            "claims_diag_high": (369424.6285454108, 973.2307554176033, (
                804.7184727799608, 902.7481101530669, 935.5640593202513, 565.152671326744,
                0.0)),
            "claims_diag_minor": (3368618.721616918, 9969.460622301944, (
                9969.460622301944, 9471.94165717796, 7253.347362306243, 4020.9531097780136,
                0.0)),
            "claims_diag_similar": (467255.9679569789, 2091.216121031677, (
                2091.216121031677, 1421.078252608211, 818.8143377314863, 439.2179991676387,
                0.0)),
            "claims_hosp": (1998850.3159922091, 5230.639514831261, (
                3164.169933467465, 4519.916949383978, 5225.424059557854, 3597.5746752465598,
                0.0)),
            "claims_surgery": (3317884.6159045813, 8645.268448071707, (
                5593.8056640668465, 7640.312735728904, 8620.089057761154,
                5789.8720891190005, 0.0)),
            "claims_treat": (4231746.206417471, 10982.118637541338, (
                8930.73038698983, 10428.256583046279, 10688.65742194578, 6463.13316540002,
                0.0)),
            "claims_death": (10057332.407099724, 37637.10272847171, (
                2241.23134803769, 13780.872400979744, 31654.533222431466,
                30756.549458439138, 0.0)),
            "claims_lapse": (2840005.284437989, 14268.594932171904, (
                7681.152496155093, 2403.9856284872953, 9583.644616711155, 2796.911110116312,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (906972.8424836666, 2286.934926424398, (
                2028.9240546537917, 2208.269172712504, 2155.0431389112814,
                1433.057503986732, 0.0)),
            "claim_expenses": (68583.34335855568, 177.8766385803715, (
                124.1929849145971, 159.5690508809234, 175.69587086265912, 117.6080346075524,
                0.0)),
            "commissions": (686413.7167701735, 4723.335199234027, (
                4723.335199234027, 4217.288077575301, 0.0, 0.0, 0.0)),
            "net_cf": (-17950608.5599361, 113361.34710405508, (
                88179.95792999878, 54714.640730908344, -110978.2320949324,
                -76890.67865627723, 0.0)),
        },
        "result_pols": {
            "pols_if": (262.08462674045666, 0.8115696218615167, (
                0.8115696218615167, 0.7246199446005672, 0.568738138862156,
                0.30417121498857685, 0.04647117224045104)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (231.88031138978337, 0.7869277910995822, (
                0.7869277910995822, 0.6649155857093726, 0.4857272040838353,
                0.23816082437262195, 0.033297942377754325)),
            "pols_minor": (12.032877588619545, 0.03298962497493697, (
                0.011874442261702069, 0.02694348732768424, 0.032901558008318184,
                0.02286905267130997, 0.004213069248288399)),
            "pols_waived": (18.171437762053735, 0.05209695098591609, (
                0.012767388500232367, 0.032760871563510444, 0.050109376770002524,
                0.04314133794464491, 0.008960160614408316)),
            "pols_death": (0.6247053261953512, 0.002323635666718346, (
                0.00022258358280280097, 0.000517950803909169, 0.0012541953597305386,
                0.0022217724512762645, 0.0)),
            "pols_lapse": (0.1403931234257124, 0.0007628388939614844, (
                0.0007628388939614844, 9.03532267501846e-05, 0.00037971694364041607,
                0.00020204152164474617, 0.0)),
            "pols_maturity": (0.04647117224045104, 0.04647117224045104, (
                0.0, 0.0, 0.0, 0.0, 0.04647117224045104)),
            "diag_gen": (0.12517977735024877, 0.00034546372508912563, (
                0.00021911611427502542, 0.0002870738990286753, 0.0003386741894739308,
                0.00020910648839089527, 0.0)),
            "diag_high": (0.0036942462854541087, 9.732307554176033e-06, (
                8.047184727799608e-06, 9.027481101530669e-06, 9.355640593202513e-06,
                5.65152671326744e-06, 0.0)),
            "diag_minor": (0.05614364536028198, 0.00016615767703836572, (
                0.00016615767703836572, 0.00015786569428629933, 0.00012088912270510405,
                6.701588516296688e-05, 0.0)),
            "diag_similar": (0.023362798397848945, 0.00010456080605158387, (
                0.00010456080605158387, 7.105391263041056e-05, 4.094071688657432e-05,
                2.1960899958381932e-05, 0.0)),
            "similar_avail": (497.93559470257577, 0.9867214930036963, (
                0.9867214930036963, 0.9730370186705091, 0.9617878401568479,
                0.9530153497082702, 0.9436259069440956)),
            "inc_rate": (5.322533846467309, 0.013170000000000003, (
                0.005824753056218772, 0.0078271041614217, 0.010820989166499746,
                0.012987194102234385, 0.01317)),
            "mort_rate": (27.372211059999998, 0.26026582, (
                0.00213045, 0.0065062, 0.02293816, 0.08010716, 0.26026582)),
            "lapse_rate": (3.5722795831860026, 0.01122439240065561, (
                0.01122439240065561, 0.0014963291626231198, 0.008, 0.008, 0.008)),
            "av_pp": (9362394694.897211, 30190955.23421012, (
                10069167.365426589, 26606527.679791845, 25238917.507422753,
                13843249.087354328, 0.0)),
            "cv_pp": (9362394694.897211, 30190955.23421012, (
                10069167.365426589, 26606527.679791845, 25238917.507422753,
                13843249.087354328, 0.0)),
            "cv_std_pp": (9362394694.897211, 30190955.23421012, (
                10069167.365426589, 26606527.679791845, 25238917.507422753,
                13843249.087354328, 0.0)),
            "surr_chg_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    27: {"rows": 361, "months": (0, 90, 180, 270, 360),
        "result_cf": {
            "pols_if": (144.14412557719663, 0.7069911833802092, (
                0.7069911833802092, 0.5879276747070811, 0.4208921697439665,
                0.21172958173017076, 0.046471172240451095)),
            "pols_healthy": (121.05704418343498, 0.6400245820679641, (
                0.6400245820679641, 0.5058742651355118, 0.3414086667944789,
                0.16126085215709365, 0.03329794237775436)),
            "pols_minor": (8.741195963798711, 0.032989624974936925, (
                0.029542348469276253, 0.0329879925005865, 0.02880226245918861,
                0.016983979473928355, 0.004213069248288398)),
            "pols_waived": (14.345885429962934, 0.052096950985916185, (
                0.037424252842968776, 0.04906541707098273, 0.05068124049029894,
                0.033484750099148745, 0.008960160614408333)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (8524727.217750585, 34546.37250891258, (
                31773.685116012693, 33827.56986824819, 28043.991290100817,
                14479.891172824258, 0.0)),
            "claims_diag_high": (237213.23658429185, 973.2307554176035, (
                962.8389429094756, 944.904186263916, 757.9457105432652, 391.3484100763312,
                0.0)),
            "claims_diag_minor": (1864701.4141304884, 9385.44847636104, (
                9385.44847636104, 7555.978344983316, 5450.68960152352, 2760.9470497816014,
                0.0)),
            "claims_diag_similar": (220224.96373109397, 1331.5918505572688, (
                1331.5918505572688, 888.0434494661714, 576.8661826551822, 309.1127337114201,
                0.0)),
            "claims_hosp": (1384081.499538744, 5230.639514831262, (
                4828.914746467677, 5230.312485954916, 4576.340878410754, 2637.9377693620495,
                0.0)),
            "claims_surgery": (2264426.5547204223, 8645.268448071709, (
                8115.378191168294, 8643.490333964713, 7432.162796594393, 4208.858327119522,
                0.0)),
            "claims_treat": (2718200.146337051, 10982.118637541349, (
                10833.588837782683, 10798.638444972552, 8656.605234332155,
                4521.932077474189, 0.0)),
            "claims_death": (8747114.056192456, 37637.10272847173, (
                20437.854075396997, 30329.553081283153, 37450.848593678515,
                20281.62713799446, 0.0)),
            "claims_lapse": (2138234.381369045, 14268.594932171894, (
                14268.594932171894, 10212.345167473719, 5316.151594022495,
                1314.4071000206834, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (444442.9050539525, 1767.8750808676225, (
                1767.477958450523, 1688.3602338759804, 1416.1636127673746,
                818.3240726418106, 0.0)),
            "claim_expenses": (46202.33618290517, 177.87663858037152, (
                170.1708633140227, 176.5921716502545, 150.95010930681877, 85.25125074823471,
                0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-28589568.711591035, 112870.98453614468, (
                -103875.54399059256, -110295.78776813687, -99828.71560393528,
                -51809.63710175455, 0.0)),
        },
        "result_pols": {
            "pols_if": (144.14412557719663, 0.7069911833802092, (
                0.7069911833802092, 0.5879276747070811, 0.4208921697439665,
                0.21172958173017076, 0.046471172240451095)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (121.05704418343498, 0.6400245820679641, (
                0.6400245820679641, 0.5058742651355118, 0.3414086667944789,
                0.16126085215709365, 0.03329794237775436)),
            "pols_minor": (8.741195963798711, 0.032989624974936925, (
                0.029542348469276253, 0.0329879925005865, 0.02880226245918861,
                0.016983979473928355, 0.004213069248288398)),
            "pols_waived": (14.345885429962934, 0.052096950985916185, (
                0.037424252842968776, 0.04906541707098273, 0.05068124049029894,
                0.033484750099148745, 0.008960160614408333)),
            "pols_death": (0.564478564566421, 0.002323635666718347, (
                0.0006769528793258705, 0.001166027098749772, 0.0019746911759731703,
                0.0021637139570297725, 0.0)),
            "pols_lapse": (0.09604144657333773, 0.00047261157593330463, (
                0.00047261157593330463, 0.00039261611192052714, 0.00028030760415463283,
                0.0001402254842860211, 0.0)),
            "pols_maturity": (0.046471172240451095, 0.046471172240451095, (
                0.0, 0.0, 0.0, 0.0, 0.046471172240451095)),
            "diag_gen": (0.08524727217750586, 0.0003454637250891258, (
                0.00031773685116012697, 0.0003382756986824819, 0.0002804399129010082,
                0.0001447989117282426, 0.0)),
            "diag_high": (0.0023721323658429183, 9.732307554176035e-06, (
                9.628389429094756e-06, 9.449041862639161e-06, 7.579457105432652e-06,
                3.9134841007633124e-06, 0.0)),
            "diag_minor": (0.031078356902174805, 0.00015642414127268399, (
                0.00015642414127268399, 0.0001259329724163886, 9.084482669205867e-05,
                4.6015784163026694e-05, 0.0)),
            "diag_similar": (0.011011248186554698, 6.657959252786345e-05, (
                6.657959252786345e-05, 4.440217247330857e-05, 2.884330913275911e-05,
                1.5455636685571005e-05, 0.0)),
            "similar_avail": (345.3245964067453, 0.9704321112575336, (
                0.9704321112575336, 0.9626729146630092, 0.9565857064695411,
                0.950173232712246, 0.9436259069440956)),
            "inc_rate": (4.238011788161913, 0.013170000000000003, (
                0.008626, 0.010518644408855686, 0.012280995073690078, 0.013170000000000003,
                0.01317)),
            "mort_rate": (26.665931619999995, 0.26026582, (
                0.00916224, 0.02045116, 0.05103425, 0.11173441, 0.26026582)),
            "lapse_rate": (2.888000000000001, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "av_pp": (6254443590.371799, 30190955.234210115, (
                30190955.234210115, 26011019.052475587, 18965420.542390347,
                9373525.124289516, 0.0)),
            "cv_pp": (6254443590.371799, 30190955.234210115, (
                30190955.234210115, 26011019.052475587, 18965420.542390347,
                9373525.124289516, 0.0)),
            "cv_std_pp": (6254443590.371799, 30190955.234210115, (
                30190955.234210115, 26011019.052475587, 18965420.542390347,
                9373525.124289516, 0.0)),
            "surr_chg_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    28: {"rows": 421, "months": (0, 105, 210, 315, 420),
        "result_cf": {
            "pols_if": (120.74346454948531, 0.6011782019013931, (
                0.6011782019013931, 0.464630689647231, 0.28360135188000346,
                0.10028159509571785, 0.00948429116702309)),
            "pols_healthy": (94.24213865641767, 0.5464469729210051, (
                0.5464469729210051, 0.377328402256645, 0.19572999802549146,
                0.05716719095947247, 0.0044423718437999506)),
            "pols_minor": (9.196168145744878, 0.0330413322216162, (
                0.018967956803150835, 0.031053705449332614, 0.030547927113530424,
                0.014198498801669752, 0.0015500209206046095)),
            "pols_waived": (17.305157747322763, 0.0605055020171043, (
                0.03576327217723723, 0.05624858194125335, 0.05732342674098155,
                0.028915905334575623, 0.0034918984026185303)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (1228196.849682756, 5005.494496765282, (
                3953.9323933032156, 4732.525587457436, 3464.0472976500855,
                1221.8082094011245, 0.0)),
            "claims_diag_high": (38069.84685343147, 154.01521528508553, (
                120.73076010086154, 146.2913628271232, 108.25147805156517,
                38.18150654378514, 0.0)),
            "claims_diag_minor": (363854.2458868719, 1527.432529927812, (
                1207.214717808474, 1430.58593363857, 1010.5310514918085, 330.065067098887,
                0.0)),
            "claims_diag_similar": (112108.96450570667, 568.8100329973697, (
                543.4728592708354, 471.6002072524595, 222.99045300274182, 87.00913654573964,
                0.0)),
            "claims_hosp": (187515.2754914685, 692.2473518129169, (
                492.5934830193952, 691.8133785546461, 572.917752201926, 233.5357940067429,
                0.0)),
            "claims_surgery": (315381.0757685158, 1179.1578050655853, (
                858.0916611037854, 1178.9508651545075, 949.1714740031913, 375.4606156598456,
                0.0)),
            "claims_treat": (418813.99564403674, 1676.8154221337097, (
                1266.1722360577423, 1645.8135296406565, 1200.5157114011595,
                417.0138156725361, 0.0)),
            "claims_death": (3409155.3202270074, 12061.45055723078, (
                5865.56254592796, 9504.984714217104, 11476.427757439607, 7354.407446209656,
                0.0)),
            "claims_lapse": (254534.651222975, 1505.7861323141176, (
                1505.7861323141176, 1055.171787561784, 505.45804623790417,
                122.08082986754661, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (374472.17249140976, 1502.945504753483, (
                1502.945504753483, 1360.9722655668263, 992.7758986033658, 419.5325944237251,
                0.0)),
            "claim_expenses": (64645.502442304336, 244.0404996438577, (
                185.9684633840227, 240.79586978817315, 191.09870158987835,
                75.86905213552933, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-6766747.900216484, 23512.02048118096, (
                -17502.47075704389, -22459.505501659285, -20694.185621673234,
                -10674.964067565117, 0.0)),
        },
        "result_pols": {
            "pols_if": (120.74346454948531, 0.6011782019013931, (
                0.6011782019013931, 0.464630689647231, 0.28360135188000346,
                0.10028159509571785, 0.00948429116702309)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (94.24213865641767, 0.5464469729210051, (
                0.5464469729210051, 0.377328402256645, 0.19572999802549146,
                0.05716719095947247, 0.0044423718437999506)),
            "pols_minor": (9.196168145744878, 0.0330413322216162, (
                0.018967956803150835, 0.031053705449332614, 0.030547927113530424,
                0.014198498801669752, 0.0015500209206046095)),
            "pols_waived": (17.305157747322763, 0.0605055020171043, (
                0.03576327217723723, 0.05624858194125335, 0.05732342674098155,
                0.028915905334575623, 0.0034918984026185303)),
            "pols_death": (0.5228131331702752, 0.001812697007685844, (
                0.0007356374782299972, 0.0012266496578235634, 0.0017069919529936538,
                0.001416689127059849, 0.0)),
            "pols_lapse": (0.0688807775640941, 0.0003777004181460017, (
                0.0003777004181460017, 0.0002723468056127957, 0.00015036261034182474,
                4.7033179915788466e-05, 0.0)),
            "pols_maturity": (0.00948429116702309, 0.00948429116702309, (
                0.0, 0.0, 0.0, 0.0, 0.00948429116702309)),
            "diag_gen": (0.12281968496827558, 0.0005005494496765281, (
                0.0003953932393303215, 0.0004732525587457436, 0.00034640472976500854,
                0.00012218082094011246, 0.0)),
            "diag_high": (0.0038069846853431466, 1.5401521528508554e-05, (
                1.2073076010086154e-05, 1.4629136282712322e-05, 1.0825147805156517e-05,
                3.8181506543785145e-06, 0.0)),
            "diag_minor": (0.060642374314478636, 0.000254572088321302, (
                0.00020120245296807897, 0.00023843098893976163, 0.00016842184191530142,
                5.501084451648117e-05, 0.0)),
            "diag_similar": (0.016015566357958096, 8.12585761424814e-05, (
                7.763897989583363e-05, 6.737145817892278e-05, 3.1855779000391685e-05,
                1.2429876649391375e-05, 0.0)),
            "similar_avail": (395.89742931852777, 0.9680558880359487, (
                0.9680558880359487, 0.9529730767056054, 0.939877836631699,
                0.9274203526577222, 0.9144956670750205)),
            "inc_rate": (11.099723083781205, 0.032076, (
                0.012806999648629655, 0.021480765009173463, 0.02868268254131158, 0.032076,
                0.032076)),
            "mort_rate": (39.71230836, 0.33205248, (
                0.01099055, 0.02461052, 0.060889, 0.14707316, 0.33205248)),
            "lapse_rate": (3.368000000000001, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "av_pp": (2687933220.752922, 8015947.391267306, (
                7973441.701258851, 7748736.286350691, 6723187.966593931, 5191264.128265568,
                3414316.2713421164)),
            "cv_pp": (1343966610.376461, 4007973.695633653, (
                3986720.8506294256, 3874368.1431753454, 3361593.9832969657,
                2595632.064132784, 1707158.1356710582)),
            "cv_std_pp": (2687933220.752922, 8015947.391267306, (
                7973441.701258851, 7748736.286350691, 6723187.966593931, 5191264.128265568,
                3414316.2713421164)),
            "surr_chg_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    29: {"rows": 614, "months": (0, 153, 306, 459, 613),
        "result_cf": {
            "pols_if": (336.44041997059855, 1.0, (
                0.0, 0.7673466057958476, 0.6417206074254678, 0.3627497946612479,
                0.04647117224045111)),
            "pols_healthy": (305.18584993121834, 1.0, (
                0.0, 0.7276604117386343, 0.564400132212923, 0.28903954792385483,
                0.03329794237775439)),
            "pols_minor": (12.539072933510393, 0.032989624974936925, (
                0.0, 0.018781799851444514, 0.03238608971428054, 0.02607770753659341,
                0.004213069248288398)),
            "pols_waived": (18.71549710586988, 0.05209695098591616, (
                0.0, 0.020904394205768725, 0.0449343854982643, 0.04763253920079963,
                0.008960160614408323)),
            "premiums": (37305481.11231999, 194000.0, (
                0.0, 148865.24152439443, 0.0, 0.0, 0.0)),
            "claims_diag_gen": (14230663.979794078, 34546.372508912566, (
                0.0, 23576.013251017204, 33257.04685477035, 24547.433486955968, 0.0)),
            "claims_diag_high": (437659.5331076937, 973.2307554176033, (
                0.0, 801.9052126196328, 961.1863252823803, 663.4441482961072, 0.0)),
            "claims_diag_minor": (4218743.402610722, 11521.271474372708, (
                0.0, 9660.07282902591, 8397.423104456311, 4745.424475368945, 0.0)),
            "claims_diag_similar": (703518.7510732221, 3556.0999999999995, (
                0.0, 1563.4696501527574, 1087.6225330272098, 510.3126371356144, 0.0)),
            "claims_hosp": (2198648.0194601007, 5230.6395148312595, (
                0.0, 3669.955804248674, 5151.0656526454095, 4120.607442219529, 0.0)),
            "claims_surgery": (3692226.592621995, 8645.268448071703, (
                0.0, 6327.686655495494, 8564.280575257702, 6660.013044927945, 0.0)),
            "claims_treat": (4884714.839212416, 10982.118637541349, (
                0.0, 9298.346353075349, 10972.184680971506, 7586.811735816292, 0.0)),
            "claims_death": (10132541.689995188, 37637.102728471735, (
                0.0, 5248.980613645945, 26066.015256053306, 34921.16137125536, 0.0)),
            "claims_lapse": (3294661.3314876724, 14268.594932171894, (
                0.0, 5486.536777032967, 12029.455121049004, 3971.3976742729733, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1565632.5449931931, 302550.0, (
                0.0, 2432.9525909650097, 2632.026688284426, 1924.6586278839363, 0.0)),
            "claim_expenses": (77970.19018827484, 177.8766385803715, (
                0.0, 134.4820185521705, 176.4217410461136, 135.24556881066718, 0.0)),
            "commissions": (2447642.965114445, 1396799.9999999998, (
                0.0, 4465.957245731833, 0.0, 0.0, 0.0)),
            "net_cf": (-10579142.72733901, 1508932.7707499997, (
                0.0, 76198.88252283148, -109294.72853284373, -89786.51021294334, 0.0)),
        },
        "result_pols": {
            "pols_if": (336.44041997059855, 1.0, (
                0.0, 0.7673466057958476, 0.6417206074254678, 0.3627497946612479,
                0.04647117224045111)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (305.18584993121834, 1.0, (
                0.0, 0.7276604117386343, 0.564400132212923, 0.28903954792385483,
                0.03329794237775439)),
            "pols_minor": (12.539072933510393, 0.032989624974936925, (
                0.0, 0.018781799851444514, 0.03238608971428054, 0.02607770753659341,
                0.004213069248288398)),
            "pols_waived": (18.71549710586988, 0.05209695098591616, (
                0.0, 0.020904394205768725, 0.0449343854982643, 0.04763253920079963,
                0.008960160614408323)),
            "pols_death": (0.6378941564238095, 0.002323635666718346, (
                0.0, 0.0003072709838641953, 0.0009290773019646613, 0.0021218325026470435,
                0.0)),
            "pols_lapse": (0.31563467133573697, 0.003916276039214099, (
                0.0, 0.0003211773251940087, 0.0004287687856460423, 0.0002413047085296965,
                0.0)),
            "pols_maturity": (0.04647117224045111, 0.04647117224045111, (
                0.0, 0.0, 0.0, 0.0, 0.04647117224045111)),
            "diag_gen": (0.14230663979794078, 0.00034546372508912563, (
                0.0, 0.00023576013251017203, 0.0003325704685477035, 0.0002454743348695597,
                0.0)),
            "diag_high": (0.004376595331076937, 9.732307554176033e-06, (
                0.0, 8.019052126196328e-06, 9.611863252823803e-06, 6.634441482961071e-06,
                0.0)),
            "diag_minor": (0.07031239004351203, 0.00019202119123954512, (
                0.0, 0.00016100121381709852, 0.00013995705174093853, 7.909040792281576e-05,
                0.0)),
            "diag_similar": (0.03517593755366111, 0.00017780499999999998, (
                0.0, 7.817348250763787e-05, 5.4381126651360494e-05, 2.551563185678072e-05,
                0.0)),
            "similar_avail": (581.3570968604295, 1.0, (
                0.0, 0.9803558107754514, 0.965647799328214, 0.954790114696949,
                0.9436259069440956)),
            "inc_rate": (5.7694529869010545, 0.013170000000000003, (
                0.0, 0.006444428838778082, 0.009661358732094921, 0.012629159385746833,
                0.01317)),
            "mort_rate": (27.491966500000004, 0.26026582, (
                0.0, 0.00330837, 0.01449228, 0.06399171, 0.26026582)),
            "lapse_rate": (5.858863476467338, 0.046, (
                0.0, 0.005013125311940597, 0.008, 0.008, 0.008)),
            "av_pp": (9785062872.352634, 30190955.234210115, (
                0.0, 17082578.21039763, 28055808.920240697, 16458019.814330427, 0.0)),
            "cv_pp": (9698125826.669245, 30190955.234210115, (
                0.0, 17082578.21039763, 28055808.920240697, 16458019.814330427, 0.0)),
            "cv_std_pp": (9698125826.669245, 30190955.234210115, (
                0.0, 17082578.21039763, 28055808.920240697, 16458019.814330427, 0.0)),
            "surr_chg_pp": (107185000.0, 2522000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    30: {"rows": 476, "months": (0, 118, 237, 356, 475),
        "result_cf": {
            "pols_if": (127.4261163856267, 0.5367799894998595, (
                0.5367799894998595, 0.4238671831492668, 0.2779874368555658,
                0.10503031193437626, 0.008593627756597862)),
            "pols_healthy": (103.25010968196112, 0.5038258707325144, (
                0.5038258707325144, 0.3616964125509321, 0.20152957200092347,
                0.062295795877794144, 0.004158481654684638)),
            "pols_minor": (8.295810900466453, 0.027064272961936357, (
                0.010023042346790884, 0.021371684264243292, 0.026843157021116126,
                0.014610601409772168, 0.0014482197943353613)),
            "pols_waived": (15.880195803199102, 0.04997378126776969, (
                0.022931076420554246, 0.040799086334091426, 0.049614707833526214,
                0.028123914646809942, 0.0029869263075778625)),
            "premiums": (7624338.15533429, 35124.14245353591, (
                35124.14245353591, 26184.619757801313, 15610.417892301517,
                5256.936786591596, 0.0)),
            "claims_diag_gen": (3490284.8368142275, 12077.166115869864, (
                7242.362854856846, 11961.783044639482, 10199.1610214558, 3950.0358835879883,
                0.0)),
            "claims_diag_high": (107940.76802713574, 371.6051112575342, (
                219.46554105626805, 368.054862911984, 318.7237819204937, 123.43862136212464,
                0.0)),
            "claims_diag_minor": (1036949.4709768976, 3687.5191220446313, (
                2194.3631973883935, 3647.0391822129313, 3035.3739240148684,
                1079.0279722311072, 0.0)),
            "claims_diag_similar": (98534.17195915525, 394.7395510991887, (
                335.99733259659916, 391.62051110384624, 183.3339214942885,
                78.49108315030821, 0.0)),
            "claims_hosp": (523479.21353917586, 1690.6760201982686, (
                918.7323994629603, 1577.1493271737102, 1578.0973135906886,
                719.1226045526631, 0.0)),
            "claims_surgery": (883523.1764858011, 2873.337071611592, (
                1605.9474829493413, 2726.484731182016, 2642.012409257242,
                1163.9342624344363, 0.0)),
            "claims_treat": (1185978.57265526, 4051.553559960521, (
                2394.8406474324115, 3932.676810148313, 3454.9794181173943,
                1331.1775452169575, 0.0)),
            "claims_death": (11028390.004107084, 39069.43752922721, (
                5491.819530180965, 16254.924406861186, 32470.82642286532,
                36506.357315579946, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (411322.31636791606, 1341.9499737496487, (
                1341.9499737496487, 1266.4013016614022, 1012.4380095838857,
                466.293804422356, 0.0)),
            "claim_expenses": (60656.69508677203, 198.1132091442081, (
                115.19542674053073, 192.11265582962727, 179.18894502851566,
                78.75669281863054, 0.0)),
            "commissions": (228730.1446600287, 1053.7242736060773, (
                1053.7242736060773, 785.5385927340393, 468.3125367690455,
                157.70810359774785, 0.0)),
            "net_cf": (-11431451.215345165, 44784.687543450105, (
                12209.743793515869, -16919.16566865722, -39932.02981179602,
                -40397.40710236266, 0.0)),
        },
        "result_pols": {
            "pols_if": (127.4261163856267, 0.5367799894998595, (
                0.5367799894998595, 0.4238671831492668, 0.2779874368555658,
                0.10503031193437626, 0.008593627756597862)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (103.25010968196112, 0.5038258707325144, (
                0.5038258707325144, 0.3616964125509321, 0.20152957200092347,
                0.062295795877794144, 0.004158481654684638)),
            "pols_minor": (8.295810900466453, 0.027064272961936357, (
                0.010023042346790884, 0.021371684264243292, 0.026843157021116126,
                0.014610601409772168, 0.0014482197943353613)),
            "pols_waived": (15.880195803199102, 0.04997378126776969, (
                0.022931076420554246, 0.040799086334091426, 0.049614707833526214,
                0.028123914646809942, 0.0029869263075778625)),
            "pols_death": (0.4661315856647222, 0.0015310808428764748, (
                0.0004149930713155059, 0.0008441966250205334, 0.0013864934289225177,
                0.0013454774498298102, 0.0)),
            "pols_lapse": (0.06205477607853972, 0.000540528014382003, (
                0.000540528014382003, 0.0002096723910875984, 6.502058848647667e-05,
                1.1343731782012661e-05, 0.0)),
            "pols_maturity": (0.008593627756597862, 0.008593627756597862, (
                0.0, 0.0, 0.0, 0.0, 0.008593627756597862)),
            "diag_gen": (0.1163428278938076, 0.00040257220386232884, (
                0.00024141209516189487, 0.0003987261014879827, 0.00033997203404852666,
                0.00013166786278626628, 0.0)),
            "diag_high": (0.0035980256009045244, 1.2386837041917807e-05, (
                7.315518035208936e-06, 1.2268495430399466e-05, 1.0624126064016456e-05,
                4.114620712070821e-06, 0.0)),
            "diag_minor": (0.057608303943160986, 0.00020486217344692397, (
                0.00012190906652157742, 0.0002026132879007184, 0.0001686318846674927,
                5.994599845728374e-05, 0.0)),
            "diag_similar": (0.016422361993192542, 6.578992518319812e-05, (
                5.599955543276653e-05, 6.527008518397438e-05, 3.055565358238142e-05,
                1.3081847191718038e-05, 0.0)),
            "similar_avail": (450.6660369145176, 0.9772830761797903, (
                0.9772830761797903, 0.9621188141058694, 0.9457971339740332,
                0.9319346371943632, 0.9172290909029082)),
            "inc_rate": (11.663554831497626, 0.032076, (
                0.00854, 0.019206, 0.027892, 0.032076, 0.032076)),
            "mort_rate": (40.172708830000005, 0.33205248, (
                0.00668365, 0.01817694, 0.04984053, 0.13364563, 0.33205248)),
            "lapse_rate": (2.1656618039179385, 0.012563513451307894, (
                0.012563513451307894, 0.00656580148416422, 0.003431345005243357,
                0.0017932507666285767, 0.008)),
            "av_pp": (11015164511.360882, 32079986.89791515, (
                13233521.014633304, 19254903.330685332, 23419387.171635784,
                27132641.517104317, 32079986.89791515)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_std_pp": (11015164511.360882, 32079986.89791515, (
                13233521.014633304, 19254903.330685332, 23419387.171635784,
                27132641.517104317, 32079986.89791515)),
            "surr_chg_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
}
# END generated fingerprint: Cancer_KR_SEC


# ---------------------------------------------------------------------------
# Compiled (KRLIB-SEC-PLAN.md KR2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_kr CI job, which sets KRLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_kr.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is
# Cancer's own: the comparison on the splice grid and the capped splice (TestTheSplice and
# TestTheCappedSplice, whose fixtures build them), at the contract's extremes, at the
# interface's edges, where the claims total passes the largest float, where a sum's order
# shows, on tables that move every array and on keys written as floats; the residuals
# NaN; the mortality array from the table's first age; the refusals; the deepest calls on
# a 1 MiB stack; a Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _cancer_c4_also, the spec's c4_also,
# which the conventions' C4 passes on the committed points: every cell of a code at every
# code it takes, in every month of the frame and the month after it, the count at its four
# timings, which no swept cell reads, among them; the graduations' counts, the excess
# hazard and each tier's 면책기간 (UKLIB-SEC-PLAN.md, M15).
# TestTheSplice.test_the_c4_comparisons_ask_every_code_on_every_row, which needs no
# compiler, holds it to the codes each cell takes in modelx, row by row.  Each compares
# C4_CHUNK rows at a time (_chunked_mismatches): a Cancer row runs up to 1,141 months.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (kr_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _cancer_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that (TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _CANCER_CODED


def _coded_cells(proj):
    """``{cell: its parameters}`` for every cell of ``proj`` that takes a code beside a
    month: each of a month and a timing or a kind, read from the space, so that such a
    cell added later, under whatever name, is held with the others.  The cells of a month
    and a select bucket are not of a code: a bucket is the int ``Cancer_KR_S`` numbers it
    by."""
    return {name: tuple(cells.parameters) for name, cells in proj.cells.items()
            if tuple(cells.parameters) in (("t", "timing"), ("t", "kind"))}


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


# What C4's also asks beyond the cells of a code, as {cell: the calls it must make on a row
# of n months}: the two graduations' counts at each bucket that graduates, 1 to 5, in every
# month of the frame and the month after it; the excess hazard at each diagnosed state's
# tier and each select bucket; and each tier's 면책기간.
def _also_beyond_codes(proj):
    months = range(proj.proj_len() + 1)
    calls = {cell: {(t, k) for t in months for k in range(1, 6)}
             for cell in ("waived_grad", "minor_grad")}
    calls["excess_hazard"] = {(_code(proj, tier), k) for tier in ("GENERAL", "MINOR")
                              for k in range(1, 7)}
    calls["tier_wait_months"] = {(_code(proj, tier),) for tier in TIER_CODES}
    return calls


class _Asked:
    """A stand-in for a point, which records what :func:`_cancer_c4_also` asks of each
    cell, the arguments of each call, over the point's frame; its References are the
    point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        names = {*_coded_cells(proj), "waived_grad", "minor_grad", "excess_hazard",
                 "tier_wait_months"}
        self.cells = {name: self._cell(name) for name in names}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  A Cancer row runs up to 1,141 months, and caches about
# 170 values a month swept, several times a Medical row, so each comparison takes a few
# rows, removed and collected before the next, which keeps the shard under 4 GB
# (*Measured*, KRLIB-SEC-PLAN.md §6.5, *Record — M12*).
C4_CHUNK = 6


def _refused_rows(folder, labels, refs):
    """Each row of ``labels`` whose ``proj_len()`` raises in modelx on the inputs of
    ``folder`` under ``refs``, with what it raised: a raise meeting the same raise passes
    C4, so that a chunk refused alike in both engines would be compared through its
    refusal alone (M12's review, finding 1)."""
    model = mx.read_model(folder, name=_name("chunk"))
    try:
        for ref, value in (refs or {}).items():
            _set_reference(model, ref, value)
        refused = []
        for label in labels:
            try:
                _point(model, label).proj_len()
            except Exception as err:            # reported, so every row is asked
                refused.append(f"point {label}: proj_len() raises {_raised(err)}")
        return refused
    finally:
        _release_all(model)
        model.close()


def _chunked_mismatches(build, root, table, cohorts, *, refs=None, edits=None,
                        size=C4_CHUNK):
    """C4 on the rows of ``table``, ``size`` at a time: each chunk beside the build in a
    directory of its own under ``root``, with the ``cohorts`` of its points alone and the
    other inputs changed by ``edits`` (``kr_sec_support.compiled_case``), every row of it
    projecting in modelx first (:func:`_refused_rows`), compared under ``refs`` with the
    model's ``also`` (``kr_sec_support.compiled_mismatches``), and removed, and collected,
    before the next, so that no comparison holds more than a chunk's values.  The
    mismatches, each naming the chunk's first row."""
    found = []
    for start in range(0, len(table), size):
        chunk = table.iloc[start:start + size]
        held = cohorts[cohorts["point_id"].isin(chunk.index)].reset_index(drop=True)
        case = compiled_case(build, root / f"chunk{start}", model_points=chunk,
                             edits={**(edits or {}), COHORTS: lambda _, held=held: held})
        found += [f"rows {start} on: {line}"
                  for line in _refused_rows(case, list(chunk.index), refs)]
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs=refs, also=_cancer_c4_also)]
        shutil.rmtree(case.parent)
        gc.collect()
    return found


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest cover, every cell compiled.

    The rows of :func:`_longest_rows`, S point 5's twin issued at 15, the youngest age the
    contract issues, every module on, on the composite design and the no-waiver one,
    issued now and 120 months on, and the committed row restated in its last covered
    month, 1,020, every cohort held, read every cache as far as ``spec_sec.py`` sizes it
    for: ``t`` to 1,142, the roll-forwards' month after the month after the 1,141-month
    frame; the select bucket ``k`` to 6, the lag to 60, the tier to 3 and the share to 2;
    and every timing and kind.  modelx sweeps every row fully, and the compiled model must
    agree everywhere.  A cache one too small for the contract raises ``IndexError``
    compiled where modelx reads on, and fails here, though the spec check passes it, which
    holds the caches to the spec and not the spec to the contract.
    """
    build = sec_build(SEC)
    rows, _ = _longest_rows()
    last = _label(_committed(), "derived", 5, 1020)
    table = pd.concat([rows, _committed().loc[[last]]])
    cohorts = _cohorts_for(table)
    folder = _sec_inputs(tmp_path / "rows", table, cohorts=cohorts)
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        reach = {"t": set(), "k": set(), "lag": set(), "tier": set(), "col": set()}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _cancer_c4_also(p)
            for name, cells in p.cells.items():
                params = tuple(cells.parameters)
                for args in _cached_args(cells):
                    for param, arg in zip(params, args):
                        if param in reach:
                            reach[param].add(arg)
            del p
            _release(model, key)
        assert {name: max(args) for name, args in reach.items()} == {
            "t": 1142, "k": 6, "lag": 60, "tier": 3, "col": 2}, {
                name: max(args) for name, args in reach.items()}
    finally:
        _release_all(model)
        model.close()
    found = _chunked_mismatches(build, tmp_path / "extremes", table, cohorts)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_interface_s_edges(
        sec_build, tmp_path):
    """C4 at the in-force interface's edges, counting no policy among them: compiled,
    every cell is modelx's.

    The committed table with the edits of the edges test (:func:`_interface_edges`): the
    anchor at its 100세 계약해당일 counting no policy, states off 1 by half their
    tolerance, a 유사암 benefit all used and one unused, an account of 0 beside a repricing
    of 1e-300, 유사암 ratios of 0 and 1, a premium and a sum assured one float above 0, a
    row in its first month, the edge of the state sum, and one issued at the horizon, the
    months written as floats, each of which the frame accepts.  modelx sweeps every row
    fully, and the compiled model must agree everywhere: the edited rows by default, every
    row on the full grid.
    """
    build = sec_build(SEC)
    edit, edges = _interface_edges()
    table = edit(_committed())
    if not SEC_FULL:
        table = table.loc[[*edges["edited"], edges["zero"], edges["future"],
                           edges["first"]]]
    found = _chunked_mismatches(build, tmp_path / "edges", table, _cohorts_for(table))
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_an_infinite_total(
        sec_build, tmp_path):
    """C4 where the claims pass the largest float: compiled, the total is modelx's
    infinity, its carried error, NaN or infinite, not added back.

    The twin of S point 1 at :data:`INFINITE_COUNT` goes beside the build: in 373 of its
    months the ten kinds, each finite, sum past the largest float, and in one a kind is
    infinite; and the row of :func:`_risk_infinite_row` under :data:`RISK_INF_REFS`, whose
    risk premium's seven kinds sum past it in month 0 (M12's review, finding 4).  modelx
    sweeps each row fully, the total and the premium in every month among it, and the
    compiled model must agree everywhere, so that a compiled loop whose finite guard
    compiled otherwise than modelx runs it parts here (M2's review, finding 3).
    """
    build = sec_build(SEC)
    table, cohorts = _infinite_total_row()
    found = _chunked_mismatches(build, tmp_path / "infinite", table, cohorts)
    table, cohorts = _risk_infinite_row()
    found += _chunked_mismatches(build, tmp_path / "risk", table, cohorts,
                                 refs=RISK_INF_REFS)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_a_sum_s_order_shows(
        sec_build, tmp_path):
    """C4 on the rows where a sum's order shows: compiled, each sum is modelx's, in S's
    order.

    The twin of S point 1 under :data:`ORDER_ROW_REFS`, on which the representation tests
    hold the claims total and the risk premium to S's order written out, the reverse
    parting from it, and the row of :data:`ORDER_BUCKET_ROW` with its companion of
    :data:`ORDER_BUCKETS`, on which they hold the two diagnosed states' buckets so, go
    beside the build.  modelx sweeps each row fully, and the compiled model must agree
    everywhere (M2's review, finding 4).
    """
    build = sec_build(SEC)
    twin = _committed().loc[[1]]
    found = _chunked_mismatches(build, tmp_path / "kinds", twin, _cohorts_for(twin),
                                refs=ORDER_ROW_REFS)
    table, cohorts = _order_bucket_inputs()
    found += _chunked_mismatches(build, tmp_path / "buckets", table, cohorts)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_tables_that_move_it(
        sec_build, tmp_path):
    """C4 on tables that move every array: compiled, each ``Data`` array and every cell is
    modelx's.

    The committed points go beside the build with the tables of :data:`MOVED_TABLES`, each
    in the reverse of its keys' order, the grids' sexes swapped and the tier table's four
    ratios apart, on which modelx's arrays are S's
    (:func:`test_each_array_is_s_reading_on_tables_that_move_it`): the twins of
    :data:`MOVED_TWINS` and the core's rows by default, every point on the full grid.
    modelx sweeps every point fully, and the compiled model must agree everywhere, every
    ``Data`` array exactly, in dtype and shape too.
    """
    build = sec_build(SEC)
    table = _committed()
    if not SEC_FULL:
        table = table.loc[[*MOVED_TWINS, *CORE_POINTS]]
    found = _chunked_mismatches(build, tmp_path / "moved", table, _cohorts_for(table),
                                edits=MOVED_TABLES)
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the ages, the terms, the waits and the flags.  And every assumption
# table's numeric key, and the companion's.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "expiry_age", "pay_term_y", "wait_months",
                 "reduction_months", "hosp_module", "surg_module", "treat_module",
                 "diag_module")


def _floated(column):
    return lambda t: t.assign(**{column: t[column].astype(float)})


FLOAT_KEYS = {MORT: _floated("age"), INC: _floated("age"), SHARE: _floated("age"),
              SURV: _floated("dur_year"), CARE: _floated("dur_year")}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 60.0 as 60, as modelx does.

    The committed table with its labels written ``1.0`` to ``30.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), the companion's points and lags as floats, and the
    assumption tables' keys as floats (:data:`FLOAT_KEYS`).  ``Data`` reads each by value,
    so first, in seconds, modelx's ``Data`` on the floats is held to its ``Data`` on the
    same rows as written: every array of the same dtype and values, and every number of
    the same type, so that a key read as a float fails here, naming its cell, and not in
    the compiled sweep.  Then modelx sweeps the core's points by default, every point on
    the full grid, and the compiled model must agree everywhere, every ``Data`` array
    included, in dtype and shape.
    """
    build = sec_build(SEC)
    rows = _committed()
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows,
                                           cohorts=_committed_cohorts()),
                               name=_name("ints"))
    floats = rows.assign(**{c: rows[c].astype(float) for c in FLOAT_COLUMNS})
    floats.index = pd.Index(rows.index.astype(float), name="point_id")
    cohorts = _committed_cohorts().astype({"point_id": float, "lag": float})
    folder = _sec_inputs(tmp_path / "floats", floats, FLOAT_KEYS, cohorts=cohorts)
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
    table = floats if SEC_FULL else floats.loc[[float(p) for p in CORE_POINTS]]
    found = _chunked_mismatches(build, tmp_path / "compared", table,
                                cohorts[cohorts["point_id"].isin(table.index)],
                                edits=FLOAT_KEYS)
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
    does not hold the contract's ages, in modelx's words.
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
        first, last = shipped.mort_age_first(), shipped.mort_age_last()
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
    refusal = "ValueError: " + MOVED_MORTALITY_REFUSAL.format(
        point=1, first=MOVED_AGES + first, last=MOVED_AGES + last)
    assert want == [("raised", refusal)] * 2, want
    assert got["values"][0] == want, got["values"]


def _did(call):
    """``("ok", value)`` or ``("raised", "Type: message")``, as the compiled runner reports
    a call, modelx's ``FormulaError`` unwrapped to the error it carries."""
    try:
        return ("ok", call())
    except Exception as err:            # the outcome compared with the compiled one
        return ("raised", _raised(err))


# The inputs the frame accepts that send a residual a NaN, as (case, the References, the S
# point whose twin is asked, the checks that fail): the mortality factor at NaN, the cap's
# and the NaN tests' route, which the cap keeps NaN, and with it every count, the account
# and the flows, failing the two counts' roll-forwards, the duration ledger, the 면책기간's
# claims, the surrender value's bounds and the cash flow statement; and each of the four
# expenses, the two commission rates and the inflation at NaN, held, not refused
# (HELD_NONFINITE), each failing the statement alone.  Each on the anchor's twin.
NAN_INPUTS = [
    ("the mortality factor", {"mort_be_factor": NAN}, 1,
     ("check_pols_roll_fwd", "check_cancer_roll_fwd", "check_canc_dur_ledger",
      "check_waiting_period", "check_cv_floor", "check_net_cf")),
    *[(ref, {ref: NAN}, 1, ("check_net_cf",)) for ref in _HELD],
]


@pytest.mark.cython
def test_no_compiled_check_passes_a_residual_that_is_not_a_number(sec_build, tmp_path):
    """Compiled, a residual NaN reaches its check as in modelx, and the check fails it
    (:func:`test_a_check_fails_a_residual_that_is_not_a_number`).

    The NaN tests replace residuals' and caps' formulas, which no compiled model can, and
    stay on modelx (KRLIB-SEC-PLAN.md §6.4, *Record — M9*, *Carried*); the compiled model
    runs the same source, each ``max`` and ``min`` in it written value first, which C4
    holds.  What an input the frame accepts does compiled is held here: each input of
    :data:`NAN_INPUTS`, the mortality factor, an expense, a commission rate or the
    inflation at NaN, set on the base ``Projection`` before any ItemSpace is made.  On the
    anchor's twin, each residual is NaN at each month modelx's is, and each check is the
    bool modelx's is, the cash flow statement's False, every other True.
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
                      for t in range(p.proj_len())]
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
CASE_FILES = {"model_point_file": TABLE, "diag_cohorts_file": COHORTS,
              "mort_table_file": MORT, "incidence_table_file": INC,
              "tier_share_file": SHARE, "tier_table_file": TIER,
              "survival_table_file": SURV, "care_table_file": CARE,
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
# the refusal test cannot set compiled: a bound is truncated as it is set, 15.5 to 15, and
# a NaN or an infinity cannot be set at all, which raises as it is set.  The Projection
# docstring and model-sec.md say to set each bound whole; the refusal test holds what the
# compiled model does with each such value (UNHELD), and compares every other case.
INT_REFERENCES = (*_WHOLE_YEARS, "Data.future_horizon_mth")


def _set_reference(model, ref, value):
    """Set ``ref`` on ``model``'s ``Projection``, or, named ``"Data.<name>"``, on its
    ``Data``, as the compiled refusals' child sets it."""
    if ref.startswith("Data."):
        setattr(model.Data, ref[len("Data."):], value)
    else:
        setattr(model.Projection, ref, value)


def _get_reference(model, ref):
    """The value of ``ref`` on ``model``, as :func:`_set_reference` names it."""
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


# What a cell refuses inside the caches spec_sec.py sizes, by its own formula, in both
# engines, as (call, arguments), on the anchor's twin: the timings 4 and 10 inside the
# count's width of 11, invalid timing; the kinds DEATH and ALL past claims_frac's seven,
# invalid kind; the tiers the survival table does not hold, 고액암 and 유사암, invalid
# tier; and the buckets 0 and 7 to 10, inside the widths of the survival's cache and of
# the cells of t and k, invalid bucket, in the survival, in the diagnosed mortality and
# survival that read it at their own bucket, and in the treatment benefit and the care
# table's readers at bucket 0.
CODES_IN_CACHE = [
    ("pols_if_at", (0, 4)), ("pols_if_at", (0, 10)), ("claims_frac", (0, 7)),
    ("claims_frac", (0, 10)), ("excess_hazard", (0, 1)), ("excess_hazard", (3, 1)),
    ("excess_surv_mth", (0, 6)), ("excess_hazard", (1, 0)), ("excess_hazard", (1, 10)),
    ("excess_surv_mth", (2, 7)), ("mort_rate_waived_mth", (0, 7)),
    ("mort_rate_minor_mth", (0, 10)), ("surv_waived", (0, 0)), ("surv_minor", (0, 9)),
    ("treat_avail", (0,)), ("hosp_adm_yr", (0,)), ("hosp_days_adm", (0,)),
    ("surg_open_yr", (0,)), ("surg_closed_yr", (0,)), ("treat_hazard_yr", (0,)),
]

# Projection's idx past the extract's last row, 30, and -1, beside the last row, 29, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(30, "point_id", ()), (30, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (29, "point_id", ()),
             (29, "proj_len", ()), (29, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (call, arguments, what modelx does), on the extract's first row, the anchor's
# twin: each cache passed at either end, a month either side of the t cache, in a cell of
# t alone and in the count, the claims, a bucket's share and a tier share; a timing, a
# kind and a bucket past the width of the cells of t; a share either side of the shares'
# cache; a tier either side of the survival's and of the tiers', a bucket past the
# survival's width and either side of the care readers'; and a lag either side of the
# cohorts'.  And each cell inside its cache that reads past another's (JPLIB-SEC-PLAN.md
# §4, *Decided at the review of M18*; M2's review, finding 7): the two roll-forwards'
# residuals at 1,142, the t cache's last month, which read the count and the diagnosed
# count at 1,143, past it.  modelx answers a month outside cover with zero, or the 1 of a
# factor or a survival; refuses a code it does not take; answers a lag no cohort holds
# with 0; and runs the treatment ledger, on its own clock, a month past the frame.  None
# is a number modelx computes in a projection.
COMPILED_ONLY = [
    ("net_cf", (1143,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("pols_if_at", (1143, 0), ("ok", 0.0)), ("claims", (1143, 0), ("ok", 0.0)),
    ("pols_waived_dur_frac", (1143, 1), ("ok", 0.0)), ("surv_healthy", (-1,), ("ok", 1.0)),
    ("tier_share", (0, 1143), ("ok", 0.0)), ("treat_cum_pp", (1143,), None),
    ("treat_cum_pp", (-1,), ("ok", 0.0)),
    ("check_pols_roll_fwd_resid", (1142,), ("ok", 0.0)),
    ("check_cancer_roll_fwd_resid", (1142,), ("ok", 0.0)),
    ("pols_if_at", (0, 11), ("raised", "ValueError: invalid timing")),
    ("claims", (0, 11), ("raised", "ValueError: invalid kind")),
    ("claims_frac", (0, -1), ("raised", "ValueError: invalid kind")),
    ("waived_grad", (0, 11), ("ok", 0.0)), ("minor_grad", (0, -1), ("ok", 0.0)),
    ("surv_waived", (0, 11), ("raised", "ValueError: invalid bucket")),
    ("tier_share", (3, 0), ("raised", "ValueError: invalid share")),
    ("tier_share", (-1, 0), ("raised", "ValueError: invalid share")),
    ("excess_hazard", (4, 1), ("raised", "ValueError: invalid tier")),
    ("excess_surv_mth", (-1, 1), ("raised", "ValueError: invalid tier")),
    ("excess_hazard", (1, 11), ("raised", "ValueError: invalid bucket")),
    ("benefit_ratio", (4,), ("raised", "ValueError: invalid tier")),
    ("tier_wait_months", (-1,), ("raised", "ValueError: invalid tier")),
    ("treat_avail", (7,), ("raised", "ValueError: invalid bucket")),
    ("treat_avail", (-1,), ("raised", "ValueError: invalid bucket")),
    ("hosp_adm_yr", (7,), ("raised", "ValueError: invalid bucket")),
    ("hosp_days_adm", (-1,), ("raised", "ValueError: invalid bucket")),
    ("surg_open_yr", (7,), ("raised", "ValueError: invalid bucket")),
    ("surg_closed_yr", (7,), ("raised", "ValueError: invalid bucket")),
    ("treat_hazard_yr", (7,), ("raised", "ValueError: invalid bucket")),
    ("pols_waived_init", (61,), ("ok", 0.0)), ("pols_minor_init", (-1,), ("ok", 0.0)),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    edits, the References, [(position, cell, arguments)], the Data cells to read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    so that a refusal naming a point by ``idx + 1`` names another, its cohorts relabelled
    with it; a case that edits the committed table edits it first, by its own labels, and
    is then relabelled.  The malformed cohorts keep the committed labels, read with the
    committed table, as T5 reads them.  A position, not a label, since a table ``Data``
    refuses has no keys to give: each is the row's place in the table written,
    ``Projection``'s ``idx``, which the test indexes ``Projection`` by in modelx too.  A
    case that sets an int Reference to a value the compiled model cannot hold as set is
    left out (:func:`_held_compiled`), and held by itself instead (:data:`UNHELD`).
    """
    committed = _committed()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))
    cohorts = _committed_cohorts()
    relabelled = cohorts.assign(point_id=cohorts["point_id"].map(relabel))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel) if table.index.name == "point_id" else table

    def extract_cohorts(_):
        return relabelled

    def held(edits=None):
        return {COHORTS: extract_cohorts, **(edits or {})}

    def at(point):
        return list(committed.index).index(point)

    in_force = _label(committed, "derived", 1, 64)
    future = _label(committed, "future", 9, -13)
    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), held(), {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, _ in COHORTS_MALFORMED:
        table = COHORTS_TABLES[case](committed) if case in COHORTS_TABLES else committed
        cases.append((case, table, {COHORTS: lambda _, edit=edit: edit(cohorts)}, {},
                      [(0, "result_cf", ())], ("diag_cohorts",)))
    for case, ref, value, _ in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            calls = [(at(p), "result_cf", ()) for p in (1, 9, in_force, future)]
            if ref == "roll_fwd_tol":
                calls += [(at(in_force), check, ()) for check in CHECK_CELLS]
            cases.append((case, extract(), held(), {ref: value}, calls, ()))
    for name, value in _VALUES:
        cases.append((f"state_sum_tol at {name}", extract(), held(),
                      {"Data.state_sum_tol": value}, [(0, "result_cf", ())],
                      ("diag_cohorts",)))
    for case, file, edit, cell, _ in UNREADABLE:
        cases.append((case, extract(), held({file: edit}), {}, [(0, "result_cf", ())],
                      (cell,)))
    for case, edit, refs, point, _, _ in NOT_ISSUED:
        if _held_compiled(refs):
            cases.append((case, extract(edit), held(), refs,
                          [(at(point), cell, ()) for cell in ("result_cf", "proj_len")],
                          ()))
    for case, ref, value, readers, outcome, _ in DOMAINS:
        if outcome == "refused":
            cases.append((case, extract(), held(), {ref: value},
                          [(at(p), "result_cf", ()) for p in _readers(committed, readers)],
                          ()))
    cut = {MORT: _dropped(lambda t: t["age"] < 41)}
    cases.append(("an age below the mortality table", extract(), held(cut), {},
                  [(0, "result_cf", ()), (0, "mort_rate", (0,))], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), {}, {},
                          [(NOT_HELD_POINT - 1, cell, args)], ("point_id",)))
    cases.append(("a code no cell takes, inside the caches", extract(), held(), {},
                  [(0, cell, args) for cell, args in CODES_IN_CACHE], ()))
    for case, refs, s_point, cell, args in OVERFLOWS:
        cases.append((case, extract(), held(), refs,
                      [(at(s_point), cell, args), (at(s_point), "result_cf", ())], ()))
    for horizon, kind, _ in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), held(),
                          {"Data.future_horizon_mth": horizon},
                          [(at(future), "result_cf", ())], ("model_point_table",)))
    # proj_len()'s two loadings past their bounds, each written as an int, which a message
    # prints as the float a compiled model holds, and each message printing the largest
    # monthly rate it found, a float in either engine (M12's review, finding 5): the
    # incidence loading past the invasive path's edge, on the anchor and on a point in
    # force; past the 유사암 path's, on the share table of 2.0 at 80; and the diagnosed lapse
    # loading past its edge, on the no-waiver point (INVASIVE_INT).
    cases.append(("the incidence loading past the invasive path's edge", extract(), held(),
                  {"inc_be_factor": INVASIVE_INT},
                  [(at(p), "result_cf", ()) for p in (1, in_force)], ()))
    cases.append(("the incidence loading past the 유사암 path's edge", extract(),
                  held({SHARE: _written("similar_share", 2.0, _sex_age("M", 80))}),
                  {"inc_be_factor": SIMILAR_INT}, [(at(1), "result_cf", ())], ()))
    cases.append(("the diagnosed lapse loading past its edge", extract(), held(),
                  {"lapse_canc_factor": LAPSE_INT},
                  [(at(_label(committed, "twin", 9, 0)), "result_cf", ())], ()))
    return cases


def _grouped(cases):
    """``cases`` grouped by the inputs they read, each table and edits once: ``[(table,
    edits, [(position in cases, case)...])]``, so that the cases that differ in their
    References alone share one copy of the files and, in modelx, one read.  An edit is
    told apart by what it writes, read on the files it edits."""
    groups = {}
    for i, case in enumerate(cases):
        table, edits = case[1], case[2]
        key = (table.to_csv(), repr(sorted((name, id(edit)) for name, edit
                                           in (edits or {}).items())))
        groups.setdefault(key, (table, edits, []))[2].append((i, case))
    return list(groups.values())


def _outcomes_in_modelx(model, refs, calls, data):
    """What modelx does on ``model`` under ``refs``: each call's outcome, and each ``Data``
    cell's, :func:`_did`'s.  The References are set before anything is asked and set back
    after, so that the next case on the same read starts from the shipped values."""
    kept = {ref: _get_reference(model, ref) for ref in refs}
    try:
        for ref, value in refs.items():
            _set_reference(model, ref, value)
        want = [_did(lambda: model.Projection[idx].cells[cell](*args))
                for idx, cell, args in calls]
        want_data = [_did(model.Data.cells[name]) for name in data]
    finally:
        for ref, value in kept.items():
            _set_reference(model, ref, value)
        _release_all(model)
    return want, want_data


# A point a refusal names, as each message writes it: a projection names the row it
# projects, ``point_id 108: ...``, and Data the rows at fault, ``point_id [108, 110]``.
NAMED = re.compile(r"point_id (\[[-\d, ]*\]|-?\d+)")


def test_every_refusal_naming_a_point_names_its_label_on_an_extract(tmp_path):
    """Every refusal of a projection naming its point names its label, in modelx, on an
    extract whose labels are no row's position plus one (JPLIB-SEC-PLAN.md §4, *Decided at
    the reviews of M10, M4 and Term's pool*).

    The compiled refusal test runs :func:`_refusal_cases` on such an extract, but holds the
    compiled model to modelx alone, both running this source.  So a refusal that named its
    point by ``idx + 1``, the position ``Projection`` is keyed by, and not by
    :func:`point_id`, would pass it.  Here modelx runs every case of
    :func:`_refusal_cases` whose table is the extract, :data:`EXTRACT_LABELS`, and that
    reads no ``Data`` cell, cases that differ in their References alone on one model read
    for them; :data:`NOT_HELD`'s, whose labels are the vectors' bounds, are another
    test's, and ``Data``'s refusals are held to their labels by T5's tables, relabelled as
    the extract is (:func:`malformed`).  Every refusal of a call that names the point it
    projects, ``point_id 108: ...``, from :func:`proj_len` and the mortality reader, names
    that row's label, the References held alike on every point among them.
    """
    committed = _committed()
    positions = set(range(1, len(committed) + 1))
    assert not positions & set(EXTRACT_LABELS)
    cases = [case for case in _refusal_cases()
             if set(case[1].index) <= set(EXTRACT_LABELS) and not case[5]]
    named, by_row = [], 0
    for i, (table, edits, members) in enumerate(_grouped(cases)):
        model = mx.read_model(_sec_inputs(tmp_path / f"case{i:03d}", table, edits),
                              name=_name("named"))
        try:
            for _, (case, _, _, refs, calls, _) in members:
                want, _ = _outcomes_in_modelx(model, refs, calls, ())
                named += [(case, idx, list(table.index), text)
                          for (idx, _, _), (did, text) in zip(calls, want)
                          if did == "raised" and NAMED.search(text)]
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
# anything computes; and each bound at a value that is not whole, and the horizon at 12.5
# and -0.5, which modelx refuses by name and the compiled model truncates toward 0 as it is
# set, 15.5 to 15 and -0.5 to 0.  The refusal test holds it to every value of an int
# Reference its cases leave out, and to no other.
UNHELD = [
    *[(ref, value, ("raised", "ValueError: cannot convert float NaN to integer"
                    if math.isnan(value) else
                    "OverflowError: cannot convert float infinity to integer"))
      for ref in INT_REFERENCES for value in (math.nan, math.inf, -math.inf)],
    *[(ref, half, ("ok", int(half))) for ref, half in zip(_WHOLE_YEARS, (15.5, 64.5, 99.5))],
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
    of :data:`MALFORMED`, refused by a projection and by the ``Data`` reader that checks
    the file, and of :data:`COHORTS_MALFORMED`, by a projection and by
    ``Data.diag_cohorts``; every value of :data:`NONFINITE_DOMAINS` but the bounds', by
    the reports of the anchor's twin, the no-waiver point, a point in force and the point
    issued later, and under a tolerance by each check of the point in force, the bounds
    not finite or not whole held by :data:`UNHELD` instead; the state sum's tolerance not
    finite, a ``Data`` Reference set as a ``Projection`` one is; every case of
    :data:`UNREADABLE`, by a projection and by the ``Data`` cell that checks the table, so
    that a compiled ``Data`` cell refuses each value its modelx cell refuses; every case of
    :data:`NOT_ISSUED`, by ``result_cf`` and ``proj_len``, each bound written as a float
    or an int among them; every value of :data:`DOMAINS` that is refused, by the frame on
    every point that reads it, each written as an int among them, which a message prints
    as the float a compiled model holds; an attained age below the mortality table, by a
    report and by the reader, ``mort_rate``, which would otherwise read the array held
    from the table's first age at a negative index; a label the vectors cannot hold, by
    ``Data.point_id`` (:data:`NOT_HELD`), whose codes no cell takes lie past the caches,
    and are held below; the codes of :data:`CODES_IN_CACHE`, inside the caches, which each
    cell refuses by its own formula; each power of :data:`OVERFLOWS` past the largest
    float: compiled, each cell calls Python's own power where C's gives an infinity, so
    that it raises the platform's ``OverflowError`` as modelx does, where it would carry
    an infinity on; ``Data``'s ``future_horizon_mth`` below the future point, at 0 and
    below 0 (:data:`HORIZONS`), by a projection and by the ``Data`` cell that reads it; and
    ``proj_len()``'s two loadings past their bounds, the incidence loading on each path
    and the diagnosed lapse loading, each written as an int and each message printing the
    largest monthly rate it found, a Python float in modelx as a C double prints in the
    compiled model.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): each
    cache passed at either end, ``t``, a timing, a kind, a bucket, a share, a tier and a
    lag, and the roll-forwards' residuals in the ``t`` cache's last month, which read the
    month after, past it, each raising ``IndexError`` compiled, beside what modelx does.
    And ``Projection``'s ``idx`` at the table's edges (:data:`IDX_EDGES`): one past the
    last row raises ``IndexError`` in both engines, compared by its type, the words being
    each engine's own, and ``-1`` is the last row in both, its every outcome the last row's
    and modelx's, which a build without bounds checks, or without Python's negative
    indices, would part from.

    And the int References of :data:`UNHELD`, set as the compiled model cannot hold them:
    NaN and the infinities, on which it raises as each is set, and a bound or the horizon
    that is not whole, which it truncates, as the Projection and ``Data`` docstrings say:
    every value of an int Reference the cases above leave out, the horizons of
    :data:`HORIZONS` among them, and no other.

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the nine files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`).  modelx reads the files of each case once for every case
    that differs from another in its References alone, which it sets before each case
    asks anything and sets back after (:func:`_outcomes_in_modelx`).
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    extract, cohorts = _extract()
    assert len(extract) == 30
    whole = {COHORTS: lambda _: cohorts}
    cases.append(("compiled only", extract, whole, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    cases.append((IDX_CASE, extract, whole, {}, IDX_EDGES, ()))
    assert sum(case[0] == "a code no cell takes, inside the caches" for case in cases) == 1
    root = tmp_path / "refused"
    compiled_case(build, root / "base")
    jobs, wants = [None] * len(cases), [None] * len(cases)
    for g, (table, edits, members) in enumerate(_grouped(cases)):
        folder = _sec_inputs(root / f"case{g:03d}", table, edits)
        files = {ref: str((folder.parent / name).resolve())
                 for ref, name in CASE_FILES.items()}
        model = mx.read_model(folder, name=_name("refused"))
        try:
            for i, (_, _, _, refs, calls, data) in members:
                wants[i] = _outcomes_in_modelx(model, refs, calls, data)
                jobs[i] = (files, refs, calls, data)
        finally:
            _release_all(model)
            model.close()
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
                           *(refs for _, _, refs, *_ in NOT_ISSUED),
                           *({ref: value} for _, ref, value, *_ in DOMAINS),
                           *({"Data.future_horizon_mth": horizon}
                             for horizon, kind, _ in HORIZONS if kind is not None))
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

# The heads the stack test calls cold beyond the chains' (CHAIN_HEADS): the claims' total,
# which reads every kind of the last month, its cohorts among them; and the treatment
# ledger's residual in the month after the frame, whose chain, on its own clock, runs from
# there to month 0, past t_entry() on a row issued later.  M12 measured each cold on its
# own row: the deepest, the claims' total and net_cf on the row in force at 4, ran on 248
# KiB and not on 246, and M12's review on 247 and not on 246; the treatment ledger, 1,142
# cells deep on a row issued 120 months on, on 214 and not on 212, the review's 213.  The
# stack test runs both rows (_every_head_rows).
STACK_HEADS = (*CHAIN_HEADS, ("claims", "ALL"), ("check_treat_ledger_resid", "after"))


def _restated_at_4():
    """S point 5 restated in force at 4 by the generator, from S as shipped, inside its
    감액기간, its one cohort, lag 1, read at the chains' foot: ``(row, cohorts)``, under a
    label past the committed table's and :func:`_longest_rows`'s."""
    s = mx.read_model(model_path(TWIN), name=_name("restated_s"))
    try:
        built, companions = build_sec_table(_spec(((5, 4),)), s)
    finally:
        _release_all(s)
        s.close()
    built = built.set_index("point_id")
    row = built[built["row_kind"] == "derived"]
    assert len(row) == 1 and int(row["duration_mth"].iloc[0]) == 4, row
    held = companions[COHORTS]
    held = held[held["point_id"] == row.index[0]]
    label = int(_committed().index.max()) + 10
    return (row.set_axis(pd.Index([label], name="point_id")),
            held.assign(point_id=label).reset_index(drop=True))


def _every_head_rows():
    """The contract's longest cover, every module on, issued now and 120 months on, on the
    composite design and the no-waiver one (:func:`_longest_rows`); the committed row
    restated in its last covered month, the cover's 100세 계약해당일, a frame of a month, its
    cohorts read at the chains' foot; and S point 5 restated in force at 4
    (:func:`_restated_at_4`), whose chains, 1,017 months from its last to ``t_entry()``,
    read its one cohort at their foot, the deepest row M12 measured, 247 KiB (M12's
    review, finding 7): each copied once for each of :data:`STACK_HEADS` under a label of
    its own, so that each head runs cold on an ItemSpace of its own.  Returns ``(rows,
    cohorts, heads)``, each head ``(label, cell, timing)``."""
    rows, frames = _longest_rows()
    last = _label(_committed(), "derived", 5, 1020)
    at4, held4 = _restated_at_4()
    table = pd.concat([rows, _committed().loc[[last]]])
    held = pd.concat([_cohorts_for(table), held4], ignore_index=True)
    table = pd.concat([table, at4.reindex(columns=table.columns)])
    top = int(_committed().index.max()) + 100
    copies, cohorts, heads = [], [], []
    for label in table.index:
        for cell, timing in STACK_HEADS:
            top += 1
            row = table.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            cohorts.append(held[held["point_id"] == label].assign(point_id=top))
            heads.append((top, cell, timing))
    return pd.concat(copies), pd.concat(cohorts, ignore_index=True), heads


def _stack_rows_faults(rows, cohorts, heads):
    """How the stack test's rows part from what it names: the longest cover's four, issued
    now and 120 months on, its 100세 계약해당일, and S point 5 restated in force at 4 with its
    one cohort, lag 1, which its chains read at their foot, the deepest row M12 measured
    (M12's review, finding 7), each copied for every head of :data:`STACK_HEADS`."""
    months = [int(rows.at[label, "duration_mth"]) for label, _, _ in heads]
    found = []
    if sorted(set(months)) != [-120, 0, 4, 1020]:
        found.append(f"the rows are in force at {sorted(set(months))}")
    at4 = [label for (label, _, _), month in zip(heads, months) if month == 4]
    if len(at4) != len(STACK_HEADS):
        found.append(f"{len(at4)} heads run on the row in force at 4")
    held = cohorts[cohorts["point_id"].isin(at4)]
    if list(held["lag"]) != [1] * len(at4):
        found.append(f"the row in force at 4 holds the cohorts {held.to_dict('records')}")
    return found


def _stack_args(p, cell, timing):
    """The arguments a head of :data:`STACK_HEADS` is called at on ``p``: a chain's,
    :func:`_chain_args`, and the treatment ledger's in the month after the frame."""
    if timing == "after":
        return (p.proj_len(),)
    return _chain_args(p, cell, timing)


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_every_head_rows`: the contract's longest cover, issued at 15 and
    run to the 100세 계약해당일, 1,021 months, every module on, issued now and 120 months
    on, composite and no-waiver; the same restated at its 100세 계약해당일, a frame of a
    month; and the same restated in force at 4, inside its 감액기간, its one cohort read at
    the chains' foot, 1,017 months, the deepest row: compiled with gcc, its ``net_cf`` and
    claims' total run on a thread of 247 KiB and not of 246, the longest rows' on 246
    (M12's review, finding 7).  Each head of :data:`STACK_HEADS`, cold in the last month,
    on a row of its own, runs its chain one cell a month from the end of the frame back to
    ``t_entry()``, 1,021 cells on the point issued now and on the one issued later, as many
    cells deep and at most
    :data:`CHAIN_OVERHEAD` more in modelx on a model just read
    (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`), and the treatment
    ledger back to its month 0, 1,142 cells on the point issued later.  Compiled each runs
    on the C stack, which the interpreter's recursion limit does not count.  1 MiB is the
    stack MSVC gives an executable's main thread unless the executable asks for more: a
    host that embeds Python, where python.exe itself asks for 2,000,000 bytes.  A thread
    whose stack is reserved at 1 MiB stands in for it on every platform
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
    assert not _stack_rows_faults(rows, cohorts, heads), _stack_rows_faults(
        rows, cohorts, heads)
    folder = compiled_case(build, tmp_path / "longest", model_points=rows,
                           edits={COHORTS: lambda _: cohorts})
    model = mx.read_model(folder, name=_name("longest"))
    try:
        calls, want = {}, {}
        for label, cell, timing in heads:
            key = _key(model, label)
            proj = projection(model, key)
            args = _stack_args(proj, cell, timing)
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            del proj
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert {cell for _, cell, _ in heads} == {cell for cell, _ in STACK_HEADS}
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
# expenses(12), before expense_maint is set to 0 and after.
STALE_CHILD = """\
import json, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
p = model.Projection
early = p[10]
values = [p.expenses(12), early.expenses(12)]
p.expense_maint = 0.0
values += [p.expenses(12), early.expenses(12), p[14].expenses(12)]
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
    imported.  This holds the compiled model to what they say, on ``expense_maint``, which
    moves ``expenses(12)`` on every point on the books then: the base ``Projection``, the
    anchor's twin at ``idx`` 0, the anchor restated in force 2 months, at ``idx`` 10, made
    before, and the anchor restated in force 64 months, at ``idx`` 14, made after, so that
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
                          encoding="utf-8", errors="replace", timeout=300,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    assert done.returncode == 0, done.stderr
    base, early, base_after, early_after, late = json.loads(done.stdout.splitlines()[-1])
    model = mx.read_model(folder, name=_name("stale"))
    try:
        p = model.Projection
        before = (p.expenses(12), projection(model, 10).expenses(12))
        p.expense_maint = 0.0
        fresh = (p.expenses(12), projection(model, 10).expenses(12),
                 projection(model, 14).expenses(12))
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
    modelx's: point 16's description, the anchor in force 240 months, its first rows and
    counts; point 29's, the no-waiver point issued 13 months on; and the block's lines for
    each point and its first rows.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("16",), ("29",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "16", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
