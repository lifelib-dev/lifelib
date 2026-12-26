# In-Force Implementation Notes

**Status:** Draft, 2026-12-20. `Medical_KR_SEC` is [`Medical_KR_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of any policy year of the two five-year 재가입
(*jaegaip*, re-entry) cycles, and policies to be written in the ten years after it, as
lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and [`technical-notes.md`](technical-notes.md)
models; this page says what running in force changes, and how the model compiles. The
suffix adds lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`, and `C` for
the compiled form, as in `basiclife/BasicTerm_SC`: the same formulas compile under
modelx-cython, from `sample_sec.py` and `spec_sec.py` beside the model (KRLIB-SEC-PLAN.md
KR2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Medical_KR_S` on another time axis, and it reads `Medical_KR_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are the supervisor's
> 표준약관 [S1], and the anchor cell's ₩11,982 a month is published [R1]; every frequency,
> severity, expense and persistency input is a **[std]** standardization, the mortality
> table a documented construction. Replace them with company data before drawing any
> conclusion from the numbers.

## Run it

```bash
python products/indemnity_medical/run_sec.py            # point 1: the anchor, issued at t = 0
python products/indemnity_medical/run_sec.py 17         # point 17: the anchor in force 65 months
python products/indemnity_medical/run_sec.py --block    # every model point, summed row by row
python products/indemnity_medical/run_sec.py 17 --cython # point 17 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about two minutes,
and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints the twelve rows `run.py` prints for `Medical_KR_S`'s point 1, with the
policy counts behind them and the renewal ledger. Three lines to the same thing for point
17:

```python
import modelx as mx
model = mx.read_model("products/indemnity_medical/Medical_KR_SEC")
model.Projection[16].result_cf()     # point 17, the table's seventeenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `Medical_KR_S`'s takes a `point_id`: `Projection[16]` is point 17, the anchor
mid-way through policy year 6, and its `point_id()` says so.
`result_cf()` has `Medical_KR_S`'s columns — `pols_if`, `premiums`, `claims_ge_in`,
`claims_ge_out`, `claims_np_in`, `claims_np_out`, `claims_np_three`, `expenses`,
`claim_expenses`, `commissions` and `net_cf` — with one row per month from the valuation
date, `t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same
rows: `Medical_KR_S`'s columns, with `pols_new_biz`, the policies issued in the month,
second. `result_prem()`, the renewal and experience-rating ledger, has one row a policy year
from the year under way at the valuation date, or renewing at it, to the frame's last.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "silson uiryo boheom",
the priced units "geubyeo" and "bigeubyeo", the age basis "man nai", and amounts are in
KRW.

The runner is Term's, and `--build DIR` runs a build made elsewhere (*The compiled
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
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`, the 연간 (*yeongan*, contract year) that every limit, counter and renewal runs on and
  resets at, and `age(t) = issue_age() + duration_mth(t) // 12`, the attained 만나이 (*man
  nai*, age last birthday) the mortality and utilisation tables are read at. `end_mth()` is
  `Medical_KR_S`'s frame from issue on that clock, the policy month cover ends at.
  `BasicTerm_SE` reaches the same numbers by adding one a month, a recursion as long as
  the frame; the closed form needs no such chain of calls.

Point 17 is the anchor cell in force 65 months. At `t = 0` it is in policy year 6, at
attained 만나이 45, and its frame has 55 rows, `t = 0 … 54`; `Medical_KR_S` projects the
same months as its rows 65 to 119. Its sixth policy year ends at `t = 6`, policy month 71,
where the renewal decline falls, and its seventh, renewed at the valuation date's
References, starts at `t = 7`. Point 27 is the same cell to be issued 13 months after the
valuation date: `duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0
to 12 are zeros, and its frame has 133 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained 만나이; the lapse table by policy year; the renewal decline in the twelfth month of each policy year; the utilisation band, five years of attained age; every limit, counter and cap, each a policy year's; the renewal recursion and its corridor; the 요율 상대도's deferral to `reld_start_year`, a policy year; the 무사고 할인's two-year lookback; the end of cover | the medical cost trend, `trend_ge(y) = (1 + med_trend_ge × trend_mult)^(y − entry_year())` and `trend_np(y)` |

The medical cost trend alone runs on the valuation clock (KRLIB-SEC-PLAN.md §6.4, *Decided*
1). `Medical_KR_S` reads it from each contract's first policy year, `(1 + g k)^(y − 1)`, its
tables "the anchor cell's first-year level", so a block of mixed vintages would sit at
different cost levels on one date. Here its step stays at the policy anniversary, which
every annual quantity of the contract needs, and its anniversaries are counted from the
valuation date, `y − entry_year()`, `entry_year()` being the policy year of the first month
on the books: the tables are the valuation date's cost level, for every point alike. On a
point issued at or after the valuation date `entry_year()` is 1 and the trend is
`Medical_KR_S`'s; on a point in force, the year under way, or renewing at `t = 0`, is at the
tables' level. The anchor restated at 65, point 17, claims 21.4% less over its remaining
frame than `Medical_KR_S` from month 65 at the shipped trend, and collects 0.35% less in
premium, through the band mix alone, by design (§6.4, *D7*). The re-rate of
each renewal, `b = clip(g k, ±25%)`, is a rate, not a level, and reads no clock. Nothing is
charged on new business alone: the commission is a level rate on every premium, and there
is no acquisition expense and no expense inflation, so nothing else moves.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
labels = model.Data.model_point_table().index
frames = [model.Projection[label].result_cf() for label in labels]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Medical_KR_S` computes: every cell the two models share agrees at every argument
`Medical_KR_S` evaluates in projecting them, but two whose meaning changed,
`pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `Medical_KR_S` charges nothing on the count at `t = 0`, so the two agree at
any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Medical_KR_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and ten
columns of opening state, with no companion. All of this contract's memory is in its
premium: every limit and counter resets at the 계약해당일 (*gyeyak haedangil*, policy
anniversary) and is applied to the year's expectation, so there is no benefit ledger to
carry, and the opening state is the **renewal ledger of the policy year in force entering
the valuation month**, the year of policy month `duration_mth − 1`, `policy_year_init()`.
Each column is measured at the **valuation instant**, the start of month 0, after month
−1's renewal decline and before any month-0 event, and is what `Medical_KR_S` holds of that
year, never re-derived from a Reference or a table, which is an assumption from the
valuation date on, so that an assumption changed there reaches back over no renewal already
made (UKLIB-SEC-PLAN.md K14).

Two cases follow from the instant. **Mid-year**, `duration_mth` not a whole number of
years, the year under way began before the valuation month: the columns hold it, and its
office premium, fixed at the renewal that opened it, is a column too; the next renewal
re-rates from its bases and draws its band mix from the year's expected rated claim. **On
an anniversary**, `duration_mth` a whole number of years above 0, the renewal into the next
year is the projection's first event, month 0's, made at the References and the tables of
the valuation date, as on a policy issued then (USLIB-SEC-PLAN.md D6, precised at its M7):
the columns hold the year just ended, the renewal re-rates its bases at `t = 0`, and its
band mix is drawn from that year's rated claim, a column too.

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0, after month −1's renewal decline; for any other, its issue month | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `prem_ge_base_init` | won a month, above 0 | the renewal that opened the year in force, at the References then in force | the 급여 (*geubyeo*, covered) unit's 기준보험료 (*gijun boheomryo*, base premium) of the year in force: the issue premium re-rated at every renewal since; blank on a point not yet in force |
| `prem_np_base_init` | won a month, above 0 with the rider, 0 without | as `prem_ge_base_init` | the 비급여 (*bigeubyeo*, non-covered) rider's base premium of the year in force, before the 요율 상대도 (*yoyul sangdaedo*, experience relativity); blank on a point not yet in force |
| `band_share_1_init` to `band_share_5_init` | shares of the contracts, 0 to 1, summing to 1 | the renewal that opened the year in force | the 요율 상대도 band mix of the year in force, drawn at its renewal from the year before's rated claim against the claim-shape table and the thresholds then in force; 0, 1, 0, 0 and 0 in the first policy year, every contract at 2단계 (*idangye*, band 2); past it, on a point without the rider, whose rated claim is 0 in every year, bands 2 to 5 at 0, every contract at 1단계 (*ildangye*, band 1); blank on a point not yet in force |
| `noclaim_share_init` | a share of the contracts, 0 to `band_share_1_init` | the renewal that opened the year in force | the share on the 10% 무사고 할인 (*musago halin*, no-claim discount) in the year in force, the product of its and the year before's band-1 shares; 0 without the discount and before the third policy year; band 1's share squared on a point without the rider holding the discount, from the third; blank on a point not yet in force |
| `claims_np_rated_init` | won per policy a year, 0 or more | the close of the year just ended, at the valuation date | the rated 비급여 claim of the policy year that closed at the valuation date, which the renewal at `t = 0` draws its band mix from; 0 without the rider; present only on a point in force valued on an anniversary, and blank elsewhere |
| `prem_gross_mth_init` | won a month, above 0 | the renewal that opened the year under way, at the References then in force | the office premium a month of the policy year under way: history, since a discount, a relativity or a cap moved at the valuation date reprices no month of a year already renewed (§6.4, *Decided* 2); present only on a point in force valued mid-year, and blank elsewhere, where the year at `t = 0`, if any, is priced at the valuation date's References |

On an anniversary the year just ended's five shares and its 무사고 share are carried too,
the mix being one state, and `Data` holds them to `Medical_KR_S`'s rules as it holds the
year under way's; the renewal at `t = 0` reads band 1 alone, through the next year's 무사고
share, `noclaim_share(y) = band_share(y − 1, 1) × band_share(y, 1)`.

There is no limit used to date (§6.4, *Decided* 3). `Medical_KR_S` spreads each year's
limited claim evenly over its twelve months and carries no state a year-to-date ledger
would hold, so a point valued mid-year whose limits bind continues as `Medical_KR_S` does
without one. An administration extract's year-to-date usage could enter only through a
formula `Medical_KR_S` lacks, and the within-year spread is the model's limitation, as
`Medical_KR_S`'s page says of the limits on an expectation.

The model reads every column of `model_point_table_sec.csv` but six, `policy_id`, `label`
and the four that record where the generator took each shipped row from, `row_kind`,
`source_policy_id`, `source_mth` and `source_refs`: no cell or check reads them, and an
administration extract need not carry the generator's four. `run_sec.py`'s report reads the
first three of those where the table has `row_kind`, to name the row of `Medical_KR_S`'s
table each point was taken from, and leaves that out where the table has none; a table with
`row_kind` but without either of the other two meets `KeyError` there. `source_refs`, the
References a row was read under where they are not `Medical_KR_S`'s own, the report does
not read. The report names each point by its `policy_id`, and meets `KeyError` on a table
without the column; `label`, the description `Medical_KR_S`'s table gives each point for its
reader, nor does the report read.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault, by 20 rules in turn, the first that fails raising: a table without
one of the columns a formula or a check reads, `point_id` among them; a `point_id` twice;
a count that is not a number, zero or more; a `duration_mth` that is not a whole number of
months below `2**53` in size, or that issues a policy more than `future_horizon_mth` months
after the valuation date, a horizon itself refused unless it is a whole number of months,
0 or more; a flag, `np_rider`, `three_np`, `nhi_covered`, `reld_on` or `noclaim_on`, that is
not 0 or 1, since `Medical_KR_S`'s `bool(int(...))` raises unnamed at a blank, reads 0.5 as
off and 2 as on; a `sex` it does not know; an issue age or a decile that is not a whole
number below `2**53` in size, which `int` truncates, or a decile outside 1 to 10; a
first-year premium that is not a number above 0; a rider's share that is not above 0 and
below 1 with the rider, or other than 0 without it; an annual limit or a per-visit cap that
is not above 0, or past the 표준약관's ceilings, ₩50,000,000 and ₩200,000 [S1]; a provider
mix or a suspension rate outside 0 to 1, a `trend_mult` that is not a finite number and a
`util_mult` that is not a number, zero or more; an opening state on a point not yet in
force; bases that are not above 0, but the rider's 0 without the rider; band shares outside
0 to 1, not summing to 1 within `band_share_tol`, 1e-12, other than 0, 1, 0, 0 and 0 in the
first policy year, or, on a point without the rider, whose rated claim is 0 in every year,
with a share of bands 2 to 5 other than 0 past it; a 무사고 share outside 0 to band 1's,
other than 0 without the discount or before the third policy year, or, on a point without
the rider holding the discount, other than band 1's share squared, within
`band_share_tol`, from the third; and a rated claim or a year's office premium
missing where it is read, not a number in its range, or present where it is not. Each
assumption table is checked before a value of it is read, in the cell the projection asks
first: a key that is not whole, gapped or repeated, a code no point holds, a rate that is
blank, text, infinite or outside its range, a severity cost below 0 or a stream's
probabilities not summing to 1 within `sev_prob_tol`, 1e-12, and a 본인부담상한액
(*bonin budam sanghanaek*, out-of-pocket ceiling) not above 0, each named with its lines;
and a read below the mortality table's ages is refused naming the point.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
  Term's pool*, *of M5* and *of M7*): a contract bound, `issue_age_min`, `issue_age_max` or
  `max_cover_age_max`, which only refusals read, not a finite number, at NaN bounding nothing
  and at an infinity bounding nothing or its refusal's `int()` raising `OverflowError` in
  place of the message, or not a whole number; `roll_fwd_tol`, `cash_tol` or `shape_tol`
  not finite, at infinity passing every check and at NaN or minus infinity failing each,
  every check reading `proj_len()` first; and every other Reference the projection reads
  not finite, the frame's three, the co-payments, deductibles, caps, limits and counters,
  the cost trends, which the corridor's clamp would read as a re-rate of 25%, and the
  relativity's, on every point, where their ranges below are refused on the points that
  read them. `comm_rate`, `expense_maint_rate`, `expense_claim_rate` and
  `expense_total_rate` are held instead: every point reads them, and not finite each fails
  `check_net_cf` or `check_expense_split` on every point, no cap, floor or switch reading
  one as another value. `Data` refuses `future_horizon_mth` not finite the same way, and not
  a whole number of months;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 0 to 65 (`product-spec.md`). `Medical_KR_S` projects an issue age of 95
  over 60 months and of 100 over none, every check True;
- the frame's References outside their domains: `reentry_cycles` or `reentry_period` not a
  whole number, 1 or more, at which `Medical_KR_S` truncates 2.5 cycles to 144 months
  without a word; `max_cover_age` not a whole number of years, above `max_cover_age_max`,
  100, or at or below the point's issue age, where `Medical_KR_S` projects an empty frame,
  every check True. Each of the three ships as a float, 2.0, 5.0 and 100.0, so that a value
  that is not whole is refused as set, where an int Reference would be truncated once the
  model compiles (§6.4, *Decided* 4), and every frame ends by age 100, at most 1,200 months
  from issue at 0;
- a point whose cover ended at or before the valuation date;
- a Reference outside its domain, on the points that read it: `renewal_decline_rate`, a
  share of the survivors, outside 0 to 1, past which `Medical_KR_S`'s count goes below 0
  with every check True; the retentions outside 0 to 1, `retain_rate_ge_base` and
  `retain_rate_np_base` on a point inside 국민건강보험 (*gungmin geongang boheom*, National
  Health Insurance) and `retain_rate_nonhi` on one outside it; a deductible, the inpatient
  cap, a counter or a sub-limit below 0; `room_rate` outside 0 to 1 and `room_cap_day` below
  0 on a point holding the rider; `physio_cont_prob`, `inject_carve_share`, `share_injury`,
  `reld_disc_cap`, `reld_exempt_share` and `noclaim_disc` outside 0 to 1; `age_load` at or
  below −1 and `renewal_corridor` below 0, a domain chosen; the band thresholds out of
  order or `band_thr_3` not above 0; a relativity below 0; `reld_start_year` not a whole
  number of policy years, 1 or more, a domain chosen, shipped as the float 4.0; and a cost
  trend that the point's `trend_mult` takes to −100% or below, a domain chosen.

A Reference the frame accepts at a value that is not finite changes a number only on a
point where a check then fails: the commission and the three expense rates at NaN or
either infinity make the cash flow statement's residual and the expense split's NaN
wherever they reach, and every point reads them. A test holds each such value on every
committed point.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`Medical_KR_S` and its table by `tests/kr_sec_support.py`, from the `Medical_KR_SEC` entry
in its `SEC_SPECS`, and the tests regenerate it and compare, so an edit to a `Medical_KR_S`
row reaches it or fails the suite. In the source repository, `python tools/gen_sec_points.py
Medical_KR_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `Medical_KR_S`'s worked example, its elections, rungs, modules and the corridor's clip |
| 11 | derived | S point 1 at S month 6 | the anchor mid-year 1: every contract at 2단계, the bases the issue split |
| 12 | derived | S point 1 at S month 12 | the anchor's first renewal at `t = 0`, re-rating the year-1 bases, its band mix drawn from year 1's rated claim, a column |
| 13 | derived | S point 1 at S month 30 | mid-year 3, the first 무사고 year, its share a column |
| 14 | derived | S point 1 at S month 36 | the relativity live at `t = 0`, year 4's 무사고 share from band 1 of year 3, a column |
| 15 | derived | S point 1 at S month 47 | the decline at `t = 0`, the last month of policy year 4, and the renewal into year 5 at `t = 1`, the relativity in operation |
| 16 | derived | S point 1 at S month 60 | the first 재가입 and the utilisation band's step at `t = 0` |
| 17 | derived | S point 1 at S month 65 | mid-year 6, bands 4 and 5 held and the discount cap binding in the year under way, its office premium of ₩18,059.36 carried |
| 18 | derived | S point 1 at S month 119 | the anchor's last month: a one-row frame and the maturity at `t = 0` |
| 19 | derived | S point 8 at S month 30 | the top-decile cell, the 본인부담상한제 (*bonin budam sanghanje*, the out-of-pocket ceiling scheme) truncation binding |
| 20 | derived | S point 10 at S month 61 | the cell outside 국민건강보험, its rider's re-rate clipped by the corridor at every renewal |
| 21 | derived | S point 9 at S month 13 | 중지 (*jungji*, suspension) with the loop off |
| 22 | derived | S point 5 at S month 24 | the 급여-only cell on an anniversary: its rider base 0 and every contract at 1단계 |
| 23 | derived | S point 6 at S month 48 | the cell without the 3대비급여 (*samdae bigeubyeo*, the three sub-limited classes), on an anniversary |
| 24 | derived | S point 7 at S month 72 | the lower limit rung, on an anniversary |
| 25 | derived | S point 3 at S month 60 | the cell issued at 0, at its band step |
| 26 | derived | S point 4 at S month 100 | the cell issued at 65, late |
| 27 | future | S point 1, 13 months on | to be issued at `t = 13` |
| 28 | future | S point 10, 120 months on | to be issued at `t = 120`, the longest frame, 240 months |
| 29 | derived | S point 1 at S month 66, under a 15% 비급여 trend, a 3% 급여 trend and a 6% age loading | mid-year 6, its bases, mix, 무사고 share and office premium of ₩25,537.61 carried from that history |
| 30 | derived | S point 1 at S month 48, under the same | on an anniversary, its bases and rated claim carried from that history |

A derived row's `policy_count` is the count `Medical_KR_S` carries into that month, its
`pols_if(d)`, and its state what S holds of the year in force there, so the row continues
the S projection from there: point 17 opens with 0.705855 policies, bases of ₩6,128.62 and
₩12,911.47 and an office premium of ₩18,059.36 to the end of its sixth year. Its
`policy_id` is the S row's with the month appended, `KR-MED-0001-M65`, and a future row's
carries the months to issue, `KR-MED-0001-F13`. Row `t` of a generated point is month `t +
source_mth` of its S point. Points 29 and 30 are read from `Medical_KR_S` run under
References of their own, which `source_refs` names, and projected at the shipped ones: their
bases and their office premium are the history of another basis, which no row restated at
the shipped References holds, and the model's fingerprint holds the premium path each
carries.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`Medical_KR_S`'s five timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`:

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and after it the survivors
  of month `t − 1`'s deaths, lapses, suspensions and renewal declines, less its maturities;
  carried into `t = proj_len()`, where it is 0.0, every survivor of the last month having
  matured, as `Medical_KR_S`'s `pols_if(proj_len())` is;
- `BEF_DECR`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, after the month's deaths, before its lapses;
- `BEF_SUSPEND`, after its lapses, before the 개인실손 중지 (*gaein silson jungji*,
  suspension);
- `BEF_RENEWAL`, after the suspension, before the renewal decline, which acts in the
  twelfth month of each policy year alone;
- `AFT_DECR`, the end of the month, after all four, before the maturity, and 0 in the last
  covered month, where the horizon ends.

Any other timing raises. The survivors carried into month `t` are those of month `t − 1`'s
`BEF_DECR` count, which `BEF_NB` forms itself, and takes through the four decrements in
one product, in `Medical_KR_S`'s order: the same products, so the same numbers, and the chain
of calls from month `t` back to `t_entry()` is one cell a month, where `Medical_KR_S`'s
`pols_if` chain runs five. That cell is `pols_if`: it and `BEF_NB` each read
`pols_if(t − 1)` first and drop what it returns, so that a cold call opens the chain
through `pols_if`, whose compiled frames are the smaller, and takes each month's own steps
through `pols_if_at` above it, from caches: the same numbers on about two thirds of the
stack (*What a compiled run needs*), which a test holds on a cold call's deepest path. The
renewal recursion, `prem_ge_base(y)` and `prem_np_base(y)`, is a chain of its own, one cell
a year, opening at the year in force at the valuation date on the point's own bases. On a
model just read, a cold `net_cf` in the last month runs a handful of cells deeper than one
a month, at the contract's longest cover, 1,200 months from issue at 0, issued now and 120
months on; `Medical_KR_S`'s runs 6,000 deep there.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB)
    = pols_death(t) + pols_lapse(t) + pols_suspend(t) + pols_renewal_decline(t)
      + pols_maturity(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left. Its check scales `roll_fwd_tol` by `max(policy_count(), 1)`, the residual being
rounding on that many policies, where `Medical_KR_S`'s absolute 1e-10 fails at a million
(§6.4, *Counts*); at one policy or fewer it is `Medical_KR_S`'s. The cash flow statement's
residual recomputes `net_cf`'s own expression, so it is exactly 0 at any count, and its
tolerance stays `Medical_KR_S`'s.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Medical_KR_S`'s own frame from
issue on the policy clock, two five-year 재가입 cycles or the run to `max_cover_age` if
that comes first, and outside it, before issue and from the end of cover on, every flow is
zero. No count evaluates a decrement rate there, and no table is read at an attained age or
a policy year the policy does not have: the rates, the premiums and the claims are zero
outside cover, before any table is read.

## Departures from Medical_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
recursion opens at `t_entry()` or at the year in force at the valuation date from the
opening state, and each piece of the renewal ledger before the valuation date is read
rather than rebuilt. Twenty cells of `Projection` are new with running in force, and three
of its References, the contract's bounds; `Data` adds `future_horizon_mth` and the two
tolerances its rules read, and a checking cell before each table. Eight cells are new with
compiling, `point_id`, the parameter's label now a cell, `sex_code` and the six payments
of a policy year, and the twenty codes, References, with `idx` the parameter; and eight of
`Medical_KR_S`'s cells are gone with it, each written out where it is read (*The compiled
model*), which the twin identity names as exempt. It compares every other cell the two
share on the twins of `Medical_KR_S`'s points, and a cell of `Medical_KR_S`'s that this
model lacked and did not name would fail it.

| Cells | `Medical_KR_S` | `Medical_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `entry_year`, `policy_year_init`, new | `12 min(cycles × period, ω − x)` from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, past cover and on a Reference outside its domain | The frame starts at the valuation date |
| `pols_if`, `pols_if_at`, `pols_if_init` | a recursion through `"AFT_DECR"`, five cells a month, from the column's count at `t = 0` | `BEF_DECR`, one cell a month from `t_entry()`, through `pols_if`; `pols_if_init()` is 0 unless in force; `BEF_NB` carried into `proj_len()` | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `prem_ge_base`, `prem_np_base`; their `_init`, new | the recursion from the issue premium at today's References | from the year in force at the valuation date, on the point's own bases | The bases were set at each renewal, at the References then in force (K14) |
| `band_share`, `noclaim_share`; `band_share_1_init` to `band_share_5_init`, `noclaim_share_init`, new | rebuilt from the year before's claim at today's tables | the year in force's the point's own; each later year's drawn as S draws it | The band mix was drawn at its renewal (K14) |
| `claims_np_rated_pp`; `claims_np_rated_init`, new | the year's expectation from today's tables | the year that closed at the valuation date the point's own; every later year's expected | The renewal at `t = 0` draws its mix from a year already run (K14) |
| `prem_gross_mth`; `prem_gross_mth_init`, `prem_gross_held`, new | today's References in every year | the year under way's the point's own office premium, mid-year | A year renewed before the valuation date is repriced by no Reference moved at it (§6.4, *Decided* 2) |
| `trend_ge`, `trend_np` | `(1 + g k)^(y − 1)`, from issue | `(1 + g k)^(y − entry_year())`, from the valuation date | The tables are the valuation date's cost level, for every vintage alike (§6.4, *Decided* 1) |
| `renewal_decline` | `(t + 1) % 12 == 0` | `(duration_mth(t) + 1) % 12 == 0`, in cover | A renewal is a policy month; before issue S's form fires at policy month −1 |
| `pols_maturity` | `t == proj_len() − 1` | `duration_mth(t) == end_mth() − 1`, in cover | The scheduled end is a policy month |
| `mort_rate`, `lapse_rate`, `pols_*`, `premiums`, `claims` | unguarded: no `Medical_KR_S` frame has a month outside cover | zero outside cover, before any table is read | Before issue S raises `KeyError` at policy year 0 and reads the year-0 premium and utilisation band |
| `mort_rate`, `lapse_rate`, `util_band`, `sev_mean`, `band_share`, `oop_ceiling`; `Data`'s checks | the tables read as they stand | each table checked by `Data` before a value of it is read; a mortality read below the table's ages refused by name | A blank rate is NaN in every flow, a severity summing to 0.95 or a negative ceiling passes every check, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_pols_roll_fwd` | `roll_fwd_tol` absolute | times `max(policy_count(), 1)` | The residual is rounding on that many policies |
| `check_renewal_corridor_resid` | 0 at `y ≤ 1` | 0 at a renewal made before the valuation date too | No prior premium is carried for it |
| the six per-year checks, `result_prem` | policy years from 1 | from `entry_year()` | The years before it are history the point carries |
| the residuals' `max` | `max(0.0, x)`, a NaN read as 0 | `max(x, 0.0)`, a NaN reaching the check | No check passes a residual that is not a number (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*) |
| every check | the frame alone | `proj_len()` read first | A tolerance not finite is refused before any check answers |
| `result_cf` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Two of `Medical_KR_S`'s own features are kept rather than changed, so that the twin identity
and the splice hold without exemptions (KRLIB-SEC-PLAN.md §6.4, *S's own defects met*, and
§9 item 8): the annual-limit factors round to 1 − 2⁻⁵³ where nothing binds, which the twins
hold to `Medical_KR_S`'s bits; and the solved band-1 relativity falls below 0 on heavy
users, the surcharge pool past 1, which the discount cap absorbs. The renewal decline is
taken in the horizon's last month before the maturity count, as `Medical_KR_S` takes it. The
bound-first floors and the corridor's clamp in the projection's cells keep
`Medical_KR_S`'s order, their non-finite inputs refused instead. `reld_start_year`, a
calendar date the contract writes as a policy year, stays on the policy clock: for a
valuation after 2024-07-01, when the relativity commenced, set it to 1, year 1's mix being
all 2단계, so that 1 and 2 agree (§6.4, *Decided* 5). A blank flag, which `Medical_KR_S`'s
`int` raises on unnamed, and the states the contract does not write, which it projects, are
refused here, `Medical_KR_S` left as it is.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (KRLIB-SEC-PLAN.md KR2, M10).
Compiling changed how each cell reads its inputs and spells its codes, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-10 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points and on the full splice grid, 1,299,145 of
them, was this one's, bit for bit, when the change was made, but the ten columns of
opening state on the rows where they are blank, 987 values, which were NaN and are 0.0,
the two a formula asks beside a flag that says each is blank, and which no formula reads
there. The eight cells of `Medical_KR_S`'s that compiling wrote out where they are read
(below) give the in-force model's 32,850 values at its arguments, the band thresholds'
excepted, which `band_share` compares. Cell by cell, at every argument a full modelx sweep
evaluates, the compiled model computes what modelx computes, bit for bit, on the committed
points, on the points of the splice grid, which take the branches they do not, at the
contract's longest cover, where the limits, the caps and the counters bind, at the
in-force interface's edges, a point counting no policy among them, on the rows of the two
clocks, on tables that move every array, on keys written as floats, where a sum passes the
largest float and where a sum's order or its compensation shows. The compile tests hold it
so on x86-64, and to 1e-12 relative elsewhere, where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py indemnity_medical                         # in place, beside the model
python build_sec_cy.py indemnity_medical --out /tmp/medical      # elsewhere, with the CSVs
```

The tool exports the model to `Medical_KR_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `Medical_KR_SEC_nomx_cy/`, whose spaces are C
extension types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/indemnity_medical")      # the directory holding the build
from Medical_KR_SEC_nomx_cy import mx_model as model
model.Projection[16].result_cf()                      # point 17, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`expense_maint_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about two minutes with gcc, 128 s here at a load of 4, its peak 921 MiB, and
needs modelx-cython, which needs a C compiler, so the models do not require it: `pip
install modelx-cython`, or `pip install -r requirements-cython.txt` in the source
repository, which pins the release the compile tests run. `run_sec.py --cython` builds in
place when it finds no build, or one older than the model, the sample, the spec or the
tool, and `--build DIR` runs a build made with `--out DIR`. Nothing a build writes is
committed. All of it derives from committed files, and an extension module is built for one
operating system, processor and Python (`_mx_classes.cpython-313-x86_64-linux-gnu.so`
here); in place, `.gitignore` covers all of it. The tool is the library's own, so lifelib
and a `lifelib.create()` copy build as the source repository does.

### What compiling changed, and why

A compiled cell is fast when its body is C, and types alone do not make it so: a cell
whose body still looks a value up in a DataFrame or compares text runs Python under its C
declaration. So each input now reaches a cell as a number, as uslib's `Term_US_SEC` was
taught first (USLIB-SEC-PLAN.md R1 to R17), and krlib's `Term_KR_SEC` before this model:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[16]` is point 17, and `point_id()` returns the
  label, which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `premium_mth_pp()` is `float(data.premium()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The ten columns of opening state are
  vectors too.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes the sex into the row of
  the mortality table and of the utilisation arrays it selects, `sex_code`, M 0 and F 1,
  and each of the five flags, the rider, the 3대비급여, 국민건강보험, the relativity and the
  무사고 할인, into an int, `bool` of which is `Medical_KR_S`'s `bool(int(...))`. The label
  `sex()` still validates its column and returns its text, for a reader. The ten columns
  of opening state, blank where a point does not hold them, are values, 0.0 where blank;
  the two whose presence a formula asks, the rated claim of the year closed at the
  valuation date and the office premium of the year under way, each beside a 0/1 flag,
  `has_claims_np_rated_init` and `has_prem_gross_mth_init`, which `claims_np_rated_pp(y)`
  and `prem_gross_held(y)` read, so that no formula tests for NaN; the other eight are
  present exactly on a point in force, which `policy_year_init()` asks. Each decodes as
  `Medical_KR_S` reads the column, which a test holds on every value a column can hold,
  and what it cannot hold it refuses (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from the table's first age, `mort_age_first`, so that the index is
  the age less the first, 111 wide as shipped, ages 0 to 110: sized by the table's own
  ages, which `Data` holds to one row an age, it pads nothing below the first, so that a
  table moved whole to far ages is no wider (KRLIB-SEC-PLAN.md §4, *Decided at M2*). The
  lapse table is a vector by policy year from 1 to its last, 10; the utilisation table is
  seven arrays, one a column, by sex and band, the band's lower edge over 5, 0 to 85, 18
  wide; the 본인부담상한제 a vector by decile from 1 to 10. The severity table is two
  arrays, `sev_cost` and `sev_prob`, by stream, in the codes below, and by each point's
  place in the file, the order `Medical_KR_S` reads a stream in and sums its mean in,
  padded with NaN past each stream's count, `sev_count`, which nothing reads; and the
  claim-shape table two vectors, `shape_share` and `shape_amount`, by each bucket's place
  in the file, beside their count, `shape_count`, the buckets' ids being keys the file
  gives that no array is sized by. The one cell that reads each table at a key a frame
  computes checks it first: `mort_rate` refuses an attained age below the table by name
  and holds one past it at the last, `util_band(y)` refuses an attained age below 0 and
  holds one past the last band at the last, and `lapse_rate` holds a year past the table
  at its last, each as `Medical_KR_S` reads its table.
- **The claim-shape table's mean, in pandas' order.** `Medical_KR_S` takes the table's
  mean with pandas, `(share × claim_amount).sum()`, which numpy adds pairwise and not left
  to right: on ten buckets the two orders part in the last bit on about a third of tables,
  though not on the shipped one. A compiled cell calls no pandas, so `Data.shape_mean()`
  computes it once, with `Medical_KR_S`'s own expression, and `shape_mean()` reads it.
- **Codes.** A timing, a kind or a severity stream, which `Medical_KR_S` spells as text, is
  an int Reference named as the text: `BEF_NB = 0` to `AFT_DECR = 5`, in the order of
  their instants within the month; `GE_IN = 0` to `NP_THREE = 4`, in `result_cf()`'s
  order; and `SEV_GE_IN = 0` to `SEV_MRI = 7`, a stream's name in capitals after `SEV_`,
  since a kind of the same name is a code of its own. A call reads as before, less the
  quotes: `pols_if_at(t, BEF_DECR)`, `sev_mean(SEV_GE_IN)`. A string argument would give
  the cell a dictionary for a cache, where a code indexes a C array, so codes are numbered
  from 0 without a gap. The bands of the 요율 상대도 stay `Medical_KR_S`'s ints, 1 to 5.
- **The claims totals, a code of their own.** `Medical_KR_S` totals the five kinds as
  `claims(t)` and `claims_ann_pp(y)`, `kind` defaulted to `None`, with Python's `sum`. A
  default compiles as a keyword parameter the typing guard refuses, and `None` is no C
  integer, so the totals are `claims(t, ALL)` and `claims_ann_pp(y, ALL)`, `ALL = 5`, and
  `net_cf`, the claim expenses and the indemnity check read them. Five kinds are paid in
  most months, the 급여 two, the 비급여 two and the 3대비급여, and a total added left to
  right parts from `sum`'s, which compensates since Python 3.12 (KRLIB-SEC-PLAN.md §6.4,
  *C*, *Sums*). So each total is `sum`'s loop written out, as the sums below are, and a
  test holds it to `Medical_KR_S`'s by its bits in every month and every policy year of
  every twin. Its six codes set the width of the claims' caches, and so of `pols_if_at`'s,
  whose six timings fill it.
- **The sums, written out.** `Medical_KR_S` sums with `sum` over a generator, which a
  compiled cell would run as a Python object: each severity stream's mean, `sev_mean`, up
  to five terms; the surcharge pool, `reld_surcharge`, over bands 2 to 5; and the two
  residuals' sums, `check_claim_shape_resid`'s three over the claim-shape table's buckets
  and `check_band_shares_resid`'s two over the bands. Each adds the same terms in the same
  order in a loop compensated as `sum` compensates floats from Python 3.12, Neumaier's
  improvement of Kahan's summation, its error added back only where it is a finite number,
  and returns `Medical_KR_S`'s number to the last bit, which a test holds by `float.hex` on
  every twin, past the largest float too. On Python 3.11, whose `sum` adds left to right,
  `Medical_KR_S`'s sums part from these in their last bits, and no cell moves at the twin
  identity's 1e-9: the bit tests skip there, naming Python 3.11. A band's share, which
  `Medical_KR_S` adds in a loop of its own, stays that loop.
- **Cells of a text or a float, written out where they are read** (USLIB-SEC-PLAN.md R14).
  `Medical_KR_S` reads the utilisation table through `util_value(y, column)`, a column's
  name its argument; a stream's points through `sev_points(stream)`, a list; a payment
  through `paid_out_per_visit(stream, floor, retain, trend)` and `paid_per_act(stream,
  trend)`, of floats; the claim-shape table through `shape_buckets()`, a list, and
  `shape_share(k)` and `shape_rel(k)` by bucket id; and a claim's band through
  `band_of(amount)`, of a float. A compiled cache is keyed by ints, and a list is no C
  value. So each frequency reads its array itself, `adm_rate(y)` the admission array at
  the point's sex and band times the utilisation multiplier; each payment is a cell of the
  policy year, `paid_clinic_visit(y)`, `paid_hospital_visit(y)`, `paid_np_visit(y)`,
  `paid_physio_act(y)`, `paid_inject_act(y)` and `paid_mri_act(y)`, its stream's points
  read from the severity arrays; and `band_share(y, b)` and the claim-shape residual read
  the buckets by position, the band thresholds written out in the loop, in
  `Medical_KR_S`'s order. The eight cells are gone, and the twin identity names them as
  exempt, the cells that read them being compared in their place.
- **The ceiling outside 국민건강보험.** `Medical_KR_S`'s `oop_ceiling()` is `float("inf")`
  on a point outside the scheme, which `oop_trunc` reads as no truncation. A compiled cell
  of `double` calls no `float`, so the value is the literal `1e999`, which is the same
  infinity, as C's `Py_HUGE_VAL`, in both engines, and every cell reads it as before.
- **Powers past the largest float.** The two cost trends, `(1 + g × trend_mult)^n`, call
  Python's own power where theirs is infinite from a finite base, so that the compiled
  model raises the platform's `OverflowError` as modelx does (uslib's *Record — M22*
  form), rather than carry an infinity on: a trend of about 1e35 a year reaches it. The
  monthly conversions, `1 − (1 − q)^(1/12)`, raise a rate the frame and `Data` hold from
  0 to 1, and reach none.
- **No divisor reaches 0.** Every division in a projection cell is by a constant or
  behind a test of its divisor: the 본인부담상한제's truncation by the 급여 retention
  incurred, the two annual-limit factors by the raw claim, the solved relativity by band
  1's share, a claim relative to the shape's mean, and the corridor's ratio by the
  premium of the year before.
- **No Python call kept** but one. No formula outside the reporting cells calls a Python
  builtin outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and
  `range`, which Cython turns into C on C numbers, and every `int` but one is of a C
  integer. The one is `end_mth()`'s `int` of the cover in years, a double, as
  `Medical_KR_S`'s `proj_len()` takes it: compiled, a Python int converted back to a C
  integer, exact at every finite value and raising as modelx raises at an infinity, once
  a point, the cell being cached.
- **Reporting cells stay Python.** `model_point()`, the label accessor `sex()` and the
  three reports return a table row, text and DataFrames, for a reader, for `run_sec.py`
  and for the comparison with `Medical_KR_S`. No other cell calls them, so they cost the
  projection nothing. The ten checks compile to C, each a `bint`.

The `Data` docstring lists its 52 vectors, arrays, extents, counts and the shape table's
mean, each with the column or file it comes from. The eleven readers and checks stay
Python, returning DataFrames and a path, and no `Projection` cell but `model_point()`
reads them. Every other cell of `Projection`, 135 of its 140, returns a C `bint`,
`long long` or `double`, and caches a single value, or a C array the spec sizes from the
contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,322 by `t`, of `double`, `long long` or `bint` | the 24 cells of `t` alone: every count, rate and cash flow of the month; the policy clock, its year and the attained age; the month's residuals; and `is_active` |
| a C array of 1,322 by 6 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 101 by policy year | the 54 cells of `y` alone: the renewal ledger, the trends, the frequencies, the payments, the claims of a year, the relativity, the year's residuals and `prem_gross_held` |
| a C array of 101 by 6 | `claims_ann_pp(y, kind)` and `band_share(y, b)` |
| a C array of 6 by band | `band_relativity(b)` |
| a C array of 8 by stream | `sev_mean(stream)` |
| one `bint`, `long long` or `double` | the 51 other cells without a parameter: the point's numbers, flags and opening state, the ends of its frame, the shape's mean, the 본인부담상한액, and the ten checks |
| a Python object, or `str` | the five reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell the
run never calls compiles as a Python object. So `sample_sec.py` runs the three reports and
the ten checks on every committed point, and then the cells no report reaches:
`model_point()` and `sex()`, which only a reader asks for; `point_id()`, which only a
refusal names; and the count at `AFT_DECR`, which no formula reads, in every month of the
frame and the month after it. It runs the committed points alone: the export reads the CSVs
of the directory the build is made in, which in place is the product directory. The
committed points leave branches untaken: the aggregates, the per-visit cap, the top-up, the
visit and act counters, the gate and the three sub-limits binding, the corridor's lower and
급여 clips and a frame ending at the age ceiling, which the splice grid's variants take; and a
power past the largest float, which the refusals reach. That still types every cell, because
every branch of a cell returns the one type its others return, a count or a claim a float
in every branch, `0.0` or `False` outside cover, and on points that take those branches the
compiled model computes modelx's numbers (above). The sample also raises the recursion
limit, which modelx raises and its export does not (*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and
in the month after it, `t = proj_len()`, which the roll-forward reads and the compile
tests' full sweep evaluates every monthly cell at; plus one because the index starts at
0, and no more, which a test holds to the spec's own derivation:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,322 | 1,321. The longest cover is 100 years, from `issue_age_min`, 0, to `max_cover_age_max`, 100, under re-entry cycles that run past it; issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, its frame is 12 × 100 + 120 = 1,320 months, `t = 0 … 1,319`, and the month after, 1,320, whose roll-forward residual reads the count carried into 1,321 |
| `t`, `timing`; `t`, `kind` | 1,322 by 6 | `t` as above, by the six timings, and by the five kinds and their total: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2) |
| `y` | 101 | 100: the policy years of the longest cover, read at `policy_year(t)` in cover and by the ledger and the checks from `entry_year()` to the frame's last; a year's renewal reads the year before, never the year after |
| `y`, `kind`; `y`, `b` | 101 by 6 | `y` as above, by the kinds and their total, and by the bands 1 to 5, numbered as the contract numbers them |
| `b` | 6 | 5: the bands whose relativity is tabulated, 2 to 5, band 1's being solved and refused there |
| `stream` | 8 | 7: the eight streams the model reads, each of which `Data` requires on a line |

`proj_len()` refuses an issue age outside `issue_age_min` to `issue_age_max`, a
`max_cover_age` above `max_cover_age_max` and re-entry cycles and periods that are not
whole numbers, 1 or more, in modelx as compiled, and `Data` a point issued more than
`future_horizon_mth` months ahead, so no report on a point the model projects runs past
these caches. Those three References and the horizon are the contract the sizes are
derived from; no cache is keyed by a table's key, an age band, a stream's point or a
bucket, so no input bounds one. Lower `issue_age_min`, raise `max_cover_age_max` or
lengthen the horizon, and a report runs past the caches in the compiled model alone: an
argument past its size raises `IndexError`, naming nothing, where modelx projects. Each
needs the sizes derived again, as `spec_sec.py` derives them, and a rebuild; a longer
horizon, `t` raised to 12 × 100 + the horizon + 2.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `top` in `util_band(y)`, stays a Python object, though the cell is
typed `long long`; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of every
decrement here, is a complex power, which gcc computes with `cpow` rather than `pow`, and
its last bits can differ from Python's; and gcc fuses a multiply and an add where the
target has the instruction, one rounding where Python rounds twice. The tool's docstring
has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the measurements
that put each there. With all four, every compiled value here agrees with modelx bit for
bit. Inference has one limit the corridor's residual met: a local that a branch adds a
`max` to, read after the branch, is inferred a Python object, so the residual sums its two
units' terms in two locals of their own, each a `double`, and returns their sum, the same
number. The compile tests hold each directive in the module's first line, and a static test
holds the tool's line to the two and no other: `cdivision=True` would make `//` on C
integers truncate where Python floors, which only a full sweep would meet, through a
future point's policy year before issue, and `boundscheck=False` or `wraparound=False`
would change what an `idx` outside the table reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 646,816
bytes, the type's basic size, which holds every cell's cache, and deleting it,
`del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference
cycles, and only Python's cyclic collector frees it. That is why `run_sec.py --block`
collects after each release, in its frame pass and in its projections (*Run it*, above),
and a test runs the compiled runner on the committed points and finds no ItemSpace but the
base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no limit
raised: the deepest call the contract allows runs under a limit of 29. What it needs is
stack. The deepest calls run the count's chain back to `t_entry()` from the last month of
the longest cover, issued at 0 and covered to 100, 1,200 months, every module on, now or
120 months on: a cold `net_cf` there runs 1,208 cells deep in modelx, one cell a month and
9 more, and the maturity, which reads the count at its month's end, 1,210, which a test
holds. The chain runs through `pols_if` (*Counts and timings*), about 160 bytes of stack a
month compiled with gcc where through `pols_if_at` it took 256, and with gcc the maturity
and the renewal decline there touch 200 KiB of their thread's stack beyond the thread's own
start, 212 KiB of it in all, and run on a thread of 212 KiB and not of 208; `net_cf`, the
count's own head, the claims' total and the two residuals run on 208 and not 204. About 12
KiB of that is `Data`'s first reading of its tables, at the chain's foot. Through
`pols_if_at`, as the C step first had it, the same calls needed 324 KiB. Each base premium,
whose chain runs a year a cell, touches 20 KiB beyond its thread's start, 32 in all, and
runs on the smallest thread Python makes, 32 KiB. A test runs every chain head
at the longest cover in a thread of 1 MiB, the stack Windows gives a program's main thread
unless the program is linked for more, and again on the main thread, which is where
`run_sec.py --cython` runs. MSVC's frames may be larger than gcc's, and the `cython_kr` CI
job, which runs the test on Windows too, is the check on them. The export recurses in
Python instead, and the deepest of the cells the last month reads, each bisected called
cold, are the maturity and the renewal decline, which read the count before the month's
decline: each needs a recursion limit of 2,445 there, where `net_cf` needs 2,442, and the
reports and checks, which run in ascending `t`, 52; so `sample_sec.py` sets 10,000, four
times the deepest, rounded up to the thousand.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table, each assumption table a reader cannot read, each point the
frame refuses, each Reference outside its domain, a key read beyond a table, and what the
vectors cannot hold, in a cell typed `long long` or `double` as in a Python one, each
naming its point's label on an extract whose labels are no row's position plus one.

A message prints each Reference as the compiled model holds it: a rate, an amount, a
deductible and the cover's References as a float, and an age bound as an int. So a rate
written as an int, or a bound written as a float, gives one message in both engines,
which a test holds for each Reference a refusal prints, a band threshold as the next one's
refusal prints it and `Data`'s two tolerances among them. Each bound, `issue_age_min`,
`issue_age_max`, `max_cover_age_max` and `Data`'s `future_horizon_mth`, is an int, a C
`long long` compiled. modelx refuses one not finite by name on every point, and one not
whole too, the horizon in `Data`; the compiled model raises as NaN or an infinity is set,
naming nothing, before anything computes, and truncates a float as it is set:
`issue_age_min` 0.5 runs compiled as 0, which modelx refuses by name, and the horizon 12.5
as 12 and −0.5 as 0, which `Data` refuses as not a whole number of months. A test holds
what the compiled model does as each is set. No formula but the refusals reads a bound, so
it changes no number of a point both engines accept. So set each bound as a whole number.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; a
  duration, an issue age or a decile that is not a whole number, or is `2**53` or more in
  size, which an int64 vector cannot hold whole and numpy would cast without a word; and,
  as since the in-force step, a sex other than M and F and a flag other than 0 or 1. A key
  written as a float, an age `35.0`, is read by its value, as `Medical_KR_S`'s lookups
  match it, and an assumption table's key `2**53` or more in size is refused, naming the
  file, the column and its lines.
- A key beyond a table, by the one cell that reads it, where `Medical_KR_S`'s lookup raised
  `KeyError`: `point_id 3: mort_table.csv has no rate at attained age 0`, from
  `mort_rate(t)` on a table starting at 1; and `point_id 3: utilisation_table.csv has no
  band at attained age -1`, from `util_band(y)` and every frequency through it, on a point
  issued at −1 under an `issue_age_min` of −1.
- A power past the largest float, which Python's float power refuses with
  `OverflowError` where C's `pow` gives an infinity: the two cost trends, from a finite
  base (above). From a base that is not finite, a trend multiplier of NaN or an infinity,
  which no input the frame accepts gives, the power carries the NaN or the infinity on in
  both engines, as `Medical_KR_S`'s does.
- A timing, a kind or a stream no cell takes, by the cell, as `Medical_KR_S`'s are:
  `invalid timing`, `invalid kind`, `invalid stream`; and a band no relativity is
  tabulated for, `band 1 is solved, not tabulated`, `Medical_KR_S`'s words.

An argument outside a cache raises `IndexError` in the compiled model alone:
`net_cf(1322)` or `net_cf(-1)`, which modelx answers with 0, the month being outside
cover, and the count's and the claims' at 1,322; `pols_if_at(t, 6)`, `claims(t, 6)` and
`claims_ann_pp(y, 6)`, which modelx refuses as a timing or a kind it does not take;
`sev_mean(8)` and `sev_mean(-1)`, `band_relativity(6)` and `band_relativity(-1)`, which
modelx refuses as a stream or a band; a cell of a policy year at 101 or −1, a trend, a base
premium, an annual claim or a band share, which modelx computes, and `band_share(y, 6)`,
which it answers with 0; and, inside the `t` cache, `check_pols_roll_fwd_resid(1321)`,
which reads the count at 1,322, past it, where modelx answers 0.0. An `idx` past the last
row is refused in both, with an `IndexError` at the first read of a vector, and
`Projection[-1]` reads every vector at its last element in both, so it is the table's last
point, under that point's own `point_id()`; the compiled refusal test holds both against
modelx.

### Speed

`python tools/bench_sec_cy.py krlib/indemnity_medical` builds the model into a temporary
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
| compiled | 6,000 | 0.114 ms (0.0953–0.115) | 0.517 ms (0.500–0.599) | 89–90 MB |
| export | 600 | 1.01 ms (0.930–1.46) | 1.57 ms (1.48–1.86) | 89–90 MB |
| modelx | 120 | 26.3 ms (25.8–29.9) | 24.9 ms (23.8–40.8) | 93–94 MB |

On `net_cf` the compiled model runs 10.6 times its export (8.1 to 12.7 over the three), and
on `result_cf`, where building the DataFrame takes about four fifths of its time, 3.1 times
(2.5 to 3.6); it runs 261 times modelx on `net_cf` (226 to 276) and 47.6 on `result_cf`
(41.6 to 78.8). jplib's `Medical_JP_SEC`, timed the same way on its own points, ran 9.3 and
7.0 times its export, and `Term_KR_SEC` 13.5 and 6.3. The release keeps a block flat: the
compiled model's peak grew by less than 0.1 MB over its 6,000 points in every run, where
modelx's grew by 3.8 to 4.9 MB over its 120. Reading the seven files and building every
`Data` vector and array for those points took 0.05 s, and asking every point for its frame,
the runner's first pass, 0.07 to 0.08 s. Every engine, loop and run summed `net_cf` over a
copy of the table to the same -13,332,824.91, to 1e-9 relative.

Measured on 2026-12-24 on a shared machine, no other heavy run beside it: 4 CPUs (an Intel
Xeon at 2.10 GHz), each engine's run starting at a 1-minute load between 1.00 and 1.12, no
run of the tool set aside; Linux, Python 3.13.18 and gcc 13.3.0, with modelx 0.33.0,
modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, on one build of the model,
`--build`.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`Medical_KR_S`'s ten points, every cell `Medical_KR_S` caches agrees with this model's at the
same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so every
golden of `tests/test_indemnity_medical_kr.py` holds here with no number copied. The
timings, kinds and streams are compared as the codes of the same names, `Medical_KR_S`'s
claims totals, `claims(t)` and `claims_ann_pp(y)`, with `claims(t, ALL)` and
`claims_ann_pp(y, ALL)`, and the eight cells compiling wrote out where they are read are
named as exempt (*The compiled model*). On Python 3.11, whose `sum` adds left to right, it
holds the same, no residual parting from `Medical_KR_S`'s at its floor. It also holds the
family's other rules: every frame opens at `t = 0`, `pols_if` is the `BEF_DECR` count, new
business enters once, and nothing happens before issue.

`tests/test_indemnity_medical_kr_sec.py` holds the rest:

- **The splice**: each S point and nine variants, restated in force at months that
  straddle the product's events — the first year, each renewal and the months either side
  of it, the first 무사고 year, the relativity's commencement, the discount cap's first
  binding, the 재가입 and the utilisation band's step, mid-year, and the last covered month
  — continues its S projection from there, in every cell and in the renewal ledger, each
  residual to a tenth of its check's tolerance, with both cost trends at 0 and
  `max_cover_age` at 72, so that a frame ends at the age ceiling.
  The variants lower the annual limit and the per-visit cap, take the cell outside
  국민건강보험 to 1,000 and 2,000 times the frequencies, put the anchor on 중지, take the
  relativity without the 무사고 할인 and the reverse, and drive the public truncation
  deep.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **The two clocks**: at the shipped cost trend, a row restated in force continues
  `Medical_KR_S` with its trend's level re-based to the valuation date's year, in every
  cell, the corridor's two clips among them, and a future row continues `Medical_KR_S`
  itself.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, nor a policy year past the frame or before the
  first it prices, `entry_year()`, but the ledger's own bases, band mix and rated claim,
  which on an anniversary read the year just ended; there the report and every check run
  from the year renewing at `t = 0`, and the corridor check measures that renewal against
  the bases the point carries. The policy clock is a closed form, each chain, called cold,
  runs one cell a month, the count's through `pols_if`, or a year, at the contract's
  longest cover, and no cell a chain recurses through builds text, a refusal's message or
  any other string.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count scaled by
  2.5, scaling every flow and moving no per-policy value, and the checks closing on a
  million policies.
- **Validation**: each malformed table or assumption table refused by name, every int
  column's `2**53` bound among them, each table relabelled off its positions so that each
  refusal names the rows at fault by their labels, and `Data`'s rules held in their order;
  each range read at its edge and refused one float past it; each bound of the contract
  refusing the value just past it, written as an int and as a float, the message whole, and
  a twin once the bound moves past it, and `proj_len()`'s refusals held in their order;
  each Reference held to its domain, and each a refusal prints refused written as an int;
  a band far past the utilisation table named at once, its gaps found from the bands each
  sex holds; each Reference refused alike on every point where a value would be read as
  another, a check vacuous or a refusal unformable, and each value
  no point refuses failing a check on every committed point; and every state
  `Medical_KR_S` reaches accepted in force, the point without the rider holding the
  무사고 할인 among them.
- **Regeneration**: the committed table is what the generator makes of `Medical_KR_S`
  today, and a point S counts 2 policies issued on gives a count twice S's at 1 and the
  state the same.
- **History**: the bases, the band mix, the 무사고 share, the rated claim and the year's
  office premium read and not recomputed, a cost trend, an age loading or a discount moved
  at the valuation date reaching back over no renewal already made; a renewal at the
  valuation date made at today's References.
- The uncapped rates refused past 1; each floor and clamp held to its inputs; each
  value-first `max` keeping a NaN, the corridor's at the renewal at `t = 0` among them, and
  each check failing a residual that is not a number in its range and passing one in the
  year before it; the values outside cover; the block; an in-force extract without the
  generator's columns; the runner; the docstrings; and what the default run's core of the
  splice grid reaches.
- **The C step's representation**, in modelx, in seconds: `claims(t, ALL)` and
  `claims_ann_pp(y, ALL)` are `Medical_KR_S`'s totals by their bits in every month and
  every policy year of every twin, and each total is its row's own kinds summed as `sum`
  adds them in every month and year of every committed point, twin and variant, none, two,
  four and five kinds paid together among them, S's order written out on rows of the
  test's own where the reverse order parts from it, and S's infinity where the 3대비급여
  passes the largest float; each severity stream's mean, the surcharge pool and the two
  residuals' sums are `Medical_KR_S`'s by their bits on every twin, on a claim-shape table
  of the test's own whose sums show their compensation, and on severity streams,
  relativities and a claim-shape table of its own whose order shows, and a stream's mean
  and the pool are S's infinity where each passes the largest float from finite terms;
  each bit test skipped on Python 3.11, whose
  `sum` adds left to right; the claim-shape table's mean is pandas' sum, in pandas' order,
  on a table where a sum left to right parts from it; every value each decoded column can
  hold decodes as `Medical_KR_S` reads it, the sex's row of the mortality and utilisation
  arrays holding S's values at every age and band; each array holds its table as S reads
  it on tables that move every array, the severity streams reversed and one six points
  wide and the claim-shape buckets off their positions, the twins on them S's; the
  severity arrays' padding holds NaN where no file does and nothing else, and each reader
  refuses a key below its array on an extract labelled otherwise than by position; the
  mortality array is held from the table's first age, so that on a table moved whole by
  `2**40` it is the shipped array and the first point is refused by name; each `Data`
  vector is the int64 or float64, of the shape and from the column or file, the `Data`
  docstring's table states, each code the value the `Projection` docstring's *Codes*
  states, and each parameterless cell returns a Python number; `spec_sec.py`'s sizes, and
  each cell's parameters they size it by, and `sample_sec.py`'s recursion limit are what
  their comments derive; the runner rebuilds in place exactly when a source is newer than
  its build; a label the vectors cannot hold, a code no cell takes and a band no
  relativity is tabulated for are refused; and each power past the largest float raises
  what `Medical_KR_S` raises, and a power from a base that is not finite returns what it
  returns.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, at the contract's longest
  cover, where the limits, the caps and the counters bind, at the in-force interface's
  edges, a point counting no policy among them, on the rows of the two clocks, on tables
  that move every array, on keys written as floats, where a sum passes the largest float
  and where a sum's order or its compensation shows, bit for bit on x86-64; `Data`'s
  mortality array, on a table moved whole by `2**40`, is modelx's, the shipped array; a
  residual NaN from an input the frame accepts reaches its check as in modelx; it refuses
  what modelx refuses, message for message, every refusal of the in-force suite among
  them, each naming its point's label on an extract labelled otherwise than by position,
  and raises `IndexError` past its caches, from a residual inside the `t` cache that reads
  past it, and past the table's last row; an int Reference set to NaN raises
  `ValueError`, and one set to an infinity `OverflowError`, as it is set, naming nothing,
  and a bound set to a value that is not whole is truncated; the deepest cold call of
  every chain at the longest cover runs on a stack of 1 MiB and on the main thread; a
  Reference set late clears no cache; and `run_sec.py --cython` prints what modelx
  prints. A test with no compiler holds every C4 comparison's `also` to the codes each
  cell takes in modelx, row by row.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[R1]: #krlib-indemnity_medical-r1
[std]: #krlib-std
<!-- END generated citation links -->
