# In-Force Implementation Notes

**Status:** Draft, 2026-12-22. `Child_KR_SEC` is [`Child_KR_S`](model.md) taught to project
from a valuation date. Besides policies issued at that date, it takes policies already in
force there, in any month from the 계약일 (*gyeyagil*, the contract date) to the terminal
계약해당일 (*gyeyak haedangil*, the contract anniversary the contract ends on), before the
child is born among them, and policies to be written in the ten years after it, as
lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and [`technical-notes.md`](technical-notes.md)
models; this page says what running in force changes, and how the model compiles. The
suffix adds lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`, and `C` for
the compiled form, as in `basiclife/BasicTerm_SC`: the same formulas compile under
modelx-cython, from `sample_sec.py` and `spec_sec.py` beside the model (KRLIB-SEC-PLAN.md
KR2, M8).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Child_KR_S` on another time axis, and it reads `Child_KR_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, the mortality table is a
> documented construction, and almost every incidence, the lapse and the expenses are
> **[std]** standardizations. Replace them with company data before drawing any conclusion
> from the numbers.

## Run it

```bash
python products/child/run_sec.py            # point 1: the anchor, issued at t = 0
python products/child/run_sec.py 11         # point 11: the anchor in force 3 months, in utero
python products/child/run_sec.py --block    # every model point, summed row by row
python products/child/run_sec.py 11 --cython # point 11 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about four and a half
minutes, and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer
than the build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints the twelve rows of `result_cf()` for `Child_KR_S`'s point 1, with the
policy counts behind them. Three lines to the same thing for point 11:

