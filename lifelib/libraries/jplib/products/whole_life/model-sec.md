# In-Force Implementation Notes

**Status:** Draft, 2026-12-01. `WholeLife_JP_SEC` is [`WholeLife_JP_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of any policy year, and policies to be written in the
ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`.
The product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`:
the same formulas compile under modelx-cython, from `sample_sec.py` and `spec_sec.py` beside
the model (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `WholeLife_JP_S` on another time axis, and it reads `WholeLife_JP_S`'s assumption tables
> in place, every assumption unchanged: the contractual mechanics are sourced, and every
> quantitative assumption is a **[std]** standardization, the cash-value construction
> calibrated to one carrier's published surrender table and the mortality table a
> documented proxy for 生保標準生命表2018（死亡保険用）. Replace them with company data, and
> the policy value with a real 算出方法書, before drawing any conclusion from the numbers.

## Run it

```bash
python products/whole_life/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/whole_life/run_sec.py 14         # point 14: the APL point in force 167 months
python products/whole_life/run_sec.py --block    # every model point, summed row by row
python products/whole_life/run_sec.py 14 --cython # point 14 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about two minutes,
and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and `.gitignore`
covers it.

The first prints the twelve rows `run.py` prints for `WholeLife_JP_S`'s point 1, with the
policy counts behind them. Three lines to the same thing for point 14:

```python
import modelx as mx
model = mx.read_model("products/whole_life/WholeLife_JP_SEC")
model.Projection[13].result_cf()     # point 14, the table's fourteenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `WholeLife_JP_S`'s takes a `point_id`: `Projection[13]` is point 14, and its
`point_id()` says so. `result_cf()` has `WholeLife_JP_S`'s columns — `pols_if`,
`premiums`, `claims_death`, `claims_lapse`, `claim_expenses`, `expenses`, `commissions`,
`dividends` and `net_cf` — with one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`WholeLife_JP_S`'s columns, with `pols_new_biz`, the policies issued in the month, second.
`result_val()` keeps the anniversary key, from the anniversary on or before the valuation
date.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "shushin hoken", the suppressed-value form
"tei kaiyaku henreikin", the 自動振替貸付 "APL", the 契約者貸付 "policy loan", and amounts
are in JPY.

The runner is `Term_JP_SEC`'s, and `--build DIR` runs a build made elsewhere (*The compiled
model*). The tool goes with the library, into lifelib and into a `lifelib.create()` copy,
so `--cython` builds there as here.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the first month of the terminal age, where every life still in force dies.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `duration(t) = duration_mth(t) // 12`, the
  anniversary that keys every contractual value, `policy_year(t) = duration(t) + 1`, the
  lapse table's key, and `age(t) = age_at_entry() + duration(t)`, the mortality table's.
  `end_mth()` is `WholeLife_JP_S`'s frame from issue on that clock, `12 (ω − x) + 1`, the
  policy month cover ends at. `BasicTerm_SE` reaches the same numbers by adding one a
  month, a recursion as long as the frame; the closed form needs no such chain of calls.

The contractual values keep `WholeLife_JP_S`'s **anniversary key** `d`, `d = 0` at issue:
`prosp_val_pp(d)`, `cv_pp(d)`, `reserve_pp(d)` and their companions are closed forms of
`d`, on the point's own basis, and carry no state, so they are what `WholeLife_JP_S`
computes at every anniversary. The balances on the same key carry state: `loan_pp(d)` and
`loan_apl_pp(d, s)` roll forward from the balances the model point carries, from
`duration_init()`, `d0`, the anniversary on or before the valuation date, and read no
anniversary before it. The first anniversary the projection makes is `anniv_first()`: `d0`
on a point valued on an anniversary, whose events there are month 0's, and `d0 + 1`
mid-year, where `d0`'s are history.

Point 11 is the anchor cell in force 175 months. At `t = 0` it is in policy year 15, at
attained age 44, five months before 払込満了; its frame has 774 rows, `t = 0 … 773`, and
`WholeLife_JP_S` projects the same months as its rows 175 to 948. Its 低解約返戻金型 value
steps up at the end of `t = 4`, policy month 179, and the cliff's surge falls at `t = 5`.
Point 23 is the ordinary APL point to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros,
and its frame has 962 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age; the lapse table by policy year; the anniversary months a 年払 premium, a premium default and an APL advance fall in; the continuation tests, the draw and the loan-excess test at each anniversary; 払込満了, the step in the value and the cliff's surge; the 払済保険 conversion; the last month of a dividend year; renewal commission in policy years 2 to the last a premium is due; the elapsed month a surrender is paid the value of; the end of cover | expense inflation, `inflation_factor(t) = 1.01^(t // 12)`; `i_loan`, applied to every balance from the valuation date on |

Expense inflation runs on `t`, stepping on each anniversary of the valuation date, so the
maintenance charge is in valuation-date yen, for every point alike. Acquisition, ¥50,000
per policy issued, and the initial commission, 90% of the annual premium, are charged in
the issue month and not inflated, as in `basiclife/BasicTerm_SE`. The loan rate is an
assumption from the valuation date on: a balance carried in grows at it from then, and the
growth before is history.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints. `Projection` is keyed by each row's
position, `idx`, from 0, so the loop runs over the rows, not over the table's `point_id`s,
which start at 1:

```python
import pandas as pd
n = len(model.Data.model_point_table())
frames = [model.Projection[i].result_cf() for i in range(n)]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`WholeLife_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the paying count already in force at the valuation date, 0
for new business, and `model_point()`, a row of another table; and `result_pols()`, which
gains `pols_new_biz`. `WholeLife_JP_S` charges acquisition and the initial commission on
the count in force at `t = 0`, which on such a point is the count issued, so the two agree
at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `WholeLife_JP_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, the
basis fixed at issue and three columns of opening state; the 自動振替貸付 (*jidō furikae
kashitsuke*, APL) cohorts go in a companion, `apl_cohort_sec.csv`. Each is measured at the
**valuation instant**, the start of month 0, before any month-0 event. An event that falls
at the valuation date itself is month 0's, the projection's first, made at the References
and the tables of the valuation date, as it is on a policy issued then, and is not history
(USLIB-SEC-PLAN.md D6, precised at its M7): on a point valued on an anniversary, that
anniversary's premium, premium default, continuation test and advance, draw, loan-excess
test and conversion are month 0's. Each column is what the policy has had, never re-derived
from a Reference or a table, which is an assumption from the valuation date on, so that an
assumption changed there reaches back over no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0; for any other, its issue month | the paying policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `i_cv`, `acq_dedn_rate`, `i_std` | annual rates; a share of the sum assured | issue | the cash-value basis the 算出方法書 fixes at issue, the point's own, `WholeLife_JP_S`'s References on every generated row (JPLIB-SEC-PLAN.md H3, §9 item 11) |
| `loan_pp_prev_anniv_init` | yen per policy, 0 or more | the anniversary on or before the valuation date, before its draw | the 契約者貸付 of the paying cohort, interest to that anniversary capitalised, the balance `WholeLife_JP_S` nets the year's benefits off |
| `loan_pp_init` | yen per policy, 0 or more | the start of month 0 | the same balance with that anniversary's draw added, mid-year in the draw's year; on an anniversary the two are equal |
| `pua_sum_assured_init` | yen per policy | the conversion | the 払済保険金額, present only where the 払済保険 conversion was made before the valuation month, and blank elsewhere, where any conversion is the projection's |

The companion `apl_cohort_sec.csv` is keyed `(point_id, s)`, `s` the anniversary a premium
default moved the cohort onto the APL at. It holds, for each point in force that can hold a
cohort, one row for each anniversary it reached before the valuation month on which a
premium was due, `s = 0 … min(anniv_first(), prem_end()) − 1`, including a cohort already
exhausted, whose count is 0: `WholeLife_JP_S` keys each cohort by its entry and never
averages, since the APL exhausts at a duration that depends on when its loan started.

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `s` | whole anniversaries, `12 s` below `duration_mth` | — | the cohort's entry anniversary |
| `pols_apl_init` | policies, 0 or more | the start of month 0 | the cohort's count, `WholeLife_JP_S`'s `pols_apl_in(d, s)` |
| `loan_apl_pp_prev_anniv_init` | yen per policy, 0 or more | the anniversary on or before the valuation date, before its advance | the cohort's APL balance, `loan_apl_pp(d0, s)` |
| `loan_apl_pp_init` | yen per policy, 0 or more | the start of month 0 | the same with that anniversary's advance added, mid-year; on an anniversary the two are equal |

The model reads every column of `model_point_table_sec.csv` but four, `policy_id` and the
three that record where the generator took each shipped row from, `row_kind`,
`source_policy_id` and `source_mth`: no cell or check reads them, and an administration
extract need not carry the generator's three. `run_sec.py`'s report reads those three where
the table has `row_kind`, to name the row of `WholeLife_JP_S`'s table each point was taken
from, and leaves that out where the table has none; a table with `row_kind` but without
either of the other two meets `KeyError` there. The report names each point by its
`policy_id`, and meets `KeyError` on a table without the column. The model reads every
column of `apl_cohort_sec.csv`.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the columns a formula or a check reads,
`point_id` among them; a `point_id` twice; a count that is not a number, zero or more; a
`duration_mth` that is not a whole number of months below `2**53` in size, or that issues a
policy more than `future_horizon_mth` months after the valuation date, a horizon that is not
a finite number of months refused first, since at NaN no point would be, and one that is not
a whole number of months, which the compiled model would cut as it is set; a flag, `low_cv`,
`apl_elected` or `dyn_lapse`, that is not 0 or 1, since `WholeLife_JP_S` reads each with
`bool`, and `bool` of a blank is True; a `sex` or a `dividend_type` it does not know; an
issue age, a premium term, a conversion year or a loan year that is not a finite number
below `2**53` in size; a conversion or loan year of 1, the policy year of issue; a sum
assured off the contract's band, ¥2,000,000 to ¥50,000,000 in units of ¥1,000,000, and a
premium of 0 or less; a premium term off the contract's menu, 終身払, 5, 10, 15, 20 years to
an issue age of 75, or to an age from 50 to 80 at least 10 years on, a 5-year term below
¥10,000,000 (`product-spec.md`); a suppression factor outside 0 to 1, or other than 1 on the
ordinary form; a default rate, a loan utilization or a cliff surge outside 0 to 1, and a
mortality factor that is not a finite number, 0 or more; a basis rate that is not a finite
number, 0 or more, since no 算出方法書 of the product's took a negative rate and at one the
value can pass the sum assured, or an acquisition deduction outside 0 to 1; a balance that
is not a finite number, 0 or more; a point not yet in force carrying a balance, a pair apart
on a point valued on an anniversary, a 契約者貸付 before its draw, a year-opening balance in
the draw's year other than 0, or a pair apart after it; a 払済保険金額 missing where the
conversion came before the valuation month, or present elsewhere; and a 契約者貸付 drawn
before a 払済保険 conversion, which the conversion would buy net of, and which would then be
tested again against a value already net of it, `WholeLife_JP_S`'s own defect
(JPLIB-SEC-PLAN.md §6.3).
`Data.apl_cohort()` refuses a cohort without one of its columns, a key that is not a whole
number, a point the table lacks or that does not elect the APL, a cohort twice, an entry
anniversary below 0 or at or after the valuation month, a value that is not a finite
number, 0 or more, and a pair apart on a point valued on an anniversary. Each assumption
table is checked before a value of it is read.

`proj_len()` refuses what depends on the projection's References or on the product's
rules, which `Data` cannot read, naming the point:

- these References, on every point, first, each when it is not a finite number: a bound of
  the contract, `issue_age_min`, `issue_age_max` or `omega_age_max`, at NaN, which no
  comparison refuses, or at an infinity, which bounds nothing or whose message's `int()`
  raises; `i_loan_max`, `i_loan`'s ceiling on a point with the APL or a loan, at +inf,
  which bounds nothing, or at NaN or −inf, which refuses those points in words that blame
  `i_loan`; or a tolerance, `roll_fwd_tol` or `val_tol`, at infinity, which every check
  would pass whatever it compares, or at NaN or −inf, which every check would fail. Each
  is refused on every point, a point that does not read it among them, so that a value one
  point refuses every point refuses. Every check reads `proj_len()` first;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 15 to 80 [S5]. `WholeLife_JP_S` projects an issue age of 81, and below
  the table's first age raises `KeyError`;
- a mortality table whose terminal age for the point's sex passes `omega_age_max`, 113
  (*The compiled model*, below);
- a point whose cover ended at or before the valuation date;
- a Reference off its domain, on the points that read it: `i_loan` not a finite number,
  on every point, since every point reads it (the 契約者貸付's roll reads it at a balance of
  0, which a NaN or an infinity turns to NaN past the first anniversary the projection
  makes, and every benefit net of the balance with it, where `WholeLife_JP_S`'s floors read
  each as 0); `i_loan` outside 0 to `i_loan_max`, the 年8% the 約款 caps it at, on a point
  with the APL or a loan; a loan cap outside 0 to 1 on a loan point; a non-finite
  `lapse_beta` or `lapse_dyn_cap` on a dynamic-surrender point, whose clamp keeps no NaN in
  either order; and a `div_period` that is not a whole number of years above 0, or a
  `div_spread` outside 0 to 1, on a dividend point. `div_period` is a float, so that 2.5 is
  refused rather than read as a five-year period cut short;
- APL cohorts other than one for each entry anniversary the point reached on which a
  premium was due, `0 … min(anniv_first(), prem_end()) − 1`, on a point in force that can
  hold a cohort, and none elsewhere: `prem_end()` is a rule of the product;
- a mid-year history the contract does not give: an APL cohort in force whose balance
  entering month 0 is not, to a cent, the year-opening balance plus the premium advanced at
  that anniversary; an APL cohort in force whose year-opening balance and that advance
  together pass the unsuppressed value at the next anniversary by more than a cent, which
  the continuation test it passed at that anniversary would have refused at any loan rate
  from 0 to 8%, under the clawback or without it; a cohort entered at that anniversary
  whose year-opening balance is not 0; a draw at that anniversary above the elected share
  of the value there, to a cent, since the cap it was made under is history no Reference
  gives; and a paying cohort in force whose 契約者貸付 at that anniversary exceeds the value
  there, which the loan-excess test made there would have ended. The rate the balances
  grew at before, and the continuation tests already made, are history too, and are not
  checked against today's References;
- a 払済保険金額 carried that is not, to a cent, the value the conversion buys on the point's
  own basis, `CV(p − 1) / A(x + p − 1)`.

A Reference every point reads that the frame accepts at a value that is not finite changes
a number only on a point where `check_net_cf` then fails: an expense, the inflation or a
commission rate at NaN or either infinity makes the cash-flow statement's residual NaN
wherever it reaches. Where it reaches no month nothing changes: the renewal commission on
the six points past their premiums, and the inflation on the point whose frame is one
month, before the valuation date's first anniversary. A test holds each such value on every
committed point, naming those points.

## The model points

No row of `model_point_table_sec.csv` or of `apl_cohort_sec.csv` is typed by hand. Every one
is generated from `WholeLife_JP_S` and its table by `tests/jp_sec_support.py`, from the
`WholeLife_JP_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare, so
an edit to a `WholeLife_JP_S` row reaches them or fails the suite. In the source
repository, `python tools/gen_sec_points.py WholeLife_JP_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `WholeLife_JP_S`'s worked example, its forms, premium terms and modules |
| 11 | derived | S point 1 at S month 175 | the anchor cell five months before 払込満了: the step and the cliff's surge in the frame |
| 12 | derived | S point 1 at S month 180 | the anchor cell at 払込満了: the cliff's surge at `t = 0` |
| 13 | derived | S point 5 at S month 30 | the suppressed APL point mid-year, three cohorts carried, the third entered at the anniversary opening the year |
| 14 | derived | S point 5 at S month 167 | the same late in its premium term: fourteen cohorts carried, nine in force |
| 15 | derived | S point 6 at S month 168 | the ordinary APL point on the anniversary its first cohort exhausts, at `t = 0` |
| 16 | derived | S point 7 at S month 474 | the loan point mid-year in its draw's year: ¥3,147,761 drawn at anniversary 39, carried |
| 17 | derived | S point 7 at S month 624 | the loan point on the anniversary its loan outgrows the value: the paying cohort leaves at `t = 0` |
| 18 | derived | S point 4 at S month 108 | the conversion point on its conversion anniversary: the conversion at `t = 0`, at today's basis |
| 19 | derived | S point 4 at S month 115 | after the conversion: the 払済保険金額 of ¥4,700,513.07 carried |
| 20 | derived | S point 9 at S month 59 | the dividend point in the last month of its fifth policy year: a dividend at `t = 0` |
| 21 | derived | S point 8 at S month 178 | the dynamic-surrender point before its cliff |
| 22 | derived | S point 1 at S month 948 | the anchor cell in its terminal month: a one-row frame |
| 23 | future | S point 6, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the paying count `WholeLife_JP_S` carries into that
month, its `pols_if_pay(d)`, and its state what S carries there, so the row continues the S
projection from there: point 11 opens with 0.711815 policies. Its `policy_id` is the S row's
with the month appended, `WL-JP-0001-M175`, and a future row's carries the months to issue,
`WL-JP-0006-F13`. Row `t` of a generated point is month `t + source_mth` of its S point. The
companion holds 31 rows: three cohorts for point 13 and fourteen each for points 14 and 15.

## Counts and timings

`pols_if_init()` is the paying count in force at the valuation date: `policy_count` for a
point already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue
month, the month with `duration_mth(t) = 0`, and 0 in every other. Two strands carry the
count, as in `WholeLife_JP_S`: the paying cohort, `pols_if_pay(t)`, and the APL cohorts,
`pols_apl_in(t, s)`. A cohort carried in opens at `t_entry()` from `pols_apl_init(s)`; one
entering in the frame opens from the month's defaults at its entry month,
`12 s − duration_mth_init()`. `pols_if_at(t, timing)` keeps `WholeLife_JP_S`'s four timings
and adds `basiclife/BasicTerm_SE`'s `BEF_NB`, each an int code named as `WholeLife_JP_S`'s
text (*The compiled model*):

- `BEF_NB`, 0, the count carried in from month `t − 1`, before month `t`'s new business:
  the paying cohort, `pols_if_init()` at `t_entry()`, and every APL cohort that entered at
  an earlier anniversary; carried into `t = proj_len()`, where it is the survivors of the
  terminal month, 0, as `WholeLife_JP_S`'s `pols_if(proj_len())` is;
- `BEF_DECR`, 1, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, 2, after the month's deaths, before its surrenders;
- `BEF_SPIKE`, 3, after its ordinary surrenders, before the cliff's surge;
- `AFT_DECR`, 4, the end of the month.

Any other timing raises, and so does a kind of claim other than `DEATH`, `LAPSE` and their
total, `ALL`. The paying cohort carried into month `t` is month `t − 1`'s, less its
defaults, taken through the month's decrements in one product, in `WholeLife_JP_S`'s order,
so the chain of calls from month `t` back to `t_entry()` is one cell a month, where
`WholeLife_JP_S`'s runs two; each APL cohort's runs one a month back to its entry. The value
construction's age recursions, `epv_death(y)` and `WholeLife_JP_S`'s `annuity_due(y, n)`,
are loops in one cell, the same products in the same order, the annuity keyed by the age
alone. On a model just read, at the longest cover the contract writes, 1,177 months from
issue at 15 to the female terminal age, a cold `net_cf` in the last month runs 8 or 9
cells deeper than one a month back to `t_entry()`, the cumulative exits 13 or 14, and an
APL cohort's chain 3 to 5, the longest, of a cohort entering at issue and in force to the
month before the terminal one, 1,175 cells; `WholeLife_JP_S`'s cold `net_cf` runs 2,359
deep.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB)
    = pols_death(t) + pols_lapse(t) + pols_apl_exit(t) + pols_loan_exit(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left. The checks' tolerances scale with the count on the books,
`max(pols_if(t_entry()), 1)`.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `WholeLife_JP_S`'s own frame
from issue on the policy clock, and outside it, before issue and from the end of cover on,
every flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have.

## Departures from WholeLife_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
balance and search that ran the anniversary key back to issue starts from the opening
state, and each recursion opens at `t_entry()`. Twenty-one cells are new with running in
force, and three more with compiling, `point_id`, `sex_code` and `is_five_year` (*The
compiled model*); one of `WholeLife_JP_S`'s, `apl_entry_years`, is replaced by
`apl_entry_count`. The twin identity compares every cell the two share on the twins of
`WholeLife_JP_S`'s points.

| Cells | `WholeLife_JP_S` | `WholeLife_JP_SEC` | Why |
|---|---|---|---|
| `duration`, `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, new | `12 (ω − x) + 1`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's issue ages, on a terminal age past `omega_age_max`, past cover, on a Reference off its domain, on cohorts not whole and on a history the contract does not give | The frame starts at the valuation date |
| `pols_if_pay`, `pols_if_at`, `pols_if_init`; `pols_new_biz`, new | two cells a month from the issued 1.0 at `t = 0` | one cell a month from `t_entry()`, reading the month before first; `pols_if_init()` the paying count in force; `BEF_NB` carried into `proj_len()` | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `pols_if_at`, `claims` | the timings and kinds as text, `claims(t, kind=None)` totalling with `sum` | int codes, `BEF_NB` 0 to `AFT_DECR` 4, and `DEATH` 0, `LAPSE` 1 and their total `ALL` 2, `0.0 + DEATH + LAPSE` left to right | A string and a default do not compile; two kinds left to right are `sum`'s float on any Python (*The compiled model*); the twin identity compares `WholeLife_JP_S`'s `claims(t)` with `claims(t, ALL)` |
| `pols_apl_carried`, `pols_apl`, `pols_apl_exit`, `claims` | `sum` over the APL cohorts | a loop over the same cohorts in the same order, compensated as `sum` compensates from Python 3.12 | A compiled cell cannot call `sum`, and the loop is `sum`'s float to the last bit |
| `pols_apl_in`, `pols_if_apl`, `pols_apl_exit_at`, `pols_apl_carried`; `pols_apl_init`, new | cohorts entering at policy month `12 s`, compared with `t` | cohorts carried open at `t_entry()` from the companion, the rest at month `12 s − duration_mth_init()`; exhaustion compared on the policy clock | The APL cohorts carried in |
| `apl_entry_years`, replaced by `apl_entry_count` | a `range` of entry anniversaries | its length, an int, 0 where no cohort can be in force | A range is no value a compiled cell returns |
| `apl_active` | elected and a default rate above 0 | or a cohort carried | A point whose defaults have stopped still carries its cohorts |
| `loan_pp`, `loan_apl_pp`; `loan_pp_prev_anniv_init`, `loan_pp_init`, `loan_apl_pp_prev_anniv_init`, `loan_apl_pp_init`, new | rolled forward from issue at today's `i_loan` | from the balances carried, from `d0`, and at `anniv_first()` the balance entering month 0 with a year's interest mid-year | Every balance is history (K14) |
| `loan_fail_year`, `apl_fail_year`, `apl_advances`, `loan_fail_month`, `apl_fail_month` | searched from issue, or from the entry; the month `proj_len()` where none fails | from `anniv_first()`; the month `end_mth()` where none fails | A test made before the valuation month is history, not made again at today's rate (D6) |
| `pua_sum_assured`; `pua_sum_assured_init`, `pua_held`, new | the value at the conversion net of the loan, over `A(x + p − 1)` | the column, where the conversion came before the valuation month | The 払済保険金額 is fixed at the conversion |
| `i_cv`, `acq_dedn_rate`, `i_std` | References | cells reading the point's columns | The basis is fixed at issue, and a block holds several vintages (K17) |
| `epv_death`, `annuity_due`, `epv_death_std`, `annuity_due_std` | recursions to `ω + 1`; the annuity keyed `(y, n)` | loops in one cell, the same products in the same order; the annuity keyed by the age alone, its term formed from it | No chain of calls a hundred levels deep under the first value read (R2); one band of keys is one C array by age (R15) |
| `mort_rate_at_age`, `omega_age`, `lapse_rate_base` | the tables read as they stand | each table checked by `Data` before a value of it is read; a mortality read outside the table refused by name | A blank rate is NaN, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `default_rate`, `premiums`, `dividends`, `lapse_spike_rate`, `lapse_dyn_factor`, `claims` | `t % 12`, `(t + 1) % 12`, `t == 12 m`, `t + 1` | the same tests of `duration_mth(t)` | Each event falls in a policy month |
| `inflation_factor` | `1.01^(policy_year(t) − 1)`, from issue | `1.01^(t // 12)`, from the valuation date, Python's own power called where its own is infinite from a finite base | Unit costs in valuation-date yen; compiled, C's `pow` gives an infinity where Python's raises (uslib's *Record — M22*) |
| `pua_sum_assured` | divides by `A(x + p − 1)` | checks it first, raising `float division by zero` | A compiled division by a C double raises Cython's words, `float division` |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)`; renewal commission in cover | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated |
| `mort_rate_base`, `mort_rate`, `lapse_rate_base`, `lapse_dyn_factor`, `default_rate`, `pols_*`, `premiums`, `dividends`, `expenses`, `commissions`, `claims` | unguarded: no `WholeLife_JP_S` frame has a month outside cover | zero outside cover, before any table or rate is read; `lapse_dyn_factor` 1 | Before issue S raises `KeyError` below the issue age, fires a default and reads negative anniversaries |
| `pols_apl`, `pols_apl_exit` | `sum()` of the cohorts, the int 0 where there are none | the float 0.0 there | A cell returns one type in every month |
| `pols_exit_cum`, `check_decrement_sum_resid` | from `t = 0`, `pols_if(0)` | from `t_entry()`, `pols_if(t_entry())` | No month before the books open is read |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, "BEF_NB")` | The next month's new business is no part of month `t`'s movement |
| `check_loan_roll_fwd_resid`, `check_loan_roll_fwd` | from `d = 0`, at month `12 d` | from `anniv_first()`, at month `12 d − duration_mth_init()` | The roll the projection makes |
| `check_pols_roll_fwd`, `check_decrement_sum`, `check_net_cf` | `roll_fwd_tol` and `val_tol` absolute | the same times `max(pols_if(t_entry()), 1)` | The residuals are rounding on that many policies |
| `result_val` | from `d = 0` | from `d0` | No anniversary before the valuation date is read |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |
| `div_period` | the int 5 | the float 5.0, refused where not a whole number above 0 | A count of years read as a float by the compiled model |
| `pol_val_pp`, `pol_val_base_pp`, `pua_sum_assured`, `claims`, `check_reserve_identity_resid` | each floor at 0 written `max(0.0, x)`, and the reserve identity's cap `min(SC, x)` | `max(x, 0.0)` and `min(x, SC)`, the value first | A NaN reaches the checks, where `max(0.0, NaN)` is 0; the order moves no number. The death benefits' floors bind nowhere the model accepts: at a basis rate of 0 or more the value never passes the sum assured, and every balance is held within the value, by the loan-excess and continuation tests and, carried in, by the history rules; the tests hold them with the sum assured in force put to 0 |

`WholeLife_JP_S`'s own defects are kept rather than fixed, so that the twin identity and the
splice hold without exemptions (JPLIB-SEC-PLAN.md §6.3): a draw or an advance goes
un-netted from the benefits of the year it opens; a default on the first premium leaves
with nothing after acquisition was charged on it; and an APL point that converts moves
every cohort onto the paid-up sum. A loan drawn before a conversion, which `WholeLife_JP_S`
nets twice, and a blank flag, which it reads as True, are refused here by `Data`,
`WholeLife_JP_S` left as it is.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (JPLIB-SEC-PLAN.md J2, M4).
Compiling changed how each cell reads its inputs and spells its codes, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-12 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points and on the full splice grid, 14,675,179 of
them, every code of each cell among them, was this one's, bit for bit, when the change was
made, but the 払済保険金額 carried on a point with none, NaN then and 0.0 now beside a flag
(below). Cell by cell, at every argument a full modelx sweep evaluates and at every code,
the compiled model computes what modelx computes, bit for bit, on the committed points, on
the points of the splice grid, which take the branches they do not, at the contract's
longest cover, where the cap on mortality binds, on the history tests' rows under the
References they set, on keys written as floats and on assumption tables longer than the
contract. The compile tests hold it so on x86-64, and to 1e-12 relative elsewhere, where no
run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py whole_life                        # in place, beside the model
python build_sec_cy.py whole_life --out /tmp/whole_life  # elsewhere, with the CSVs
```

