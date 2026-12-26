# In-Force Implementation Notes

**Status:** Draft, 2026-12-21. `Pension_KR_SEC` is [`Pension_KR_S`](model.md) taught to
project from a valuation date. Besides contracts issued at that date, it takes contracts
already in force there, in any month of their deferral or of their payout after the
연금개시일 (*yeongeum gaesiil*, annuity commencement date), and contracts to be issued in the
ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`.
The product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models, the 연금저축보험 (*yeongeum jeochuk
boheom*, tax-qualified pension savings insurance): a 계약자적립액 (*gyeyakja jeongnibaek*,
account value) credited at the 공시이율 (*gongsi iyul*, declared rate) over a stepped
최저보증이율 (*choejeo bojeung iyul*, guaranteed floor), struck at the 연금개시일 into a
종신연금형 (*jongsin yeongeum-hyeong*, life annuity with a guarantee) or a 확정기간연금형
(*hwakjeong gigan yeongeum-hyeong*, annuity-certain). This page says what running in force
changes. The suffix adds lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`,
and `C` for the compiled form, as in `basiclife/BasicTerm_SC`, which the model took at its
C step (KRLIB-SEC-PLAN.md KR2, M20): it compiles under modelx-cython, and modelx runs the
same formulas (*The compiled model*, below).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Pension_KR_S` on another time axis, and it reads `Pension_KR_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are sourced [S1] [S2] [S4]
> [S7], the mortality basis is a **[std]** construction, not the 경험생명표 (*gyeongheom
> saengmyeongpyo*, experience table), and the lapse curve, the best-estimate mortality
> factor, the cash expenses and the policy loan rate are standardizations. No number the
> model prints is a reserve. Replace them with company data before drawing any conclusion
> from the numbers.

## Run it

```bash
python products/pension_savings/run_sec.py            # point 1: the anchor, issued at t = 0
python products/pension_savings/run_sec.py 11         # point 11: the anchor in force 84 months
python products/pension_savings/run_sec.py --block    # every model point, summed row by row
```

The first prints the twelve rows `run.py` prints for `Pension_KR_S`'s point 1, with the
account and the count behind them. Three lines to the same thing for point 11:

```python
import modelx as mx
model = mx.read_model("products/pension_savings/Pension_KR_SEC")
model.Projection[10].result_cf()     # point 11, the anchor in force 84 months
```

`Projection` takes `idx`, the position of a point in the table, from 0, as
`basiclife/BasicTerm_SC`'s does: `Projection[10]` is point 11, and its `point_id()` is 11.
`result_cf()` has `Pension_KR_S`'s columns — `pols_if`, `premiums`, `claims_annuity`,
`claims_death`, `claims_lapse`, `expenses`, `claim_expenses`, `commissions`,
`policy_loans` and `net_cf` — with one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts and the account behind it on
the same rows, `Pension_KR_S`'s columns with `pols_new_biz`, the contracts issued in the
month, second; and `result_tax()` is `Pension_KR_S`'s tax layer, which is no cash flow.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "yeongeum jeochuk
boheom", the account value "gyeyakja jeongnibaek", the annuity date "yeongeum gaesiil",
the annuity "yeongeum yeonaek" and its fund "pyeonggaaek", the guarantee period "bojeung
jigeup gigan", the payment holiday "napip yuye", the policy loan "boheom gyeyak daechul",
the dividends "gyeyakja baedang", the age basis "boheom nai", and amounts are in KRW.

The runner is Term's, `--cython` and `--build DIR` included. `--cython` runs the compiled
model and prints the same lines, building it with the library's own `build_sec_cy.py`
where no build is current (*The compiled model*, below).

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however long the contract has been in force, and
  the frame runs `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from
  the valuation date to the end of the frame.
- **`duration_mth(t)`, the policy clock**, counts the months since the 계약일 (*gyeyagil*,
  contract date) at time `t`: `duration_mth(t) = duration_mth_init() + t`, with
  `duration_mth_init()` read from the model point. The contract runs on it:
  `policy_year(t) = duration_mth(t) // 12 + 1`, the year the lapse curve and the ladder are
  read in, and `age(t) = issue_age() + duration_mth(t) // 12`, the attained 보험나이
  (*boheom nai*, insurance age) the mortality table is read at. `end_mth()` is
  `Pension_KR_S`'s frame from issue on that clock, `12 proj_years()`, to the terminal age
  on the 종신연금형 and to the last certain instalment on the 확정기간연금형;
  `annuitisation_t()` is its 연금개시일, `12 (m + h + d)`, and `switch_mth()` the same
  month on the valuation clock, `annuitisation_t() − duration_mth_init()`, negative on a
  point valued after it. `BasicTerm_SE` reaches the same numbers by adding one a month, a
  recursion as long as the frame; the closed form needs no such chain of calls.

Point 11 is the anchor in force 84 months. At `t = 0` it is in policy year 8, at attained
보험나이 47, and its frame has 888 rows, `t = 0 … 887`; `Pension_KR_S` projects the same
months as its rows 84 to 971. Its 납입완료 (*napip wallyo*, end of premium payment) falls
at `t = 156`, policy month 240, its 연금개시일 at `t = 216`, and its 보증지급기간 (*bojeung
jigeup gigan*, guarantee period) ends at `t = 336`. Point 38 is the hybrid point to be issued
13 months after the valuation date: `duration_mth(0) = −13`, it is on the books from
`t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 985 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained 보험나이 and the lapse curve at the policy year, its segment by 납입완료 and the 연금개시일; the 최저보증이율 ladder at the policy year; the premium to 납입완료 outside the 납입유예 (*napip yuye*, payment holiday) and the 추가납입 (*chuga napip*, additional premium) with it; the 계약체결비용 (*gyeyak chegyeol biyong*, acquisition charge) for seven years and the 계약관리비용 (*gyeyak gwalli biyong*, maintenance charge), paid-up from 납입완료; the 해약공제액 (*haeyak gongjeaek*, surrender charge)'s run-off; the 납입유예 from its model-wide start year; the 보험계약대출 (*boheom gyeyak daechul*, policy loan)'s draw at its model-wide year; the 계약자배당 (*gyeyakja baedang*, dividend) to the 연금개시일; the 연금개시일, the 100.1% floor and the strike; the instalments, the 보증지급기간, the certain period's end and the frame's end; the 연금수령한도 (*yeongeum suryeong hando*, annual withdrawal limit) and the withholding's age bands | the 공시이율 path a point reads, and expense inflation, each stepping on the valuation date's anniversaries |

The acquisition expense and the initial commission fall in the month of issue on the
contracts issued, `pols_new_biz(t)`, as in `basiclife/BasicTerm_SE`; the premiums, the
charges, the maintenance expense and the renewal commission in every month on the
contracts on the books.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[idx].result_cf()
          for idx in range(len(model.Data.model_point_table()))]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Pension_KR_S` computes: every cell the two models share agrees, at every argument
