# In-Force Implementation Notes

**Status:** Draft, 2026-12-22. `LTC_KR_SEC` is [`LTC_KR_S`](model.md) taught to project from
a valuation date. Besides policies issued at that date, it takes policies already in force
there, in any month from issue to the 만기 (*man-gi*, the end of cover), and policies to be
written in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what running
in force changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E`
for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`: the same formulas compile under modelx-cython, from
`sample_sec.py` and `spec_sec.py` beside the model (KRLIB-SEC-PLAN.md KR2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `LTC_KR_S` on another time axis, and it reads `LTC_KR_S`'s assumption tables in place,
> every assumption unchanged: the morbidity basis is built in public from the
> 노인장기요양보험 통계연보 [R4], the mortality table is a documented construction, and the
> care-state mortality, the lapse and the expenses are **[std]** standardizations. Replace
> them with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/long_term_care/run_sec.py            # point 1: the anchor, issued at t = 0
python products/long_term_care/run_sec.py 14         # point 14: the anchor in force 240 months
python products/long_term_care/run_sec.py --block    # every model point, summed row by row
python products/long_term_care/run_sec.py 14 --cython # point 14 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about four minutes,
and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and `.gitignore`
covers it.

The first prints the twelve rows of `result_cf()` for `LTC_KR_S`'s point 1, with the policy
counts behind them. Three lines to the same thing for point 14:

```python
import modelx as mx
model = mx.read_model("products/long_term_care/LTC_KR_SEC")
model.Projection[13].result_cf()     # point 14, the table's fourteenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `LTC_KR_S`'s takes a `point_id`: `Projection[13]` is point 14, the anchor at the
end of its 20년납, and its `point_id()` says so.
`result_cf()` has `LTC_KR_S`'s columns, one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`LTC_KR_S`'s columns, with `pols_new_biz`, the policies issued in the month, second.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "ganbyeong boheom", its
monthly benefit the "ganbyeong yeongeum", the end of cover the "man-gi", the age basis "man
nai", the grades the tables' codes, g1 to g6, and amounts are in KRW.

The runner is Term's, and `--build DIR` runs a build made elsewhere (*The compiled
model*). The tool goes with the library, into lifelib and into a `lifelib.create()` copy,
so `--cython` builds there as here.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the 만기 instant, the frame's last row.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`; `age(t) = issue_age() + duration_mth(t) // 12`, the attained 만나이 (*man nai*, age
  last birthday); the 보장개시일 (*bojang gaesiil*, the start of cover, 90 or 180 days),
  inside which a certification voids the policy and refunds its premiums; the 감액기간
  (*gamaek gigan*, the reduced first years); the lapse curve and the 납입기간 (*napip gigan*,
  the payment period); the 계약자적립액 (*gyeyakja jeoklipaek*, the account) and the
  해약공제 (*haeyak gongje*, surrender charge) run-off; the rider's wait,
  `dementia_wait_mths`; and renewal commission. `end_mth()` is `LTC_KR_S`'s frame from issue
  on that clock, `12 (term_age − issue_age) + 1` months, its last row the 만기 instant.

Point 14 is the anchor cell in force 240 months. At `t = 0` it is in policy year 21, at
attained 만나이 60, and its frame has 361 rows, `t = 0 … 360`; `LTC_KR_S` projects the same
months as its rows 240 to 600. Its 20년납 has just ended, so it pays no premium from `t = 0`.
Point 28 is the 180-day point to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros,
and its frame has 554 rows.

A third clock is each 간병연금 cohort's own: the months since its 진단확정일 (*jindan
hwakjeongil*, the certification date), on which its instalments run, each of the first
`annuity_guar_mths` paid on every life certified and each after them on the lives alive in
care at the cohort's last anniversary of its certification, its survival test, up to
`annuity_max_mths` instalments. No valuation date moves it; the cohort's survival,
`care_surv(t, k)`, is `LTC_KR_S`'s partial product of its care-state survival over the `k`
months to `t` from its certification month, `LTC_KR_S`'s `care_surv(t − k, t)`, `t` on the
valuation clock and `k` the months survived (*The compiled model*).

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality and morbidity tables at the attained 만나이; the 보장개시일 and its voids; the 감액기간; the lapse curve and the premium's end; the 미지급형 cliff at the 납입기간's end; the account and the 해약공제's run-off; the rider's wait; renewal commission from policy month 12; the 만기 instant | the expense inflation, `inflation_factor(t) = (1 + inflation_rate)^(t // 12)` |

Expense inflation alone runs on the valuation clock (KRLIB-SEC-PLAN.md D7): its text is
`LTC_KR_S`'s, now stepping on each anniversary of the valuation date, so the maintenance
charge is in valuation-date won for every point of a block alike. Acquisition and the
initial commission are charged per policy issued, in the issue month, and not inflated, as
in `BasicTerm_SE`: a point in force at the valuation date pays neither.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
labels = model.Data.model_point_table().index
frames = [model.Projection[i].result_cf() for i in range(len(labels))]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what `LTC_KR_S`
computes: every cell the two models share agrees, bit for bit, at every argument `LTC_KR_S`
evaluates in its sweep, read as this model keys it (a timing or a kind as its code, a
survival by the months survived, an age as the whole age), but `pols_if_init()`, now the
count already in force at the valuation date, 0 for new business, `model_point()`, a row of
another table, and `result_pols()`, which gains `pols_new_biz`. Outside the frame, at
`t = −1` and at `proj_len()`, which no report reads, `LTC_KR_S` reads its tables where this
model answers 0.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `LTC_KR_S`'s columns, its
count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, the basis
each policy was priced on, and the opening state, each column measured at the valuation
instant, the start of month 0, before any month-0 event, a share per policy in force:

| Column | What it holds at the valuation instant |
|---|---|
| `policy_count` | the policies in force; for a point not yet issued, the policies to be issued |
| `duration_mth` | the months in force, `0` for a policy issued at the valuation date, `−k` for one issued `k` months on, at most `Data.future_horizon_mth`, 120 |
| `prem_int_rate` | the 예정이율 (*yejeong iyul*, pricing rate) the policy was priced on, fixed at issue: 2.0% 연단위 복리 on every shipped point, the rate one carrier discloses [S1] |
| `surr_chg_ratio`, `surr_chg_years` | the 해약공제's ratio to the monthly premium and the years it runs off over, fixed at issue |
| `pols_healthy_init` | the share never certified at a grade |
| `pols_light_init` | the share certified at a grade below the point's gate, the light state |
| `pols_care_init` | the share certified at the gate or above, in care, the annuity's lives |
| `pols_dem_init` | on the rider, the share already paid the 치매진단급여금 (*chimae jindan geubyeogeum*, the dementia benefit) |

