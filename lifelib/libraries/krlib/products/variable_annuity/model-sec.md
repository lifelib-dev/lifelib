# In-Force Implementation Notes

**Status:** Draft, 2026-12-20. `VA_KR_SEC` is [`VA_KR_S`](model.md) taught to project from
a valuation date. Besides contracts issued at that date, it takes contracts already in
force there, in any month of their 연금개시 전 보험기간 (*yeongeum gaesi jeon boheom gigan*,
the deferral) or of their payout after the 연금개시 (*yeongeum gaesi*, annuitisation), and
contracts to be issued in the ten years after it, as lifelib's `basiclife/BasicTerm_SE`
extends `basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models, the 변액연금보험
(*byeonaek yeongeum boheom*, variable annuity) written on a 특별계정 (*teukbyeol gyejeong*,
separate account) with its two guarantees; this page says what running in force changes,
and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in force, as
in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`: the same
formulas compile under modelx-cython, from `sample_sec.py` and `spec_sec.py` beside the
model (KRLIB-SEC-PLAN.md KR2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `VA_KR_S` on another time axis, and it reads `VA_KR_S`'s assumption tables in place,
> every assumption unchanged: the fee stack is the anchor carrier's published figures
> [S2], the guarantee design and its charges a second carrier's [S1]; every return
> assumption is a **[std]** standardization, the lapse scale a calibration and the
> mortality table a documented construction, not the 경험생명표 (*gyeongheom
> saengmyeongpyo*, experience table); and no number the model prints is a reserve. Replace
> them with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/variable_annuity/run_sec.py            # point 1: the anchor, issued at t = 0
python products/variable_annuity/run_sec.py 12         # point 12: the anchor in force 84 months
python products/variable_annuity/run_sec.py --block    # every model point, summed row by row
python products/variable_annuity/run_sec.py 12 --cython # point 12 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in three to four
minutes, and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer
than the build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints the twelve rows `run.py` prints for `VA_KR_S`'s point 1, with the account
behind them. Three lines to the same thing for point 12:

```python
import modelx as mx
model = mx.read_model("products/variable_annuity/VA_KR_SEC")
model.Projection[11].result_cf()     # point 12, the table's twelfth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `VA_KR_S`'s takes a `point_id`: `Projection[11]` is point 12, the anchor in
force 84 months, and its `point_id()` says so.
`result_cf()` has `VA_KR_S`'s columns — `pols_if`, `premiums`, `claims_death`,
`claims_lapse`, `claims_annuity`, `claims_maturity`, `withdrawals`, `fund_expenses`,
`expenses`, `commissions` and `net_cf` — with one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows,
`VA_KR_S`'s columns with `pols_new_biz`, the contracts issued in the month, second; and
`result_av()` and `result_charges()` are `VA_KR_S`'s, per contract.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "byeonaek yeongeum
boheom", the accounts "teukbyeol gyejeong" and "ilban gyejeong", the account value
"gyeyakja jeongnibaek", the strike "imi nabiphan boheomnyo", the withdrawal "jungdo
inchul", the annuity "yeongeum yeonaek", the age basis "boheom nai", and amounts are in
KRW.

The runner is Term's, and `--build DIR` runs a build made elsewhere (*The compiled
model*). The tool goes with the library, into lifelib and into a `lifelib.create()` copy,
so `--cython` builds there as here.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however long the contract has been in force, and
  the frame runs `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from
  the valuation date to the end of the frame.
- **`duration_mth(t)`, the policy clock**, counts the months since the 계약일 (*gyeyagil*,
  contract date) at time `t`: `duration_mth(t) = duration_mth_init() + t`, with
  `duration_mth_init()` read from the model point. The contract runs on it:
  `policy_year(t) = duration_mth(t) // 12 + 1`, the year the lapse scale and the
  commission are read in, `yrs_completed(t) = (duration_mth(t) + 1) // 12`, `VA_KR_S`'s
  count of the whole years the surrender charge runs off by, and `age(t) = age_at_entry()
  + duration_mth(t) // 12`, the attained 보험나이 (*boheom nai*, insurance age) the
  mortality table and the 위험보험료 (*wiheom boheomnyo*, risk premium) are read at.
  `end_mth()` is `VA_KR_S`'s frame from issue on that clock, `12 (omega_age −
  age_at_entry)`, and `t_ann()` its 연금개시, `12 (annuity_age − age_at_entry)`.
  `BasicTerm_SE` reaches the same numbers by adding one a month, a recursion as long as
  the frame; the closed form needs no such chain of calls.

Point 12 is the anchor in force 84 months. At `t = 0` it is in policy year 8, at attained
보험나이 47, and its frame has 876 rows, `t = 0 … 875`; `VA_KR_S` projects the same months
as its rows 84 to 959. Its 납입완료 (*napip wallyo*, end of premium payment) falls at
`t = 36`, policy month 120, its de-risking at `t = 120`, and its 연금개시 at `t = 156`.
Point 26 is the anchor to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros
but the 채권형 (*chaegwonhyeong*, bond fund) weight, which is 1 outside the deferral as
`VA_KR_S` gives it, and its frame has 973 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table and the 위험보험료 at the attained 보험나이, the lapse scale and the commission at the policy year; the premium to 납입완료 and the 추가납입 (*chuga napip*, additional premium) with its cumulative cap; the 계약체결비용 (*gyeyak chegyeol biyong*, acquisition charge) for ten years, the GMAB premium charge for seven, the 납입 후 계약관리비용 from 납입완료; the surrender charge's run-off over seven whole years; the de-risking at the three 계약해당일 before the 연금개시; the 중도인출 (*jungdo inchul*, partial withdrawal) at each anniversary from its first year, and its cumulative limit inside the first ten; the 연금개시, the transfer to the 일반계정 (*ilban gyejeong*, general account) and the strike; the instalments, the 보증기간 (*bojeung gigan*, guaranteed period) and the frame's end at `omega_age` | nothing: the model has no expense inflation, nor any other input that moves with the calendar |

The acquisition expense falls in the month of issue on the contracts issued,
`pols_new_biz(t)`, as in `basiclife/BasicTerm_SE`; the premiums, the charges and the
maintenance expense in every month on the contracts on the books.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
labels = model.Data.model_point_table().index
frames = [model.Projection[label].result_cf() for label in labels]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`VA_KR_S` computes: every cell the two models share agrees, at every argument `VA_KR_S`
evaluates, but `pols_if_init()`, now the count already in force at the valuation date, 0
for new business, `model_point()`, a row of another table, and `result_pols()`, which
gains `pols_new_biz`. `VA_KR_S` charges the acquisition expense on its count at `t = 0`,
which on such a point is the count issued, so the two agree at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `VA_KR_S`'s columns, its
count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, a column
for the value of each fund and four columns of opening state. Each is measured at the
**valuation instant**, the start of month 0, before any month-0 event. An event that falls
at the valuation date itself is month 0's, the projection's first, made at the References
and the tables of the valuation date, as it is on a contract issued then, and is not
history (USLIB-SEC-PLAN.md D6, precised at its M7): on a point at its 연금개시, the transfer
of the account and the strike of the annuity fall at `t = 0`, from the funds it carries,
at the tables of the valuation date; and so do a de-risking, a 중도인출 and the premium of a
point valued in their month. Each state column is what the contract has had, never
re-derived from a Reference or a table, which is an assumption from the valuation date on,
so that an assumption changed there reaches back over no month already run
(UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | contracts, not necessarily whole | for a point in force, the valuation date; for any other, its month of issue | the contracts in force at the valuation date, for a point already in force; the contracts issued, for one issued at or after it. Carried, and decremented by the month's deaths, lapses and maturity |
| `duration_mth` | whole months | the valuation date | the contract's age in months: positive in force, 0 for a contract issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `fund_pp_init_<j>` | won per contract | the start of month 0, before month 0's premium | the value of fund `j` of the point's set, one column for each fund a point's set holds, a fund of a set no point holds needing none and read as blank: history, which the de-risking and the funds' own returns move apart from the allocation (KRLIB-SEC-PLAN.md §6.9, *Decided* 9); 0 or more, within a cent, a depletion closing on a rounding of either sign, in the deferral; 0 after the 연금개시, the account having moved to the 일반계정; blank on a contract not yet in force, and in the column of a fund the set does not hold |
| `prem_paid_pp_init` | won per contract, 0 or more | the start of month 0 | the 이미 납입한 보험료 (*imi nabiphan boheomnyo*, premiums paid), the strike of both guarantees, re-based in proportion by every 중도인출 since issue: at most the premiums paid before the valuation month, and equal to them where none has been withdrawn, each within `1e-12` of them; blank on a contract not yet in force |
| `wd_cum_pp_init` | won per contract, 0 or more | the start of month 0 | the 중도인출 taken to date, which the ten-year cumulative limit reads; 0 where the 중도인출 is off, and until a 계약해당일 before the valuation month and the 연금개시 has borne one, the first at `12 max(wd_start_year, 1)`; blank on a contract not yet in force |
| `annuity_ann_pp_init` | won a year per contract, 0 or more | the 연금개시 | the 연금 연액 (*yeongeum yeonaek*, annual annuity) struck at the 연금개시, on the 연금사망률 and the 공시이율 then in force, which a contract in payment keeps through a table revision; present on a contract valued after its 연금개시 alone, and blank on every other point, whose annuity, if any, is struck in the projection at the valuation date's tables |
| `pols_annuitised_init` | contracts, at least `policy_count` | the 연금개시 | the contracts that annuitised, each owed the 보증기간's instalments whether its annuitant lives or not, of whom `policy_count` are alive; present on every contract valued after its 연금개시, since whether a formula reads it turns on the 보증기간, a Reference `Data` cannot see, and blank on every other point |

The gross premiums paid, which the 중도인출's cumulative limit reads, need no column: the
premiums are a deterministic schedule, so at `t_entry()` one loop sums the premiums of the
policy months before it from issue, in `VA_KR_S`'s order, and adds the month's, to the
last bit of `VA_KR_S`'s running sum (KRLIB-SEC-PLAN.md §6.9, *Decided* 3). And the four
quantities struck at the 연금개시 — the account then, the GMAB's base, its claim and the
annuity fund — are NaN on a point valued after it, which carries no account or strike to
strike them from, and which no cell reads; the annuity they struck is the column.

The model reads every column of `model_point_table_sec.csv` but three, those that record
where the generator took each shipped row from, `row_kind`, `source_policy_id` and
`source_mth`: no cell or check reads them, and an administration extract need not carry
them. `run_sec.py`'s report reads them where the table has `row_kind`, to name the row of
`VA_KR_S`'s table each point was taken from, and leaves that out where the table has none;
a table with `row_kind` but without either of the other two meets `KeyError` there. The
report names each point by its `policy_id`, which `VA_KR_S`'s `policy_id` cell reads, so
that `Data` refuses a table without it.

`pols_if` is `pols_if_at(t, BEF_DECR)`, the contracts in force at the start of the month
with the month's new business, which every flow of the month is weighted by; the
annuitised count beside it, `pols_annuitised()`, is the count an instalment is owed to
inside the 보증기간.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault, by 20 rules in turn, the first that fails raising: a table
without one of the columns a formula or a check reads, `point_id` and `policy_id` among
them; a `point_id` twice; a count that is not a number, zero or more; a `duration_mth` that is not a whole
number of months below `2**53` in size, or that issues a contract more than
`future_horizon_mth` months after the valuation date, a horizon itself refused unless it
is a whole number of months, 0 or more; a `gmab` that is not 0 or 1, which `VA_KR_S` reads
with `int`, so that 0.5 would be the 미보증형 (*mibojeunghyeong*, the form without the GMAB);
a sex it does not know; an issue age, a 연금개시나이, a 납입기간 (*napip gigan*, premium
term) or a 중도인출's first year that is not a whole number, 0 or more, below `2**53` in
size, which `VA_KR_S` reads with `int`, cutting 40.5 to 40 (KRLIB-SEC-PLAN.md §4,
*Decided at the review of M1*), a blank, a text or an infinity refused there too, as not
whole; a 납입기간 the contract does not write, 5, 7, 10, 12, 15 or 20 years
(`product-spec.md`), held to its menu as a code is to its set; a deferral after 납입완료
below the contract's minimum 거치기간 (*geochigigan*), seven years or five on a 5년납; a
기본보험료 (*gibon boheomnyo*, basic premium) that is not a number above 0; a 추가납입
ratio that is not a number, 0 or more, and a 중도인출 ratio that is not a number from 0 to
1; a strike or a withdrawals to date that is not a number, 0 or more, on a contract in
force, or present on one not yet in force, and a withdrawal to date where the 중도인출 is
off; an annuitised count that is not a number at least the count, or an annuity that is
not a number, 0 or more, on a contract valued after its 연금개시, or either present on any
other point; a fund set, a return path or a crediting basis the tables do not hold, or a
path that sets no return for a fund of the point's set; and a fund's value that is not a
number, 0 or more within a cent, on a contract in force, or not 0 after the 연금개시, or
present on a contract not yet in force or in the column of a fund its set does not hold,
and a fund's column missing where a point's set holds the fund. Each assumption table is
checked before a value of it is read, in the cell the projection asks first: a key that is
not whole, gapped or repeated, a code no point holds, a band out of order, a fund set
without a 채권형 fund or whose allocations do not sum to 1, charges that leave no premium for
the 특별계정, and a value that is blank, text, infinite or outside its range, a mortality or
lapse rate past 1 and a return of −100% or below among them, each named with its lines;
and a read past the mortality table's ages or below the 위험보험료's first band is refused
naming the point.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4): a contract bound on an age,
  `issue_age_min`, `issue_age_max`, `annuity_age_min`, `annuity_age_max` or
  `omega_age_max`, which only refusals read, not a finite number, at NaN bounding nothing
  and at an infinity bounding nothing or its refusal's `int()` raising `OverflowError` in
  place of the message, or not a whole number; `basic_prem_pp_max` not a finite number;
  `omega_age`, the age the frame runs to, not a finite whole number, or above
  `omega_age_max`, 120; each count of years a window runs, `acq_charge_years`,
  `gmab_charge_years`, `surr_chg_years`, `guar_period_years`, `derisk_lead_years` and
  `wd_cum_cap_years`, not a finite whole number, 0 or more; the de-risking's target and
  each rung of the 채권형 ladder not a finite number from 0 to 1; the 추가납입's cap and the
  중도인출's two limits not finite; and `roll_fwd_tol` or `val_tol` not finite, at infinity
  passing every check and at NaN or minus infinity failing each, every check reading
  `proj_len()` first. `Data` refuses `future_horizon_mth` not finite the same way, and not a
  whole number of months;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 15 to 70; a 연금개시나이 outside `annuity_age_min` to `annuity_age_max`,
  45 to 80, or at or past `omega_age`; a 기본보험료 above `basic_prem_pp_max`, ₩1,000,000 a
  구좌 (*gujwa*, unit); a 추가납입 ratio above `addl_prem_cap_ratio`, 200%, which the cap
  then reaches only at equality (§6.9, *Decided* 6); and a fund set that puts less of the
  premium in the 채권형 than the ladder's floor for the point's deferral; each of which
  `VA_KR_S` projects without a word (`product-spec.md`);
- a point whose frame ended at or before the valuation date;
- on a point that withdraws, a `wd_max_cv_ratio` outside 0 to 1 or a `wd_min_residual_pp`
  below 0;
- on a point in force, an opening state `VA_KR_S` never reaches, which `Data` holds only to
  a number, 0 or more (JPLIB-SEC-PLAN.md §4, *Decided at the review of M13*): a strike
  above the premiums paid before the valuation month, the premium schedule summed from
  issue as the gross premiums paid are, which each 중도인출 only lowers, or below them
  where nothing has been withdrawn, each by more than `1e-12` of them, the ulp by which
  pandas' default parser may read a 17-digit text back admitted; and withdrawals to date
  above 0 on a point valued at or before its first 중도인출's 계약해당일, or whose first
  falls at or after its 연금개시, where none falls.

Each stretch is refused before the next, and the tests hold the order.

No Reference of the model is left that a point reads and no point refuses: the model has
no expense inflation and no switch held in a Reference, its charges, its rates and its
returns being the tables'.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`VA_KR_S` and its tables by `tests/kr_sec_support.py`, from the `VA_KR_SEC` entry in its
`SEC_SPECS`, and the tests regenerate it and compare, so an edit to a `VA_KR_S` row or to
its fund table reaches it or fails the suite. In the source repository,
`python tools/gen_sec_points.py VA_KR_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `VA_KR_S`'s worked example, both sexes, both guarantee forms, the three return paths, the three rungs of the 채권형 ladder, the 추가납입, the 중도인출, both crediting bases and the issue envelope |
| 11 | derived | S point 1 at S month 12 | the anchor at its first anniversary, the surrender charge's first step |
| 12 | derived | S point 1 at S month 84 | the GMAB premium charge stopped and the surrender charge run off, in the deferral |
| 13 | derived | S point 1 at S month 120 | 납입완료 at `t = 0`, the deduction stepping up |
| 14 | derived | S point 1 at S month 205 | a month after the de-risking: the funds at about 80/20 against a 50/50 allocation |
| 15 | derived | S point 1 at S month 240 | the 연금개시 at `t = 0`, struck from the funds it carries |
| 16 | derived | S point 1 at S month 300 | in payment, the annuity and the annuitised count carried |
| 17 | derived | S point 1 at S month 361 | a month past the 보증기간's end |
| 18 | derived | S point 1 at S month 959 | the anchor's last month, at attained age 119: a one-row frame |
| 19 | derived | S point 4 at S month 240 | the low path at its 연금개시, the GMAB in the money |
| 20 | derived | S point 6 at S month 60 | a 5년납 at 납입완료 on the 80/20 rung |
| 21 | derived | S point 7 at S month 145 | a month into payment on the 70/30 rung |
| 22 | derived | S point 8 at S month 121 | the 추가납입 paid, a month past 납입완료 |
| 23 | derived | S point 9 at S month 133 | a month after a 중도인출, the strike re-based and the withdrawals to date carried |
| 24 | derived | S point 9 at S month 144 | a 중도인출 at `t = 0` |
| 25 | derived | S point 10 at S month 200 | the issue envelope in payment, on the floor-only crediting basis |
| 26 | future | S point 1, 13 months on | the anchor, issued at `t = 13` |
| 27 | future | S point 9, 25 months on | the 중도인출 point, issued at `t = 25` |