`Pension_KR_S` evaluates in its sweep, inside the frame, but `pols_if_init()`, now the count
already in force at the valuation date, 0 for new business, `model_point()`, a row of
another table, and `result_pols()`, which gains `pols_new_biz`; `rate_scenario`, renamed
`decl_path_id` for the path it names, holds the scenario's own name on a twin; and
`mort_table_name()`, the table the annuity is struck on, which names it by its code,
`ANNUITANT_ISSUE` for the point's issue table or `ANNUITANT_REVISED`, where `Pension_KR_S`
names it by its key, the tests holding each code to the key on every twin. Outside the frame
the two part: this model answers 0 for a month before issue and at `t = proj_len()`, where
`Pension_KR_S` reads its tables on, its `mort_rate(-1)` 0.0007900615 on the anchor's twin,
its `prem_paying(-1)` true, its `tax_credit_pp(-1)` 82,500 and its `mort_rate(972)` 1.0
against this model's 0.0, false, 0.0 and 0.0, and its `lapse_rate(-1)` raising.
`Pension_KR_S` charges the acquisition expense and the initial commission on its count at
`t = 0`, which on such a point is the count issued, so the two agree at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Pension_KR_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names,
`rate_scenario` renamed `decl_path_id`, two columns of the basis fixed at issue and nine of
opening state. Each state column is measured at the **valuation instant**, the start of
month 0, before any month-0 event. An event that falls at the valuation date itself is month
0's, the projection's first, made at the References and the tables of the valuation date,
as it is on a contract issued then, and is not history (USLIB-SEC-PLAN.md D6, precised at
its M7): on a point at its 연금개시일, the strike falls at `t = 0`, from the fund, the loan
and the dividends it carries, at the tables and the 공시이율 of the valuation date; and so
do a premium, a loan's draw and 납입완료 of a point valued in their month. Each state column
is what the contract has had, never re-derived from a Reference or a table, which is an
assumption from the valuation date on, so that an assumption changed there reaches back over
no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | contracts, not necessarily whole | for a point in force, the valuation date; for any other, its month of issue | the contracts in force at the valuation date, for a point already in force, each with an obligation open; the contracts issued, for one issued at or after it. Carried, and decremented by the month's deaths, surrenders and maturity |
| `duration_mth` | whole months | the valuation date | the contract's age in months: positive in force, 0 for a contract issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `decl_path_id` | a path of `decl_rate_table_sec.csv` | from the valuation date | the 공시이율 path the point is credited on, keyed by the month from the valuation date: `Pension_KR_S`'s scenario itself on a twin, and re-based to a restated row's month, `base-M84`, or a future row's, `hybrid-F13`, each copy keeping the scenario's `provenance` (KRLIB-SEC-PLAN.md §6.8, *Decided* 1; KR5) |
| `guar_ladder` | a ladder of `guar_rate_table_sec.csv` | issue | the 최저보증이율 ladder the contract was sold under, keyed by the policy year; `Pension_KR_S`'s ladder, `modal`, on every generated row (§6.8, *Decided* 2) |
| `mort_table_issue` | a table of `mort_table.csv` | issue | the 연금사망률 (*yeongeum samangnyul*, annuitant mortality) filed at 가입 (*gaip*, issue), which the `issue` vintage strikes on and the deferral is decremented on; `annuitant_issue` on every generated row (§6.8, *Decided* 2) |
| `lives_if_init` | a probability from 0 to 1 | the start of month 0 | the annuitant's survival from issue, which the published survival rolls on from and, past the 보증지급기간, the payout count divides by; 1 on a contract not yet in force; above 0 on a contract in force at or before its 연금개시일 on a 종신연금형 point, whose count is divided by the survival to the 연금개시일, and on any point counting contracts, a survival of 0 holding none |
| `cum_prem_pp_init` | won per contract, 0 or more | the start of month 0 | the premiums paid to date, which the 100.1% floor reads at the 연금개시일, between those of the months a 납입유예 cannot have suspended and those of every month since issue within the premium term, to 1e-12 of itself, history where the model-wide year of the 납입유예 has moved since; blank on a contract not yet in force |
| `av_pp_init` | won per contract | the start of month 0, before month 0's premium | the 계약자적립액, a finite number, below 0 where a 납입유예's charges have run it down; on a contract in force at or before its 연금개시일, and blank on every other point |
| `loan_pp_init` | won per contract, 0 or more | the start of month 0 | the 보험계약대출 outstanding, on a loan point valued after the draw and at or before its 연금개시일, at most the 해약환급금 (*haeyak hwangeupgeum*, surrender value) and a cent; blank on every other point, a point valued in the draw month drawing in month 0 |
| `div_acc_pp_init` | won per contract | the start of month 0 | the 계약자배당 accumulated, on a 배당 (*baedang*, participating) point in force at or before its 연금개시일, 0 where its `div_rate` is 0 and on a point in force one month, whose fund opened at nil; blank on every other point (§6.8, *Decided* 4) |
| `annuity_amount_pp_init` | won a year per contract, 0 or more | the 연금개시일 | the 연금연액 (*yeongeum yeonaek*, annual annuity) struck at the 연금개시일, on the 연금사망률 and the 공시이율 then, which a contract in payment keeps through a table revision, 0 where the 평가액 it was struck from is 0, and at most what that 평가액 strikes, `12 (1 − c)` times it on a 확정기간연금형 point and `24/13 (1 − c)` on a 종신연금형 point, `c` the annuity charge, to 1e-12; on a contract valued after its 연금개시일, and blank on every other point, whose annuity is struck in the projection at the valuation date's tables |
| `annuity_fund_net_pp_init` | won per contract, 0 or more | the 연금개시일 | the 평가액 (*pyeonggaaek*, the fund the annuity was bought with), the fund at its 100.1% floor plus the dividends less the loan, which the 연금수령한도 reads in every payment year, at least `min_fund_ratio` times the premiums paid, to 1e-12, on a point whose floor applies and that carries no loan and no dividend, and held to no floor on a 배당 or loan point, a 납입유예's charges taking the dividends below 0 and the loan netting against the fund; on a contract valued after its 연금개시일, and blank on every other point |
| `surv_to_payout_init` | a probability above 0, at most 1, at least `lives_if_init` | the 연금개시일 | the annuitant's survival from issue to the 연금개시일, which the count past the 보증지급기간 divides by; on a 종신연금형 point valued inside its 보증지급기간, and blank on every other point |
| `mort_table_struck` | `mort_table_issue` or `annuitant_revised` | the 연금개시일 | the vintage the ratchet struck the 연금연액 on, of the two it strikes between, which runs the payout's decrement too; on a `ratchet` 종신연금형 point valued after its 연금개시일, and blank on every other point |

On a point valued after its 연금개시일, the quantities struck there — the fund at its floor,
the floor itself and the annuity factors — are NaN: the point carries no fund to strike them
from, and no cell reads them; what they struck are the columns. The 계약자배당 is NaN there
too, inside the 평가액, where `Pension_KR_S` compounds it on, read by nothing. A state column
blank on a point, as the table says, reads as 0.0 from the C step on, a C `double` holding
no blank, where no formula reads it; the survival to the switch, read by
`lives_if_base()` on a 확정기간연금형 point in payment, where the count reads no ratio, is
0.0 there too.

The model reads every column of `model_point_table_sec.csv` but four, `policy_id` and the
three that record where the generator took each shipped row from, `row_kind`,
`source_policy_id` and `source_mth`: no cell or check reads them, and an administration
extract need not carry them. `run_sec.py`'s report reads those three where the table has
`row_kind`, to name the row of `Pension_KR_S`'s table each point was taken from, and leaves
that out where the table has none; a table with `row_kind` but without either of the other
two meets `KeyError` there. The report names each point by its `policy_id`, which no cell
reads, so that a table without it meets `KeyError` there.

`pols_if` is `pols_if_at(t, "BEF_DECR")`, the contracts in force at the start of the month
with the month's new business, which every flow of the month is weighted by; from the
연금개시일 it is the contracts with an obligation open, every one inside the 보증지급기간 and
the survivors after it.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault, by 25 rules in turn, the first that fails raising: a table without
one of the columns a formula reads; a `point_id` twice; a count that is not a number, zero
or more; a `duration_mth` that is not a whole number of months below `2**53` in size, or
that issues a contract more than `future_horizon_mth` months after the valuation date, a
horizon itself refused unless it is a whole number of months, 0 or more; a flag,
`min_fund_on`, `loan_on` or `par`, that is not 0 or 1; a sex, a payout form, a vintage or a
lapse basis it does not know; an issue age, a 납입기간 (*napip gigan*, premium term), a deferral
after it, a 연금개시나이 (*yeongeum gaesi nai*), a certain period, a guarantee or a 납입유예 that is
not a whole number, 0 or more, below `2**53` in size, which `Pension_KR_S` reads with `int`,
cutting 40.5 to 40 (KRLIB-SEC-PLAN.md §4, *Decided at the review of M1*), a blank, a text or
an infinity refused there too, as not whole; a 연금개시나이 that is not the issue age plus the
납입기간 plus the deferral; a 납입기간, a certain period or a guarantee the contract does not write,
5, 10, 15 or 20 years or the whole deferral of 5 or more, 10, 15 or 20 years and 10 or 20
years (`product-spec.md`), each held to its menu as a code is to its set; a 기본보험료 (*gibon
boheomnyo*, basic premium) that is not a number above 0, a 추가납입 that is not a number, 0 or
more, or above twice the 기본보험료, and the two above the annual contribution ceiling; a 해약공제액
or a dividend rate that is not a number, 0 or more, and a dividend on a 무배당 (*mubaedang*)
point; a 납입유예 longer than the pricing table's `holiday_max_years`, three years, or starting
past its 납입기간, and the pricing table's `holiday_max_years` itself past
`Data.holiday_max_years_max`, 3, the longest 납입유예 the compiled caches are sized for
(*Caches*, below); each opening-state column outside its range on the points that hold it,
or present on a point that does not, as the table above says, the states `Pension_KR_S`
brings no point to among them (premiums paid outside what the schedule can have paid,
dividends where none is declared or a month after issue, an annuity struck from a nil 평가액 or
above what its 평가액 strikes, a 평가액 below its 100.1% floor, a survival of 0 in the deferral on
the 종신연금형 or with contracts counted, a vintage struck the ratchet does not strike between);
a lapse basis, a path, a ladder or an annuitant table the tables do not hold; and the zero
divisors the tables and a point decide, on which `Pension_KR_S` raises an unnamed
`ZeroDivisionError` (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*): on a 종신연금형 point
on the issue or commencement vintage valued at or before its 연금개시일, `mort_be_factor` times a
rate its deferral reads at 1 or more, which takes the survival to the 연금개시일, the payout
count's divisor, to 0; and on a point valued at or before its 연금개시일, a credited rate there
at which the certain factor's `d^(12)` or a power `(1 + i) ** j` of the life factor rounds
to 0; and the 평균공시이율 at which a power `(1 + avg_decl_rate) ** s` of the 표준해약공제액's 주6
deduction, at a year of the 계약체결비용 within the premium term, rounds to 0, which the C step's
reading of every power found (M20). Each assumption table is checked before a value of it is
read: every table but the expense table as the model point table is read, and the expense
table at the first expense; a key that is not whole, gapped or repeated, a code it does not
know, a ladder without its year 0, a frequency other than 12 (§6.8, *Decided* 8), a terminal
age the rates fall short of or a law outside its domain, charges that take more than the
기본보험료, and a value that is blank, text, infinite or outside its range, a mortality or lapse
rate past 1 and a 공시이율 or a floor of −100% or below among them, each named with its lines;
and a read below the mortality table's first age or before a path's first month is refused
naming the point.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4): a contract bound, `issue_age_min`,
  `annuity_start_age_min`, `annuity_start_age_max` or `omega_age_max`, which only refusals
  and the terminal age read, not a finite number, at NaN bounding nothing and at an
  infinity bounding nothing or its refusal's `int()` raising `OverflowError` in place of
  the message, or not a whole number; and `roll_fwd_tol` not finite, at infinity passing
  every check and at NaN or minus infinity failing each, every check reading `proj_len()`
  first. `Data` refuses `future_horizon_mth` not finite the same way, and not a whole
  number of months;