The three compartments are every policy in force and sum to 1, within
`Data.state_sum_tol`, 1e-10; the rider's ledger runs beside them. A point not yet in force,
`duration_mth` 0 or less, holds the issue values: a healthy share of 1 and nothing else.
`LTC_KR_S` carries the basis as three References, one for every point; here each is the
point's, because a block holds policies priced in several years
(KRLIB-SEC-PLAN.md §6.6, *Decided* 4). `av_table.csv`, the account's run-off anchors, is the
one file both models read: it has no per-vintage rows to carry.

**The 간병연금 cohorts** are the companion `ann_cohorts_sec.csv`, one row a point and a cohort:
`point_id`, `z`, the months since the cohort's 진단확정일, and three columns:

| Column | What it holds at the valuation instant |
|---|---|
| `ann_live_init` | the cohort's lives alive in care, a count |
| `ann_paid_init` | the lives its instalments of the year under way are paid on, a count: every life certified inside the guarantee, the lives alive at its last survival test after it; blank where `z` is a whole number of years at or past `annuity_guar_mths`, its test the valuation month's own event, and read nowhere else |
| `ann_amount_init` | the monthly instalment per life, the 간병연금 amount and its 감액 both frozen at certification |

A point holds `z` 1 to `min(annuity_max_mths − 1, duration_mth − wait_mths)`, since nothing
is certified inside the 보장개시일 and a cohort's last instalment is its `annuity_max_mths`th;
a point without the annuity, or valued inside its 보장개시일, holds none. The two counts are
counts beside `policy_count`, not shares of it: inside the guarantee a cohort's paid lives
include those who have died since, so a point whose count has run to 0 can still owe
instalments, and a share of the count could pass 1 on inputs `Data` accepts. The cohorts'
live lives sum to the care lives, `policy_count × pols_care_init`, where every cohort since
cover attached is in the window, and to at most them where older ones have passed their
cap. The count the cohorts hold at the instant, `ann_held_init()`, scales the tolerances of
the two checks they enter.

Each column is history. `LTC_KR_S` rebuilds every one from issue on today's morbidity,
mortality and lapse tables, its References and its 예정이율; here they are read as the row
holds them, and a row read from `LTC_KR_S` under References of its own carries the history
of that basis (UKLIB-SEC-PLAN.md K14). An event that falls at the valuation date itself is
month 0's, made at the valuation date's References and tables, as on a point issued then: a
cohort whose survival test falls at the valuation instant is tested in month 0.

`Data.model_point_table` refuses a table any formula could not read, as it is read, naming
the file, the column and every point at fault, and a state `LTC_KR_S` never brings a point
to: the issue values on a point not yet in force, lives in care inside the 보장개시일, a light
state on a g6 point, whose gate leaves none, and a rider's ledger without the rider;
`Data.ann_cohorts` refuses the companion the same way, naming its lines, the cohorts' lives
past the care lives, and an amount below the smaller annuity on a cohort certified past the
감액기간, where `LTC_KR_S`'s blend never falls below it; and `Projection.proj_len` refuses a
point the contract does not issue, outside the issue ages 30 to 70 or past the 100세만기, an
annuity cap or guarantee off whole years or outside the contract's, a mortality table short
of the contract's ages, a prevalence, incidence or dementia table on which a logistic or the
sub-65 carry-down overflows, a prevalence rounds to 1 or a month's entry rate passes 1 at an
age of the contract, where `LTC_KR_S` raises a bare error or projects a share below 0, a
point past its frame, a point whose cohorts do not hold its window, a rider's ledger before
its first diagnosis or above the compartments, and a Reference outside its domain, naming
the point. The model reads every column of `model_point_table_sec.csv` but the three that
record where the generator took each shipped row from: `row_kind`, `source_policy_id` and
`source_mth`. An administration extract without them reads and projects the same numbers;
`run_sec.py` reads `policy_id`, and the generator's columns where the table carries them, to
say where a point came from.

## The model points