```python
import modelx as mx
model = mx.read_model("products/child/Child_KR_SEC")
model.Projection[10].result_cf()     # point 11, the table's eleventh row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `Child_KR_S`'s takes a `point_id`: `Projection[10]` is point 11, the anchor two
months before its birth, and its `point_id()` says so.
`result_cf()` has `Child_KR_S`'s columns, one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`Child_KR_S`'s columns, with `pols_new_biz`, the policies issued in the month, second; and
`result_val()` the account and the surrender values, each at its row's policy month.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "eorini boheom", the
foetal enrolment "taea gaip", the waiver "napip myeonje", the policyholder the "gyeyakja",
the ledgers "choecho 1hoehan", the cap the "pyojun haeyak gongjeaek", the age bases "boheom
nai" and "man nai", and amounts are in KRW.

The runner is Term's, and `--build DIR` runs a build made elsewhere (*The compiled
model*). The tool goes with the library, into lifelib and into a `lifelib.create()` copy,
so `--cython` builds there as here.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the terminal 계약해당일, the frame's last row.
- **`duration_mth(t)`, the policy clock**, counts the months since the 계약일 at time `t`:
  `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read from the
  model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 + 1`;
  `age(t) = issue_age() + duration_mth(t) // 12`, the attained 보험나이 (*boheom nai*,
  insurance age); the 만나이 (*man nai*, age last birthday) counted from `birth_month()`, the
  birth and the void before it; the 태아 module's two terms and its premium; the P코드
  (*P code*, perinatal) carve-out of the child's waiver; both waivers' end at 납입완료
  (*napip wallyo*, the end of the premium term); the 면책기간 (*myeonchaek gigan*, the cancer
  waiting period) and the 감액기간 (*gamaek gigan*, the reduced first year); the 누수 (*nusu*,
  water-leak) limb's gate in each 36-month cycle of the liability block; the lapse curve; the
  premium schedules and the 2026 저출산 discount's window; the premiums paid, the
  환급률's duration and run-off, the surrender charge's run-off; and renewal commission.
  `end_mth()` is `Child_KR_S`'s frame from issue on that clock, `12 (term_age − issue_age) +
  1` months, its last row the terminal 계약해당일.

Point 11 is the anchor cell in force 3 months, two months before its child is born. At
`t = 0` it is in policy year 1, at 보험나이 0 and 만나이 −1, unborn, and its frame has 1,198
rows, `t = 0 … 1,197`; `Child_KR_S` projects the same months as its rows 3 to 1,200. The child
is born at `t = 2`, where the module's birth limbs pay and cover attaches, and the void stops.
Point 28 is the anchor to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros, and
its frame has 1,214 rows, its child born at `t = 18`. Point 29, the female 110세만기 태아 point
issued at the horizon, 120 months on, has the longest frame the contract admits, 1,441 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| both lives' mortality and the incidences, at the 만나이 from the birth and the 계약자's from issue; the birth, the void and the module's terms; both waivers, the P코드 window and their end at 납입완료; the 면책기간 and the 감액기간; the 누수 gate; the lapse curve; the premiums, the module's premium and the 2026 discount's window; the premiums paid, the 환급률 and the surrender charge's run-off; renewal commission from policy month 12; the terminal 계약해당일 | the expense inflation, `inflation_factor(t) = (1 + inflation_rate)^(t / 12)` |

Expense inflation alone runs on the valuation clock (KRLIB-SEC-PLAN.md D7): its text is
`Child_KR_S`'s, now running from the valuation date, so the maintenance charge is in
valuation-date won for every point of a block alike. Acquisition and the initial commission
are charged per policy issued, in the issue month, and not inflated, as in `BasicTerm_SE`: a
point in force at the valuation date pays neither.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
labels = model.Data.model_point_table().index
frames = [model.Projection[label].result_cf() for label in labels]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Child_KR_S` computes: every cell the two models share agrees, bit for bit, at every
argument `Child_KR_S` evaluates in projecting them, but `pols_if_init()`, now the count
already in force at the valuation date, 0 for new business, `model_point()`, a row of
another table, and `result_pols()`, which gains `pols_new_biz`. `Child_KR_S`'s pricing
diagnostics are not here: the discount factor at the 보장부분 적용이율, `pv_factor`, the two
expected present values, `epv_outgo_pp` and `epv_prem_unit_pp`, the equivalence premium,
`equiv_premium_mth_pp`, and its check, an equivalence calculation at issue that no
projection cell reads (KRLIB-SEC-PLAN.md §6.7, *Decided* 1), as uslib's `ULSG_US_SEC` left
out its funding-premium solve. Kept on the valuation clock they would discount from the
valuation date, read a future row's premium term short, and fail on a point in force past
납입완료, its premium units 0; `Child_KR_S` and its tests keep them, with
`prem_int_rate`, the 적용이율 they alone read.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Child_KR_S`'s columns, its
count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and the
opening state, each column measured at the valuation instant, the start of month 0, before
any month-0 void, waiver, death, lapse or maturity:

| Column | What it holds at the valuation instant |
|---|---|
| `policy_count` | the policies in force still **paying** premium, `Child_KR_S`'s `pols_pay`; for a point not yet issued, the policies to be issued |
| `duration_mth` | the months since the 계약일, `0` for a policy issued at the valuation date, `−k` for one issued `k` months on, at most `Data.future_horizon_mth`, 120 |
| `pols_waived_init` | the policies whose premium a waiver has stopped, `Child_KR_S`'s `pols_waived`: a count, beside `policy_count` |
| `frac_open_cancer_init`, `frac_open_minor_cancer_init`, `frac_open_cerebral_init`, `frac_open_cardiac_init` | the four 최초 1회한 (*choecho 1hoehan*, once only) diagnosis ledgers: each the share of the policies in force whose line is still unclaimed, `Child_KR_S`'s `frac_open` |
| `surr_chg_cap_pp_init` | the 표준해약공제액 (*pyojun haeyak gongjeaek*, the statutory surrender-charge cap) fixed at the 계약일, per policy, `Child_KR_S`'s `surr_chg_cap_pp()`; blank on a point not yet in force |

**The two strands are the 계약자's whole state.** The premium stops on the earlier of two
events read from two rows of the mortality table: the child's trigger, and the
**계약자's** (*gyeyakja*, the policyholder's) death or 50% 이상 장해, a second life that runs
from the 계약일, before the insured exists. A policy still paying has a 계약자 alive and
under the threshold, or the module off; a waived one's premiums are deemed paid; and no
계약자 decrement runs on the waived strand or past 납입완료. So no column carries the
계약자's survival, and none records which life stopped a policy's premium: `Child_KR_S`
applies the same mortality, the same ledgers and no lapse to the waived strand whichever it
was. The waived strand is a count, not a share of the paying one, so a point every one of
whose policies is waived counts 0 in `policy_count` and is a point (KRLIB-SEC-PLAN.md §6.7,
*Decided* 6).

**The four ledgers are columns, not a companion,** the set of causes being the model's and
not the point's (*Decided* 5): each is 1 at issue and before the birth, and drains as its
diagnoses are paid. **The cap is carried on every point in force** (*Decided* 2): its
formula's second term is the notional 보험가입금액 of 감독규정 [별표 15] 제9호, the first
policy year's risk premium over the mortality of a man of 40, which reads that year's
ledgers, incidences and 태아 module, history before the valuation date; at the shipped
References the 13-month limb binds on every point, and a point priced where the formula
limb bound carries its own. On a point issued at or after the valuation date the model
computes the cap by `Child_KR_S`'s rule, over its own first year, in one cell. On a point
in force `risk_prem_ann_pp()` and `sa_notional_pp()`, which that rule alone reads, are
NaN, the year they sum lying before the valuation date.

**What is not carried.** The 계약자적립액 (*gyeyakja jeoklipaek*, the account) and every
value are `Child_KR_S`'s closed forms of the policy month on today's published 환급률
progression: `Child_KR_S` has no account recursion to restate through, and the three
공시이율 (*gongsi iyul*, declared crediting rate) References, `decl_rate`, `min_guar_rate`
and `avg_decl_rate`, are read by no cell. So an extract's 계약자적립액, credited at past
공시이율, has nowhere to go in these mechanics and is not read (*Decided* 4). The 2026
저출산 discount's window is `Child_KR_S`'s, the first `prem_discount_mths` policy months;
the discount admits contracts already in force from a qualifying event [R6], and a contract
that qualifies after issue needs a start month neither model has (*Decided* 3). And the
pre-birth months are the clock's: a point valued in utero needs nothing beyond its two
counts and its `birth_month`.

Each column is history. `Child_KR_S` rebuilds the waived strand from today's 계약자
mortality, `payer_disab_ratio` and the child's incidences, the ledgers from today's
incidence table and `broad_def_factor`, and the cap from today's first-year benefit cost;
here they are read as the row holds them, and a row read from `Child_KR_S` under References
of its own carries the history of that basis (UKLIB-SEC-PLAN.md K14). An event that falls
at the valuation date itself is month 0's, made at the valuation date's References and
tables, as on a point issued then.

`Data.model_point_table` refuses a table any formula could not read, as it is read, naming
the file, the column and every point at fault; a point the contract does not issue, issued
below 계약나이 0, off the 만기 ladder, 10 to 110세, or the 납입기간 menu, 10, 15, 20, 25 or 30 years
and no longer than the cover, a 태아 point not issued at 계약나이 0 or born at its 계약일, and a 면책기간
below 보험나이 15 or on a 태아 point (KRLIB-SEC-PLAN.md §6.7, *Decided* 8); and a state
`Child_KR_S` never brings a point to: the issue values on a point not yet in force, the cap
blank there and required on a point in force, a waived strand before any waiver of the point
can fire, and a ledger drained before the birth. `Projection.proj_len` refuses a point
outside the issue ages 0 to 30, past the 110세만기, born past six months, or, where the 계약자's
waiver is attached, with a 계약자 outside the ages 20 to 47; a point past its frame; a rate a
factor would carry past 1 at an age its cover reads, where `Child_KR_S`'s monthly rate would
be complex; and a Reference outside its domain, naming the point: `issue_age_min` below 0
among them, a domain chosen, below which a frame would outrun the contract's longest cover,
and `inflation_rate` below −1, where the expense inflation `(1 + r) ** (t / 12)` has no real
value and Python's power is complex in every month that is not a multiple of twelve, which
no check would catch. Each assumption table is checked before a value of it is read: a rate
past 1 or, on the incidence and the log-linear lapse, at or below 0, a key repeated or not
whole, and a table short of an age the clamp reads, naming the lines.

`Data` reads every column of `model_point_table_sec.csv` but the four that record where the
generator took each shipped row from: `row_kind`, `source_policy_id`, `source_mth` and
`source_refs`. The projection, its reports and its checks, reads `policy_id` nowhere, a
label, and these on some points alone: `payer_age` and `payer_sex` where the 계약자's waiver
is attached; `birth_month` and `premium_foetal_mth` on a 태아 point, and `sa_neonatal` there
when it is valued before its module's cover ends, `birth_month + 12`; `reduction_mths` on
a point that is not 태아; `cv_floor_ratio` on the 미지급형 and graded forms;
`prem_discount_rate` on a point valued inside its 2026 discount's window;
`surr_chg_cap_pp_init` on a point in force; and `waiting_mths`, `prem_discount_mths`,
`hosp_daily` and every `sa_*` column but `sa_disability` and `sa_neonatal` on every point
with a month of cover, not on a frame of one row at its terminal 계약해당일. An
administration extract without the generator's four reads and projects the same numbers;
`run_sec.py` reads `policy_id`, and the generator's columns where the table carries them, to
say where a point came from.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`Child_KR_S` and its table by `tests/kr_sec_support.py`, from the `Child_KR_SEC` entry in its
`SEC_SPECS`, and the tests regenerate it and compare, so an edit to a `Child_KR_S` row
reaches it or fails the suite. In the source repository,
`python tools/gen_sec_points.py Child_KR_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `Child_KR_S`'s worked example and its designs |
| 11 | derived | S point 1 at S month 3 | in utero: the void and both premium streams, the waived strand from the 계약자 alone |
| 12 | derived | S point 1 at S month 5 | the birth at `t = 0`: the module's birth limbs and its block's first month, cover attaching |
| 13 | derived | S point 1 at S month 17 | the P코드 carve-out lifting at `t = 0`, the module's premium ended |
| 14 | derived | S point 1 at S month 36 | the 누수 gate shut at `t = 0` to 2 |
| 15 | derived | S point 1 at S month 83 | the surrender charge's last month |
| 16 | derived | S point 1 at S month 240 | 납입완료 at `t = 0`: the premium, both waivers and renewal commission ending |
| 17 | derived | S point 1 at S month 900 | the ledgers draining |
| 18 | derived | S point 1 at S month 1020 | the 환급률 taper's first node |
| 19 | derived | S point 1 at S month 1200 | the terminal 계약해당일: a one-row frame maturing at nil |
| 20 | derived | S point 4 at S month 240 | the 미지급형's cliff at `t = 0` |
| 21 | derived | S point 5 at S month 264 | the graded ladder's first step, the 계약자's waiver on a point issued at 0 |
| 22 | derived | S point 6 at S month 14 | the female 110세만기 태아 point at its module's last premium month |
| 23 | derived | S point 7 at S month 2 | issued at 15: the 면책기간's last month, the 감액기간 open |
| 24 | derived | S point 8 at S month 300 | issued at 30 on the broad definitions and the flat lapse basis |
| 25 | derived | S point 9 at S month 359 | the 30세만기 point in its last month of cover |
| 26 | derived | S point 10 at S month 11 | the 2026 discount's last month, at a mortality factor of 1.1 |
| 27 | derived | S point 10 at S month 360 | the 30년납's end at `t = 0` |
| 28 | future | S point 1, 13 months on | to be issued at `t = 13` |
| 29 | future | S point 6, 120 months on | to be issued at the horizon, the longest frame |
| 30 | derived | S point 8 at S month 24, under `surr_chg_cap_months` 100 | the cap's formula limb carried, ₩1,156,135.75 against the shipped 13 months' ₩923,000 |