- a point the contract does not issue: an issue age below `issue_age_min`, 0; a
  연금개시나이 outside `annuity_start_age_min` to `annuity_start_age_max`, 55 to 80, each of
  which `Pension_KR_S` refuses inline; an annuitant table the point reads whose terminal age
  is above `omega_age_max`, 120; and a 종신연금형 whose 보증지급기간 runs past its table's
  terminal age;
- a point whose frame ended at or before the valuation date;
- a loan above the 해약환급금 it is capped at, by more than a cent, on a loan point valued
  after the draw;
- a frame that reads a 공시이율 path past `Data.read_last_mth`, the last month the paths
  are held to, 1,573 as shipped, where the path moves: the compiled model's caches end
  there, and a path is held flat past it, so that such a frame would read a rate the path
  does not set. No frame of the shipped References reads past it.

No Reference of the model is left that a point reads and no point refuses: the charges, the
rates, the 100.1% ratio, θ and the loan's terms are `pricing_table.csv`'s, model-wide
(§6.8, *Decided* 2 and 7), each checked by `Data`, and expense inflation is
`expense_table.csv`'s.

## The model points

No row of `model_point_table_sec.csv`, `decl_rate_table_sec.csv` or
`guar_rate_table_sec.csv` is typed by hand. Every one is generated from `Pension_KR_S` and
its tables by `tests/kr_sec_support.py`, from the `Pension_KR_SEC` entry in its
`SEC_SPECS`, and the tests regenerate them and compare, so an edit to a `Pension_KR_S` row,
to its scenario or ladder table, or to a formula a row's state is read from reaches them or
fails the suite. In the source repository, `python tools/gen_sec_points.py Pension_KR_SEC`
writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `Pension_KR_S`'s worked example, both sexes, both payout forms, both lapse bases, the three 공시이율 scenarios, the three vintages and every module |
| 10 | derived | S point 1 at S month 12 | the anchor at its first anniversary |
| 11 | derived | S point 1 at S month 84 | the 계약체결비용's end in month 0 |
| 12 | derived | S point 1 at S month 125 | past the ladder's last step |
| 13 | derived | S point 1 at S month 240 | 납입완료 in month 0 |
| 14 | derived | S point 1 at S month 299 | the last surrender month |
| 15 | derived | S point 1 at S month 300 | the 연금개시일 in month 0, the annuity struck from the fund it carries |
| 16 | derived | S point 1 at S month 301 | in payment inside the 보증지급기간, the annuity, its 평가액 and the survival to the switch carried |
| 17 | derived | S point 1 at S month 420 | the first month past the 보증지급기간, the survival's ratio from the valuation date |
| 18 | derived | S point 1 at S month 965 | the terminal year's spread, at attained age 120 |
| 19 | derived | S point 2 at S month 301 | the female 종신연금형 in payment |
| 20 | derived | S point 3 at S month 240 | 납입완료 and the 연금개시일 at once, with no deferral after the premiums |
| 21 | derived | S point 3 at S month 481 | past its 20-year 보증지급기간 |
| 22 | derived | S point 4 at S month 421 | the 20-year 확정기간연금형 in payment |
| 23 | derived | S point 4 at S month 659 | its last instalment, the count maturing at `t = 0` |
| 24 | derived | S point 5 at S month 125 | the savings lapse basis in the deferral |
| 25 | derived | S point 5 at S month 361 | the 10-year 확정기간연금형 in payment, inside the 연금수령한도's ten years |
| 26 | derived | S point 6 at S month 30 | the floor scenario, credited at the 1.25% floor |
| 27 | derived | S point 6 at S month 60 | the 100.1% floor binding in month 0 |
| 28 | derived | S point 6 at S month 61 | in payment, the 연금수령한도 at 12% of the 평가액 |
| 29 | derived | S point 7 at S month 301 | the commencement vintage in payment |
| 30 | derived | S point 8 at S month 30 | inside the hybrid's 3.5% 확정이율 and the 해약공제액's run-off |
| 31 | derived | S point 8 at S month 61 | past both |
| 32 | derived | S point 9 at S month 100 | in its 납입유예, the charges taken from the fund |
| 33 | derived | S point 9 at S month 180 | the loan's draw in month 0 |
| 34 | derived | S point 9 at S month 200 | the loan and the dividends carried |
| 35 | derived | S point 9 at S month 324 | its 연금개시일 in month 0, the loan and the dividends netted, the floor withdrawn |
| 36 | derived | S point 9 at S month 325 | in payment under the ratchet, the vintage struck carried |
| 37 | derived | S point 9 at S month 444 | the first month past its 보증지급기간 |
| 38 | future | S point 8, 13 months on | the hybrid point, issued at `t = 13`, its path re-based |
| 39 | future | S point 9, 25 months on | the every-module point, issued at `t = 25` |

A derived row's `policy_count` is the count `Pension_KR_S` carries into that month, its
`pols_if(d)` before the month's decrements, and its state what S carries into it per
contract: the survival `lives_if(d)` and the premiums paid `cum_prem_pp(d)`; in the deferral
the fund `av_pp(d)`, the loan `loan_pp(d)` after the draw and the dividends `div_acc_pp(d)`
on a 배당 point; and after the 연금개시일 what S struck there, `annuity_amount_pp()` and
`annuity_fund_net_pp()`, the survival to the switch `lives_if(n)` inside the 보증지급기간, and
on the ratchet the vintage `mort_table_name()`; so the row continues the S projection from
there. Point 11 opens with a count of 0.815415, premiums paid of ₩42,000,000 and a fund of
₩43,288,545.09; point 16 with an annuity of ₩6,763,374.59 a year bought with a 평가액 of
₩160,294,805.59, a survival to the switch of 0.965743 and 0.609691 contracts in payment. Its
`policy_id` is the S row's with the month appended, `KR-PEN-0001-M84`, and a future row's
carries the months to issue, `KR-PEN-0008-F13`. Row `t` of a generated point is month
`t + source_mth` of its S point.

## Counts and timings

`policy_count()` is the contracts the point stands for, `Pension_KR_S`'s `pols_if_init`
renamed. Through the deferral the count is Term's chassis (KRLIB-SEC-PLAN.md §6.1).
`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the month of
issue, the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)`
takes four timings:

- `BEF_NB`, the contracts carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and through the deferral
  the month before's count at `BEF_DECR` taken through its deaths and then its surrenders,
  `(l − l q^m)(1 − w^m)`, `Pension_KR_S`'s product in its order, one cell a month; from the
  연금개시일, `Pension_KR_S`'s closed form on the count at `max(switch_mth(), t_entry())`:
  flat until the last certain instalment on the 확정기간연금형, and `max(1{guarantee}, L(t) /
  L_base)` times it on the 종신연금형, `L_base` the survival to the 연금개시일, its column, or
  on a point valued past the 보증지급기간 the survival it opens with (`Annuity_JP_SEC`'s
  form); 0 outside the frame;
- `BEF_DECR`, that count plus `pols_new_biz(t)`, the count that weights every cash flow of
  month `t`, which is `pols_if(t)`;
- `BEF_LAPSE` and `AFT_DECR`, `Pension_KR_S`'s, the count after the month's deaths and after
  all its decrements, the next month's `BEF_NB` from the 연금개시일.

Any other timing raises. The survival `lives_if(t)`, the fund, the premiums paid, the loan
and the dividends are chains of their own, each one cell a month, based at `t_entry()` on
the opening state, 0 before it. On a model just read, a cold `net_cf` at the 연금개시일 runs
10 cells deeper than one a month, 1,007 deep at the longest deferral the contract issues,
from 0 to a 연금개시나이 of 80 after a three-year 납입유예, issued now or 120 months on; in
the frame's last month 1,008, the payout count being a closed form on the count at the
연금개시일 and the survival's ratio read after the survival there; the survival across the
frame three deeper than its 1,452 months; and each chain head alone 1 to 5.

The count rolls forward as

```
pols_if_at(t, BEF_DECR) − pols_if_at(t + 1, BEF_NB) = pols_death(t) + pols_lapse(t) + pols_maturity(t)
```

