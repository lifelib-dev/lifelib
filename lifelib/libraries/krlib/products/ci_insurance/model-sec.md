# In-Force Implementation Notes

**Status:** Draft, 2026-12-24. `CI_KR_SEC` is [`CI_KR_S`](model.md) taught to project from
a valuation date. Besides policies issued at that date, it takes policies already in force
there, in any month of their life, pre-CI or with post-CI policies of their own, and
policies to be written in the ten years after it, as lifelib's `basiclife/BasicTerm_SE`
extends `basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what running
in force changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E`
for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`: the same formulas compile under modelx-cython, from
`sample_sec.py` and `spec_sec.py` beside the model (KRLIB-SEC-PLAN.md KR2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `CI_KR_S` on another time axis, and it reads `CI_KR_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced; everything else is a
> **[std]** standardization, the decrement tables documented constructions. Replace them
> with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/ci_insurance/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/ci_insurance/run_sec.py 15         # point 15: the loan point in force 425 months
python products/ci_insurance/run_sec.py --block    # every model point, summed row by row
python products/ci_insurance/run_sec.py 15 --cython # point 15 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about two and a half
minutes, and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer
than the build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints the anchor cell's first twelve rows of cash flows, with the policy counts
and the values behind them. Three lines to the same thing for point 15:

```python
import modelx as mx
model = mx.read_model("products/ci_insurance/CI_KR_SEC")
model.Projection[14].result_cf()     # point 15, the table's fifteenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `CI_KR_S`'s takes a `point_id`: `Projection[14]` is point 15, the loan point in
its 36th policy year, and its `point_id()` says so. `result_cf()` has `CI_KR_S`'s columns — `pols_if`, `premiums`, `claims_ci`, `claims_death`,
`claims_death_ci`, `claims_lapse`, `claims_lapse_ci`, `claim_expenses`, `expenses`,
`commissions` and `net_cf` — with one row per month from the valuation date, `t = 0 …
proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`CI_KR_S`'s columns, with `pols_new_biz`, the policies issued in the month, second.
`result_val()` sets out the 계약자적립액 (*gyeyakja jeongnibaek*, the policy account), the
surrender charge and values, the benefit, the acceleration and the nominal residual of a
claim in the month, and the payable residual per post-CI policy, at the month-end that
closes each row, and the loan at the month-end that opens it.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "CI boheom (jungdae
jilbyeong boheom, critical illness)", the acceleration "seonjigeup biyul", the surrender
forms "gibon hwangeup-hyeong", "jeohaeji hwangeup-hyeong" and "muhaeji hwangeup-hyeong",
the age basis "boheom nai", and amounts are in KRW.

The runner is jplib Term's, and `--build DIR` runs a build made elsewhere (*The compiled
model*). The tool goes with the library, into lifelib and into a `lifelib.create()` copy,
so `--cython` builds there as here.

## Two clocks

`t` counts months from the valuation date, the same month for every model point, so row
`t` of one point's frame is the same calendar month as row `t` of any other's, and a block
is the frames summed row by row. `duration_mth(t) = duration_mth_init() + t` counts the
months the policy has been in force, and every contractual quantity reads it: the attained
보험나이, the policy year, the 90-day 보장개시일, the first-year 감액, the CI cover's end at
the 100세 계약해당일, the lapse curve, the premium's and the waiver's end at 납입완료, the
suppressed surrender value and the loan's draw. The values keep `CI_KR_S`'s second index,
the policy month-end `d`, from the month-end the point opens at, `d_base()`, and a post-CI
cohort its label `s`, the month-end its acceleration was paid at, with a flag, 1 for a
first-year 감액, where `CI_KR_S` writes the label negative.

A point issued at the valuation date has `duration_mth_init() = 0`, and the two clocks
coincide: it is `CI_KR_S`, cell by cell, at every argument `CI_KR_S` evaluates in projecting
it. One in force has `duration_mth_init() > 0`, and its
frame runs `t = 0 … proj_len() − 1`, `proj_len() = end_mth() − duration_mth_init()`, to the
same end of cover. One to be issued `k` months on has `duration_mth_init() = −k`: its frame
holds `k` months of zeros before issue, `t_entry() = k`, and its policies arrive in month
`k` as new business.

Expense inflation runs on the valuation clock: `inflation_factor(t) = (1 + inflation_rate)
** (t // 12)` on every point, in valuation-date won, where `CI_KR_S` inflates from issue
(KRLIB-SEC-PLAN.md D7).

## The in-force interface

Each row of `model_point_table_sec.csv` is a model point: `CI_KR_S`'s columns, with
`policy_count` for its `pols_if_init`, and five more. Each state is the one `CI_KR_S` holds
entering month `d`, at the month-end `d`, before month `d`'s events.

| Column | What it holds | At the instant |
|---|---|---|
| `policy_count` | the **pre-CI** policies, the count weighting the point; post-CI policies are the companion's | entering month `d`; on a point not yet in force, the count to be issued |
| `duration_mth` | the completed policy months at the valuation date | `d`; 0 issued then, `−k` issued `k` months on |
| `waived_frac_init` | the share of the pre-CI count whose premium the 장해 50%+ 납입면제 waives | entering month `d`, S's `pols_waived(d) / pols_if_pre(d)` |
| `loan_pp_init` | the 보험계약대출 balance per policy, interest accrued to it, history | entering month `d`, S's `loan_pp(d − 1)`; a draw at `d` is month 0's; 0 where the draw lent nothing, its value 0, `proj_len()` refusing more than a won |
| `prem_int_rate` | the 예정이율 fixed at issue, which fixes the net premium, the account, the benefit and both floors | the point's own (KRLIB-SEC-PLAN.md §6.3, *Decided* 4) |
| `i_loan` | the 보험계약대출이율 the balance accrues at | the point's own |

The post-CI policies are a stock of their own beside the pre-CI count, in a companion,
`ci_cohort_sec.csv`: one row for each cohort holding lives at the valuation instant,
`point_id`, `s`, the month-end its acceleration was paid at, `reduced`, 1 for a first-year
감액 cohort, `pols_if_ci_init`, its policies, counted as the policies are, and
`resid_nominal_pp_init`, the nominal residual its claim fixed, `r B(s)`, or `(1 − a f)
B(s)` on a 감액 cohort, history. A cohort carries its nominal from its claim: the residual
death benefit is `max(r B(s), c V(d + 1))`, the nominal at the claim's month-end and the
floor at the death's. `Data` reads the cohorts in `CI_KR_S`'s order, the 감액 cohorts first
and then the full ones, each by its label, whatever order the file holds them in, so that
the cohorts' sums add in `CI_KR_S`'s order; a point holds as many as its duration decides,
up to 1,032 under the contract's bounds, and a point of claimants alone, `policy_count` 0
and cohorts that hold lives, is a point.