A derived row's `policy_count` is the count `VA_KR_S` carries into that month, its
`pols_if(d)` before the month's decrements, and its state what S carries into it per
contract: each fund `fund_pp(d − 1, j)`, the strike `prem_paid_pp(d − 1)` and the
withdrawals to date `wd_cum_pp(d − 1)`; and after the 연금개시 the annuity S struck,
`annuity_ann_pp()`, and the count that annuitised, `pols_if(T)`; so the row continues the S
projection from there. Point 12 opens with a count of 0.286063, funds of ₩12,057,093.28
and ₩11,971,243.19 and a strike of ₩25,200,000; point 16 with an annuity of
₩2,178,961.61 a year on 0.092584 contracts annuitised. Its `policy_id` is the S row's with
the month appended, `VA-000001-M84`, and a future row's carries the months to issue,
`VA-000001-F13`. Row `t` of a generated point is month `t + source_mth` of its S point.

## Counts and timings

`policy_count()` is the contracts the point stands for, `VA_KR_S`'s `pols_if_init`
renamed, and the count is Term's chassis (KRLIB-SEC-PLAN.md §6.1). `pols_if_init()` is the
count in force at the valuation date: `policy_count` for a point already in force, 0 for
any other. `pols_new_biz(t)` is `policy_count` in the month of issue, the month with
`duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` takes four timings:

- `BEF_NB`, the contracts carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and after it the month
  before's count at `BEF_DECR` less its deaths, its lapses and, in the frame's last month,
  its maturity, one cell a month; 0 outside the frame;
- `BEF_DECR`, that count plus `pols_new_biz(t)`, the count that weights every cash flow of
  month `t`, which is `pols_if(t)`;
- `BEF_LAPSE` and `AFT_DECR`, `VA_KR_S`'s, the count after the month's deaths and after
  all its decrements.

Any other timing raises. Each fund, `fund_pp(t, j)`, and the strike, the withdrawals to date
and the gross premiums paid are chains of their own, each one cell a month, based at
`t_entry()` on the opening state, 0 before it; each fund reads its month before first, and
then takes the month's steps from its instants, so that the chain is the fund's alone and
each of its frames a small cell's (*The compiled model*). On a model just read, a cold
`net_cf` in the 연금개시's month runs 20 cells deeper than one a month, 800 deep at the
longest cover, issued at 15 with its 연금개시 at 80 and run to `omega_age`, issued now or
120 months on, the first month's instants running above the fund's chain at its foot; in
the frame's last month 9 deeper; and each chain head alone 5 to 16.

The count rolls forward as

```
pols_if_at(t, BEF_DECR) − pols_if_at(t + 1, BEF_NB) = pols_death(t) + pols_lapse(t) + pols_maturity(t)
```

at every `t` of every frame, and the count carried into `t + 1` is exactly the
end-of-month count, `pols_if_at(t, AFT_DECR)`. The carried count is not `pols_if(t + 1)`,
which holds the next month's new business on a point issued then. The annuitised count is
struck once: the count in force at the 연금개시 on a point valued before it or at it, and
the column on a point valued after it; inside the 보증기간 every instalment is owed to it,
and after it to the survivors, `pols_if(t)`.

The frame is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `VA_KR_S`'s own frame from
issue on the policy clock, and the deferral `in_deferral(t)`, `0 ≤ duration_mth(t) <
t_ann()`. Outside the frame, before issue and from the frame's end on, every flow is zero,
and outside the deferral every fund, every charge on the account and every guarantee of
it. No cell reads a rate there, and no table is read at an attained age or a policy year
the contract does not have. The cells on the books, the strike, the withdrawals to date
and the gross premiums paid, answer at the frame's closing time, `t = proj_len()`, which
the roll-forward reads.

Each floor and cap `VA_KR_S` writes with its bound first, `max(0.0, v)` and `min(raw,
cap)`, which turns a NaN into the bound, is written here to keep a NaN of either operand,
`v if v != v else max(0.0, v)`, and otherwise `VA_KR_S`'s own (KRLIB-SEC-PLAN.md §4,
*Settled by Immediate's E step*): the 추가납입's cap, the 월공제액 (*wolgongjeaek*, monthly
deduction) at the account, the 중도인출's four limits and its floor, the de-risking's floor,
the surrender charge's statutory cap, the surrender value's floor, the death benefit's
floor at the strike, the GMDB's and the GMAB's claims, the crediting rate's floor and the
residuals of the 채권형 floor's and the surrender cap's checks. No input the frame accepts
gives any of them a NaN; the tests replace a formula to send one.