at every `t` of every frame, and the count carried into `t + 1` is exactly the
end-of-month count, `pols_if_at(t, AFT_DECR)`. The carried count is not `pols_if(t + 1)`,
which holds the next month's new business on a point issued then. Inside the 보증지급기간 no
death is counted, every contract owed its instalments; past it the deaths are the count's
own run-off, `pols_if(t) − pols_if_at(t + 1, BEF_NB)`. The survival to the 연금개시일, which
the 종신연금형's count divides by in every payout month, is never 0 where the tables and the
point decide it, `Data` refusing a survival of 0 there and a table that takes it to 0 before
the 연금개시일; where the projection alone decides it, on a `ratchet` point whose table the
연금개시일 decides or a survival that underflows, the count divides by 0 and raises
`Pension_KR_S`'s own `ZeroDivisionError`, as `Pension_KR_S` does.

The frame is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Pension_KR_S`'s own frame
from issue on the policy clock. Outside the frame, before issue and from the frame's end on,
every flow, every rate and every amount per contract is zero, the published survival and the
premiums paid among them before issue. No cell reads a rate there, and no table is read at an
attained age or a policy year the contract does not have. The cells on the books, the
survival and the premiums paid, answer at the frame's closing time, `t = proj_len()`, which
the roll-forward reads.

Each floor and cap `Pension_KR_S` writes with its bound first, `max(0.0, v)`, which turns a
NaN into the bound, and the credited rate's `max(decl, floor)`, which loses a NaN floor, is
written here to keep a NaN of either operand, `v if v != v else max(0.0, v)`, and otherwise
`Pension_KR_S`'s own (KRLIB-SEC-PLAN.md §4, *Settled by Immediate's E step*): the credited
rate's floor, the 해약공제액's run-off and its statutory cap, the surrender value's floor, the
death and surrender benefits net of the loan, the loan's cap at the 해약환급금, the 100.1%
floor against the fund, the 평가액's floor, the factor's guarantee, the payout count's `max`
and its run-off's floor, the 세액공제 (*seaek gongje*, tax credit)'s cap, the law's age and
the floor in `check_cv_floor`'s residual. No input the frame accepts gives any of them a
NaN; the tests replace a formula to send each its own (JPLIB-SEC-PLAN.md §4, *Decided at
the review of M5*).

The checks whose residual weighs the count scale their tolerance by it,
`max(policy_count(), 1)`: the count's roll-forward, and the cash flow ledger, which
`Pension_KR_S` holds to `roll_fwd_tol` times `max(1, P)` per contract. Each residual is
rounding on that many contracts' flows. The checks of an amount per contract keep
`Pension_KR_S`'s tolerances, each read from the later of the 연금개시일 and the valuation
date: the 100.1% floor against the premiums paid there, and the guaranteed instalments due
from there against their number times `B / 12`. At one contract or fewer the tolerances are
`Pension_KR_S`'s.

## Departures from Pension_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read of a schedule at a month passed as `t` is a read at the policy month or the policy
year, and each recursion opens at `t_entry()` from the opening state. Twenty-three cells are
new with running in force, and five References, the contract's four bounds and `Data`'s
`future_horizon_mth`; one of `Pension_KR_S`'s cells, `rate_scenario`, is renamed
`decl_path_id`, for the path it names. Nine more are new with compiling, `point_id()`, the
label read by value, the decodes `sex_code`, `is_life_form`, `vintage_code`,
`lapse_basis_code`, `path_code`, `ladder_code` and `mort_table_struck_code`, and
`mort_row(table)`, a table's row of the mortality arrays; and the References of the codes,
`idx` and `Data`'s `read_last_mth` (*The compiled model*, below). The twin identity compares
every cell the two share on the twins of `Pension_KR_S`'s points, and a cell of
`Pension_KR_S`'s that this model lacked would fail it.

| Cells | `Pension_KR_S` | `Pension_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | the same on `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `duration_mth_init`, `duration_mth`, `t_entry`, `is_active`, `switch_mth`, new | `12 proj_years()` from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, past the frame, on a loan above its cap and on a Reference outside its domain | The frame starts at the valuation date |
| `annuity_start_age`, `addl_prem_pp`, `holiday_years`, `div_rate` | each raises on a value the contract does not write, naming nothing | the column alone; `Data` and `proj_len()` refuse each such value, naming the point | A fault is refused before a value is read |
| `pols_if_init`; `policy_count`, `pols_new_biz`, new | the column's count, at `t = 0` | the count in force, 0 unless in force; new business in its month of issue | Contracts in force open the count; new business joins it once |
| `pols_if`, `pols_if_at`; `lives_if_base`, new | `BEF_DECR` the base at `t = 0` and a recursion through `pols_if(t − 1)`; the payout's closed form on `pols_if(n)` and `lives_if(n)` | `BEF_NB` one cell a month from `pols_if_init()` at `t_entry()`; the closed form on the count at `max(switch_mth(), t_entry())` and the survival to the switch, its column or the survival at the valuation date | Term's chassis, and `Annuity_JP_SEC`'s payout |
| `lives_if`; `lives_if_init`, new | 1 at `t = 0` | from the column at `t_entry()` | The survival is history |
| `pols_death`, `pols_lapse`, `pols_maturity` | at `t` against `n` | at `duration_mth(t)`; the payout's run-off on `pols_if_at(t + 1, BEF_NB)` | Each event is a policy month |
| `decl_rate`; `decl_path_id`, new; `rate_scenario`, renamed | the scenario by the policy year from issue | the point's path by the month from the valuation date, 0 before issue | A declared rate is the valuation date's (§6.8, *Decided* 1) |
| `min_guar_rate`, `credit_rate`; `guar_ladder`, new | the block's one ladder; `max(decl, floor)` | the point's ladder by the policy year, 0 before issue; a NaN of either rate kept | The ladder is the point's (§6.8, *Decided* 2) |
| `mort_table_name`, `omega_age`, `mort_anchor`, `mort_rate_law`, `mort_rate_at_age`, `mort_rate_base`, `mort_rate`, `mort_rate_mth`; `mort_table_issue`, `mort_table_struck`, new | `annuitant_issue` for the block; the ratchet re-run from today's tables and the 공시이율 at `n` | the point's issue table; on a ratchet point valued after its 연금개시일 the vintage struck, its column; a read below a table's first age and a terminal age above `omega_age_max` refused | The issue vintage is the point's, and the vintage struck is history (K14) |
| `lapse_rate` | at `t` | at `duration_mth(t)`, 0 outside the frame | The curve's segments are policy months |
| `acq_charge_rate`, `maint_charge_rate`; `acq_charge_rate_pm`, `maint_charge_rate_pm`, new | at `t` | at the policy month, keyed by it, 0 outside the frame | `surr_chg_cap_pp` sums them over the premium term from issue, whatever the valuation date |
| `on_holiday`, `prem_paying`, `charge_from_av_pp` | at `t`; `prem_paying` true before issue | at `duration_mth(t)`; false before issue | The 납입유예 and 납입완료 are policy months |
| `av_pp`, `cum_prem_pp`; `av_pp_init`, `cum_prem_pp_init`, new | from 0 at `t = 0` | from the columns at `t_entry()` | The fund and the premiums paid are history |
| `loan_pp`, `div_acc_pp`, `div_credit_pp`, `policy_loans`; `loan_pp_init`, `div_acc_pp_init`, new | from 0 at `t = 0`, the draw at `t` | from the columns at `t_entry()`, the draw at the policy month; the dividends blank on a point valued after the 연금개시일 | The loan and the dividends are history (§6.8, *Decided* 4) |
| `surr_chg_cap_pp`, `surr_chg_pp`, `cv_pp`, `cv_pp_net`, `db_pp`, `db_pp_net` | the bound first, at `t` | the value first, at `duration_mth(t)` | A NaN is not read as the bound |
| `min_fund_pp`, `annuity_fund_pp`, `annuity_fund_net_pp`, `annuity_due_certain_factor`, `annuity_due_factor_on`, `annuity_amount_pp`; `annuity_amount_pp_init`, `annuity_fund_net_pp_init`, `surv_to_payout_init`, new | struck from today's tables at `n` | struck at `switch_mth()` on the valuation clock, the opening state where it is `t_entry()`; on a point valued after the 연금개시일 the annuity and its 평가액 the columns, and the rest NaN | No month before the valuation date is read (R1a), and what was struck is history (K14) |
| `annuity_pp`, `annuity_year_no`, `annuity_limit_pp`, `pension_tax_rate` | at `t` against `n` | at `duration_mth(t)`, 0 outside the frame; the limit reads the 평가액's column after the 연금개시일 | The instalments and the 연금수령한도 run on the policy clock |
| `expenses`, `commissions`, `claim_expenses` | the acquisition expense and the initial commission on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)`, at the policy month | A contract in force bears none, one issued later bears them in its month of issue |
| `inflation_factor` | `(1 + π)^(t // 12)`, from issue | the same text, `t` the valuation clock | A price level is the calendar's (D7) |
| `tax_credit_pp` | `min(contribution, cap)` | the cap's NaN kept | A NaN is not read as the bound |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_pols_roll_fwd`, `check_net_cf` | `roll_fwd_tol` per contract | the same times `max(policy_count(), 1)` | The residual is rounding on that many contracts |
| `check_av_roll_fwd_resid`, `check_cv_floor_resid`, `check_min_fund_resid`, `check_min_fund`, `check_annuity_total_resid`, `check_annuity_total`, `check_annuity_limit_resid`, `check_mort_law_resid` | at `t` against `n`, from `t = 0` | at `duration_mth(t)` and `switch_mth()`, from the later of the 연금개시일 and the valuation date | Each check reads the months the frame holds |
| every `check_*` | — | reads `proj_len()` first | No check answers on a point the frame refuses |
| `result_cf`, `result_tax` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; its rates read in cover alone | The contracts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |
| `pricing_basis`, `expense_basis`, `tax_basis`; `Data`'s nine checks, new | the tables as read | the tables as checked | A fault is refused before a value is read |