A derived row's `policy_count` is the paying strand `Child_KR_S` carries into that month,
its `pols_pay(d)`, and its state what S holds there, so the row continues the S projection
from there: point 16 opens with 0.734029 paying policies and 0.033465 waived, 0.767495 in
force, its cancer line 0.997441 open. Its `policy_id` is the S row's with the month
appended, `CH-KR-0001-M240`, and a future row's carries the months to issue,
`CH-KR-0001-F13`. Row `t` of a generated point is month `t + source_mth` of its S point.

Point 30 is read from `Child_KR_S` run under a Reference of its own, `surr_chg_cap_months`
100, where the cap's formula limb binds, and `source_refs` names it: at the shipped
References no point's account reads a cap the formula gave, so this row holds the history
the column carries, and the Phase 1 fingerprint, projected at the shipped References,
freezes the path it gives (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Settled by
Medical's E step*).

## Counts and timings

The two strands run one cell a month each from `t_entry()`, the first month on the books:
`pols_pay(t)`, the paying policies, and `pols_waived(t)`, the waived ones, in `Child_KR_S`'s
operations and order, so the same floats. `pols_if(t)` is their sum, the count that weights
row `t`. `pols_if_init()` is the count in force at the valuation date, both strands, for a
point already in force, and 0 for any other; `pols_new_biz(t)` is `policy_count` in the
issue month, the month with `duration_mth(t) = 0`, entering the paying strand, and 0 in
every other.

Within a month the order is **void, waiver, mortality, lapse**, as in `Child_KR_S`. Each
strand has its timings, `pols_pay_at` and `pols_waived_at`, and `pols_if_at` keeps
`Child_KR_S`'s three on the total, adding `basiclife/BasicTerm_SE`'s `BEF_NB`:

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business;
- `BEF_DECR`, `pols_if(t)`, the count that weights row `t`;
- `BEF_LAPSE`, after the void, the waiver and mortality: the paying strand lapses from it,
  the waived strand takes no lapse;
- `AFT_DECR`, `BEF_NB` at `t + 1`, the count carried into the next month, where
  `Child_KR_S`'s `pols_if(t + 1)` would hold month `t + 1`'s new business.

Nothing is counted before `t_entry()`. The months of cover are `in_cover(t)`, every row but
the last; at the last, the terminal 계약해당일, `pols_maturity` takes the lives left and the
residual 계약자적립액 is paid, so the count carried into `t = proj_len()` is 0.0. A point
valued at its terminal 계약해당일 is a frame of that row alone.

Each check's tolerance that a count enters is scaled by `max(pols_on_books(), 1)`, both
strands at the valuation instant, where `Child_KR_S`'s are absolute: the roll-forward's,
the exit total's and the cash flow statement's, whose residuals round on that many lives and
close on ten billion policies. The two that `Child_KR_S` writes as identities, the strands'
split and the pre-birth gate, and the 태아 module's term, are exactly 0 at any count and keep
`Child_KR_S`'s tolerances.

## Departures from Child_KR_S

Each rewritten formula, and why. A formula not named here is `Child_KR_S`'s own.

| Cells | Why |
|---|---|
| `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`, `end_mth`, `is_active`, `in_cover`, `pols_new_biz`, `pols_on_books` | the two clocks, the frame and the count, new; `duration_mth` a closed form, not `BasicTerm_SE`'s recursion |
| `pols_waived_init`, the four `frac_open_*_init`, `surr_chg_cap_pp_init` | the opening state's accessors, new |
| `pols_pay`, `pols_waived`, `pols_waiver_entry`, `pols_if`, `pols_if_init`, `pols_if_at`, `pols_pay_at`, `pols_waived_at`, `pols_void`, `pols_death`, `pols_lapse`, `pols_maturity` | the strands based at `t_entry()` on the opening state and the new business, each strand's timings and `BEF_NB`, the decrements inside cover, the maturity at the terminal 계약해당일 on the policy clock |
| `frac_open` | based at `t_entry()` on the ledgers carried, 1 before it; an unknown cause refused in every month |
| `surr_chg_cap_pp`, `risk_prem_ann_pp`, `sa_notional_pp` | the cap carried on a point in force, `Child_KR_S`'s rule over the first year of a point not yet in force; the two inputs of that rule NaN in force |
| `age`, `age_man`, `born`, `policy_year`, `duration_years`, `runoff`, `mort_rate_payer`, `lapse_rate`, `void_rate_mth`, `waiver_rate_child`, `waiver_rate_payer`, `cover_open`, `reduction_factor`, `benefit_pp`, `cum_prem_pp`, `cv_grade_ratio`, `cv_pp`, `surr_chg_pp`, `premium_mth_pp`, `prem_discount_factor`, `prem_foetal_paid_pp`, `commissions`, `check_neonatal_term_resid`, `check_cv_floor_resid`, `check_refund_grid_resid` | the policy clock: every policy month `Child_KR_S` read as `t` read as `duration_mth(t)` |
| `inc_rate_by_age`, `waiver_rate_child_by_age` | new: `Child_KR_S`'s incidence and child's waiver rate keyed by the 만나이, the same floats, read by the monthly cells and by `proj_len`'s bounds |
| `mort_rate`, `inc_rate`, `lapse_rate`, `void_rate_mth`, the waivers, `refund_ratio`, `cv_std_pp`, `av_pp`, `cum_prem_pp`, `premium_mth_pp`, `prem_foetal_paid_pp` | 0 outside the frame, before a table is read, where `Child_KR_S` read before the 계약일 without a word |
| `mort_series`, `basis_param`, `lapse_param`, `lapse_basis`, `inc_pivots`, `neonatal_cost_pp`, `refund_build`, `refund_taper` | each table read through the `Data` cell that checks it |
| `cv_pp`, `surr_chg_pp`, `expenses`, `check_once_only_resid`, `check_cv_floor_resid`, `check_av_bounds_resid`, `check_surr_chg_cap_resid`, `check_acq_cost_cap_resid` | each floor `max(0.0, x)` keeping `Child_KR_S`'s operands where `x` is a number and the NaN where it is not, so that a NaN reaches the checks |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_new_biz(t)` alone |
| `claims`, `benefit_pp` | an unknown kind refused in every month, before any guard; 0 outside the frame, the maturity at its last row |
| `premiums`, `claim_expenses` | inside cover alone |
| `check_pols_roll_fwd_resid`, `check_exit_total_resid`, `check_cover_at_birth` | the count carried into `t + 1` before its new business; the exits against both strands' opening counts and the new business; the pre-birth gate over the frame's pre-birth months |
| `check_pols_roll_fwd`, `check_exit_total`, `check_net_cf` | the tolerances scaled with both strands |
| every check | reads `proj_len()` first, so that no check answers on a point the frame refuses |
| `proj_len` | the frame from the valuation date, and every refusal named above |
| `result_pols`, `result_val` | `pols_new_biz` beside the count; the ages and rates read inside the frame alone |
| `pv_factor`, `epv_outgo_pp`, `epv_prem_unit_pp`, `equiv_premium_mth_pp`, `check_equiv_premium_resid`, `check_equiv_premium`, and the Reference `prem_int_rate` | not in this model: the pricing diagnostics, at issue, read by no projection cell (KRLIB-SEC-PLAN.md §6.7, *Decided* 1) |
| `Data.model_point_table` and the new `Data` cells | the in-force interface, the codes, the menus and the ranges; each assumption table checked before a value of it is read |

Kept, and recorded (KRLIB-SEC-PLAN.md §6.7, *Decided* 7; §9 item 8): the void refunds the
*scheduled* premium, so under the 2026 discount it returns more than was collected, ₩267.28
against ₩253.91 on point 10, and on a 태아 point with the 계약자's waiver the waived
strand's voids are refunded premiums never paid. And, as `Child_KR_S`'s choices rather than
defects: `mort_be_factor` is not applied to the 계약자, the 계약자 ages at the child's
anniversaries, and the ledgers take no account of a child waived for cancer having paid its
cancer line. Two of `Child_KR_S`'s checks cannot fail on finite inputs, as they cannot there:
the strands' split, `pols_if` being the sum it checks, and the 환급률 grid's, which
compares the interpolation with itself; `Child_KR_S`'s tests hold the published grid.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (KRLIB-SEC-PLAN.md KR2, M8).
Compiling changed how each cell reads its inputs and spells its codes, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-10 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points and on the full splice grid was this one's,
bit for bit, when the change was made, every raise the same raise, but the opening cap of a
point not yet in force, blank in the table and read by no formula there, now 0.0 (`Data`,
below). Cell by cell, at every argument a full modelx sweep evaluates, the compiled model
computes what modelx computes, bit for bit, on the committed points, on the core of the
splice grid, which takes the branches they do not, at the contract's longest covers, at the
interface's edges and on points counting no paying policy, on keys written as floats, where
the claims pass the largest float and where the claims total's and the benefit cost's order
shows. The compile tests hold it so on x86-64, and to 1e-12 relative elsewhere, where no run
has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py child                     # in place, beside the model
python build_sec_cy.py child --out /tmp/child    # elsewhere, with the CSVs
```

The tool exports the model to `Child_KR_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `Child_KR_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/child")              # the directory holding the build
from Child_KR_SEC_nomx_cy import mx_model as model
model.Projection[10].result_cf()                  # point 11, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about four and a half minutes with gcc, 262.5 s here at a 1-minute load of 2,
and needs modelx-cython, which needs a C compiler, so the models do not require it: `pip
install modelx-cython`, or `pip install -r requirements-cython.txt` in the source
repository, which pins the release the compile tests run. `run_sec.py --cython` builds in
place when it finds no build, or one older than the model, the sample, the spec or the
tool, and `--build DIR` runs a build made with `--out DIR`. Nothing a build writes is
committed. All of it derives from committed files, and an extension module is built for one
operating system, processor and Python (`_mx_classes.cpython-313-x86_64-linux-gnu.so`
here); in place, `.gitignore` covers all of it.

### What compiling changed, and why

A compiled cell is fast when its body is C, and types alone do not make it so: a cell
whose body still looks a value up in a DataFrame or compares text runs Python under its C
declaration. So each input now reaches a cell as a number, as uslib's `Term_US_SEC` was
taught first (USLIB-SEC-PLAN.md R1 to R17), and krlib's `Term_KR_SEC` after it:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[10]` is point 11, and `point_id()` returns the
  label, which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `birth_month()` is `int(data.birth_month()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The five columns of opening state are
  vectors too, the cap blank on a point not yet in force read as 0.0, which no formula of
  such a point reads (USLIB-SEC-PLAN.md R8), and the eleven sums assured are one array,
  by point and cover.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: each life's sex into the row of the
  mortality table it selects, `sex_code` and `payer_sex_code`, M 0 and F 1, the insured's
  into the incidence array's row too; the surrender-value form into `cv_form_code`, `STD`
  0, `SUSP` 1 and `GRADED` 2; and the lapse basis into `lapse_basis_code`, `LOGLINEAR` 0,
  `DISCLOSED` 1 and `FLAT` 2. Each decodes as `Child_KR_S` reads the column, which a test
  holds on every value a column can hold.
- **Tables indexed by integers, and two formed once.** The mortality table is
  `mort_table_array`, by sex and age, held from the table's first age, `mort_age_first`,
  so that the index is the age less the first, 121 wide as shipped, 0 to 120: sized by the
  table's own ages, it pads nothing below the first, so that a table moved whole to far
  ages is no wider (KRLIB-SEC-PLAN.md §4, *Decided at M2*). The incidence is
  `inc_rate_array`, by cause, sex and 만나이, its value at each whole 만나이 from 0 to 100
  formed once in `Data`, as `Child_KR_S` interpolates its pivots, log-linearly between
  them, the same expressions in the same order; the lapse table is `lapse_table_array`, by
  basis and rate, and the log-linear basis's curve `lapse_curve`, by point and policy month
  over each point's 납입기간, formed once with `Child_KR_S`'s expression; the basis's
  thirteen scalars are each a `Data` cell of its name; the 태아 module's limbs are vectors
  in the file's order; and each curve of the 환급률 progression is its sorted keys and
  their values, beside their count. Where an array is padded, past a point's 납입기간 in
  the curve or in the row of a basis the lapse table lacks, it holds NaN, and nothing
  reads it. The mortality reader checks its age against the table's extent first, and
  refuses one the table lacks by name; every other array is read at an index its cell
  holds inside it.
- **Codes.** A timing, a kind, a cause of the incidence table, a cover and a term of the
  태아 module, which `Child_KR_S` spells as text, is an int Reference named as the text: the
  timings `BEF_NB = 0` to `AFT_DECR = 3`, in the order of their instants within the month;
  the kinds `DISABILITY = 0` to `VOID = 10`, in `result_cf()`'s order and `Child_KR_S`'s
  total's; the causes `INC_DISABILITY = 0` to `INC_HOSP_DIS = 10` and the covers
  `SA_DISABILITY = 0` to `SA_NEONATAL = 10`, each in its table's order, named for their
  family since a cause, a cover and a kind share their text, `disability` among them; and
  the module's `BIRTH = 0` and `BLOCK = 1`. A call reads as before, less the quotes:
  `pols_if_at(t, BEF_DECR)`, `inc_rate_mth(t, INC_CANCER)`. A string argument would give
  the cell a dictionary for a cache, where a code indexes a C array, so codes are numbered
  from 0 without a gap, and a code a cell does not take is refused by the cell. The sex
  a cell takes is the table's row, 0 or 1, and `ref_sex`, the 기준연령's, holds one as a
  float, 0.0 (below).
- **The claims total, a code of its own.** `Child_KR_S` totals the eleven kinds as
  `claims(t)`, its `kind` defaulted to `None`, with Python's `sum`. A default compiles as
  a keyword parameter the typing guard refuses, and `None` is no C integer, so the total
  is `claims(t, ALL)`, `ALL = 11`, and `net_cf` reads it. `sum` compensates since Python
  3.12, so the total is `sum`'s loop written out, Neumaier's improvement of Kahan's
  summation, the rounding error of each addition carried and added back once at the end
  unless it is not a finite number, over the kinds in `Child_KR_S`'s order; and so are the
  four other sums `Child_KR_S` takes with `sum`, the benefit cost over the seven benefits,
  the risk premium over the first policy year, and the residuals of the exit identity and
  of the 태아가입 gate. A test holds each to `Child_KR_S`'s by its bits on the anchor's
  twin. No month of the committed points or of the splice grid shows any total's order,
  so the tests make the rows where an order shows, each sum's terms set about a rounding
  tie, and hold the claims total's, the benefit cost's and the risk premium's order on
  them, the last on a row of M8's review's making, a point whose first eleven months each
  pay one small 입원일당 and whose twelfth pays a cancer diagnosis beside it. No row the
  review could make shows the exit identity's order, whose terms, each month's exits, are
  counts of one magnitude, and the gate's terms are each 0 before the birth. A sum
  reaches an infinite total wherever an amount or a count it adds can be the largest
  float: past it the carried error is NaN, which the loop, as `sum` does, never adds back,
  and a test holds the claims total, the risk premium, the benefit cost and the exit
  identity's residual each at its infinity, on rows of the review's making. On Python
  3.11, whose `sum` adds left to right, `Child_KR_S`'s sums part from these in their last
  bits, and the bit tests skip there, naming Python 3.11; the twin identity floors two
  residuals there (*Tests*).
- **Engine cells, for a reader.** `Child_KR_S`'s cells of a text or a float parameter,
  `basis_param(name)`, `mort_series(name)`, `lapse_param(name)`, `inc_pivots(name)`,
  `inc_rate_at(x, name)`, `refund_build(d)` and `refund_taper(r)`, are kept, each its own
  formula, for a reader who asks by name and for the twin identity, and no compiled cell
  calls one: each projection cell reads the value keyed by an int instead, `Data`'s scalar
  or array, or `refund_build_at(u)` and `refund_taper_at(u)`, the progression keyed by the
  policy month, the same expressions on the same floats (USLIB-SEC-PLAN.md R14).
  Compiled, each keeps a Python dictionary for its cache.
- **The surrender charge's parameters, floats.** The 해약공제계수's cap `surr_chg_max_coef`,
  the 해약공제기간's `surr_chg_max_years`, the 기준연령 `ref_age` and its sex `ref_sex`, and
  the liability block's cycle `liability_cycle_mths` are parameters the projection
  computes with, where the contract's bounds, `issue_age_min` and the rest, are read by
  `proj_len()`'s refusals alone. So they ship as 20.0, 7.0, 40.0, 0.0 and 36.0, C
  `double`s compiled, and a value that is not whole is held as set and refused in both
  engines, where an int Reference would hold it truncated compiled and project on it
  without a word: `ref_sex` at 0.5 would run every point on the male 기준연령 (M8's
  review, finding 3). The years are compared with counts and never converted: the cells
  count up to them. The sex is read as an int, below.
- **No Python call kept but one.** No formula outside the reporting cells and the engine
  cells calls a Python builtin outside its refusals but `int`, `float`, `bool`, `abs`,
  `min`, `max` and `range`, which Cython turns into C on C numbers, and every `int` but one
  is of a C integer, an element of an int64 vector. The one is `int(ref_sex)`, a double,
  in `ref_mort_rate()`: compiled, a Python int converted back to a C `long long`, once a
  point, the cell being cached. `ref_sex` is a float, a parameter the projection computes
  with (above), and Cython will not pass a `double` where a cell of a sex takes its
  `long long`, so the 기준연령's mortality reads its whole number there, the same number,
  `proj_len()` refusing any but 0 and 1 first.
- **Zero divisors, checked.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. One
  divisor an accepted input brings to 0 remains: the mortality at the 기준연령, the notional
  보험가입금액's divisor, which `proj_len()` refuses at 0 on a point not yet in force and a
  point in force never reads, though `sa_notional_pp()` divides by it there; it is checked
  first, and raises Python's words in both engines. Every other divisor is a count of
  months, 12 or the frame's own, a span between two keys `Data` holds apart, a premium
  `Data` holds above 0, or the liability block's cycle, which the frame holds at 1 or
  more; the surrender charge's run-off divides by its period only where that is above 0.
- **Reporting cells stay Python.** `model_point()`, the label accessors `policy_id()`,
  `sex()`, `payer_sex()`, `cv_form()` and `lapse_basis()`, and the three reports return a
  table row, text and DataFrames, for a reader, for `run_sec.py` and for the comparison
  with `Child_KR_S`. No other cell calls them, so they cost the projection nothing. Each
  label but `policy_id()` validates its column, as `Child_KR_S`'s do, so each returns text
  or raises, and compiles to `str`; `policy_id()` is declared `object`. The twelve checks
  compile to C, each a `bint`.

The `Data` docstring lists its 63 vectors, arrays, scalars and extents, each with the
column or file it comes from. The fourteen readers stay Python, returning DataFrames and a
path, and no `Projection` cell but `model_point()`, the labels and the engine cells reads
them. Every other cell of `Projection`, 139 of its 155, returns a C `bint`, `long long` or
`double`, and caches a single value, or a C array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,443 by `t`, of `double`, `long long` or `bint` | the 58 cells of `t` alone: every count, rate, benefit cost, premium, value and cash flow; the policy clock, its year and the two ages; the flags of the frame, the cover and the birth; and the checks' residuals of a month |
| a C array of 1,443 by 12 | `pols_if_at`, `pols_pay_at` and `pols_waived_at(t, timing)`, `claims` and `benefit_pp(t, kind)`, `inc_rate`, `inc_rate_mth` and `frac_open(t, cause)`, and `cover_open(t, cover)` |
| a C array of 1,321 by policy month | `refund_build_at(u)` and `refund_taper_at(u)` |
| a C array of 121 by 2, by age and sex | `mort_rate_at_age(x, s)` |
| a C array of 111 by 11, by 만나이 and cause | `inc_rate_by_age(x, cause)` |
| a C array of 110 by 만나이 | `waiver_rate_child_by_age(x)` |
| a C array of 11 by cover, and of 2 by term | `sum_assured(cover)`, and `neonatal_cost_pp(timing)` |
| one `bint`, `long long` or `double` | the 65 other cells without a parameter: the point's numbers, codes and flags, its opening state, the ends of its frame, the reference mortality, the surrender charge's cap and its terms, and the twelve checks |
| a Python object or `str`, or a C `double` cached in a dictionary | the nine reporting cells, a Python object or `str`; and the seven engine cells, five of them returning a C `double`, `basis_param`, `lapse_param`, `inc_rate_at`, `refund_build` and `refund_taper`, and `mort_series` and `inc_pivots` an object, each with a dictionary for its cache |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of the compiled cells' caches there is a dictionary.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell the
run never calls compiles as a Python object. So `sample_sec.py` reads every `Data` cell and
runs the three reports and the twelve checks on every committed point, then every cell
without a parameter and every cell of `t` in every month of the frame and the month after
it, the counts at their four timings and the claims at their twelve kinds; and then the
engine cells, each at the names and keys `Child_KR_S`'s formulas ask it. It runs the
committed points alone: the export reads the CSVs of the directory the build is made in,
which in place is the product directory. The committed points leave branches untaken: a
power past the largest float, the 기준연령's rate of 0 on a point in force, which raises,
and the surrender-charge cap's formula limb on a point issued at the valuation date, which
the splice grid's formula pair takes. That still types every cell, because every branch of
a cell returns the one type its others return, a count a float in every branch, `0.0` or
`False` outside cover, and on points that take those branches the compiled model computes
modelx's numbers (above). The sample also raises the recursion limit, which modelx raises
and its export does not (*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and in
the month after it, `t = proj_len()`, which the roll-forward reads and the compile tests'
full sweep evaluates every monthly cell at; plus one because the index starts at 0, and no
more, which a test holds to the spec's own derivation:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,443 | 1,442. The longest cover is a 110세만기 point from 계약나이 0, 태아 or born, 12 × 110 + 1 = 1,321 months, its last row the terminal 계약해당일; issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, its frame is 1,441 months, `t = 0 … 1,440`, and the month after, 1,441, whose roll-forward residual reads the count carried into 1,442 |
| `t`, `timing`; `t`, `kind`; `t`, `cause`; `t`, `cover` | 1,443 by 12 | `t` as above, by the four timings, the eleven kinds and their total, the eleven causes and the eleven covers: every 2-D cache of one outer size shares one inner width, the widest, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2); a code inside the width that is not its cell's is one the cell refuses |
| `u` | 1,321 | 1,320: the longest cover's last policy month, where the 환급률 progression is read |
| `x`, `s` | 121 by 2 | 120: the ages `Child_KR_S`'s clamp holds every mortality read to, the 계약자's and the 기준연령's clamped where they are read, by the two sexes |
| `x`, `cause` | 111 by 11 | 110: the insured's 만나이 at the terminal 계약해당일 of a 110세만기 point born at its 계약일, by the eleven causes |
| `x` | 110 | 109: the child's waiver's last 만나이, its last paying one, at most the ladder's top less one, `Data` holding the 납입기간 within the cover |
| `cover`; `timing` | 11; 2 | the eleven covers of `sum_assured`, and the module's two terms |

`Data` refuses a term off the 만기 ladder, 10, 20, 30, 80, 90, 100 or 110, a 납입기간 off
its menu or past the cover, an issue age below 0 and a point issued more than
`future_horizon_mth` months ahead, and `proj_len()` an `issue_age_min` below 0, in modelx as
compiled, so no report on a point the model projects runs past these caches. The ladder's
top, the youngest issue age and the horizon are the contract the sizes are derived from:
lengthen the horizon, and a report runs past the caches in the compiled model alone, an
argument past its size raising `IndexError`, naming nothing, where modelx projects. It
needs the sizes derived again, as `spec_sec.py` derives them, and a rebuild: `t` raised to
12 × 110 + 1 + the horizon + 2.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `years` in `surr_chg_coef()`, stays a Python object, though the cell
is typed `long long`. Without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of every
decrement and incidence here, is a complex power, which gcc computes with `cpow` rather
than `pow`, and its last bits can differ from Python's; and gcc fuses a multiply and an add
where the target has the instruction, one rounding where Python rounds twice. The tool's
docstring has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the measurements
that put each there. With all four, every compiled value here agrees with modelx bit for
bit. The compile tests hold each directive in the module's first line, and a static test
holds the tool's line to the two and no other.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 2,909,928
bytes, the type's basic size, which holds every cell's cache, and deleting it, `del
model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference cycles,
and only Python's cyclic collector frees it. That is why `run_sec.py --block` collects
after each release, in its frame pass and in its projections (*Run it*, above), and a test
runs the compiled runner on the committed points and finds no ItemSpace but the base alive
after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no
limit raised. What it needs is stack. The deepest call the contract allows, a cold chain
head in the last month of the longest cover, the 110세만기 30년납 point, 태아 born at six
months or born at its 계약일, both waivers on, now or 120 months on, runs its chain back to
`t_entry()`, 1,320 months, one cell a month and at most sixteen more in modelx, which a
test holds: the count's, `net_cf`'s over it, each strand's, the four ledgers' and the
roll-forward's residual's. Compiled with gcc, the deepest of them, the ledgers', and the
once-only check's over them, needs 292 KiB: called cold one at a time, each ran on a
thread of 292 KiB and not of 288, `net_cf` on 288, the counts and the strands on 248 to
252, every chain under KRLIB-SEC-PLAN.md K22's 320 KiB, so that none is read a previous
month first or blocked by policy year. A test runs every chain head at the longest cover
in a thread of 1 MiB, the stack Windows gives a program's main thread unless the program
is linked for more, and again on the main thread, which is where `run_sec.py --cython`
runs. MSVC's frames may be larger than gcc's, and the `cython_kr` CI job, which runs the
test on Windows too, is the check on them. The export recurses in Python instead, and the
deepest of the cells of the last two months and of no month, each probed and the deepest
bisected called cold, is the cash flow statement's residual in the last month, which needs
a recursion limit of 2,694, `net_cf` 2,691, the count's maturity 2,687 and the ledgers
2,661; the reports, checks and cells the sample runs in ascending `t` need 128; so
`sample_sec.py` sets 11,000, four times the deepest, rounded up to the thousand.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table, each assumption table a reader cannot read, each point the
frame refuses, in the order of its refusals, each rate a factor carries one float past 1,
each Reference off its domain, an age read beyond the mortality table, either side, and what
the vectors cannot hold, in a cell typed `long long` or `double` as in a Python one, each
naming its point's label on an extract whose labels are no row's position plus one.

A message prints each Reference as the compiled model holds it: a rate, an amount, the
surrender charge's parameters and the 기준연령's age and sex as a float, and an age bound
as an int. `ref_sex`, the 기준연령's sex, ships as 0.0, the M row of the mortality table,
and the frame refuses it unless it is 0 or 1, a fraction, NaN and the infinities among it,
in both engines alike, its message printing the float: compiled, it is a C `double`, held
as set, where an int would hold 0.5 as 0 and project every point on the male 기준연령
without a word. Each bound,
`issue_age_min`, `issue_age_max`, `term_age_max`, `birth_month_max`, `payer_age_min` and
`payer_age_max`, and `Data`'s `future_horizon_mth`, is an int, a C `long long` compiled.
modelx refuses one not finite by name on every point, and one not whole too, the horizon in
`Data`; the compiled model raises as NaN or an infinity is set, naming nothing, before
anything computes, and truncates a float as it is set: `issue_age_max` 29.5 runs compiled
as 29, which modelx refuses by name, and the horizon 12.5 as 12 and −0.5 as 0, which
`Data` refuses as not a whole number of months. A test holds what the compiled model does
as each is set. No formula but the refusals reads a bound, so it changes no number of a
point both engines accept. So set each bound as a whole number.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; and, as
  since the in-force step, an int column that is not a whole number or is `2**53` or more
  in size, and a code off its menu. A key written as a float, an age `40.0`, is read by its
  value, as `Child_KR_S`'s lookups match it.
- An age beyond the mortality table, by its reader, where `Child_KR_S`'s lookup raised
  `KeyError`: `point_id 1: mort_table.csv has no rate at 만나이 0` from
  `mort_rate_at_age(0, 0)` on a table starting at 1, which would otherwise read the array
  at a negative index, its last age; `proj_len()` refuses such a table first, on every
  point.
- A power past the largest float, which Python's float power refuses with
  `OverflowError` where C's `pow` gives an infinity: expense inflation calls Python's own
  power where its is infinite from a finite base, so that the compiled model raises the
  platform's message as modelx does (uslib's *Record — M22* form), rather than carry an
  infinity on; a test reaches it at an inflation of 1e20. From a base that is not finite,
  the power carries the NaN or the infinity on in both engines, as `Child_KR_S`'s does.