The check whose residual weighs the count scales its tolerance by it,
`max(policy_count(), 1)`: the count's roll-forward. A residual is rounding on that many
contracts. `check_net_cf`'s tolerance is `VA_KR_S`'s, relative to the month's flows, which
scale with the count, and the checks of an amount per contract keep `VA_KR_S`'s tolerances.
At one contract or fewer the tolerances are `VA_KR_S`'s.

## Departures from VA_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read of a schedule at a month passed as `t` is a read at the policy month or the policy
year, and each recursion opens at `t_entry()` from the opening state. Seventeen cells are
new with running in force, and six References, the contract's bounds; seven more cells
with the C step, `point_id`, the four decodes, `fund_count()` and `fund_id(pos)`, and
fifteen more References, `idx` in place of `point_id`, the thirteen codes and the bound
`fund_id_max` (*The compiled model*, below); none of `VA_KR_S`'s cells is gone. The twin
identity compares every cell the two share on the twins of `VA_KR_S`'s points, and a cell
of `VA_KR_S`'s that this model lacked would fail it.

| Cells | `VA_KR_S` | `VA_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age`, `yrs_completed` | `t // 12`, `(t + 1) // 12` | the same on `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `duration_mth_init`, `duration_mth`, `t_entry`, `is_active`, `in_deferral`, new | `12 (omega_age − age_at_entry)` from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises on a Reference outside its domain, outside the contract's bounds, past the frame, and on an opening state `VA_KR_S` never reaches | The frame starts at the valuation date |
| `pols_if_init`; `policy_count`, `pols_new_biz`, new | the column's count, at `t = 0` | the count in force, 0 unless in force; new business in its month of issue | Contracts in force open the count; new business joins it once |
| `pols_if`, `pols_if_at` | `BEF_DECR` the base at `t = 0` and a recursion through `pols_if(t − 1)` | `BEF_NB` one cell a month from `pols_if_init()` at `t_entry()`; `BEF_DECR` it plus the month's new business | Term's chassis |
| `pols_maturity` | at `t == proj_len() − 1` | at `duration_mth(t) == end_mth() − 1` | The frame's end is a policy month |
| `premium_mth_pp`, `addl_prem_pp`, `prem_pp`; `premium_mth_pp_pm`, `addl_prem_pp_pm`, `prem_pp_pm`, new | the windows and the 추가납입's room at `t` | at the policy month, keyed by it, 0 outside the frame | The premium schedule runs on the policy clock |
| `acq_charge_pp`, `maint_charge_in_pp`, `maint_charge_after_pp`, `other_charge_pp`, `gmab_charge_prem_pp`, `gmab_prem_base_pp`, `surr_chg_pp` | windows at `t` | at `duration_mth(t)` | Each window is a policy month |
| `fund_pp`, `fund_pp_at`, `av_pp`, `av_pp_at`; `fund_pp_init`, `av_pp_init`, new | from 0 at `t = 0`, every fund rebuilt by the allocation | from each fund's value carried at `t_entry()`, the month before read first | The funds are history (§6.9, *Decided* 9) |
| `prem_paid_pp`, `wd_cum_pp`; `prem_paid_pp_init`, `wd_cum_pp_init`, new | from 0 at `t = 0` | from the strike and the withdrawals carried at `t_entry()` | The strike and the withdrawals are history |
| `prem_paid_gross_pp` | a running sum from `t = 0` | at `t_entry()`, the premiums of the policy months before it summed in S's order | No column: a schedule (§6.9, *Decided* 3) |
| `wd_pp`, `derisk_amount_pp` | anniversaries at `t` | at `duration_mth(t)` | Each event is a policy month |
| `av_ann_pp`, `gmab_base_pp`, `gmab_claim_pp`, `annuity_fund_pp` | read at `t_ann()` | read at the 연금개시's month on the valuation clock, the opening state where it is `t_entry()`; NaN on a point valued after it | No month before the valuation date is read (R1a) |
| `annuity_ann_pp`, `pols_annuitised`; `annuity_ann_pp_init`, `pols_annuitised_init`, new | struck from today's tables at `t_ann()` | the column on a point valued after the 연금개시; struck at the valuation date's tables on any other | The annuity and the annuitised count are history (K14) |
| `av_transfer`, `gmab_claims`, `is_annuity_month`, `pols_annuity_oblig` | at `t == t_ann()` and after | at `duration_mth(t) == t_ann()` and after | The 연금개시 is a policy month |
| `expenses` | the acquisition expense on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)` | A contract in force bears none, one issued later bears it in its month of issue |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_av_roll_fwd_resid` | rebuilt from 0 at `t = 0` | rebuilt from the funds carried at `t_entry()`; 0 before it | No month before the books open is read |
| `check_pols_roll_fwd` | `roll_fwd_tol` absolute | the same times `max(policy_count(), 1)` | The residual is rounding on that many contracts |
| every floor and cap, `check_bond_floor_resid`, `check_surr_chg_cap_resid` | the bound first | the value first, a NaN of either operand kept | A NaN is not read as the bound |
| every `check_*` | — | reads `proj_len()` first | No check answers on a point the frame refuses |
| `result_cf`, `result_av`, `result_charges` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added | The contracts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

`VA_KR_S`'s own defects are left in it (§6.9, *S's own defects met*): its tables and its
model points unchecked, a blank rate lost through a bound-first floor, `int()` cutting a
column that is not whole, a fund set with no 채권형 fund de-risked into nothing, and the
bounds the contract does not write, which it projects. Here each is refused or does not
arise. `check_bond_floor` is `VA_KR_S`'s in both models: with no rebalancing, a set on its
floor drifts below it wherever the 주식형 (*jusikhyeong*, equity fund) out-earns the 채권형
by more than the fee gap, and the check fails there, as `VA_KR_S`'s does (§6.9, *Decided*
8).

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (KRLIB-SEC-PLAN.md KR2, M18).
Compiling changed how each cell reads its inputs and spells its codes, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-10 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points and on the full splice grid, 32,999,196
of them, was this one's, bit for bit, when the change was made, but the annuity and the
annuitised count carried on the 303 rows where each is blank,
`annuity_ann_pp_init()` and `pols_annuitised_init()`, which were NaN and are 0.0, and
which no formula reads there. `fund_ids()` is the same ids in a list, where the in-force
model returned a tuple.
Cell by cell, at every argument a full modelx sweep evaluates, the compiled model computes
what modelx computes, bit for bit, on the committed points, on the points of the splice
grid, which take the branches they do not, at the contract's longest covers, on a set of
seven funds, on points counting no policy, on keys written as floats, at an account and a
claims total past the largest float, where a compensated total parts from a plain one, on
tables whose values differ wherever a reader could take one for another, on rows opened by
hand at the edges of the state `Data` accepts and beside a set no point holds. The compile
tests hold it so on x86-64, and to 1e-12 relative elsewhere, where no run has shown it
yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py variable_annuity                 # in place, beside the model
python build_sec_cy.py variable_annuity --out /tmp/va   # elsewhere, with the CSVs
```

The tool exports the model to `VA_KR_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `VA_KR_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/variable_annuity")     # the directory holding the build
from VA_KR_SEC_nomx_cy import mx_model as model
model.Projection[11].result_cf()                    # point 12, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`acq_charge_years` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes three to four minutes with gcc, 217 s and 231 s here beside other agents'
work at a 1-minute load of 4 to 5, and needs modelx-cython, which needs a C compiler, so
the models do not require it: `pip install modelx-cython`, or `pip install -r
requirements-cython.txt` in the source repository, which pins the release the compile
tests run. `run_sec.py --cython` builds in place when it finds no build, or one older than
the model, the sample, the spec or the tool, and `--build DIR` runs a build made with
`--out DIR`. Nothing a build writes is committed. All of it derives from committed files,
and an extension module is built for one operating system, processor and Python
(`_mx_classes.cpython-313-x86_64-linux-gnu.so` here); in place, `.gitignore` covers all of
it. The tool is the library's own, so lifelib and a `lifelib.create()` copy build as the
source repository does.