No row of `model_point_table_sec.csv` or `ann_cohorts_sec.csv` is typed by hand. Every one is
generated from `LTC_KR_S` and its table by `tests/kr_sec_support.py`, from the `LTC_KR_SEC`
entry in its `SEC_SPECS`, and the tests regenerate both and compare, so an edit to an
`LTC_KR_S` row reaches them or fails the suite. In the source repository,
`python tools/gen_sec_points.py LTC_KR_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `LTC_KR_S`'s worked example and its designs |
| 10 | derived | S point 1 at S month 4 | a month into cover: one cohort, in its guarantee and its 감액 |
| 11 | derived | S point 1 at S month 16 | the first cohort a month past its first test, and a cohort tested at the instant |
| 12 | derived | S point 1 at S month 122 | the window full, the oldest cohort's last instalment at `t = 0` |
| 13 | derived | S point 1 at S month 130 | mid-year, a cohort at every month of the year |
| 14 | derived | S point 1 at S month 240 | the 20년납's end at `t = 0`, premiums stopping |
| 15 | derived | S point 1 at S month 300 | 만나이 65, the sub-65 basis's end |
| 16 | derived | S point 1 at S month 600 | the 만기 instant: a one-row frame and the maturity at `t = 0` |
| 17 | derived | S point 4 at S month 120 | the point without the annuity, the progression's cap binding |
| 18 | derived | S point 5 at S month 16 | the rider's g6 point, its ledger a month old |
| 19 | derived | S point 5 at S month 420 | the longest cover at 만나이 65 |
| 20 | derived | S point 6 at S month 120 | the g1 point at its 10년납 end, every cohort since cover attached in the window |
| 21 | derived | S point 7 at S month 63 | the 60-month cap's point, its window full, on the level lapse |
| 22 | derived | S point 7 at S month 84 | the 표준형 point, its 해약공제 run off |
| 23 | derived | S point 8 at S month 181 | the loaded rider's point a month past 만나이 65 |
| 24 | derived | S point 9 at S month 3 | inside its 180-day 보장개시일: voids in months 0 to 2 |
| 25 | derived | S point 9 at S month 25 | its two-year 감액 just ended |
| 26 | derived | S point 9 at S month 500 | the progression's cap binding |
| 27 | future | S point 1, 13 months on | to be issued at `t = 13` |
| 28 | future | S point 9, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the count `LTC_KR_S` carries into that month, its
`pols_if(d)`, and its state what S holds there, so the row continues the S projection from
there: point 14 opens with 0.645034 policies, 99.1551% healthy, 0.6757% light and 0.1692%
in care, its 119 cohorts holding 0.000911 lives paid on. Its `policy_id` is the S row's with
the month appended, `LTC-000001-M240`, and a future row's carries the months to issue,
`LTC-000009-F13`. Row `t` of a generated point is month `t + source_mth` of its S point. No
row is read from `LTC_KR_S` under References of its own: the rider's `min`, the one path the
shipped References leave unreached, binds only on a heavy lapse table, which the tests' splice
reads.

## Counts and timings

Every count of lives is `policy_count()` times a share per policy counted, a recursion that
holds no count, as in jplib's `LTC_JP_SEC`: the three compartments, `pols_healthy_frac`,
`pols_light_frac` and `pols_care_frac`; the rider's ledger, `pols_dem_frac`; and the month's
certifications, the `*_frac` entries. So the count enters the projection once, and no value
per policy, the account, the surrender value, an instalment, moves with it. The 간병연금 is
the one ledger in counts: the cohorts certified in the frame are its certifications, and the
cohorts certified before it are the companion's counts.

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`LTC_KR_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`, each an int code
named as `LTC_KR_S`'s text, `BEF_NB` 0 to `AFT_DECR` 3 (*The compiled model*):

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business;
- `BEF_DECR`, `pols_if(t)`, the count that weights row `t`, the three compartments;
- `BEF_LAPSE`, after the month's deaths;
- `AFT_DECR`, after its lapses and voids, which is the count carried into `t + 1`.

The recursions' base is `t_entry()`, the first month on the books: 0 for a point in force or
issued at the valuation date, `k` for one issued `k` months on, and nothing is counted
before it. The months of cover are `in_cover(t)`, every row but the last; at the last, the
만기 instant, `pols_maturity` takes the lives left and no cash flow moves, so the count
carried into `t = proj_len()` is 0.0. A point valued at its 만기 instant is a frame of that
row alone.

Each check's tolerance that a count enters is scaled by `max(policy_count(), 1)`, and the
annuity ledger's and the statement's by `max(policy_count() + ann_held_init(), 1)`, where
`LTC_KR_S`'s are absolute: a residual is rounding on that many lives, and the checks close
on ten million policies.

## Departures from LTC_KR_S

Each rewritten formula, and why. A formula not named here is `LTC_KR_S`'s own.

| Cells | Why |
|---|---|
| `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`, `end_mth`, `is_active`, `in_cover`, `pols_new_biz` | the two clocks, the frame and the count, new; `duration_mth` a closed form, not `BasicTerm_SE`'s recursion |
| `pols_healthy_init`, `pols_light_init`, `pols_care_init`, `pols_dem_init`, `ann_live_init`, `ann_paid_init`, `ann_amount_init`, `ann_window`, `ann_held_init` | the opening state's accessors, new; the cohorts read from the companion |
| `prem_int_rate`, `surr_chg_ratio`, `surr_chg_years` | the basis, the point's columns in place of `LTC_KR_S`'s References |
| the `*_frac` cells, and every count as `policy_count()` times one | count-free shares, as in `LTC_JP_SEC`; the rider's ledger's `min` keeping a NaN bound |
| `ann_carried`, `ann_count`, `ann_pay`, `ann_tests` | the cohorts certified before the valuation date carried from the companion, each added in `LTC_KR_S`'s order |
| `pols_if_at`, `pols_if_init`, `pols_void`, `pols_maturity`, `result_pols` | `BEF_NB`, the count in force at the valuation date, the outflows inside the frame, and the new business beside the count, `result_pols`' rates read inside the frame alone |
| `age`, `policy_year`, `red_factor`, `cum_prem_pp`, `prem_accum_factor` | the policy clock; the accumulation factor keyed by the policy month |
| `mort_rate`, `lapse_rate`, the incidence and progression rates, `mort_rate_at_age` | 0 outside the frame, and each table read through the `Data` cell that checked it; an age below the table refused by name |
| `prev_param`, `lapse_param`, `dem_param`, `share_ge_at`, `share_slope_at`, `sub65_gradient`, `disclosed_inc_at`, `av_ratio_at` | `LTC_KR_S`'s own arithmetic, each table read through the `Data` cell that checked it |
| `pols_death_act`, `pols_death_care`, `pols_lapse`, `ann_amount_at` | inside cover alone: `LTC_KR_S`'s frame guard, `t < 0 or t >= proj_len() - 1`, rebased to `in_cover(t)`, and the guard added to the amount |
| `inflow_care_at`, `inc_rate_light_at`, `dem_inc_rate_at` | each floor keeping a NaN, so that it fails a check |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_new_biz(t)` alone |
| `av_pp`, `surr_chg_pp`, `cv_pp` | on the policy clock, from the point's basis |
| `claims`, `claim_expenses`, `premiums` | inside cover alone; the total of the seven kinds in `LTC_KR_S`'s order |
| `proj_len` | the frame from the valuation date, and every refusal named above |
| the six checks | their tolerances scaled with the count and the cohorts; the nesting's slacks keeping a NaN |
| `Data.model_point_table`, `Data.ann_cohorts` and the new `Data` cells | the in-force interface, the codes and the ranges; each assumption table checked before a value of it is read |

Kept, and recorded: the rider's ledger runs on the dementia mortality alone, as
`LTC_KR_S`'s does, not on the compartments' decrements, so on a heavy lapse table it would
pass the count, and its `min` holds it there (KRLIB-SEC-PLAN.md §6.6, *Decided* 6).