- An expense inflation below −1, which the frame refuses in both engines alike, every
  report and check reading `proj_len()` first. Asked on their own past that refusal, in a
  month that is not a multiple of twelve, `inflation_factor(t)` and `expenses(t)` return a
  complex number in modelx and raise `TypeError` compiled: C's `pow` gives NaN from the
  negative base, which the guard above reads as an overflow from a finite base, and it
  raises what Python's power returns there, a complex number, which is no exception. No
  accepted setting reaches either.
- A code no cell takes, by the cell, as `Child_KR_S`'s are: `invalid timing`, `invalid
  kind`, `invalid cause`, `invalid cover` and `invalid sex`. `inc_rate_mth` takes the
  nine causes that are probabilities, and refuses the two day counts, `INC_HOSP_ACC` and
  `INC_HOSP_DIS`, whose monthly "probability" `Child_KR_S` would compute, for a reader who
  asked, as a complex number past a day a year, and a compiled power as NaN; no formula
  reads it.

An argument outside a cache, either side, raises `IndexError` in the compiled model alone:
`net_cf(1443)` or `net_cf(-1)`, which modelx answers with 0, the month being outside the
frame; a code at 12, past the inner width, or at −1, in each cell of a code, which modelx
refuses; `sum_assured(11)` and `sum_assured(-1)`, `neonatal_cost_pp(2)` and
`neonatal_cost_pp(-1)`, a sex of 2 or −1 in `mort_rate_at_age` and a cause of 11 or −1 in
`inc_rate_by_age`, which modelx refuses; `mort_rate_at_age(121, s)`, `inc_rate_by_age(111,
cause)` and `waiver_rate_child_by_age(110)`, which modelx reads at its clamp's top, and
each at −1, which modelx reads at its clamp's foot, 0; `refund_build_at` and
`refund_taper_at` at 1,321 and at −1, which modelx reads at the progression's ends; and
every cell inside a cache that reads past another's, a compiled
call of each cell at its cache's last argument found: the counts at `AFT_DECR` and the
roll-forward's residual at 1,442, which read the count carried into 1,443, past the `t`
cache, where modelx answers 0.0. No projection reads any of them. An `idx` past the last
row is refused in both, with an `IndexError` at the first read of a vector, and
`Projection[-1]` reads every vector at its last element in both, so it is the table's last
point, under that point's own `point_id()`; the compiled refusal test holds both against
modelx.

### Speed

`python tools/bench_sec_cy.py krlib/child` builds the model into a temporary directory and
times one block run on three engines: modelx, the export and the compiled model. Each engine
runs the committed table repeated, in a process of its own, as `run_sec.py --block` runs a
block, each point projected and then released. A Child point runs up to 1,441 months, the
longest frames in krlib; the blocks were the tool's own sizes, 200 copies of the thirty
committed points compiled, 20 exported and 4 in modelx. `net_cf` is `net_cf(t)` summed over
the frame, the projection alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`;
`result_cf` is the report `run_sec.py` prints, which builds a DataFrame for each point. Each
run of the tool takes the fastest of three runs of each engine and loop. The tool was run on
one build of the model, `--build`, until three of its runs had every engine's run start at a
1-minute load below 2, by the load the tool records as each starts, and each time below is
the median of those three, with the range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 5.15 ms (4.18–5.37) | 6.27 ms (5.55–6.85) | 99 MB |
| export | 600 | 54.9 ms (54.3–59.4) | 52.4 ms (50.4–53.5) | 91 MB |
| modelx | 120 | 1,670 ms (1,550–1,900) | 1,940 ms (1,700–1,990) | 304–307 MB |