### What compiling changed, and why

A compiled cell is fast when its body is C, and types alone do not make it so: a cell
whose body still looks a value up in a DataFrame or compares text runs Python under its C
declaration. So each input now reaches a cell as a number, as uslib's `Term_US_SEC` was
taught first (USLIB-SEC-PLAN.md R1 to R17), and uslib's `VA_US_SEC`, for its subaccounts,
and krlib's `Term_KR_SEC` and `Immediate_KR_SEC` after it:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[11]` is point 12, and `point_id()` returns the
  label, which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `annuity_age()` is `int(data.annuity_age()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The opening state is vectors too: the
  strike, the withdrawals to date, the annuity and the annuitised count, each 0.0 where
  blank, and each fund's value in an array by point and by the fund's position in the
  point's set.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the sex into the row of the mortality
  table, `sex_code`, M 0 and F 1; the fund set into its number, `fund_set_code`, the sets
  numbered in the order `fund_table.csv` first names each; the return path likewise,
  `scenario_code`, in the order `return_scenario.csv` first names each; and the crediting
  basis into its number, `basis_code`, the bases in their sorted order. The annuity and the
  annuitised count, blank but on a point valued after its 연금개시, are 0.0 where blank,
  each read only there, so that no formula tests for NaN. Each decodes as `VA_KR_S` reads
  the column, which a test holds on every value a column can hold, and what it cannot hold
  it refuses (below).
- **Tables indexed by integers.** The mortality table is two arrays, `mort_rate_array` and
  `ann_mort_rate_array`, by sex and attained age, held from the table's first age,
  `mort_age_first`, so that the index is the age less the first, 106 wide as shipped,
  ages 15 to 120: sized by the table's own ages, which `Data` holds to one row an age, it
  pads nothing below the first, so that a table moved whole to far ages is no wider
  (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*, which KRLIB-SEC-PLAN.md §4
  carries). The fund table is held by set and by each fund's position in its set,
  `set_fund_id`, `set_alloc`, `set_mgmt_fee` and `set_is_bond` beside each set's size,
  `set_size`, so that a cell finds fund `j` by a scan of its set's ids, as `VA_KR_S`'s
  lookup matches its rows; the return, lapse, 위험보험료 (*wiheom boheomnyo*, risk premium)
  and crediting tables are held line by line, each line's keys and values a vector beside
  their count, which each reader scans as `VA_KR_S`'s band lookups do; and the charge
  table's lines are each a number of its own, the five years of commission a vector by
  year. No array is sized by an id or a year the file writes (§4, *Decided at the review
  of M8*): a fund id is held to `fund_id_max` by `proj_len()` (below). The one cell that
  reads each table checks its key first, naming the point: `mort_rate_at_age` and
  `ann_mort_rate_at_age` either side of the mortality table, `risk_prem_rate` below its
  first band, `decl_rate` and `min_guar_rate` below the crediting table's first band,
  `fund_id` outside the set's positions, the readers of a fund a fund the set does not
  hold, and `gross_return` a fund the path sets no return for. Compiled cells hold no
  text, so the ladder's refusal says "its fund set" where the in-force model printed the
  set's name, and the crediting table's "its crediting_basis" where it printed the basis,
  which the point's row holds.
- **Codes.** A timing, an instant or a kind, which `VA_KR_S` spells as text, is an int
  Reference named as the text: the count's `BEF_NB = 0` to `AFT_DECR = 3` and the
  account's `BEF_PREM = 4` to `AFT_DERISK = 7`, one numbering, as `VA_US_SEC` numbers its
  two families, and `DEATH = 0`, `LAPSE = 1`, `ANNUITY = 2` and `MATURITY = 3`, in
  `result_cf()`'s order, and `ALL = 4`, the total, which `VA_KR_S` spells `claims(t)`. A
  call reads as before, less the quotes: `fund_pp_at(t, j, AFT_DEDUCT)`. A string argument
  would give the cell a dictionary for a cache, where a code indexes a C array, so codes
  are numbered from 0 without a gap; each 2-D cache of `t` shares one inner width, 8, the
  timings' and instants' and the fund ids', so the kinds 5 to 7 lie inside the width, and
  a code of one family is one the other's cells refuse (below).
- **The sums, written out.** `VA_KR_S` sums the funds of a set with `sum` over a
  generator, which a compiled cell would run as a Python object: the account at each
  instant, `av_pp_at`, and at the month's end, `av_pp`, the month's investment income and
  운용보수 (*unyong bosu*, fund management fee), the 채권형 (*chaegwonhyeong*, bond fund)
  weight and the 채권형 total the de-risking reads. Each adds the same terms in the same
  order, the set's, in a loop compensated as `sum` compensates floats from Python 3.12,
  Neumaier's improvement of Kahan's summation, and returns `VA_KR_S`'s number to the last
  bit, which a test holds by `float.hex` on a set of three funds and on a set of three
  채권형 funds, where a plain total parts from it. The shipped sets hold two funds each, one
  of them 채권형, over which a compensated sum is the plain one, so on Python 3.11, whose
  `sum` adds left to right, no cell of a twin moves, and the bit tests skip there, naming
  Python 3.11; on a set of three funds a sum parts from `VA_KR_S`'s in its last bits, by at
  most 4.2e-16 relative, in about a quarter of the deferral's months. The claims total is
  `VA_KR_S`'s chain of `+`, the four kinds in `result_cf()`'s order, no `sum`, and at most
  two kinds pay in a month, so no order of them can show.
- **The fund's chain, read first.** `fund_pp(t, j)` reads its own previous month first and
  then takes the month's steps from `fund_pp_at`, instant by instant, `VA_KR_S`'s formula,
  where the in-force model made the month's steps inside the chain's own cell. The numbers
  are the same, step for step; the compiled frame of each month is a small cell's, and the
  deferral's chain needs 168 KiB of stack, where the in-force form needed 376 (*What a
  compiled run needs*, below).
- **Counts of years and the limiting age, floats.** `omega_age` and the six counts of
  years, `acq_charge_years`, `gmab_charge_years`, `surr_chg_years`, `guar_period_years`,
  `derisk_lead_years` and `wd_cum_cap_years`, are parameters the projection computes with,
  where the contract's bounds, `issue_age_min`, `issue_age_max`, `annuity_age_min`,
  `annuity_age_max`, `omega_age_max` and `fund_id_max`, are read by `proj_len()`'s
  refusals alone. So each ships as a float, 120.0, 10.0, 7.0, 7.0, 10.0, 3.0 and 10.0, a C
  `double` compiled, and one that is not a whole number is held as set and refused in both
  engines, the message printing it as the float it is, where an int Reference would hold
  it truncated compiled and project on that number without a word (JPLIB-SEC-PLAN.md §4,
  *Settled by Term's C step*).
- **No Python call kept** but one. No formula outside the reporting cells calls a Python
  builtin outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and
  `range`, which Cython turns into C on C numbers, and every `int` but one is of a C
  integer, an element of an int64 vector or an int Reference. The one is `int(omega_age)`,
  a double, in `end_mth()`: compiled, a Python int converted back to a C integer, once a
  point, the cell being cached. The annuity factor counts the payout's years from it,
  `(end_mth() − t_ann()) // 12`, so that its loop counts in C.
- **The engine cells.** `fund_ids()`, the set's ids, a list, and `charge_rate(line)`, a
  charge line by its name, are `VA_KR_S`'s cells kept for its tests and the twin identity,
  called by no compiled formula, which reads `fund_id(pos)` and each charge's own `Data`
  number instead; the registry names them as engine cells.
