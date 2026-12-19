# In-Force Implementation Notes

**Status:** Draft, 2026-12-10. `FXWholeLife_JP_SEC` is [`FXWholeLife_JP_S`](model.md) taught
to project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of any policy year, and policies to be written in the
ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`.
The product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models, 外貨建終身保険 in US dollars, in its two
shapes: the level-premium LEVEL shape, with its 増加死亡保険金額, its 低解約返戻金特則 and its
自動振替貸付, and the single-premium SINGLE shape, with its 積立利率適用期間, its 市場価格調整
and its 目標値 rider. This page says what running in force changes, and how the model
compiles. The suffix adds lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`,
and `C` for the compiled form, as in `basiclife/BasicTerm_SC`: the same formulas compile
under modelx-cython, from `sample_sec.py` and `spec_sec.py` beside the model
(JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `FXWholeLife_JP_S` on another time axis, and it reads `FXWholeLife_JP_S`'s assumption
> tables in place, every assumption unchanged: the contractual mechanics are sourced, the
> three charge rates are back-solved from one carrier's published guaranteed
> surrender-value run, and the mortality table is a **[std]** construction anchored to
> individual published rates, as [`model.md`](model.md) explains. Replace all of it with
> company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/fx_whole_life/run_sec.py             # point 1: the anchor cell, issued at t = 0
python products/fx_whole_life/run_sec.py 15          # point 15: the APL point in force 5 months
python products/fx_whole_life/run_sec.py --block     # every model point, summed row by row
python products/fx_whole_life/run_sec.py 15 --cython # point 15 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about two minutes,
and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints the first twelve months of point 1, whose frame is `FXWholeLife_JP_S`'s
point 1's month by month, with the policy counts behind them. Three lines to the same thing
for point 15:

```python
import modelx as mx
model = mx.read_model("products/fx_whole_life/FXWholeLife_JP_SEC")
model.Projection[14].result_cf()     # point 15, the table's fifteenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `FXWholeLife_JP_S`'s takes a `point_id`: `Projection[14]` is point 15, and its
`point_id()` says so. `result_cf()` has `FXWholeLife_JP_S`'s columns — `pols_if`,
`premiums`, `claims_death`, `claims_lapse`, `conversions`, `claim_expenses`, `expenses`,
`commissions`, `net_cf`, the yen translation `net_cf_jpy` and `fx_spread_jpy`, and the
end-of-month `av_pp` and `cv_pp` — with one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`FXWholeLife_JP_S`'s columns, with `pols_new_biz`, the policies issued in the month,
second. `result_av()` keeps the per-policy fund and the values between it and the
解約返戻金, on the same rows.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "gaika-date shushin hoken", its options are
named in English, the 自動振替貸付 "APL", and amounts are in USD, the yen columns in JPY.

The runner is `Endowment_JP_SEC`'s, and `--build DIR` runs a build made elsewhere (*The
compiled model*). The tool goes with the library, into lifelib and into a
`lifelib.create()` copy, so `--cython` builds there as here.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the end of cover, the end of the terminal age.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`, the lapse table's key, and `age(t) = issue_age() + duration_mth(t) // 12`, the
  mortality table's. `end_mth()` is `FXWholeLife_JP_S`'s frame from issue on that clock,
  `12 (ω − x + 1)`, where `ω` is the sex's terminal age, the first whose rate is 1, 109
  male and 113 female; its last twelve months are the terminal age, in whose first every
  policy dies. The closed form needs no chain of calls.

The fund, `av_pp(t)`, its 予定利率 benchmark, `av0_pp(t)`, and the surrender value,
`cv_pp(t)`, keep `FXWholeLife_JP_S`'s **time-point** reading: the value at time `t`, the
start of month `t`, before the month's premium, so the value at `t = proj_len()` is the
closing value of the frame's last month, which `result_cf()` publishes.

Point 9 is the anchor cell in force 125 months. At `t = 0` it is in policy year 11, the
insured at attained age 50; its frame has 715 rows, `t = 0 … 714`, and `FXWholeLife_JP_S`
projects the same months as its rows 125 to 839. It pays its premium at `t = 0` to 114, to
払込満了 at policy month 240. Point 28 is the path point to be issued 13 months after the
valuation date: `duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0
to 12 are zeros, and its frame has 913 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age and the lapse table by policy year; the 契約初期費用's step, at policy month 24 on the LEVEL shape and on the single premium on the SINGLE; the premium term and 払込満了, 終身払 paying to the end of cover; the 自動振替貸付's window; the 特別積立金 at the tenth and twentieth anniversaries; the 解約控除, stepping down each anniversary to policy month 119; the 市場価格調整's place in its 積立利率適用期間, 0 at each 積立利率計算基準日; the 低解約返戻金 ramp in the four years before 払込満了; the 目標値's one-year dead zone; the renewal commission from policy month 12 to 払込満了 and the trail for seven years; the end of cover | expense inflation, `inflation_factor(t) = 1.01^(t // 12)`; the FX path, `fx_rate(t)`; `apl_int_rate`, applied to the advance from the valuation date on; the declared rate, the floor and the rate move, held flat |

Expense inflation runs on `t`, stepping on each anniversary of the valuation date, so the
maintenance charge is in valuation-date dollars, for every point alike. Acquisition, $300
per policy issued, and the initial commission, 90% of a year's premium on the LEVEL shape
and 5.5% of the single premium on the SINGLE, are charged in the issue month and not
inflated, as in `basiclife/BasicTerm_SE`. The APL's loan rate is an assumption from the
valuation date on: an advance carried in grows at it from then, and the growth before is
history.

The FX path moves to the valuation clock too (D7, D8). `FXWholeLife_JP_S` reads its one
path, `fx_path_table.csv`, by policy year from issue, a step a year. This model reads
`fx_path_sec.csv` by month from the valuation date, a step function, its last level
carried forward, each point on the path naming its own copy in `fx_path_id`: the twins read
`FXWholeLife_JP_S`'s path, policy year `y` at month `12 (y − 1)`, as `strengthening`; a
point restated at month `d` a copy re-based by `d`, `strengthening-M125`; and one issued
`k` months on a copy re-based by `−k`, `strengthening-F13`, which holds no level before
its issue month. So the two models agree on the rate of exchange in every month, and the
yen columns of a point in force translate its dollars at the rate its own month reads.
`fx_ttm` stays each point's flat TTM where the path is off; every point ships ¥159.43.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints. `Projection` takes a point's
position in the table, from 0, and not its `point_id`, which the table's index holds from
1 (above), so the loop runs over the positions of the rows:

```python
import pandas as pd
points = range(len(model.Data.model_point_table()))
frames = [model.Projection[i].result_cf() for i in points]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`FXWholeLife_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the paying count already in force at the valuation date, 0
for new business, and `model_point()`, a row of another table; and `result_pols()`, which
gains `pols_new_biz`. `FXWholeLife_JP_S` charges acquisition and the initial commission on
the count in force at `t = 0`, which on such a point is the count issued, so the two agree
at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `FXWholeLife_JP_S`'s
columns, its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s
names, six columns of opening state and the point's path, beside `fx_path_sec.csv`, the
paths. Each state is measured at the **valuation instant**, the start of month 0, before
any month-0 event. An event that falls at the valuation date itself is month 0's, the
projection's first, made at the References and the tables of the valuation date, as it is
on a policy issued then, and is not history (USLIB-SEC-PLAN.md D6, precised at its M7): on
a point valued on its tenth or twentieth anniversary, that anniversary's 特別積立金 is month
0's first event, made at today's rate on the fund and its benchmark carried in. Each column
is what the policy has had, never re-derived from a Reference or a table, which is an
assumption from the valuation date on, so that an assumption changed there reaches back
over no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0; for any other, its issue month | the paying policies in force at the valuation date, for a point already in force, the 自動振替貸付 cohort apart; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `pols_if_apl_init` | policies, 0 or more | the start of month 0 | the 自動振替貸付 cohort: the policies in force whose premiums the APL advances, `FXWholeLife_JP_S`'s `pols_if_apl`; 0 without the APL |
| `loan_pp_init` | US dollars a policy of the cohort, 0 or more | the start of month 0 | the cohort's average advance, every premium advanced and its interest to the valuation date, `FXWholeLife_JP_S`'s `loan_pp`: count-free, so that `loan_total` opens at its product with the cohort |
| `av_pp_init` | US dollars a policy, 0 or more | the start of month 0, before the month's premium and any 特別積立金 due then | the 積立金, `FXWholeLife_JP_S`'s `av_pp_bef_sr` |
| `av0_pp_init` | US dollars a policy, 0 or more | the same | the 予定利率 benchmark the 増加死亡保険金額 and the 特別積立金 are measured against, `FXWholeLife_JP_S`'s `av0_pp` |
| `idb_pp_init` | US dollars a policy, 0 or more | the end of the month before | the 増加死亡保険金額 the ratchet holds, its running maximum, `FXWholeLife_JP_S`'s `idb_pp(d − 1)`; 0 on the SINGLE shape and without the ratchet |
| `premium_jpy0_init` | yen, 0 or more | issue | the yen paid for the single premium at the issue date's TTM and spread, the base of the 目標額 and of the dynamic surrender; 0 on the LEVEL shape |
| `fx_path_id` | text | — | the path of `fx_path_sec.csv` a point with `fx_path` reads; blank on any other |

The two strands are the APL's whole state: a paying policy has had no premium advanced, and
the cohort's advances are one aggregate, so no companion table is needed. What the contract
fixed at issue and the clock gives is derived, and carries no column: the 契約初期費用 rate
in force, the 解約控除, the 市場価格調整's place in its period, the 低解約返戻金 step, the
dead zone, the commission windows, the top-up dates and the prospective benchmark
`av0_pro_pp`. `credit_rate`, `guar_floor` and `mva_delta` keep `FXWholeLife_JP_S`'s names,
the declared rate in force, the floor fixed at issue and the rate move since the rate was
set, as at the valuation date. A point in force has not converted.

The model reads every column of `model_point_table_sec.csv` but four, `policy_id` and the
three that record where the generator took each shipped row from, `row_kind`,
`source_policy_id` and `source_mth`: no cell or check reads them, and an administration
extract need not carry the generator's three. `run_sec.py`'s report reads those three where
the table has `row_kind`, to name the row of `FXWholeLife_JP_S`'s table each point was taken
from, and leaves that out where the table has none; a table with `row_kind` but without
either of the other two meets `KeyError` there. The report names each point by its
`policy_id`, and meets `KeyError` on a table without the column. The model reads every
column of `fx_path_sec.csv` but one, `provenance`: no cell or check reads it, nor does the
report. It is the citation `FXWholeLife_JP_S`'s `fx_path_table.csv` gives each level, which
the generator copies to each path.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the columns a formula or a check reads,
`point_id` among them; a `point_id` twice; a count that is not a number, zero or more; a
`duration_mth` that is not a whole number of months below `2**53` in size, or that issues a
policy more than `future_horizon_mth` months after the valuation date; a flag, `low_cv`,
`idb_ratchet`, `target_on`, `dyn_lapse`, `apl_on`, `yen_in`, `yen_out` or `fx_path`, that is
not True or False, 1 or 0, since `FXWholeLife_JP_S` reads each with `bool`, and `bool` of a
blank is True; a `shape`, a `sex`, a `currency`, an `idb_basis` or a `target_action` it does
not know, an AUD point among them, which `FXWholeLife_JP_S` projects as if it were USD; an
issue age, a premium term or a 積立利率適用期間 that is not a whole number, 0 or more; a sum
assured of 0 or less; on the LEVEL shape a monthly premium of 0 or less or a single
premium, and on the SINGLE shape a single premium of 0 or less, a monthly premium or a
premium term other than 1; each election off the shape that writes it, the target and the
dynamic surrender on the SINGLE shape alone and the APL on the LEVEL shape alone; the
低解約返戻金特則 on a 終身払 point, which has no 払込満了 to release it at; a target without
an action; a declared rate or a floor that is not a finite number, 0 or more, or a declared
rate below the floor; a rate move that is not finite; a 積立利率適用期間 on the LEVEL shape,
or none on the SINGLE; a target multiple, a TTM, a spread or a mortality factor that is not
a finite number in its range, a blank mortality factor among them, which
`FXWholeLife_JP_S` reads as certain death; a point on the FX path whose `fx_path_id` names
no path; and an opening state that is not a finite number, 0 or more, a state on a point
not yet in force, an APL state on a point without the APL, an advance without a cohort, an
uplift on the SINGLE shape or without the ratchet, a yen premium on the LEVEL shape, and
none on a SINGLE point in force. Each assumption table is checked before a value of it is
read: the mortality table's ages whole, below `2**53` in size, and one row an age, from its
first to its last, for each sex, each with a terminal age; the lapse table's policy years
whole, below `2**53` in size, and one row a year from 1, for each shape, a gap in either
named from the keys the table holds, so that a key far past the others is named at once;
each charge once for each shape, in its range; the paths' months whole, 0 or more and below
`2**53`, once each in a path; and every rate a number in its range, each fault named by its
lines.

`proj_len()` refuses what depends on the projection's References or on the product's
rules, which `Data` cannot read, naming the point:

- on every point, first, a Reference any point reads, every point or some, that is not a
  finite number: a bound of the contract, `issue_age_min_level` and the rest, which must
  also be whole, since they print in the refusals as whole numbers; a tolerance,
  `roll_fwd_tol`; the dead zone, `target_dead_zone_mths`; the dynamic surrender's
  `dyn_lapse_beta`, `dyn_lapse_floor` and `dyn_lapse_cap`, whose clamp would read a cap or
  a floor of NaN as none; the APL's `apl_nonpay_share`, `apl_int_rate` and
  `apl_int_rate_max`; the commission rates, `comm_init_rate` and `comm_renewal_rate`,
  which the LEVEL shape alone reads, and `comm_init_single_rate` and `comm_trail_rate`,
  which the SINGLE shape alone reads, so that an extract of the other shape would take a
  rate that is not finite without a word; and the commission windows,
  `comm_renewal_start` and `comm_trail_years`. A value one point refuses every point
  refuses, a point that does not read it among them (JPLIB-SEC-PLAN.md §4). The three
  expenses and the expense inflation are not refused: an expense reaches every point, and
  the inflation every point whose frame reaches the valuation date's first anniversary,
  and a value that is not finite fails the cash flow statement's check wherever it
  reaches;
- a point the contract does not issue: an issue age outside `issue_age_min_level` to
  `issue_age_max_level`, 6 to 80, on the LEVEL shape, or outside `issue_age_min_single` to
  `issue_age_max_single`, 0 to 90, on the SINGLE; and a 積立利率適用期間 outside
  `rate_period_y_min` to `rate_period_y_max`, 15 years, the one period whose 市場価格調整
  table is published. `FXWholeLife_JP_S` projects each;
- a terminal age past `omega_age_max`, 113, the last age the compiled model's caches are
  sized for, or below the issue age; a cover that reads `mort_table.csv` below its first
  age, 18; and a premium term past the end of cover;
- a point whose cover ended at or before the valuation date;
- a Reference off its range, on the points that read it: the dead zone a whole number of
  months, 0 or more, on the target points; `dyn_lapse_floor` from 0 to `dyn_lapse_cap` on
  the dynamic surrender's; `apl_nonpay_share` from 0 to 1, and `apl_int_rate` from 0 to
  `apl_int_rate_max`, the 年8% the 約款 caps it at, on the APL points; the renewal
  commission's start a whole number of months on the LEVEL shape, and the trail's years a
  whole number on the SINGLE;
- a 市場価格調整 with no real value: on the SINGLE shape with a period longer than a year,
  the factor's base, `1 + (mva_delta + mva_spread) / (1 + mva_base_rate)`, at or below 0,
  which `FXWholeLife_JP_S` takes to a fractional power;
- a path that opens after the point's first month on the books, which would leave
  `fx_rate` nothing to read there; and a path whose level moves past `Data.read_last_mth`,
  the last month the paths are held to, at or before the month after the frame, which
  `fx_rate` would read at `read_last_mth` without a word. No shipped path moves past it,
  and the refusal holds a smaller `read_last_mth`, or a longer horizon set without it, to
  the frames whose numbers it does not move;
- a history the contract does not give: an APL advance above the premiums due from policy
  month 2 to the month before the valuation date, each advanced and compounded at
  `apl_int_rate_max`, to a cent, the most any month's interception and any rate the 約款
  allows can have advanced; on the SINGLE shape, a benchmark that is not the single premium
  net of the 契約初期費用 rolled up at the floor over the months in force, to a cent, which
  the shape's benchmark, charged no maintenance and no cost of insurance, is; and a target
  point whose yen surrender value meets the 目標額 at the valuation instant, past the dead
  zone, which `FXWholeLife_JP_S` converts, or surrenders, in the month before.

No bound tied to the surrender value holds of the advance: `FXWholeLife_JP_S`'s own APL
cohort borrows past its value from policy month 10 on point 6 (*S's own defects*, below),
and the value at each advance is not carried, so the bound is the premiums the cohort can
have had advanced. They start at policy month 2: the fund is 0 at issue, so the surrender
value at policy month 0 covers no premium, nothing is intercepted then, the cohort is
empty at policy month 1, and the first premium any cohort owes is policy month 2's. The
rate the advance grew at before the valuation date is history, and is checked only
against the ceiling.

## The model points

No row of `model_point_table_sec.csv` or `fx_path_sec.csv` is typed by hand. Every one is
generated from `FXWholeLife_JP_S` and its tables by `tests/jp_sec_support.py`, from the
`FXWholeLife_JP_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare,
so an edit to an `FXWholeLife_JP_S` row or path reaches them or fails the suite. In the
source repository, `python tools/gen_sec_points.py FXWholeLife_JP_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 8 | twin | S points 1 to 8 | issued at `t = 0`: `FXWholeLife_JP_S`'s eight points, its two shapes and its modules |
| 9 | derived | S point 1 at S month 125 | the anchor cell mid-year in its eleventh policy year |
| 10 | derived | S point 1 at S month 740 | the anchor cell past 払込満了, its fund past the sum assured |
| 11 | derived | S point 2 at S month 228 | the 低解約返戻金 point in its last year before 払込満了, its value 0.925 of the fund |
| 12 | derived | S point 2 at S month 657 | the 低解約返戻金 point at 94, its fund all but spent on the cost of insurance |
| 13 | derived | S point 5 at S month 120 | the 終身払 point on its tenth anniversary: the 特別積立金 at `t = 0`, its uplift of $277.95 carried |
| 14 | derived | S point 5 at S month 240 | the 終身払 point on its twentieth: the second 特別積立金 at `t = 0`, $1,495.27 carried |
| 15 | derived | S point 6 at S month 5 | the APL point mid-interception: 0.004042 policies on the APL, $280.93 advanced |
| 16 | derived | S point 6 at S month 10 | the APL point, its advance of $2,256.35 past the surrender value |
| 17 | derived | S point 6 at S month 241 | the APL point past 払込満了, its cohort carried with $173,307.38 advanced |
| 18 | derived | S point 7 at S month 125 | the path point mid-year, on its path re-based by 125 |
| 19 | derived | S point 7 at S month 300 | the path point at 払込満了 |
| 20 | derived | S point 7 at S month 876 | the path point in the first month its mortality is capped, at 108 |
| 21 | derived | S point 3 at S month 24 | the converting target point in its third year, ¥15,993,000 paid at issue |
| 22 | derived | S point 3 at S month 51 | the converting target point the month before its hit: converting at `t = 0` |
| 23 | derived | S point 4 at S month 32 | the surrendering target point the month before its hit, the dynamic surrender on |
| 24 | derived | S point 8 at S month 84 | the SINGLE point without a target as its trail commission ends |
| 25 | derived | S point 8 at S month 180 | the SINGLE point on its 積立利率計算基準日 |
| 26 | derived | S point 8 at S month 361 | the month after its second |
| 27 | derived | S point 8 at S month 396 | the SINGLE point at its terminal age: a frame of 12 rows, every policy dying at `t = 0` |
| 28 | future | S point 7, 13 months on | to be issued at `t = 13`, on its path re-based by −13 |

A derived row's `policy_count` is the paying count `FXWholeLife_JP_S` carries into that
month, its `pols_payer(d)`, its `pols_if_apl_init` the cohort, `pols_if_apl(d)`, and its
state what S carries there, so the row continues the S projection from there: point 9
opens with 0.541780 policies. Its `policy_id` is the S row's with the month appended,
`FXWL-JP-0001-M125`, and a future row's carries the months to issue, `FXWL-JP-0007-F13`.
Row `t` of a generated point is month `t + source_mth` of its S point.

## Counts and timings

`pols_if_init()` is the paying count in force at the valuation date: `policy_count` for a
point already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue
month, the month with `duration_mth(t) = 0`, and 0 in every other. Two strands carry the
count, as in `FXWholeLife_JP_S`: the paying strand, `pols_payer(t)`, which new business
joins, and the 自動振替貸付 cohort, `pols_if_apl(t)`, which opens at `t_entry()` from
`pols_if_apl_init()`, and which a premium the APL intercepts joins in the month after.
`pols_if(t)` is their sum. `pols_if_at(t, timing)` keeps `FXWholeLife_JP_S`'s three timings
and adds `basiclife/BasicTerm_SE`'s `BEF_NB`, each an int code named as
`FXWholeLife_JP_S`'s text (*The compiled model*):

- `BEF_NB`, 0, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init() + pols_if_apl_init()` at `t_entry()`; carried into `t = proj_len()`,
  where it is the survivors of the terminal age, 0, as `FXWholeLife_JP_S`'s
  `pols_if(proj_len())` is;
- `BEF_DECR`, 1, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, 2, after the month's deaths, before its surrenders;
- `AFT_DECR`, 3, the end of the month, after the surrenders and any conversion or
  surrender on the target.

Any other timing raises, the fund's five among them, and so does a kind of claim other than
`DEATH` and `LAPSE`, 0 and 1, and their total, `ALL`, 2. The fund's timings in
`av_pp_at(t, timing)` follow the count's, `BEF_PREM` 4 to `AFT_INT` 8, one family of codes.
Each strand carried into month `t` is month `t − 1`'s taken through the month's decrements
in one product, in `FXWholeLife_JP_S`'s order, so each chain from month `t` back to
`t_entry()` is one cell a month. The fund is too: `av_pp(t)` rolls `av_pp(t − 1)` through
the month's premium, charges and credit in one cell, where `FXWholeLife_JP_S`'s runs five
cells a month, through `av_pp_bef_sr` and three timings of `av_pp_at`. The prospective
benchmark, `av0_pro_pp(t)`, which `FXWholeLife_JP_S` recurses backward from the end of
cover, is one loop in one cell, the same products in the same order. On a model just read,
at the longest frame `proj_len()` admits, 1,416 months on the LEVEL shape and 1,488 on the
SINGLE, issued to a woman at the youngest age each writes, 120 months on, read on a
mortality table carried down to age 0, a cold `net_cf` in the last month runs 11 cells
deeper than one a month back to `t_entry()` on the LEVEL shape, 1,306 deep, and 8 on the
SINGLE, 1,375 deep; the count before new business 11 and 7, and each strand and the fund
at most 9 deeper (*The compiled model*). `FXWholeLife_JP_S`'s cold `net_cf` runs 5,762
deep over 1,152 months from issue at 18, and 6,907 on the prospective basis
(JPLIB-SEC-PLAN.md §6.5).

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB)
    = pols_death(t) + pols_lapse(t) + pols_target(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left. The checks' tolerances scale with the count on the books, `max(policy_count()
+ pols_if_apl_init(), 1)`, where `FXWholeLife_JP_S`'s are a policy's, so that the yen
ledger's check, which `FXWholeLife_JP_S` fails on point 4 at 10⁸ policies, closes at 10¹⁰.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `FXWholeLife_JP_S`'s own
frame from issue on the policy clock, and outside it, before issue and from the end of
cover on, every flow is zero. No count evaluates a decrement rate there, and no table is
read at an attained age or a policy year the policy does not have.

## Departures from FXWholeLife_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
balance that ran back to issue starts from the opening state, and each recursion opens at
`t_entry()`. Thirteen cells of `Projection` are new with running in force, and three of
`Data`; nine more of `Projection` with compiling, `point_id`, the decodes `shape_code`,
`is_single`, `sex_code`, `is_prospective`, `is_convert`, `is_surrender` and
`fx_path_code`, and `pols_exit_total`, and the vectors, arrays and extents of `Data` (*The
compiled model*). None of `FXWholeLife_JP_S`'s is dropped. The twin identity compares
every cell the two share on the twins of `FXWholeLife_JP_S`'s points.

| Cells | `FXWholeLife_JP_S` | `FXWholeLife_JP_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`, `prem_months_eff`; `end_mth`, `duration_mth`, `duration_mth_init`, `t_entry`, `is_active`, new | `12 (ω − x + 1)`, from issue; 終身払 paying for `proj_len()` | `end_mth() − duration_mth_init()`, from the valuation date, raising on a Reference not finite or off its range, outside the contract's issue ages and period, on a terminal age past the bound or a cover the mortality table does not reach, past cover, on an MVA without a real value, a path opening late or read past `Data.read_last_mth` where its level moves, and a history the contract does not give; 終身払 paying for `end_mth()` | The frame starts at the valuation date |
| `pols_payer`, `pols_if_apl`, `loan_total`, `pols_if_at`, `pols_if_init`; `policy_count`, `pols_new_biz`, `pols_if_apl_init`, `loan_pp_init`, new | from `pols_if_init` and 0 at `t = 0` | one cell a month from `t_entry()`, reading the month before; `pols_if_init()` the paying count in force; `BEF_NB` carried into `proj_len()` | Policies in force at the valuation date open both strands; new business joins the paying one in its issue month |
| `av_pp`, `av_pp_bef_sr`, `av0_pp`, `idb_pp`; `av_pp_init`, `av0_pp_init`, `idb_pp_init`, new | from 0 at issue, today's tables charged since; `av_pp` five cells a month | from the state carried, at `t_entry()`; `av_pp` one cell a month | The fund, the benchmark and the ratchet's maximum are history (K14); no chain five cells a month (F7) |
| `av0_pro_pp` | a recursion through `t + 1` from the end of cover | a loop in one cell, the same products in the same order; 0 before issue | No chain of calls a frame deep under the first value read (R2) |
| `charge_coi` | the monthly rate read in every month of the frame | 0 before issue, before the rate is read | No rate is read at a month the policy does not have (R1) |
| `premium_jpy0`; `premium_jpy0_init`, new | the single premium at `fx_rate(0)` and the spread | read on a point in force; at `fx_rate(t_entry())` on new business | The yen paid at issue is history (K14) |
| `fx_rate` | `fx_path_table.csv` by policy year | `fx_path_sec.csv` by valuation month, the point's own path, held to `Data.read_last_mth`, the last month a frame reads; 0 before issue | The path is an input on the valuation clock (D7, D8); a row past the last month a frame reads is held in no array (*The compiled model*) |
| `inflation_factor`, `mva_rate` | `(1 + π)^(t // 12)` from issue; the 市場価格調整's power | `(1 + π)^(t // 12)` from the valuation date; each power Python's own where it is infinite from a finite base | Unit costs in valuation-date dollars; past the largest float Python raises where C gives an infinity (USLIB-SEC-PLAN.md M22) |
| `prem_charge_rate`, `prem_due_pp`, `apl_intercept`, `special_reserve_pp`, `surr_charge_rate`, `mva_rem`, `mva_rate`, `low_cv_rate`, `target_hit` | `t < 24`, `t >= n`, `t == 120`, `t // 12`, `t % 180`, `n − t`, `t < 12` | the same tests of `duration_mth(t)` | Each event falls in a policy month (R1a) |
| `expenses`, `commissions` | acquisition and the initial commissions on `pols_if(t)` at `t = 0`; the trail to `t < 84`, the renewal at `12 ≤ t < n` | on `pols_new_biz(t)`; the windows on `duration_mth(t)` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated |
| `target_month` | a scan from `target_dead_zone_mths` | a scan from `t_entry()`, `target_hit` testing the dead zone on the policy clock | A point in force may be past its dead zone at `t = 0` |
| `coi_rate`, `lapse_rate_base`, `lapse_dyn_factor`, `prem_charge_rate`, `prem_due_pp`, `pols_*`, `premiums`, `claims`, `conversions`, `claim_expenses`, `expenses`, `commissions`, `check_cv_ledger_resid` | `t >= proj_len()`; unguarded before issue | zero outside cover, before any table or rate is read; the dynamic factor 1 | Before issue S reads the tables at ages and policy years the policy does not have, raising at some cells and wrong without a word at others (JPLIB-SEC-PLAN.md §6.5) |
| `omega_age`, `lapse_rate_base`, `charge_param`, `fx_path_table`, `model_point_table`; `Data`'s `mort_age_first`, `lapse_last_year`, `charge_item_count`, new | the tables read as they stand | each table checked by `Data` before a value of it is read | A blank rate is NaN, a key gapped or repeated a `KeyError` only where a projection reaches it, a blank flag True to `bool` |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_pols_roll_fwd`, `check_cv_ledger`, `check_net_cf`, `check_fx_ledger` | tolerances a policy's; the decrements' total against `pols_if_init()`; the yen ledger at `fx_rate(0)` | the same times `max(policy_count() + pols_if_apl_init(), 1)`; the total against the count on the books; the yen ledger at `fx_rate(t_entry())` | The residuals are rounding on that many policies (H9) |
| `charge_coi`, `av0_pp`, `benefit_pp`, `idb_pp`, `special_reserve_pp`, `surr_charge_rate`, `claims`, `lapse_dyn_factor` | each floor `max(0.0, x)`, the death benefit `max(av, cv)`, the ratchet `max(prev, raw)`, the clamp `min(cap, max(floor, v))` | `FXWholeLife_JP_S`'s operands in its order where the value is a number, and the value itself where it is NaN | A NaN reaches the checks, where `max(0.0, NaN)` is 0; the order moves no number (JPLIB-SEC-PLAN.md §4, M11) |
| `apl_intercept`, `target_hit` | a comparison | the comparison's `bool` | The cell's value is the bool in both engines |
| `claims`, `pols_if_at`, `av_pp_at` | a timing a cell does not take refused in every month, `"invalid timing: " + str(timing)`; any kind 0.0 from `proj_len()` on, and a kind `claims` does not take refused before then, `"invalid kind: " + str(kind)` | `"invalid timing"` and `"invalid kind"`, each in every month, a kind refused before the guard of cover | A message is one constant, formatted in no cell (UKLIB-SEC-PLAN.md K12); a kind is refused in every month, as `WholeLife_JP_SEC` refuses one since its C step (M4) |
| `pols_if_at`, `av_pp_at`, `claims` | the timings and kinds as text; `claims(t, kind=None)`, the two kinds' total | int codes: `BEF_NB` 0 to `AFT_DECR` 3 and `BEF_PREM` 4 to `AFT_INT` 8, one family, and `DEATH` 0, `LAPSE` 1 and their total `ALL` 2 | A string and a default do not compile (*The compiled model*); the twin identity compares `FXWholeLife_JP_S`'s `claims(t)` with `claims(t, ALL)` |
| `check_pols_roll_fwd`; `pols_exit_total`, new | the frame's exits totalled with `sum` | `pols_exit_total()`: the same exits in the same order, compensated as `sum` compensates from Python 3.12 | A compiled cell cannot call `sum` (*The compiled model*) |
| `shape`, `sex`, `currency`, `idb_basis`, `target_action`; `shape_code`, `is_single`, `sex_code`, `is_prospective`, `is_convert`, `is_surrender`, `fx_path_code`, `point_id`, new | the text, compared where a formula meets it; `fx_path_id` matched in the path table | labels, which no formula reads, beside `Data`'s decode of each a formula needs: the shape's row, LEVEL 0 and SINGLE 1, and the flag `is_single`; the sex's row, M 0 and F 1; a flag for the prospective basis, and one for each action on a target hit; the path's row of the paths; and `point_id()`, the row's label, which every refusal names | A C cell holds no text (USLIB-SEC-PLAN.md R17); `Projection` takes `idx` |
| `coi_rate`, `omega_age`, `lapse_rate_base`, `low_cv_rate`, `fx_rate`, `prem_charge_rate`, `maint_rate`, `coi_charged`, `special_reserve_pp`, `surr_charge_rate`, `mva_rate`, `proj_len` | the tables read through pandas each call, each charge by `charge_param(item)` | `Data`'s arrays read by element: the mortality table by sex and age, each sex's terminal age by its row, the lapse table by shape and policy year, each charge a vector by shape, the 低解約返戻金 steps by shape and years, the path by path and month; a read below the mortality table or before the path's first month refused naming the point | A cell is C when it reads numbers alone (USLIB-SEC-PLAN.md R13, R14); `charge_param` stays, an engine cell no compiled cell calls |
| `lapse_dyn_factor` | the yen value over the yen paid at issue | the same, the divisor checked first, raising Python's `ZeroDivisionError` | A compiled division by zero says `float division` (*What it refuses*) |
| `result_pols` | — | `pols_new_biz` added; the rates asked in cover alone, 0 outside it | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

`FXWholeLife_JP_S`'s own defects are kept rather than fixed, so that the twin identity and
the splice hold without exemptions (JPLIB-SEC-PLAN.md §6.5, *S's own defects met*): the
APL cohort keeps borrowing once its net surrender value no longer covers the premium, its
advance past the value from policy month 10 on point 6, where the contract would lapse
it; the declared rate and the rate move stay flat across each 積立利率計算基準日; the dynamic
surrender converts the value at the TTM less the spread whether or not the 円支払特約 is
attached, where the target reads it; and the SINGLE shape's 契約初期費用 is 4.5% at every
age. A blank flag, an AUD point, a fractional issue age, a blank mortality factor and a
declared rate below its floor, each of which `FXWholeLife_JP_S` projects without a word,
are refused here by `Data`, `FXWholeLife_JP_S` left as it is.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (JPLIB-SEC-PLAN.md J2, M8). Compiling
changed how each cell reads its inputs and spells its codes, and no number: what its
reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-12 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points, on the Reference edges its tests set and on
the full splice grid, 10,663,831 of them, every code of each cell among them, was this
one's, bit for bit, when the change was made, the nine cells added aside. At a Reference or
a table `proj_len()` refuses, each cell called on its own, past the frame's check, gives
what it gave before, but for a read below the mortality table or before a path's first
month, which `coi_rate`, `fx_rate` and each cell that opens on them now refuse by name,
where `FXWholeLife_JP_S`'s lookups raised `KeyError` and `IndexError` (*What it refuses*,
below). Cell by cell, at every argument a full modelx sweep evaluates and at every code,
the compiled model computes what modelx computes, bit for bit, on the committed points, on
the points of the splice grid, which take the branches they do not, at the contract's
longest covers, where the cap on mortality binds, on the rows the history tests build under
the References they set, on keys written as floats and on assumption tables longer than the
contract. The compile tests hold it so on x86-64, and to 1e-12 relative elsewhere, where no
run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py fx_whole_life                           # in place, beside the model
python build_sec_cy.py fx_whole_life --out /tmp/fx_whole_life  # elsewhere, with the CSVs
```

The tool exports the model to `FXWholeLife_JP_SEC_nomx/`, the Python package modelx's
`export` writes, which runs without modelx. It copies the CSVs beside the export when it
builds anywhere but here, because the package reads the CSVs of the directory that holds it.
It then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `FXWholeLife_JP_SEC_nomx_cy/`, whose spaces are C
extension types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/fx_whole_life")        # the directory holding the build
from FXWholeLife_JP_SEC_nomx_cy import mx_model as model
model.Projection[14].result_cf()                    # point 15, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about a minute and three quarters with gcc, 101 s here, and needs
modelx-cython, which needs a C compiler, so the models do not require it: `pip install
modelx-cython`, or `pip install -r requirements-cython.txt` in the source repository, which
pins the release the compile tests run. `run_sec.py --cython` builds in place when it finds
no build, or one older than the model, the sample, the spec or the tool, and `--build DIR`
runs a build made with `--out DIR`. Nothing a build writes is committed. All of it derives
from committed files, and an extension module is built for one operating system, processor
and Python (`_mx_classes.cpython-313-x86_64-linux-gnu.so` here); in place, `.gitignore`
covers all of it. The tool is the library's own, so lifelib and a `lifelib.create()` copy
build as the source repository does.

### What compiling changed, and why

A compiled cell is fast when its body is C, and types alone do not make it so: a cell
whose body still looks a value up in a DataFrame or compares text runs Python under its C
declaration. So each input now reaches a cell as a number, as uslib's `Term_US_SEC` was
taught first (USLIB-SEC-PLAN.md R1 to R17), uklib's `Term_UK_SEC` after it, and jplib's
`Term_JP_SEC`, `IncomeTerm_JP_SEC`, `Medical_JP_SEC`, `WholeLife_JP_SEC`,
`Endowment_JP_SEC` and `Cancer_JP_SEC` before this model:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[14]` is point 15, and `point_id()` returns the
  label, which every refusal names, and which no other cell reads. The position is what
  indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `issue_age()` is `int(data.issue_age()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The columns of opening state are vectors
  too: the APL cohort's count and its advance, the fund, its benchmark, the ratchet's
  maximum and the yen paid at issue; and so is the 目標値, `target_g`, NaN where the file
  leaves it blank on a point without the rider, as `FXWholeLife_JP_S` reads it, a C double
  that no formula reads but on a point with the rider.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the shape into the row of the lapse
  table and of the charge vectors it selects, `shape_code`, LEVEL 0 and SINGLE 1, beside
  the flag `is_single`; the sex into the row of the mortality table, `sex_code`, M 0 and
  F 1; the uplift's basis into a flag, `is_prospective`; the election on a target hit into
  two, `is_convert` and `is_surrender`; the path a point names into its row of the paths,
  `fx_path_code`, −1 on a point off the path, which names none; and each module flag into
  an int. `currency` stays a label, which no formula reads, `Data` refusing any currency
  but USD. Each decodes as `FXWholeLife_JP_S` reads the column, which a test holds on every
  value a column can hold, and what it cannot hold it refuses (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from its first age, `mort_age_first`, so that the index is the age
  less the first, to the larger terminal age, 96 wide as shipped, beside each sex's
  terminal age, `mort_age_omega`, the first age at which the rate is 1, as
  `FXWholeLife_JP_S` finds it: sized by the table's own ages, which `Data` holds to one
  row an age, it pads nothing below the first, so that a table moved whole to far ages is
  no wider (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*). The lapse table is
  `lapse_table_array`, by shape and policy year, padded at year 0, beside its last year,
  `lapse_last_year`. Each of the charge table's thirteen items is a vector by shape,
  `maint_rate` and `surr_charge_months` among them, and its four 低解約返戻金 steps, which
  `FXWholeLife_JP_S` reads by a key it formats, `low_cv_%d`, are `low_cv_array`, by shape
  and the premium-paying years left, padded at 0. The FX paths are `fx_path_array`, by
  path and month from the valuation date, each level carried forward to the last month any
  frame reads, `fx_path_last`, which is `Data`'s int Reference `read_last_mth`, 1,489, the
  last `t` (*The sample and the spec*, below), beside each path's first, `fx_path_first`.
  A row past it is held in no array, as `FIA_US_SEC` holds its index paths to
  `scenario_last_mth()`, though `Data` checks it with the others, so that no row, however
  far its month, widens the array; `fx_path_beyond` holds, for each path, the first month
  past it at which the level moves, or −1, and `proj_len()` refuses a point whose frame
  would read that move (*What it refuses*, below). The padding holds NaN, and nothing
  reads it: the one cell that reads each array checks its key against the array's extent
  first, `coi_rate` refusing an age below the mortality table, and `fx_rate` a month
  before the path's first, by name, where `FXWholeLife_JP_S`'s lookups raised `KeyError`
  and `IndexError`; cover ends with the sex's terminal age; the policy year is held at the
  lapse table's last above, as `FXWholeLife_JP_S` holds it, and the month at
  `read_last_mth`; and the steps are read in cover alone, at one to four years left,
  `min(years, 4)`.
- **Codes.** A timing or a kind, which `FXWholeLife_JP_S` spells as text, is an int
  Reference named as the text: the count's timings, `BEF_NB = 0`, `BEF_DECR = 1`,
  `BEF_LAPSE = 2` and `AFT_DECR = 3`, in the order of their instants within the month, and
  the fund's after them, `BEF_PREM = 4` to `AFT_INT = 8`, in its processing order, one
  family; and `DEATH = 0` and `LAPSE = 1`, in `result_cf()`'s order. A call reads as
  before, less the quotes: `pols_if_at(t, BEF_DECR)`, `av_pp_at(t, AFT_PREM)`. A string
  argument would give the cell a dictionary for a cache, where a code indexes a C array, so
  codes are numbered from 0 without a gap, and the two families of timings are one, so
  that the count's and the fund's caches share one width (*The sample and the spec*,
  below).
- **The claims' total, a code of its own.** `FXWholeLife_JP_S` totals the two kinds as
  `claims(t)`, its `kind` defaulted to `None`: `claims(t, "DEATH") + claims(t, "LAPSE")`,
  one addition. A default compiles as a keyword parameter the typing guard refuses, and
  `None` is no C integer, so the total is `claims(t, ALL)`, `ALL = 2`, the same addition,
  and `net_cf` reads it. It is `FXWholeLife_JP_S`'s float on any Python, which a test
  holds by `float.hex` on every committed point, in every month where none, one and two
  kinds are paid, and on every twin.
- **The sum, written out.** `check_pols_roll_fwd`, as `FXWholeLife_JP_S` writes it, totals
  the frame's exits with Python's `sum`, which a compiled cell would run as Python
  objects. The total is now a cell of its own, `pols_exit_total()`, a loop over the same
  months in the same order, compensated as `sum` compensates floats from Python 3.12,
  Neumaier's improvement of Kahan's summation, so that it returns `FXWholeLife_JP_S`'s
  number to the last bit, which a test holds by `float.hex` on every twin; left to right,
  the total would part from `sum`'s on 22 of the 28 committed points, and the months'
  order shows on a row of its own, where a test holds it too. On Python 3.11, whose `sum`
  adds left to right, `FXWholeLife_JP_S`'s total parts from this one in its last bits on
  all eight twins, by at most 7.8e-16 policies, and the check compares it with the count
  on the books at `roll_fwd_tol`, 1e-9: no cell the twin identity compares moves, and the
  bit test skips there, naming Python 3.11.
- **No Python call kept.** No formula outside the reporting and engine cells calls a
  Python builtin outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and
  `range`, which Cython turns into C on C numbers, and the checks' `all` over a `range`,
  which it turns into a loop: the per-month pandas reads of the four tables and the `xs`
  call that found a sex's terminal age are `Data`'s now, once. Every `int` is of a C
  integer, an element of an int64 vector or an int Reference. Each refusal of a cell a
  chain recurses through, and of the cells of a code, is one constant message, formatted
  in no cell (UKLIB-SEC-PLAN.md K12).
- **A power past the largest float.** Python's float power raises `OverflowError` past the
  largest float, where C's `pow` gives an infinity. Expense inflation and the 市場価格調整
  call Python's own power where theirs is infinite from a finite base, so that the
  compiled model raises the platform's message as modelx does (uslib's *Record — M22*
  form), rather than carry an infinity on; each takes an input far outside the product,
  inflation of 1e20 a year, or a rate move of −0.5 under a damping of 100, which a test
  reaches. Every other power is a monthly rate: a decrement's, whose base lies from 0 to
  1, or the twelfth root of one plus a rate of 0 or more, which no finite base takes past
  the largest float.
- **A zero divisor, checked.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. So
  the yen paid at issue, which the dynamic surrender divides the yen value by, is checked
  first, and raises Python's words in both engines, as `FXWholeLife_JP_S` raises them; it
  is 0 only where a single premium times the TTM of its issue month underflows, a single
  premium and a TTM of 1e-200 each, without a spread, all of which `Data` accepts. Every
  other division is by a constant; by one plus the 市場価格調整's base rate, which `Data`
  holds above −1; by one plus the guaranteed rate's monthly rate, 1 or more; by one less a
  twelfth of a maintenance rate of at most 1; by the APL cohort's count, checked above 0
  first; or, as a modulus, by the months of a 積立利率適用期間, checked above 0 first.
- **Reporting and engine cells stay Python.** `model_point()`, the label accessors
  `shape()`, `sex()`, `currency()`, `idb_basis()` and `target_action()`, and the three
  reports return a table row, text and DataFrames, for a reader, for `run_sec.py` and for
  the comparison with `FXWholeLife_JP_S`. No other cell calls them, so they cost the
  projection nothing. Each label validates its column, as `FXWholeLife_JP_S`'s does, on a
  column `Data` holds to its codes, so each returns text on every table `Data` accepts,
  `FXWholeLife_JP_S`'s value of its column, and compiles to `str`. The five checks compile
  to C, each a `bint`. One engine cell of an item named by text, `charge_param(item)`,
  `FXWholeLife_JP_S`'s own, which its tests call, compiles with a dictionary for a cache:
  no compiled cell calls it, each cell that read an item reading its `Data` vector at the
  shape's row. The model has no switch Reference, each election being a model point
  column, which `Data` decodes.

The `Data` docstring lists its 60 vectors, arrays, extents and counts, each with the column
or file it comes from. The five readers and the input directory stay Python, returning
DataFrames and a path, and no `Projection` cell but `model_point()`, the engine cell and a
refusal of `proj_len()`'s reads the readers. Every other cell of `Projection`, 120 of its
130, returns a C `bint`, `long long` or `double`, and caches a single value, or a C array
the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,490 by `t`, of `double`, `long long` or `bint` | the 62 cells of `t` alone: every count, rate, factor, charge, premium and cash flow; the fund, its benchmark, the prospective fund and the ratchet's maximum; the values between the fund and the 解約返戻金, the 市場価格調整 and the TTM; the APL cohort, its advance and its loan; the yen flows; the policy clock, its years and the attained age; the checks' five monthly residuals; and the flags `is_active`, `target_hit` and `apl_intercept` |
| a C array of 1,490 by 9 | `pols_if_at(t, timing)`, `av_pp_at(t, timing)` and `claims(t, kind)` |
| one `bint`, `long long` or `double` | the 55 other cells without a parameter: the point's numbers, flags, decodes and opening state, `point_id()`, the ends of its frame, its terminal age and the month its target is met, the credited and guaranteed rates' monthly rates, the yen paid at issue and the 目標額, the exits' total and the five checks |
| a dictionary by item | `charge_param(item)`, the engine cell |
| a Python object, or `str` | the nine reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary but the engine
cell's.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell
the run never calls compiles as a Python object. So `sample_sec.py` runs the three reports
and the five checks on every committed point, and then the cells no report reaches:
`model_point()` and the five label accessors, which only a reader asks for; `point_id()`,
which only a refusal names; the count at `BEF_DECR`, `BEF_LAPSE` and `AFT_DECR` and the
fund at `BEF_PREM` and `AFT_INT`, which no formula reads, in every month of the frame and
the month after it; and the engine cell, at every item of the charge table. It runs the
committed points alone: the export reads the CSVs of the directory the build is made in,
which in place is the product directory. The committed points leave branches untaken: the
SINGLE shape on the FX path, the ratchet binding, the APL with the 低解約返戻金特則 off, the
yen paid in apart from the yen paid out, a target never met, the dynamic surrender's cap,
a one-year 積立利率適用期間 and the prospective basis under the ratchet, which the splice
grid's variants take; a power past the largest float and a zero divisor, which the
refusals reach; and the contract's longest covers. That still types every cell, because
every branch of a cell returns the one type its others return, a count a float in every
branch, `0.0` or `False` outside cover, and on points that take those branches the
compiled model computes modelx's numbers (above). The sample also raises the recursion
limit, which modelx raises and its export does not (*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and in
the month after it, `t = proj_len()`, which the roll-forwards read and the compile tests'
full sweep evaluates every monthly cell at; plus one because the index starts at 0, and no
more, but where the three 2-D caches share one inner width. The longest cover is a SINGLE
point issued at `issue_age_min_single`, 0, the youngest either shape issues at, whose sex's
terminal age is `omega_age_max`, 113: 1,368 months, 114 years; the LEVEL shape's, from
`issue_age_min_level`, 6, is 1,296.

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,490 | 1,489. The longest cover issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, ends at 1,488 months, `t = 0 … 1,487`; the month after it, 1,488, has two roll-forward residuals that read the month after that, the count carried into 1,489, `pols_if_at(1489, BEF_NB)`, and the fund there, `av_pp(1489)`: `12 × (omega_age_max + 1 − issue_age_min_single) + future_horizon_mth + 2` |
| `t`, `timing`; `t`, `kind` | 1,490 by 9 | `t` as above, by the nine timings, the count's four and the fund's five, and by the two kinds and their total, widened to 9: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them through one temporary, which gcc and clang refuse to share between two widths (USLIB-SEC-PLAN.md §7.2; UKLIB-SEC-PLAN.md §6.3, *Record — M8*). So the fund's timings in the count, the count's in the fund, and the kinds 3 to 8, inside the width, are codes the cells refuse, in either engine |

`proj_len()` refuses an issue age below `issue_age_min_single` on the SINGLE shape and
below `issue_age_min_level` on the LEVEL, and a mortality table whose terminal age for the
point's sex passes `omega_age_max`, and `Data` a point issued more than
`future_horizon_mth` months ahead, so no report on a point the model projects runs past
these caches. Those References and the horizon are the contract the sizes are derived
from; the assumption tables bound none but through the terminal age, since each cell reads
them through `Data`'s arrays. The mortality, lapse and charge arrays are sized from each
file, which `Data` checks holds every key from its first to its last; the paths are held
to `read_last_mth`, the last `t`, `12 × (omega_age_max + 1 − issue_age_min_single) +
future_horizon_mth + 1`, which `Data` holds as a number, since it reads no Reference of
`Projection`'s, and a test holds to the derivation; and a compile test holds the arrays on
tables running past the contract's ages, years and months, each path with a row at month
`2**40`. The shipped mortality table starts at 18, and on it no frame needs `t` past 1,273;
the caches are the contract's, so that a table carried down to 0 projects inside them,
which a compile test holds at the longest covers of both shapes. Lower the youngest issue
age of either shape below 0, raise `omega_age_max` or lengthen the horizon, and a report
runs past the caches in the compiled model alone: an argument past its size raises
`IndexError`, naming nothing, where modelx projects. Each needs the sizes derived again, as
`spec_sec.py` derives them, `read_last_mth` with them, and a rebuild; a longer horizon, `t`
raised to `12 × (omega_age_max + 1 − issue_age_min_single)` + the horizon + 2, and
`read_last_mth` to one less. Left as it is, `read_last_mth` moves no number: a point whose
frame reads a path past it, where the level moves, is refused by `proj_len()`, by name, and
on every other path a month past it reads the level the path holds there.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `y` in `lapse_rate_base()` or `m` in `fx_rate()`, stays a Python
object, though the cell is typed; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate
of mortality and of lapse here, is a complex power, which gcc computes with `cpow` rather
than `pow`, and its last bits can differ from Python's; and gcc fuses a multiply and an add
where the target has the instruction, one rounding where Python rounds twice, which would
part the exits' compensation from `sum`'s. The tool's docstring has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the
measurements that put each there. With all four, every compiled value here agrees with
modelx bit for bit. The compile tests hold each directive in the module's first line, and
a static test holds the tool's line to the two and no other: `cdivision=True` would make
`//` on C integers truncate where Python floors, which the 低解約返戻金 ramp's years left,
`−(−left // 12)`, would meet in every premium-paying month of a point that elects it, and
a full sweep through a future point's `policy_year(t)` and `age(t)` before issue; and
`boundscheck=False` or `wraparound=False` would change what an `idx` outside the table
reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 1,574,752
bytes, the type's basic size, which holds every cell's cache: the 65 caches of `t` take
1,573,440 bytes of it, values and flags, the three of 1,490 by 9 482,760 of those.
Deleting it, `del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in
reference cycles, and only Python's cyclic collector frees it. That is why `run_sec.py
--block` collects after each release, in its frame pass and in its projections (*Run it*,
above), and a test runs the compiled runner on the committed points and finds no ItemSpace
but the base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no
limit raised. What it needs is stack. At the longest frames `proj_len()` admits, a female
point covered to her terminal age, 113, from 6 on the LEVEL shape, paying for life or for
240 months, 1,296 months, and from 0 on the SINGLE, 1,368, issued now or 120 months on, on
the mortality table carried down to 0, a cold `net_cf` in the last month runs the chains
back to `t_entry()`, 1,306 cells deep in modelx on the LEVEL shape, one cell a month and 11
more, and 1,375 on the SINGLE, 8 more, which a test holds. Compiled with gcc, each head on
a row and in a child of its own, `Data` read at the chain's foot, the SINGLE shape's
benchmark fund, `av0_pp`, needs the most, between 272 and 280 KiB: it ran on a thread of
280 KiB and not of 272. On the LEVEL shape `net_cf`, the benchmark and the ratchet's
maximum need between 264 and 272, the paying strand, the APL's cohort and its advance and
the count before new business between 240 and 248, and the fund between 216 and 224; on
the SINGLE `net_cf`, the paying strand and the count between 248 and 256, and the fund
between 232 and 240; alike issued now or 120 months on. With `Data` read first, each needs
8 to 16 KiB less, the SINGLE benchmark between 264 and 272; and every head in one child,
`Data` read by the first, between 264 and 272. That leaves 1 MiB 3.66 times what the
deepest chain needs, where JPLIB-SEC-PLAN.md K15 asks for twice, so no chain is blocked by
policy year; at uklib's CI factors of 1.6 to 3.2 they would need 448 to 896 KiB there,
which a dispatched `cython_jp` run is to show. A test runs every chain head at the longest
frames of both shapes, issued now and 120 months on, in a thread of 1 MiB, the stack
Windows gives a program's main thread unless the program is linked for more, and again on
the main thread, which is where `run_sec.py --cython` runs. MSVC's frames may be larger
than gcc's, and the `cython_jp` CI job, which runs the test on Windows too, is the check
on them. The export recurses in Python instead: the same calls need a recursion limit of
2,774 there on the SINGLE shape and 2,638 on the LEVEL, and the reports and checks, which
run in ascending `t`, need 258, the 特別積立金's benchmark being read first at the tenth
anniversary, whose chain then runs from issue, so `sample_sec.py` sets 12,000.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message, on a
table labelled otherwise than by position: each malformed row of the table, each
assumption table a reader cannot read, each point the frame refuses, a cover past the
mortality table, an MVA without a real value, a path opening late or read past
`read_last_mth` where it moves, and a history the contract does not give among them, each
Reference refused off its domain, a read below the mortality table or before a path's
first month, a power past the largest float, the zero divisor, and what the vectors cannot
hold, in a cell typed `long long` or `double` as in a Python one.

A message prints each Reference as the compiled model holds it: a rate, a tolerance or a
month count as a float, and a bound as an int. So a rate written as an int, or a bound
written as a float, 6.0, gives one message in both engines, which a test holds for each
Reference a refusal prints. Each bound, `issue_age_min_level`, `issue_age_max_level`,
`issue_age_min_single`, `issue_age_max_single`, `omega_age_max`, `rate_period_y_min`,
`rate_period_y_max` and `Data`'s `future_horizon_mth` and `read_last_mth`, is an int, a C
`long long` compiled, and a float set on one is truncated as it is set:
`issue_age_min_level` 10.5 runs compiled as 10, which admits an issue age of 10 that modelx
refuses, the horizon 12.5 runs as 12 and −0.5 as 0, and `read_last_mth` 1,489.5 as 1,489
and −0.5 as 0. That changes which points are refused, and never a number of a point both
engines accept: no formula but the refusals reads a bound, and `fx_rate` reads
`read_last_mth` only on a frame that `proj_len()` has found reads no move past it. So set
each bound as a whole number: modelx refuses one that is not by name, printing `float()`
of it, on every point. A bound that is not finite cannot be set compiled at all: NaN raises
`ValueError` and an infinity `OverflowError` as it is set, where modelx refuses it by name
on every point (a test holds both). A rate, a tolerance or a month count not finite is
refused alike in both, and so is a month count that is not whole.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; and, as
  since the in-force step, an issue age, a premium term, a 積立利率適用期間 or a duration
  `2**53` or more in size, which an int64 vector cannot hold whole and numpy would cast
  without a word, a code that names no shape, sex, currency, basis, election or path, and
  a flag other than True or False. A key written as a float, an age `35.0`, is read by its
  value, as `FXWholeLife_JP_S`'s lookups match it, and an assumption table's key `2**53`
  or more in size is refused, naming the file, the column and its lines, and a mortality
  age or a policy year far past the others, below that, by the gap it leaves, which `Data`
  finds from the keys the table holds.
- A key below the mortality table or before a path's first month, by the one cell that
  reads it, where `FXWholeLife_JP_S`'s lookup raised `KeyError` or `IndexError`:
  `point_id 7: mort_table.csv has no rate at attained age 35`, from `coi_rate`, on a table
  that starts at 36, and `point_id 7: fx_path_sec.csv's path has no level at month 0`,
  from `fx_rate`, on a path that opens at month 12; and from each cell that opens on the
  reader, the monthly rates and the yen flows. `proj_len()` refuses both points first, so
  a reader's own refusal is met where it is asked on its own. Above the lapse table a read
  takes its last year, as `FXWholeLife_JP_S`'s does, and past a path's last month its last
  level, or, past `read_last_mth`, the level the path holds there.
- A mortality table whose terminal age for the point's sex passes `omega_age_max`, by the
  frame (above).
- A power past the largest float, with the platform's `OverflowError`, and a divisor of 0,
  in Python's words, by the cell that meets it (above).
- A timing or a kind no cell takes, by the cell, in every month, each by one message:
  `invalid timing`, `invalid kind`. `FXWholeLife_JP_S` names the timing or the kind, and
  returns 0.0 for any kind from `proj_len()` on (*Departures*).

An argument outside a cache raises `IndexError` in the compiled model alone: `net_cf(1490)`
or `net_cf(−1)`, which modelx answers with 0, the month being outside the frame; each
array's reader at those months, `coi_rate`, `lapse_rate_base`, `low_cv_rate` and
`fx_rate`, which modelx answers with its value outside cover, `fx_rate(1490)` with the
level the path holds at `read_last_mth`; and `pols_if_at(t, 9)`, `av_pp_at(t, 9)` and
`claims(t, 9)`, which modelx refuses as a timing and a kind it does not take. An `idx` past
the last row is refused in both, with an `IndexError` at the first read of a vector, and
`Projection[-1]` reads every vector at its last element in both, so it is the table's last
point, under that point's own `point_id()`; the compiled refusal test holds both against
modelx.

An annual mortality above 1 is not refused but capped, in both: `mort_rate` caps the
product at 1, its bound second, as `FXWholeLife_JP_S` does, and a compile test holds the
two engines equal where it binds, on the path point, `mort_adj` 1.2, from policy month
876, restated in force and issued later, and at the contract's longest covers. A NaN would
stay NaN through the caps, the floors and the clamp, in both: a cap is a comparison that
keeps the value unless the bound is smaller, the dynamic surrender's clamp returns a NaN
before it clamps, and each floor takes the value itself where it is NaN. A test sends a
NaN through each of them, and through each check's residual at both ends of its range, on
a build of its own, and finds each value compiled what modelx computes, and each check
failing on a NaN.

### Speed

`python tools/bench_sec_cy.py jplib/fx_whole_life` builds the model into a temporary
directory and times one block run on three engines: modelx, the export and the compiled
model. Each engine runs the committed table repeated, in a process of its own, as
`run_sec.py --block` runs a block, each point projected and then released, every copy's
points on the paths the table names. `net_cf` is `net_cf(t)` summed over the frame, the
projection alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is
the report `run_sec.py` prints, which builds a DataFrame for each point. Each run of the
tool takes the fastest of three runs of each engine and loop. The tool was run on one build
of the model, `--build`, until three of its runs had every engine's run start below a
1-minute load of 2, as the tool reports it; each time below is the median of those three,
with the range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,020 | 1.09 ms (1.07–1.14) | 1.91 ms (1.88–1.92) | 89–90 MB |
| export | 616 | 11.2 ms (11.1–11.3) | 12.9 ms (12.9–13.4) | 89–90 MB |
| modelx | 140 | 405 ms (397–410) | 493 ms (468–517) | 265 MB |

On `net_cf` the compiled model runs 10.4 times its export (9.9 to 10.5 over the three), and
on `result_cf`, where reading the report's columns and building the DataFrame take about
two fifths of its time, 6.9 times (6.7 to 7.0); it runs 366 times modelx on `net_cf` (360
to 380) and 258 on `result_cf` (249 to 270). The committed frames average 537 months, each
carrying the fund through its premium, its charges and its interest beside its 予定利率
benchmark, the ratchet, the path's rate and the 自動振替貸付 cohort and its advance, and each
point's ItemSpace, 1.57 MB, is allocated and cleared, then freed, in turn. The release
keeps a block flat: the compiled model's peak grew by less than 0.1 MB over its 6,020
points in every run, where modelx's grew by 176 MB over its 140. Reading the five files and
building every `Data` vector and array for those points took 0.03 to 0.05 s, and asking
each of the compiled block's 6,020 points for its frame, the runner's first pass, 0.20 to
0.22 s, each point's `proj_len()` checking the References, its contract, its path and its
history. Every engine, loop and run summed `net_cf` over a copy of the table to the same
−571,316.296, to 1e-9 relative.

Measured on 2026-12-10 on a machine running nothing else: 4 CPUs (an Intel Xeon at 2.30
GHz), the engines' runs starting at a 1-minute load between 0.65 and 1.09; Linux, Python
3.13.18 and gcc 13.3.0, with modelx 0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3
and pandas 3.0.5, on one build of the model, `--build`.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`FXWholeLife_JP_S`'s eight points, every cell `FXWholeLife_JP_S` caches agrees with this
model's at the same arguments, to 1e-9 relative with no absolute floor, the residuals among
them, on Python 3.11 as on later Pythons, `FXWholeLife_JP_S`'s one `sum` being inside a
check's verdict (*The compiled model*), so every golden of `tests/test_fx_whole_life_jp.py`
holds here with no number copied. It also holds the family's other rules: every frame opens
at `t = 0`, `pols_if` is the `BEF_DECR` count, new business enters once, and nothing
happens before issue.

`tests/test_fx_whole_life_jp_sec.py` holds the rest:

- **The splice**: each S point and eight variants, restated in force at months that
  straddle the product's events — the first anniversary, the 契約初期費用's step, the tenth
  and twentieth anniversaries, 払込満了, each step of the 低解約返戻金 ramp, the APL's
  interceptions, the months before each target hit, the end of the trail commission, each
  積立利率計算基準日, the mortality cap and each point's last month — continues its S
  projection from there, in every cell, with expense inflation at 0. The variants add the
  SINGLE shape on the FX path, converting and surrendering, the APL without the
  低解約返戻金特則, the yen paid out at the plain TTM, a target never met, the dynamic
  surrender at its cap, a one-year 積立利率適用期間 and the prospective uplift under the
  ratchet.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, on its path re-based by `−k`, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond the reads `FXWholeLife_JP_S`'s own formulas make ahead,
  the policy clock is a closed form, each chain, called cold, runs one cell a month at the
  longest frame `proj_len()` admits on each shape, and no cell a chain recurses through
  formats a refusal.
- **The count algebra**: the roll-forward, `result_pols` against S's, both strands scaled
  by 2.5 scaling every flow and moving no per-policy value, and the checks closing on ten
  billion policies.
- **Validation**: each malformed table or assumption table refused by name, each bound of
  the contract refusing the value just past it, a cover past the mortality table or the
  terminal age's bound, an MVA without a real value and a path opening late, a history the
  contract does not give, and one it gives projected with the state it carries, each
  Reference off its range, each Reference not finite refused on every point before
  anything else the frame refuses, and every state `FXWholeLife_JP_S` reaches accepted in
  force, at the shipped APL rate and the 約款's 8% ceiling.
- **Regeneration**: the committed table and paths are what the generator makes of
  `FXWholeLife_JP_S` today.
- **History**: the APL's cohort and advance read and not recompounded at today's rate; the
  fund and its benchmark read and not rebuilt on today's mortality table; the ratchet's
  maximum held above today's excess; the yen paid at issue read and not rebuilt at today's
  TTM.
- The path and expense inflation on the valuation clock; the mortality cap binding in both
  models; a NaN that reaches a cap or a floor staying NaN; a NaN residual failing its
  check; a power past the largest float; the values outside cover; the block; an in-force
  extract without the generator's columns; the inputs read out of order; the runner; the
  docstrings; and what the default run's core of the splice grid reaches.
- **The C step's representation**, in modelx, in seconds: `claims(t, ALL)` is
  `FXWholeLife_JP_S`'s total by its bits on every Python, on every committed point, in
  months where none, one and two kinds are paid, and on every twin; `pols_exit_total()` is
  the frame's exits compensated in `FXWholeLife_JP_S`'s order on every committed point, and
  on a row where the months' order shows, and `FXWholeLife_JP_S`'s `sum` by its bits on
  every twin, the bit test skipped on Python 3.11, whose `sum` adds left to right; every
  value each text column can hold decodes as `FXWholeLife_JP_S` reads it, and each label
  returns `FXWholeLife_JP_S`'s value of its column; each padded array holds NaN where no
  file does and nothing else, and its one reader reads inside it alone, the mortality
  table's and the path's refusing a key below their table by name, asked themselves and
  through each cell that opens on them; the mortality array is held from the table's first
  age, so that on a table moved whole by `2**40` it is the shipped array and the first
  point is refused by name; each `Data` vector is the int64 or float64, of the shape and
  from the column or file, the `Data` docstring's table states, each code the value the
  `Projection` docstring's *Codes* states, and each parameterless cell returns a Python
  number; `spec_sec.py`'s sizes and `sample_sec.py`'s recursion limit are what their
  comments derive; the runner rebuilds in place exactly when a source is newer than its
  build; a label the vectors cannot hold and a code no cell takes are refused; and the zero
  divisor raises what `FXWholeLife_JP_S` raises.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, at the contract's longest
  covers, where the cap on mortality binds, on the history tests' rows under their own
  References, on keys written as floats and on assumption tables longer than the contract,
  bit for bit on x86-64, and the order test's `net_cf` in `FXWholeLife_JP_S`'s order on
  every platform; `Data`'s mortality array, on a table moved whole by `2**40`, is modelx's,
  the shipped array; each 2-D cache is unpickled through a temporary of its own shape;
  every check fails a residual that is not a number as in modelx, a NaN and an infinite
  expense inflation among the inputs that make one, and on a build of its own a NaN sent to
  each cap, clamp, floor and residual stays NaN; it refuses what modelx refuses, message
  for message, every refusal of the in-force suite among them, raises `IndexError` past its
  caches and past the table's last row, raises as a bound not finite is set, and holds a
  bound written with a fraction cut toward 0; the deepest cold call of every chain at the
  longest covers runs on a stack of 1 MiB and on the main thread; a Reference set late
  clears no cache; and `run_sec.py --cython` prints what modelx prints. A test with no
  compiler holds every C4 comparison's `also` to the codes each cell takes in modelx, row
  by row.

The default run covers a core of the splice grid; `JPLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it, as this one does.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #jplib-std
<!-- END generated citation links -->