On `net_cf` the compiled model runs 11.1 times its export (10.5 to 13.2 over the three), and
on `result_cf`, where building the DataFrame takes about a fifth of its time, 8.5 times (7.6
to 9.1); it runs 368 times modelx on `net_cf` (312 to 372) and 307 on `result_cf` (282 to
317). jplib's `Endowment_JP_SEC`, its 学資保険 cell among it, timed the same way on its own
points, ran 12.1 and 4.8 times its export, on frames averaging 198 months, where Child's
committed frames average 940. A compiled `Projection` ItemSpace is a C struct of 2,909,928
bytes, whose every cache it holds, so the release keeps a block flat: the compiled model's
peak grew by 1.2 to 1.3 MB over its 6,000 points in every run, where modelx's grew by 213.1
to 215.9 MB over its 120. Reading the seven files and building every `Data` vector and array
for those points, the incidence and the lapse curve formed among them, took 0.50 to 0.60 s,
and asking every point for its frame, the runner's first pass, 0.77 to 0.88 s. Every engine,
loop and run summed `net_cf` over a copy of the table to the same -331,000,376.5, to 1e-9
relative.

Measured on 2026-12-24 on a shared machine, no other heavy run beside it: 4 CPUs (an Intel
Xeon at 2.10 GHz), each engine's run starting at a 1-minute load between 0.66 and 1.24, no
run of the tool set aside; Linux, Python 3.13.18 and gcc 13.3.0, with modelx 0.33.0,
modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, on one build of the model,
`--build`.