- **A power past the largest float, checked.** Python's float power raises `OverflowError`
  past the largest float where C's `pow` gives an infinity, so the annuity factor's
  discount, `v^k`, which a declared rate and a floor a little above −1, accepted by the
  crediting table, push there, calls Python's own power where its value is infinite from a
  finite base, and raises the platform's message in both engines, as `VA_KR_S` raises it
  (uslib's *Record — M22* form). From a base that is not finite, the power carries the
  infinity or the NaN on in both engines, as Python's does. No other power of the model
  can pass the largest float at an accepted input: each is a monthly root of a base from 0
  up.
- **No zero divisor.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. No
  input the frame accepts brings a divisor of this model to 0: each division is guarded by
  its own formula, the account's share and the 채권형's at an account or a total of 0 or
  less, or divides by a premium `Data` holds above 0, a count of years `proj_len()` holds
  whole and the 채권형 funds a set holds where one is read.
- **Reporting cells stay Python.** `model_point()`, the label accessors `policy_id()`,
  `sex()`, `fund_set()`, `scenario_id()` and `crediting_basis()`, and the four reports
  return a table row, text and DataFrames, for a reader, for `run_sec.py` and for the
  comparison with `VA_KR_S`. No other cell calls them, so they cost the projection nothing.
  Each label returns its column as read, as `VA_KR_S`'s does, and is declared `object` in
  `spec_sec.py`. The eight checks compile to C, each a `bint`.

The `Data` docstring lists its 60 vectors, arrays, extents and charges, each with the
column or file it comes from. The sixteen readers stay Python, returning DataFrames and a
path, and no `Projection` cell but `model_point()` and the engine cell `charge_rate`
reads them. Every other cell of `Projection`, 152 of its 164, returns a C `bint`, `long
long` or `double`, and caches a single value, or a C array the spec sizes from the
contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,382 by `t`, of `double`, `long long` or `bint` | the 75 cells of `t` alone: every count, probability, rate, amount and cash flow; the policy clock, its year and the attained age; the checks' residuals; and the flags `is_active` and `in_deferral` |
| a C array of 1,382 by 8 | `pols_if_at(t, timing)`, `av_pp_at(t, timing)`, `claims(t, kind)`, `claim_pp(t, kind)`, `pols_decr(t, kind)`, `claims_from_av(t, kind)` and `fund_pp(t, j)` |
| a C array of 1,382 by 8 by 8 | `fund_pp_at(t, j, timing)` |
| a C array of 1,260 by policy month | `premium_mth_pp_pm(m)`, `addl_prem_pp_pm(m)` and `prem_pp_pm(m)` |
| a C array of 120 by attained age | `mort_rate_at_age(x)`, `ann_mort_rate_at_age(x)` and `risk_prem_rate(x)` |
| a C array of 106 by policy year | `comm_rate(y)` |
| a C array of 75 by payout year | `decl_rate(k)`, `min_guar_rate(k)`, `credit_rate(k)` and `ann_surv(k)` |
| a C array of 8 by fund id | `fund_alloc(j)`, `fund_mgmt_fee(j)`, `fund_is_bond(j)`, `gross_return(j)`, `fund_growth(j)` and `fund_pp_init(j)` |
| a C array of 7 by position | `fund_id(pos)` |
| one `bint`, `long long` or `double` | the 51 other cells without a parameter: the point's numbers, codes and opening state, the ends of its frame and its windows, the ladder's floor, the charges, the annuity's factor, its rate and the amounts struck at the 연금개시, and the eight checks |
| a dictionary, by a charge line | the engine cell `charge_rate(line)`, which no compiled cell calls |
| a Python object | the eleven reporting cells and `fund_ids()` |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary but the engine
cell's.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell
the run never calls compiles as a Python object. So `sample_sec.py` calls every `Data`
cell of no parameter first, and then runs the four reports and the eight checks on every
committed point, and the cells no report reaches: every `Projection` cell of no parameter,
`model_point()`, `point_id()`, the five label accessors and `fund_ids()` among them; in
every month and the month after the frame, the statement cells no report or check reads,
the charges by kind, the GMAB's claims, the premium's share in the 특별계정, the gross
premiums paid and the withdrawals to date, and the codes the reports leave unread; the
payout's crediting rate at every year of the annuity factor; and `charge_rate` at every
line of the charge table. It runs the committed points alone: the export reads the CSVs of
the directory the build is made in, which in place is the product directory. The
committed points leave branches untaken: a set of three funds, a 채권형 at nil at a
de-risking, a power past the largest float, the 월공제액 capped at an account run dry and
the 중도인출's cumulative cap. That still types every cell, because every branch of a cell
returns the one type its others return, an amount or a count a float in every branch,
`0.0` or `False` outside cover, and on points that take those branches the compiled model
computes modelx's numbers (above). The sample also raises the recursion limit, which
modelx raises and its export does not (*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and
in the month after it, `t = proj_len()`, which the roll-forward reads and the compile
tests' full sweep evaluates every monthly cell at; plus one because the index starts at
0, and no more, which a test holds to the spec's own derivation:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,382 | 1,381. The longest frame from issue runs from `issue_age_min`, 15, to the terminal age, `omega_age_max`, 120, 105 years; issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, its frame is 12 × 105 + 120 = 1,380 months, `t = 0 … 1,379`, and the month after, 1,380, whose roll-forward residual reads the count carried into 1,381 |
| `t`, `timing`; `t`, `kind`; `t`, `j` | 1,382 by 8 | `t` as above, by the eight timings and instants, and by the five kinds and the fund ids to 7: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2). So the kinds 5 to 7, inside the width, are codes `claims` refuses, in either engine |
| `t`, `j`, `timing` | 1,382 by 8 by 8 | `fund_pp_at`, each fund id to 7 at each instant |
| `m` | 1,260 | 1,259: the policy month the premiums read in the longest frame's last month |
| `x` | 120 | 119: the attained age in the longest frame's last year |
| `y` | 106 | 105: the policy year the commission reads there |
| `k` | 75 | 74: the payout's last year from `annuity_age_min`, 45, to the terminal age |
| `j` | 8 | 7: a fund id, to `fund_id_max` |
| `pos` | 7 | 6: a fund's position in a set holding each id once, to `fund_id_max` |

`proj_len()` refuses an issue age below `issue_age_min`, a 연금개시나이 (*yeongeum gaesi
nai*, annuitisation age) below `annuity_age_min`, an `omega_age` above `omega_age_max`
and a set holding a fund whose id is above `fund_id_max`, in modelx as compiled, and
`Data` a fund id below 1 and a point issued more than `future_horizon_mth` months ahead, so
no report on a point the model projects runs past these caches. Those References and the
horizon are the contract the sizes are derived from. Lower `issue_age_min` or
`annuity_age_min`, raise `omega_age_max` or `fund_id_max`, or lengthen the horizon, and a
report runs past the caches in the compiled model alone: an argument past its size raises
`IndexError`, naming nothing, where modelx projects. Each needs the sizes derived again,
as `spec_sec.py` derives them, and a rebuild; a longer horizon, `t` raised to 12 × 105 +
the horizon + 2.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `found` in a band reader, stays a Python object, though the cell is
typed `double`; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of every decrement
here, and `(1 + i)^(1/12)`, each fund's monthly growth, are complex powers, which gcc
computes with `cpow` rather than `pow`, and their last bits can differ from Python's; and
gcc fuses a multiply and an add where the target has the instruction, one rounding where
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

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 3,273,848
bytes, the type's basic size, which holds every cell's cache, the fund's 3-D cache of
1,382 months by eight ids by eight instants among them, and deleting it, `del
model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference cycles,
and only Python's cyclic collector frees it. That is why `run_sec.py --block` collects
after each release, in its frame pass and in its projections (*Run it*, above), and a test
runs the compiled runner on the committed points and finds no ItemSpace but the base alive
after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no
limit raised. What it needs is stack. The deepest calls the contract allows are in the
last month of the longest frame, from 15 to the terminal age, 1,260 months, now or 120
months on: the count's chain, called cold there, runs back to `t_entry()`, one cell a
month, and so do the claims' total and `net_cf` over it and the roll-forward residuals at
the frame's closing time; the strike's, the withdrawals' and the gross premiums' chains
run the frame's length too; and the funds' over the deferral, 780 months. Compiled with
gcc, the claims' total in the last month and the cash flow residual at the closing time
each ran on a thread of 296 KiB and not of 294; the count's head, `net_cf` and the count's
residual ran on 294 and not on 292; the strike on 238, the withdrawals to date on 220 and
the gross premiums on 214; the fund and the account in the deferral's last month on 168
and `net_cf` at the 연금개시 on 192. A test runs every chain head at the longest cover in
a thread of 1 MiB, the stack Windows gives a program's main thread unless the program is
linked for more, and again on the main thread, which is where `run_sec.py --cython` runs.
MSVC's frames may be larger than gcc's, and the `cython_kr` CI job, which runs the test on
Windows too, is the check on them. The export recurses in Python instead: the deepest cold
call there, the withdrawals to date or the strike at the frame's closing time, needs a
recursion limit of 2,567, and the reports and checks, which run in ascending `t`, need
128, so `sample_sec.py` sets 11,000.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table, each assumption table a reader cannot read, each point the
frame refuses, each Reference refused, a key read beyond a table, and what the vectors
cannot hold, in a cell typed `long long` or `double` as in a Python one, each naming its
point's label on an extract whose labels are no row's position plus one.

A message prints each Reference as the compiled model holds it: a rate, an amount, a
tolerance, a count of years and the limiting age as a float, and a bound as an int. Each
bound, `issue_age_min`, `issue_age_max`, `annuity_age_min`, `annuity_age_max`,
`omega_age_max`, `fund_id_max` and `Data`'s `future_horizon_mth`, is an int, a C `long
long` compiled. modelx refuses one not finite by name on every point, and one not whole
too, the horizon in `Data`; the compiled model raises as NaN or an infinity is set, naming
nothing, before anything computes, and truncates a float as it is set: `issue_age_min`
15.5 runs compiled as 15, which modelx refuses by name, and the horizon 24.5 as 24 and
−0.5 as 0, which `Data` refuses as not a whole number of months. A test holds what the
compiled model does as each is set. No formula but the refusals reads a bound, so it
changes no number of a point both engines accept. So set each bound as a whole number.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; and, as
  since the in-force step, an age, a term, a year or a month that is not a whole number
  below `2**53` in size, and a code that names no sex, fund set, return path or crediting
  basis. A key written as a float, an age `60.0`, is read by its value, as `VA_KR_S`'s
  lookups match it, and an assumption table's key `2**53` or more in size is refused,
  naming the file, the column and its lines.
- A key beyond a table, by the one cell that reads it, where `VA_KR_S`'s lookup raised
  `KeyError` or `IndexError` and named no point: `point_id 8: mort_table.csv has no rate at
  attained age 35`, the table cut below 36, and the same past it; an age below the
  위험보험료 table's first band; a fund, a position or a return the point's set and path do
  not hold; and a payout year below the crediting table's first band, each naming the
  point. And `proj_len()` refuses a set holding a fund past `fund_id_max`, 7, the last id
  the compiled caches of a fund hold: raise the bound, and rebuild, to project it.
- A power past the largest float, by the annuity factor, in Python's words (above). Only an
  input far outside the product reaches one: a declared rate and a floor within 1e-7 of
  −1 a year over a payout of 44 years or more; a test reaches it.
- A timing, an instant or a kind no cell takes, by the cell, as `VA_KR_S`'s are: `invalid
  timing`, and `unknown kind 5`.

An argument outside a cache raises `IndexError` in the compiled model alone: `net_cf(1382)`
or `net_cf(-1)`, which modelx answers with 0, the month being outside the frame;
`pols_if_at(t, 8)`, `av_pp_at(t, 8)`, `fund_pp_at(t, j, 8)` and `claims(t, 8)`, which
modelx refuses as a code the cell does not take; `fund_pp(t, 8)`, `fund_alloc(8)` and the
other readers of a fund at an id past the `j` cache, which modelx refuses as a fund the
set does not hold, or answers with 0 where the point opens at nil; `fund_id(7)` and
`fund_id(-1)`, which it refuses as a position the set does not hold;
`premium_mth_pp_pm(1260)` and `comm_rate(106)`, which it answers with 0; `decl_rate(75)`,
`credit_rate(75)` and `mort_rate_at_age(120)`, `ann_mort_rate_at_age(120)` and
`risk_prem_rate(120)`, which it computes; and `decl_rate(-1)`, which it refuses below the
first band. So do the cells inside their caches that read past another's: the count's
roll-forward residual in the `t` cache's last month, 1,381, which reads the count at 1,382
and which modelx answers with 0; and the survival over the payout's first 61 and 62 years
on a 연금개시 at 60, `ann_surv(61)` and `ann_surv(62)`, inside the `k` cache, which read
the 연금사망률 at 120 and 121, past the `x` cache, which holds ages to 119: modelx returns
0 for the first, the table holding 120 at a rate of 1, and refuses the second by the
first age past the table. And on a point whose set holds a fund past `fund_id_max`, which
`proj_len()` refuses in both engines, each cell of that point that reads the fund, called
on its own past the frame's check, raises `IndexError` compiled where modelx computes a
number: the fund's allocation, `fund_alloc(8)`, 0.5 on the anchor's set, and its growth,
and each sum over the set, the account at each instant and at the month's end, the
opening account, the month's income and its deduction. An `idx` past the last row is
refused in both, with an `IndexError` at the first read of a vector, and `Projection[-1]`
reads every vector at its last element in both, so it is the table's last point, under
that point's own `point_id()`; the compiled refusal test holds both against modelx.

### Speed

`python tools/bench_sec_cy.py krlib/variable_annuity` builds the model into a temporary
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
| compiled | 6,021 | 0.866 ms (0.865–0.972) | 1.84 ms (1.73–1.98) | 88 MB |
| export | 621 | 10.1 ms (9.92–11.9) | 11.2 ms (11.2–11.8) | 88 MB |
| modelx | 135 | 395 ms (362–457) | 435 ms (415–467) | 157–158 MB |

On `net_cf` the compiled model runs 11.6 times its export (11.5 to 12.2 over the three), and
on `result_cf`, where building the DataFrame takes about half of its time, 6.1 times (6.0 to
6.5); it runs 457 times modelx on `net_cf` (418 to 470) and 236 on `result_cf` (236 to 240).
uslib's `VA_US_SEC`, timed the same way on its own points, ran 13.0 and 8.4 times its
export, and `Term_KR_SEC` 13.5 and 6.3. The release keeps a block flat: the compiled model's
peak grew by less than 0.1 MB over its 6,021 points in every run, where modelx's grew by
67.7 to 68.1 MB over its 135. Reading the eight files and building every `Data` vector and
array for those points took 0.81 to 0.86 s, and asking every point for its frame, the
runner's first pass, 0.85 to 0.90 s. Every engine, loop and run summed `net_cf` over a copy
of the table to the same -159,016,458.2, to 1e-9 relative.

Measured on 2026-12-25 on a shared machine, no other heavy run beside it: 4 CPUs (an Intel
Xeon at 2.10 GHz), each engine's run starting at a 1-minute load between 1.00 and 1.08, no
run of the tool set aside; Linux, Python 3.13.18 and gcc 13.3.0, with modelx 0.33.0,
modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, on one build of the model,
`--build`.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`VA_KR_S`'s ten points, every cell `VA_KR_S` caches agrees with this model's at the same
arguments, to 1e-9 relative with no absolute floor, the residuals among them, so every
golden of `tests/test_variable_annuity_kr.py` holds here with no number copied. It also
holds the family's other rules: every frame opens at `t = 0`, `pols_if` is `BEF_DECR`,
which is `BEF_NB` plus the month's new business, new business enters once, and nothing
happens before issue.

`tests/test_variable_annuity_kr_sec.py` holds the rest:

- **The splice**: each S point and eight variants, restated in force at months that
  straddle the product's events — the first month and the first anniversary, the GMAB
  premium charge's and the surrender charge's ends, 납입완료, the three de-riskings, the
  deferral's last month, the 연금개시 and the month after, the instalments and the
  보증기간's end, the 중도인출's anniversaries and the frame's last month — continues its S
  projection from there, in every cell and in each of its four reports: the statement cells
  no report or check reads, the charges by kind, the GMAB's claims, the premium's share in
  the 특별계정, the count at each timing, the account at each instant and released at each
  kind, among them; and each residual within a tenth of its check's tolerance, the money
  residuals', whose checks scale with the month's flows, the account or the death benefit,
  month by month (KRLIB-SEC-PLAN.md §4). The variants put
  both modules on the anchor; a 15% path binding the 중도인출's 50%, cumulative and
  residual limits; a −60% path exhausting the account; the 추가납입 at its 200% cap; a set
  of three funds; the longest cover the contract issues, from 15 to 80 over 20 years; and
  two paths on which the funds earn apart, the floor holding on one and failing on the
  other. The two charge lines `VA_KR_S` ships at 0 are switched on throughout.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover, and no cell a chain recurses
  through formats a refusal.
- **The count algebra**: the count's roll-forward and the annuitised count owed through the
  보증기간, `result_pols` against S's, the counts scaled by 2.5 scaling every flow and moving
  no per-contract value, and the checks closing on a million contracts, where the count's
  residual passes its unscaled tolerance.
- **Validation**: each malformed table or assumption table refused by name, each column
  `VA_KR_S` reads with `int()` at a half, the 납입기간 off the menu, a deferral below the
  minimum, a state no contract holds and every int column's `2**53` bound among them, each
  table relabelled off its positions so that each refusal names the rows at fault by their
  labels, and `Data`'s rules held in their order; each range read at its edge and refused
  one float past it, or the first float past it pandas' default parser reads back, in the
  table, in the assumption tables, a set's allocations' sum and the premium's charges'
  among them, and in the References' domains; each bound of the contract refusing the
  value just past it, each Reference a refusal prints written as an int and as a float,
  the message whole, and a twin once the bound moves past it; each 납입기간 the contract
  writes projected; an opening state `VA_KR_S` never reaches refused, a strike above the
  premiums paid or below them with nothing withdrawn, and withdrawals to date where none
  can have fallen, each one float or one month past its edge; `proj_len()`'s order held by
  rows each breaking two of its stretches; each Reference refused alike on every point
  where a value would be read as another, a check vacuous or a refusal unformable, and
  read at the edge of its domain; and every state `VA_KR_S` reaches accepted in force.
- **Regeneration**: the committed table is what the generator makes of `VA_KR_S` today,
  and points S counts 2 contracts on give counts twice S's at 1 and the state per contract
  the same.
- **History**: the annuity and the annuitised count read and not recomputed, a declared
  rate or a mortality table revised at the valuation date reaching back over no month
  already run; each fund read at the valuation instant, a return path revised there
  growing it from then on; each opening column read by value by every cell that reads it;
  and the gross premiums paid summed from issue as S sums them, bit for bit.
- The contract's events on the policy clock; a NaN that reaches a floor or a cap staying
  NaN; each check failing a residual that is not a number, at either end of the frame and,
  through a cell the residual reads, at either end of the deferral its own guard bounds;
  the values outside the frame; the block; an in-force extract without the generator's
  columns; the runner, the 중도인출 point's carried state among its lines; the docstrings; and
  what the default run's core of the splice grid reaches.
- **The C step's representation**, in modelx, in seconds: the sums over a set's funds, the
  account at each instant and at the month's end, the month's income and fees, the 채권형
  weight and the de-risking, are `VA_KR_S`'s by their bits on a set of three funds and on
  a set of three 채권형 funds, where a plain total parts from them, each bit test skipped on
  Python 3.11, whose `sum` adds left to right; on rows opened by hand, each sum is its own
  terms added as `sum` adds them, on any Python, where their reverse order or a plain sum
  parts from it; the account, the month's income and its 운용보수 summed to an infinity are
  S's infinities, and so is an opening account past the largest float, in the deferral and
  in the 연금개시 month, the annuity struck from it among them, each loop's finite guard
  holding; each fund of a set written out of its ids' order opens at its own column, and a
  de-risking into 채권형 at nil splits its amount over them by their count, as `VA_KR_S`
  splits it, on a set of one 채권형 and of two; the claims total is S's chain of `+`, bit for
  bit, at an infinite total too, no more than two kinds paying in a month; every value
  each text column can hold decodes as `VA_KR_S` reads it, the sex's row of each mortality
  array holding S's rates at every age and each set's funds S's in S's order; each reader
  refuses a key outside its table at both ends on an extract labelled otherwise than by
  position, and a set holding a fund past `fund_id_max` is refused; the mortality arrays
  are held from the table's first age, so that on a table moved whole by `2**40` they are
  the shipped arrays and the first point is refused by name; each fund, return, band and
  charge vector is the file's on tables whose values differ wherever a reader could take
  one for another, the crediting table's bases out of their sorted order and interleaved,
  with a third basis, and the twins, the anchor restated in force on a set written out of
  its ids' order and each row's crediting rates at every payout year and 부가보험료 rate, by
  their bits, `VA_KR_S`'s there; each `Data` vector is the int64 or float64, of the shape
  and from the column or file, the `Data` docstring's table states, each code the value
  the `Projection` docstring's *Codes* states, and each parameterless cell returns a
  Python number; the four quantities struck at the 연금개시 are NaN on every point valued
  after it, and numbers on every other; a set no point holds needs no column for its
  funds; each residual's floor is a tenth of its check's tolerance, at least ten times
  above the partings it was set against; `spec_sec.py`'s sizes, and each cell's parameters
  they size it by, and `sample_sec.py`'s recursion limit are what their comments derive;
  the runner rebuilds in place exactly when a source is newer than its build; a label the
  vectors cannot hold and a code no cell takes are refused; and the annuity factor's power
  past the largest float raises what `VA_KR_S` raises, and from a base that is not finite
  returns what it returns.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, at the contract's longest
  covers, every cache to its last index, on points counting no policy, on keys written as
  floats, at an account and a claims total past the largest float, where a compensated
  total parts from a plain one, on tables that move every vector, on rows opened at the
  edges of the state `Data` accepts and beside a set no point holds, bit for bit on
  x86-64; `Data`'s mortality arrays, on a table moved whole by `2**40`, are modelx's, the
  shipped arrays; the four quantities struck at the 연금개시 are NaN on every committed point
  valued after it; it refuses what modelx refuses, message for message, every refusal of
  the in-force suite among them, each naming its point's label on an extract labelled
  otherwise than by position, and raises `IndexError` past its caches and past the table's
  last row, and where a cell inside its cache reads past another's or a point refused for
  a fund past `fund_id_max` is asked a cell of that fund; an int Reference set to NaN
  raises `ValueError`, and one set to an infinity `OverflowError`, as it is set, naming
  nothing, and a bound set to a value that is not whole is truncated; the deepest cold
  call of every chain at the longest cover runs on a stack of 1 MiB and on the main
  thread; a Reference set late clears no cache; and `run_sec.py --cython` prints what
  modelx prints. A test with no compiler holds every C4 comparison's `also` to the codes
  each cell takes in modelx, row by row.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #krlib-std
<!-- END generated citation links -->