`Pension_KR_S`'s own defects are left in it: its tables and its model points checked only in
part, a blank rate lost through a bound-first floor or the credited rate's `max`, `int()`
cutting a column that is not whole, a frequency other than 12 priced at it and paid monthly
all the same, a run-off of one year dividing by zero, a survival of 0 at the 연금개시일, an
annuity factor's divisor of 0 and the 주6 deduction's discount at 0 dividing by zero, naming
nothing, and unscaled tolerances that fail from a million contracts. Here each is refused by
name or does not arise, but a survival to the 연금개시일 the projection alone takes to 0, which
raises `Pension_KR_S`'s own words, as it does there.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (KRLIB-SEC-PLAN.md KR2, M20).
Compiling changed how each cell reads its inputs and spells its codes, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-10 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points and on the full splice grid, 14,001,123 of
them, was this one's, bit for bit, when the change was made, but the opening state where it
is blank, which was NaN and is 0.0, on the rows that do not carry it and where no formula
reads it, 1,431 values, and with it the survival to the switch `lives_if_base()` reads on a
확정기간연금형 point in payment, where the count reads no ratio, 13 values. Cell by cell, at every
argument a full modelx sweep evaluates, the compiled model computes what modelx computes,
bit for bit, on the committed points, on the points of the splice grid, which take the
branches they do not, at the contract's longest covers, on points counting no policy, on
keys written as floats, at a 주6 deduction and a claims total past the largest float, where a
compensated total parts from a plain one and on tables whose values differ wherever a reader
could take one for another. The compile tests hold it so on x86-64, and to 1e-12 relative
elsewhere, where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py pension_savings                    # in place, beside the model
python build_sec_cy.py pension_savings --out /tmp/pension # elsewhere, with the CSVs
```

The tool exports the model to `Pension_KR_SEC_nomx/`, the Python package modelx's
`export` writes, which runs without modelx. It copies the CSVs beside the export when it
builds anywhere but here, because the package reads the CSVs of the directory that holds
it. It then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `Pension_KR_SEC_nomx_cy/`, whose spaces are C
extension types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/pension_savings")      # the directory holding the build
from Pension_KR_SEC_nomx_cy import mx_model as model
model.Projection[10].result_cf()                    # point 11, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`roll_fwd_tol` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes three to five minutes with gcc, 275 s and 198 s here beside other agents' work
at a 1-minute load of 2 to 5, and needs modelx-cython, which needs a C compiler, so the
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
taught first (USLIB-SEC-PLAN.md R1 to R17), and jplib's `Annuity_JP_SEC`, for its two
phases, and krlib's `Term_KR_SEC`, `Immediate_KR_SEC` and `VA_KR_SEC` after it:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[10]` is point 11, and `point_id()` returns the
  label, which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `issue_age()` is `int(data.issue_age()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The opening state is vectors too, each
  0.0 where blank, each read only where `Data` holds it present.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the sex into the row of the mortality
  table, `sex_code`, M 0 and F 1; the payout form into a flag, `is_life_form`; the vintage
  into its code, `vintage_code`, `ISSUE` 0, `COMMENCEMENT` 1 and `RATCHET` 2; the vintage
  struck into a table's code, `mort_table_struck_code`, -1 where blank; and the 해지
  basis, the 공시이율 path, the ladder and the issue table each into its number among its
  table's keys, in their sorted order, `lapse_basis_code`, `path_code`, `ladder_code` and
  `mort_issue_row`. Each decodes as `Pension_KR_S` reads the column, which a test holds on
  every value a column can hold, and what it cannot hold it refuses (below).
- **Tables indexed by integers.** The mortality table is an array by row, a table and a
  sex, `2 table + sex`, and attained age, held from each row's first age,
  `mort_age_first`, so that the index is the age less the first, 121 wide as shipped, ages
  0 to 120: sized by the table's own ages, it pads nothing below the first, so that a table
  moved whole to far ages is no wider (JPLIB-SEC-PLAN.md §4, *Decided at the review of
  M8*, which KRLIB-SEC-PLAN.md §4 carries). Beside it, each row's terminal age and the
  five parameters of its law, which `mort_rate_law` computes the stated rate from. The
  lapse table's premium-paying steps and the ladders' floors are held line by line, each
  line's keys and value a vector beside their count, which each reader scans as
  `Pension_KR_S`'s `max(k for k ...)` matches its keys, and the paid-up and in-payment
  rates a vector by basis; the 공시이율 paths an array by path and by month of the
  valuation clock to `read_last_mth`, 1,573, the last month a frame reads, the level in
  force there carried to it, NaN before a path's first month, `decl_path_first`, which
  `decl_rate` refuses to read (a future point's path, re-based to its own row, starts at
  its month of issue); and the pricing, expense and tax items each a number of its
  own, `data.acq_charge_rate()`, the counts of years among them ints. No array is sized by
  a key the file writes. The one cell that reads each table checks its key first, naming
  the point: `mort_rate_at_age` below a row's first age, `decl_rate` before the path's
  first month, and `proj_len()` a frame that would read a path past `read_last_mth` where
  it moves. Compiled cells hold no text, so a refusal that names a table, a path or a sex
  reads it from the point's row of the model point table.
- **Codes.** A timing, an instant, a kind or a table, which `Pension_KR_S` spells as text,
  is an int Reference named as the text: the count's `BEF_NB = 0` to `AFT_DECR = 3` and the
  fund's `BEF_PREM = 4` to `AFT_INT = 6`, one numbering, as `Annuity_JP_SEC` numbers its
  two families; `ANNUITY = 0`, `DEATH = 1` and `LAPSE = 2`, in `result_cf()`'s order, and
  `ALL = 3`, the total, which `Pension_KR_S` spells `claims(t)`; and the tables,
  `ANNUITANT_ISSUE = 0`, the point's issue table, and `ANNUITANT_REVISED = 1`. A call
  reads as before, less the quotes: `claims(t, DEATH)`,
  `mort_rate_at_age(ANNUITANT_REVISED, x)`. A string argument would give the cell a
  dictionary for a cache, where a code indexes a C array, so codes are numbered from 0
  without a gap; each 2-D cache of `t` shares one inner width, 7, the timings' and
  instants', so the kinds 4 to 6 lie inside the width, and a code of one family is one the
  other's cells refuse (below). `mort_table_name()`, the table the annuity is struck on,
  returns its code, where `Pension_KR_S` returns its key, text no C type holds
  (USLIB-SEC-PLAN.md R10).
- **The sums, written out.** `Pension_KR_S` sums with `sum` over a generator, which a
  compiled cell would run as a Python object: the 표준해약공제액's loading over the premium
  term's policy months and its 별표 14 주6 deduction over the 계약체결비용's years, in
  `surr_chg_cap_pp`, and a payment year's twelve instalments, in
  `check_annuity_limit_resid`. Each adds the same terms in the same order, `Pension_KR_S`'s,
  in a loop compensated as `sum` compensates floats from Python 3.12, Neumaier's
  improvement of Kahan's summation, and returns `Pension_KR_S`'s number to the last bit,
  which a test holds by `float.hex` on S's twins and a row of its own, where a plain total
  parts from it: the deduction on S's points 3 and 6, the instalments at 249 of the 379
  anniversaries in payment of S's nine twins, the residual the cell returns, the limit less
  them, at 9 of them, the subtraction rounding the drawn total's last bit away at the
  others, and the loading at a 기본보험료 of ₩6,000,001. And the order of the deduction's
  terms shows on an accepted row, which a test holds: S point 1's twin at a 기본보험료 of
  ₩2,808,280 on a pricing table whose 평균공시이율 is 3,859,670,642,563,481.5 and whose 별표
  14 coefficient is 0.0025, where the second and third of its seven terms add to an odd
  multiple of half an ulp of the first, beside a rounding tie, so that the terms reversed
  give another deduction and another cap; random draws of the rate, up to 2, met neither
  that rate nor that structure (M20's review, finding 2). The loading's order, over two
  runs of equal terms, showed on none of 200,000 draws, and a payment year's instalments
  are equal. Each sum's compensation is held at an infinite total too: the deduction at a
  평균공시이율 one float above −1, the loading at a 기본보험료 of 1e308, and a payment year's
  instalments at an annuity of the largest float, where the loop with its carried error
  put back whatever it is gives NaN and `Pension_KR_S`'s `sum` an infinity. On Python
  3.11, whose `sum` adds left to right, the sums part from `Pension_KR_S`'s in their last
  bits there, by at most 3.2e-16 relative, which the twin identity's 1e-9 compares as
  equal, and the bit tests skip, naming Python 3.11. The claims total is a chain of `+` in
  `Pension_KR_S`'s order, and at most two kinds pay in a month, the death and the surrender
  claims before the 연금개시일 and the instalment from it, so that `sum`, compensating or
  not, adds them to the same float, and no order of them can show; nor can its start, the
  death claim, the second term, a floor at 0.0 times the deaths, never being −0.0, which
  turns any −0.0 before it to 0.0, the instalment being −0.0 where an annuity in payment is
  written −0.0, which `Data` accepts (M20's review, finding 10). The guaranteed
  instalments' total stays `Pension_KR_S`'s `sum`, in `check_annuity_total`, a check,
  which stays Python.
- **Counts of years, ints.** The pricing table's counts of years, `acq_charge_years`,
  `surr_chg_years`, `surr_chg_cap_term_cap`, `surr_chg_cap_level_years`, `loan_draw_year`
  and `holiday_start_year`, and the tax table's 연금수령 limbs, `min_annuity_age`,
  `min_account_years` and `limit_denominator_base`, are `Data` ints, a C `long long`
  compiled, `Data` holding each to a whole number below `2**53` since the in-force step,
  where `Pension_KR_S` compares floats and calls `int()` per call.
- **The law, in the cell.** `mort_rate_law(table, x)` computes the stated rate as
  `Pension_KR_S` does, `round(round(1 − exp(−(A + B c^y)), 8) κ, 8)`, from `Data`'s
  parameters of the table's row: Python's `math.exp` and the builtin `round`, the two
  calls the registry admits in this cell alone, under `"python_calls"`, as jplib's
  `Annuity_JP_SEC` keeps its graduated rate. `check_mort_law_resid` reads it; nothing in
  the projection does.
- **No Python call kept** but those. No formula outside the reporting cells calls a Python
  builtin outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and
  `range`, which Cython turns into C on C numbers, and `mort_rate_law`'s two.
- **The engine cells.** `pricing_basis(item)`, `expense_basis(item)` and `tax_basis(item)`,
  an item by its name, and `mort_anchor(table, item)`, a parameter of a table's law by its
  name, are `Pension_KR_S`'s cells kept for its tests and the twin identity, called by no
  compiled formula, which reads each item's and parameter's own `Data` number instead; the
  registry names them as engine cells.
- **A power past the largest float, checked.** Python's float power raises `OverflowError`
  past the largest float where C's `pow` gives an infinity, so each power an accepted
  input pushes there calls Python's own power where its value is infinite from a finite
  base, and raises the platform's message in both engines, as `Pension_KR_S` raises it
  (uslib's *Record — M22* form): the expense inflation's `(1 + π)^(t // 12)`, π any number
  above −1; the life factor's discount `(1 + i)^j`, a 공시이율 and a floor above −1 having
  no upper bound; and the 주6 deduction's `(1 + i)^s` at the 평균공시이율. From a base that
  is not finite, the power carries the infinity or the NaN on in both engines, as Python's
  does. The certain factor's `(1 + i)^(−k)` is taken at a rate above 0 alone, below 1; the
  monthly rates take a twelfth root of a base from 0 up; and the law's `c^y` is held by
  `Data` at every age a projection reads, its check reading the power's overflow itself,
  which a compiled reader's C `pow` would carry on as an infinity, the rate 1, where Python
  raises: so both engines refuse the law.
- **The zero divisors, refused or worded as Python words them.** A compiled division by a
  C double raises Cython's `ZeroDivisionError: float division`, where Python's says
  `float division by zero`. `Data` refuses each divisor the tables and a point bring to 0 by
  name, and the C step's reading of every power found one more: the 평균공시이율 at which a
  power of the 주6 deduction is 0, a rate just above −1 over a 계약체결비용 of 22 years or
  more of the premium term, now its rule 25. Where only the projection decides a divisor,
  the survival to the 연금개시일 on a `ratchet` point or one that underflows, the payout
  count tests it first and raises Python's own words, as `Pension_KR_S` does; and so do the
  certain factor's `d^(12)` on a 종신연금형 point, which `Data` holds on the 확정기간연금형
  alone and a full sweep asks on every point, and the life factor's powers on a table the
  point does not read. Every other division is by a quantity `Data` or the formula holds
  above 0.
- **Reporting cells stay Python.** `model_point()`, the label accessors `sex()`,
  `payout_form()`, `mort_vintage()`, `lapse_basis()`, `decl_path_id()`, `guar_ladder()`,
  `mort_table_issue()` and `mort_table_struck()`, and the three reports return a table
  row, text and DataFrames, for a reader, for `run_sec.py` and for the comparison with
  `Pension_KR_S`. No other cell calls them, so they cost the projection nothing. The first
  four validate their column, as `Pension_KR_S`'s do, and compile to `str`; the other four
  return their column as read and are declared `object` in `spec_sec.py`. The nine checks
  compile to C, each a `bint`.

The `Data` docstring lists its 97 vectors, arrays, extents and items, each with the column
or file it comes from. The eighteen readers stay Python, returning DataFrames and a path,
and no `Projection` cell but `model_point()` and the engine cells reads them. Every other
cell of `Projection`, 135 of its 151, returns a C `bint`, `long long` or `double`, and
caches a single value, or a C array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,574 by `t`, of `double`, `long long` or `bint` | the 58 cells of `t` alone: every count, probability, rate, amount and cash flow; the policy clock, its year, the attained age and the 연금수령연차; the checks' residuals; and the flags `is_active`, `on_holiday` and `prem_paying` |
| a C array of 1,574 by 7 | `pols_if_at(t, timing)`, `av_pp_at(t, timing)` and `claims(t, kind)` |
| a C array of 1,452 by policy month | `acq_charge_rate_pm(m)` and `maint_charge_rate_pm(m)` |
| a C array of 2 by table | `omega_age(table)`, `mort_row(table)` and `annuity_due_factor_on(table)` |
| a C array of 2 by 121, by table and attained age | `mort_rate_at_age(table, x)` and `mort_rate_law(table, x)` |
| one `bint`, `long long` or `double` | the 67 other cells without a parameter: the point's numbers, codes and opening state, the ends of its frame and its windows, the items the projection reads through a cell, the statutory cap, the amounts and factors struck at the 연금개시일, and the nine checks |
| a dictionary, by an item's name | the engine cells `pricing_basis(item)`, `expense_basis(item)`, `tax_basis(item)` and `mort_anchor(table, item)`, which no compiled cell calls |
| a Python object | the twelve reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary but the engine
cells'.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell
the run never calls compiles as a Python object. So `sample_sec.py` calls every `Data`
cell of no parameter first, and then runs the three reports and the nine checks on every
committed point, and the cells no report reaches: every `Projection` cell of no
parameter, `model_point()`, `point_id()`, the eight label accessors and the decodes among
them; in every month and the month after the frame, the policy year and the codes the
reports and checks leave unread, the count at `AFT_DECR` and the fund at `BEF_PREM`; and
the engine cells at every item of their tables and every parameter of the point's issue
table. It runs the committed points alone: the export reads the CSVs of the directory the
build is made in, which in place is the product directory. The committed points leave
branches untaken: a credited rate at or below 0 at the switch, a power past the largest
float, the statutory cap at its floor and the 해약공제액 at its cap, and a survival to the
switch the projection takes to 0. That still types every cell, because every branch of a
cell returns the one type its others return, an amount or a count a float in every branch,
`0.0` or `False` outside cover, and a code or a year an int, and on points that take those
branches the compiled model computes modelx's numbers (above). The sample also raises the
recursion limit, which modelx raises and its export does not (*What a compiled run
needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and
in the month after it, `t = proj_len()`, which the roll-forward reads and the compile
tests' full sweep evaluates every monthly cell at; plus one because the index starts at
0, and no more, which a test holds to the spec's own derivation:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,574 | 1,573. The longest frame from issue runs from `issue_age_min`, 0, to the terminal age, `omega_age_max`, 120, 121 years, the 종신연금형's; issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, its frame is 12 × 121 + 120 = 1,572 months, `t = 0 … 1,571`, and the month after, 1,572, whose roll-forward residual reads the count carried into 1,573, as its death and surrender claims read their benefits there. `Data.read_last_mth`, the paths' last month, is the cache's last element, 1,573 |
| `t`, `timing`; `t`, `kind` | 1,574 by 7 | `t` as above, by the seven timings and instants, and by the three kinds and their total: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2). So the kinds 4 to 6, inside the width, are codes `claims` refuses, in either engine |
| `m` | 1,452 | 1,451: the policy month the charge rates read in the longest frame's last month, beyond the premium term's months the statutory cap sums |
| `table` | 2 | 1: the revised table's code |
| `table`, `x` | 2 by 121 | the tables by the attained ages to the terminal age, 120, at which the life factor reads the certain death |

`proj_len()` refuses an issue age below `issue_age_min`, a 연금개시나이 outside
`annuity_start_age_min` to `annuity_start_age_max`, a table whose terminal age is above
`omega_age_max` and a frame that reads a path past `read_last_mth` where it moves, in
modelx as compiled, and `Data` a point issued more than `future_horizon_mth` months ahead
and a pricing table whose `holiday_max_years`, the longest 납입유예, is past
`Data.holiday_max_years_max`, 3, the product's three spells of a year, so no report on a
point the model projects runs past these caches. A 납입유예 lengthens a 확정기간연금형 frame
from issue, `12 (Y − x + h + k)`, which runs to its last instalment at most
`annuity_start_age_max + holiday_max_years_max − issue_age_min + 20` years from issue, the
longest certain period 20, 80 + 3 − 0 + 20 = 103 years, inside the 종신연금형's 121; the
E step bounded the pricing item by nothing, and a 납입유예 of 22 years or more ran past the
caches (M20's review, finding 1), so §6.8's "`h` ≤ 3" is now held. Those References and
the horizon are the contract the sizes are derived from. Lower `issue_age_min`, raise
`omega_age_max`, lengthen the horizon or raise `holiday_max_years_max` past 21, and a
report runs past the caches in the compiled model alone: an argument past its size raises
`IndexError`, naming nothing, where modelx projects. Each needs the sizes derived again,
as `spec_sec.py` derives them, and `read_last_mth` with them, and a rebuild; a longer
horizon, `t` raised to 12 × 121 + the horizon + 2.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as the year `s` of the statutory cap's two loops, stays a Python
object, though the cell is typed `double`; without `cpow`, `1 − (1 − q)^(1/12)`, the
monthly rate of every decrement here, and `(1 + i)^(1/12)`, the month's credited rate,
are complex powers, which gcc computes with `cpow` rather than `pow`, and their last bits
can differ from Python's; and gcc fuses a multiply and an add where the target has the
instruction, one rounding where Python rounds twice. The tool's docstring has the detail,
and uslib's [`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the
measurements that put each there. With all four, every compiled value here agrees with
modelx bit for bit. The compile tests hold each directive in the module's first line, and
a static test holds the tool's line to the two and no other: `cdivision=True` would make
`//` and `%` on C integers truncate where Python floors, which only a full sweep would
meet, through the policy year of a point issued later, before issue, and
`boundscheck=False` or `wraparound=False` would change what an `idx` outside the table
reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 1,515,488
bytes, the type's basic size, which holds every cell's cache, and deleting it,
`del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference cycles,
and only Python's cyclic collector frees it. That is why `run_sec.py --block` collects
after each release, in its frame pass and in its projections (*Run it*, above), and a test
runs the compiled runner on the committed points and finds no ItemSpace but the base alive
after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no limit
raised. What it needs is stack. The deepest calls the contract allows are at the closing
time of the longest frame, from issue age 0 to the terminal age, 1,452 months, now or 120
months on, its 연금개시일 at 80 after the three-year 납입유예: the dividends' chain, called cold
there, runs back to `t_entry()`, one cell a month, and so do the survival's and the premiums
paid's; and in the last month the count's chain over the deferral, 996 months, before the
payout's closed form, and the claims' total, `net_cf` and the residuals over it. On a
`ratchet` point valued at or before its 연금개시일 each chain's first month reads
`mort_table_name()`, which compares the two vintages' annuity factors at the chain's foot,
so that the deepest call the contract allows is a ratchet point's. Compiled with gcc, each
bisected cold on a thread in a child of its own, the dividends at the closing time ran on
276 KiB on the ratchet and not on 272, the deepest (M20's review, finding 9), and on 270 on
the issue vintage; the count's head in the last month on 260; the claims' total, `net_cf`
and the cash flow residual there, and `net_cf` at the 연금개시일, on 254; the survival on 252
and the premiums paid on 234; the fund and the dividends at the 연금개시일 on 192 and the loan
on 178. The deepest is under §8's K22 rule of 320 KiB by 14%, where §6.8 estimated the
survival's at 314 to 342, so no chain is blocked by year. A test runs every
chain head at the longest cover, on the issue vintage and the ratchet, in a thread of 1 MiB,
the stack Windows gives a program's
main thread unless the program is linked for more, and again on the main thread, which is
where `run_sec.py --cython` runs. MSVC's frames may be larger than gcc's, and the
`cython_kr` CI job, which runs the test on Windows too, is the check on them. The export
recurses in Python instead: the deepest cold calls there, the survival and the dividends at
the frame's closing time on the ratchet, need a recursion limit of 2,940, on the issue
vintage the survival 2,934, the dividends 2,930 and the premiums paid 2,910, and the reports
and checks, which run in ascending `t`, need 862, so `sample_sec.py` sets 12,000, four times
the deepest rounded up to the thousand.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table, each assumption table a reader cannot read, each join the
tables do not hold, each zero divisor the tables decide, each point the frame refuses,
each Reference refused, a key read beyond a table, and what the vectors cannot hold, in a
cell typed `long long` or `double` as in a Python one, each naming its point's label on an
extract whose labels are no row's position plus one.

A message prints each Reference as the compiled model holds it: a tolerance as a float, and
a bound as an int. Each bound, `issue_age_min`, `annuity_start_age_min`,
`annuity_start_age_max`, `omega_age_max`, and `Data`'s `future_horizon_mth`, `read_last_mth`
and `holiday_max_years_max`, is an int, a C `long long` compiled. modelx refuses one not
finite by name on every point, and one not whole too, the horizon and the paths' month in
`Data`; the compiled model raises as NaN or an infinity is set, naming nothing, before
anything computes, and truncates a float as it is set: `annuity_start_age_min` 54.5 runs
compiled as 54, which modelx refuses by name, and the horizon 24.5 as 24 and −0.5 as 0,
which `Data` refuses as not a whole number of months, as it refuses `holiday_max_years_max`
at 2.5 as not a whole number of years. A test holds what the compiled model does as each is
set, and the holiday bound's refusal printing it in both of its forms, 2 and 2.0. No formula
but the refusals reads a bound, so it changes no number of a point both engines accept. So
set each bound as a whole number.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; and, as
  since the in-force step, an age, a term, a count of years or a month that is not a whole
  number below `2**53` in size, and a code that names no sex, form, vintage, basis, path,
  ladder or table. A key written as a float, an age `60.0`, is read by its value, as
  `Pension_KR_S`'s lookups match it.
- A key beyond a table, by the one cell that reads it, where `Pension_KR_S`'s lookup raised
  `KeyError` or an empty `max()` and named no point: an attained age below a table's first,
  and a month before a path's first, each naming the point. And `proj_len()` refuses a
  frame that reads a path past `read_last_mth` where the path moves.
- A power past the largest float, in Python's words (above). Only an input far outside the
  product reaches one: an expense inflation of 1e300 a year, a 공시이율 of 1e30, a
  평균공시이율 of 1e300; a test reaches each.
- A timing, an instant, a kind or a table no cell takes, by the cell, as `Pension_KR_S`'s
  are: `invalid timing`, `invalid kind` and `invalid table`.

An argument outside a cache raises `IndexError` in the compiled model alone:
`net_cf(1574)` or `net_cf(-1)` and `pols_if_at(1574, BEF_NB)`, which modelx answers with 0,
the month being outside the frame; `pols_if_at(t, 7)`, `av_pp_at(t, 7)` and `claims(t, 7)`,
which modelx refuses as a code the cell does not take; `acq_charge_rate_pm(1452)` and
`maint_charge_rate_pm(1452)`, which it answers with a rate; `omega_age(2)`, `mort_row(2)`,
`annuity_due_factor_on(2)`, `mort_rate_at_age(2, x)` and `mort_rate_law(2, x)`, which it
refuses as a table no code names; and `mort_rate_at_age(table, 121)` and
`mort_rate_law(table, 121)`, which it computes, the certain death and the law's rate. So do
the cells inside their caches that read past another's, each called at its cache's last
argument on every committed point and at the longest cover: in the `t` cache's last
month, 1,573, the count's roll-forward residual, which reads the count at 1,574, the
claims of a death or a surrender and their total, `net_cf` and the cash flow residual,
which read the benefits there, each of which modelx answers with 0. An `idx` past the last
row is refused in both, with an `IndexError` at the first read of a vector, and
`Projection[-1]` reads every vector at its last element in both, so it is the table's last
point, under that point's own `point_id()`; the compiled refusal test holds both against
modelx.

### Speed

`python tools/bench_sec_cy.py krlib/pension_savings` builds the model into a temporary
directory and times one block run on three engines: modelx, the export and the compiled
model. Each engine runs the committed table repeated, in a process of its own, as
`run_sec.py --block` runs a block, each point projected and then released. `net_cf` is
`net_cf(t)` summed over the frame, the projection alone, as `basiclife/BasicTerm_SC` is
timed on its `pv_net_cf()`; `result_cf` is the report `run_sec.py` prints, which builds a
DataFrame for each point. Each run of the tool takes the fastest of three runs of each
engine and loop. The tool was run on one build of the model, `--build`, until three of its
runs had every engine's run start at a 1-minute load below 2, by the load the tool records
as each starts, and each time below is the median of those three, with the range of the
three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,006 | 0.597 ms (0.529–0.651) | 1.45 ms (1.39–1.51) | 91 MB |
| export | 624 | 6.27 ms (6.27–6.56) | 6.31 ms (6.21–6.65) | 91 MB |
| modelx | 156 | 232 ms (230–233) | 249 ms (231–259) | 140 MB |

On `net_cf` the compiled model runs 11.0 times its export (9.6 to 11.9 over the three), and
on `result_cf`, where building the DataFrame takes about three fifths of its time, 4.4 times
(4.3 to 4.5); it runs 389 times modelx on `net_cf` (357 to 435) and 166 on `result_cf` (165
to 178). jplib's `Annuity_JP_SEC`, timed the same way on its own points, ran 11.0 times its
export on `net_cf` and 4.5 on `result_cf`, and `VA_KR_SEC` 11.6 and 6.1. The release keeps a
block flat: the compiled model's peak grew by less than 0.1 MB over its 6,006 points in
every run, where modelx's grew by 47.9 to 48.7 MB over its 156. Reading the nine files and
building every `Data` vector and array for those points took 0.39 to 0.45 s, and asking
every point for its frame, the runner's first pass, 0.19 to 0.23 s. Every engine, loop and
run summed `net_cf` over a copy of the table to the same -3,054,293,507, to 1e-9 relative.

Measured on 2026-12-25 on a shared machine, no other heavy run beside it: 4 CPUs (an Intel
Xeon at 2.10 GHz), each engine's run starting at a 1-minute load between 0.95 and 1.10, no
run of the tool set aside; Linux, Python 3.13.18 and gcc 13.3.0, with modelx 0.33.0,
modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, on one build of the model,
`--build`.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`Pension_KR_S`'s nine points, every cell `Pension_KR_S` caches agrees with this model's at
the same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so
every golden of `tests/test_pension_savings_kr.py` holds here with no number copied. It also
holds the family's other rules: every frame opens at `t = 0`, `pols_if` is `BEF_DECR`, which
is `BEF_NB` plus the month's new business, new business enters once, and nothing happens
before issue.

`tests/test_pension_savings_kr_sec.py` holds the rest:

- **The splice**: each S point and fourteen variants, restated in force at months that
  straddle the product's events — the first anniversary, the ladder's steps, the
  계약체결비용's end, 납입완료, the last surrender month, the 연금개시일 and the month after,
  the 보증지급기간's end, the 납입유예, the loan's draw, the certain period's last instalment
  and the terminal year's spread — continues its S projection from there, in every cell and in
  each of its three reports. The variants put every module on the anchor and on the point
  with no gap and the two certain forms; the 해약공제액 at its 별표 14 cap; a 납입유예 on the
  certain form; the floor scenario on the 종신연금형; the female ratchet in the money; the
  commencement vintage with a 20-year guarantee; the longest life cover, from issue age 0;
  the longest deferral, from 0 to 80 with a three-year 납입유예; the hybrid path on the
  certain form; a female annuitant from issue age 0, younger than the law's setback, on
  the ratchet; and the ratchet on the certain form, in payment. The commissions
  `Pension_KR_S` ships at 0 are switched on throughout, expense inflation held at 0, and
  the female revised vintage made heavier than the issue one, so that the ratchet strikes
  it. And a pair of rows on the charges at 0.5 and 0.5 holds the 해약공제액's statutory cap
  at its floor, 0, which no row on the splice's tables reaches.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there, its path re-based to `−k`.
- **The statement cells**: the cells of `Pension_KR_S` no report or check reads, the policy
  year and the two premium items no formula uses, and the codes of its coded cells none
  reaches, the count at `BEF_DECR` and the fund at `BEF_PREM`, swept over each S point's
  frame, so that the splice compares them too.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1` but the 연금수령한도's year of instalments, the
  policy clock is a closed form, each chain, called cold, runs one cell a month at the
  longest deferral and cover, and no cell a chain recurses through formats a refusal.
- **The count algebra**: the count's roll-forward and the payout's closed form on the count
  at the 연금개시일, `result_pols` against S's, the counts scaled by 2.5 scaling every flow
  and moving no per-contract value, and the checks closing on a million contracts, where
  the count's and the ledger's residuals pass their unscaled tolerances.
- **Validation**: each malformed table or assumption table refused by name, each column
  `Pension_KR_S` reads with `int()` at a half, a 납입기간, a certain period and a guarantee
  off their menus, a state no contract holds and every int column's and whole number's
  `2**53` bound among them, each table relabelled off its positions so that each refusal
  names the rows at fault by their labels, and `Data`'s rules held in their order, a row in
  each stretch of the list; each range read at its edge and refused one float past it; each
  zero divisor the tables and a point decide refused by name, one float past its edge, and
  read at it, and a survival the projection alone takes to 0 raising `Pension_KR_S`'s own
  words; each bound of the contract refusing the value just past it, written as an int and
  as a float, the message whole, and a twin once the bound moves past it, a guarantee
  ending at the terminal age read, and `proj_len()`'s order held by rows that each break two
  of its stretches, the terminal ages of the tables a point reads among them; each menu
  term of the contract projected, the 15년납 and an 8-year 전기납 with a 납입유예 at its
  latest start among them; each Reference refused alike on every point where a value would
  be read as another, a check vacuous or a refusal unformable; and every state
  `Pension_KR_S` reaches accepted in force, on the splice's tables and on an annuity charge
  of 1 and a 납입유예 from issue besides, the premiums paid on twelfths that are not exact
  among them.
- **Regeneration**: the committed table and its two companions are what the generator makes
  of `Pension_KR_S` today, and points S counts 2 contracts on give counts twice S's at 1 and
  the state per contract the same.
- **The basis per point**: two points of one block on two ladders, each continuing S on its
  ladder; a point filed on the revised vintage striking as S's commencement point does; and
  the loan at its cap continuing S's.
- **History**: the annuity, its 평가액, the survival to the switch and the vintage struck
  read and not recomputed, a mortality table and a 공시이율 revised at the valuation date
  reaching back over no month already run; and each opening column read by value by every
  cell that reads it.
- The contract's events on the policy clock and the 공시이율 and expense inflation on the
  valuation clock; a NaN that reaches a floor or a cap staying NaN; each check failing a
  residual that is not a number; the values outside the frame; the block; an in-force
  extract without the generator's columns; the runner; the docstrings; C4's cells beyond the
  sweep; and what the default run's core of the splice grid reaches.
- **The C step's representation**, in modelx: the sums written out as `sum` adds them,
  against `Pension_KR_S`'s by `float.hex` where `sum` compensates, after what rests on no
  sum, on S's twins and a row of the test's own on which the loading parts, each shown to
  part from S's terms added plainly, the deduction's order on a row of its own, the terms
  reversed giving another cap, and each sum at an infinite total, the 주6 deduction, the
  loading and a payment year's instalments; the claims total against its own kinds and S's
  `claims(t)` by `float.hex` on the committed points and six twins, two kinds at most
  paying in a month and the death claim never −0.0, and at an infinite total, and on
  annuities in payment written −0.0; every decode on every value a column can hold, a
  `savings` point first, the table readers at every age and the month readers in every
  month against S's; each reader at both ends on an extract labelled otherwise; the
  mortality array from each row's first age on a table moved by `2**40`; the vectors'
  dtypes and the docstring tables' shapes, sources and codes; every parameterless cell a
  Python number; the spec's sizes, the certain form's bound, `read_last_mth` and the
  sample's limit against their comments; the residual floors against their checks'
  tolerances and the partings measured, and Pension's absence from the conventions'
  3.11 floors on every Python; the runner's rebuild; what the vectors cannot hold and a
  code no cell takes; each power past the largest float against S's own `OverflowError`,
  and from a base that is not finite; the law at its domain's edge and one float past it;
  each vector on tables whose values differ wherever a reader could take one for another,
  five twins against S's there; the longest 납입유예 a Reference, `holiday_max_years_max`;
  and a frame reading a path past `read_last_mth`.
- **Compiled**, where modelx-cython and a compiler are at hand: C4, every cell compiled
  against modelx bit for bit, on the splice grid, the capped pair, the contract's extremes,
  points counting no policy, keys written as floats, past the largest float, the loading
  and the instalments among them, where the compensation shows, the deduction's order row
  among them, and on the tables that move every vector; the mortality array; every
  refusal message for message, the holiday bound's among them, the law at its edge and the
  bound written as a whole float accepted alike, and the compiled model's own `IndexError`s
  past its caches; the deepest cold chains on a 1 MiB stack, on the issue vintage and the
  ratchet; a Reference set late; and the runner compiled.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it, as the compiled one does.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #krlib-std
<!-- END generated citation links -->
