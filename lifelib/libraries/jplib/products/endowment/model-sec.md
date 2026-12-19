# In-Force Implementation Notes

**Status:** Draft, 2026-12-07. `Endowment_JP_SEC` is [`Endowment_JP_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of any policy year, and policies to be written in the
ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`.
The product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models, in its two cells: the endowment cell,
養老保険, and the education cell, 学資保険, whose premiums the 契約者's death waives. This page
says what running in force changes, and how the model compiles. The suffix adds lifelib's
letters to `S`: `E` for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as
in `basiclife/BasicTerm_SC`: the same formulas compile under modelx-cython, from
`sample_sec.py` and `spec_sec.py` beside the model (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Endowment_JP_S` on another time axis, and it reads `Endowment_JP_S`'s assumption tables
> in place, every assumption unchanged: the contractual mechanics and the two anchor
> cells' premiums are sourced, and every other quantitative assumption is a **[std]**
> standardization, the mortality table a documented proxy for 生保標準生命表2018（死亡保険用）.
> Replace them with company data, and the policy value with a real 算出方法書, before
> drawing any conclusion from the numbers.

## Run it

```bash
python products/endowment/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/endowment/run_sec.py 13         # point 13: the 学資 anchor in force 133 months
python products/endowment/run_sec.py --block    # every model point, summed row by row
python products/endowment/run_sec.py 13 --cython # point 13 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute and a
half, and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than
the build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints the first twelve months of point 1, whose frame is `Endowment_JP_S`'s
point 1's month by month, which `run.py` groups into policy years, with the policy counts
behind them. Three lines to the same thing for point 13:

```python
import modelx as mx
model = mx.read_model("products/endowment/Endowment_JP_SEC")
model.Projection[12].result_cf()     # point 13, the table's thirteenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `Endowment_JP_S`'s takes a `point_id`: `Projection[12]` is point 13, and its
`point_id()` says so. `result_cf()` has `Endowment_JP_S`'s columns — `pols_if`,
`pols_if_pay`, `pols_wv`, `premiums`, `claims_death`, `claims_staged`, `claims_maturity`,
`claims_lapse`, `claims_ph_death`, `expenses`, `claim_expenses`, `commissions` and
`net_cf` — with one row per month from the valuation date, `t = 0 … proj_len() − 1`.
`result_pols()` sets out the counts behind it on the same rows: `Endowment_JP_S`'s
columns, with `pols_new_biz`, the policies issued in the month, second. `result_val()`
keeps the anniversary key, from the anniversary on or before the valuation date.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the two cells are "yoro hoken" and "gakushi hoken", the
契約者 the "policyholder", the 自動振替貸付 "APL", the 契約者貸付 "policy loan", and amounts are
in JPY.

The runner is `WholeLife_JP_SEC`'s, and `--build DIR` runs a build made elsewhere (*The
compiled model*). The tool goes with the library, into lifelib and into a
`lifelib.create()` copy, so `--cython` builds there as here.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the maturity date.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `duration(t) = duration_mth(t) // 12`, the
  anniversary that keys every contractual value, `policy_year(t) = duration(t) + 1`, the
  lapse table's key, and `age(t)` and `age_ph(t)`, the two lives' attained ages, the
  mortality table's. `end_mth()` is `Endowment_JP_S`'s frame from issue on that clock,
  `12 n`, the policy month cover ends at, and `maturity_mth()` its last month, `12 n − 1`,
  whose closing instant is the maturity date. The closed form needs no chain of calls.

The contractual values keep `Endowment_JP_S`'s **anniversary key** `k`, `k = 0` at issue:
`pol_val_pp(k)`, `cv_pp(k)`, `reserve_pp(k)`, the staged grid and their companions are
closed forms of `k`, on the point's own basis, and carry no state, so they are what
`Endowment_JP_S` computes at every anniversary. The balance on the same key carries state:
`loan_pp(k)` rolls forward from the balances the model point carries, from
`duration_init()`, `d0`, the anniversary on or before the valuation date, and reads no
anniversary before it. The first anniversary the projection makes is `anniv_first()`: `d0`
on a point valued on an anniversary, whose events there are month 0's, and `d0 + 1`
mid-year, where `d0`'s are history.

Point 13 is the 学資 anchor in force 133 months. At `t = 0` it is in policy year 12, the
child at attained age 11 and the 契約者 at 41; its frame has 131 rows, `t = 0 … 130`, and
`Endowment_JP_S` projects the same months as its rows 133 to 263. The 学資金 of
anniversaries 12, 15, 18 and 20 fall at `t = 10`, 46, 82 and 106, the premiums at
`t = 11` to 59, a year apart, the last before 払込満了 at policy month 204, and maturity at
`t = 130`. Point 24 is the same contract to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros,
and its frame has 277 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at each life's attained age; the lapse and default table by policy year; the anniversary months a 年払 premium, a premium default and an APL advance fall in; 払込満了, after which no premium falls and the 契約者's decrement stops; each staged 学資金 and maturity; the premiums the 学資 death benefit returns and the staged payments it deducts; renewal commission in policy years 2 to the last a premium is due; the elapsed month a surrender, a death or the 契約者's death is paid the value of; the end of cover | expense inflation, `inflation_factor(t) = 1.01^(t // 12)`; `i_loan`, applied to the balance from the valuation date on |

Expense inflation runs on `t`, stepping on each anniversary of the valuation date, so the
maintenance charge is in valuation-date yen, for every point alike. Acquisition, ¥50,000
per policy issued, and the initial commission, 90% of the annual premium, are charged in
the issue month and not inflated, as in `basiclife/BasicTerm_SE`. The loan rate is an
assumption from the valuation date on: a balance carried in grows at it from then, and the
growth before is history.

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
`Endowment_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the paying count already in force at the valuation date, 0
for new business, and `model_point()`, a row of another table; and `result_pols()`, which
gains `pols_new_biz`. `Endowment_JP_S` charges acquisition and the initial commission on
the paying count at `t = 0`, which on such a point is the count issued, so the two agree
at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Endowment_JP_S`'s
columns, its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s
names, the basis fixed at issue and three columns of opening state, and no companion: the
balance is one a policy, with no cohort. Each is measured at the **valuation instant**,
the start of month 0, before any month-0 event. An event that falls at the valuation date
itself is month 0's, the projection's first, made at the References and the tables of the
valuation date, as it is on a policy issued then, and is not history (USLIB-SEC-PLAN.md
D6, precised at its M7): on a point valued on an anniversary, that anniversary's premium,
premium default and APL advance are month 0's. Each column is what the policy has had,
never re-derived from a Reference or a table, which is an assumption from the valuation
date on, so that an assumption changed there reaches back over no month already run
(UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0; for any other, its issue month | the paying policies in force at the valuation date, for a point already in force, 0 for one wholly waived; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `i_cv`, `alpha`, `i_std` | annual rates; a share of one annual premium | issue | the cash-value basis the 算出方法書 fixes at issue, the point's own, `Endowment_JP_S`'s References on every generated row (JPLIB-SEC-PLAN.md H3, §9 item 11) |
| `pols_wv_init` | policies, 0 or more | the start of month 0 | the waived strand: policies in force whose premiums the 契約者's death waived, `Endowment_JP_S`'s `pols_wv`; 0 on the endowment cell, without the waiver and on a point not yet in force |
| `loan_pp_prev_anniv_init` | yen per policy, 0 or more | the anniversary on or before the valuation date, before its APL advance | the 契約者貸付 drawn at issue and every APL advance, interest to that anniversary capitalised, the balance `Endowment_JP_S` nets the year's benefits off |
| `loan_pp_init` | yen per policy, 0 or more | the start of month 0 | the same balance with that anniversary's APL advance added, mid-year, which the next anniversary capitalises; on an anniversary the two are equal |

The pair of counts is the second life's whole state: a paying policy has had no waiver
event, a waived one's premiums are deemed paid to 払込満了, and no 契約者 decrement runs on
the waived strand or after 払込満了, so the premiums the death benefit returns are a closed
form. What the contract fixed at issue is derived, and carries no column: the staged
学資金 already paid, from the schedule, and the values W, Wb, SC, CV and the reserve. A
real extract at a carrier that defers an unclaimed 学資金 would carry the deferred balance
(`product-spec.md`, note 15); this model carries none.

The model reads every column but the three that record where the generator took each shipped
row from, `row_kind`, `source_policy_id` and `source_mth`: no cell or check reads them, and
an administration extract need not carry them. `run_sec.py`'s report reads them where the
table has `row_kind`, to name the row of `Endowment_JP_S`'s table each point was taken from,
and leaves that out where the table has none; a table with `row_kind` but without either of
the other two meets `KeyError` there. `policy_id`, which no formula reads, `Data` holds to
text, the label `policy_id()` returns, and the report names each point by it.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the columns a formula or a check reads,
`point_id` among them; a `point_id` twice; a count that is not a number, zero or more; a
`duration_mth` that is not a whole number of months below `2**53` in size, or that issues a
policy more than `future_horizon_mth` months after the valuation date, a horizon itself
refused unless it is a whole number of months, 0 or more; a flag, `waiver`, `apl_elected` or
`dyn_lapse`, that is not 0 or 1, since `Endowment_JP_S` reads each with `bool`, and `bool`
of a blank is True; a `policy_id` that is not text, which `Endowment_JP_S` reads with
`str`, so that a blank would be the label `nan`; a `cell`, a `sex` or a `dividend_type` it
does not know, the five-year dividend among them, which needs a 配当基準 no retrieved source
publishes; an issue age or a term that is not a finite number below `2**53` in size, and a
negative issue age; on the education cell, a 契約者 without a sex, or an issue age that is not
a finite number, 0 or more; a waiver on the endowment cell; a sum assured or a premium of 0
or less; a term below 1, or a premium term outside 1 to the term; a staged schedule on the
endowment cell, and on the education cell a schedule `benefit_schedule_table.csv` lacks,
one whose last payment falls after maturity, or a term ending at a maturity age the
contract does not write, 17, 18, 20, 21 or 22; a mortality factor, a 契約者 loading, a
waived-surrender multiplier or a default multiplier that is not a finite number, 0 or more,
and a share waived or a loan utilization outside 0 to 1; a basis rate that is not a finite
number, 0 or more, since no 算出方法書 of the product's took a negative rate, or an acquisition
deduction outside 0 to 1; a waived count that is not a finite number, 0 or more, or that
is not 0 on the endowment cell, without the waiver or on a point not yet in force; and a
balance that is not a finite number, 0 or more, a point not yet in force carrying one, a
pair apart on a point valued on an anniversary, a balance on a point that can draw none
and advance none, a pair apart where no advance can be made at the anniversary before, an
entry balance below the year-opening one, and a year-opening balance in the first policy
year on a point that draws no 契約者貸付 at issue. Each assumption table is checked before a
value of it is read: the mortality table's ages whole and one row an age, from its first
to its last, for each sex; the lapse table's policy years whole and one row a year from 1;
the schedule's anniversaries whole, from 1 to 22, once each, which compiling narrowed to
the contract's bound, the latest maturity age it writes, as the schedule's arrays are as
wide as the last; and every rate a number from 0 to 1, each fault named by its lines.

`proj_len()` refuses what depends on the projection's References or on the product's
rules, which `Data` cannot read, naming the point:

- on every point, first, a Reference any point reads, every point or some, that is not a
  finite number: a bound of the contract; `i_loan`, which every point reads, the balance's
  roll reading it at a balance of 0, which a NaN or an infinity turns to NaN past the
  first anniversary the projection makes, and every benefit net of the balance with it;
  `i_loan_max`; `dyn_lapse_beta` and `dyn_lapse_cap`, which the dynamic surrender's clamp
  reads on its points, reading a cap of +inf as none and making the factor NaN at a cap of
  NaN, and absorbing a beta not finite at its floor, 1, and an infinite one at its cap
  where the value passes the premiums paid; and a tolerance, `roll_fwd_tol` or `val_tol`. A
  value one point refuses every point refuses, a point that does not read it among them
  (JPLIB-SEC-PLAN.md §4). The bounds print in the refusals as whole numbers, so set them
  whole: `int()` would print 6.5 as 6;
- a point the contract does not issue: on the endowment cell an issue age outside
  `issue_age_min` to `issue_age_max`, 6 to 75 [S15], or a term outside `term_y_min` to
  `term_y_max`, 10 to 60 years [S4]; on the education cell a child's issue age above
  `child_age_max`, 12, or a 契約者's issue age outside `ph_age_min` to `ph_age_max`, 18 to
  65 [S5] [S14]. `Endowment_JP_S` projects each;
- a point whose cover reads `mort_table.csv` outside its ages: the insured's from the
  issue age to the last year of the term, and, where the waiver is written, the 契約者's
  over the premium term. `Endowment_JP_S` raises `KeyError` at its first read past the
  table;
- a point whose cover ended at or before the valuation date;
- `i_loan` off its range, outside 0 to `i_loan_max`, the 年8% the 約款 caps it at, on the
  points that read it as a rate, those that can hold a balance, `loan_active()`;
- a mid-year history the contract does not give: a 契約者貸付 drawn at issue above the
  elected share of the value at the first anniversary, `pol_loan_util × CV(1)`, to a cent,
  since the value it was drawn against is the point's own; and an APL advance made at the
  anniversary that opened the year under way above the premium then due, or above the
  value at the next anniversary free of the balance, `max(CV(d0 + 1) − L(d0), 0)`, to a
  cent, the most it can be at any default rate. The rate the balance grew at before is
  history, and is not checked against today's References.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`Endowment_JP_S` and its table by `tests/jp_sec_support.py`, from the `Endowment_JP_SEC`
entry in its `SEC_SPECS`, and the tests regenerate it and compare, so an edit to an
`Endowment_JP_S` row reaches it or fails the suite. In the source repository,
`python tools/gen_sec_points.py Endowment_JP_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `Endowment_JP_S`'s worked example, its two cells and its modules |
| 10 | derived | S point 1 at S month 125 | the anchor cell mid-year in its eleventh policy year |
| 11 | derived | S point 1 at S month 120 | the anchor cell on the anniversary that opens its eleventh year: a premium at `t = 0` |
| 12 | derived | S point 1 at S month 359 | the anchor cell in its maturity month: a one-row frame paying maturity at `t = 0` |
| 13 | derived | S point 2 at S month 133 | the 学資 anchor the month after its death benefit's refund limb ends: 0.007240 waived policies carried |
| 14 | derived | S point 2 at S month 204 | the 学資 anchor at 払込満了, its waived strand carried: no premium and no 契約者 decrement from `t = 0` |
| 15 | derived | S point 3 at S month 215 | the one-payment schedule in the month its 学資金 falls, at `t = 0` |
| 16 | derived | S point 4 at S month 100 | the refused-waiver point mid-year: a share of the 契約者's decrements waived, the rest ended |
| 17 | derived | S point 5 at S month 250 | the halved waived-surrender point past 払込満了 |
| 18 | derived | S point 6 at S month 228 | the dynamic-surrender point on the anniversary opening its last year |
| 19 | derived | S point 7 at S month 180 | the short-pay point on its 払込満了 anniversary |
| 20 | derived | S point 8 at S month 186 | the APL point mid-year, the year's advance carried: ¥21,351.33 at anniversary 15, ¥22,438.17 entering month 0 |
| 21 | derived | S point 8 at S month 348 | the APL point on its last premium anniversary: the last premium's default and advance at `t = 0` |
| 22 | derived | S point 9 at S month 6 | the loan point in its first policy year: its issue draw, ¥50,138.88, carried |
| 23 | derived | S point 9 at S month 126 | the loan point mid-year in its eleventh policy year: ¥63,558.58 carried |
| 24 | future | S point 2, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the paying count `Endowment_JP_S` carries into that
month, its `pols_if_pay(d)`, its `pols_wv_init` the waived count, `pols_wv(d)`, and its
balances what S carries there, so the row continues the S projection from there: point 10
opens with 0.778851 policies. Its `policy_id` is the S row's with the month appended,
`EN-JP-0001-M125`, and a future row's carries the months to issue, `EN-JP-0002-F13`. Row
`t` of a generated point is month `t + source_mth` of its S point.

## Counts and timings

`pols_if_init()` is the paying count in force at the valuation date: `policy_count` for a
point already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue
month, the month with `duration_mth(t) = 0`, and 0 in every other. Two strands carry the
count, as in `Endowment_JP_S`: the paying strand, `pols_if_pay(t)`, which new business
joins, and the waived strand, `pols_wv(t)`, which opens at `t_entry()` from
`pols_wv_init()`. A point may be wholly waived, its `policy_count` 0 beside its waived
count. `pols_if_at(t, timing)`, and each strand's `pols_if_pay_at` and `pols_wv_at`, keep
`Endowment_JP_S`'s three timings and add `basiclife/BasicTerm_SE`'s `BEF_NB`, each an int
code named as `Endowment_JP_S`'s text (*The compiled model*):

- `BEF_NB`, 0, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` and `pols_wv_init()` at `t_entry()`; carried into `t = proj_len()`,
  where it is the survivors of the maturity month, 0, as `Endowment_JP_S`'s
  `pols_if(proj_len())` is;
- `BEF_DECR`, 1, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, 2, after both lives' deaths, the waived strand with the month's waivers in,
  before the month's surrenders;
- `AFT_DECR`, 3, the end of the month, 0 in the maturity month.

Any other timing raises, and so does a kind of claim other than `DEATH`, `STAGED`,
`MATURITY`, `LAPSE` and `PH_DEATH`, 0 to 4, and their total, `ALL`, 5. Each strand carried
into month `t` is month `t − 1`'s taken through the month's decrements in one product, in
`Endowment_JP_S`'s order, so the chain of calls from month `t` back to `t_entry()` is one
cell a month, where `Endowment_JP_S`'s runs three. The value construction's survival
product, `surv_prob(z, k)`, is a loop in one cell, the same products in the same order, and
its assurance and annuity are keyed by the age alone (*The compiled model*). On a model just
read, at the longest frame `proj_len()` admits, 720 months from issue at 6 for 60 years,
read on a mortality table carried to age 65, and 840 on a point issued 120 months on, a cold
`net_cf` in the last month runs 9 cells deeper than one a month back to `t_entry()`, 728
deep, each strand 5 and the balance 8 deeper than one a year back to `anniv_first()`;
`Endowment_JP_S`'s cold `net_cf` runs 2,165 deep on that cover (JPLIB-SEC-PLAN.md §6.4).

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB)
    = pols_death(t) + pols_ph_term(t) + pols_lapse(t) + pols_maturity(t)
```

at every `t` of every frame, the policies the 契約者's death waives moving from one strand
to the other, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count on the left. The
checks' tolerances scale with the count on the books, `max(policy_count() +
pols_wv_init(), 1)`.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Endowment_JP_S`'s own frame
from issue on the policy clock, and outside it, before issue and from the end of cover on,
every flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have.

## Departures from Endowment_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, the
balance that ran the anniversary key back to issue starts from the opening state, and each
recursion opens at `t_entry()`. Nineteen cells of `Projection` are new with running in
force, and four of `Data`; six more of `Projection` with compiling, `point_id`,
`is_education`, `sex_code`, `ph_sex_code`, `schedule_code` and `basis_rate`, and the
vectors, arrays and extents of `Data` (*The compiled model*). Two of `Endowment_JP_S`'s are
dropped with compiling: `benefit_schedule`, a dictionary, whose schedule `Data` holds as
arrays, and `implied_rate`, which no cell reads. The twin identity compares every other
cell the two share on the twins of `Endowment_JP_S`'s points.

| Cells | `Endowment_JP_S` | `Endowment_JP_SEC` | Why |
|---|---|---|---|
| `duration`, and through it `policy_year`, `age` and `age_ph` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `maturity_mth`, new | `12 n`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises on a Reference not finite, outside the contract's issue ages and terms, on a cover the mortality table does not reach, past cover, on `i_loan` off its range and on a history the contract does not give | The frame starts at the valuation date |
| `pols_if_pay`, `pols_wv`, `pols_if_pay_at`, `pols_wv_at`, `pols_if_init`; `policy_count`, `pols_wv_init`, `pols_new_biz`, new | three cells a month from 1.0 and 0 at `t = 0` | one cell a month from `t_entry()`, reading the month before first; `pols_if_init()` the paying count in force; `BEF_NB` carried into `proj_len()` | Policies in force at the valuation date open both strands; new business joins the paying one in its issue month |
| `pols_if_at`, `pols_if_pay_at`, `pols_wv_at`, `claims` | the timings and kinds as text, `claims(t, kind=None)` totalling with `sum` | int codes, `BEF_NB` 0 to `AFT_DECR` 3, and `DEATH` 0 to `PH_DEATH` 4 and their total `ALL` 5, a loop over the kinds compensated as `sum` compensates from Python 3.12 | A string and a default do not compile, nor a call of `sum` (*The compiled model*); the twin identity compares `Endowment_JP_S`'s `claims(t)` with `claims(t, ALL)` |
| `endow_epv`, `annuity_due`, `edu_epv`, `prem_net_level_at`, `pol_val_at`; `basis_rate`, new | the rate as an argument, `i`; the assurance and the annuity keyed `(z, k, i)`; the annuity and the EPV totalled with `sum` | a basis code, `I_CV` 0 or `I_STD` 1, its rate read through `basis_rate(b)`; the assurance and the annuity keyed by the age and the basis, their term formed from the age; the two sums loops compensated as `sum` compensates from Python 3.12 | A float key is a dictionary, and one band of keys is one C array by age (USLIB-SEC-PLAN.md R14, R15); each loop is `sum`'s float to the last bit |
| `mort_rate_at_age`, `ph_sex`; `sex_code`, `ph_sex_code`, `is_education`, `schedule_code`, new | the sex's text, read where a formula meets it; the cell and the schedule compared as text | the row of the mortality table, M 0 and F 1, decoded by `Data`; the cell a flag and the schedule a row of `Data`'s arrays; `ph_sex()` the blank on the endowment cell, where `Endowment_JP_S`'s raises, and `ph_sex_code()` raising there as it did | A C cell holds no text; the 契約者's sex is a label now, which no formula reads, and C5's label check holds a label to its point's column on every point, a blank as read and a raise a fault (USLIB-SEC-PLAN.md R17, precised at M23) |
| `benefit_schedule`, dropped; `benefit_pct`, `benefit_pct_cum` | the point's schedule as a dictionary, read by anniversary | `Data`'s arrays by schedule and anniversary, read by element, beside each schedule's anniversaries in the order of its rows, which its sums keep | A dictionary is no value a compiled cell returns |
| `implied_rate`, dropped | the rate at which the net level premium equals the gross premium, bisected on `prem_net_level_at` at float rates | — | No cell reads it, and a float rate is no basis code |
| `default_rate`, `apl_advance_pp`; `default_rate_py`, `apl_advance_py`, new | read at a policy month passed as `t`, `apl_advance_pp(12 (k − 1))` in `loan_pp` | keyed by the anniversary, and read in their month by the old cells | A policy month is no month from the valuation date (R1a) |
| `loan_pp`; `loan_pp_prev_anniv_init`, `loan_pp_init`, `loan_active`, new | rolled forward from the draw at issue at today's `i_loan` | from the balances carried, from `d0`, and at `anniv_first()` the balance entering month 0 with a year's interest mid-year | Every balance is history (K14) |
| `i_cv`, `alpha`, `i_std`, and `pol_val_pp`, `reserve_pp`, `prem_net_level_pp`, `surr_charge_pp`, `surr_charge_at_m` and `check_pol_val_roll_fwd_resid`, which read them | References | cells reading the point's columns | The basis is fixed at issue, and a block holds several vintages (K17) |
| `surv_prob` | a recursion over `k` | a loop in one cell, the same products in the same order | No chain of calls dozens deep under the first value read (R2) |
| `mort_rate_at_age`, `lapse_rate_base`, `default_rate_py`, `benefit_schedule`; `Data`'s `mort_age_first`, `mort_age_last`, `lapse_last_year`, `schedule_last`, new | the tables read as they stand; the schedule in the table's order | each table checked by `Data` before a value of it is read; a mortality read outside the table refused by name, and a default rate before issue; the schedule in the table's order | A blank rate is NaN, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `premiums`, `commissions`, `mort_rate_ph`, `claims`, `death_ben_pp`, `dyn_lapse_factor`, `lapse_rate`, `pols_maturity`, `pols_if_pay_at`, `pols_wv_at` | `t % 12`, `t + 1`, `t >= 12 m`, `t == proj_len() − 1` | the same tests of `duration_mth(t)`, and `maturity_mth()` | Each event falls in a policy month |
| `inflation_factor` | `1.01^(policy_year(t) − 1)`, from issue | `1.01^(t // 12)`, from the valuation date; Python's own power where the power is infinite from a finite base | Unit costs in valuation-date yen; past the largest float Python raises where C gives an infinity (USLIB-SEC-PLAN.md M22) |
| `acq_expenses`, `commissions` | acquisition and the initial commission on `pols_if_pay(t)` at `t = 0` | on `pols_new_biz(t)` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated |
| `mort_rate`, `mort_rate_ph`, `lapse_rate_base`, `lapse_rate`, `dyn_lapse_factor`, `default_rate`, `apl_advance_pp`, `pols_*`, `premiums`, `claims`, `death_ben_pp`, the expenses, `commissions` | unguarded: no `Endowment_JP_S` frame has a month outside cover | zero outside cover, before any table or rate is read; `dyn_lapse_factor` 1 | Before issue S reads the tables at ages and policy years the policy does not have, raising at some cells and wrong without a word at others (JPLIB-SEC-PLAN.md §6.4) |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_pols_roll_fwd`, `check_net_cf` | `roll_fwd_tol` absolute, and `val_tol` times `max(1, S)` | each the same times `max(policy_count() + pols_wv_init(), 1)` | The residuals are rounding on that many policies |
| `check_pol_val_roll_fwd`, `check_pol_val_terminal`, `check_surr_charge`, `check_staged_value` | — | read `proj_len()` first | A tolerance not finite is refused on every point before any check reads it |
| `result_val` | from `k = 0` | from `d0` | No balance before the valuation date's anniversary is known |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |
| `claims`, `cv_at_m`, `surr_val_pp`, `apl_advance_py`, `dyn_lapse_factor`; the five value checks, `check_pol_val_roll_fwd` to `check_net_cf` | each floor at 0 written `max(0.0, x)`, the clamp `min(cap, max(1.0, 1.0 + beta max(0.0, x)))`, and the tolerance's floor `max(1.0, S)` | `x` where `x` is NaN, and `Endowment_JP_S`'s own where it is a number, its operands in its order | A NaN reaches the checks, where `max(0.0, NaN)` is 0, and a NaN room bounds no APL advance, where it would make none; where it is a number the value is `Endowment_JP_S`'s float, a zero's sign among it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*) |
| `claims`, `pols_if_pay_at`, `pols_wv_at` | `"invalid kind: " + str(kind)`, `"invalid timing: " + str(timing)` | `"invalid kind"`, `"invalid timing"` | A message is one constant, formatted in no cell (UKLIB-SEC-PLAN.md K12) |
| `policy_id` | `str` of the column: a number's digits, `nan` for a blank | `str` of the column, which `Data` refuses where it is not text, naming the point; compiled, a Python object, which `spec_sec.py` declares | C5's label check holds a label to its point's column as the table holds it, which `str` of a number or a blank is not (USLIB-SEC-PLAN.md R17), and C3 lets a label compile to `str` only where its own formula refuses a column that is not text (USLIB-SEC-PLAN.md §6.2) |
| `model_point_table` | read as it stands | checked as it is read | A blank flag is True to `bool`, and a typed-over code projects without a word |

`Endowment_JP_S`'s own defects are kept rather than fixed, so that the twin identity and
the splice hold without exemptions (JPLIB-SEC-PLAN.md §6.4): the balance is never repaid,
is netted off neither the maturity benefit nor a staged one, and is tested against no
value, so that it grows past the value and, at the 約款's 8% ceiling on an APL point at a
high default rate, past the sum assured, where the death claim is floored at 0; an APL
advance nets off no benefit until the next anniversary; the waived strand's surrender in
`pols_lapse` is not capped as the strand's own count is, so at a multiplier whose rate
passes 1 the roll-forward fails. `check_surr_charge`, which holds where `i_std` is `i_cv`,
as shipped, fails on a point whose two rates differ, as `Endowment_JP_S`'s does under two
References apart. A blank flag, which `Endowment_JP_S` reads as True, a schedule
`benefit_schedule_table.csv` lacks, which it projects with no staged benefit, and a share
or a factor off its range are refused here by `Data`, `Endowment_JP_S` left as it is.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (JPLIB-SEC-PLAN.md J2, M6).
Compiling changed how each cell reads its inputs and spells its codes, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-12 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points and on the full splice grid, 3,581,266 of
them, every code of each cell among them, was this one's, bit for bit, when the change was
made, the two cells dropped aside and the keys at the rates only `implied_rate`'s bisection
asks, but for `ph_sex()` on the endowment cell, which raised then and returns the blank now,
and two empty sums, the annuity-due at the age premiums end and the schedule's running total
before its first payment, the int 0 of `sum` then and 0.0 now. Cell by cell, at every
argument a full modelx sweep evaluates and at every code, the compiled model computes what
modelx computes, bit for bit, on the committed points, on the points of the splice grid,
which take the branches they do not, at the contract's extremes, where each cap binds, on
the rows the history tests build under the References they set, on keys written as floats
and on assumption tables longer than the contract. The compile tests hold it so on x86-64,
and to 1e-12 relative elsewhere, where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py endowment                        # in place, beside the model
python build_sec_cy.py endowment --out /tmp/endowment   # elsewhere, with the CSVs
```

The tool exports the model to `Endowment_JP_SEC_nomx/`, the Python package modelx's
`export` writes, which runs without modelx. It copies the CSVs beside the export when it
builds anywhere but here, because the package reads the CSVs of the directory that holds it.
It then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `Endowment_JP_SEC_nomx_cy/`, whose spaces are C
extension types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/endowment")            # the directory holding the build
from Endowment_JP_SEC_nomx_cy import mx_model as model
model.Projection[13].result_cf()                    # point 14, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about a minute and a half with gcc, 88 s here, and needs modelx-cython,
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
`Term_JP_SEC`, `IncomeTerm_JP_SEC`, `Medical_JP_SEC` and `WholeLife_JP_SEC` before this
model:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[13]` is point 14, and `point_id()` returns the
  label, which every refusal names, and which no other cell reads. The position is what
  indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `policy_term()` is `int(data.policy_term()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The columns of opening state are vectors
  too: the waived strand, the balance at its two instants and the basis fixed at issue.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the cell into a flag, `is_education`, 1
  for the 学資 cell; each life's sex into the row of the mortality table it selects,
  `sex_code` and `ph_sex_code`, M 0 and F 1; the staged schedule into its row of the
  schedule's arrays, `schedule_code`, 0 for none; and each module flag into an int. The
  契約者's two columns, blank on the endowment cell, which has no second life, hold −1
  there, a value no table row has: `ph_sex_code()` and `ph_issue_age()` refuse the
  endowment cell before they read it, `the endowment cell has no 契約者 life`, as
  `Endowment_JP_S`'s `ph_sex` and `ph_issue_age` raise there, and no formula reads either
  on that cell. Each decodes as `Endowment_JP_S` reads the column, which a test holds on
  every value a column can hold, and what it cannot hold it refuses (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from its first age, `mort_age_first`, so that the index is the age
  less the first, to its last, `mort_age_last`, 61 wide as shipped, from 0 to 60: sized by
  the table's own ages, which `Data` holds to one row an age, it pads nothing below the
  first, so that a table moved whole to far ages is no wider (JPLIB-SEC-PLAN.md §4,
  *Decided at the review of M8*); the lapse table two vectors by policy year,
  `lapse_rate_array` and `default_rate_array`, padded at year 0, beside its last year; and
  the staged schedules `benefit_pct_array` and `benefit_pct_cum_array`, each payment and
  its running total `G` by schedule and anniversary, a row of 0 for none first, and as
  wide as the last anniversary a schedule pays at and one, 21 as shipped, beside
  `benefit_k_array`, each schedule's anniversaries in the order of its rows, which
  `Endowment_JP_S`'s sums run over, to its count, `benefit_count`. The padding holds NaN,
  or 0 in the array of anniversaries past a schedule's count, and nothing reads it. The
  one cell that reads each table checks its key against the table's extent first:
  `mort_rate_at_age` from the table's first age to its last, refusing either side by name;
  `lapse_rate_base` and `default_rate_py` hold the policy year at the table's last above,
  as `Endowment_JP_S` does, `lapse_rate_base` reading in cover alone, where the year is 1
  or more, and `default_rate_py` refusing an anniversary before issue by name, where
  `Endowment_JP_S`'s lookup raised `KeyError`; `benefit_pct(k)` is 0 outside the
  schedule's anniversaries, and `benefit_pct_cum(k)` 0 before the first, as
  `Endowment_JP_S`'s schedule is.
- **Codes.** A timing or a kind, which `Endowment_JP_S` spells as text, is an int
  Reference named as the text: `BEF_NB = 0`, `BEF_DECR = 1`, `BEF_LAPSE = 2` and
  `AFT_DECR = 3`, in the order of their instants within the month, and `DEATH = 0`,
  `STAGED = 1`, `MATURITY = 2`, `LAPSE = 3` and `PH_DEATH = 4`. A call reads as before,
  less the quotes: `pols_if_at(t, BEF_DECR)`. A string argument would give the cell a
  dictionary for a cache, where a code indexes a C array, so codes are numbered from 0
  without a gap.
- **The basis, a code.** `Endowment_JP_S`'s five value cells of a basis, `endow_epv`,
  `annuity_due`, `edu_epv`, `prem_net_level_at` and `pol_val_at`, take the rate itself,
  `i`, a float, which would key a dictionary. Each takes a code instead, `I_CV = 0` or
  `I_STD = 1`, and reads the rate through `basis_rate(b)`, which refuses any other,
  `invalid basis`.
- **The claims' total, a code of its own.** `Endowment_JP_S` totals the five kinds as
  `claims(t)`, its `kind` defaulted to `None`, with Python's `sum`. A default compiles as a
  keyword parameter the typing guard refuses, and `None` is no C integer, so the total is
  `claims(t, ALL)`, `ALL = 5`, and `net_cf` reads it.
- **The sums, written out.** `Endowment_JP_S` sums with Python's `sum` in three places:
  the claims' total over its five kinds, the annuity-due over the premium term, and the
  学資 cell's EPV over the schedule's payments, each of which a compiled cell would run as
  Python objects. Each is now a loop over the same terms in the same order, compensated as
  `sum` compensates floats from Python 3.12, Neumaier's improvement of Kahan's summation,
  so that it returns `Endowment_JP_S`'s number to the last bit, which a test holds by
  `float.hex` on every twin; left to right, the claims' total would part from `sum`'s in
  77 of the 4,753 months of the committed points' frames, the annuity-due on 161 of its
  435 values and the EPV on 16 of its 161. The EPV's loop runs over the schedule's
  payments as its rows stand, `Data`'s `benefit_k_array`, and the running total `G` is
  `Data`'s `sum` over them in that order, so that a schedule whose rows are out of order
  sums as `Endowment_JP_S` sums it: on `staged_0_1` paying 1, 2⁻⁵³ and twice 2⁻¹⁰⁶ of the
  sum assured, its rows out of order, a total in the anniversaries' order or their reverse
  parts from `Endowment_JP_S`'s in its last bit, in `G` from anniversary 15, in the death
  benefit and, at a basis of 0, in the EPV, and a test holds each there. The claims'
  total holds on a row where the order of the kinds shows too: a 学資 point in force 35
  months, on a staged schedule paying 4.7e-36 of the sum assured, whose staged payment and
  the claim on its 契約者's death, each below 1e-29, beside its death and surrender claims in
  its first month make a total with `DEATH` last part from S's order in the last bit. On
  Python 3.11, whose `sum` adds left to right, `Endowment_JP_S`'s sums part from these in
  their last bits, and with them the two residuals that rebuild the cash flow statement
  and the value's roll-forward out of them, each a rounding about zero, by at most 2.9e-11
  and 1.5e-9, and the value at issue on the three 養老 twins that pay premiums to maturity,
  0.0 in `Endowment_JP_S` and -2⁻³¹ here, half the last bit of their sum assured. The twin
  identity compares those there at an absolute floor of 1e-9, and the roll-forward at
  1e-8, since it rounds on values of the sum assured's size, ¥5,000,000, whose last bit is
  9.3e-10; no other cell moves at 1e-9, and the bit tests skip there, naming Python 3.11.
- **The assurance and the annuity, keyed by the age.** `Endowment_JP_S`'s
  `endow_epv(z, k, i)` and `annuity_due(z, k, i)` take the age, the term and the rate, and
  every call lies on one band of keys, `z + k` the maturity age or the age premiums end
  at. Here each takes the age and the basis and forms `k` from the age (USLIB-SEC-PLAN.md
  R15), so that its cache is one C array by age, and `surv_prob(z, k)` is a loop in one
  cell, the same products in the same order.
- **No Python call kept.** No formula outside the reporting cells calls a Python builtin
  outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and `range`, which
  Cython turns into C on C numbers, and the checks' `all` over a `range`, which it turns
  into a loop. Every `int` is of a C integer, an element of an int64 vector or an int
  Reference. Each refusal of a cell a chain recurses through, and of the cells of a code,
  is one constant message, formatted in no cell (UKLIB-SEC-PLAN.md K12).
- **A power past the largest float.** Python's float power raises `OverflowError` past the
  largest float, where C's `pow` gives an infinity. Expense inflation calls Python's own
  power where its own is infinite from a finite base, so that the compiled model raises
  the platform's message as modelx does (uslib's *Record — M22* form), rather than carry
  an infinity on; it takes an input far outside the product, 1e20 a year, which a test
  reaches. Every other power is a decrement's monthly rate, whose base lies from 0 to 1,
  or a discount factor, whose base lies from 0 to 1 at a basis rate of 0 or more.
- **No zero divisor.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. No
  divisor an input the model accepts can be 0: the net level premium divides by the
  annuity-due at issue, at least 1, its first payment certain; the surrender charge by the
  premium term in years or months, 1 or more; the discount by 1 plus a basis rate of 0 or
  more; the dynamic surrender by the premiums paid, which it checks above 0 first; and
  every other division is by a constant.
- **Reporting cells stay Python.** `model_point()`, the label accessors `policy_id()`,
  `cell()`, `sex()`, `ph_sex()`, `schedule_id()` and `dividend_type()`, and the three
  reports return a table row, text and DataFrames, for a reader, for `run_sec.py` and for
  the comparison with `Endowment_JP_S`. No other cell calls them, so they cost the
  projection nothing. Each label validates its column, as `Endowment_JP_S`'s does, so each
  returns text or raises, and compiles to `str`, but two, which compile to a Python
  object: `policy_id()`, which returns `str` of its column, as `Endowment_JP_S`'s does, on
  a column `Data` holds to text, and refuses nothing, declared by `spec_sec.py` (*The
  sample and the spec*, below); and `ph_sex()`, which returns the blank, NaN, on the
  endowment cell, where `Endowment_JP_S`'s raises. The six checks compile to C, each a
  `bint`.

The `Data` docstring lists its 39 vectors, arrays, extents and counts, each with the column
or file it comes from. The five readers and the schedule's check stay Python, returning
DataFrames, a path and the schedule's rows, and no `Projection` cell but `model_point()`
reads the readers. Every other cell of `Projection`, 118 of its 128, returns a C `bint`,
`long long` or `double`, and caches a single value, or a C array the spec sizes from the
contract:

| Compiled to | Cells |
|---|---|
| a C array of 842 by `t`, of `double`, `long long` or `bint` | the 38 cells of `t` alone: every count, rate, factor, premium and cash flow; the policy clock, its years and both lives' attained ages; the checks' two monthly residuals; and the flag `is_active` |
| a C array of 842 by 6 | `pols_if_at(t, timing)`, `pols_if_pay_at(t, timing)`, `pols_wv_at(t, timing)` and `claims(t, kind)` |
| a C array of 721 by elapsed policy month | the five values read at the end of a month: `prem_cum_pp_m(u)`, `pol_val_pre_at_m(u)`, `pol_val_at_m(u)`, `surr_charge_at_m(u)` and `cv_at_m(u)` |
| a C array of 61 by anniversary | the 17 cells of `k`: the premiums paid, the default rate, the schedule's payment and its total, the values, the reserve, the surrender charge and value, the APL's advance, the balance, and the residuals of a policy year |
| a C array of 61 by 2 | the 学資 cell's EPV and the value on a basis: `edu_epv(k, b)` and `pol_val_at(k, b)` |
| a C array of 136 by 2 | the assurance and the annuity by age and basis: `endow_epv(z, b)` and `annuity_due(z, b)` |
| a C array of 2 by 135 | `mort_rate_at_age(sx, z)`, by sex and attained age |
| a C array of 135 by 61 | `surv_prob(z, k)`, by age and term |
| a C array of 2 | `basis_rate(b)` and `prem_net_level_at(b)` |
| one `bint`, `long long` or `double` | the 46 other cells without a parameter: the point's numbers, flags and opening state, the ends of its frame and the six checks |
| a Python object, or `str` | the ten reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell
the run never calls compiles as a Python object. So `sample_sec.py` runs the three reports
and the six checks on every committed point, and then the cells no report reaches:
`model_point()` and the label accessors, which only a reader asks for; `point_id()`, which
only a refusal names; each count at every timing and the claims at every kind and in
total, which no formula reads at some, in every month of the frame and the month after
it; and `basis_rate(b)` and `prem_net_level_at(b)` at each basis. It runs the committed
points alone: the export reads the CSVs of the directory the build is made in, which in
place is the product directory. The committed points leave branches untaken: each life's
cap on mortality, a staged payment at maturity, both loans on the 学資 cell, the dynamic
surrender at its cap, a power past the largest float and the contract's longest cover.
That still types every cell, because every branch of a cell returns the one type its
others return, a count a float in every branch, `0.0` or `False` outside cover, and on
points that take those branches the compiled model computes modelx's numbers (above). The
sample also raises the recursion limit, which modelx raises and its export does not (*What
a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and
in the month after it, `t = proj_len()`, which the roll-forward reads and the compile
tests' full sweep evaluates every monthly cell at; plus one because the index starts at
0, and no more, but where two 2-D caches of one outer size share one inner width. The
longest cover is the 養老 cell for `term_y_max`, 60 years: 720 months from issue; and the
oldest age a cover reaches, its maturity age, is `issue_age_max + term_y_max`, 75 + 60 =
135.

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 842 | 841. The longest cover issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, ends at 840 months, `t = 0 … 839`; the month after it, 840, has a roll-forward residual that reads the count carried into 841: `12 × term_y_max + future_horizon_mth + 2` |
| `t`, `timing`; `t`, `kind` | 842 by 6 | `t` as above, by the four timings, and by the five kinds and their total, 6: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them through one temporary, which gcc and clang refuse to share between two widths (USLIB-SEC-PLAN.md §7.2; UKLIB-SEC-PLAN.md §6.3, *Record — M8*). So the timings 4 and 5, inside the width, are codes the counts refuse, in either engine |
| `u` | 721 | 720: an elapsed policy month, read at the end of a month of cover, `duration_mth(t) + 1`, at the longest cover from issue: `12 × term_y_max + 1`, which does not grow with the horizon |
| `k` | 61 | 60: `proj_years()` at the longest cover, where `result_val()` ends and the value before the maturity date's benefit is read: `term_y_max + 1` |
| `b` | 2 | 1: the two bases |
| `k`, `b` | 61 by 2 | `k` as above, by the two bases |
| `z`, `b` | 136 by 2 | 135: the maturity age, `x + n`, where `pol_val_at` reads the assurance and the annuity at `k = n`, by the two bases: `issue_age_max + term_y_max + 1` |
| `sx`, `z` | 2 by 135 | the two sexes by every age a life's cover reads, the insured's to `x + n − 1`, 134, and the 契約者's to `y + m − 1`, at most `ph_age_max` + 22 − 1 = 86, within it: `issue_age_max + term_y_max` |
| `z`, `k` | 135 by 61 | an age from the issue age to `x + n − 1`, 134, by a term to `n`, 60, the 学資 cell's EPV within both: `issue_age_max + term_y_max` by `term_y_max + 1` |

`proj_len()` refuses, on the endowment cell, an issue age above `issue_age_max` and a term
above `term_y_max`, and on the education cell a child's issue age above `child_age_max`
and a 契約者's above `ph_age_max`, where `Data` holds that cell's maturity age to 22 at the
latest, in modelx as compiled, and `Data` a point issued more than `future_horizon_mth`
months ahead, so no report on a point the model projects runs past these caches. Those
three References and the horizon are the contract the sizes are derived from; the
assumption tables bound none, since each cell reads them through `Data`'s arrays, sized
from each file, which a compile test holds on tables running past the contract's ages,
years and anniversaries. Raise `issue_age_max` or `term_y_max`, or lengthen the horizon,
and a report runs past the caches in the compiled model alone: an argument past its size
raises `IndexError`, naming nothing, where modelx projects. Each needs the sizes derived
again, as `spec_sec.py` derives them, and a rebuild; a longer horizon, `t` raised to
`12 × term_y_max` + the horizon + 2.

The spec gives one return type, `policy_id()`'s, a Python object. The run calls the label
on text alone, so mx2cy would type it `str`, and the compile tests let a label compile to
`str` only where its own formula refuses a column that is not text, read past `Data`'s
checks, as each other label's does: a label that returns its column as read would raise
`TypeError` compiled on a column it cannot hold (USLIB-SEC-PLAN.md §6.2). `policy_id()`
returns `str` of its column and refuses nothing, `Data` refusing a `policy_id` that is not
text, so it is declared as every reporting cell that refuses nothing compiles.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as the loop's `j` in `surv_prob`, stays a Python object, though the
cell is typed; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of every decrement
here, is a complex power, which gcc computes with `cpow` rather than `pow`, and its last
bits can differ from Python's; and gcc fuses a multiply and an add where the target has
the instruction, one rounding where Python rounds twice, which would part the sums'
compensation from `sum`'s. The tool's docstring has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the measurements
that put each there. With all four, every compiled value here agrees with modelx bit for
bit. The compile tests hold each directive in the module's first line, and a static test
holds the tool's line to the two and no other: `cdivision=True` would make `//` on C
integers truncate where Python floors, which only a full sweep would meet, through a
future point's `duration(t)` and `age(t)` before issue, and `boundscheck=False` or
`wraparound=False` would change what an `idx` outside the table reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 791,624
bytes, the type's basic size, which holds every cell's cache: the 42 caches of `t` take
623,080 bytes of it, values and flags, and the `(z, k)` survival cache, 135 by 61, 98,820.
Deleting it, `del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in
reference cycles, and only Python's cyclic collector frees it. That is why
`run_sec.py --block` collects after each release, in its frame pass and in its projections
(*Run it*, above), and a test runs the compiled runner on the committed points and finds no
ItemSpace but the base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no limit
raised. What it needs is stack. At the contract's longest cover, the 養老 cell from 6 for 60
years, issued now or 120 months on, a cold `net_cf` in the last month runs the chains back
to `t_entry()`, 728 cells deep in modelx on the point issued 120 months on, one cell a month
and 9 more, which a test holds. Compiled with gcc, each head on a row of its own, the waived
strand's count needs 160 KiB, on a thread of 160 and not of 152, `net_cf` and the count
before new business 152 and the paying strand 144, alike on each 養老 row, issued now or 120
months on, paying to maturity or for 15 years; on the 学資 rows, whose chains run 263 months,
each head 72, and the balance, a cell a year, 32 or less; and every head in one child,
`Data` read by the first, 152. That leaves 1 MiB 6.4 times what the deepest chain needs,
where JPLIB-SEC-PLAN.md K15 asks for twice, so no chain is blocked by policy year; at
uklib's CI factors of 1.6 to 3.2 it would need 256 to 512 KiB there, which a dispatched
`cython_jp` run is to show. A test runs every chain head at the longest cover of each cell
and premium shape, in a thread of 1 MiB, the stack Windows gives a program's main thread
unless the program is linked for more, and again on the main thread, which is where
`run_sec.py --cython` runs. MSVC's frames may be larger than gcc's, and the `cython_jp` CI
job, which runs the test on Windows too, is the check on them. The export recurses in Python
instead: the same calls need a recursion limit of 1,467 there, the 学資 cell's 555, and the
reports and checks, which run in ascending `t`, need 128, so `sample_sec.py` sets 6,000.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table, each assumption table a reader cannot read, each point the
frame refuses, each Reference refused off its domain, a key read beyond the mortality
table, either side, the 契約者's cells on the endowment cell, and what the vectors cannot
hold, in a cell typed `long long` or `double` as in a Python one.

A message prints each Reference as the compiled model holds it: a rate as a float, and an
age or term bound as an int. So a rate written as an int, `i_loan` 1 or `i_loan_max` 0,
or a bound written as a float, 31.0, gives one message in both engines, which a test
holds for each Reference a refusal prints. Each bound, `issue_age_min`, `issue_age_max`,
`term_y_min`, `term_y_max`, `child_age_max`, `ph_age_min`, `ph_age_max` and `Data`'s
`future_horizon_mth`, is an int, a C `long long` compiled, and a float set on one is
truncated as it is set: `issue_age_min` 6.5 runs compiled as 6, which admits an issue age
of 6 that modelx refuses, and the horizon 12.5 as 12 and −0.5 as 0, which `Data` refuses as
not a whole number of months. That changes which points are refused, and never a number of
a point both engines accept, since no formula but the refusals reads a bound. So set each
bound as a whole number. A bound that is not finite cannot be set compiled at all: NaN
raises `ValueError` and an infinity `OverflowError` as it is set, where modelx refuses it by
name on every point (a test holds both). A rate or a tolerance not finite is refused alike
in both.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; a
  `policy_id` that is not text, as the table is read, its label returning `str` of the
  column; an issue age, a term, a 契約者's issue age or a duration `2**53` or more in size,
  which an int64 vector cannot hold whole and numpy would cast without a word; and, as
  since the in-force step, a code that names no cell, sex, schedule or dividend basis, and
  a module flag other than 0 or 1. A key written as a float, an age `35.0`, is read by its
  value, as `Endowment_JP_S`'s lookups match it, and an assumption table's key `2**53` or
  more in size is refused, naming the file, the column and its lines.
- A key beyond the mortality table, by the one cell that reads it, where
  `Endowment_JP_S`'s lookup raised `KeyError`: `point_id 6: mort_table.csv has no rate at
  attained age 30`, from `mort_rate_at_age`, on a table that starts at 31, and the same at
  an age past its last, inside the array's width.
- A 契約者's sex or issue age on the endowment cell, by `ph_sex_code()` and
  `ph_issue_age()`, and `age_ph(t)` with them, `the endowment cell has no 契約者 life`.
- A power past the largest float, with the platform's `OverflowError`, by the cell that
  meets it (above).
- A timing, a kind or a basis no cell takes, by the cell, as `Endowment_JP_S`'s are, each
  by one message: `invalid timing`, `invalid kind`, `invalid basis`.

An argument outside a cache raises `IndexError` in the compiled model alone: `net_cf(842)`
or `net_cf(−1)`, `pols_if_at(842, BEF_NB)` and `claims(842, ALL)`, which modelx answers with
0, the month being outside the frame; `pols_if_at(t, 6)` and `claims(t, 6)`, which modelx
refuses as a timing and a kind it does not take; `basis_rate(2)` and `pol_val_at(k, 2)`,
which modelx refuses as a basis it does not take; `mort_rate_at_age(2, z)`, which modelx
meets past the array's two rows, and `mort_rate_at_age(sx, 135)`, which it refuses past the
table; `default_rate_py(−1)` and `apl_advance_py(−1)`, which modelx refuses as an
anniversary before issue, naming the point; and `cv_at_m(721)`, `cv_pp(61)`, `edu_epv(61,
b)`, `endow_epv(136, b)`, `annuity_due(136, b)` and `surv_prob(135, 0)` or `surv_prob(0,
61)`, which modelx computes. An `idx` past the last row is refused in both, with an
`IndexError` at the first read of a vector, and `Projection[-1]` reads every vector at its
last element in both, so it is the table's last point, under that point's own `point_id()`;
the compiled refusal test holds both against modelx.

An annual mortality above 1 is not refused but capped, in both: `mort_rate` and
`mort_rate_ph` cap the product at 1, as `Endowment_JP_S` does, and a compile test holds the
two engines equal on points where each cap binds. A NaN would stay NaN through a cap, a
floor or the dynamic clamp, in both: a cap is a comparison that keeps the value unless the
bound is smaller, and a floor, or the clamp, returns the value where it is NaN and is
`Endowment_JP_S`'s own, its operands in its order, where it is a number, so that a floor of
−0.0 is 0.0, its sign clear, and the clamp at a beta of 0 and a ratio of +inf is 1, as
`Endowment_JP_S` computes them. A test sends a NaN through each of them, and through each
check's residual at both ends of its range, and −0.0 through each floor and +inf through the
clamp, on a build of its own, and finds each value compiled what modelx computes, and each
check failing on a NaN.

### Speed

`python tools/bench_sec_cy.py jplib/endowment` builds the model into a temporary directory
and times one block run on three engines: modelx, the export and the compiled model. Each
engine runs the committed table repeated, in a process of its own, as `run_sec.py --block`
runs a block, each point projected and then released. `net_cf` is `net_cf(t)` summed over
the frame, the projection alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`;
`result_cf` is the report `run_sec.py` prints, which builds a DataFrame for each point.
Each run of the tool takes the fastest of three runs of each engine and loop. The tool was
run on one build of the model, `--build`, until three of its runs had every engine's run
start below a 1-minute load of 2, as the tool reports it; each time below is the median of
those three, with the range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 0.340 ms (0.311–0.345) | 0.974 ms (0.931–0.995) | 87 MB |
| export | 600 | 4.02 ms (3.77–4.77) | 4.60 ms (4.39–4.69) | 87 MB |
| modelx | 120 | 121 ms (99–125) | 111 ms (110–129) | 109–112 MB |

On `net_cf` the compiled model runs 12.1 times its export (11.8 to 13.8 over the three),
and on `result_cf`, where reading the report's columns and building the DataFrame take
about two thirds of its time, 4.8 times (4.4 to 4.9); it runs 363 times modelx on `net_cf`
(292 to 390) and 119 on `result_cf` (110 to 132). Compiled, a point costs 0.24 times one of
`WholeLife_JP_SEC`'s on `net_cf` and 0.43 times on `result_cf`: the committed frames
average 198 months, WholeLife's 735, with no cohorts, so a month costs about what one of
WholeLife's does, 1.7 µs against 1.9, and each point's ItemSpace, 0.79 MB against
WholeLife's 5.7, is allocated and cleared, then freed, in turn. The release keeps a block
flat: the compiled model's peak grew by less than 0.1 MB over its 6,000 points in every
run, where modelx's grew by 21 to 25 MB over its 120. Reading the four files and building
every `Data` vector and array for those points took 0.04 to 0.07 s, and asking every point
for its frame, the runner's first pass, 0.13 to 0.21 s, each point's `proj_len()` checking
its history. Every engine, loop and run summed `net_cf` over a copy of the table to the
same −25,217,845.463, to 1e-9 relative.

Measured on 2026-12-07 on a machine running nothing else: 4 CPUs (an Intel Xeon at 2.10
GHz), the engines' runs starting at a 1-minute load between 1.00 and 1.32; Linux, Python
3.13.18 and gcc 13.3.0, with modelx 0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3
and pandas 3.0.5, on one build of the model, `--build`.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`Endowment_JP_S`'s nine points, every cell `Endowment_JP_S` caches agrees with this model's
at the same arguments, to 1e-9 relative with no absolute floor, the residuals among them,
so every golden of `tests/test_endowment_jp.py` holds here with no number copied. It also
holds the family's other rules: every frame opens at `t = 0`, `pols_if` is the
`BEF_DECR` count, new business enters once, and nothing happens before issue.

`tests/test_endowment_jp_sec.py` holds the rest:

- **The splice**: each S point and eight variants, restated in force at months that
  straddle the product's events — the first anniversary, each staged payment and the
  month after it, the refund limb's last month, 払込満了, the APL's and the loan's
  anniversaries, and each point's last months — continues its S projection from there, in
  every cell, the balance from the anniversary on or before the valuation date, with
  expense inflation at 0. The variants add a 学資 point paying to maturity, one with both
  loans, dynamic surrender off 1 and at its cap, the APL's cap binding, a staged payment
  at `k = n`, and a binding cap on each life's mortality.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest frame `proj_len()` admits on each
  cell, and no cell a chain recurses through formats a refusal or holds any text but one
  constant message, whose code a compiled frame would hold at every level of the chain.
- **The count algebra**: the roll-forward, `result_pols` against S's, both strands scaled
  by 2.5 scaling every flow and moving no per-policy value, and the checks closing on ten
  billion policies.
- **Validation**: each malformed table or assumption table refused by name, each bound of
  the contract refusing the value just past it, a cover past the mortality table, a
  history the contract does not give, and one it gives projected with the balance it
  carries, `i_loan` off its range, each Reference not finite refused on every point before
  anything else the frame refuses, and every state `Endowment_JP_S` reaches accepted in
  force, at the shipped loan rate and the 約款's 8% ceiling.
- **Regeneration**: the committed table is what the generator makes of `Endowment_JP_S`
  today.
- **History**: the waived strand and the balance read and not rebuilt, the balance at
  another loan rate and default multiplier; the basis the point's own.
- The caps on each life's mortality binding in both models, the death benefit floored where
  the balance passes the sum assured, a NaN that reaches a cap or a floor staying NaN, each
  floor and the dynamic clamp `Endowment_JP_S`'s own where its value is a number, a zero's
  sign among it, the claims' total in `Endowment_JP_S`'s order on a row where the order
  shows, and the staged schedule's sums on a schedule whose rows are out of order and where
  it shows, a NaN residual failing its check, and a power past the largest float; the values
  outside cover; the block; an in-force extract without the generator's columns; the runner;
  the docstrings; and what the default run's core of the splice grid reaches.
- **The C step's representation**, in modelx: `claims(t, ALL)`, `annuity_due` and `edu_epv`
  are `Endowment_JP_S`'s sums by their bits on the twins, the 養老 and the 学資 anchor cells by
  default and every twin with the full grid, in every month and at every age and anniversary
  each reads, and on a count of 1.7e308 policies, whose claims are infinite, and the claims'
  total on a row where the order of the kinds shows, the bit tests skipped on Python 3.11,
  whose `sum` adds left to right; the staged schedule's running total and death benefit
  `Endowment_JP_S`'s by their bits on any Python, and its EPV where `sum` compensates, on a
  schedule whose rows are out of order and where the order shows, and with its rows
  reversed; every value each text column can hold decodes as `Endowment_JP_S` reads it, and
  the 契約者's sex reads the blank the endowment cell writes; each padded array holds NaN where
  no file does, or 0 in the array of the schedule's anniversaries, and nothing else, and its
  one reader refuses a key outside it at both ends or reads inside it alone; the mortality
  array is held from the table's first age, so that on a table moved whole by `2**40` it is
  the shipped array and the first point is refused by name; each `Data` vector is the int64
  or float64, of the shape and from the column or file, the `Data` docstring's table
  states, each code the value the `Projection` docstring's *Codes* states, and each
  parameterless cell returns a Python number; `spec_sec.py`'s sizes and `sample_sec.py`'s
  recursion limit are what their comments derive; the runner rebuilds in place exactly when
  a source is newer than its build; and a label the vectors cannot hold and a code no cell
  takes are refused.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, at the contract's longest cover
  and oldest age, where each cap on mortality binds, on the history tests' rows under their
  own References, on keys written as floats and on assumption tables longer than the
  contract, bit for bit on x86-64; `Data`'s mortality array, on a table moved whole by
  `2**40`, is modelx's, the shipped array; each 2-D cache is unpickled through a temporary
  of its own shape; every check fails a residual that is not a number as in modelx, a NaN
  and an infinite expense inflation and a count near the largest float among the inputs
  that make one, and on a build of its own a NaN sent to each cap, floor and residual stays
  NaN, and each floor at −0.0 and the dynamic clamp at +inf are `Endowment_JP_S`'s own; it
  refuses what modelx refuses, message for message, every refusal of the in-force suite
  among them, and raises `IndexError` past its caches and past the table's last row, and
  raises as a bound not finite is set; the deepest cold call of every chain at the longest
  cover runs on a stack of 1 MiB and on the main thread; a Reference set late clears no
  cache; and `run_sec.py --cython` prints what modelx prints. A test with no compiler holds
  every C4 comparison's `also` to the codes each cell takes in modelx, row by row.

The default run covers a core of the splice grid; `JPLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it, as this one does.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #jplib-std
<!-- END generated citation links -->
