# In-Force Implementation Notes

**Status:** Draft, 2026-12-15. `Annuity_JP_SEC` is [`Annuity_JP_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of their deferral or their payout, and policies to be
written in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what
running in force changes, and how the model compiles. The suffix adds lifelib's letters to
`S`: `E` for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`: the same formulas compile under modelx-cython, from
`sample_sec.py` and `spec_sec.py` beside the model (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Annuity_JP_S` on another time axis, and it reads `Annuity_JP_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are sourced, the 死亡給付金
> as cumulative premiums paid, the 解約返戻金 capped at that same amount, the unavailability
> of surrender from the 年金支払開始日, the unconditional 確定年金 instalments, the 年金の一括払
> factor table, the 自動振替貸付 interest ceiling and the conditions of the 税制適格特約, which
> [`model.md`](model.md) cites; nearly everything quantitative is a **[std]**
> standardization, and the mortality basis is a documented proxy anchored to quoted rates,
> not a published table. Replace the assumption tables with company data, and the mortality
> basis with a licensed one, before drawing any conclusion from the numbers.

## Run it

```bash
python products/individual_annuity/run_sec.py             # point 1: the anchor cell, issued at t = 0
python products/individual_annuity/run_sec.py 12          # point 12: the anchor cell at its switch
python products/individual_annuity/run_sec.py --block     # every model point, summed row by row
python products/individual_annuity/run_sec.py 12 --cython # point 12 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about two minutes,
and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints point 1's first twelve rows, `t = 0 … 11`, which are `Annuity_JP_S`'s
point 1's, with the policy counts and values behind them. Three lines to the same thing for
point 12:

```python
import modelx as mx
model = mx.read_model("products/individual_annuity/Annuity_JP_SEC")
model.Projection[11].result_cf()     # point 12, the table's twelfth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `Annuity_JP_S`'s takes a `point_id`: `Projection[11]` is point 12, and its
`point_id()` says so. `result_cf()` has `Annuity_JP_S`'s columns — `pols_if`, `premiums`, the
four claim lines `claims_annuity`, `claims_death`, `claims_lapse` and
`claims_commutation`, `expenses`, `claim_expenses`, `commissions`, `policy_loans` and
`net_cf` — with one row per month from the valuation date, `t = 0 … proj_len() − 1`.
`result_pols()` sets out the counts and values behind it on the same rows:
`Annuity_JP_S`'s columns, the count, the annuitant's survival, the deaths, lapses,
commutations and maturities, the two rates in their annual and monthly forms and the fund,
death benefit and surrender value at the month, with `pols_new_biz`, the policies issued
in the month, second.

For a point in force the runner prints, beside its frame, where it stands at the valuation
date, in its deferral or its payout, its policy year, its attained age and its count; the
basis it was issued on, the deferral and payout 予定利率 and the 契約者貸付's rate; and the
state it opens with: the annuitant's survival, the 保険料積立金 at the anniversary, or on a
point past the switch the fund at the switch, `av_pp(n_y)`, and each of the APL balance,
the loan, the dividends accumulated, the 基本年金額 and the survival at the switch that the
point holds.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue, or one whose policies have all left, stops
the run before anything is printed. Everything it prints is ASCII: the product is "kojin
nenkin hoken (individual annuity)", the payout forms "kakutei nenkin (annuity-certain)" and
"whole-life annuity with a guarantee", and amounts are in JPY.

The runner is uklib's, and `--build DIR` runs a build made elsewhere (*The compiled
model*). The tool goes with the library, into lifelib and into a `lifelib.create()` copy,
so `--cython` builds there as here.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the end of cover.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `duration(t) = duration_mth(t) // 12`, the
  completed policy years, so `age(t) = issue_age() + duration(t)`, the attained 保険年齢,
  stepping on the 契約応当日, at which both mortality tables are read, and the lapse table's
  segment and step. `end_mth()` is `Annuity_JP_S`'s frame from issue on that clock, the
  policy month cover ends at: `12 (n_y + k)` on the 確定年金, the month after the last
  instalment's year, and `12 (ω − x) + 1` on the 保証期間付終身年金, its last month the first
  of the payout table's terminal age, 122 male and 126 female. `BasicTerm_SE` reaches the
  same numbers by adding one a month, a recursion as long as the frame; the closed form
  needs no such chain of calls.

Point 12 is the anchor cell in force 420 months, at its 年金支払開始日. At `t = 0` it is in
policy year 36, at attained age 65, and its frame has 120 rows, `t = 0 … 119`;
`Annuity_JP_S` projects the same months as its rows 420 to 539. Point 30 is the 契約者貸付
point to be issued 13 months after the valuation date: `duration_mth(0) = −13`, it is on
the books from `t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 553 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| both mortality tables at the attained age; the lapse table by completed policy years, its 据置期間 segment and its zero in the year before the switch; the 年払 premium on each anniversary of the 保険料払込期間; the 死亡給付金 and the 解約返戻金 with its 解約控除 at the elapsed policy month; the switch at `n = 12 n_y`, where the mortality table, its best-estimate factor and the maintenance level change and the commutation is taken; the instalments at `n`, `n + 12`, …; the guarantee's end; the 自動振替貸付's anniversaries, the 契約者貸付's draw at anniversary 20 and the dividends' crediting; renewal commission from the second policy year; the end of cover | expense inflation, `(1 + π)^(t // 12)` on the maintenance charge, ¥4,000 a year a policy in deferral and ¥2,000 in payout |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in valuation-date yen, for every point alike (D7); there is no
scenario table and no mortality improvement, so nothing else moves with the calendar.
Acquisition, ¥30,000 per policy issued, and the initial commission, 40% of a year's premium
per policy issued, are charged in the issue month and not inflated, as in
`basiclife/BasicTerm_SE`.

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
`Annuity_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `Annuity_JP_S` charges acquisition and the initial commission on its count
at `t = 0`, which on a point issued then is the count issued, so the two agree at any
count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Annuity_JP_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, the
basis the contract was issued on, and seven columns of opening state, each a scalar. Each
state is measured at the **valuation instant**, the start of month 0, before any month-0
death, lapse, commutation or payment: what `Annuity_JP_S` carries into the month the point
is valued at. An event that falls at the valuation date itself is month 0's, the
projection's first, made at the References and the tables of the valuation date, as it is
on a policy issued then, and is not history (USLIB-SEC-PLAN.md D6, precised at its M7): on
the anchor cell valued at its switch, point 12, the 基本年金額 is struck in month 0 and
the first instalment paid at `t = 0`; on the point without a 据置期間 valued at its last
premium, point 16, that premium is month 0's; and on the APL point valued at its 96th month,
point 24, the whole in force lapses in month 0. Each column is what the policy has had,
never re-derived from a Reference or a table, which is an assumption from the valuation
date on, so that an assumption changed there reaches back over no month already run
(UKLIB-SEC-PLAN.md K14):

| Column | Unit | Meaning |
|---|---|---|
| `policy_count` | policies, not necessarily whole | the policies in force at the valuation date, for a point already in force, `Annuity_JP_S`'s `pols_if(d)`, the contracts with an obligation open, on both forms; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `int_rate_defer` | a rate a year, 0 or more | the deferral 予定利率 the contract was issued on, at which the 保険料積立金 accumulates |
| `int_rate_payout` | a rate a year, 0 or more | the payout 予定利率 the contract was issued on, at which the 基本年金額 is struck and the life annuity's factor discounts |
| `loan_rate` | a rate a year, 0 or more | the 契約者貸付's rate the contract was issued on |
| `lives_if_init` | a share, 0 to 1 | the annuitant's survival from issue entering month 0, which weights no flow in deferral and only as a ratio in payout; 1 on a point not yet in force, and 0 on a point in payout inside its certain period or guarantee whose annuitant has died |
| `av_pp_prev_anniv_init` | JPY per policy | the 保険料積立金 at `d_0`, the anniversary on or before the valuation date, before its premium; on a point in payout the fund at the switch, `Annuity_JP_S`'s `av_pp(n_y)`, before the 契約者貸付 and the 自動振替貸付 are taken from it, that is the 年金原資 plus those balances, which `av_at_m`'s interpolation reads through the first payout year and the loan as its cap in payout; on every row, 0 at `d_0 = 0` |
| `apl_bal_init` | JPY per policy, 0 or more | the 自動振替貸付 balance at `d_0`, on a point with the APL valued at its first anniversary or later; blank elsewhere |
| `loan_pp_init` | JPY per policy, 0 or more | the 契約者貸付 at `d_0`, on a point with the loan valued after its draw at anniversary 20; blank elsewhere, a draw at the valuation date being month 0's |
| `div_acc_pp_init` | JPY per policy, 0 or more | the 契約者配当 accumulated at `d_0`, the declared-rate history behind the 基本年金額, on a point valued at its first anniversary or later and at or before the switch; blank elsewhere |
| `annuity_amount_pp_init` | JPY a year per policy, 0 or more | the 基本年金額 struck at the switch, on a point valued after it; blank elsewhere, a point valued at the switch striking it in month 0 |
| `surv_to_payout_init` | a share, above 0, at most 1 | the annuitant's survival to the switch, on a life-form point valued after it inside its guarantee, where the count's ratio `max(1, L(t) / L(n))` reads it; blank elsewhere |

Each of the last five is present exactly where a formula reads it, and blank everywhere
else. The fund is held on every row, 0 at `d_0 = 0`, as Endowment's and WholeLife's loan
columns are 0 before their first anniversary: in payout, whether a formula reads it turns on
the tables as well as the point, `av_at_m`'s interpolation reading it through the first
payout year, and the loan's cap at each anniversary past the draw the frame reaches, on a
point with the loan, where the pricing table's draw year and the payout table's terminal age
put them, so that its presence cannot follow the point alone, as the five columns' does.
`d_0` is `duration_init()`, `max(duration_mth, 0) // 12`, and the four balances carried from
year to year, the fund, the APL, the loan and the dividends, are based there: at and before
`d_0` each is the balance the model point holds, and no earlier anniversary is read. A point
in payout needs no 年金原資, F, no factor and no commuted value, which `Annuity_JP_S` reads only
at the switch. On a point valued after the switch `annuity_fund_pp()` is NaN, and so is
`div_acc_pp(s)` at every anniversary from 1, the declarations behind the 基本年金額 being history
the point does not hold; no formula reads either. The opening state would give the fund at
the switch where F is meant, wrong wherever a loan or the APL stood at the switch, and F
cannot be rebuilt, the loan at the switch not being held. Past the guarantee the count's
ratio reads `lives_if_init`, so that `policy_count` stays `Annuity_JP_S`'s count. No column
holds the payments to date, which nothing reads, nor the attained age, which the 契約応当日
steps.

**The basis fixed at issue.** `Annuity_JP_S` reads the deferral 予定利率, the payout
予定利率 and the 契約者貸付's rate from its pricing table, on the current issue cohort. A
contract keeps the rates it was issued on, and they move by cohort: the deferral rate moved
from 0.60% to 1.00% in 2025 [S8] and is banded by the years to annuitisation [S5], and the
loan rate goes by cohort [S11]. At 1.00%, a 0.60% contract's 年金原資 and 基本年金額 are
8.5% to 13.8% high. So each point carries its own, read by `int_rate_defer()`,
`int_rate_payout()` and `loan_rate()`; the three rows of the pricing table are
`Annuity_JP_S`'s alone, and the generator copies each twin's to the rows derived from it.
`rate_new`, the new-business rate the dynamic lapse compares with the deferral rate, stays
the point's one flat rate, as in `Annuity_JP_S`.

The model reads every column but the three that record where the generator took each shipped
row from, `row_kind`, `source_policy_id` and `source_mth`: no cell or check reads them, and
an administration extract need not carry them. `run_sec.py`'s report reads them where the
table has `row_kind`, to name the row of `Annuity_JP_S`'s table each point was taken from,
and leaves that out where the table has none; a table with `row_kind` but without either of
the other two meets `KeyError` there. `policy_id`, which no formula reads, `Data` holds to
text, and the report names each point by it.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the columns a formula or a check reads,
`point_id` among them; a `point_id` that is not a whole number below `2**53` in size, read
by its value, so that a label written `3.0` is 3, naming every label at fault, or one twice;
a `policy_id` that is not text; a count that is not a number, zero or more, or that is 0 on
a point in force, whose policies have all left and owe nothing; a `duration_mth` that is not
a whole number of months below `2**53` in size, or that issues a policy more than
`future_horizon_mth` months after the valuation date, the horizon itself refused when it is
not a finite, whole number of months, 0 or more; a flag, `tax_rider`, `apl_on` or `loan_on`,
that is not True or False, or 0 or 1, since `Annuity_JP_S` reads each with `bool`, and
`bool` of a blank or of the text "0" is True; a sex but M or F, and a payout form but
`certain` or `life_guar`; an issue age, a premium term, a 据置期間, a start age, a payout term
or a guarantee that is not a whole number below `2**53` in size, which `Annuity_JP_S` reads
with `int`, so that 30.6 would be 30; a start age that is not the issue age plus the premium
term and the 据置期間; a premium term, a 据置期間 or a guarantee below 0, and a payout term below 1,
where the certain factor divides by 0; a premium that is not a number above 0, a
death-benefit ratio or a commutation rate outside 0 to 1, a dividend rate that is not a
number, 0 or more, and a `rate_new` that is not finite; the 税制適格特約 claimed where its
conditions fail [S1]; a payout past the payout table's terminal age for the sex, on either
form, and a start age past the deferral table's; on a point valued at or before the switch,
a deferral table's rate of 1 at an age the fund's recursion reads, from the age at `d_0` to
the start age less 1, and on the life form a best-estimate deferral rate of 1 there,
`mort_be_factor_defer` times the table's; a rate of the basis that is not a finite number, 0
or more, and on a certain-form point valued at or before the switch a payout rate above 0
too small to move 1, at most `2**-53`; and an opening state no policy can have: a survival
outside 0 to 1, not 1 on a point not yet in force, or 0 on a point valued at or before the
switch or past its guarantee; a fund that is not finite, or not 0 at `d_0 = 0`; and each of
the five other columns blank where a formula reads it, outside its range there, or present
where none does, with the survival at the switch no less than the survival at the valuation
date, survival only falling.

`Data` also checks each assumption table before a value of it is read: each key read by its
value, so that an age written `35.0` is age 35, whole, below `2**53` in size and unique; the
mortality table's ages running one row an age from each table and sex's first to its last,
without a gap, and the anchor table's terminal ages at most one past them and its three
payout anchors a sex each, the graduation check's Makeham fit; those anchors at three
distinct ages, equally spaced, their forces of mortality rising or falling strictly, in a
ratio other than 1, and the law through them finite, with `B c^x` and the rate it gives, at
each age the check reads; the death-cover anchors holding the table's first age and one at
or past its last, and the death-cover rate above 0 at each anchor whose log the check takes;
the lapse table's three segments each holding year 0; every item the projection reads
present in the pricing and expense tables, each value finite and in its domain; and the
commutation factors running from one remaining instalment, without a gap. Every fault is
named from the file, the column and the lines it is on, and a value that is blank, text,
infinite or outside its range is refused whether or not a point reads it. A read below a
mortality table's first age is refused by the one projection cell that reads the table,
naming the point, where `Annuity_JP_S`'s lookup raised a bare `KeyError`.

The graduation check's domain is `Annuity_JP_S`'s defect, refused in this model only
(JPLIB-SEC-PLAN.md §9 item 7). Where its fit or its check would raise, naming nothing,
`ZeroDivisionError`, `OverflowError`, `TypeError` or `ValueError`, or would fit a law
through ages it does not take, its check passing, `Data` refuses the anchors by name before
a point reads them, and on no input on which `Annuity_JP_S`'s projection and its checks run
correctly on every point it projects, but one: a law whose `B c^x` is an infinity and whose
rate is a true 1, which only an age past 190 can give, where `omega_age_max` is 126. The
graduated rate stays a formula of its age in its cell, as `Annuity_JP_S`'s.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot
read, naming the point, in this order:

- first, on every point, a bound of the contract, `issue_age_min`, `issue_age_max`,
  `annuity_start_age_min` or `omega_age_max`, that is not a whole number, since at NaN or
  an infinity it would bound nothing, each printed as the float it is; and `roll_fwd_tol`
  when it is not a finite number;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 20 to 55, where `Annuity_JP_S` raises a bare `KeyError` below the death
  table's first age, 18; an annuity start age below `annuity_start_age_min`, 50, the payout
  table's first age; and a payout table whose terminal age for the sex is above
  `omega_age_max`, 126. So no frame runs past the end of the contract's longest cover:
  from an issue age of `issue_age_min` or more, at most 1,273 months, the life form issued
  at 20 to the female terminal age, which the compiled model's `t` cache is sized from;
- a point whose cover ended at or before the valuation date;
- a point whose every policy left before the valuation date: one valued after the switch
  that commuted in full, and one with the APL valued after an anniversary inside the
  保険料払込期間 at which its balance was above the 解約返戻金, so that the whole in force
  lapsed in that anniversary's month, the test `lapse_rate` makes, in its order; on the
  anniversary itself the lapse is month 0's, and the point is projected;
- a 契約者貸付 above the value it is capped at, which `Annuity_JP_S` never reaches: above the
  解約返戻金 at `d_0` in deferral, or in payout above the fund at the switch, `av_pp(n_y)`,
  before the balances are taken from it.

Expense and commission levels and expense inflation are not refused there: `Data` holds each
finite, and a rate whose power passes the largest float, expense inflation or the payout
予定利率, raises Python's `OverflowError`, as `Annuity_JP_S`'s power does. The graduation
check's powers of `c` and its exponential `Data` holds finite at every age the check reads.

**What divides by 0.** Three inputs make a formula of `Annuity_JP_S`'s divide by 0, where it
raises `ZeroDivisionError` naming nothing, and the tables and the point's columns decide
each, so `Data` refuses each by name, in both engines, on exactly the inputs on which
`Annuity_JP_S` meets its divisor: a deferral table's rate of 1 at an age the fund's
recursion reads, which divides by `1 − q'`; on the life form a best-estimate deferral rate
of 1 there, which takes every life, so that the count's share in payout divides by a
survival to the switch of 0; and on the certain form a payout rate too small to move 1,
`1 + i` being 1, which makes the annuity factor the 基本年金額 divides by 0. At each edge
`Annuity_JP_S` runs, and the point is read as it reads it: a rate of 1 at the start age,
which neither recursion reads; a best-estimate rate an ulp below 1, which takes no life
whole; and a payout rate of `2**-52`. Two causes only the projection computes, and there
both engines raise `Annuity_JP_S`'s own words at its cell: a survival to the switch below
the least float, every rate below 1, `ZeroDivisionError` from the count's share,
`pols_if_frac`; and the 基本年金額's quotient infinite or NaN, at a rounding step near 0 or a
premium near the largest float, `OverflowError` or `ValueError` in `int()`'s words from
`annuity_amount_pp`.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`Annuity_JP_S` and its table by `tests/jp_sec_support.py`, from the `Annuity_JP_SEC` entry
in its `SEC_SPECS`, and the tests regenerate it and compare, so an edit to an
`Annuity_JP_S` row reaches it or fails the suite. In the source repository,
`python tools/gen_sec_points.py Annuity_JP_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `Annuity_JP_S`'s worked example, the anchor cell, a male aged 30 paying ¥180,000 a year for 30 years, a 5-year 据置期間 and a 10-year 確定年金 from 65, and its variants: the female 15-year certain point, the point without a 据置期間, the 保証期間付終身年金 from 70, the point commuting in full, the 0.70 death-benefit ratio off the rider, the 自動振替貸付, the 契約者貸付 with a declared dividend, and the anchor cell's life form |
| 10 | derived | S point 1 at S month 125 | the anchor cell past its 解約控除's run-off, its lapse at 3%: a fund of ¥1,778,172 |
| 11 | derived | S point 1 at S month 360 | at its 払込満了: the last premium paid, the 死亡給付金 grown to the whole premium, the lapse at 1% |
| 12 | derived | S point 1 at S month 420 | at the switch: the 基本年金額, ¥638,100 a year, struck in month 0, and the first instalment paid at `t = 0` |
| 13 | derived | S point 1 at S month 431 | in payout, the 基本年金額 carried, the second instalment at `t = 1` |
| 14 | derived | S point 1 at S month 527 | a month before its last instalment, at `t = 1` |
| 15 | derived | S point 2 at S month 200 | the female certain point inside its premium term |
| 16 | derived | S point 3 at S month 168 | no 据置期間: its last premium in month 0 |
| 17 | derived | S point 4 at S month 245 | the life form inside its guarantee, its survival at the switch, 0.886066, carried, and ¥342,300 a year |
| 18 | derived | S point 4 at S month 365 | five months past its guarantee: the count the guarantee's survivors |
| 19 | derived | S point 4 at S month 864 | its last row, the first month of age 122, where the mortality cap binds: one month |
| 20 | derived | S point 5 at S month 120 | at its switch: every policy commuting in month 0 |
| 21 | derived | S point 6 at S month 250 | the 0.70 death-benefit ratio inside its 据置期間 |
| 22 | derived | S point 7 at S month 30 | the APL engaged, with no balance yet |
| 23 | derived | S point 7 at S month 50 | the APL's balance carried, ¥404,352 |
| 24 | derived | S point 7 at S month 96 | the balance, ¥1,426,105, past the cash value: the whole in force lapses in month 0 |
| 25 | derived | S point 8 at S month 241 | a month past its draw: the loan, ¥1,800,000, carried, and dividends of ¥71,553.75 accumulated |
| 26 | derived | S point 8 at S month 425 | in payout, the loan carried at ¥2,569,046 against its cap, the fund at the switch, `av_pp(n_y)` |
| 27 | derived | S point 9 at S month 430 | the anchor cell's life form inside its guarantee, its survival at the switch, 0.912683, carried |
| 28 | derived | S point 9 at S month 541 | a month past its guarantee |
| 29 | derived | S point 9 at S month 1,104 | its last row, the first month of age 122: one month |
| 30 | future | S point 8, 13 months on | to be issued at `t = 13`, more than a year on and off a valuation anniversary |

A derived row's `policy_count` is the count `Annuity_JP_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection from
there: point 12 opens with 0.305526 policies, an annuitant's survival of 0.912683 and a fund
at the switch of ¥6,261,482.08, the 年金原資, no balance standing against it. Its `policy_id` is
the S row's with the month appended, `JP-ANN-0001-M420`, and a future row's carries the
months to issue, `JP-ANN-0008-F13`. Row `t` of a generated point is month `t + source_mth`
of its S point.

No row is read from `Annuity_JP_S` under References of its own. The paths the shipped points
leave unbound take a point's own columns, not References: the 契約者貸付, a declared dividend,
the dynamic lapse and a partial commutation, which the tests' splice switches on on every
point, and six variants of S's points in a copy of S's table, the life form with the APL in
its payout, a guarantee of five years and one of none, the female life form, the dynamic
lapse at its cap and five instalments off the rider. A seventh, on a pricing table that
draws the loan whole, holds the loan at its cap in the 据置期間, which no point's own columns
reach. The mortality cap binds on rows 19 and 29 and on each life-form twin's last row, the
terminal age's rate of 1 times the payout factor, 1.10.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other: the count issued, which
acquisition and the initial commission are charged on. `pols_if_at(t, timing)` keeps
`Annuity_JP_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `"BEF_NB"`:

- `"BEF_NB"`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if(t)` less the policies issued in month `t`, so 0 in a point's issue month and
  `pols_if(t)` in every other;
- `"BEF_DECR"`, that count plus the policies issued in month `t`, before the month's
  deaths, lapses, commutation and maturity, which `pols_if(t)` returns, on both forms, in
  deferral and in payout;
- `"BEF_LAPSE"`, after the month's deaths, before its lapses;
- `"AFT_DECR"`, the end of the month, after the lapses, the commutation and the maturity:
  `"BEF_NB"` at `t + 1`, so that next month's new business is no part of this month's
  survivors; `Annuity_JP_S`'s deferral product and its payout `pols_if(t + 1)`.

Any other timing raises. The count is carried **per policy counted**, as a share of the
point's `policy_count` that holds no count, `pols_if_frac(t)`, and `pols_if(t)` is
`policy_count()` times it, so a count scaled moves no per-policy value. The share runs
`Annuity_JP_S`'s two chassis joined at the switch. Through the deferral it is
`Annuity_JP_S`'s decrement chain, death before lapse, in its products and order. From the
switch it is a closed form on the share at the switch, less its commutation, read back from
every payout month, times `max(1{guarantee}, L(t) / L(n))` on the life form: the switch's
share is the share at `max(n, t_entry)` on the valuation clock, the switch itself on a
point valued in deferral, and the valuation instant on a point valued in payout, which
holds no share of the switch and needs none. `L(n)` is the survival at the switch: the
annuitant's survival there on a point valued at or before it, `surv_to_payout_init` on one
valued inside its guarantee, and `lives_if_init` past it, where the count is the
guarantee's survivors.

The annuitant's survival `lives_if(t)` opens from `lives_if_init` at `t_entry()` and runs
`Annuity_JP_S`'s chain on the best-estimate monthly rates of each phase; it is 0 before
issue, where `Annuity_JP_S`'s is 1. The 保険料積立金 and the module balances keep
`Annuity_JP_S`'s anniversary index `s` in years, on the policy clock, based at `d_0`: the
fund recurses `Annuity_JP_S`'s three cells a year, `av_pp` through `av_pp_at`'s two
timings, from `d_0` to the switch, and a benefit between anniversaries reads a monthly
companion at the elapsed policy month `u`, `av_at_m`, `surr_charge_at_m`, `cv_at_m` and
`db_at_m`, as in `Annuity_JP_S`.

Called cold on a model just read, each chain runs one cell a month back to `t_entry()`, or
by anniversary back to `d_0`, and a few cells more: at the longest cover of each form,
issued at 20 with every module on, the APL on the life form, now and 120 months on, a cold
`net_cf` in the last month runs 10
cells beyond its chain, the count before new business 8, the APL's balance 7, the count's
share and the dividends 6, the annuitant's survival 5, the loan 4 and the fund 3. The
count's share in payout is a closed form on the share at the switch, so its chain runs from
the switch back to `t_entry()`, and on the life form the survival's, read first as the
ratio's denominator, from the switch back to `t_entry()` and then from `t` back to the
switch. The deepest is the annuitant's survival in the last month of the life form issued
at 20, 1,277 cells; on the certain form deferred to 113, `net_cf` in the last month, 1,126.
The committed points' sweep, every report and check of every point, each column in
ascending `t`, needs a recursion limit of 424, for the life-form anchor's survival, first
read by its first payout month at the switch, 420 months from `t_entry()`, as
`Annuity_JP_S`'s `lives_if(n)` is.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, "BEF_NB") = pols_death(t) + pols_lapse(t) + pols_commute(t) + pols_maturity(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds the policies month `t + 1` issues to
the count on the left. The annuitant's survival closes on its own deaths, the fund rolls
forward in every policy year from `d_0`, the first the projection makes, each guaranteed
instalment is the 基本年金額 and those due from the valuation date total it times their
number, the 解約返戻金 stays within the 死亡給付金 in every month of the deferral, and the
cash flow statement re-adds to `net_cf` in every month.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Annuity_JP_S`'s own frame
from issue on the policy clock, and outside it, before issue and from the end of cover on,
every flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have: the mortality and lapse rates, the
deaths and lapses, the premium, the death and lapse claims, the expenses, the commissions
and the loan's draw are zero outside cover, before any table or rate is read.

## Departures from Annuity_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read at an age or a policy year derived from `t` derives it from the policy clock, each
recursion opens at `t_entry()` or `d_0` from the opening state, and the count is the
point's count times a share. Sixty-one of `Annuity_JP_S`'s 104 projection cells are
rewritten and four of its eight `Data` cells; seventeen cells of the projection are new, and
nine of `Data`; none of `Annuity_JP_S`'s is gone. The twin identity compares every cell the
two share on the twins of `Annuity_JP_S`'s points, and a cell of `Annuity_JP_S`'s that
this model lacked would fail it.

| Cells | `Annuity_JP_S` | `Annuity_JP_SEC` | Why |
|---|---|---|---|
| `duration`; `duration_mth_init`, `duration_mth`, `duration_init`, new | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t`; `d_0 = max(duration_mth_init(), 0) // 12` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `t_entry`, `is_active`, new | `12 (n_y + k)` or `12 (ω − x) + 1`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises on a bound not whole, a tolerance not finite, outside the contract's bounds, past cover, after every policy has left and on a loan past its cap | The frame starts at the valuation date, and no frame outruns the contract's longest cover |
| `int_rate_defer`, `int_rate_payout`; `loan_rate`, new; `loan_pp` | the pricing table's rates on the current issue cohort | the model point's own, read by value | A contract keeps the basis it was issued on (K14) |
| `pols_if_init`, `pols_if`; `policy_count`, `pols_new_biz`, `pols_if_frac`, new | the column at `t = 0`; S's chain in deferral and its closed form on `pols_if(n)` in payout, on the counts | `policy_count()` on a point in force, 0 on any other; `policy_count()` times a share that runs S's two chassis, its switch at `max(n, t_entry)` | Policies in force at the valuation date open the count; new business joins it in its issue month; the per-policy values hold no count |
| `pols_if_at` | three timings; `"AFT_DECR"` S's deferral product and `pols_if(t + 1)` in payout | `"BEF_NB"` added; `"AFT_DECR"` is `"BEF_NB"` at `t + 1` | The next month's new business is no part of month `t`'s survivors |
| `lives_if`; `lives_if_init`, `surv_to_payout_init`, new | 1 at `t = 0`, from issue | `lives_if_init()` at `t_entry()`, 0 before issue; `L(n)` from the model point on a point valued in payout | The annuitant's survival is history no rate rebuilds |
| `av_pp`, `apl_bal`, `loan_pp`, `div_acc_pp`, `div_credit_pp`; `av_pp_prev_anniv_init`, `apl_bal_init`, `loan_pp_init`, `div_acc_pp_init`, new | based at issue, `s = 0` | based at `d_0`, the model point's balances at and before it; no dividend credited before `d_0` | The five anniversary bases move to the static key `d_0`, the anniversary on or before the valuation date |
| `annuity_amount_pp`, `annuity_fund_pp`; `annuity_amount_pp_init`, new | B struck from F at the switch | the model point's B on a point valued after the switch; F NaN there, and `div_acc_pp` at each anniversary from 1, which no formula reads | The balances at the switch are history such a point does not hold: the opening state would give the fund at the switch where F is meant, wrong wherever a loan or the APL stood there, and F cannot be rebuilt, the loan at the switch not being held |
| `mort_table_name`, `mort_be_factor`, `annuity_pp`, `pols_death`, `pols_lapse`, `pols_commute`, `pols_maturity`, `policy_loans`, `premiums`, `check_annuity_total_resid`, `check_cv_cap_resid` | tests of `t`: the switch at `n`, the anniversaries, the instalments, the guarantee's end, the draw, the frame's last month | the same tests of `duration_mth(t)` | The contract runs on the policy clock |
| `claims` | the 死亡給付金 and the 解約返戻金 at `t + 1` | at `duration_mth(t) + 1`, 0 outside cover | The values are read at the elapsed policy month |
| `inflation_factor` | `(1 + π)^(policy_year(t) − 1)` | `(1 + π)^(t // 12)` | Expense inflation runs on the valuation clock, the maintenance charge in valuation-date yen (D7) |
| `expenses`, `commissions` | acquisition and the initial commission on the count at `t = 0`; renewal from `12 ≤ t < 12 m` | on `pols_new_biz(t)`, per policy issued; renewal from `12 ≤ duration_mth(t) < 12 m` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `mort_rate_base`, `mort_rate`, `lapse_rate_base`, `lapse_rate`, `pols_death`, `pols_lapse`, `premiums`, `claims`, `expenses`, `commissions`, `policy_loans`, `check_mort_graduation_resid`, `check_lives_roll_fwd_resid`, `check_cv_cap_resid`, `result_pols` | unguarded: no `Annuity_JP_S` frame has a month outside cover | zero outside cover, before any table or rate is read; `result_pols`'s rates and values 0 there, and its values at the elapsed policy month | Before issue `Annuity_JP_S`'s lapse lookup takes the `max` of no step and raises, its mortality reads below the table at issue age 18 and a younger age above it, its survival is 1, the 死亡給付金 and the 解約返戻金 go negative, −¥75,000 at `u = −5`, and an APL point's lapse rate is 1; where cover ends at the loan's draw, the month after it is the draw's month, at a policy year the policy does not have |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, "BEF_NB")` | The next month's new business is no part of month `t`'s movement |
| `check_pols_roll_fwd`, `check_net_cf` | `roll_fwd_tol`, and the premium's scale for `check_net_cf` | the same times `max(policy_count(), 1)` | The residuals are rounding on that many policies, `pols_if_init()` being 0 on new business |
| `check_fund`, `check_fund_resid` | every policy year from issue | every policy year from `d_0`; True on a point valued in payout; the frame asked first | The projection makes no year before `d_0`; a point in payout carries the amount the fund bought |
| `check_annuity_total` | the guarantee's instalments from the switch, against `g` B | those due from the valuation date, against their number times B | The instalments before the valuation date are history |
| `lapse_rate_mean` | every anniversary of the deferral from issue | those from the first at or after the valuation date | The projection makes no year before it |
| `lapse_dyn_factor`, `surr_charge_pp`, `surr_charge_at_m`, `cv_pp`, `cv_at_m`, `cv_pp_net`, `cv_net_at_m`, `db_pp_net`, `db_net_at_m`, `annuity_fund_pp`, `loan_pp`, `pols_death`, `annuity_due_life_factor`, `pols_if_frac` | `min` and `max` with the bound first, which lose a NaN | the same operands in the same order wherever they are numbers; a NaN that reaches the bound, or the bound that is NaN, kept | A NaN reaches the counts and the claims, and fails the checks |
| `pricing_basis`, `expense_basis`, `omega_age`, `mort_rate_at_age`, `lapse_rate_base`, `commute_factor`, `mort_anchor_ages`, `makeham_coeff` | the tables read as they stand | each table checked by `Data` before a value of it is read; a read below the mortality table refused naming the point | A blank rate is NaN, a key written as text or repeated a `KeyError` only where a projection reaches it, a step gapped a wrong rate, an anchor outside the graduation check's domain a bare error or a law the anchors do not give |
| `Data.model_point_table`; `Data.mort_ages`, `Data.omega_ages`, `Data.lapse_rates`, `Data.pricing_values`, `Data.expense_values`, `Data.commute_last_year`, new | the tables read as they stand | each checked, the model point table by its rules and each assumption table by its own | `Annuity_JP_S` projects what it should refuse, its third defect below |
| `Data.mort_table`, `Data.mort_anchor_table`, `Data.lapse_table`; `Data.mort_table_rows`, `Data.mort_anchor_table_rows`, `Data.lapse_table_rows`, new | each file read indexed by its keys and sorted | the rows of the file, read once in the order of its lines, indexed and sorted, the value unchanged | Each table's check names the file's lines, which the sorted table has lost |
| `result_pols` | — | `pols_new_biz` added | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |
| `claims`, `pols_death` (S's first defect) | the 死亡給付金 on every death after the guarantee | the same, kept | `Annuity_JP_S` holds the formula; the fix goes to `Annuity_JP_S` first |
| `pols_death`, `pols_commute` (S's second defect) | with no guarantee, the commuted counted as deaths at the switch | the same, kept | As the first |
| `mort_rate`, `pols_if_frac` (S's fourth defect) | lives left at the frame's end at a payout factor below 1 | the same, kept | As the first |
| `av_pp`, `loan_pp`, `div_acc_pp`, `annuity_amount_pp` (S's fifth defect) | below 0 at an `expense_loading` of 1 | the same, kept, each state a policy in force cannot have refused | As the first |

Every `min` and `max` the projection takes keeps `Annuity_JP_S`'s operands in its order
wherever they are numbers, and keeps a NaN that reaches it, so that a check reading it
fails. The mortality cap, `min(q, 1.0)`, takes its bound second, so a NaN rate stays NaN
there as it stands; every other bound is tested for NaN before the `min` or `max` reads it,
`Annuity_JP_S`'s forms losing a NaN there: a NaN 死亡給付金 would otherwise read as no cap
on the 解約返戻金, a NaN survival as the guarantee's 1, and a NaN fall in the count as no
deaths.

`Annuity_JP_S` has five defects this model meets:

1. **The life form pays the deferral 死亡給付金 on every death after the guarantee.**
   `claims(t, "DEATH")` is the 死亡給付金 at the elapsed policy month, `ρ P m` in payout,
   net of the balances, times `pols_death`, which books every death of the guarantee in
   its last month: on point 4, ¥670,306.58 in month 359, and ¥3,112,343.56 over its
   payout against ¥3,496,190.60 of annuity; on point 9, ¥1,649,842.64. No check fails
   and no golden pins it. Both models keep it, so that the twins hold, and the rows past
   the guarantee, 18 and 28, pay it on each death.
2. **With no guarantee and a partial commutation, the commuted are paid as deaths.** At the
   switch the count falls by the commutation, which `pols_death`'s fall reads as deaths,
   so they are paid the 死亡給付金 and no lump sum. Both models keep it; the splice's
   variant without a guarantee, at its switch, holds it.
3. **`Annuity_JP_S` projects what it should refuse.** `tax_rider()` has no caller, so a
   point claiming the rider with five instalments projects; `bool` reads a blank flag, and
   any text in a flag column, as True; a blank `rate_new` is lost in `max(0.0, ·)`; a blank
   dividend rate or death-benefit ratio raises `int(nan)` naming nothing; `int()` truncates
   30.6 to 30; a commutation rate of 1.5 drives the count to −0.153 with every check
   passing; a guarantee past the terminal age pays 58 of 60 instalments while the instalment
   check, summing beyond the frame, passes; and its graduation check, on anchors outside its
   domain, raises naming nothing, `ZeroDivisionError`, `OverflowError`, `TypeError` or
   `ValueError`, or fits a law through ages it does not take and passes. `Data` refuses each
   by name, a model point by the first rule it breaks, on the rows S's run of it leaves, and
   an anchor before any point reads it.
4. **At a payout best-estimate factor below 1, lives are left at the frame's end.** The
   life form's frame ends in the first month of the terminal age, whose rate of 1 takes
   every life at the shipped factor, 1.10; below 1, which the factor's domain accepts, the
   last month's survivors are carried out of the frame with no cash flow after it. Both
   models keep it.
5. **At an `expense_loading` of 1, which its domain accepts, the fund falls below 0, and
   what is read from it with it.** No net premium reaches the fund, which the death
   benefit's cost takes below 0 from the first anniversary, and `Annuity_JP_S` carries it
   on: the loan drawn at anniversary 20 is half a 解約返戻金 below 0, the dividend declared on
   the fund accumulates below 0, and the 基本年金額 struck from a 年金原資 floored at 0 and
   that dividend is below 0, −¥700 on point 1, or 0 where the quotient is above −1, on
   point 5. Restated in force, a state no policy can have is refused by the first rule it
   breaks: a 契約者貸付 below 0, after the draw; without the loan's rows, an accumulated
   dividend below 0; and without the dividend's, a 基本年金額 below 0 on a point in payout
   before the draw, whose switch comes at or before it. The rest, the fund and the
   基本年金額 below 0, are read, each frame continuing `Annuity_JP_S`'s. Both models keep it.

`Annuity_JP_S`'s published fund `av_at_m` falls to 0 over the first payout year from the
fund at the switch, `av_pp(n_y)`, ¥5,739,691.90 at month 421 on the anchor cell, and its
loan compounds on in payout, capped at `av_pp(n_y)`, the fund before the loan and the APL
are taken from it: both are its semantics, kept, a point in payout reading `av_pp(n_y)` from
`av_pp_prev_anniv_init` for both.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (JPLIB-SEC-PLAN.md J2, M18). Compiling
changed how each cell reads its inputs and spells its codes, and no number: what its reports
computed on each committed point was frozen before the change, and they still compute it, to
1e-12 of each column's largest value (*Tests*, below); and every value the in-force model
cached on the committed points, at payout best-estimate factors of 0 and 0.5 and an
`expense_loading` of 1, on the history tests' rows, at the contract's longest covers, at the
edge of the graduation check's domain and on the full splice grid, its priced variant among
it, 11,271,109 of them, every code of each cell among them, was this one's, bit for bit and
kind for kind, when the change was made, the three cells added aside. At each setting
`proj_len()` refuses that the tests set, the frame was refused in both, in the same words,
and every cell asked on its own past that check computed what it computed then; and past the
frame every cell did too, but one: the death-cover table's graduated rate at an age outside
its anchors, which no frame reads, where `Annuity_JP_S`'s `max` or `min` of no anchor raised
`ValueError` naming nothing, and which this model refuses by name, the point, the side and
the age. At the C step's review, `Data` came to refuse by name the three zero divisors the
tables and the point's columns decide, on which both engines had raised `Annuity_JP_S`'s
`ZeroDivisionError`, naming nothing (*The in-force interface*, above); no number moved. Cell
by cell, at every argument a full modelx sweep evaluates and at every code, the compiled
model computes what modelx computes, bit for bit, on the committed points, on the points of
the splice grid, which take the branches they do not, on the seventh variant, whose loan
binds its cap in the 据置期間, at the contract's extremes, at the edges of the in-force
interface, of the References' domains and of every range `Data` holds, where lives are left
at the frame's end, on the history tests' rows, on keys written as floats, on assumption
tables longer than the contract and on the mortality table moved whole to far ages. The
compile tests hold it so on x86-64, and to 1e-12 relative elsewhere, where no run has shown
it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py individual_annuity                     # in place, beside the model
python build_sec_cy.py individual_annuity --out /tmp/annuity  # elsewhere, with the CSVs
```

The tool exports the model to `Annuity_JP_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `Annuity_JP_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/individual_annuity")       # the directory holding the build
from Annuity_JP_SEC_nomx_cy import mx_model as model
model.Projection[11].result_cf()                        # point 12, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made, and
keeps the values it computes until it is deleted; the base `Projection` and `Data` keep
theirs for good. So a Reference set on `Projection` after it has computed, `roll_fwd_tol`
say, leaves every value computed before as it was, in the base `Projection` and in every
ItemSpace made before, and only an ItemSpace made afterwards computes with it. Set every
Reference on a model just imported, before anything is computed, where modelx would
recompute; a test holds the compiled model to this.

A build takes about two minutes with gcc, 121 s here, and needs modelx-cython, which
needs a C compiler, so the models do not require it: `pip install modelx-cython`, or
`pip install -r requirements-cython.txt` in the source repository, which pins the release
the compile tests run. `run_sec.py --cython` builds in place when it finds no build, or one
older than the model, the sample, the spec or the tool, and `--build DIR` runs a build made
with `--out DIR`. Nothing a build writes is committed. All of it derives from committed
files, and an extension module is built for one operating system, processor and Python
(`_mx_classes.cpython-313-x86_64-linux-gnu.so` here); in place, `.gitignore` covers all of
it. The tool is the library's own, so lifelib and a `lifelib.create()` copy build as the
source repository does.

### What compiling changed, and why

A compiled cell is fast when its body is C, and types alone do not make it so: a cell whose
body still looks a value up in a DataFrame or compares text runs Python under its C
declaration. So each input now reaches a cell as a number, as uslib's `Term_US_SEC` was
taught first (USLIB-SEC-PLAN.md R1 to R17), uklib's `Term_UK_SEC` after it, and jplib's
other eight SEC models before this one:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from 0,
  as `BasicTerm_SC` is: `Projection[11]` is point 12, and `point_id()` returns the label,
  which every refusal names, and which no other cell reads. The position is what indexes the
  vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element: `issue_age()`
  is `int(data.issue_age()[idx])`. Compiled, the vector is a typed memoryview, and the read
  is a load from memory. The count, the three rates of the basis and the seven columns of
  opening state are vectors too, each blank NaN, where the column is blank by design and no
  formula reads it.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the sex into the row of the mortality
  tables it selects, `sex_code`, M 0 and F 1; the payout form into a flag, `is_life_form`, 1
  where it is `life_guar`, `Annuity_JP_S`'s `payout_form() == "certain"` negated; and each
  flag column, `tax_rider`, `apl_on` and `loan_on`, into an int, `bool` of the value as
  `Annuity_JP_S` reads it, which `Data` holds to True or False, or 0 or 1. `policy_id` and
  the generator's three columns stay labels, which no formula reads. Each decodes as
  `Annuity_JP_S` reads the column, which a test holds on every value a column can hold, and
  what it cannot hold it refuses (below).
- **Tables indexed by integers.** The two mortality tables are `mort_table_array`, by table
  and sex, row `2 × table + sex` in the codes' numbering below, and by attained age, each
  row held from its own first age, `mort_age_first`, 18 on the death-cover table and 50 on
  the payout table as shipped, and as wide as the longest row; each row's terminal age is
  `omega_age_array`, from the anchor table. `mort_rate_at_age` tests the terminal age first,
  at and past which the rate is 1, then the first age, below which it refuses by name, and
  reads the row at the age less its first. The anchors are `mort_anchor_age_array` and
  `mort_anchor_rate_array`, by table and sex and by anchor in age order, beside each row's
  count. The lapse table's premium-paying steps are held as rows, `lapse_step_years` and
  `lapse_step_rates`, beside their count, and `lapse_rate_base` reads the last step at or
  below the completed policy years by a loop over them, as `Annuity_JP_S`'s
  `max(y for y in seg.index if y <= d)` does; the 据置期間's rate and the zero before the switch
  are a number each. The commutation factors are `commute_factor_array`, by the instalments
  given up, from 1 to the table's last key, `commute_last_year`, 14 as shipped, past which
  `commute_factor` computes the implied annuity, as `Annuity_JP_S` does. Each pricing and
  expense item is a number, `surr_charge_years` and `loan_draw_year` ints. No array is sized
  by a key a file gives (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*): a vector of
  the lapse steps by policy year would be as long as the last key, and a mortality table
  padded from age 0 as long as its last age, each of which `Data` accepts to `2**53`. The
  padding of a row shorter than the longest, or of a count of anchors below the most, holds
  NaN, or −1 in an int array, and nothing reads it.
- **Codes.** A timing, a kind or a mortality table, which `Annuity_JP_S` spells as text, is
  an int Reference named as the text: the count's timings `BEF_NB = 0`, `BEF_DECR = 1`,
  `BEF_LAPSE = 2` and `AFT_DECR = 3`, in the order of their instants within the month, and
  the fund's within its year numbered on from them, `BEF_PREM = 4`, `AFT_PREM = 5` and
  `AFT_INT = 6`, so that no code names two timings; the kinds `ANNUITY = 0`, `DEATH = 1`,
  `LAPSE = 2` and `COMMUTATION = 3`, in `result_cf()`'s order; and the tables
  `DEATH_COVER_2018 = 0` and `ANNUITY_PAYOUT_2007 = 1`. A call reads as before, less the
  quotes: `pols_if_at(t, BEF_LAPSE)`, `mort_rate_at_age(ANNUITY_PAYOUT_2007, 70)`, and
  `mort_table_name(t)` returns the month's table as its code. A string argument would give
  the cell a dictionary for a cache, where a code indexes a C array, so codes are numbered
  from 0 without a gap.
- **The claims' total, a code of its own.** `Annuity_JP_S` totals its four kinds as
  `claims(t)`, its `kind` defaulted to `None`, with `sum()`. A default compiles as a keyword
  parameter the typing guard refuses, and `None` is no C integer, so the total is
  `claims(t, ALL)`, `ALL = 4`, and `net_cf` reads it. It adds the four left to right from
  0.0, in `Annuity_JP_S`'s order, one IEEE addition at a time in either engine, where
  `sum()` compensates from Python 3.12 and adds left to right on 3.11. The two agree to the
  last bit wherever at most two kinds are not 0, the sum of two numbers being their one
  rounded `+`, compensated or not, and no month pays three on a point `Data` accepts: the
  deferral pays deaths and lapses; the switch its first instalment beside the commutation,
  or, on the life form with no guarantee, whose commuted value is 0, beside the deaths; and
  the life form after its guarantee its instalments beside the deaths. So the total is
  `Annuity_JP_S`'s on every Python, 3.11 among them, no loop compensates it, as
  `Cancer_JP_SEC`'s does, and no test skips on 3.11. A test holds the total to the four
  added left to right and to their `sum()` by `float.hex`, and finds no month paying three
  kinds, in every month of every committed point and of every row the splice compares, and
  holds it to `Annuity_JP_S`'s `claims(t)` itself on the twins; the compile tests hold it
  there compiled.
- **The payout law a coefficient at a time, and the graduated rate a formula.**
  `Annuity_JP_S`'s `makeham_coeff(table)` returns the Makeham law's three coefficients as a
  tuple, which no C cell holds, so `makeham_coeff(table, k)` returns the `k`th, 0 to 2, each
  computed as `Annuity_JP_S` computes it. `mort_rate_graduated(table, x)`, the rate the
  graduation check compares with the table's, computes the law at the age it reads, or on
  the death-cover table the log-linear interpolation between the anchors either side,
  rounded to five places, as `Annuity_JP_S` does, with Python's `math.log`, `math.exp` and
  `round`. A table of the rates by age would be sized by the ages a frame reads, which
  `omega_age_max` decides and `Data` cannot read (USLIB-SEC-PLAN.md R16), and a table that
  is a formula of its key stays a formula (JPLIB-SEC-PLAN.md §4, *Decided at the review of
  M14*). The registry admits the calls in those two cells alone, by their dotted names,
  `"python_calls"`, each `math` call wrapped in `float(...)` so that every local stays a C
  double, and a compile test reads the generated C to hold that no other formula reaches a
  module and none computes on a Python object. Every other builtin a formula calls outside
  its refusals, `int`, `float`, `abs`, `min` and `max`, Cython turns into C on C numbers,
  and the checks' `all` over a `range` into a loop. Each refusal of a cell a chain recurses
  through, and of the cells of a code, is one constant message, formatted in no cell
  (UKLIB-SEC-PLAN.md K12).
- **The 基本年金額's whole part, in floats.** `Annuity_JP_S` strikes B down to `annuity_round_to`
  with `float(int(q))`, the quotient's whole part toward 0, through a Python integer of any
  size. A C integer would overflow past `2**63`, which a premium `Data` accepts takes the
  quotient to, and a floor would part from it below 0, which an `expense_loading` of 1,
  which `Data` accepts, takes the fund to. So `annuity_amount_pp` takes the whole part in
  doubles, the quotient's size less its fraction, its sign kept, the same double on every
  finite quotient; a NaN raises `ValueError` and an infinity `OverflowError` in `int()`'s
  words, each tested before the arithmetic, as `Annuity_JP_S` raises them, where a compiled
  cast would not. The factor is above 0, `Data` refusing by name the payout rate too small
  to move 1 that would make it 0 (*The in-force interface*, above). A test holds B at
  quotients below 0 and past `2**63`, compiled and in modelx.
- **A power past the largest float.** Python's float power raises `OverflowError` past the
  largest float, where C's `pow` gives an infinity. Each power whose base an input the model
  accepts can take past 1 far enough, expense inflation's, the payout 予定利率's discount and
  the Makeham law's `c ** x`, calls Python's own power where its result is infinite from
  finite operands, so that the compiled model raises the platform's message as modelx does
  (uslib's *Record — M22* form), rather than carry an infinity on, at the cell that meets
  it. Every other power is a monthly rate, of mortality or of lapse, whose base lies from 0
  to 1.
- **Reporting cells stay Python.** `model_point()`, the label accessors `sex()` and
  `payout_form()`, and the two reports return a table row, text and DataFrames, for a
  reader, for `run_sec.py` and for the comparison with `Annuity_JP_S`. No other cell calls
  them, so they cost the projection nothing. `sex()` and `payout_form()` validate their
  column, as `Annuity_JP_S`'s do, on a column `Data` holds to its codes, and compile to
  `str`. The seven checks compile to C, each a `bint`. The four engine cells,
  `pricing_basis(item)`, `expense_basis(item)`, `mort_anchor_ages(table_name)` and
  `lapse_rate_mean(weighting)`, of a text parameter, compile with a dictionary for a cache,
  keyed by the text: no compiled cell calls them, and `Data` holds each item, the anchors
  and the lapse steps as numbers for the cells that do.

The `Data` docstring lists its 64 vectors, arrays, extents and parameters, each with the
column or file it comes from. The readers, the input directory and the tables' checks stay
Python, returning DataFrames, a path and the rows, and no `Projection` cell but
`model_point()` and the engine cells reads them. Every other cell of `Projection`, 115 of
its 124, returns a C `bint`, `long long` or `double`, and caches a single value, or a C
array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,395 by `t`, of `double`, `long long` or `bint` | the 36 cells of `t` alone: every count and share, every rate, factor, premium and cash flow, the instalment, the loan's draw, the policy clock, its years and attained ages, the month's table, the checks' six monthly residuals, and the flag `is_active` |
| a C array of 1,395 by 7 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 108 by `s` | the 14 cells of an anniversary: the fund and the premium it credits, the death benefit and the 解約返戻金 with its 解約控除, each beside its value net of the balances, the APL's balance and whether it is engaged, the loan, the dividends credited and accumulated, the 予定死亡率 and the fund's residual |
| a C array of 108 by 7 | `av_pp_at(s, timing)` |
| a C array of 1,274 by `u` | the six values at an elapsed policy month |
| a C array of 77 by `j` | `commute_factor(j)` |
| a C array of 2 by `table`; of 2 by 127 | `omega_age(table)`; `mort_rate_at_age(table, x)`, `mort_rate_graduated(table, x)` and `makeham_coeff(table, k)` |
| one `bint`, `long long` or `double` | the 51 other cells without a parameter: the point's numbers, flags and opening state, the ends of its frame, the switch, the 年金原資, the factors, B and the commuted value, and the seven checks |
| a dictionary keyed by text | the four engine cells |
| a Python object, or `str` | the five reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary but the engine cells'.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell the
run never calls compiles as a Python object. So `sample_sec.py` runs the two reports and the
seven checks on every committed point, and then the cells no report or check reaches:
`model_point()` and the two labels; `point_id()`, which only a refusal names; `tax_rider()`,
the rider's check, which no formula calls; `pols_if_init()`, the count at the valuation
date, which the count's share reads in its place; `policy_year(t)`, a label of the month, in
every month; `db_pp_net(s)` and `cv_pp_net(s)`, the anniversary values net of the loans,
whose monthly readings the claims read instead, at every anniversary from `d_0` to the end
of cover; each cell of a code at every code it takes, the count at its four timings and the
claims at their four kinds and their total in every month of the frame and the month after
it, and the fund at its three timings at every anniversary; `annuity_fund_pp()`, so that
`Data`'s `fund_unknown`, which it returns on a point valued after the switch, is called too;
and the four engine cells, at each item, table and weighting. It runs the committed points
alone: the export reads the CSVs of the directory the build is made in, which in place is
the product directory. The committed points leave branches untaken: the loan at its cap in
the 据置期間, the seventh variant's; a NaN through each bound; a power past the largest float, a
survival to the switch below the least float and B's quotient not finite, which the refusals
reach; and the contract's longest covers. That still types every cell, because every branch
of a cell returns the one type its others return, a count a float in every branch, `0.0` or
`False` outside cover, and on points that take those branches the compiled model computes
modelx's numbers (above). The sample also raises the recursion limit, which modelx raises
and its export does not (*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and in
the month after it, `t = proj_len()`, which the roll-forward reads and the compile tests'
full sweep evaluates every monthly cell at; plus one because the index starts at 0, and no
more, but where two 2-D caches of one outer size share one inner width. The longest cover is
the female life form issued at `issue_age_min`, 20, covered to the payout table's terminal
age for her, `omega_age_max`, 126: 1,273 months.

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,395 | 1,394. The longest cover issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, ends at 1,393 months, `t = 0 … 1,392`; the month after it, 1,393, has the roll-forward's residual, which reads the count carried into 1,394: `12 × (omega_age_max − issue_age_min) + 1 + future_horizon_mth + 1` |
| `t`, `timing`; `t`, `kind` | 1,395 by 7 | `t` as above, by the four timings, 0 to 3, and by the four kinds and their total, 0 to 4, both widened to the timings' numbering, 7: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them through one temporary, which gcc and clang refuse to share between two widths (USLIB-SEC-PLAN.md §7.2; UKLIB-SEC-PLAN.md §6.3, *Record — M8*). So the timings 4 to 6, and the kinds 5 and 6, inside the width, are codes the count and the claims refuse, in either engine |
| `s` | 108 | 107: `proj_years()` at the longest cover, its 107 policy years, at the end of the last of which the fund is read: `omega_age_max − issue_age_min + 1`, which does not grow with the horizon |
| `s`, `timing` | 108 by 7 | `s` as above, by the fund's three timings, 4 to 6, so that the codes 0 to 3 are timings the fund refuses |
| `u` | 1,274 | 1,273: the elapsed policy month at the end of the longest cover's last month, `duration_mth(t) + 1` there, `end_mth()`: `12 × (omega_age_max − issue_age_min) + 1`, which does not grow with the horizon |
| `j` | 77 | 76: the instalments a commutation gives up, the certain form's longest, from `annuity_start_age_min`, 50, to `omega_age_max`, 126 |
| `table` | 2 | the two table codes |
| `table`, `x`; `table`, `k` | 2 by 127 | the attained ages, 0 to `omega_age_max`, 126, at which a rate is read or graduated; and the law's three coefficients, `k` 0 to 2, widened to the ages' 127, since the two share their outer size. So a `k` of 3 to 126, inside the width, is a coefficient `makeham_coeff` refuses |

`proj_len()` refuses an issue age below `issue_age_min`, a start below
`annuity_start_age_min` and a payout table's terminal age above `omega_age_max`, and `Data`
a point issued more than `future_horizon_mth` months ahead and a guarantee or a certain
period past the payout table's terminal age, so no report on a point the model projects runs
past these caches. Those three References and the horizon are the contract the sizes are
derived from; the assumption tables bound none, since each cell reads them through `Data`'s
arrays, sized from each file, which a compile test holds on tables running past the
contract's ages and years, and the graduated rate, which `mort_rate_graduated` computes at
every age, bounds none either. Lower `issue_age_min` or `annuity_start_age_min`, raise
`omega_age_max`, or lengthen the horizon, and a report can run past the caches in the
compiled model alone: an argument past its size raises `IndexError`, naming nothing, where
modelx projects. Each needs the sizes derived again, as `spec_sec.py` derives them, and a
rebuild.

The spec gives no return type: each label refuses a column that is not text, read past
`Data`'s checks, as `Annuity_JP_S`'s does, so each compiles to `str`, and every other cell
the sample calls returns one type in every branch.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `step` in `lapse_rate_base()` or `row` in `mort_rate_at_age()`, stays
a Python object, though the cell is typed; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly
rate of mortality and of lapse here, is a complex power, which gcc computes with `cpow`
rather than `pow`, and its last bits can differ from Python's; and gcc fuses a multiply and
an add where the target has the instruction, one rounding where Python rounds twice, which
would part a fund or a count from modelx's in its last bits. The tool's docstring has the
detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the measurements
that put each there. With all four, every compiled value here agrees with modelx bit for
bit. The compile tests hold each directive in the module's first line, and a static test
holds the tool's line to the two and no other: `cdivision=True` would make `//` and `%` on C
integers truncate where Python floors, which only a full sweep would meet, through a future
point's `duration(t)` and `policy_year(t)` before issue, and `boundscheck=False` or
`wraparound=False` would change what an `idx` outside the table reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 961,304
bytes, the type's basic size, which holds every cell's cache: the 36 caches of `t` take
597,060 bytes of it, values and flags, and the two of 1,395 by 7 take 234,360. Deleting
it, `del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference
cycles, and only Python's cyclic collector frees it. That is why `run_sec.py --block`
collects after each release, in its frame pass and in its projections (*Run it*, above),
and a test runs the compiled runner on the committed points and finds no ItemSpace but the
base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no limit
raised. What it needs is stack. At the longest frames `proj_len()` admits, the female life
form issued at 20, the youngest issue age, and covered to her terminal age, 126, 1,273
months, and beside it the certain form deferred to the deferral table's terminal age, 113,
and paid for 13 years, 1,272 months, issued now or 120 months on, a cold call in the frame's
last month runs its chain back to `t_entry()`, one cell a month and at most 11 more in
modelx, which a test holds: the annuitant's survival, `lives_if`, 1,277 cells deep, and the
certain form's `net_cf`, through the count's share over its 93 years of deferral, 1,127.
Compiled with gcc, each head on a row and in a child of its own, `Data` read at the chain's
foot, the certain form's `net_cf`, its count at `BEF_NB` and its share, `pols_if_frac`, need
the most, between 240 and 248 KiB: they ran on a thread of 248 KiB and not of 240. The
annuitant's survival needs between 216 and 224 on either form, the life form's `net_cf`,
count and share between 136 and 144, the certain form's fund at the switch and its loan
between 64 and 72, and every other head between 24 and 40, alike issued now or 120 months
on. With `Data` read first, the certain form's three need between 232 and 240 KiB, the
survival between 208 and 216, and every other head within 8 KiB of its need above; and every
head in one child, `Data` read by the first, between 232 and 240. That leaves 1 MiB 4.13
times what the deepest chain needs, where JPLIB-SEC-PLAN.md K15 asks for twice, so no chain
is blocked by policy year; at uklib's CI factors of 1.6 to 3.2 it would need 397 to 794 KiB
there, which a dispatched `cython_jp` run is to show. A test runs every chain head at the
longest frames, issued now and 120 months on, in a thread of 1 MiB, the stack Windows gives
a program's main thread unless the program is linked for more, and again on the main thread,
which is where `run_sec.py --cython` runs. MSVC's frames may be larger than gcc's, and the
`cython_jp` CI job, which runs the test on Windows too, is the check on them. The export
recurses in Python instead: the same calls need a recursion limit there of up to 2,574, the
annuitant's survival on the life form, and the reports and checks, which run in ascending
`t`, 852, so `sample_sec.py` sets 11,000, four times the first, rounded up to the thousand.

### What it refuses

The compiled model refuses what modelx refuses, with the same message, and nothing more.
modelx raises its `FormulaError`, which quotes the error; compiled, the error itself
propagates. A test holds the in-force suite's refusals to modelx's, compiled, message for
message, on a table labelled otherwise than by position: each malformed row of the table,
each assumption table a reader cannot read, each point the contract does not issue, each
Reference refused off its domain, NaN and infinity among it, every check at a tolerance that
is not a number, a horizon below a future point, a point past its cover, a state after every
policy has left, a read below the mortality table, a payout table past `omega_age_max`, each
zero divisor the inputs decide, each power past the largest float, each raise of Python's
arithmetic, and what the vectors cannot hold, in a cell typed `long long` or `double` as in
a Python one.

A message prints each Reference it refuses as `float()` of it, and each bound it names as
`int()` of it, as the compiled model holds them: so a bound written as a float,
`issue_age_max` 55.0 say, prints 55 in both engines, which a test holds for each bound a
refusal prints. Each int Reference, the contract's `issue_age_min`, `issue_age_max`,
`annuity_start_age_min` and `omega_age_max`, and `Data`'s `future_horizon_mth`, is a C
`long long` compiled, and a float set on one is truncated as it is set: `issue_age_min` 20.5
runs compiled as 20, and the horizon 12.5 as 12, where modelx refuses each on every point,
as not a whole number of years or of months. That changes which points are refused, and
never a number of a point both engines accept, since modelx accepts each only whole, as the
compiled model holds it. So set each as a whole number. One not finite cannot be set
compiled at all: NaN raises `ValueError` and an infinity `OverflowError` as it is set, where
modelx refuses it by name on every point (a test holds both, and holds its list of these
values to exactly those of an int Reference the refusal cases leave out). A tolerance not
finite is refused alike in both.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; and, as
  since the in-force step, an age, a term or a duration that is not whole, or is `2**53` or
  more in size, which an int64 vector cannot hold whole and numpy would cast without a word,
  a code that names no sex or payout form, and a flag other than True or False, or 0 or 1. A
  key written as a float, an age `65.0`, is read by its value, as `Annuity_JP_S`'s lookups
  match it, and an assumption table's key `2**53` or more in size is refused, naming the
  file, the column and its lines.
- A key below the mortality table, by the one cell that reads it, naming the point, where
  `Annuity_JP_S`'s lookup raised `KeyError`:
  `mort_table.csv has no death_cover_2018 rate at attained age 30 for sex M; its first age is 31`,
  from `mort_rate_at_age`, on a table that starts at 31. Above it no frame reads, the
  terminal age closing cover.
- The death-cover table's graduated rate at an age outside its anchors, which no frame
  reads, by name, the point, the side and the age (above).
- Each zero divisor the tables and the point's columns decide, by `Data`, naming every point
  at fault (*The in-force interface*, above); and a survival to the switch below the least
  float, B's quotient not finite and each power past the largest float, each with Python's
  message, by the cell that meets it (above).
- A timing, a kind, a table or a coefficient no cell takes, by the cell, each by one
  message: `invalid timing`, `invalid kind`, `invalid table`, `invalid coefficient`.

An argument outside a cache raises `IndexError` in the compiled model alone: `net_cf(1395)`
or `net_cf(−1)`, and the count at `t = 1395`, which modelx answers with 0, the month being
outside the frame; `pols_if_at(t, 7)` and `claims(t, 7)`, which modelx refuses as a timing
and a kind it does not take; the fund at an anniversary of 108, and at −1, and the values at
a policy month of 1,274 or −1, which modelx answers with 0 or with what its recursion reads
there; `commute_factor(77)` and `commute_factor(−1)`, which modelx answers with the implied
annuity and with 0; a table code of 2 or −1, which modelx refuses as `invalid table`; a rate
at an age of 127, which modelx gives as 1, or the law's, and of −1, which it refuses naming
the point; and `makeham_coeff` at a `k` of 127, which modelx refuses as
`invalid coefficient`. So do four cells inside their own caches that read past another's:
`mort_rate_pricing(s)` at an attained age of 127 or more, which reads the rate there, past
the ages' cache, where modelx gives 1; and on the longest life row
`pols_if_at(1394, AFT_DECR)`, and on that row the two roll-forward residuals at 1,394,
inside `t`'s cache, which read the count, or the survival, at 1,395, past it, where modelx
gives 0, as on every row. An `idx` past the last row is refused in both, with an
`IndexError` at the first read of a vector, and `Projection[-1]` reads every vector at its
last element in both, so it is the table's last point, under that point's own `point_id()`;
the compiled refusal test holds both against modelx.

An annual rate above 1 is not refused but capped, in both: `mort_rate` and `lapse_rate` cap
the product at 1, the bound second, as `Annuity_JP_S` does, and a compile test holds the two
engines equal at the contract's extremes, where the mortality cap binds at the terminal age.
A NaN would stay NaN through the caps and through every other `min` and `max`, in both: a
cap is a comparison that keeps the value unless the bound is smaller, and each of
`Annuity_JP_S`'s operands that would lose a NaN is tested for it first. A test sends a NaN
through each of them, and through each check's residual at both ends of its range, on a
build of its own, and finds each value compiled what modelx computes, and each check failing
on a NaN.

### Speed

`python tools/bench_sec_cy.py jplib/individual_annuity` builds the model into a temporary
directory and times one block run on three engines: modelx, the export and the compiled
model. Each engine runs the committed table repeated, in a process of its own, as
`run_sec.py --block` runs a block, each point projected and then released. `net_cf` is
`net_cf(t)` summed over the frame, the projection alone, as `basiclife/BasicTerm_SC` is
timed on its `pv_net_cf()`; `result_cf` is the report `run_sec.py` prints, which builds a
DataFrame for each point. Each run of the tool takes the fastest of three runs of each
engine and loop. The tool was run on one build of the model, `--build`, until three of its
runs had every engine's run start below a 1-minute load of 2, as the tool reports it; each
time below is the median of those three, with the range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 0.352 ms (0.334–0.383) | 1.08 ms (1.05–1.09) | 88–89 MB |
| export | 600 | 3.88 ms (3.71–4.29) | 4.85 ms (4.68–4.96) | 88–89 MB |
| modelx | 120 | 162 ms (151–162) | 177 ms (168–182) | 137–141 MB |

On `net_cf` the compiled model runs 11.0 times its export (9.7 to 12.2 over the three), and
on `result_cf`, where reading the report's columns and building the DataFrame take more than
two-thirds of its time, 4.5 times (4.3 to 4.6); it runs 460 times modelx on `net_cf` (394 to
484) and 163 on `result_cf` (154 to 169). The committed frames average 382 months, 11,461
over the 30 points: a month costs about 0.42 ms in modelx and 0.92 µs compiled. Each month
carries the count at its four timings and the annuitant's survival, and each anniversary the
fund at its three timings with its 自動振替貸付, 契約者貸付 and dividend balances, in an ItemSpace of
0.96 MB, which is allocated and cleared, then freed, in turn. The release keeps a block
flat: the compiled model's peak grew by less than 0.1 MB over its 6,000 points in every run,
where modelx's grew by 48 to 51 MB over its 120. Reading the seven files and building every
`Data` vector and array for those points took 0.21 to 0.32 s, and asking each of the
compiled block's 6,000 points for its frame, the runner's first pass, 0.13 to 0.17 s, each
point's `proj_len()` checking the References, its contract and its opening state. Every
engine, loop and run summed `net_cf` over a copy of the table to the same −45,307,032.797,
to 1e-9 relative.

Measured on 2026-12-15 on a machine running nothing else: 4 CPUs (an Intel Xeon at
2.10 GHz), the engines' runs starting at a 1-minute load between 1.00 and 1.13; Linux,
Python 3.13.18 and gcc 13.3.0, with modelx 0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy
2.5.3 and pandas 3.0.5, on one build of the model, `--build`.


## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`Annuity_JP_S`'s nine points, every cell `Annuity_JP_S` caches agrees with this model's at
the same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so
every golden of `tests/test_individual_annuity_jp.py` holds here with no number copied. It
also holds the family's other rules: every frame opens at `t = 0`, `pols_if` is the
`"BEF_DECR"` count, new business enters once, and nothing happens before issue.

`tests/test_individual_annuity_jp_sec.py` holds the rest:

- **The splice**: each S point and its variants, restated in force at months that straddle
  the product's events — the first months, the first cash value and the second premium, the
  解約控除 run off, the crossover, the last premium and the 払込満了, the lapse at 0 before the
  switch, the switch, the instalments after it and the last, the guarantee's end and the
  mortality cap at the terminal age, the APL engaging and failing, the loan's draw, its
  first year and its cap, and the dividends — continues its S projection from there, in
  every cell, with the loan, a dividend, the dynamic lapse and a partial commutation
  switched on everywhere and expense inflation at 0. The variants are the life form with the
  APL in its payout, a guarantee of five years and one of none, the female life form, the
  dynamic lapse at its cap and five instalments off the rider; a seventh, on a pricing table
  that draws the loan whole, holds the loan at its cap in the 据置期間. The default run's core
  reaches both sides of the loan's cap on each of its branches.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover, the count's share in payout
  from the switch, and no cell a chain recurses through formats a refusal, whose code a
  compiled frame would hold at every level of the chain.
- **The count algebra**: the roll-forwards, `result_pols` against S's, the count scaled
  with every module on scaling every flow and moving no per-policy value, bit for bit, and
  the checks closing on ten million policies.
- **Validation**: each malformed model point table or assumption table refused by name, a
  row breaking two rules by the first, a `point_id` that is not a whole number below `2**53`
  naming every label at fault, the fund held 0 in the first policy year, and the graduation
  check's anchors outside its domain, its edge accepted and agreeing with `Annuity_JP_S`;
  each range held one float past its edge, each key held below `2**53` and refused at it, a
  key written as a float read as `Annuity_JP_S` reads it, and each table read the same with
  its rows in any order; each bound of the contract refusing the value just past it, the
  terminal age among them; each Reference refused outside its domain, NaN and infinity among
  it, and each whole one refused at a fraction; each state past a policy's leaving, and a
  loan past its cap, refused by the frame; each check failing a residual that is NaN, and
  passing no tolerance that is not a number; every state `Annuity_JP_S` reaches accepted in
  force, but the rows its policies have all left; the states S's defects take out of range,
  each refused by the first rule it breaks, those an `expense_loading` of 1 takes below 0
  among them, the rest read as `Annuity_JP_S` reads them; and each zero divisor the tables
  and the point's columns decide refused by name, on exactly the inputs on which
  `Annuity_JP_S` divides by 0, a row breaking two rules by the first, and each edge where it
  runs accepted and agreeing with it.
- **Regeneration**: the committed table is what the generator makes of `Annuity_JP_S`
  today.
- **History**: each opening column and each rate of the basis read and not recomputed,
  read from S under a pricing table and a dividend of its own, projected at the shipped
  ones and asserted by value, and worked by hand where it departs from what the tables
  give: the fund and the APL's balance at `d_0`, the loan, the dividends and the
  基本年金額 carried, the survival at the switch, and the three rates.
- The policy clock under the premium, the switch and renewal commission; acquisition and
  the initial commission on new business alone; expense inflation on the valuation clock;
  the mean lapse rate over the anniversaries from the valuation date, at both weightings;
  the claims' total in `Annuity_JP_S`'s order; S's defects kept in both models; the
  mortality cap binding in both, the lives left at a payout factor below 1 and a NaN that
  reaches a bound staying NaN; the recursions at their edges; the values outside cover;
  the block; an in-force extract without the generator's columns; the runner; the
  docstrings; and what the default run's core of the splice grid reaches.
- **The C step's representation**, in modelx: `claims(t, ALL)` is `Annuity_JP_S`'s `sum()`
  of its four kinds by its bits, the four added left to right, on every Python, and no month
  of a committed row or of a row the splice compares pays three kinds; every value each text
  column and flag can hold decodes as `Annuity_JP_S` reads it, each table and sex's rows of
  the mortality table among them; each padded array holds NaN, or −1 in an int array, where
  no file does, and nothing else, and its readers read inside it alone, to the last key and
  past it, each mortality table held from its own first age, on the shipped table and on one
  moved whole past any age a frame reads; the graduated rate is `Annuity_JP_S`'s, by its
  bits, at every age, on the shipped tables and on death-cover tables flat at a rate whose
  interpolation lands at a half of its fifth decimal, and refused by name where
  `Annuity_JP_S` raised without one; each `Data` vector is the int64 or float64, of the
  shape and from the column or file, the `Data` docstring's table states, each code the
  value the `Projection` docstring's *Codes* states, and each parameterless cell returns a
  Python number; `spec_sec.py`'s sizes and `sample_sec.py`'s recursion limit are what their
  comments derive; the runner rebuilds in place exactly when a source is newer than its
  build; a survival to the switch below the least float and B's quotient not finite raise
  Python's words; B is `Annuity_JP_S`'s whole part of its quotient below 0 and past `2**63`;
  and a label the vectors cannot hold and a code no cell takes are refused.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, the seventh variant's loan at its
  cap in the 据置期間 among it, at the contract's longest covers and its longest commutation, at
  the edges of the in-force interface, of the References' domains and of every range `Data`
  holds, below the shipped payout factor, where the frame leaves lives at its end, at B's
  quotients below 0 and past `2**63`, on the history tests' rows under their own References,
  on keys written as floats, on assumption tables longer than the contract and in any order,
  and on the mortality table moved whole, its first frame refused in modelx's words, bit for
  bit on x86-64; the commutation factors, the lapse steps, each mortality table, the
  guarantee, the certain form's instalments, the deferral's premiums and the loan hold at
  their edges; each 2-D cache is unpickled through a temporary of its own shape; only
  `makeham_coeff` and `mort_rate_graduated` reach a module, calling `math.log` and
  `math.exp` as `float(...)` of them, and no formula computes on a Python object, the
  graduated rate `Annuity_JP_S`'s at every age of the flat tables; on a build of its own a
  NaN sent to each bound stays NaN, and each check fails a residual that is NaN, as in
  modelx; it reads and refuses every state modelx does, and refuses what modelx refuses,
  message for message, every refusal of the in-force suite and every raise of Python's
  arithmetic among them, raises `IndexError` past its caches and past the table's last row,
  and holds or raises as an int Reference it cannot hold is set; the deepest cold call of
  every chain at the longest covers runs on a stack of 1 MiB and on the main thread; a
  Reference set late clears no cache; and `run_sec.py --cython` prints what modelx prints. A
  test with no compiler holds every C4 comparison's `also` to the codes each cell takes in
  modelx, row by row.

The default run covers a core of the splice grid, and of the tests that project committed
rows or Reference edges one at a time; `JPLIB_SEC_FULL=1` runs every case. The model's
fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is frozen
at the end of the module, and every later version, the compiled one among them, must
reproduce it, as this one does.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #jplib-std
<!-- END generated citation links -->
