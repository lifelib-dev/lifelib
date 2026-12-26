# In-Force Implementation Notes

**Status:** Draft, 2026-12-22. `WholeLife_KR_SEC` is [`WholeLife_KR_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of their life, and policies to be written in the ten
years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The
product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`:
the same formulas compile under modelx-cython, from `sample_sec.py` and `spec_sec.py`
beside the model (KRLIB-SEC-PLAN.md KR2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `WholeLife_KR_S` on another time axis, and it reads `WholeLife_KR_S`'s assumption tables
> in place, every assumption unchanged: the contractual mechanics are sourced, and so are
> the anchor cell's premium and the surrender forms' shape; everything else is a **[std]**
> standardization, the mortality table a documented construction. Replace them with company
> data before drawing any conclusion from the numbers.

## Run it

```bash
python products/whole_life/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/whole_life/run_sec.py 20         # point 20: the loan point in force 300 months
python products/whole_life/run_sec.py --block    # every model point, summed row by row
python products/whole_life/run_sec.py 20 --cython # point 20 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about two minutes, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints the anchor cell's first twelve rows of cash flows, with the policy counts
and the values behind them. Three lines to the same thing for point 20:

```python
import modelx as mx
model = mx.read_model("products/whole_life/WholeLife_KR_SEC")
model.Projection[19].result_cf()     # point 20, the table's twentieth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `WholeLife_KR_S`'s takes a `point_id`: `Projection[19]` is point 20, the loan
point in its 26th policy year, and its `point_id()` says so. `result_cf()` has
`WholeLife_KR_S`'s columns — `pols_if`, `premiums`, `claims_death`, `claims_lapse`,
`claims_reduction`, `claim_expenses`, `expenses`, `commissions` and `net_cf` — with one
row per month from the valuation date, `t = 0 … proj_len() − 1`. `result_pols()`
sets out the counts behind it on the same rows: `WholeLife_KR_S`'s columns, with
`pols_new_biz`, the policies issued in the month, second. `result_val()` sets out the
계약자적립액 (*gyeyakja jeongnibaek*, the policy account), the surrender charge, the two
surrender values, the premiums paid and the 환급률 at the month-end that closes each row, and
the loan at the month-end that opens it.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "jongsin boheom", the
surrender forms "pyojunhyeong", "jeohaeji hwangeuphyeong" and "muhaeji hwangeuphyeong",
the interest bases "geumni hwakjeonghyeong" and "geumni yeondonghyeong", the age basis
"boheom nai", and amounts are in KRW.

The runner is jplib Term's, and `--build DIR` runs a build made elsewhere (*The compiled
model*). The tool goes with the library, into lifelib and into a `lifelib.create()` copy,
so `--cython` builds there as here.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the end of cover, the last month of the terminal year of the mortality table.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`, the lapse curve's year, `age(t) = age_at_entry() + duration_mth(t) // 12`, the
  attained 보험나이 (*boheom nai*, insurance age) the mortality table is read at, the months
  a premium is due in, the 감액's month and the 부활's lag. `end_mth()` is `WholeLife_KR_S`'s
  frame from issue on that clock, the policy month cover ends at. `BasicTerm_SE` reaches
  the same numbers by adding one a month, a recursion as long as the frame; the closed form
  needs no such chain of calls.

The values keep `WholeLife_KR_S`'s second index, the **month-end** `d` on the policy clock,
`d = 0` at issue: the account, the surrender charge and values, the premiums paid, the
유지보너스 (*yuji boneoseu*, the maintenance bonus) and the 보험계약대출 (*boheom gyeyak
daechul*, the policy loan) are values at a policy month-end, and the flows of month `t` read
`d = duration_mth(t)`, the month-end that opens it, and `d = duration_mth(t) + 1`, the one
that closes it. On a point in force they run from `d_base()`, the month-end of the
valuation date, where the balances the point carries open them; a month-end before it is
history the point does not carry, which the account and the loan refuse to compute.

Point 20 is the anchor cell with the loan drawn at year 10, in force 300 months. At `t = 0`
it is in policy year 26, at attained 보험나이 65, past its 20-year 납입기간 (*nabip gigan*,
premium-paying period), and its frame has 612 rows, `t = 0 … 611`; `WholeLife_KR_S`
projects the same months as its rows 300 to 911. Point 32 is the 감액 (*gamaek*, reduction)
point to be issued 13 months after the valuation date: `duration_mth(0) = −13`, it is on the
books from `t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 805 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained 보험나이, its terminal year's uniform spread; the lapse curve by policy year over the 납입기간 and the ultimate rate after it, and the 유지보너스's lapse spike in the month whose end is 납입완료 (*nabip wallyo*, the end of premium payment); the months the premium is due in; the account's net premium to 납입완료 and the cliff of the suppressed forms there; the surrender charge's run-off; the 납입면제 (*nabip myeonje*, premium waiver) to the policy year after 납입완료; the loan's draw at its year; the 감액 at its anniversary; the 부활 (*buhwal*, reinstatement) twelve months after each lapse; renewal commission from the second policy year to 납입완료 | expense inflation, `inflation_factor(t) = 1.02^(t // 12)` |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in valuation-date won, for every point alike. Acquisition, the
계약체결비용 (*gyeyak chegyeol biyong*) not paid away as the initial commission, and the
initial commission are charged per policy issued, in the issue month, and not inflated, as
in `basiclife/BasicTerm_SE`.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
labels = model.Data.model_point_table().index
frames = [model.Projection[label].result_cf() for label in labels]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`WholeLife_KR_S` computes: every cell the two models share agrees at every argument
`WholeLife_KR_S` evaluates in projecting them, but two whose meaning changed,
`pols_if_init()`, now the count already in force at the valuation date, 0 for new business,
and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `WholeLife_KR_S` charges acquisition and the initial commission on the count
in force at `t = 0`, which on such a point is the count issued, so the two agree at any
count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `WholeLife_KR_S`'s
columns, its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s
names, three columns of opening state and three of the basis fixed at issue; the 부활
pipeline goes in a companion, `reinstate_pipeline_sec.csv`. Each is measured at the
**valuation instant**, the start of month 0, before any month-0 event, the 부활 at the start
of month 0 among them. An event that falls at the valuation date itself is month 0's, the
projection's first, made at the References, the tables and the point's columns of the
valuation date, as it is on a policy issued then, and is not history (USLIB-SEC-PLAN.md D6,
precised at its M7): on a point valued at its loan's draw month the draw is month 0's, made
off the value there, and on one valued at its 감액's month the reduction is month 0's. Each
column is what the policy has had, never re-derived from a Reference or a table, which is an
assumption from the valuation date on, so that an assumption changed there reaches back over
no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0, before its 부활; for any other, its issue month | the premium-paying policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `pols_waived_init` | policies, 0 or more | the start of month 0 | the policies whose premium is waived under the 보험료 납입면제, the second strand of the count, which pays no premium and is paid every benefit; 0 where `waiver_rate` is 0 |
| `loan_pp_init` | won per policy, 0 or more | the month-end opening month 0, before any draw made then | the 보험계약대출 balance, history: drawn off the value at its year and compounded since at the loan rate of the years it ran, which a 가산금리 (*gasan geumni*, loan spread) or, on a 금리연동형 point, a declared rate revised since would not rebuild; 0 without the loan, at or before its draw month, and on a 무해지 point whose draw fell inside its 납입기간, there having been no value to lend against; a won at most on a 금리확정형 point whose draw lent nothing, which `proj_len()` holds; and held to no most (*What a balance is held to*, below) |
| `pol_val_init` | won per policy, of either sign | the month-end opening month 0 | the 계약자적립액 on the issue 보험가입금액 (*boheom gaipgeumaek*, sum assured), before any 감액: history on a 금리연동형 (*geumni yeondonghyeong*, rate-linked) point, accrued at each month's declared rate; on a 금리확정형 (*geumni hwakjeonghyeong*, fixed-rate) point the prospective value on the point's basis, which `proj_len()` holds it to (KRLIB-SEC-PLAN.md §6.2, *Decided* 1) |
| `prem_int_rate` | a rate a year, 0 or more | issue | the 예정이율 (*yejeong iyul*, pricing rate) the contract was priced at, which fixes its net premium, its 표준해약공제액 (*pyojun haeyak gongjeaek*, statutory surrender charge cap) and its account |
| `min_guar_rate` | a rate a year, 0 or more | issue | the 최저보증이율 (*choejeo bojeung iyul*, minimum guaranteed rate) a 금리연동형 account accrues at when the declared rate falls below it |
| `loan_spread` | a rate a year, 0 or more | issue | the 보험계약대출's 가산금리 over the account's rate |

The three of the basis are `WholeLife_KR_S`'s References, one value for the block, made each
point's own, as a block holds contracts of several vintages: a contract issued at 5.0%
projected at the shipped 2.50% carries its account at 납입완료 75.6% high (§6.2, *Decided* 2;
§9 item 11). The 별표 14 parameters of the 표준해약공제액 stay References, the regulation in
force at issue, and the mortality table is the one file both models read.

The companion `reinstate_pipeline_sec.csv` is keyed `(point_id, lag)` and holds, for each
point in force with the 부활 module, one row for each of its last `min(12, duration_mth)`
policy months, the 12 being `WholeLife_KR_S`'s literal lag:

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `lag` | whole months, 1 to `min(12, duration_mth)` | — | the policy month `lag` months before the valuation date |
| `pols_lapse_init` | lives, counted as the policies are, 0 or more | the start of month 0, before its 부활 | that month's lapses, both strands', a share `reinstate_rate` of which returns to the paying strand at the start of month `12 − lag`, lag 12 being month 0's 부활 |

The pipeline holds the lapses themselves, not the reinstatements to come: held as those, a
reinstatement rate changed at the valuation date would return them at the old rate. It is
not a ratio to the count in force, so a point in cover that counts no paying policy keeps
the lapses it may yet take back, and reinstates them (KRLIB-SEC-PLAN.md §6.2, *Decided* 5,
after jplib's IncomeTerm).

The model reads every column of `model_point_table_sec.csv` but four, `policy_id` and the
three that record where the generator took each shipped row from, `row_kind`,
`source_policy_id` and `source_mth`: no cell or check reads them, and an administration
extract need not carry the generator's three. `run_sec.py`'s report reads those three where
the table has `row_kind`, to name the row of `WholeLife_KR_S`'s table each point was taken
from, and leaves that out where the table has none; a table with `row_kind` but without
either of the other two meets `KeyError` there. The report names each point by its
`policy_id`, and meets `KeyError` on a table without the column. The model reads every
column of `reinstate_pipeline_sec.csv`.

The premiums paid to date, the 유지보너스 and the surrender charge need no column: each is a
schedule fixed at issue, read from the point's own premium and basis, a closed form or a
loop over the policy months from issue, `WholeLife_KR_S`'s sums exactly.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault, by 19 rules in turn, the first that fails raising: a table without
one of the columns a formula or a check reads, `point_id` among them; a `point_id` twice; a
count that is not a number, zero or more; a `duration_mth` that is not a whole number of
months below `2**53` in size, or that issues a policy more than `future_horizon_mth` months
after the valuation date, a horizon itself refused unless it is a whole number of months, 0
or more; a `sex`, an interest basis or a lapse basis it does not know; an issue age, a
premium term, a loan year or a 감액 year that is not a whole number below `2**53` in size,
since `WholeLife_KR_S` reads each with `int`; a sum assured or a premium that is not a
number above 0; a share or a probability outside 0 to 1, each module's switch among them,
which `WholeLife_KR_S` compares with 0, so that a blank would turn a module on in one cell
and off in the next, and a 감액 of the whole cover; a mortality factor below 0; a rate of the
basis or a declared rate that is not a number, 0 or more; a premium term the contract does
not write (`product-spec.md`): 전기납 (*jeongi-nap*, whole-of-life premium), 5, 7, 10, 15, 20
or 30 years, or a 세납 term running from issue to 60, 65 or 70; cover in units other than
₩1,000,000; a loan in its first policy year, or a 감액 year below 0; a loan drawn at or before
the anniversary of the point's 감액, `loan_year` at most `reduce_year + 1`, which
`WholeLife_KR_S` nets twice before it and lends against the unreduced value at it (§6.2,
*Decided* 3, as M3's review found it); and an opening state other than one `WholeLife_KR_S`
reaches: on a policy not yet in force, any but 0; a waived strand that is not a number, zero
or more, or other than 0 without the waiver; a balance that is not a number, zero or more,
or other than 0 where `WholeLife_KR_S` holds it 0; and an account that is not a finite
number. `Data.reinstate_pipeline()` refuses a row naming a point the table lacks, a lag
twice, a lag outside 1 to 12 or past its point's months in force, a pipeline on a point
without the 부활, and lives that are not a number, zero or more, each naming its lines. Each
assumption table is checked before a value of it is read, in the cell the projection asks
first: a key that is not whole, gapped or repeated, a code no point holds, a rate that is
blank, text, infinite or outside its range, and a sex that never reaches the terminal age's
rate of 1, each named with its lines; and a read below the mortality table's ages is refused
naming the point.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
  Term's pool*, *of M5* and *of M7*): a contract bound on an age, `issue_age_min`,
  `issue_age_max` or `omega_age_max`, which only refusals read, not a finite number, at
  NaN bounding nothing and at an infinity bounding nothing or its refusal's `int()` raising
  `OverflowError` in place of the message, or not a whole number; `sum_assured_min` or
  `sum_assured_max` not a finite number; `roll_fwd_tol` or `val_tol` not finite, at
  infinity passing every check and at NaN or minus infinity failing each, every check
  reading `proj_len()` first; and the loading, the 표준해약공제액's parameters, the
  acquisition cost's and the commission's, the loan's limit and the bonus-date spike not
  finite, on every point, where their ranges below are refused. `Data` refuses
  `future_horizon_mth` not finite the same way, and not a whole number of months;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 15 to 65; and a sum assured outside `sum_assured_min` to
  `sum_assured_max`, ₩10,000,000 to ₩1,000,000,000 (`product-spec.md`). `WholeLife_KR_S`
  raises `KeyError` at issue age 14, below its table, and projects a sum assured of 0, every
  check True;
- a mortality table whose terminal age for the point's sex is past `omega_age_max`, 115, the
  last age the compiled model's caches are sized from;
- a point whose cover ended at or before the valuation date;
- on every point alike, a Reference off its domain, each a domain chosen: the
  표준해약공제액's `surr_chg_prem_years` or `surr_chg_max_years` not a whole number of years,
  1 or more, an annuity of a fraction of a year or a run-off over none, which divides by 0;
  the loading, the 표준해약공제액's rates, the acquisition cost's ratio and tolerance and the
  commission's cap below 0, or the commission's share of the acquisition cost outside 0 to
  1; and the 해약공제계수, `surr_chg_coef`, not a whole number, 0 or more, a float the
  compiled model holds as set;
- a 납입기간 that does not end before cover does, on which `WholeLife_KR_S` charges premiums
  for life and never reaches its cliff; a loan drawn, or a 감액 made, past cover, which it
  projects as none;
- on a loan point, a `loan_limit` outside 0 to 1, a share of the value;
- on a 금리확정형 loan point valued past its draw, a balance carried in above a won where the
  draw lent nothing, the payable value at the draw's month-end being 0 at every account
  within `check_pol_val_prosp`'s tolerance of the prospective value there (*What a balance
  is held to*, below);
- on a bonus point, a `lapse_bonus_spike` outside 0 to 1, a rate added to the year's;
- a reinstatement point in force whose pipeline does not hold exactly one lag for each of
  its last `min(12, duration_mth)` months, or any other point holding one;
- on a 금리확정형 point in force, an account that is not, to `check_pol_val_prosp`'s
  tolerance, `12 val_tol max(SA, 1)`, the prospective value on the point's basis at
  `d_base()`: the account accrued at the point's 예정이율 is that value whatever its history,
  so an account of another basis or table edition is refused rather than projected
  (§6.2, *Decided* 1).

**What a balance is held to.** A 보험계약대출 balance carried in is history: drawn off the
payable value at its draw's month-end, under the loan's cap then, and compounded since at
the loan rates of the months it ran (K14). `Data` holds it 0 where `WholeLife_KR_S` holds it
0, and `proj_len()` holds, on a 금리확정형 point, the one rule every cap and every history of
the rate keep: a draw off a payable value of 0 lent nothing, so a balance above a won
carried from it is refused, naming the point, the balance and the draw's month-end (M4's
review, finding 2, after M5's, finding 1, as CI's rework holds it). The account at the draw
is history no column carries; on a 금리확정형 point it is the prospective value on the
point's basis, to `check_pol_val_prosp`'s tolerance, `12 val_tol max(SA, 1)`, which
`proj_len()` holds the account carried to, so the payable value there is read at the top of
that tolerance, and a draw that may have lent anything is let through. Nothing else of a
balance is held. The
most a draw could have lent, the elected share of the value accrued to the valuation date,
would need the loan rate of every month since the draw, which is not fixed at issue: a
가산금리 or a declared rate revised since moves it, and no ceiling on the rates a balance
ran at is sourced, so a balance above what today's rate would have accrued is read, as
carried. And on a 금리연동형 point not even the lent-nothing part is held: its account at
the draw is history, accrued at each month's declared rate, which no prospective value
gives, so its balance is read whatever it is, as `Data`'s rules leave it.

A Reference the frame accepts at a value that is not finite changes a number only on a
point where a check then fails: the expense inflation, the three expenses and the renewal
commission rate at NaN or either infinity make the cash flow statement's residual NaN
wherever they reach. Where one reaches no month nothing changes: the inflation on the
committed point whose frame ends within a year, NaN or an infinity to the power 0 being 1,
and the renewal commission on the points past their premium term. A test holds each such
value on every committed point, naming those points.

## The model points

No row of `model_point_table_sec.csv` or of `reinstate_pipeline_sec.csv` is typed by hand.
Every one is generated from `WholeLife_KR_S` and its table by `tests/kr_sec_support.py`, from
the `WholeLife_KR_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare,
so an edit to a `WholeLife_KR_S` row reaches them or fails the suite. In the source
repository, `python tools/gen_sec_points.py WholeLife_KR_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `WholeLife_KR_S`'s worked example, its surrender forms, premium terms, interest and lapse bases and modules |
| 11 | derived | S point 1 at S month 15 | the anchor cell in its second policy year, its surrender charge running |
| 12 | derived | S point 1 at S month 84 | the surrender charge run off at `t = 0`, its 해약공제기간 (*haeyak gongje gigan*) of seven years ended |
| 13 | derived | S point 1 at S month 239 | its last paying month: the cliff at the month-end that closes `t = 0` |
| 14 | derived | S point 1 at S month 240 | past 납입완료: no premium, the ultimate lapse |
| 15 | derived | S point 1 at S month 911 | the last covered month, at the terminal age: a one-row frame in which every life dies |
| 16 | derived | S point 3 at S month 108 | the 무해지 (*muhaeji*, no surrender value) point at its loan's draw month, inside its 납입기간: nothing lent |
| 17 | derived | S point 4 at S month 360 | the 30년납 at its 납입완료 |
| 18 | derived | S point 5 at S month 300 | the 전기납 point at 보험나이 90, paying for life |
| 19 | derived | S point 6 at S month 108 | the loan drawn at `t = 0`, off the value at month-end 108 |
| 20 | derived | S point 6 at S month 300 | the loan carried, ₩15,480,771 against an account of ₩57,411,045 |
| 21 | derived | S point 6 at S month 871 | the loan past the sum assured, its death claims floored at 0 |
| 22 | derived | S point 7 at S month 120 | the waived strand carried, entrants to come |
| 23 | derived | S point 7 at S month 240 | the waived strand past 납입완료, no entrant |
| 24 | derived | S point 8 at S month 83 | the 유지보너스's lapse spike at `t = 0`, its 7년납's last month |
| 25 | derived | S point 8 at S month 85 | past the bonus date, the bonus credited |
| 26 | derived | S point 9 at S month 240 | the 금리연동형 account carried, at 납입완료 |
| 27 | derived | S point 10 at S month 12 | the first 부활 at `t = 0`, out of a full pipeline |
| 28 | derived | S point 10 at S month 30 | the pipeline full, mid-frame |
| 29 | derived | S point 10 at S month 179 | the 감액 at `t = 0` |
| 30 | derived | S point 10 at S month 180 | the month-end of the 감액: the cover halved from `t = 0` |
| 31 | derived | S point 10 at S month 191 | a 부활 into the reduced contract |
| 32 | future | S point 10, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the paying count `WholeLife_KR_S` carries into that month
before its 부활, its state what S carries there, and its pipeline S's lapses of the twelve
months before it, so the row continues the S projection from there: point 20 opens with
0.554092 policies, a balance of ₩15,480,771 and an account of ₩57,411,045 a policy. Its
`policy_id` is the S row's with the month appended, `WL-KR-0006-M300`, and a future row's
carries the months to issue, `WL-KR-0010-F13`. Row `t` of a generated point is month
`t + source_mth` of its S point. The pipeline holds 12 lags for each of the five 감액 points
in force.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: for a point already in force,
`policy_count`, the 부활 at the start of month 0 and the waived strand; 0 for any other.
`pols_new_biz(t)` is `policy_count` in the issue month, the month with `duration_mth(t) =
0`, and 0 in every other. The count runs in `WholeLife_KR_S`'s two strands, the paying,
`pols_if_pay(t)`, and the waived, `pols_waived(t)`, and `pols_if_at(t, timing)` keeps
`WholeLife_KR_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`:

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business, the
  month's 부활 in it: `pols_if_init()` at `t_entry()`, the first month on the books, and after
  it the two strands, each the survivors of month `t − 1`'s deaths and lapses, the paying
  one less its entrants to the waived one and plus its 부활, as `WholeLife_KR_S` adds and
  takes them; carried into `t = proj_len()`, where it is 0.0, every life of the last month
  having died, as `WholeLife_KR_S`'s `pols_if(proj_len())` is;
- `BEF_DECR`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, after the month's deaths, before its lapses;
- `AFT_DECR`, the end of the month, after both, before the next month's 부활.

Any other timing raises. Each strand's survivors are formed of the month before in
`WholeLife_KR_S`'s operations, so the same numbers, and each strand's chain of calls from
month `t` back to `t_entry()` is one cell a month, where `WholeLife_KR_S`'s strands ran two,
each through its exposure. The 부활 of month `t` returns a share of the lapses of the policy
month twelve before it: of the frame's own from `t_entry() + 12` on, and of the pipeline the
point carries before. A lapse is paid its surrender value unless it will be reinstated, which
`WholeLife_KR_S` reads twelve months ahead as that month's 부활 and this model writes as what
it reads, the same float, so that no month reads a month ahead. On a model just read, a cold
`net_cf` in the last month runs 9 cells deeper than one a month, 1,220 deep, at the longest
cover, 101 years from issue age 15, issued now and 120 months on, with every module on.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB) = pols_death(t) + pols_lapse(t) − pols_reinstate(t + 1)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count on
the left. The decrement sum closes over the frame as `WholeLife_KR_S`'s does over its life:

```
pols_if(t_entry()) + pols_reinstate_cum(t + 1) − pols_exit_cum(t) − pols_if(t + 1) = 0
```

where `pols_exit_cum(t)` is every death and lapse from `t_entry()` to month `t` and
`pols_reinstate_cum(t + 1)` every 부활 after `t_entry()`'s to month `t + 1`, each a running
total, one cell a month, added left to right. `WholeLife_KR_S` re-adds the whole history at
every month with `sum`, which modelx holds in memory as the square of the frame's months,
318 MiB on the anchor cell alone; so this keeps the totals instead, §6.2's alternative to
its *Decided* 6. They are `sum`'s bits on Python 3.11, where `sum` adds left to right, and
part from them in their last bits from 3.12, where it compensates, by 2e-15 at most on the
committed twins, which the conventions' twin identity floors there at 1e-11, a tenth of the
check's tolerance.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `WholeLife_KR_S`'s own frame
from issue on the policy clock, and outside it, before issue and from the end of cover on,
every flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have: the rates, the waiver, the 부활 and
every flow are zero outside cover, before any table or rate is read.

The checks of the counts and the cash flows scale their tolerances by the lives on the books
at the valuation instant, `max(pols_on_books(), 1)`, the paying policies, the waived strand
and the pipeline's lapses: a residual is rounding on that many lives, and a point counting
no paying policy can carry a pipeline. At one life or fewer the tolerances are
`WholeLife_KR_S`'s. The checks of the account, the surrender charge and values and the loan
hold per-policy amounts, over the month-ends of the frame, from `d_base()`.

## Departures from WholeLife_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
value read at a month-end keeps it, each recursion opens at `t_entry()` or `d_base()` from
the opening state, and each recursion over the frame's end becomes a loop. Eighteen cells
are new with running in force, three of them the basis, which replace three References;
none of `WholeLife_KR_S`'s cells is gone. The twin identity compares every cell the two
share on the twins of `WholeLife_KR_S`'s points, and a cell of `WholeLife_KR_S`'s that this
model lacked would fail it.

| Cells | `WholeLife_KR_S` | `WholeLife_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, new | `12 T_y`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, past cover, on a Reference outside its domain, on a short pipeline and on an account off its basis | The frame starts at the valuation date |
| `pols_if`, `pols_if_at`, `pols_if_init`, `pols_if_pay`, `pols_waived` | each strand two cells a month from `pols_if_init` at `t = 0` | `BEF_DECR`; each strand one cell a month from `t_entry()`; `pols_if_init()` 0 unless in force; `BEF_NB` carried into `proj_len()` | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `pols_reinstate`; `pols_lapse_init`, new | `pols_lapse(t − 12)` from month 12 | the pipeline's lag `12 − t` while that month is before `t_entry()`; 0 outside cover | The 부활 of lapses before the valuation date (§6.2, *Decided* 5) |
| `pols_surr` | `pols_lapse(t) − pols_reinstate(t + 12)` | `pols_lapse(t) − reinstate_rate() pols_lapse(t)` where `duration_mth(t) + 12 < end_mth()` | No read twelve months ahead (R2); the same float |
| `pol_val_base_pp`; `pol_val_init`, new | from `V(0) = 0` at issue | from `pol_val_init()` at `d_base()`; raises before it | The account carried in |
| `loan_pp`; `loan_pp_init`, new; `loan_draw` | from 0 at issue; the draw keyed by `t` | from `loan_pp_init()` at `d_base()`, raising before it; the draw keyed by the policy month `u` | The balance carried in, history (K14) |
| `prem_int_rate`, `min_guar_rate`, `loan_spread`, new | References | cells reading the point's columns | The basis fixed at issue is each point's (§6.2, *Decided* 2) |
| `epv_death`, `annuity_due`, `epv_death_mth`, `annuity_due_mth`, `epv_death_acc_mth`, `annuity_due_acc_mth` | recursions forward to the end of cover | loops in one cell, the monthly ones reading the table's annual rate once an age | No chain over the frame (R2, *Decided* 7); a dependency a month, not an age |
| `cum_prem_pp` | a recursion back to issue | a loop from issue over the two amounts before and after the 감액, the second read only where a premium falls after it | No chain back to issue and no month-end past the frame's last; the same floats in the same order |
| `check_decrement_sum_resid`; `pols_exit_cum`, `pols_reinstate_cum`, new | `sum` re-adding the history at every month | running totals from `t_entry()` | Memory as the frame, not its square; §6.2's alternative to *Decided* 6 |
| `pols_on_books`, new; `check_pols_roll_fwd`, `check_decrement_sum`, `check_net_cf` | `roll_fwd_tol` and `val_tol max(SA, 1)` per policy | the same times `max(pols_on_books(), 1)` | The residuals are rounding on that many lives |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_pol_val_roll_fwd`, `check_pol_val_prosp`, `check_surr_chg_cap`, `check_cv_cliff`, `check_loan_roll_fwd` | over the month-ends from issue | from `d_base()`; the cliff's check where 납입완료 is not before it | The month-ends before the valuation date are history |
| `check_pol_val_prosp_resid` | 0 where `acc_int_rate() != prem_int_rate` | 0 on every 금리연동형 point | A 금리연동형 account is history, accrued at the rates declared before the valuation date; S's test computes the identity on a point declared, or floored, at its 예정이율, where it holds in S, accruing from issue at that one rate, and not here |
| `omega_age` | the first age of rate 1 in the file's order | the least age of rate 1 | `Data` accepts a sex's rows in any order; the same age on a table listed by age |
| `mort_rate_base`, `mort_rate`, `lapse_rate_base`, `lapse_rate`, `waiver_rate`, `pols_death`, `pols_lapse`, `premiums`, `claims`, `commissions` | unguarded, or guarded by `t < 0` | 0 outside cover, before any table or rate is read; each policy month on the policy clock | Before issue S's lookup raises `KeyError` below its table |
| `mort_rate_at_age`, `omega_age`, `lapse_rate_base`; `Data`'s checks | the tables read as they stand | each table checked by `Data` before a value of it is read; a mortality read below the table's ages refused by name | A blank rate is NaN, an infinite one certain death under the cap, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `surr_chg_pp`, `cv_std_pp`, `claims`, `expenses`, `loan_draw`, `check_surr_chg_cap_resid`, `check_acq_cost_cap_resid` | floors written `max(0.0, x)`, the surrender charge's run-off `max(0.0, 1 − d / n_sc)` among them | `max(x, 0.0)` | A NaN reaches the checks, where `max(0.0, x)` reads it as 0; no number moves |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)` | A point in force bears neither, one issued later both in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `inflation_factor` | from issue | from the valuation date | Valuation-date won for every point (D7) |
| `result_cf`, `result_val` | from issue | from the valuation date; `result_val`'s values 0 outside cover | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

One of `WholeLife_KR_S`'s own defects is kept rather than fixed, so that the twin identity and
the splice hold without exemptions (KRLIB-SEC-PLAN.md §6.2, *Decided* 4, and §9 item 8): the
benefits of the loan's draw month are settled net of the balance before the draw, not after
it. Another is refused rather than projected: a 감액 with a loan outstanding, which
`WholeLife_KR_S` pays net of a share of the loan and then keeps the whole balance against the
reduced contract, netting it twice, and a loan drawn at the 감액's anniversary, which it lends
against the value before the reduction it has just paid, 160% of what is left at a 감액 of
half (*Decided* 3, as M3's review found it). A waived policy that lapses returns to the
paying strand if reinstated, as in `WholeLife_KR_S`, and pays premiums again. A blank switch,
which `WholeLife_KR_S` reads as on in one cell and off in the next, and the states the
contract does not write, which it projects, are refused here, `WholeLife_KR_S` left as it is.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (KRLIB-SEC-PLAN.md KR2, M4). Compiling
changed how each cell reads its inputs and spells its codes, and no number: what its reports
computed on each committed point was frozen before the change, and they still compute it, to
1e-10 of each column's largest value (*Tests*, below); and every value the in-force model
cached on the committed points and on the full splice grid, 20,317,059 of them, was this
one's, bit for bit, when the change was made, every raise the same raise, and so was every
value of the cells the change made of the 20년납 annuity, where its band and the premium
period's coincide. Cell by cell, at every argument a full modelx sweep evaluates, the
compiled model computes what modelx computes, bit for bit, on the committed points, on the
points of the splice grid, which take the branches they do not, at the contract's longest
covers, on points where the caps on mortality and on lapse bind, on a point counting no
policy, on keys written as floats, at a 20년납 footing past the contract's age cache, where
the death claim passes the largest float and where a total added left to right parts from
`WholeLife_KR_S`'s. The compile tests hold it so on x86-64, and to 1e-12 relative elsewhere,
where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py whole_life                     # in place, beside the model
python build_sec_cy.py whole_life --out /tmp/wl       # elsewhere, with the CSVs
```

The tool exports the model to `WholeLife_KR_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `WholeLife_KR_SEC_nomx_cy/`, whose spaces are C
extension types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/whole_life")          # the directory holding the build
from WholeLife_KR_SEC_nomx_cy import mx_model as model
model.Projection[19].result_cf()                   # point 20, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about two minutes with gcc, 128 s here at a 1-minute load of 4, and needs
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
taught first (USLIB-SEC-PLAN.md R1 to R17), and krlib's `Term_KR_SEC` after it:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[19]` is point 20, and `point_id()` returns the
  label, which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `prem_term()` is `int(data.prem_term()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The three columns of opening state and
  the three of the basis fixed at issue are vectors too, and so is the 부활 pipeline, by
  point and lag.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the sex into the row of the mortality
  table it selects, `sex_code`, M 0 and F 1; the interest basis into the flag
  `is_linked`, 1 for the 금리연동형; and the lapse basis into the row of the lapse table,
  `lapse_basis_code`, log-linear 0 and flat 1. Each decodes as `WholeLife_KR_S` reads the
  column, which a test holds on every value a column can hold, and what it cannot hold it
  refuses (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from the table's first age, `mort_age_first`, so that the index is the
  age less the first, 101 wide as shipped, ages 15 to 115: sized by the table's own ages,
  which `Data` holds to one row an age, it pads nothing below the first, so that a table
  moved whole to far ages is no wider (KRLIB-SEC-PLAN.md §4, *Decided at M2*). Each sex's
  terminal age, the least age whose rate is 1, is `omega_age`, an int64 by sex, read
  whatever the order of the table's rows. The lapse table's three parameters are
  `lapse_table_array`, by basis and parameter, the first-year rate, the rate at 납입완료 and
  the ultimate rate. And the pipeline, `reinstate_pipeline_init`, by point and lag, 13 wide,
  lag 0 to 12, is padded at lag 0 and past each point's last lag, beside each point's count
  of lags and its last. The padding holds NaN, and nothing reads it. The one cell that
  reads each table checks its key against the table's extent first: `mort_rate_at_age`
  and `annuity_due_20yr` the age either side, and `pols_lapse_init` the lag from 1 to the
  point's last; the lapse table is read at a basis `Data` has decoded.
- **Each annuity a cell of its key.** `WholeLife_KR_S` keys its annuities-due by two
  arguments, an age and a term, `annuity_due(y, n)`, and the monthly ones by a month and a
  term; each is asked along one band, the age and the term summing to the end of a premium
  period, so a cell of two parameters would cache a square for a line. So each band is a
  cell of its first argument, its term formed from it: `annuity_due(y)` on the premium
  payment period's band, `annuity_due_20yr(y)` on the 20년납 footing's of the
  표준해약공제액's net premium, and `annuity_due_mth(u)` and `annuity_due_acc_mth(u)` on
  the payment period's months (USLIB-SEC-PLAN.md R15). The 20년납 footing's term is a
  Reference, which the contract does not bound, so `annuity_due_20yr` reads the mortality
  table itself, refusing an age the table lacks by name, and not `mort_rate_at_age`'s
  cache, which `spec_sec.py` sizes to the terminal age; a compile test holds it at a
  footing of 80 years, its ages past that cache. Each band is `WholeLife_KR_S`'s
  `annuity_due` to the bit at every age, which a test holds by `float.hex`.
- **Codes.** A timing or a kind, which `WholeLife_KR_S` spells as text, is an int
  Reference named as the text: `BEF_NB = 0`, `BEF_DECR = 1`, `BEF_LAPSE = 2` and `AFT_DECR
  = 3`, in the order of their instants within the month, and `DEATH = 0`, `LAPSE = 1` and
  `REDUCTION = 2`, in `result_cf()`'s order. A call reads as before, less the quotes:
  `pols_if_at(t, BEF_DECR)`. A string argument would give the cell a dictionary for a
  cache, where a code indexes a C array, so codes are numbered from 0 without a gap.
- **The claims total, a code of its own.** `WholeLife_KR_S` totals the three kinds as
  `claims(t)`, its `kind` defaulted to `None`, with Python's `sum`. A default compiles as
  a keyword parameter the typing guard refuses, and `None` is no C integer, so the total
  is `claims(t, ALL)`, `ALL = 3`, and `net_cf` reads it. In a 감액 month all three kinds are
  paid, and there a total added left to right can part from `sum`'s, which compensates
  since Python 3.12 (KRLIB-SEC-PLAN.md §6.2, *C*, *Sums*). So the total is `sum`'s loop
  written out, Neumaier's improvement of Kahan's summation, the rounding error of each
  addition carried and added back once at the end unless it is not a finite number, and a
  test holds it to `WholeLife_KR_S`'s by its bits in every month of every twin, on a point
  where a plain sum parts from it among them. Its four codes set the width of `claims`'
  cache, and the four timings `pols_if_at`'s, so no code inside the width is one a cell
  refuses. The kinds' order is `WholeLife_KR_S`'s, and it shows: the loop's total is the
  plain sum with its two additions' rounding errors added back, the same in every order
  wherever those errors sum to a float, so it parts only where a kind lies near or below
  half an ulp of the total, beside a rounding tie, which none of 6,400,000 random triples
  drawn at M4 met, and an accepted row does (M4's review, finding 1): S point 10's twin at
  a 부활 rate one float pair below 1, a 감액 share near 1e-19 and a flat lapse basis of
  0.12%, whose 감액 month's total is `0x1.edb4e3df2c749p+18` in `WholeLife_KR_S`'s order,
  `WholeLife_KR_S`'s own, and `0x1.edb4e3df2c74ap+18` reversed; a test holds it there, in
  modelx and compiled. It is the one sum `WholeLife_KR_S` takes with `sum`: the decrement
  sum's totals are running totals since the in-force step (§6.2, *Decided* 6). On Python
  3.11, whose `sum` adds left to right, `WholeLife_KR_S`'s total parts from this one in its
  last bit in a 감액 month, rarely, and the bit test skips there, naming Python 3.11; no
  cell moves at the twin identity's 1e-9.
- **The 표준해약공제액's parameters, floats.** The 해약공제계수 `surr_chg_coef`, the 20년납
  footing's `surr_chg_prem_years` and the 해약공제기간's cap `surr_chg_max_years` are
  parameters the projection computes with, where the contract's bounds, `issue_age_min` and
  the rest, are read by `proj_len()`'s refusals alone. So they ship as 20.0, 20.0 and 7.0,
  C `double`s compiled, and a value that is not whole, 20.5, is held as set and refused in
  both engines, the message printing it as the float it is, where an int Reference would
  hold 20.5 as 20 compiled and project on it without a word. The years are compared with
  counts and never converted: the annuity's and the run-off's loops count their years up
  to them.
- **No Python call kept.** No formula outside the reporting cells calls a Python builtin
  outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and `range`, which
  Cython turns into C on C numbers, and every `int` is of a C integer, an element of an
  int64 vector, an int Reference or a policy clock.
- **Zero divisors, none.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. No
  divisor an accepted input brings to 0 is left: each annuity sums from 1, the survival `1
  − q` is below 1 only where `q` is a table rate below 1, the surrender charge's run-off
  divides by 12 months or more, from years `proj_len()` holds to whole numbers 1 or more,
  and the log-linear lapse curve reads its first-year rate where it is above 0 and over a
  period of more than a year, the completion rate otherwise, as `WholeLife_KR_S` does.
- **Reporting cells stay Python.** `model_point()`, the label accessors `sex()`,
  `int_basis()` and `lapse_basis()`, and the three reports return a table row, text and
  DataFrames, for a reader, for `run_sec.py` and for the comparison with `WholeLife_KR_S`.
  No other cell calls them, so they cost the projection nothing. Each label validates its
  column, as `WholeLife_KR_S`'s do, so each returns text or raises, and compiles to `str`.
  The nine checks compile to C, each a `bint`.

The `Data` docstring lists its 35 vectors, arrays and extents, each with the column or file
it comes from. The six readers stay Python, returning DataFrames and a path, and no
`Projection` cell but `model_point()`, which the labels read, reads them. Every other cell
of `Projection`, 133 of its 140, returns a C `bint`, `long long` or `double`, and caches a
single value, or a C array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,334 by `t`, of `double`, `long long` or `bint` | the 38 cells of `t` alone: every count, rate, factor, premium and cash flow; the policy clock, its year and the attained age; the running totals and the checks' residuals of a month; and the flag `is_active` |
| a C array of 1,334 by 4 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 1,213 by policy month-end | the 18 cells of `d`: the account, the values, the bonus, the surrender charge, the premiums paid, the 환급률, the loan, the 감액's factor and the residuals of a month-end |
| a C array of 1,212 by policy month | `mort_rate_mth_at(u)`, the two EPVs and the two annuities of a month, and `loan_draw(u)` |
| a C array of 116 by attained age | `mort_rate_at_age(y)`, `epv_death(y)`, `annuity_due(y)` and `annuity_due_20yr(y)` |
| a C array of 13 by lag | `pols_lapse_init(lag)` |
| one `bint`, `long long` or `double` | the 64 other cells without a parameter: the point's numbers, flags, opening state and basis, the ends of its frame, the rates of a month, the net premiums and the surrender charge's cap, and the nine checks |
| a Python object, or `str` | the seven reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell the
run never calls compiles as a Python object. So `sample_sec.py` runs the three reports and
the nine checks on every committed point, and then the cells no report reaches:
`model_point()` and the three label accessors, which only a reader asks for; `point_id()`,
which only a refusal names; `disc_factor()`, which no formula reads;
`prem_gross_calc_pp()`, the premium on the model's own loading rule, and through it the
연납순보험료, the premium period's annuity and the 저해지 ratio; `premium_at_pp(t)`, the year's
premium in force; `pols_waived_exp(t)`, the waived strand's exposure, which the chain forms
in place; and the count at `AFT_DECR`, which only the 감액 reads, in its month, each in
every month of the frame and the month after it. It runs the committed points alone: the
export reads the CSVs of the directory the build is made in, which in place is the product
directory. The committed points leave branches untaken: the caps on mortality and on lapse,
every module on one 전기납 point and a loan after the cliff, which the splice grid's
variants take; and a power past the largest float. That still types every cell, because
every branch of a cell returns the one type its others return, a count a float in every
branch, `0.0` or `False` outside cover, and on points that take those branches the compiled
model computes modelx's numbers (above). The sample also raises the recursion limit, which
modelx raises and its export does not (*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and
in the month after it, `t = proj_len()`, which the roll-forward reads and the compile
tests' full sweep evaluates every monthly cell at; plus one because the index starts at
0, and no more, which a test holds to the spec's own derivation:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,334 | 1,333. The longest cover is 101 years, from `issue_age_min`, 15, to the end of the terminal year at `omega_age_max`, 115; issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, its frame is 12 × 101 + 120 = 1,332 months, `t = 0 … 1,331`, and the month after, 1,332, whose roll-forward residual reads the count carried into 1,333 |
| `t`, `timing`; `t`, `kind` | 1,334 by 4 | `t` as above, by the four timings, and by the three kinds and their total: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2) |
| `d` | 1,213 | 1,212: the month-end that closes the longest cover's last month, where the values, the surrender claim and the checks of a month-end read |
| `u` | 1,212 | 1,211: the longest cover's last month, where the prospective account's check reads the EPVs and the annuities |
| `y` | 116 | 115: the attained ages of cover, from an issue age to the terminal age, `omega_age_max` |
| `lag` | 13 | 12: the 부활's lag, `WholeLife_KR_S`'s twelve months, to which `Data` holds every lag |

`proj_len()` refuses an issue age outside `issue_age_min` to `issue_age_max` and a
mortality table whose terminal age for the point's sex is past `omega_age_max`, in modelx
as compiled, and `Data` a point issued more than `future_horizon_mth` months ahead and a
lag past 12, so no report on a point the model projects runs past these caches. Those three
References and the horizon are the contract the sizes are derived from; the 20년납 footing
bounds none, since its annuity reads the mortality table, not a cache. Lower
`issue_age_min`, raise `omega_age_max` or lengthen the horizon, and a report runs past the
caches in the compiled model alone: an argument past its size raises `IndexError`, naming
nothing, where modelx projects. Each needs the sizes derived again, as `spec_sec.py`
derives them, and a rebuild; a longer horizon, `t` raised to 12 × 101 + the horizon + 2.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `years` in `annuity_due_20yr(y)`, stays a Python object, though the
cell is typed `double`; and with it a local takes one type through its cell, so the claims
total's running sum is a local of its own, `s`, beside the policy month `u` the kinds read,
an int, where one name for both failed the build. Without `cpow`, `1 − (1 − q)^(1/12)`, the
monthly rate of every decrement here, is a complex power, which gcc computes with `cpow`
rather than `pow`, and its last bits can differ from Python's; and gcc fuses a multiply and
an add where the target has the instruction, one rounding where Python rounds twice. The
tool's docstring has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the measurements
that put each there. With all four, every compiled value here agrees with modelx bit for
bit. The compile tests hold each directive in the module's first line, and a static test
holds the tool's line to the two and no other: `cdivision=True` would make `//` on C
integers truncate where Python floors, and `boundscheck=False` or `wraparound=False` would
change what an `idx` outside the table reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of
1,087,544 bytes, the type's basic size, which holds every cell's cache, and deleting
it, `del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference
cycles, and only Python's cyclic collector frees it. That is why `run_sec.py --block`
collects after each release, in its frame pass and in its projections (*Run it*, above),
and a test runs the compiled runner on the committed points and finds no ItemSpace but the
base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no
limit raised. What it needs is stack. The deepest call the contract allows, a cold chain
head in the last month of the longest cover, the 전기납 point from 15 to the terminal age,
every module on, now or 120 months on, runs its chain back to `t_entry()` or `d_base()`,
1,211 months, one cell a month and at most sixteen more in modelx, which a test holds:
the count's, `net_cf`'s over it, the waived strand's, the decrement sum's and its running
total's, the account's and the loan's. Compiled with gcc, the deepest of them needs
between 192 and 256 KiB: called cold one after another, they ran on a thread of 256 KiB
and not of 192. A test runs every chain head at the longest cover in a thread of 1 MiB,
the stack Windows gives a program's main thread unless the program is linked for more,
and again on the main thread, which is where `run_sec.py --cython` runs. MSVC's frames may be larger than gcc's, and the
`cython_kr` CI job, which runs the test on Windows too, is the check on them. The export
recurses in Python instead, and the deepest of the cells the last month and the frame's
closing time read, each bisected called cold, is the decrement sum's running total of exits
at the closing time, `pols_exit_cum(proj_len())`, which C4's full sweep evaluates and which
needs a recursion limit of 2,474, 2,472 in the last month (M4's review, finding 5); the
count 2,455 and the account 2,439. A point in force past its loan's draw reads the payable
value there in `proj_len()`, at the foot of its count's chains, on a shorter frame: 2,448 on
the longest cover restated at month 13, its loan drawn at 12. The reports, checks and cells
the sample runs in ascending `t` need 236, the loan's draw reading the account back to
issue; so `sample_sec.py` sets 10,000, four times the deepest, 9,896, rounded up to the
thousand.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table or the pipeline, each assumption table a reader cannot read,
each point the frame refuses, in the order of its refusals, each Reference off its domain,
a key read beyond a table, either side, and what the vectors cannot hold, in a cell typed
`long long` or `double` as in a Python one, each naming its point's label on an extract
whose labels are no row's position plus one.

A message prints each Reference as the compiled model holds it: a rate, an amount and the
표준해약공제액's parameters as a float, and an age bound as an int. So a rate written as
an int, 2 or −1, or a bound written as a float gives one message in both engines, which a
test holds for each Reference a refusal prints. Each bound, `issue_age_min`,
`issue_age_max`, `omega_age_max` and `Data`'s `future_horizon_mth`, is an int, a C `long
long` compiled. modelx refuses one not finite by name on every point, and one not whole
too, the horizon in `Data`; the compiled model raises as NaN or an infinity is set, naming
nothing, before anything computes, and truncates a float as it is set: `issue_age_min`
15.5 runs compiled as 15, which modelx refuses by name, and the horizon 12.5 as 12 and −0.5
as 0, which `Data` refuses as not a whole number of months. A test holds what the compiled
model does as each is set. No formula but the refusals reads a bound, so it changes no
number of a point both engines accept. So set each bound as a whole number. The bounds on
the cover, `sum_assured_min` and `sum_assured_max`, are floats, held as set.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; and, as
  since the in-force step, an int column that is not a whole number or is `2**53` or more
  in size, and a code that names no sex, interest basis or lapse basis. A key written as a
  float, an age `40.0`, is read by its value, as `WholeLife_KR_S`'s lookups match it.
- A key beyond a table, by the one cell that reads it, where `WholeLife_KR_S`'s lookup
  raised `KeyError`: `point_id 11: mort_table.csv has no rate at attained age 14`, from
  `mort_rate_at_age(14)` on point 11, the table starting at 15, and the same from
  `annuity_due_20yr` at the first age its footing reads that the table lacks, below the
  table or past it; and a lag a point's pipeline does not hold, below 1 or past its last,
  on a point holding twelve lags, fewer or none, from `pols_lapse_init`.
- A power past the largest float, which Python's float power refuses with
  `OverflowError` where C's `pow` gives an infinity: expense inflation calls Python's own
  power where its is infinite from a finite base, so that the compiled model raises the
  platform's message as modelx does (uslib's *Record — M22* form), rather than carry an
  infinity on. Only an inflation far outside the product reaches it, above about 630 a
  year over the longest frame; a test reaches it at 1e20. From a base that is not finite,
  an inflation of NaN or infinity, the power carries the NaN or the infinity on in both
  engines, as `WholeLife_KR_S`'s does, and the cash flow statement's check fails. Every
  other power of the model raises a base from 0 to infinity to a power of 1 or less, a
  month's root or the lapse curve's year, and passes no float.
- A timing or a kind no cell takes, by the cell, as `WholeLife_KR_S`'s are: `invalid
  timing`, `invalid kind`.

An argument outside a cache raises `IndexError` in the compiled model alone: `net_cf(1334)`
or `net_cf(-1)`, which modelx answers with 0, the month being outside cover;
`pols_if_at(t, 4)` and `claims(t, 4)`, which modelx refuses as a timing and a kind it does
not take; `pols_lapse_init(13)`, which modelx refuses as a lag the pipeline does not hold;
`mort_rate_at_age(116)`, which modelx refuses past the table; `epv_death(116)`,
`annuity_due(116)`, `annuity_due_20yr(116)`, `pol_val_pp(1213)`, `cv_pp(1213)`,
`annuity_due_mth(1212)` and `loan_draw(1212)`, which modelx computes, 0.0 past cover; and
every cell inside a cache that reads past another's, a compiled call of each cell at its
cache's last argument found: `check_pols_roll_fwd_resid(1333)` and
`check_decrement_sum_resid(1333)`, which read the count and the running totals at 1,334,
past the `t` cache, where modelx answers 0.0; at the month-end 1,212, `prosp_val_pp`,
`check_pol_val_prosp_resid`, `check_pol_val_roll_fwd_resid` and
`check_loan_roll_fwd_resid`, which read the month 1,212, past the `u` cache, where modelx
answers 0.0 or refuses the attained age past the table; and `mort_rate_mth_at(1211)` on a
point issued after 15, which reads the annual rate at an attained age past the `y` cache,
where modelx refuses it past the table. No projection reads any of them. An `idx`
past the last row is refused in both, with an `IndexError` at the first read of a vector,
and `Projection[-1]` reads every vector at its last element in both, so it is the table's
last point, under that point's own `point_id()`; the compiled refusal test holds both
against modelx.

An annual mortality above 1 and an annual lapse above 1 are not refused but capped, in
both: `mort_rate` caps the product at 1 and `lapse_rate` the year's rate with the
bonus-date spike at 1, as `WholeLife_KR_S` does, and a compile test holds the two engines
equal on points where the caps bind, new business and in force. A NaN would stay NaN
through any cap, in both, which the compiled model computes as a comparison that keeps the
value unless the bound is smaller.

### Speed

`python tools/bench_sec_cy.py krlib/whole_life` builds the model into a temporary directory
and times one block run on three engines: modelx, the export and the compiled model. Each
engine runs the committed table repeated, in a process of its own, as `run_sec.py --block`
runs a block, each point projected and then released, and the 부활 pipeline repeated with it,
each copy's rows under its own points. `net_cf` is `net_cf(t)` summed over the frame, the
projection alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is
the report `run_sec.py` prints, which builds a DataFrame for each point. Each run of the
tool takes the fastest of three runs of each engine and loop. The tool was run on one build
of the model, `--build`, until three of its runs had every engine's run start at a 1-minute
load below 2, by the load the tool records as each starts, and each time below is the median
of those three, with the range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,016 | 0.712 ms (0.679–0.715) | 1.37 ms (1.37–1.53) | 88 MB |
| export | 608 | 9.43 ms (8.82–9.97) | 9.74 ms (9.32–9.96) | 88 MB |
| modelx | 128 | 335 ms (332–340) | 372 ms (354–376) | 151–152 MB |

On `net_cf` the compiled model runs 13.9 times its export (12.4 to 13.9 over the three), and
on `result_cf`, where building the DataFrame takes about half of its time, 7.1 times (6.1 to
7.3); it runs 469 times modelx on `net_cf` (466 to 500) and 259 on `result_cf` (242 to 274).
jplib's `WholeLife_JP_SEC`, timed the same way on its own points, ran 13.8 and 8.8 times its
export. A compiled `Projection` ItemSpace is a C struct of 1,087,544 bytes, whose every
cache it holds, so the release keeps a block flat: the compiled model's peak grew by less
than 0.1 MB over its 6,016 points in every run, where modelx's grew by 62.7 to 63.9 MB over
its 128. Reading the four files and building every `Data` vector and array for those points
took 0.04 to 0.05 s, and asking every point for its frame, the runner's first pass, 0.17 to
0.20 s. Every engine, loop and run summed `net_cf` over a copy of the table to the same
-2,262,074,009, to 1e-9 relative.

Measured on 2026-12-24 on a shared machine, no other heavy run beside it: 4 CPUs (an Intel
Xeon at 2.10 GHz), each engine's run starting at a 1-minute load between 1.00 and 1.48, one
run of the tool set aside for a start at 2.00; Linux, Python 3.13.18 and gcc 13.3.0, with
modelx 0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, on one build
of the model, `--build`.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`WholeLife_KR_S`'s ten points, every cell `WholeLife_KR_S` caches agrees with this model's
at the same arguments, to 1e-9 relative with no absolute floor, the residuals among them,
but the decrement sum's on Python 3.12 and later, floored at 1e-11, a tenth of its check's
tolerance, where `sum` compensates, a floor a test holds to that scope and that share; so
every golden of `tests/test_whole_life_kr.py` holds
here with no number copied. The kinds and timings are compared as the codes of the same
names, `WholeLife_KR_S`'s claims total, `claims(t)`, with `claims(t, ALL)`, and its
annuities' keys as this model's: a monthly annuity of a month and a term as the cell of the
month, and `annuity_due(y, n)`, whose two bands the comparison cannot tell apart, by a test
of its own, below. It also holds the family's other rules: every frame opens at
`t = 0`, `pols_if` is the `BEF_DECR` count, new business enters once, and nothing happens
before issue.

`tests/test_whole_life_kr_sec.py` holds the rest:

- **The splice**: each S point and eight variants, restated in force at months that straddle
  the product's events — the pipeline's first months, the first anniversary and the first
  부활, the surrender charge's end, the bonus spike and 납입완료 of the 7년납, the loan's draw, the
  10년납, 20년납 and 30년납 cliffs, the 감액 and the 부활 after it, and the terminal year — continues
  its S projection from there, in every cell and every report, with expense inflation at 0,
  each check's residual compared at a tenth of the check's own tolerance, the largest
  parting the full grid measures ten times inside it or more. The variants put every module
  a 전기납 point takes on the 전기납 point, every module on the 30년납 on the 금리연동형 basis, a 감액 and
  a loan after the cliff on the 무해지 point, the 금리연동형 floor and a loan inside 납입기간 on the
  금리연동형 point, a loan after the bonus date on the bonus point, the mortality cap below the
  terminal age on the anchor cell, the longest cover from issue age 15, and the 감액 point on
  the female table.
- **Future new business**: issued `k` months on, a point is S's projection moved `k` months,
  with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, and no cell keyed by the policy month, a ledger,
  a value or a check's residual, at a month-end before the one the point carries or past the
  frame's last, but the closed forms of the contract's terms read before it by design, the
  감액's factor, the premiums paid and the premium's pricing at issue; the values open at the
  month-end the point carries; every check closes on every row of the splice, the policy
  clock is a closed form, each chain, called cold, runs one cell a month at the longest
  cover, and no cell a chain recurses through formats a refusal.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count, the waived
  strand and the pipeline's lives scaled by 2.5, scaling every flow and moving no per-policy
  value; the checks closing on a trillion policies, and on a pipeline and on a waived
  strand carried at a paying count of 0, where each of the three residuals the scale serves
  passes its unscaled tolerance; and a reinstatement point counting no paying policy taking
  its lapses back, and continuing its S projection in every cell.
- **Validation**: each malformed table, pipeline or assumption table refused by name, each
  premium term and unit of cover off the contract's menus, a loan at or before the 감액's
  anniversary, each column `WholeLife_KR_S` reads with `int()` at a half and every int
  column's `2**53` bound among them, each table relabelled off its positions so that each
  refusal names the rows at fault by their labels, and `Data`'s rules held in their order;
  each member of the menus read, a 15-year term and 세납 terms to 60 and to 70 among them, and
  a 무해지 loan drawn at 납입완료 carrying its balance; each range read at its edge and refused one
  float past it; each sex's terminal age moved on its own and read by a man and a woman, and
  read with a table's rows out of order; `proj_len()`'s
  refusals held in their order; each bound of the contract refusing the value just past it,
  written as an int and as a float, the message whole, and a twin once the bound moves past
  it; a premium term, a loan and a 감액 past cover; an account off its point's basis; a
  balance carried from a draw that lent nothing, above a won, the payable value read at the
  top of the prospective check's tolerance, and a won from it and a balance off a value
  above 0 projecting; each
  Reference held to its domain; each Reference refused alike on every point where a value
  would be read as another, a check vacuous or a refusal unformable, and each value no point
  refuses failing a check or changing no number on every committed point; and every state
  `WholeLife_KR_S` reaches accepted in force.
- **Regeneration**: the committed table and pipeline are what the generator makes of
  `WholeLife_KR_S` today, and a point S counts 2 policies issued on gives counted columns
  twice S's at 1 and the per-policy ones the same.
- **History**: the loan's balance, the 금리연동형 account, the waived strand and the pipeline
  read and not recomputed, a 가산금리, a declared rate, an incidence or a reinstatement rate
  changed at the valuation date reaching back over no month already run; the basis fixed at
  issue read from each point; an event in the valuation month made then; the schedules
  fixed at issue derived from it; and the decrement sum's totals added left to right.
- The values outside cover, an unknown kind of claim and an unknown timing refused there
  too; a NaN reaching each cap and floor staying NaN, and each floor no accepted input
  reaches holding where a test reaches it; each residual's floor a tenth of its check's
  tolerance, ten times inside it; a 금리연동형 point declared at its 예정이율 closing every check; the premium, the cliff
  and renewal commission on the policy clock; expense inflation on the valuation clock; the
  block; an in-force extract without the generator's columns; the runner; the docstrings;
  and what the default run's core of the splice grid reaches.
- **The C step's representation**, in modelx, in seconds: `claims(t, ALL)` is
  `WholeLife_KR_S`'s total by its bits in every month of every twin, the 감액 months, where
  three kinds are paid together, among them, on a point where a plain sum parts from it
  and on a row where the kinds' order shows, the bit test skipped on Python 3.11, and at an
  infinite total; every decode is
  `WholeLife_KR_S`'s reading of every value a column can hold, each int written as a float
  among them, and the mortality and lapse arrays hold its rates in their places; the
  padding is NaN and each reader refuses a key outside its array, by name, at both ends,
  the pipeline's lags, the mortality table's ages in both its readers and a 20년납 footing
  past the table among them, on an extract labelled otherwise than by position; the
  mortality array is held from the table's first age on a table moved whole by `2**40`;
  each annuity band is `WholeLife_KR_S`'s `annuity_due` by its bits at every age; each
  `Data` vector is the int64 or float64, of the shape and from the source, the docstring
  states, and each code the value the *Codes* table gives it; every parameterless cell
  returns a Python number; the spec's sizes and the sample's limit are what their comments
  derive; the runner rebuilds exactly when a source is newer; a label the vectors cannot
  hold, a timing and a kind no cell takes are refused; and the one power past the largest
  float raises what `WholeLife_KR_S` raises, and from an infinite base returns what it
  returns.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, at the contract's longest
  covers, its oldest issue age and a pipeline twelve lags long, where the caps bind, on a
  point counting no policy, on keys written as floats, at a 20년납 footing past the
  contract's age cache, where the death claim passes the largest float, on the point where
  a plain sum parts from the total and on the row where its order shows, bit for bit on
  x86-64; `Data`'s mortality array
  and terminal ages, on a table moved whole by `2**40`, are modelx's; it refuses what
  modelx refuses, message for message, every refusal of the in-force suite among them, each
  naming its point's label on an extract labelled otherwise than by position, and raises
  `IndexError` past its caches, from each cell inside a cache that reads past another's,
  and past the table's last row; an int Reference set to NaN raises
  `ValueError`, and one set to an infinity `OverflowError`, as it is set, naming nothing,
  and a bound set to a value that is not whole is truncated; the deepest cold call of every
  chain at the longest cover runs on a stack of 1 MiB and on the main thread; a Reference
  set late clears no cache; and `run_sec.py --cython` prints what modelx prints. A test with
  no compiler holds every C4 comparison's `also` to the codes each cell takes in modelx,
  row by row.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen near the end of the module, and every later version, the compiled one among them,
must reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #krlib-std
<!-- END generated citation links -->