The C step adds nine cells, `point_id()`, the four decodes, the grade shares at the two
grades the projection reads, `share_ge_g1(x)`, `share_ge_gb(x)` and `share_slope_gb(x)`,
and the run-off's ratio by the policy month, `av_ratio_m(m)`, and thirteen References,
`idx` in place of `point_id` and the twelve codes; it keys `care_surv` by the months
survived and the age-keyed basis by the whole age, and keeps six cells of `LTC_KR_S`'s for
its tests as engine cells (*The compiled model*, below). Its rework adds a tenth cell,
`sub65_age_int()`, `sub65_age` as the int every cell of an age reads, and ships
`sub65_age` and `dementia_wait_mths` as floats (*What it refuses*, below). None of
`LTC_KR_S`'s cells is gone.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC`
does, and modelx reads and runs the same formulas as before (KRLIB-SEC-PLAN.md KR2, M14).
Compiling changed how each cell reads its inputs and spells its codes, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-10 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points and on the full splice grid, 24,122,835 of
them, was this one's, bit for bit, when the change was made, each read under the key this
model gives it (*Keys cut to C*, below). The in-force model's `av_ratio_at(fraction)`,
`prev_param(name)`, `lapse_param(name)` and `dem_param(name)`, which no compiled cell
reads, are read in their place as `av_ratio_m(m)` and `Data`'s numbers, the same numbers.
Cell by cell, at every argument a full modelx sweep evaluates, the compiled model computes
what modelx computes, bit for bit, on the committed points, on the points of the splice
grid, which take the branches they do not, the rider's `min` binding on a heavy lapse
table and the care-state, the light-grade and the rider's mortality caps binding under
multiples of 6 among them, at the contract's longest cover, at the edges of the interface
and counting no policy, on tables that move every array, on keys written as floats and at
a claims total past the largest float. The compile tests hold it so on x86-64, and to
1e-12 relative elsewhere, where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py long_term_care                  # in place, beside the model
python build_sec_cy.py long_term_care --out /tmp/ltc   # elsewhere, with the CSVs
```

The tool exports the model to `LTC_KR_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `LTC_KR_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/long_term_care")       # the directory holding the build
from LTC_KR_SEC_nomx_cy import mx_model as model
model.Projection[13].result_cf()                    # point 14, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about four minutes with gcc, 244 s and 266 s here beside other agents' work
at a 1-minute load of 2 to 4, and needs modelx-cython, which needs a C compiler, so the
models do not require it: `pip install modelx-cython`, or
`pip install -r requirements-cython.txt` in the source repository, which pins the release
the compile tests run. `run_sec.py --cython` builds in place when it finds no build, or one
older than the model, the sample, the spec or the tool, and `--build DIR` runs a build made
with `--out DIR`. Nothing a build writes is committed. All of it derives from committed
files, and an extension module is built for one operating system, processor and Python
(`_mx_classes.cpython-313-x86_64-linux-gnu.so` here); in place, `.gitignore` covers all of
it. The tool is the library's own, so lifelib and a `lifelib.create()` copy build as the
source repository does.

### What compiling changed, and why

A compiled cell is fast when its body is C, and types alone do not make it so: a cell
whose body still looks a value up in a DataFrame or compares text runs Python under its C
declaration. So each input now reaches a cell as a number, as uslib's `Term_US_SEC` was
taught first (USLIB-SEC-PLAN.md R1 to R17), and krlib's `Term_KR_SEC` and jplib's
`LTC_JP_SEC` after it:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[13]` is point 14, and `point_id()` returns the
  label, which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `issue_age()` is `int(data.issue_age()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The opening state is vectors too: the
  three compartments' shares and the rider's ledger by point, and the 간병연금 cohorts'
  lives, paid lives and amounts in arrays by point and `z`, beside each point's count of
  them, `ann_cohorts_count`.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the sex into the row of the mortality,
  prevalence, incidence and dementia arrays, `sex_code`, M 0 and F 1; the benefit grade
  into its row of the grade shares, `grade_code`, `g1` to `g6` 1 to 6; the surrender-value
  form into `cv_form_code`, `mijigeup` 0, `half_during` 1 and `pyojun` 2; the lapse form
  into a flag, `is_level_lapse`, 1 where `pyojun`; and the two module flags into ints. Each
  decodes as `LTC_KR_S` reads the column, which a test holds on every value a column can
  hold, and what it cannot hold it refuses (below).
- **Tables indexed by integers.** The mortality table is an array, `mort_table_array`, by
  sex and attained age, held from the table's first age, `mort_age_first`, so that the
  index is the age less the first, 91 wide as shipped, ages 30 to 120: sized by the
  table's own ages, which `Data` holds to one row an age, it pads nothing below the first,
  so that a table moved whole to far ages is no wider (JPLIB-SEC-PLAN.md §4, *Decided at
  the review of M8*, which KRLIB-SEC-PLAN.md §4 carries). The prevalence logistic's three
  parameters are each a vector by sex; the grade shares an array by grade and band, row 0
  NaN, beside the band ages, `grade_band_age`, which a cell interpolates between at the
  age it reads, as `LTC_KR_S` does; the disclosed incidence two arrays by sex and row, the
  ages and the combined 1·2등급 rate `LTC_KR_S` reads, beside each sex's count of ages, the
  rows past a sex's count padded, −1 and NaN; the sub-65 gradient a vector by sex, which
  `Data` computes as `LTC_KR_S` computes it; the dementia logistic three numbers and its sex
  factor a vector by sex; the lapse table four numbers; and the 계약자적립액's run-off its
  anchors in the order of their fractions, beside their count, and its ratio at the
  fraction 0, `av_ratio_start`, computed as `LTC_KR_S`'s `av_ratio_at(0.0)` computes it.
  The cohorts are tabled by point, each point's in the order of their `z`, which `Data`
  sorts whatever the order of the file's lines, so that the index is `z` on every point
  the frame accepts, and the array is as wide as the most cohorts a point holds, and one:
  no array is sized by a key the file writes (§4, *Decided at the review of M8*). The one
  cell that reads each table checks its key first, naming the point:
  `mort_rate_at_age` either side of the mortality table, and the cohorts' three readers
  inside the point's window, answering 0 outside it without a read.
- **Codes.** A timing or a kind, which `LTC_KR_S` spells as text, is an int Reference named
  as the text: the count's `BEF_NB = 0` to `AFT_DECR = 3`, and `LUMP = 0` to
  `MATURITY = 6`, in `result_cf()`'s order, and `ALL = 7`, the total, which `LTC_KR_S`
  spells `claims(t)`. A call reads as before, less the quotes: `claims(t, ANNUITY)`. A
  string argument would give the cell a dictionary for a cache, where a code indexes a C
  array, so codes are numbered from 0 without a gap; each 2-D cache of `t` and a code shares
  one inner width, 8, the kinds' and their total's, so the timings 4 to 7 lie inside the
  width, codes `pols_if_at` refuses (below).
- **The claims total, `LTC_KR_S`'s chain.** `LTC_KR_S` sums nothing with `sum`: its total
  is an explicit chain of `+`, the seven kinds in `result_cf()`'s order, and the 간병연금's
  cohort loops add their terms one at a time. So the total is that chain, in that order,
  one IEEE addition at a time in both engines, and each loop adds its terms in
  `LTC_KR_S`'s order: up to five kinds pay in one month, and in some months the reverse
  order gives another float, which a test holds by `float.hex` on every committed row,
  and so does a loop in another order; past the largest float the total is `LTC_KR_S`'s
  infinity, whether a kind or the chain's own addition passes it. No total is a
  compensated loop, so nothing parts from Python 3.11's `sum`, and no test skips there.
- **Keys cut to C.** A compiled cache is a C array indexed by ints, so each cell
  `LTC_KR_S` keys by a float or a text is keyed afresh, the same number at each key. The
  cohorts' survival, `LTC_KR_S`'s `care_surv(s, t)`, is `care_surv(t, k)`, `k = t − s` the
  months survived, at most 108, its last test, where `LTC_KR_S`'s certification month and
  month would give a cache of every month by every month; its outer size is one more than
  `t`'s, so that its inner width, 109, is its own. The age-keyed basis, `mort_rate_at_age`
  and 23 cells of the mortality and morbidity bases, which `LTC_KR_S` keys by a float age,
  is keyed by the whole age, 0 to 100, every age a formula passes being whole: the
  attained 만나이, or `sub65_age`'s, `sub65_age_int()`, where the carry-down holds an age
  below it. The grade shares are read at the two grades the projection reads,
  `share_ge_g1(x)`, `share_ge_gb(x)` and `share_slope_gb(x)`, where `LTC_KR_S`'s
  `share_ge_at(grade, x)` takes the grade as text; and the run-off's ratio by the policy
  month, `av_ratio_m(m)`, where `LTC_KR_S`'s `av_ratio_at(fraction)` takes the fraction of
  the run-off as a float.
- **The engine cells.** `prev_param(name)`, `lapse_param(name)`, `dem_param(name)`,
  `share_ge_at(grade, x)`, `share_slope_at(grade, x)` and `av_ratio_at(fraction)` are
  `LTC_KR_S`'s cells kept for its tests and the twin identity, called by no compiled
  formula, which reads the cells above and `Data`'s numbers instead; the registry names
  them as engine cells, and each compiles with a dictionary for a cache.
- **The exponentials and logarithms, Python's.** The prevalence and dementia logistics, the
  sub-65 carry-down and the disclosed incidence's graduation call `math.exp`, and the
  forces of mortality and the disclosed graduation `math.log`, eight cells in all, each
  `float(math.exp(...))` or `float(math.log(...))` in its cell, which the registry admits
  by name (`"python_calls"`): `math.exp` raises `OverflowError` past the largest float,
  where C's `exp` gives an infinity, and the refusals and a test hold the overflow in both
  engines' words. Compiled, each is a call into Python of a C double, the cells being
  cached by the whole age.
- **A power past the largest float, checked.** Python's float power raises `OverflowError`
  past the largest float where C's `pow` gives an infinity, so expense inflation, `(1 +
  inflation_rate)^(t // 12)`, which an inflation of 1e20 pushes there, calls Python's own
  power where its value is infinite from a finite base, and raises the platform's message
  in both engines, as `LTC_KR_S` raises it (uslib's *Record — M22* form). From a base that
  is not finite, the power carries the infinity or the NaN on in both engines, as Python's
  does. No other power of the model can pass the largest float at an accepted input: each
  is a monthly root of a rate from 0 to 1, the lapse curve's ratio to a power from 0 to 1,
  or the account's accumulation at a monthly rate of at most `2^(1/12) − 1` over at most
  840 months.
- **The zero divisors, checked.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. Four
  cells divide by a quantity an accepted table brings to 0 at an age the frame does not
  read: the two entry rates and the disclosed ratio by `1 − P`, the prevalence rounding to
  1, the rider's rate by the dementia prevalence's, and the disclosed ratio by the
  disclosed incidence, underflowing to 0. Each checks its divisor first and raises
  Python's words in both engines. `Data` refuses the other divisors: a paying period of 0,
  a first-year lapse rate of 0, a disclosed rate of 0, a grade share of 0 and a 예정이율
  whose monthly rate is 0; and the frame refuses a prevalence rounding to 1 at an age of
  the contract.
- **No other Python call kept but one.** No formula outside the reporting cells calls a
  Python builtin outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and
  `range`, which Cython turns into C on C numbers, and every `int` but one is of a C
  integer, an element of an int64 vector or an int Reference. The one is `int(sub65_age)`,
  a double, in `sub65_age_int()`: compiled, a Python int converted back to a C
  `long long`, once a point, the cell being cached. `sub65_age` is a float, a parameter
  the projection computes with (*What it refuses*, below), and Cython will not pass a
  `double` where a cell of an age takes its `long long`, so the six cells that read it as
  an age, and `proj_len()`'s walk, read its whole age there. `proj_len()` walks the
  contract's ages, `issue_age_min` to `term_age_max`, with a counter of its own, so that
  the walk counts in C, where a `range` of their `int()` would count in Python objects.
- **Reporting cells stay Python.** `model_point()`, the label accessors `policy_id()`,
  `sex()`, `benefit_grade()`, `prem_mode()`, `cv_form()` and `lapse_form()`, and the two
  reports return a table row, text and DataFrames, for a reader, for `run_sec.py` and for
  the comparison with `LTC_KR_S`. No other cell calls them, so they cost the projection
  nothing. `policy_id()` returns its column as `str`, refusing nothing, and is declared
  `object` in `spec_sec.py`; each other label validates its column, as `LTC_KR_S`'s does,
  and compiles to `str`. The six checks compile to C, each a `bint`.

The `Data` docstring lists its 58 vectors, arrays, extents and parameters, each with the
column or file it comes from. The sixteen readers stay Python, returning DataFrames and a
path, and no `Projection` cell but `model_point()`, the label accessors and the engine
cells reads them. Every other cell of `Projection`, 152 of its 167, returns a C `bint`,
`long long` or `double`, and caches a single value, or a C array the spec sizes from the
contract:

| Compiled to | Cells |
|---|---|
| a C array of 963 by `t`, of `double`, `long long` or `bint` | the 72 cells of `t` alone: every count, share, probability, rate, amount and cash flow; the policy clock, its year and the attained age; the checks' residuals; and the flags `is_active` and `in_cover`; and `ann_amount_at(s)`, by a cohort's certification month |
| a C array of 963 by 8 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 964 by 109 | `care_surv(t, k)` |
| a C array of 119 by 120 | `ann_carried(t, z)` |
| a C array of 120 by cohort | `ann_live_init(z)`, `ann_paid_init(z)` and `ann_amount_init(z)` |
| a C array of 101 by attained age | `mort_rate_at_age(x)` and the 23 other cells of the age-keyed basis |
| a C array of 841 by policy month | `prem_accum_factor(m)` and `av_ratio_m(m)` |
| one `bint`, `long long` or `double` | the 46 other cells without a parameter: the point's numbers, codes and opening state, the ends of its frame and its window, the net premium's ratio, `sub65_age`'s whole age, and the six checks |
| a dictionary, by a name, a grade and an age, or a fraction | the six engine cells, which no compiled cell calls |
| a Python object | the nine reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary but the engine
cells'.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell
the run never calls compiles as a Python object. So `sample_sec.py` calls every `Data`
cell of no parameter first, and then runs the two reports and the six checks on every
committed point, and the cells no report reaches: every `Projection` cell of no parameter,
`model_point()`, `point_id()`, the six label accessors and the decodes among them; every
cell of `t` alone in every month and the month after the frame; the count at each of its
four timings and the claims at each of their eight kinds, `BEF_LAPSE` and `AFT_DECR`,
which no formula reads, among them; the disclosed incidence and its ratio at every
attained age of the frame; and the six engine cells, each as `LTC_KR_S`'s formulas call
it. It runs the committed points alone: the export reads the CSVs of the directory the
build is made in, which in place is the product directory. The committed points leave
branches untaken: the rider's `min` binding, the mortality caps binding, a NaN through each
floor and cap, a zero divisor and a power past the largest float. That still types every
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
0, and no more but where the table says, which a test holds to the spec's own
derivation. mx2cy takes the larger
of each size and one more than the largest argument the sample passes, and on the
committed points the sample reaches every size below but the months', which it reaches to
842 of `t`'s 962 and 839 of `s`'s, and the timings' width, 4 of 8: so a size one short of
the contract shows compiled in the months alone, at the contract's longest cover, where a
compile test reads them (*Tests*), and the spec's own test holds every size to its
derivation.

| Parameters | Size | The largest argument |
|---|---|---|
| `t`; `s` | 963 | 962. The longest frame from issue runs from `issue_age_min`, 30, to `term_age_max`, 100, 70 years, 841 months to the 만기 instant; issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, its frame is 961 months, `t = 0 … 960`, and the month after, 961, whose roll-forward residual reads the count carried into 962. A cohort's certification month `s` is a month of cover, at most 959 in that frame, so that `s` takes `t`'s size, three months past its need |
| `t`, `timing`; `t`, `kind` | 963 by 8 | `t` as above, by the four timings, and by the seven kinds and their total, whose months run to 961, the month after the frame, one short of the count's, whose outer size they take: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2). So the timings 4 to 7, inside the width, are codes `pols_if_at` refuses, in either engine |
| `t`, `k` | 964 by 109 | `care_surv`, its month to 959, a month of cover, and `k` to 108, `12 × (instalments_max // 12 − 1)`, the months to a cohort's last test; its outer size one more than `t`'s, four months past its need, so that its inner width is its own |
| `t`, `z` | 119 by 120 | `ann_carried`, a cohort carried in at `z` 1 to 119, `instalments_max − 1`, read while it is paid, to `t` 118 |
| `z` | 120 | 119: the cohorts' three readers, to `instalments_max − 1` |
| `x` | 101 | 100: the attained age to `term_age_max`, which the frame reads at every age of the contract |
| `m` | 841 | 840: the policy month the account reads at the 100세만기 from 30 |

`proj_len()` refuses an issue age outside `issue_age_min` to `issue_age_max`, a term age
past `term_age_max` and an annuity cap past `instalments_max`, in modelx as compiled, and
`Data` a point issued more than `future_horizon_mth` months ahead, so no report on a point
the model projects runs past these caches. Those References and the horizon are the
contract the sizes are derived from. Lower `issue_age_min`, raise `term_age_max` or
`instalments_max`, or lengthen the horizon, and a report runs past the caches in the
compiled model alone: an argument past its size raises `IndexError`, naming nothing, where
modelx projects; `term_age_max` raised to 101, which the frame accepts, has every point's
frame read the age 101, past the `x` cache. Each needs the sizes derived again, as
`spec_sec.py` derives them, and a rebuild; a longer horizon, `t` raised to 12 × 70 + 1 +
the horizon + 2.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `k` in the disclosed incidence's scan, stays a Python object, though
the cell is typed `double`; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of every
decrement here, and `(1 + i)^(1/12)`, the 예정이율's monthly rate, are complex powers, which
gcc computes with `cpow` rather than `pow`, and their last bits can differ from Python's;
and gcc fuses a multiply and an add where the target has the instruction, one rounding where
Python rounds twice. The tool's docstring has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the
measurements that put each there. With all four, every compiled value here agrees with
modelx bit for bit. The compile tests hold each directive in the module's first line, and
a static test holds the tool's line to the two and no other: `cdivision=True` would make
`//` and `%` on C integers truncate where Python floors, which only a full sweep would
meet, through the policy year of a point issued later, before issue, and
`boundscheck=False` or `wraparound=False` would change what an `idx` outside the table
reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 2,508,288
bytes, the type's basic size, which holds every cell's cache, the survival's 964 months by
109 months survived among them, and deleting it, `del model.Projection[idx]`, frees nothing
by itself: an ItemSpace sits in reference cycles, and only Python's cyclic collector frees
it. That is why `run_sec.py --block` collects after each release, in its frame pass and in
its projections (*Run it*, above), and a test runs the compiled runner on the committed
points and finds no ItemSpace but the base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no
limit raised. What it needs is stack. The deepest calls the contract allows are in the
last month of cover and at the 만기 instant of the longest frame, from 30 to the 100세만기, 840
months, now or 120 months on: the count's chain, called cold there, runs back to
`t_entry()`, one cell a month, through the three compartments' shares, and so do the
claims' total, `net_cf` and the statement's residual over it, the rider's ledger and the
간병연금's outgo, tests and ledger. Compiled with gcc, the light grade's share and count in
the last month of cover, and its count after the month's certifications at the 만기 instant,
which the count before lapses there reads, ran on a thread of 180 KiB and not of 178, the
deepest, and every other cell the last month of cover, the 만기 instant and the month after
it read, at every code, on 176, the same for the frame issued now and the one 120 months
on, whose chains run the same 840 months. That is the model as reworked, which reads
`sub65_age`'s whole age through one cell; before, the count at the 만기 instant ran on 182
and not 180. A test runs every chain head at the longest cover, and the count before
lapses and the light grade's count at the 만기 instant, in a thread of 1 MiB, the stack
Windows gives a program's main thread unless the program is linked for more, and again on
the main thread, which is where `run_sec.py --cython` runs. MSVC's frames may be larger
than gcc's, and the `cython_kr` CI job, which runs the test on Windows too, is the check
on them. The export recurses in Python instead: the deepest cold call there, the
statement's residual in the last month of cover, its first table read at the chain's foot,
needs a recursion limit of 1,738, and the reports and checks, which run in ascending `t`,
need 128, so `sample_sec.py` sets 7,000.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table and of the cohorts, each assumption table a reader cannot read,
each point the frame refuses, the tables whose rates leave their range among them, each
Reference refused, a key read beyond a table, and what the vectors cannot hold, in a cell
typed `long long` or `double` as in a Python one, each naming its point's label on an
extract whose labels are no row's position plus one.

A message prints each Reference as the compiled model holds it: a rate, a multiple, a
share, an amount, a tolerance, `sub65_age` and `dementia_wait_mths` as a float, and a
bound as an int, the rider's wait in the ledger's refusal as its whole months. A test
refuses each Reference a refusal prints in the form the compiled model does not hold it
in, a float written as an int and a bound written as a float, the message whole. Each
bound, `issue_age_min`, `issue_age_max`, `term_age_max` and `instalments_max`, and
`Data`'s `future_horizon_mth`, is read by refusals alone, and is an int, a C `long long`
compiled. modelx refuses one not finite by name on every point, and one not whole too, the
horizon in `Data`; the compiled model raises as NaN or an infinity is set, naming nothing,
before anything computes, and truncates a float as it is set: `issue_age_min` 30.5 runs
compiled as 30, which modelx refuses by name, and the horizon 12.5 as 12 and −0.5 as 0,
which `Data` refuses as not a whole number of months. A test holds what the compiled model
does as each is set. So set each as a whole number. `sub65_age` and `dementia_wait_mths`
are parameters the projection computes with, six cells reading the first, through
`sub65_age_int()`, and the rider's first month of diagnoses the second: each is a float,
65.0 and 15.0, so that a fraction, NaN or an infinity set on either is refused by name in
both engines, compiled as in modelx, where an int would cut 64.5 to 64 and project on the
cut (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*).

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; and, as
  since the in-force step, an age, a term, a cap, a window or a month that is not a whole
  number below `2**53` in size, a code that names no sex, grade, form or premium mode, and
  a cohort's key the same, or held twice, or outside its point's window. A key written as a
  float, an age `60.0`, is read by its value, as `LTC_KR_S`'s lookups match it.
- A key beyond a table, by the one cell that reads it, where `LTC_KR_S`'s lookup raised
  `KeyError` and named no point: `point_id 1: mort_table.csv has no rate at age 30`, the
  table cut below 31, and the same past its last; and the frame refuses a mortality table
  that does not hold every age of the contract, by name, before a rate is read.
- A power or an exponential past the largest float, by expense inflation, the logistics and
  the disclosed graduation, in Python's words (above), and a zero divisor, in Python's
  words. Only inputs far outside the product reach them: an inflation of 1e20 a year, and
  a table the frame accepts read at an age below or above the contract's; tests reach
  each.
- A timing or a kind no cell takes, by the cell, as `LTC_KR_S`'s are: `invalid timing`,
  the codes 4 to 7 inside the cache's width among them, and `invalid kind`.

An argument outside a cache raises `IndexError` in the compiled model alone: `net_cf(963)`
or `net_cf(-1)`, which modelx answers with 0, the month being outside the frame;
`pols_if_at(t, 8)` and `claims(t, 8)`, and the codes below 0, which modelx refuses as a
code the cell does not take; `care_surv(964, 1)`, `care_surv(t, 109)` and `care_surv(t,
-1)`, which it computes; `ann_carried(119, z)`, `ann_carried(t, 120)` and the cohorts'
readers at 120, which it answers with 0 outside the window; every cell of the age-keyed
basis at 101, which it computes, and `mort_rate_at_age(-1)`, which it refuses below the
table; and `prem_accum_factor(841)` and `av_ratio_m(841)`, which it computes. So does each
cell inside its cache that reads past one: the count's roll-forward residual in the `t`
cache's last month, 962, which reads the count at 963 and which modelx answers with 0,
every other cell that reads `t + 1`, the count after the decrements and the void's refund,
answering 0 outside cover first; and a cohort's survival at more months survived than its
month, `care_surv(0, 1)` or `care_surv(107, 108)`, which recurses to a month below 0 and
which modelx computes, where every formula asks it at no more than the months since the
row's first month on the books. An `idx` past the last row is refused in both, with an
`IndexError` at the first read of a vector, and `Projection[-1]` reads every vector at its
last element in both, so it is the table's last point, under that point's own
`point_id()`; the compiled refusal test holds both against modelx.

### Speed

`python tools/bench_sec_cy.py krlib/long_term_care` builds the model into a temporary
directory and times one block run on three engines: modelx, the export and the compiled
model. Each engine runs the committed table repeated, in a process of its own, as
`run_sec.py --block` runs a block, each point projected and then released, and the 간병연금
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
| compiled | 6,020 | 2.21 ms (2.13–2.85) | 3.02 ms (2.74–3.91) | 123–124 MB |
| export | 616 | 39.5 ms (39.1–40.8) | 43.4 ms (40.5–46.2) | 123–124 MB |
| modelx | 140 | 1,510 ms (1,400–1,560) | 1,580 ms (1,330–1,620) | 341–343 MB |

On `net_cf` the compiled model runs 17.9 times its export (14.3 to 18.3 over the three), and
on `result_cf`, where building the DataFrame takes about a quarter of its time, 14.3 times
(10.4 to 16.9); it runs 683 times modelx on `net_cf` (492 to 730) and 536 on `result_cf`
(341 to 577). jplib's `LTC_JP_SEC`, timed the same way on its own points, ran 18.7 and 12.6
times its export, and `Term_KR_SEC` 13.5 and 6.3. The release keeps a block flat: the
compiled model's peak grew by less than 0.1 MB over its 6,020 points in every run, where
modelx's grew by 216.8 to 219.4 MB over its 140. Reading the nine files and building every
`Data` vector and array for those points took 0.42 to 0.53 s, and asking every point for its
frame, the runner's first pass, 0.86 to 1.17 s. Every engine, loop and run summed `net_cf`
over a copy of the table to the same -38,837,897.91, to 1e-9 relative.

Measured on 2026-12-25 on a shared machine, no other heavy run beside it: 4 CPUs (an Intel
Xeon at 2.10 GHz), each engine's run starting at a 1-minute load between 1.00 and 1.63, no
run of the tool set aside; Linux, Python 3.13.18 and gcc 13.3.0, with modelx 0.33.0,
modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, on one build of the model,
`--build`.

## Tests

`tests/test_long_term_care_kr_sec.py` holds the plan's tests (KRLIB-SEC-PLAN.md §5) and
the product's facts: the splice, each S point restated in force at months that straddle
the product's events and continuing S's projection in every cell, the published incidence
and its ratio among them, on a heavy lapse table where the rider's `min` binds and under
mortality multiples at which the care-state, the light-grade and the rider's caps bind;
future new business, S's projection `k` months on; the recursions' rules and the chains
one cell a month; the count algebra on the committed points; the malformed tables and
cohorts, the tables whose rates leave their range, the contract's bounds and each
Reference's domain, each threshold at its edge and one float past it, each Reference a
refusal prints refused in the form the compiled model does not hold it in, and the
refusals in their order; the state read, not recomputed; the disclosed incidence and its
ratio for a woman and a man, `LTC_KR_S`'s at every age of the contract on a table whose
sexes hold different ages; the floor the comparisons hold a row at the rider's bound to,
at least the parting it covers, measured on the heavy pair, and at most a few times it;
regeneration; and the Phase 1 fingerprint. By default it runs a core of the splice grid,
which a test holds to reach every branch the full grid reaches; with `KRLIB_SEC_FULL=1` it
runs the rest. `tests/test_model_conventions_kr.py` holds the twins to `LTC_KR_S` cell by
cell.

The C step's representation is held in modelx, in seconds: the claims total is its seven
kinds chained in `LTC_KR_S`'s order, bit for bit, on every committed row, three, four and
five kinds paying together among them, and the reverse order parting from it in some
month, and at a total past the largest float `LTC_KR_S`'s infinity; the cohort loops add
their terms in `LTC_KR_S`'s order, each held where the reverse parts; every value each
text column can hold decodes as `LTC_KR_S` reads it, the sex's row of the mortality array
holding S's rates at every age; each array is its table read by its keys, on the tables
and the cohorts written in the reverse order; each padded array holds NaN, or −1 for an
age, where no file does, and each reader keeps inside its array at both ends on an extract
labelled otherwise than by position, the mortality array held from the table's first age,
so that on a table moved whole by `2**40` it is the shipped array and the first point is
refused by name; each `Data` vector is the int64 or float64, of the shape and from the
column or file, the `Data` docstring's table states, each code the value the `Projection`
docstring's *Codes* states, and each parameterless cell returns a Python number;
`spec_sec.py`'s sizes, and each cell's parameters they size it by, and `sample_sec.py`'s
recursion limit are what their comments derive; every int Reference is a bound only
refusals read; every child process the module runs writes UTF-8; the runner rebuilds in
place exactly when a source is newer than its build; a label the vectors cannot hold and a
code no cell takes are refused; and each zero divisor, power and exponential past the
largest float raises what `LTC_KR_S` raises, a power from an infinite base returning what
it returns.

Where modelx-cython and a C compiler are installed, compiled, every cell computes what
modelx computes, at every argument a full sweep evaluates and every code, on the committed
points, on the splice grid's three pairs of models, at the contract's longest cover, every
cache to its last argument, at the edges of the interface and counting no policy, on keys
written as floats and at a claims total past the largest float, bit for bit on x86-64;
`Data`'s mortality array, on a table moved whole by `2**40`, is modelx's, the shipped
array; it refuses what modelx refuses, message for message, every refusal of the in-force
suite among them, each naming its point's label on an extract labelled otherwise than by
position, and raises `IndexError` past its caches, at a `term_age_max` raised past them
and past the table's last row; an int bound set to NaN raises `ValueError`, and one set to
an infinity `OverflowError`, as it is set, naming nothing, and one set to a value that is
not whole is truncated; the deepest cold call of every chain at the longest cover, and of
the count at the 만기 instant, the deepest of all, runs on a stack of 1 MiB and on the main
thread; a Reference set late clears no cache; and `run_sec.py --cython` prints what modelx
prints. A test with no compiler holds every C4 comparison's `also` to the codes each cell
takes in modelx, row by row.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[R4]: #krlib-long_term_care-r4
[std]: #krlib-std
<!-- END generated citation links -->