## Tests

`tests/test_child_kr_sec.py` holds the plan's tests (KRLIB-SEC-PLAN.md §5) and the product's
facts: the splice, each S point and eight variants restated in force at months that straddle
the product's events and continuing S's projection in every cell, and again where the cap's
formula limb binds; future new business, S's projection `k` months on; the recursions' rules
and the chains one cell a month at the longest cover; the count algebra on the committed
points, both strands scaled together, a wholly waived point, and ten billion policies with a
wholly waived row beside them; each check's tolerance either side of its edge, on the
anchor's twin and, for the three a count enters, on a point whose strands part; the
malformed tables and the assumption tables, the rules' order held by a row in each stretch
of `Data`'s list and of each table checker's and inside the rules that read several columns;
the contract's points and menus; each Reference's domain, each edge accepted and the value
past it refused, and `proj_len`'s refusals in their order; each rate bound read at its edge
and refused one float past it, the insured's at the last age of a cover a birth in policy
month 1 moves, and the child's waiver at both ends of its window; every int
column's `2**53` bound; each floor and cap a NaN can reach keeping it, each by a NaN of its
own, the three that no NaN of their own reaches named, and each check failing one; each
value no point refuses failing a check or changing no number on the points the test reads,
three by default and five on the full grid; the state read, not recomputed, each column by
value and in each of its readers; regeneration; and the Phase 1 fingerprint, every
committed point's reports as the model computed them when its E step ended, to 1e-10 of
each column's largest value. The C step's representation is held in modelx: every decode
on every value a column can hold, against `Child_KR_S`'s reading of the text, and every
array against the table it is formed from, the incidence at every 만나이 from 0 to 100 and
the lapse curve at every month of a 납입기간 among them; the padding NaN and no reader past
an array; the mortality array held from its table's first age on a table moved by
`2**40`; each vector's dtype and the `Data` and *Codes* docstring tables; every
parameterless cell a Python number; the claims total and the four other sums `Child_KR_S`
takes with `sum`, each by its bits, the total, the benefit cost and the risk premium in
`Child_KR_S`'s order each on a row where its order shows, and the total, the risk premium,
the benefit cost and the exit identity's residual each at an infinite total; every int
Reference a bound only refusals read; the spec's sizes and the sample's recursion limit,
each against its comment's derivation; what the vectors cannot hold and the codes no cell
takes; the zero divisor and the power past the largest float; and the runner's rebuild.
And compiled, in the `cython_kr` job's `child` shard: C4, cell by cell at every argument
modelx caches, every code of every cell of a code in every month, on the core of the
splice grid, at the contract's extremes, at the interface's edges and on points counting no
paying policy, where the claims, the risk premium, the benefit cost and the exits pass the
largest float, where the totals' order shows and on keys written as floats; the residuals
NaN; the mortality array; every refusal, message for message, on an extract labelled off
its positions, those of the compiled model alone either side of every cache, the edges of
`idx` and the int References it cannot hold; the deepest cold chains on a
1 MiB stack and on the main thread; a Reference set late; and the runner's output. By
default it runs a core of the splice grid, which a test holds to reach every branch the
full grid reaches; with `KRLIB_SEC_FULL=1` it runs the rest. The C step's own compiled
comparison takes the core in both runs, the full grid's rows, up to 1,441 months each,
running past the job's hour.

`tests/test_model_conventions_kr.py` holds the twins to `Child_KR_S` cell by cell, its
timings, kinds, causes, covers, the module's terms and the sexes compared as the codes of
the same names, `Child_KR_S`'s claims total, `claims(t)`, with `claims(t, ALL)`, to 1e-9
relative with no absolute floor, the residuals among them. Where `sum` adds left to right,
on Python 3.11, `Child_KR_S`'s sums part from these in their last bits, and two residuals
that read them, each a rounding about zero, are floored at a tenth of their checks'
tolerances: the exit identity's, which parts by at most 1.2e-15, and the cash flow
statement's, by at most 1.5e-11 won.
`tests/test_compiled_conventions_kr.py` holds the compiled model's types, its caches, its
directives and its release, and compares it with modelx on the committed points.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[R6]: #krlib-child-r6
[std]: #krlib-std
<!-- END generated citation links -->