The model reads every column of `model_point_table_sec.csv` but five, `policy_id` and the
four that record where the generator took each shipped row from, `row_kind`,
`source_policy_id`, `source_mth` and `source_refs`: no cell or check reads them, and an
administration extract need not carry the generator's four. `run_sec.py`'s report reads
the first three of those where the table has `row_kind`, to name the row of `CI_KR_S`'s
table each point was taken from, and leaves that out where the table has none; a table
with `row_kind` but without either of the other two meets `KeyError` there; nor does the
report read `source_refs`, which names the References a row was read from S under. The
report names each point by its `policy_id`, and meets `KeyError` on a table without the
column. The model reads every column of `ci_cohort_sec.csv`.

The premiums paid to date, the account and the surrender charge need no column: each is a
closed form of the contract's terms fixed at issue, read from the point's own premium and
basis, `CI_KR_S`'s formulas. The pricing, the net premium's expected values and annuity,
runs backward from the end of cover, as `CI_KR_S`'s does, but by policy year, a loop over
the year's months in each cell, so that its recursion is a cell a year, not a month
(*Decided* 3).

## The model points

`model_point_table_sec.csv` holds 20 points, each generated from `CI_KR_S` and its table by
`tools/gen_sec_points.py`, never typed: points 1 to 9 are the twins of `CI_KR_S`'s nine new
business points, issued at the valuation date; then the anchor cell at 13, past its first
anniversary, its 감액 cohorts carried; the 무해지 point at 98, every first-year claim a 감액;
the anchor at 211, where its 감액 cohorts' nominals meet the floor; the anchor at 240,
납입완료; the loan point at 145, a month past its draw, and at 425, where its loan passes the
least nominal and the post-CI deaths are netted cohort by cohort; the 110% point at 840, its
CI cover's end; the point issued at 15 at 1,020, its CI cover's end and the longest
companion; the anchor in its last month, 851, carrying no cohort; the loan point to be
issued 13 months on; and the loan point at 300 read from `CI_KR_S` at a loan rate of 6%,
which no row restated at the shipped References holds. `ci_cohort_sec.csv` holds their
3,372 cohorts.

## Counts and timings

The count is the pre-CI state and the post-CI state, each one cell a month from `t_entry()`:
`pols_if_pre(t)`, the waived count within it, `pols_waived(t)`, and `pols_if_ci(t)`, every
cohort's count summed, which an acceleration moves from the one to the other.
`pols_if_at(t, "BEF_NB")` is the count carried into month `t`; `"BEF_DECR"` adds the month's
new business, and is `pols_if(t)`, the count every flow weights; `"BEF_LAPSE"` and
`"AFT_DECR"` are `CI_KR_S`'s. `pols_if_init()` is `policy_count()` and the cohorts' count on a
point in force, and 0 on one not yet in force. Every count, flow and rate is 0 outside
cover, before any rate is read.

A cohort's count at month `t` is its count at the valuation date, or at its claim, times
`ci_surv(t) / ci_surv(u)`, the post-CI survival between, which this model bases at the
valuation date and `CI_KR_S` at issue; the ratio is the same.

## Departures from CI_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
value read at a month-end keeps it, each recursion opens at `t_entry()` or `d_base()` from
the opening state, and each recursion over the frame's end runs by policy year. Nineteen
cells are new with running in force, two of them the basis, which replace two References;
four of `CI_KR_S`'s cells, keyed by a month and a signed label, are gone, their counts
formed inside the loops that read them.

| Cells | `CI_KR_S` | `CI_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, new | `12 (ω − x + 1)`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, past cover, on a Reference outside its domain, on a 납입기간, a CI cover or a loan that does not end before cover does, on a loan balance from a draw that lent nothing, where the post-CI mortality or surrender would reach 1, and on a cohort past CI cover or at a label `CI_KR_S` forms none at | The frame starts at the valuation date |
| `pols_if_pre`, `pols_waived`, `pols_if_ci`, `pols_if_at`, `pols_if_init`; `waived_frac_init`, `pols_if_ci_init`, `resid_nominal_pp_init`, `ci_cohorts_held`, `ci_cohorts_reduced_held`, new | from `pols_if_init` at `t = 0` | one cell a month from `t_entry()`, the pre-CI count, its waived share and the cohorts carried in | Policies in force at the valuation date open the count |
| `ci_cohort_ids`, `pols_if_ci_at`, `ci_cohort_entrants`, `resid_db_pp`, gone | a cohort's count and payable residual cached by month and signed label | formed inside the loops of `resid_db_total_pp` and `claims`, over the cohorts carried and those formed since, in `CI_KR_S`'s order | No cache keyed by a month and a cohort, the square of the frame (§6.3, *C*) |
| `check_resid_floor_resid` | both limbs over the total and, at each 계약해당일, each cohort's `resid_db_pp` against its own | both limbs over the total alone | With no `resid_db_pp`, a sweep cohort by cohort could compare only a maximum it took itself with its own operands, and fail on no input (M5's review, finding 8) |
| `resid_nom_total_pp`, `resid_db_total_pp`, `claims(t, "DEATH_CI")` | over every label formed from issue | over the cohorts carried and formed since | The cohorts the point holds |
| `resid_nom_min_pp`, `resid_nom_max_pp` | over every label formed from issue, a full label with no entrants included | over the cohorts carried and formed since | They choose among three exact forms and move no number (*Decided* 2) |
| `ci_surv` | 1 at issue | 1 at `t_entry()` | The survival between two months is the same ratio |
| `accel_benefit_pp`, `resid_nominal_pp`, `pols_ci_in` | a signed label | a label and a flag | No negative argument (R1, *Decided* 7) |
| `ci_reduced_share`; `ci_reduced_share_at`, new | of month `t` | of the policy month `duration_mth(t)` in cover, a closed form on the policy clock | `proj_len()` reads it at a carried cohort's claim month, before the valuation date (M5's review, finding 3) |
| `loan_pp`; `loan_pp_init`, new | from 0 at issue | from `loan_pp_init()` at `d_base()`, raising before it | The balance carried in, history (K14) |
| `prem_int_rate`, `i_loan`, new | References | cells reading the point's columns | The basis fixed at issue is each point's (*Decided* 4) |
| `epv_resid`, `epv_ben`, `annuity_due` | recursions a month at a time to the end of cover | recursions a policy year at a time, a loop over the year's months in each | The chain a cell a year (*Decided* 3) |
| `check_decrement_sum_resid`; `pols_exit_cum`, `pols_exit_run`, `pols_exit_err`, new | `sum` re-adding the history at every month | a running total from `t_entry()`, carried a month at a time as `sum` carries it, its running sum and its error (*The compiled model*) | Memory as the frame, not its square |
| `pols_on_books`, new; `check_pols_roll_fwd`, `check_ci_state_roll_fwd`, `check_decrement_sum`, `check_resid_floor`, `check_net_cf` | per policy | times `max(pols_on_books(), 1)` | The residuals are rounding on that many lives |
| `check_pols_roll_fwd_resid`, `check_ci_state_roll_fwd_resid` | `pols_if(t + 1)`, `pols_if_pre(t + 1)` | the counts carried into `t + 1`, before its new business | The next month's new business is no part of month `t`'s movement |
| `check_pol_val_roll_fwd`, `check_cv_carve_out`, `check_loan_roll_fwd` | over the month-ends from issue | from `d_base()` | The month-ends before the valuation date are history |
| `mort_rate_at_age`, `ci_rate_at_age`, `omega_age`, `lapse_rate_base`; `Data`'s checks | the tables read as they stand, `omega_age` the first age at q = 1 in the file's order | each table checked by `Data` before a value of it is read; a read beyond a table refused by name; `omega_age` the least age at q = 1, whatever the file's order | A blank rate is NaN, a key gapped or repeated a `KeyError` only where a projection reaches it, and a table read out of order a longer frame |
| `cv_std_pp`, `claims`, `check_resid_floor_resid`, `check_cv_carve_out_resid`, `ci_wait_factor_mth` | floors written `max(0.0, x)`, residuals `min(0.0, x)`, the waiting period's clamp `min(1.0, max(0.0, x))` | the value first | A NaN reaches the checks; no number moves |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)` | A point in force bears neither, one issued later both in its issue month |
| `inflation_factor` | from issue | from the valuation date | Valuation-date won for every point (D7) |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s |