The tool exports the model to `WholeLife_JP_SEC_nomx/`, the Python package modelx's
`export` writes, which runs without modelx. It copies the CSVs beside the export when it
builds anywhere but here, because the package reads the CSVs of the directory that holds it.
It then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `WholeLife_JP_SEC_nomx_cy/`, whose spaces are C
extension types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/whole_life")           # the directory holding the build
from WholeLife_JP_SEC_nomx_cy import mx_model as model
model.Projection[13].result_cf()                    # point 14, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about two minutes with gcc, 115 s here, and needs modelx-cython,
which needs a C compiler, so the models do not require it: `pip install modelx-cython`, or
`pip install -r requirements-cython.txt` in the source repository, which pins the release
the compile tests run. `run_sec.py --cython` builds in place when it finds no build, or
one older than the model, the sample, the spec or the tool, and `--build DIR` runs a build
made with `--out DIR`. Nothing a build writes is committed. All of it derives from
committed files, and an extension module is built for one operating system, processor and
Python (`_mx_classes.cpython-313-x86_64-linux-gnu.so` here); in place, `.gitignore` covers
all of it. The tool is the library's own, so lifelib and a `lifelib.create()` copy build
as the source repository does.

### What compiling changed, and why

A compiled cell is fast when its body is C, and types alone do not make it so: a cell
whose body still looks a value up in a DataFrame or compares text runs Python under its C
declaration. So each input now reaches a cell as a number, as uslib's `Term_US_SEC` was
taught first (USLIB-SEC-PLAN.md R1 to R17), uklib's `Term_UK_SEC` after it, and jplib's
`Term_JP_SEC` and `IncomeTerm_JP_SEC` before this model:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[13]` is point 14, and `point_id()` returns the
  label, which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `prem_term()` is `int(data.prem_term()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The columns of opening state are vectors
  too: the 契約者貸付 at its two instants, the basis fixed at issue and the 払済保険金額
  carried, whose blank, where no conversion came before, is held as 0.0 beside a flag,
  `has_pua_sum_assured_init`, since a C double read as NaN is no number to branch on; and
  so are the APL cohorts carried in, each of their three columns by point and entry
  anniversary.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the sex into the row of the mortality
  table it selects, `sex_code`, M 0 and F 1; the participation basis into a flag,
  `is_five_year`, 1 for the 5年ごと利差配当; and each module flag into an int. Each decodes
  as `WholeLife_JP_S` reads the column, which a test holds on every value a column can
  hold, and what it cannot hold it refuses (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from the table's first age, `mort_age_first`, so that the index is
  the age less the first, to the larger terminal age, 99 wide as shipped, beside each
  sex's terminal age, `mort_age_last`: sized by the table's own ages, which `Data` holds
  to one row an age, it pads nothing below the first, so that a table moved whole to far
  ages is no wider (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*); the lapse rates
  `lapse_table_array`, by policy year, padded at year 0; and the APL cohorts carried in
  `pols_apl_init`, `loan_apl_pp_prev_anniv_init` and `loan_apl_pp_init`, by point and
  entry anniversary, as wide as the most cohorts a point holds, 14 as shipped, beside each
  point's count of cohorts and its last. The padding holds NaN, and nothing reads it. The
  one cell that reads each table checks its key against the table's extent first:
  `mort_rate_at_age` from the table's first age to the sex's terminal age, and each
  cohort's three accessors from 0 to the point's last cohort. `lapse_rate_base` holds the
  policy year at the table's last above, as `WholeLife_JP_S` does, and reads in cover
  alone, where the year is 1 or more.
- **Codes.** A timing or a kind, which `WholeLife_JP_S` spells as text, is an int
  Reference named as the text: `BEF_NB = 0`, `BEF_DECR = 1`, `BEF_LAPSE = 2`,
  `BEF_SPIKE = 3` and `AFT_DECR = 4`, in the order of their instants within the month, and
  `DEATH = 0` and `LAPSE = 1`. A call reads as before, less the quotes:
  `pols_if_at(t, BEF_DECR)`. A string argument would give the cell a dictionary for a
  cache, where a code indexes a C array, so codes are numbered from 0 without a gap.
- **The claims total, a code of its own.** `WholeLife_JP_S` totals the two kinds as
  `claims(t)`, its `kind` defaulted to `None`, with Python's `sum`. A default compiles as a
  keyword parameter the typing guard refuses, and `None` is no C integer, so the total is
  `claims(t, ALL)`, `ALL = 2`, and `net_cf` reads it: `0.0 + claims(t, DEATH) + claims(t,
  LAPSE)`, left to right, which is `sum`'s float on any Python, since a compensated sum of
  two terms is their rounded sum. A test holds it to `WholeLife_JP_S`'s total by its bits,
  on months where none, one and two kinds are paid.
- **The cohort sums, written out.** `WholeLife_JP_S` sums its APL cohorts with Python's
  `sum` in four places, the cohorts carried into a month, those exposed to its decrements
  and those that exhaust at its start, and inside `claims` the cohorts' deaths, surrenders
  and settlements, over up to 44 cohorts in force at once, which a compiled cell would run
  as Python objects. Each is now a loop over the same cohorts in the same order,
  compensated as `sum` compensates floats from Python 3.12, Neumaier's improvement of
  Kahan's summation, so that it returns `WholeLife_JP_S`'s number to the last bit, which a
  test holds by `float.hex` on the twins of the two APL points; left to right the sums part
  from `sum`'s on 595 of 1,898 APL months. On Python 3.11, whose `sum` adds left to right,
  `WholeLife_JP_S`'s sums part from these in their last bits, and with them the three
  residuals that rebuild the decrements, the count and the cash flow statement out of those
  sums, each a rounding about zero, by at most 1.1e-16, 1.1e-16 and 9.1e-13: the twin
  identity compares those three there at an absolute floor of 1e-9, no other cell moves at
  1e-9, and the bit test skips there, naming Python 3.11.
- **The annuity-due, keyed by the age.** `WholeLife_JP_S`'s `annuity_due(y, n)` and
  `annuity_due_std(y, n)` take the age and the payments left, and every call lies on one
  band of keys, `y + n` the age premiums end at. Here each takes the age alone and forms
  `n` from it (USLIB-SEC-PLAN.md R15), so that its cache is one C array by age, and the
  loop is `WholeLife_JP_S`'s recursion's products in its order.
- **No Python call kept.** No formula outside the reporting cells calls a Python builtin
  outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and `range`, which
  Cython turns into C on C numbers, and the checks' `all` over a `range`, which it turns
  into a loop. Every `int` is of a C integer, an element of an int64 vector or an int
  Reference.
- **A power past the largest float.** Python's float power raises `OverflowError` past the
  largest float, where C's `pow` gives an infinity. Expense inflation calls Python's own
  power where its own is infinite from a finite base, so that the compiled model raises
  the platform's message as modelx does (uslib's *Record — M22* form), rather than carry
  an infinity on; it takes an input far outside the product, 1e20 a year, which a test
  reaches. Every other power is a decrement's monthly rate, whose base lies from 0 to 1.
- **A zero divisor, checked.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. So
  the annuity the 払済保険金額 divides the value by, `A(x + p − 1)`, is checked first, and
  raises Python's words in both engines, as `WholeLife_JP_S` raises them; it is 0 only
  where its products underflow, on a mortality table with a rate of 0 for sixty years and
  a cash-value basis rate of 1e200, both of which `Data` accepts. Every other division is by
  a constant, by an annuity of at least 1, by the premium term, by 1 plus a basis rate of 0
  or more, or by the premiums paid, which the dynamic surrender checks above 0 first.
- **A terminal age past the contract's, refused.** Cover runs to the mortality table's
  terminal age for the point's sex, so the table bounds the frame, and the caches are sized
  from the contract (below). So `proj_len()` refuses a point whose sex's terminal age is
  past `omega_age_max`, 113, the shipped table's female terminal age, naming the point, in
  both engines.
- **Reporting cells stay Python.** `model_point()`, the label accessors `sex()` and
  `dividend_type()`, and the three reports return a table row, text and DataFrames, for a
  reader, for `run_sec.py` and for the comparison with `WholeLife_JP_S`. No other cell
  calls them, so they cost the projection nothing. Each label validates its column, as
  `WholeLife_JP_S`'s does, so each returns text or raises, and compiles to `str`. The six
  checks compile to C, each a `bint`.

The `Data` docstring lists its 37 vectors, arrays, extents and counts, each with the column
or file it comes from. The five readers stay Python, returning DataFrames and a path, and
no `Projection` cell but `model_point()` reads them. Every other cell of `Projection`, 136
of its 142, returns a C `bint`, `long long` or `double`, and caches a single value, or a C
array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,299 by `t`, of `double`, `long long` or `bint` | the 41 cells of `t` alone: every count, rate, factor, premium and cash flow; the cohorts' sums and their count; the policy clock, its years and the attained age; the checks' residuals; and the flags `is_active` and `is_paid_up` |
| a C array of 1,299 by 5 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 1,298 by 99 | the APL cohorts by month and entry anniversary: `pols_apl_in(t, s)`, `pols_if_apl(t, s)` and `pols_apl_exit_at(t, s)` |
| a C array of 1,178 by elapsed policy month | the six values read at the end of a month: `cv_at_m(u)`, `pol_val_at_m(u)`, `cv_mult_at_m(u)`, `cv_susp_at_m(u)`, `apl_test_val_m(u)` and `cum_prem_pp_m(u)` |
| a C array of 100 by anniversary | the 20 cells of `d`: the values, the reserve, the surrender charge, the loans, the APL's test value and advance, and the residuals of a policy year |
| a C array of 99 by 99 | a cohort's loan and its test by anniversary: `loan_apl_pp(d, s)` and `apl_fires(d, s)` |
| a C array of 99 by entry anniversary | the six cells of `s`: the cohorts carried in, each cohort's exhaustion and its advances |
| a C array of 115 by attained age | `mort_rate_at_age(y)`, `epv_death(y)`, `annuity_due(y)` and their `_std` forms |
| one `bint`, `long long` or `double` | the 51 other cells without a parameter: the point's numbers, flags and opening state, the ends of its frame, its terminal age, the net level premiums, the 払済保険金額 and the six checks |
| a Python object, or `str` | the six reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell
the run never calls compiles as a Python object. So `sample_sec.py` runs the three reports
and the six checks on every committed point, and then the cells no report reaches:
`model_point()` and the two label accessors, which only a reader asks for; `point_id()`,
which only a refusal names; the count at `AFT_DECR`, which no formula reads, in every month
of the frame and the month after it; `cum_prem_pp(d)`, the premiums paid by an
anniversary, which no formula reads, the dynamic surrender reading them by the elapsed
month instead, at every anniversary of the frame; and `apl_advances(s)`, which no report
reads, at every cohort the frame can hold. It runs the committed points alone: the export
reads the CSVs of the directory the build is made in, which in place is the product
directory. The committed points leave branches untaken: the cap on mortality, the APL with
a conversion or with a loan, a paying count of 0 beside cohorts, 終身払 with the APL at the
longest cover, a power past the largest float and a zero divisor. That still types every
cell, because every branch of a cell returns the one type its others return, a count a
float in every branch, `0.0` or `False` outside cover, and on points that take those
branches the compiled model computes modelx's numbers (above). The sample also raises the
recursion limit, which modelx raises and its export does not (*What a compiled run needs*,
below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and
in the month after it, `t = proj_len()`, which the roll-forward reads and the compile
tests' full sweep evaluates every monthly cell at; plus one because the index starts at
0, and no more, but where a 2-D cache takes an outer size of its own, which a test holds to
the spec's own derivation. The longest cover is a female issued at `issue_age_min`, 15, to
the first month of her terminal year, `omega_age_max`, 113: 1,177 months from issue,
`W = omega_age_max − issue_age_min` = 98 policy years and the terminal one, 99 in all.

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,299 | 1,298. The longest cover issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, ends at 1,297 months, `t = 0 … 1,296`; the month after it, 1,297, has a roll-forward residual that reads the count carried into 1,298: `12 W + 1 + future_horizon_mth + 2` |
| `t`, `timing`; `t`, `kind` | 1,299 by 5 | `t` as above, by the five timings, and by the two kinds and their total, widened to the timings' 5: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them through one temporary, which gcc and clang refuse to share between two widths (USLIB-SEC-PLAN.md §7.2; UKLIB-SEC-PLAN.md §6.3, *Record — M8*). So the kinds 3 and 4, inside the width, are codes `claims` refuses, in either engine |
| `t`, `s` | 1,298 by 99 | every month a cohort is read at, to `t = proj_len()`, where the count carried in sums them, 1,297 at the longest frame, by every entry anniversary. At `t`'s own outer size the cohorts would share the codes' width, and a width of 99 would make `pols_if_at`'s and `claims`' caches about a megabyte a point apiece, so they take an outer size no other cache has, and a test reads the generated C to see each 2-D cache unpickled through a temporary of its own shape, which MSVC, on the Windows legs, would otherwise only warn of |
| `u` | 1,178 | 1,177: an elapsed policy month, read at the end of a month of cover, `duration_mth(t) + 1`, at the longest cover from issue: `12 W + 2`, which does not grow with the horizon |
| `d` | 100 | 99: `proj_years()` at the longest cover, where `result_val()` ends and the value at the end of the last year of cover is read: `W + 2` |
| `s` | 99 | 98: the last anniversary a premium falls due at on a 終身払 point at the longest cover, `prem_end() − 1`: `W + 1` |
| `d`, `s` | 99 by 99 | the last anniversary a cohort's test is made at, `proj_years() − 1`, 98, by `s` as above: `W + 1` by `W + 1`, an outer size of its own |
| `y` | 115 | 114: from the issue age to `ω + 1`, where the value construction reads `A(ω + 1)` as 0, and the table at most to `omega_age_max`: `omega_age_max + 2` |

`proj_len()` refuses an issue age outside `issue_age_min` to `issue_age_max` and a
mortality table whose terminal age for the point's sex passes `omega_age_max`, in modelx as
compiled, and `Data` a point issued more than `future_horizon_mth` months ahead, so no
report on a point the model projects runs past these caches. Those three References and the
horizon are the contract the sizes are derived from; the assumption tables bound none but
through the terminal age, since each cell reads them through `Data`'s arrays, sized from
each file, which a compile test holds on tables running from age 0 and to policy year 120.
Lower `issue_age_min`, raise `omega_age_max` or lengthen the horizon, and a report runs
past the caches in the compiled model alone: an argument past its size raises
`IndexError`, naming nothing, where modelx projects. Each needs the sizes derived again,
as `spec_sec.py` derives them, and a rebuild; a longer horizon, `t` raised to `12 W + 1` +
the horizon + 2 and the cohorts' months with it.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as the anniversary `a` in `loan_apl_pp`, stays a Python object, though
the cell is typed; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of every
decrement here, is a complex power, which gcc computes with `cpow` rather than `pow`, and
its last bits can differ from Python's; and gcc fuses a multiply and an add where the
target has the instruction, one rounding where Python rounds twice. The tool's docstring
has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the measurements
that put each there. With all four, every compiled value here agrees with modelx bit for
bit. The compile tests hold each directive in the module's first line, and a static test
holds the tool's line to the two and no other: `cdivision=True` would make `//` on C
integers truncate where Python floors, which only a full sweep would meet, through a
future point's `policy_year(t)` and `age(t)` before issue, and `boundscheck=False` or
`wraparound=False` would change what an `idx` outside the table reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of
5,730,912 bytes, the type's basic size, which holds every cell's cache, the
cohorts' three caches of 1,298 by 99 most of it, 3.1 MB of doubles and 1.54 MB of their
flags, C ints, and deleting it,
`del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference
cycles, and only Python's cyclic collector frees it. That is why `run_sec.py --block`
collects after each release, in its frame pass and in its projections (*Run it*, above),
and a test runs the compiled runner on the committed points and finds no ItemSpace but the
base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no limit
raised: the deepest call the contract allows runs under a limit of 126. What it needs is
stack. At the contract's longest cover, a female point issued at 15 and covered to the first
month of her terminal year, now or 120 months on, with the APL on, a cold `net_cf` runs the
chains back to `t_entry()`, 1,184 cells deep in modelx on a 終身払 point, one cell a month
and 8 more, which a test holds, and an APL cohort runs its own back to its entry month: the
longest on a 終身払 point whose first cohort, entering at issue, is in force to the month
before the terminal one, 1,175 cells, a premium of ¥1,000 on the ordinary form, every value
accepted. Compiled with gcc, that cohort's head needs 280 KiB, on a thread of 280 and not of
272, `net_cf` there 272 and the count before new business 264; every other head, there, on
the 終身払 points and paying to 80, 歳満了, 240 KiB or less, the latter's cohorts 144 and 160,
their chains starting later; and every head in one child 272. That leaves 1 MiB 3.66 times
what the deepest chain needs, where JPLIB-SEC-PLAN.md K15 asks for twice, so no chain is
blocked by policy year; at uklib's CI factors of 1.6 to 3.2 it would need 450 to 900 KiB
there, which a dispatched `cython_jp` run is to show. A test runs every chain head at the
longest cover of both premium shapes, and on that point, in a thread of 1 MiB, the stack
Windows gives a program's main thread unless the program is linked for more, and again on
the main thread, which is where `run_sec.py --cython` runs. MSVC's frames may be larger than
gcc's, and the `cython_jp` CI job, which runs the test on Windows too, is the check on them.
The export recurses in Python instead: the same calls need a recursion limit of 2,384 there,
paying to 80, and the reports and checks, which run in ascending `t`, need 128, so
`sample_sec.py` sets 10,000.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table or of the companion, each assumption table a reader cannot
read, each point the frame refuses, each Reference refused off its domain, a key read
beyond a table, either side, and what the vectors cannot hold, in a cell typed `long long`
or `double` as in a Python one.

A message prints each Reference as the compiled model holds it: a rate and `div_period` as
a float, and an age bound as an int. So a rate written as an int, or a bound written as a
float, 31.0, gives one message in both engines, which a test holds for each Reference a
refusal prints. Each bound, `issue_age_min`, `issue_age_max`, `omega_age_max` and `Data`'s
`future_horizon_mth`, is an int, a C `long long` compiled, and a float set on one is
truncated as it is set: `issue_age_min` 15.5 runs compiled as 15, which admits an issue age
of 15 that modelx refuses, and the horizon 12.5 as 12 and −0.5 as 0, which `Data` refuses
as not a whole number of months. That changes which points are refused, and never a number
of a point both engines accept, since no formula but the refusals reads a bound. So set
each bound as a whole number. A bound that is not finite cannot be set compiled at all: NaN
raises `ValueError` and an infinity `OverflowError` as it is set, where modelx refuses it by
name on every point (a test holds both). A tolerance or `i_loan_max` not finite, each a
double, is refused alike in both.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; an issue
  age, a premium term, a conversion or loan year or a duration `2**53` or more in size,
  which an int64 vector cannot hold whole and numpy would cast without a word; and, as
  since the in-force step, a code that names no sex or participation basis, and a module
  flag other than 0 or 1. A key written as a float, an age `35.0`, is read by its value, as
  `WholeLife_JP_S`'s lookups match it, and an assumption table's key `2**53` or more in size
  is refused, naming the file, the column and its lines.
- A key beyond a table, by the one cell that reads it, where `WholeLife_JP_S`'s lookup
  raised `KeyError`: `point_id 1: mort_table.csv has no rate at attained age 30`, from
  `mort_rate_at_age`, on a table that starts at 31, and the same at an age past the sex's
  terminal age, 110 for a male, inside the array's width; and an APL cohort a point does
  not hold, past its last, from each of the cohort's three accessors, and below 0 in
  modelx.
- A mortality table whose terminal age for the point's sex passes `omega_age_max`, by the
  frame (above).
- A power past the largest float, with the platform's `OverflowError`, and a divisor of 0,
  in Python's words, by the cell that meets it (above).
- A timing or a kind no cell takes, by the cell, as `WholeLife_JP_S`'s are:
  `invalid timing`, `invalid kind`.

An argument outside a cache raises `IndexError` in the compiled model alone: `net_cf(1299)`
or `net_cf(-1)`, which modelx answers with 0, the month being outside the frame;
`pols_if_at(t, 5)` and `claims(t, 5)`, which modelx refuses as a timing and a kind it does
not take; `pols_apl_in(1298, s)`, which modelx answers with 0; the cohort's three accessors
at −1, which modelx refuses as a cohort the point does not hold; and `cv_at_m(1178)`,
`cv_pp(100)`, `apl_fail_year(99)`, `apl_fires(99, s)` and `epv_death(115)`, which modelx
computes. An `idx` past the last row is refused in both, with an `IndexError` at the first
read of a vector, and `Projection[-1]` reads every vector at its last element in both, so it
is the table's last point, under that point's own `point_id()`; the compiled refusal test
holds both against modelx.

An annual mortality above 1 is not refused but capped, in both: `mort_rate` caps the
product at 1, as `WholeLife_JP_S` does, and a compile test holds the two engines equal on
points where the cap binds, new business and in force, one of them opened with a policy
where `WholeLife_JP_S` counts none. A NaN would stay NaN through the cap, in both, which
the compiled model computes as a comparison that keeps the value unless the bound is
smaller.

### Speed

`python tools/bench_sec_cy.py jplib/whole_life` builds the model into a temporary directory
and times one block run on three engines: modelx, the export and the compiled model. Each
engine runs the committed table repeated, in a process of its own, as `run_sec.py --block`
runs a block, each point projected and then released, and the APL cohorts repeated with it,
each copy's rows under its own points. `net_cf` is `net_cf(t)` summed over the frame, the
projection alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is
the report `run_sec.py` prints, which builds a DataFrame for each point. Each run of the
tool takes the fastest of three runs of each engine and loop. The tool was run on one build
of the model, `--build`, until three of its runs had every engine's run start below a
1-minute load of 2, as the tool reports it; each time below is the median of those three,
with the range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,003 | 1.43 ms (1.43–1.48) | 2.25 ms (2.23–2.26) | 87 MB |
| export | 621 | 20.2 ms (19.4–20.4) | 19.8 ms (19.5–19.8) | 87 MB |
| modelx | 138 | 662 ms (657–679) | 696 ms (682–700) | 224–226 MB |

On `net_cf` the compiled model runs 13.8 times its export (13.6 to 14.1 over the three),
and on `result_cf`, where building the DataFrame takes about a third of its time, 8.8 times
(8.8 to 8.8); it runs 458 times modelx on `net_cf` (447 to 476) and 312 on `result_cf` (301
to 312). Compiled, a point costs 8.4 times one of `IncomeTerm_JP_SEC`'s on `net_cf` and 3.1
times on `result_cf`: the committed frames average 735 months, IncomeTerm's 196, the APL
points sum up to 14 cohorts a month, and each point's ItemSpace, 5.7 MB, is allocated and
cleared, then freed, in turn. The
release keeps a block flat: the compiled model's peak grew by less than 0.1 MB over its
6,003 points in every run, where modelx's grew by 136 to 139 MB over its 138. Reading the
four files and building every `Data` vector and array for those points took 0.05 to 0.07 s,
and asking every point for its frame, the runner's first pass, 1.6 to 1.9 s, each point's
`proj_len()` checking its history. Every engine, loop and run summed `net_cf` over a copy of
the table to the same −36,637,709.205, to 1e-9 relative.

Measured on 2026-12-01 on a shared machine: 4 CPUs (an Intel Xeon at 2.10 GHz), the
engines' runs starting at a 1-minute load between 1.00 and 1.51, other work running
beside them; Linux, Python 3.13.18 and gcc 13.3.0, with modelx 0.33.0, modelx-cython 0.1.0,
Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, on one build of the model, `--build`.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`WholeLife_JP_S`'s ten points, every cell `WholeLife_JP_S` caches agrees with this model's
at the same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so
every golden of `tests/test_whole_life_jp.py` holds here with no number copied. It also
holds the family's other rules: every frame opens at `t = 0`, `pols_if` is the
`BEF_DECR` count, new business enters once, and nothing happens before issue.

`tests/test_whole_life_jp_sec.py` holds the rest:

- **The splice**: each S point and six variants, restated in force at months that straddle
  the product's events — the first anniversary and cohort, an exhaustion, the dividend, the
  conversion, the cliffs, the dynamic surrender, the draw and the loan excess, and each
  point's last months — continues its S projection from there, in every cell, the
  anniversary-keyed state from the anniversary on or before the valuation date, with
  expense inflation at 0. The variants add a 終身払 APL point issued female at 15, with up to
  44 cohorts in force, the APL with a conversion and with a loan that outgrows its value, a
  female APL point, mortality past its cap, and dynamic surrender with the APL.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover of each premium shape and on the
  row whose first APL cohort lives to the end, and no cell a chain recurses through formats
  a refusal.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count and every
  cohort's scaled by 2.5 scaling every flow and moving no per-policy value, and the checks
  closing on ten billion policies.
- **Validation**: each malformed table, companion or assumption table refused by name, each
  bound of the contract refusing the value just past it, cohorts not whole, a history the
  contract does not give, each Reference off its domain, a bound, `i_loan_max` or a
  tolerance not finite refused on every point, each value of a Reference every point reads
  that no point refuses failing `check_net_cf` or changing no number on every committed
  point, and every state `WholeLife_JP_S` reaches accepted in force, at the shipped rate,
  the splice's and the 約款's 8% ceiling.
- **Regeneration**: the committed table and companion are what the generator makes of
  `WholeLife_JP_S` today.
- **History**: the 契約者貸付 and each APL balance read and not recompounded, at another loan
  rate; a continuation test made before the valuation month left made, and one at it made
  at today's 8%; the cohort counts and the 払済保険金額 read; the basis the point's own.
- The cap on mortality binding in both models, a NaN that reaches a cap staying NaN, a NaN
  residual failing its check, the clawback switched off; the values outside cover; the
  block; an in-force extract without the generator's columns; the runner; the docstrings;
  and what the default run's core of the splice grid reaches.
- **The C step's representation**, in modelx, in seconds: `claims(t, ALL)` is
  `WholeLife_JP_S`'s total by its bits on every twin without the APL, in every month, where
  none, one and two kinds are paid, and the APL cohorts' sums and the claims built of them
  are `WholeLife_JP_S`'s sums by their bits on the twins of the two APL points, the bit
  test skipped on Python 3.11, whose `sum` adds left to right, and each of the six sums
  parts from a plain sum somewhere, on two companions that show what no committed row can:
  eight cohorts exhausting in one month with a settlement, and counts of 1, 2⁻⁵³, 2⁻¹⁰⁶
  and 2⁻¹⁰⁶ on which the cohorts' order shows; every value each text column
  can hold decodes as `WholeLife_JP_S` reads it, each fraction of an issue age or a year
  above .5, so that a decode that rounded would part; each padded array holds NaN where no
  file does and nothing else, and its one reader refuses a key outside it at both ends, the
  cohorts' three columns among them; the mortality array is held from the table's first
  age, so that on a table moved whole by `2**40` it is the shipped array and the first
  point is refused by name; each `Data` vector is the int64 or float64, of the shape and
  from the column or file, the `Data` docstring's table states, each code the value the
  `Projection` docstring's *Codes* states, and each parameterless cell returns a Python
  number; `spec_sec.py`'s sizes and `sample_sec.py`'s recursion limit are what their
  comments derive; the runner rebuilds in place exactly when a source is newer than its
  build; a label the vectors cannot hold and a code no cell takes are refused; a terminal
  age past `omega_age_max` is refused; and the zero divisor and the power past the largest
  float raise what `WholeLife_JP_S` raises, the power from an infinite base returning its
  infinity, as `WholeLife_JP_S`'s does.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, at the contract's longest
  cover, where the cap on mortality binds, on the history tests' rows under their own
  References, on keys written as floats and on assumption tables longer than the contract,
  bit for bit on x86-64; `Data`'s mortality array, on a table moved whole by `2**40`, is
  modelx's, the shipped array; each 2-D cache is unpickled through a temporary of its own
  shape; every check fails a residual that is not a number as in modelx, a NaN and an
  infinite expense inflation among the inputs that make one; it refuses what modelx
  refuses, message for message, every refusal of the in-force suite among them, and raises
  `IndexError` past its caches and past the table's last row, and raises as a bound not
  finite is set; the deepest cold call of every chain at the longest cover, the first
  cohort's living to the end among them, runs on a stack of 1 MiB and on the main thread; a
  Reference set late clears no cache; and `run_sec.py --cython` prints what modelx prints.
  A test with no compiler holds every C4 comparison's `also` to the codes each cell takes
  in modelx, row by row.

The default run covers a core of the splice grid; `JPLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #jplib-std
<!-- END generated citation links -->