Two of `CI_KR_S`'s own defects are refused rather than projected. Where the post-CI annual
mortality, `mort_adj × mort_ci_factor × q(a)`, reaches 1 at an attained age inside CI
cover, `CI_KR_S`'s closed form reads every cohort formed after it as empty, and
`proj_len()` refuses the point, naming the age, before anything is projected (*Decided*
6); the post-CI surrender reaching 1 likewise. And where CI cover does not end before
cover does, a terminal age below `ci_cover_end_age`, the accelerations of cover's last
month enter the post-CI count past the frame and leave the books by no decrement,
`CI_KR_S`'s roll-forward failing by them; `proj_len()` refuses the point, naming the
Reference and the terminal age (M5's review, finding 2). `CI_KR_S` is left as it is. A
blank switch and the states the contract does not write, which `CI_KR_S` projects, are
refused here too: a loan balance carried from a draw that lent nothing, its value 0, and
a post-CI cohort at a label `CI_KR_S` forms none at, a full cohort where every claim of
the month is a 감액 or a 감액 cohort where none is (M5's review, findings 1 and 3). At a
`first_year_factor` of 1, or a breast share of 0, `CI_KR_S` forms no 감액 cohort, so an
in-force point carrying one is refused, and the first year's References are held to
their domains on every point carrying a cohort paid in its first policy year, as on a
point in it. A balance above the most a draw could lend, the elected share of the value
at the draw accrued at the loan rate, is not refused: the loan rate is not fixed at
issue, the point's being today's, so that a history at a rate since revised runs above
it, as the K14 row's does (§6.3, *K14*), and no ceiling of the 보험계약대출이율 is sourced to
hold it to.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (KRLIB-SEC-PLAN.md KR2, M6). Compiling
changed how each cell reads its inputs and spells its codes, and one number's last bits:
what its reports computed on each committed point was frozen before the change, and they
still compute it, to 1e-10 of each column's largest value (*Tests*, below); and every value
the in-force model cached on the committed points and on the full splice grid, 27,336,314 of
them, was this one's, bit for bit, when the change was made, every raise the same raise, but
446,331 of the decrement sum's: its residual, `check_decrement_sum_resid`, and the running
total it is formed from, `pols_exit_cum`, which now sum the months' exits as `CI_KR_S`'s
`sum` does from Python 3.12, compensated, where the in-force step added them left to right,
and part from it in their last bits, by at most 1.4e-15 of a life (*What compiling changed*,
below). Cell by cell, at every argument a full modelx sweep evaluates, the compiled model
computes what modelx computes, bit for bit, on the committed points, on the core of the
splice grid, which takes the branches they do not, at the contract's longest covers, where
the caps on mortality bind, on points counting no pre-CI policy, on keys written as floats,
where the sums pass the largest float and where each cohort loop's order shows. The compile
tests hold it so on x86-64, and to 1e-12 relative elsewhere, where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py ci_insurance                   # in place, beside the model
python build_sec_cy.py ci_insurance --out /tmp/ci     # elsewhere, with the CSVs
```

The tool exports the model to `CI_KR_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `CI_KR_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/ci_insurance")        # the directory holding the build
from CI_KR_SEC_nomx_cy import mx_model as model
model.Projection[14].result_cf()                   # point 15, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about two and a half minutes with gcc, 145 s here at a 1-minute load
of 3 to 4, and needs modelx-cython, which needs a C compiler, so
the models do not require it: `pip install modelx-cython`, or `pip install -r
requirements-cython.txt` in the source repository, which pins the release the compile tests
run. `run_sec.py --cython` builds in place when it finds no build, or one older than the
model, the sample, the spec or the tool, and `--build DIR` runs a build made with `--out
DIR`. Nothing a build writes is committed. All of it derives from committed files, and an
extension module is built for one operating system, processor and Python
(`_mx_classes.cpython-313-x86_64-linux-gnu.so` here); in place, `.gitignore` covers all of
it. The tool is the library's own, so lifelib and a `lifelib.create()` copy build as the
source repository does.

### What compiling changed, and why

A compiled cell is fast when its body is C, and types alone do not make it so: a cell whose
body still looks a value up in a DataFrame or compares text runs Python under its C
declaration. So each input now reaches a cell as a number, as uslib's `Term_US_SEC` was
taught first (USLIB-SEC-PLAN.md R1 to R17), and krlib's `Term_KR_SEC` after it:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[14]` is point 15, and `point_id()` returns the
  label, which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `prem_term()` is `int(data.prem_term()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The two columns of opening state and
  the two of the basis fixed at issue are vectors too, and so is the companion, by point
  and cohort.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the sex into the row of the mortality
  and incidence tables it selects, `sex_code`, M 0 and F 1; the 감액's scope into the flag
  `is_scope_all`, 1 where every first-year claim is a 감액; and the lapse basis into the
  flag `is_log_linear`, 1 for the 원칙모형's curve. Each decodes as `CI_KR_S` reads the
  column, which a test holds on every value a column can hold, and what it cannot hold it
  refuses (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from the table's first age, `mort_age_first`, so that the index is the
  age less the first, 96 wide as shipped, ages 15 to 110: sized by the table's own ages,
  which `Data` holds to one row an age, it pads nothing below the first, so that a table
  moved whole to far ages is no wider (KRLIB-SEC-PLAN.md §4, *Decided at M2*). Each sex's
  terminal age, the least age whose rate is 1, is `omega_age`, an int64 by sex. The
  incidence table is `ci_incidence_array`, by sex, attained age from its first age, 15, to
  its last, 100, and cause, cancer 0 to ltc 4, the order `CI_KR_S` sums the five in. The
  lapse table is `lapse_table_array`, by policy year less 1. And the companion is four
  arrays by point and cohort, `ci_cohort_s`, `ci_cohort_reduced`, `pols_if_ci_init` and
  `resid_nominal_pp_init`, `j` counting a point's cohorts from 1 in `CI_KR_S`'s order, the
  감액 cohorts first, each kind by its label, as wide as the most cohorts a point holds and
  one more, 1,031 as committed, beside each point's count of cohorts, of 감액 cohorts and
  its last label. Column 0 and the columns past a point's last cohort hold a padding,
  NaN, 0 for a label and −1 for a flag, and nothing reads it. The one cell that reads each
  table checks its key against the table's extent first: `mort_rate_at_age` and
  `ci_rate_at_age` the age either side, `ci_rate_at_age` its cause from `CANCER` to `LTC`
  too, and the companion's four accessors the cohort from 1 to the point's last; and
  `lapse_rate_base` reads the policy year clamped to the table's, as `CI_KR_S` reads its
  level tail.
- **Codes.** A timing, a kind, a cause or a cohort's flag, which `CI_KR_S` spells as text
  or as a cohort label's sign, is an int Reference named as the text: `BEF_NB = 0` to
  `AFT_DECR = 3`, in the order of their instants within the month; `CI = 0` to `LAPSE_CI
  = 4`, in `result_cf()`'s order, and `ALL = 5`; `CANCER = 0` to `LTC = 4`; and `FULL =
  0` and `REDUCED = 1`, a cohort's label beside its flag. A call reads as before, less the
  quotes: `claims(t, DEATH_CI)`. A string argument would give the cell a dictionary for a
  cache, where a code indexes a C array, so codes are numbered from 0 without a gap. The
  three caches of a month and a code share one inner width, 6, the kinds' with their
  total, so the count refuses the codes 4 and 5 as no timing and a month's entrants the
  codes 2 to 5 as no flag, in both engines.
- **The claims total, a code of its own.** `CI_KR_S` totals the five kinds as
  `claims(t)`, its `kind` defaulted to `None`, an expression adding them left to right in
  `result_cf()`'s order, with no `sum`. A default compiles as a keyword parameter the
  typing guard refuses, and `None` is no C integer, so the total is `claims(t, ALL)`, and
  `net_cf` reads it. The total is the same expression, and a test holds it to `CI_KR_S`'s
  by its bits in every month of the anchor's and the loan point's twins, and of every twin
  on the full grid, and holds its order on a committed row where the kinds added in
  another order part from it.
- **Three sums, `sum`'s loop written out.** `CI_KR_S` takes three sums with Python's `sum`
  over many terms, which compensates since Python 3.12: the payable post-CI residual over
  the cohorts, `resid_db_total_pp`, in the months the floor of the account falls among
  their nominals; the post-CI deaths over the cohorts under the 보험계약대출, `claims(t,
  DEATH_CI)`, in the months the loan does; and the decrement sum's total of every month's
  exits (KRLIB-SEC-PLAN.md §6.3, *C*, *Sums*). Each is `sum`'s loop written out, Neumaier's
  improvement of Kahan's summation, the rounding error of each addition carried and added
  back once at the end unless it is not a finite number. The two cohort loops run over
  their terms in `CI_KR_S`'s order, in four blocks, the 감액 cohorts carried and formed
  since, then the full ones, and a test holds each to `CI_KR_S`'s by its bits in every
  month of the anchor's and the loan point's twins, and of every twin on the full grid, and
  its order, its blocks' with it, on rows of its own making, in modelx and compiled: the
  terms reversed, the full cohorts before the 감액 ones, the full cohorts formed since before
  those carried, in either loop, and the payable residual's 감액 cohorts formed since before
  those carried, each parting from it. A month forms a 감액 cohort in a first policy year
  alone, where only an all point's 감액 share is exact, a breast point's being libm's, and an
  all point forms and carries no full cohort there, so where the 감액 cohorts formed since
  stand against the full blocks, and the post-CI deaths' two 감액 blocks against each other,
  no row of exact rates shows, and it is unheld (M6's review, finding 2). The decrement
  sum's total is carried a month at a time, as `sum` carries it: its running sum,
  `pols_exit_run(t)`, and its carried error, `pols_exit_err(t)`, two chains of a cell a
  month, and `pols_exit_cum(t)` their sum, which is `CI_KR_S`'s `sum` over every exit from
  issue on a twin, to the bit. The in-force step added the months left to right, as `sum`
  does on Python 3.11, so this alone moved the residual's last bits (above). The CI claim's
  `sum` takes two terms, the full cohort's and the 감액's, whose sum is one rounded addition
  in either order, and it is written out too. Where a total passes the largest float its
  carried error is not added back, as `sum`'s is not, and a test holds each so, the
  decrement sum's on a row whose exits' running sum overflows. On Python 3.11, whose `sum`
  adds left to right, `CI_KR_S`'s three sums part from these in their last bits, and the
  bit tests skip there, naming Python 3.11; the twin identity's floors on the decrement
  sum's residual and the cash flow statement's hold them there (*Tests*).
- **Plain sums of the model's own, in `CI_KR_S`'s order.** Beside `sum`'s three, the model
  forms two totals `CI_KR_S` has not: the cohorts carried at the valuation date, summed
  left to right from 0.0 in the companion's order, into their count, `pols_if_ci` at
  `t_entry()`, and their count times nominal, `resid_nom_total_pp` there, where `CI_KR_S`
  rolls both forward from issue. The order shows on committed rows, the count's on the
  무해지 point at 98 and the nominal total's on the anchor at 13, and every flow on a row
  carrying cohorts rests on it, so a test holds each to its terms in the companion's order
  by its bits, and the terms reversed parting from it; and the incidence's five causes in
  `ci_rate_base`, `CI_KR_S`'s own loop, likewise, at the anchor's issue age (M6's review,
  finding 3).
- **The contract's parameters, floats.** The 해약공제계수's cap `surr_chg_coef_cap`, the
  해약공제기간's cap `surr_chg_years_cap`, the CI cover's end `ci_cover_end_age` and the
  waiting period `ci_wait_days` are parameters the projection computes with, where the
  contract's bounds, `issue_age_min` and the rest, are read by `proj_len()`'s refusals
  alone. So they ship as 20.0, 7.0, 100.0 and 90.0, C `double`s compiled, and a value that
  is not whole, 7.5, is held as set and refused in both engines, the message printing it
  as the float it is, where an int Reference would hold 7.5 as 7 compiled and project on
  it without a word. The years and the age are compared with counts and never converted:
  the loops count their years up to them.
- **Python's own math, kept where it is the number.** The log-linear lapse curve's rate,
  `lapse_rate(t)`, takes `math.log` and `math.exp` as `CI_KR_S` does, which compile to
  calls of Python's functions, and only there: C's `log` and `exp` may differ from them in
  a last bit on some platform, and the curve is a rate of every month in force. No other
  formula outside the reporting cells calls a Python builtin outside its refusals but
  `int`, `float`, `bool`, `abs`, `min`, `max` and `range`, which Cython turns into C on C
  numbers, and every `int` is of a C integer, an element of an int64 vector, an int
  Reference or a policy clock.
- **Zero divisors, none.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. No
  divisor an accepted input brings to 0 is left: the annuity's sum opens with 1; the
  survival `1 − q` is below 1 only where `q` is a table rate below 1; the monthly roots and
  the terminal year's spread divide by 1 to 12; the surrender charge's run-off by its
  period, guarded where it is 0; the waiting period's share and the 감액's share by the
  causes' total and the month's base rate, each guarded where it is 0; the post-CI
  survival's ratios by the survival at a cohort's first month, guarded where it is 0; the
  in-force mean residual by the post-CI count, guarded; and the log-linear curve by its
  target rate and its years less 1, which `proj_len()` refuses at 0 and guards where the
  term is a year.
- **Reporting cells stay Python.** `model_point()`, the label accessors `sex()`,
  `first_year_scope()` and `lapse_basis()`, and the three reports return a table row, text
  and DataFrames, for a reader, for `run_sec.py` and for the comparison with `CI_KR_S`.
  No other cell calls them, so they cost the projection nothing. Each label validates its
  column, as `CI_KR_S`'s do, so each returns text or raises, and compiles to `str`. The
  nine checks compile to C, each a `bint`.

The `Data` docstring lists its 39 vectors, arrays and extents, each with the column or file
it comes from. The six readers stay Python, returning DataFrames and a path, and no
`Projection` cell but `model_point()`, which the labels read, reads them. Every other cell
of `Projection`, 146 of its 153, returns a C `bint`, `long long` or `double`, and caches a
single value, or a C array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,274 by `t`, of `double`, `long long` or `bint` | the 49 cells of `t` alone: every count, rate, factor, premium and cash flow; the post-CI survival, the nominals and the payable residual; the policy clock, its year and the attained age; the decrement sum's running sum and error and the checks' residuals of a month; and the flag `is_active` |
| a C array of 1,274 by 6 | `pols_if_at(t, timing)`, `claims(t, kind)` and `pols_ci_in(t, reduced)` |
| a C array of 1,153 by policy month-end | the 14 cells of `d`: the account, the values, the benefit, the surrender charge, the premiums paid, the loan, its room and its draw, and the residuals of a month-end |
| a C array of 1,153 by policy month | the 14 cells of `u`: the pricing's rates, its waiting period's share and its two EPVs and annuity, the 감액's share at a label, the lapse table's rate and the account's roll-forward residual |
| a C array of 1,153 by 2 | `accel_benefit_pp(s, reduced)` and `resid_nominal_pp(s, reduced)`, by a cohort's label and flag |
| a C array of 111 by attained age, or of 111 by 5 | `mort_rate_at_age(y)`; `ci_rate_at_age(y, cause)` |
| a C array of 1,033 by carried cohort | the companion's four accessors |
| one `bint`, `long long` or `double` | the 58 other cells without a parameter: the point's numbers, flags, opening state and basis, the ends of its frame, the net premiums and the surrender charge's cap, and the nine checks |
| a Python object, or `str` | the seven reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell the
run never calls compiles as a Python object. So `sample_sec.py` runs the three reports and
the nine checks on every committed point, and then the cells no report reaches:
`model_point()` and the three label accessors, which only a reader asks for; `point_id()`,
which only a refusal names; `ci_wait_factor()`, `disc_factor()` and `prem_net_level_pp()`,
which no formula reads; `ci_rate(t)`, the year's incidence, which the monthly rates are
formed beside; the count at `BEF_LAPSE` and `AFT_DECR`, which no formula reads, in every
month of the frame and the month after it; and `loan_avail_ci_pp(d)`, the post-CI loan
room, at every month-end of the frame. It runs the committed points alone: the export reads
the CSVs of the directory the build is made in, which in place is the product directory.
The committed points leave branches untaken: the caps on mortality, every module on one
전기납 point and a loan after 납입완료, which the splice grid's variants take; and a power past
the largest float. That still types every cell, because every branch of a cell returns the
one type its others return, a count a float in every branch, `0.0` or `False` outside cover,
and on points that take those branches the compiled model computes modelx's numbers
(above). The sample also raises the recursion limit, which modelx raises and its export
does not (*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and in
the month after it, `t = proj_len()`, which the roll-forwards read and the compile tests'
full sweep evaluates every monthly cell at; plus one because the index starts at 0, and no
more, which a test holds to the spec's own derivation:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,274 | 1,273. The longest cover is 96 years, from `issue_age_min`, 15, to the end of the terminal year at `omega_age_max`, 110; issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, its frame is 12 × 96 + 120 = 1,272 months, `t = 0 … 1,271`, and the month after, 1,272, whose roll-forwards' residuals read the counts carried into 1,273 |
| `t`, `timing`; `t`, `kind`; `t`, `reduced` | 1,274 by 6 | `t` as above, by the four timings, by the five kinds and their total, and by the two flags: every 2-D cache of one outer size shares one inner width, the widest, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2) |
| `d`; `u` | 1,153 | 1,152: the month-end that closes the longest cover's last month, where the values, the surrender claim and the checks of a month-end read, and the account's last annuity and EPVs |
| `s`, `reduced` | 1,153 by 2 | 1,152: a cohort's label, the month-end its claim was paid at, read at the month-end closing the frame's last month for the cohort it would form, by the two flags |
| `y`; `y`, `cause` | 111; 111 by 5 | 110: the attained ages of cover, from an issue age to the terminal age, `omega_age_max`, by the five causes, inside CI cover alone |
| `j` | 1,033 | 1,032: the most cohorts a point can carry, each full label of the longest CI cover, 12 × (`ci_cover_end_age` − `issue_age_min`) = 1,020, and the first year's twelve 감액 labels |

`proj_len()` refuses an issue age outside `issue_age_min` to `issue_age_max`, a mortality
table whose terminal age for the point's sex is past `omega_age_max` and a carried cohort
paid past CI cover, in modelx as compiled, and `Data` a point issued more than
`future_horizon_mth` months ahead, so no report on a point the model projects runs past
these caches. Those three References, `ci_cover_end_age` and the horizon are the contract
the sizes are derived from. Lower `issue_age_min`, raise `omega_age_max` or
`ci_cover_end_age` or lengthen the horizon, and a report runs past the caches in the
compiled model alone: an argument past its size raises `IndexError`, naming nothing, where
modelx projects. Each needs the sizes derived again, as `spec_sec.py` derives them, and a
rebuild; a longer horizon, `t` raised to 12 × 96 + the horizon + 2.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `years` in `ci_cover_end()`, stays a Python object, though the cell
is typed `long long`; and with it a local takes one type through its cell, so each cohort
loop's running sum, its error and its term are locals of their own, beside the label and
the month the cohorts read, ints. Without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of
every decrement here, is a complex power, which gcc computes with `cpow` rather than `pow`,
and its last bits can differ from Python's; and gcc fuses a multiply and an add where the
target has the instruction, one rounding where Python rounds twice. The tool's docstring has
the detail, and uslib's [`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md)
the measurements that put each there. With all four, every compiled value here agrees with
modelx bit for bit. The compile tests hold each directive in the module's first line, and a
static test holds the tool's line to the two and no other: `cdivision=True` would make `//`
on C integers truncate where Python floors, and `boundscheck=False` or `wraparound=False`
would change what an `idx` outside the table reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of
1,521,112 bytes, the type's basic size, which holds every cell's cache, and deleting it,
`del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference cycles,
and only Python's cyclic collector frees it. That is why `run_sec.py --block` collects
after each release, in its frame pass and in its projections (*Run it*, above), and a test
runs the compiled runner on the committed points and finds no ItemSpace but the base alive
after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no
limit raised. What it needs is stack. The deepest call the contract allows, a cold chain
head in the last month of the longest cover, the 전기납 point from 15 to the terminal age,
every module on, now or 120 months on, runs its chain back to `t_entry()` or `d_base()`,
up to 1,271 months, one cell a month and at most sixteen more in modelx, which a test
holds: the two states' counts and the waived count's, the post-CI survival's and the
nominals', the decrement sum's running sum and error and its total and residual over them,
`net_cf`'s over them all, the loan's and the pricing's, a cell a policy year; and the loan
drawn at year 1, whose draw reads the value there, and with it the pricing's chain, cold,
standing on the loan's. Compiled with gcc, the deepest of them, the decrement sum's carried
error and total and its residual in the last month, touches 228 KiB of stack beyond its
thread's start, 240 KiB in all, and the loan's roll-forward residual on the early draw 224:
called cold one after another, they ran on a thread of 256 KiB and not of 192. That is
under the 320 KiB at which a chain is read previous month first or blocked by policy year
(KRLIB-SEC-PLAN.md K22), and none is: the pricing is blocked by policy year since the
in-force step, and every other chain runs a cell a month. A test runs every chain head at the longest cover in a
thread of 1 MiB, the stack Windows gives a program's main thread unless the program is
linked for more, and again on the main thread, which is where `run_sec.py --cython` runs.
MSVC's frames may be larger than gcc's, and the `cython_kr` CI job, which runs the test on
Windows too, is the check on them. The export recurses in Python instead, and the deepest of
every cell the last month and the closing month-end read, and of every cell of a month-end
or a policy month at the last two, each measured called cold on the three longest rows in a
process of its own and the deepest bisected, is the loan's roll-forward residual on the
early draw at the closing month-end, `check_loan_roll_fwd_resid(1152)`, which reads the
loan at the month-end past the frame and needs a recursion limit of 2,507, the loan itself
there 2,503 and the decrement sum's total 2,356; the reports, checks and cells the sample
runs in ascending `t` need 210; so `sample_sec.py` sets 11,000, four times the deepest,
rounded up to the thousand.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table or the companion, each assumption table a reader cannot read,
each point the frame refuses, in the order of its refusals, each cohort the frame finds
empty in `CI_KR_S`, each Reference off its domain, a key read beyond a table, either side,
a cohort a point does not carry, what the vectors cannot hold and each code no cell takes
inside its cache, in a cell typed `long long` or `double` as in a Python one, each naming
its point's label on an extract whose labels are no row's position plus one.

A message prints each Reference as the compiled model holds it: a rate, an amount, the
contract's parameters above and the bounds on the cover as a float, and an age bound as an
int. So a rate written as an int, 2 or −1, or a bound written as a float gives one message
in both engines, which a test holds for each Reference a refusal prints. Each age bound,
`issue_age_min`, `issue_age_max`, `omega_age_max` and `Data`'s `future_horizon_mth`, is an
int, a C `long long` compiled. modelx refuses one not finite by name on every point, and
one not whole too, the horizon in `Data`; the compiled model raises as NaN or an infinity
is set, naming nothing, before anything computes, and truncates a float as it is set:
`issue_age_min` 15.5 runs compiled as 15, which modelx refuses by name, and the horizon
12.5 as 12 and −0.5 as 0, which `Data` refuses as not a whole number of months. A test
holds what the compiled model does as each is set. No formula but the refusals reads a
bound, so it changes no number of a point both engines accept. So set each bound as a
whole number.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; and, as
  since the in-force step, an int column that is not a whole number or is `2**53` or more
  in size, and a code that names no sex, 감액 scope or lapse basis. A key written as a
  float, an age `40.0`, is read by its value, as `CI_KR_S`'s lookups match it.
- A key beyond a table, by the one cell that reads it, where `CI_KR_S`'s lookup raised
  `KeyError`: `point_id 11: mort_table.csv has no rate at attained age 14`, from
  `mort_rate_at_age(14)` on point 11, the table starting at 15, and the same from
  `ci_rate_at_age` below the incidence table's first age or past its last inside CI
  cover; and a cohort a point does not carry, 0 or past its last, from each of the
  companion's four accessors.
- A power past the largest float, which Python's float power refuses with
  `OverflowError` where C's `pow` gives an infinity: expense inflation calls Python's own
  power where its is infinite from a finite base, so that the compiled model raises the
  platform's message as modelx does (uslib's *Record — M22* form), rather than carry an
  infinity on. Only an inflation far outside the product reaches it, above about 860 a
  year over the longest frame; a test reaches it at 1e20. From a base that is not finite,
  an inflation of NaN or infinity, the power carries the NaN or the infinity on in both
  engines, as `CI_KR_S`'s does, and the cash flow statement's check fails. Every other
  power of the model raises a base from 0 to 2 to a month's root, and passes no float.
- A code no cell takes, by the cell, as `CI_KR_S`'s are: `invalid timing`, `invalid kind`,
  `invalid cause`, `invalid flag`.

An argument outside a cache raises `IndexError` in the compiled model alone: `net_cf(1274)`
or `net_cf(-1)`, which modelx answers with 0, the month being outside cover; `pols_if_at(t,
6)`, `claims(t, 6)` and `pols_ci_in(t, 6)`, `accel_benefit_pp(s, 2)` and
`resid_nominal_pp(s, 2)`, and `ci_rate_at_age(y, 5)`, which modelx refuses as a timing, a
kind, a flag and a cause it does not take; `pols_if_ci_init(1033)` and the companion's
other accessors there, which modelx refuses as a cohort the point does not carry;
`mort_rate_at_age(111)`, which modelx refuses past the table; `pol_val_pp(1153)`,
`cv_pp(1153)`, `loan_pp(1153)`, `annuity_due(1153)` and `ci_rate_at_age(111, cause)`, which
modelx computes, 0.0 past cover, and `accel_benefit_pp(1153, flag)` and
`lapse_rate_base(1153)`, which it computes from the contract's terms; and every cell inside
a cache that reads past another's, a compiled call of each cell at its cache's last
argument found: `check_pols_roll_fwd_resid(1273)`, `check_ci_state_roll_fwd_resid(1273)`
and `check_decrement_sum_resid(1273)`, which read the counts at 1,274, and
`resid_nom_total_pp(1273)` and its two bounds, which read the cohorts formed then at 1,274,
past the `t` cache, where modelx answers 0.0, the bounds' nominals or the rounding the
running totals closed the frame on; at the month-end 1,152, `check_loan_roll_fwd_resid`,
which reads the month-end 1,153, past the `d` cache, where modelx answers 0.0; and at the
policy month 1,152, `mort_rate_base`, `mort_rate_base_mth` and
`check_pol_val_roll_fwd_resid`, which read the annual rate at an attained age past the `y`
cache, where modelx refuses it past the table. A key below a cache raises `IndexError`
compiled, as one past it does: −1 in each, `net_cf(-1)`, `pols_if_at(-1, timing)` and the
other two cells of a month and a code, `pol_val_pp(-1)`, `annuity_due(-1)`,
`lapse_rate_base(-1)`, `accel_benefit_pp(-1, flag)`, `mort_rate_at_age(-1)`,
`ci_rate_at_age(-1, cause)` and `pols_if_ci_init(-1)`, where modelx answers a month before
issue with zero, the lapse table's first year with its first rate and a label with the
cover's benefit, and refuses an age or a cohort by name; and every cell of a code at the
code −1, `pols_if_at(t, -1)` to `ci_rate_at_age(y, -1)`, which modelx refuses as a code it
does not take. No projection reads any of them. An `idx` past the last row is refused in
both, with an `IndexError` at the first read of a vector, and `Projection[-1]` reads every
vector at its last element in both, so it is the table's last point, under that point's own
`point_id()`; the compiled refusal test holds both against modelx.

An annual mortality above 1 is not refused but capped, in both: `mort_rate` and
`mort_rate_ci` cap the product at 1, as `CI_KR_S` does, and a compile test holds the two
engines equal on points where the caps bind, new business and in force. A NaN would stay
NaN through any cap, in both, which the compiled model computes as a comparison that keeps
the value unless the bound is smaller.

### Speed

`python tools/bench_sec_cy.py krlib/ci_insurance` builds the model into a temporary
directory and times one block run on three engines: modelx, the export and the compiled
model. Each engine runs the committed table repeated, in a process of its own, as
`run_sec.py --block` runs a block, each point projected and then released, and the post-CI
cohorts' companion repeated with it, each copy's rows under its own points. `net_cf` is
`net_cf(t)` summed over the frame, the projection alone, as `basiclife/BasicTerm_SC` is
timed on its `pv_net_cf()`; `result_cf` is the report `run_sec.py` prints, which builds a
DataFrame for each point. Each run of the tool takes the fastest of three runs of each
engine and loop. The tool was run on one build of the model, `--build`, until three of its
runs had every engine's run start at a 1-minute load below 2, by the load the tool records
as each starts, and each time below is the median of those three, with the range of the
three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 2.70 ms (2.61–2.97) | 3.42 ms (3.38–3.69) | 377 MB |
| export | 600 | 54.0 ms (50.7–64.1) | 52.9 ms (51.6–58.2) | 189 MB |
| modelx | 120 | 1,820 ms (1,610–1,820) | 1,760 ms (1,730–1,890) | 353 MB |

On `net_cf` the compiled model runs 20.7 times its export (17.1 to 23.8 over the three), and
on `result_cf`, where building the DataFrame takes about a fifth of its time, 15.1 times
(14.3 to 17.2); it runs 618 times modelx on `net_cf` (612 to 674) and 513 on `result_cf`
(510 to 515). jplib's `WholeLife_JP_SEC`, timed the same way on its own points, ran 13.8 and
8.8 times its export, and uklib's `CI_UK_SEC` 13.2 and 5.4. A compiled `Projection`
ItemSpace is a C struct of 1,521,112 bytes, whose every cache it holds, so the release keeps
a block flat: the compiled model's peak grew by 0.4 to 0.5 MB over its 6,000 points in every
run, where modelx's grew by 164.7 to 164.8 MB over its 120. Reading the five files and
building every `Data` vector and array for those points took 0.90 to 0.98 s, and asking
every point for its frame, the runner's first pass, 0.55 to 0.70 s. Every engine, loop and
run summed `net_cf` over a copy of the table to the same -871,279,722.1, to 1e-9 relative.

Measured on 2026-12-24 on a shared machine, no other heavy run beside it: 4 CPUs (an Intel
Xeon at 2.10 GHz), each engine's run starting at a 1-minute load between 0.29 and 1.12, no
run of the tool set aside; Linux, Python 3.13.18 and gcc 13.3.0, with modelx 0.33.0,
modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, on one build of the model,
`--build`.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`CI_KR_S`'s nine points, every cell `CI_KR_S` caches agrees with this model's at the same
arguments, a signed label read as a label and a flag, and a cause and a kind as their
codes, to 1e-9 relative with no absolute floor, the residuals among them; on Python 3.11,
whose `sum` adds left to right where this model's sums compensate, as `CI_KR_S`'s do from
3.12, the decrement sum's residual is floored at 1e-11, a tenth of its check's tolerance,
and the cash flow statement's at 1e-9 of the cover on the lives, a tenth of its check's;
so every golden of `tests/test_ci_insurance_kr.py` holds here with no number copied. It also holds the
family's other rules: every frame opens at `t = 0`, `pols_if` is the `BEF_DECR` count, new
business enters once, and nothing happens before issue.

`tests/test_ci_insurance_kr_sec.py` holds the rest:

- **The splice**: each S point and seventeen variants, restated in force at months that
  straddle the product's events — the 90-day 보장개시일 and the first 감액 cohort, the first
  anniversary, the surrender charge's end, the cohorts' crossings of the floor, 납입완료, the
  CI cover's end, the value's passing of the cover and the post-CI mortality cap, the
  terminal year, and the loan's draw and its window — continues its S projection from
  there, in every cell and every report, with expense inflation at 0, the nominal bounds
  compared where the two models' label sets agree. The variants put a loan on every point
  and at an early year, the 감액 alone in the first year with a loan after 납입완료, 전기납
  from issue age 15, the premiums paid binding the benefit, the 110% floor with a 1% waiver
  on a 50% point, the post-CI factor at 5, the mortality cap below the terminal age, and
  a 납입기간 of one year on the log-linear curve, at its target rate. Each residual compares at a floor of a tenth of its check's tolerance, the counts' 1e-11
  of the lives on the books and the money's 1e-9 of the cover, on the lives too where the
  check's tolerance scales with them, each held at least ten times above the largest
  parting from `CI_KR_S` the grid measures.
- **Future new business**: issued `k` months on, a point is S's projection moved `k` months,
  with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month or label, none reads a
  month before the books open or beyond `t + 1`, none a month-end or a label past the
  frame's last, and none but the pricing's closed forms one before the month-end the point
  carries, no check's residual and not the loan among them, `result_val`'s first row the
  month-end after it; every check closes on
  every row of the splice, the policy clock is a closed form, each chain, called cold, runs
  one cell a month, and the pricing one cell a policy year, at the longest cover, and no
  cell a chain recurses through formats a refusal.
- **The count algebra**: the roll-forward of both states, `result_pols` against S's, the
  pre-CI count and the cohorts' scaled by 2.5, scaling every flow and moving no per-policy
  value; the checks closing on a trillion policies, and on cohorts carried at a pre-CI count
  of 0; and a point of claimants alone carrying its cohorts, and continuing its S
  projection in every cell.
- **Validation**: each malformed table, companion or assumption table refused by name, each
  premium term, acceleration rate and floor multiple off the contract's menus among them,
  each table relabelled off its positions so that each refusal names the rows at fault by
  their labels, and `Data`'s rules held in their order, as `proj_len()`'s refusals are held
  in theirs, at each boundary of its list; each menu member and each range's edge read, and
  each range refused one float past it, every int column and key at `2**53` among them, the
  보험계약대출 balance's rule at the draw's month-end and on each condition of the module alone,
  and each assumption table's rates one float past 1; the terminal age read from a table
  whose rows run in another order, and each sex's moved on its own, read by a man and a
  woman; each bound of the contract refusing the value just past it, written as an int and
  as a float, the message whole, and a twin once the bound moves past it; a premium term, a
  CI cover and a loan that do not end before cover does, each refused at the edge and
  projecting a year before it; a balance from a draw that lent nothing, refused a float
  above a won; a cohort past CI cover, and one at a label `CI_KR_S` forms none at; the
  cohort defect; each Reference held to its domain, accepted at its edges and refused one
  float past them, the first year's on a point in its first year and on one carrying a
  cohort paid in it, and at each value accepted the twin `CI_KR_S`'s cell by cell,
  `ci_cover_end_age` at 0 among them, no point then having CI cover; each Reference refused
  alike on every point where a value would be read as another, a check vacuous or a refusal
  unformable, and each value no point refuses failing a check or changing no number on
  every committed point; and every state `CI_KR_S` reaches accepted in force.
- **Regeneration**: the committed table and companion are what the generator makes of
  `CI_KR_S` today, and a point S counts 2 policies issued on gives counted columns twice
  S's at 1 and the per-policy ones the same.
- **History**: the loan's balance, the cohorts' nominals and the waived share read and not
  recomputed, a loan rate or a waiver rate changed at the valuation date reaching back over
  no month already run; the basis fixed at issue read from each point; an event in the
  valuation month made then; and the decrement sum's total carried as `sum` carries it,
  compensated.
- The values outside cover, an unknown kind of claim and timing of the count refused there
  as inside; the premium and renewal commission on the policy clock; expense inflation on
  the valuation clock; each cap at its bound, each post-CI bound of the frame at its edge,
  and a NaN reaching every cap and floor by a path of its own, each limb of the post-CI
  floor's residual and each loop's floor of a cohort among them; each check True at its
  own tolerance and False one float above it, on a row of a thousand lives and at the
  largest cover, each floor a tenth of it; the block; an in-force extract without the
  generator's columns; the runner; the docstrings; and what the default run's core of the
  splice grid reaches.
- **The representation**, in modelx: the claims' total, the five kinds left to right, and
  the three sums `CI_KR_S` takes with `sum`, each its loop written out, `CI_KR_S`'s to the
  last bit where `sum` compensates, on the anchor's and the loan point's twins by default
  and on every twin with `KRLIB_SEC_FULL=1`, each order shown on a row where another
  parts, the cohort loops' blocks on four rows of their own, and each at an infinite
  total, the decrement sum's where its exits' running sum overflows; the carried cohorts'
  totals and the causes' in `CI_KR_S`'s order; every decode on every value; the companion's
  padding and each reader refusing outside its array at both ends; the age arrays held from
  their tables' first ages; each vector's dtype, shape and source and each code as the
  docstrings state them; Python numbers from every cell; the spec's sizes and the sample's
  limit as their comments derive them; the runner's rebuild; what the vectors cannot hold
  and a code no cell takes; the calls only the compiled model refuses, below every cache
  and past it; and the one power past the largest float.
- **The compiled model** (*The compiled model*, above), each test marked `cython`: every
  cell compiled computes what modelx computes on the core of the splice grid, at the
  contract's extremes, where the caps bind, on points counting no pre-CI policy, at an
  infinite total, where a sum's order shows and on keys written as floats; the age arrays
  held from their tables' first ages; every refusal of modelx's made alike, message for
  message, and those of the compiled model alone named; the deepest cold calls on a 1 MiB
  stack and on the main thread; a Reference set late; and the runner's output, modelx's.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #krlib-std
<!-- END generated citation links -->
