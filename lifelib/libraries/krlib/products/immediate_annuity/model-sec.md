# In-Force Implementation Notes

**Status:** Draft, 2026-12-20. `Immediate_KR_SEC` is [`Immediate_KR_S`](model.md) taught
to project from a valuation date. Besides contracts bought at that date, it takes
contracts already in payment there, in any month of their payout, and contracts to be
bought in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models, the 즉시연금보험
(*jeuksi yeongeum boheom*, single-premium immediate annuity) in its three payout shapes;
this page says what running in force changes, and how the model compiles. The suffix adds
lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`, and `C` for the compiled
form, as in `basiclife/BasicTerm_SC`: the same formulas compile under modelx-cython, from
`sample_sec.py` and `spec_sec.py` beside the model (KRLIB-SEC-PLAN.md KR2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Immediate_KR_S` on another time axis, and it reads `Immediate_KR_S`'s assumption tables
> in place, every assumption unchanged: the charges by shape and the declared rate are the
> anchor carrier's published figures [S1], and the floor schedule a second carrier's [S3];
> the surrender rate is a **[std]** standardization and the mortality table a
> documented construction, not the 경험생명표 (*gyeongheom saengmyeongpyo*, experience
> table). Replace them with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/immediate_annuity/run_sec.py            # point 1: the anchor, bought at t = 0
python products/immediate_annuity/run_sec.py 11         # point 11: the anchor in payment 14 months
python products/immediate_annuity/run_sec.py --block    # every model point, summed row by row
python products/immediate_annuity/run_sec.py 11 --cython # point 11 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in two to three minutes, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints the twelve rows `run.py` prints for `Immediate_KR_S`'s point 1, with the
counts, the probabilities and the fund behind them. Three lines to the same thing for
point 11:

```python
import modelx as mx
model = mx.read_model("products/immediate_annuity/Immediate_KR_SEC")
model.Projection[10].result_cf()     # point 11, the table's eleventh row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `Immediate_KR_S`'s takes a `point_id`: `Projection[10]` is point 11, the anchor
in payment 14 months, and its `point_id()` says so. `result_cf()` has `Immediate_KR_S`'s
columns — `pols_if`, `premiums`, `annuity_payments`, `claims_death`, `claims_lapse`,
`claims_maturity`, `commissions`, `expenses`, `liability_cf` and `net_cf` — with one row
per month from the valuation date, `t = 0 … proj_len() − 1`. `result_pols()` sets out what
is behind it on the same rows: `Immediate_KR_S`'s columns, with `pols_new_biz`, the
contracts bought in the month, second.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "jeuksi yeongeum", the
shapes "jongsin yeongeum-hyeong", "sangsok yeongeum-hyeong" and "hwakjeong-gigan
yeongeum-hyeong", the age basis "boheom nai", and amounts are in KRW.

The runner is Term's, and `--build DIR` runs a build made elsewhere (*The compiled
model*). The tool goes with the library, into lifelib and into a `lifelib.create()` copy,
so `--cython` builds there as here.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however long the contract has been in payment,
  and the frame runs `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months
  from the valuation date to the end of the frame.
- **`duration_mth(t)`, the policy clock**, counts the months since inception at time `t`:
  `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read from the
  model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 + 1`, the
  year the 최저보증이율 (*choejeo bojeung iyul*, minimum guaranteed rate) steps on and the
  surrender rate is suppressed in, `age(t) = age_at_entry() + duration_mth(t) // 12`, the
  attained 보험나이 (*boheom nai*, insurance age) the mortality table is read at, the
  보증지급기간 (*bojeung jigeup gigan*, guaranteed period) on the life shape, and the
  months left of the term on the other two. `end_mth()` is `Immediate_KR_S`'s frame from
  inception on that clock, the policy month the frame ends at. `BasicTerm_SE` reaches the
  same numbers by adding one a month, a recursion as long as the frame; the closed form
  needs no such chain of calls.

Point 11 is the anchor in payment 14 months. At `t = 0` it is in policy year 2, at
attained 보험나이 61, and its frame has 598 rows, `t = 0 … 597`; `Immediate_KR_S`
projects the same months as its rows 14 to 611. Its guarantee's last instalment falls at
`t = 105`, policy month 119. Point 27 is the life shape from 45 to be bought 120 months
after the valuation date: `duration_mth(0) = −120`, it is on the books from
`t_entry() = 120`, rows 0 to 119 are zeros, and its frame has 912 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained 보험나이, and its certain death at the limiting age spread over the months of that policy year; the floor of each policy year and the crediting rate, `Max[공시이율, 최저보증이율]`, with it; the surrender rate's suppression in the final policy year; the guarantee's end and the exit of the cohort dead inside it; the months left of the term, over which the certain annuity and the inheritance shape's retention are struck; the 만기보험금 (*mangi boheomgeum*, maturity benefit) in the term's last month; and the pricing at inception, keyed by the policy month from inception | nothing: the model has no expense inflation, nor any other input that moves with the calendar |

The single premium, the commission and the acquisition expense fall in the month of sale
on the contracts bought, `pols_new_biz(t)`, as in `basiclife/BasicTerm_SE`, and the
annuity-period charge in every month of payment on the contracts on the books.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
points = range(len(model.Data.model_point_table()))
frames = [model.Projection[i].result_cf() for i in points]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point bought at `t = 0` the two clocks coincide, and the model computes what
`Immediate_KR_S` computes: every cell the two models share agrees at every argument
`Immediate_KR_S` evaluates, but three whose meaning changed, `pols_if_init()`, now the count
already in payment at the valuation date, 0 for new business, `av_pp_init()`, the fund at
the valuation date, the issue value on new business, and `model_point()`, a row of another
table; `result_pols()`, which gains `pols_new_biz`; and `pols_if` at `t = proj_len()`, the
obligation `Immediate_KR_S` closes its frame on, which its maturity and roll-forward read,
where this model's is 0.0, the contracts off the books from the frame's end, and reads that
obligation in the last month as `pols_if_at(t, BEF_DECR) × obligation_if(t + 1)`. `Immediate_KR_S` charges the premium, the commission and the acquisition on
its count at `t = 0`, which on such a point is the count bought, so the two agree at any
count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Immediate_KR_S`'s
columns, its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s
names, and four columns of opening state. Each is measured at the **valuation instant**,
the start of month 0, before any month-0 event. An event that falls at the valuation date
itself is month 0's, the projection's first, made at the References and the tables of the
valuation date, as it is on a contract bought then, and is not history (USLIB-SEC-PLAN.md
D6, precised at its M7): on a point in its guarantee's last month, the payment of month 0
and the exit of the cohort dead inside the guarantee fall at `t = 0`, and so does the
만기보험금 on a point in its term's last month. Each state column is what the contract has
had, never re-derived from a Reference or a table, which is an assumption from the
valuation date on, so that an assumption changed there reaches back over no month already
run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | contracts, not necessarily whole | for a point in payment, the valuation date; for any other, its month of sale | the contracts in payment at the valuation date, for a point already in payment; the contracts bought, for one bought at or after it. Never decremented: mortality and surrender decrement the probabilities per contract below |
| `duration_mth` | whole months | the valuation date | the contract's age in months: positive in payment, 0 for a contract bought at the valuation date, `−k` for one to be bought `k` months later, with `k` at most 120 as shipped |
| `lives_if_init` | a probability per contract, 0 to 1 | the start of month 0 | the annuitant's survival: 1 on a real record, or 0 where the annuitant has died inside the guarantee on the life shape, or at any time on the certain shape, whose instalments outlive the annuitant; 1 on a contract not yet in payment |
| `surr_if_init` | a probability per contract, 0 to 1 | the start of month 0 | the persistency, the probability the contract has not been surrendered: 1 on every real record and on the life shape, which cannot be surrendered (KRLIB-SEC-PLAN.md §6.10, *Decided* 4: a column, not folded into the count) |
| `av_pp_init` | won per contract, finite | the start of month 0, before month 0's crediting | the 계약자적립액 (*gyeyakja jeongnimaek*, account value): history, credited at the rates declared since inception; 0 or more, within a cent, on the inheritance and certain shapes, and any finite number on the life shape, whose fund runs negative by design; blank on a contract not yet in payment, whose fund opens at the issue value |
| `annuity_pp_init` | won a month, above 0 | commencement | the 연금월액 (*yeongeum wolaek*, monthly annuity) the 종신연금형 (*jongsin yeongeum-hyeong*, life shape) struck at commencement, on the mortality table and the declared rate then in force, which a contract in payment keeps through a table revision; present on a life contract in payment alone, and blank on every other point, whose strike, if any, is its inception's event at the valuation date's tables |

The model reads every column of `model_point_table_sec.csv` but four, `policy_id` and
the three that record where the generator took each shipped row from, `row_kind`,
`source_policy_id` and `source_mth`: no cell or check reads them, and an administration
extract need not carry the generator's three. `run_sec.py`'s report reads those three where
the table has `row_kind`, to name the row of `Immediate_KR_S`'s table each point was taken
from, and leaves that out where the table has none; a table with `row_kind` but without
either of the other two meets `KeyError` there. The report names each point by its
`policy_id`, and meets `KeyError` on a table without the column.

`pols_if` is not a count of contracts. It is `Immediate_KR_S`'s obligation measure, the
contracts with a payment obligation still open at the start of the month, on the count:
`pols_if(t) = pols_if_at(t, BEF_DECR) × obligation_if(t)`, where `obligation_if(t)` is,
per contract, `max(l(t), 1{d(t) < 12g})` on the life shape, `σ(t)` on the certain shape
and `l(t) σ(t)` on the inheritance shape, `l` the survival, `σ` the persistency and `g` the
guarantee in years (KRLIB-SEC-PLAN.md §9 item 15). The registry marks the model
`obligation_pols_if`, which the conventions confine to it, as uslib confines
`closing_pols_if`, and the rule that `pols_if` is the `BEF_DECR` count does not apply.

Two of the contract's terms are read after inception from the charge table as the valuation
date has it, not as the contract's own issue had it, and are recorded rather than carried as
columns (KRLIB-SEC-PLAN.md §6.10, *Decided* 6): the 사망보험금's (*samang boheomgeum*, death
benefit's) share of the single premium, `db_rate()`, and the annuity-period charge,
`annuity_charge_rate()`, 0.80% of each payment. Every committed point was issued on the
shipped charges; a block holding contracts issued on other terms needs the two per point.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault, by 19 rules in turn, the first that fails raising: a table
without one of the columns a formula or a check reads, `point_id` among them; a
`point_id` twice; a count that is not a number, zero or more; a `duration_mth` that is not
a whole number of months below `2**53` in size, or that buys a contract more than
`future_horizon_mth` months after the valuation date, a horizon itself refused unless it
is a whole number of months, 0 or more; a payout shape, a sex or a retention basis it does
not know, on every point, where `Immediate_KR_S` reads the retention basis on the
inheritance shape alone; an issue age or a term that is not a whole number below `2**53`
in size, which `Immediate_KR_S` truncates with `int`; a single premium that is not a
number above 0; a term the contract does not write (`product-spec.md`): a 연금지급기간
(*yeongeum jigeup gigan*, payment term) of 5, 10, 15, 20 or 30 years on the certain shape,
a 보험기간 (*boheom gigan*, benefit term) of 10, 15, 20 or 30 years on the inheritance
shape, and a guarantee of 5 years or more on the life shape, each held to its menu as a
code is to its set; a surrender rate that is not a probability, or one on the life shape,
which `Immediate_KR_S` never reads (§6.10, *Decided* 8); a survival or a persistency that
is not a probability, a persistency below 1 on the life shape, and either below 1 on a
contract not yet in payment; a contract in payment that owes nothing after the valuation
date, its annuitant dead past the guarantee, or on the inheritance shape dead or
surrendered, or on the certain shape surrendered, whose last payment was made before it; a
fund in payment that is not a finite number, or below 0 by more than a cent on the
inheritance and certain shapes, or present on a contract not yet in payment; and a strike
that is not a number above 0 on a life contract in payment, or present on any other point.
Each assumption table is checked before a value of it is read, in the cell the projection
asks first: a key that is not whole, gapped or repeated, a code no point holds, a band of
the crediting table out of order, and a value that is blank, text, infinite or outside its
range, a mortality rate past 1 and charges that leave no fund at inception among them,
each named with its lines; and a read past the mortality table's ages, a crediting basis
the table lacks and a policy year past a basis's bands are refused naming the point.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4): a contract bound on an age,
  `issue_age_min`, `issue_age_max` or `omega_age_max`, which only refusals read, not a
  finite number, at NaN bounding nothing and at an infinity bounding nothing or its
  refusal's `int()` raising `OverflowError` in place of the message, or not a whole number;
  `prem_pp_min` or `prem_pp_max` not a finite number; `omega_age`, the limiting age the
  life frame runs to, not a finite whole number, at which `Immediate_KR_S`'s `range`
  raised `TypeError`, or above `omega_age_max`, 110, the oldest the contract is projected
  to; and `roll_fwd_tol` or `val_tol` not finite, at infinity passing every check and at
  NaN or minus infinity failing each, every check reading `proj_len()` first. `Data`
  refuses `future_horizon_mth` not finite the same way, and not a whole number of months;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 45 to 80, and a single premium outside `prem_pp_min` to `prem_pp_max`,
  ₩10,000,000 to ₩5,000,000,000 (`product-spec.md`), which `Immediate_KR_S` projects
  without a word; and a guarantee or a term that runs past the limiting age, `annuity_term
  > omega_age − age_at_entry + 1`, whose frame would read the mortality table past its last
  age, where `Immediate_KR_S` raises `KeyError`;
- a point whose frame ended at or before the valuation date.

No Reference of the model is left that a point reads and no point refuses: the model has
no expense, no inflation and no switch held in a Reference, its charges and its rates
being the tables'.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`Immediate_KR_S` and its table by `tests/kr_sec_support.py`, from the `Immediate_KR_SEC`
entry in its `SEC_SPECS`, and the tests regenerate it and compare, so an edit to an
`Immediate_KR_S` row reaches it or fails the suite. In the source repository,
`python tools/gen_sec_points.py Immediate_KR_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | bought at `t = 0`: `Immediate_KR_S`'s worked example, its three shapes, both retention bases, both crediting bases and the premium's floor and ceiling |
| 11 | derived | S point 1 at S month 14 | the anchor early in its guarantee, its strike of ₩403,369.60 carried |
| 12 | derived | S point 1 at S month 119 | the anchor in its guarantee's last month: the cohort dead inside it exits at `t = 0` |
| 13 | derived | S point 1 at S month 120 | the anchor at its guarantee's end: the payment weight turns to survival |
| 14 | derived | S point 1 at S month 330 | the anchor's fund below 0, which it carries |
| 15 | derived | S point 1 at S month 611 | the anchor in its last month, at the limiting age: a one-row frame |
| 16 | derived | S point 3 at S month 240 | the 20-year guarantee at its end |
| 17 | derived | S point 5 at S month 360 | female 80 entering the limiting age's year, its fund far below 0 |
| 18 | derived | S point 6 at S month 13 | the 상속연금형 (*sangsok yeongeum-hyeong*, inheritance shape) as designed, off an anniversary, every state column below 1 |
| 19 | derived | S point 6 at S month 108 | its final policy year, the surrender suppressed |
| 20 | derived | S point 6 at S month 119 | its last month: the 만기보험금 at `t = 0` |
| 21 | derived | S point 7 at S month 60 | the inheritance shape as ordered, its fund standing |
| 22 | derived | S point 8 at S month 60 | the female inheritance shape on the floor-only basis at the floor's first step |
| 23 | derived | S point 8 at S month 121 | a month past the floor's second step |
| 24 | derived | S point 9 at S month 60 | the 확정기간연금형 (*hwakjeong-gigan yeongeum-hyeong*, certain shape) mid-term |
| 25 | derived | S point 9 at S month 119 | its last instalment at `t = 0` |
| 26 | derived | S point 10 at S month 120 | the 30-year certain shape without surrender |
| 27 | future | S point 4, 120 months on | the life shape from 45 at the horizon: the longest frame, 912 months |
| 28 | future | S point 6, 13 months on | the inheritance shape, bought at `t = 13` |
| 29 | future | S point 9, 13 months on | the certain shape, bought at `t = 13` |

A derived row's `policy_count` is the count `Immediate_KR_S` carries, its
`pols_if_init`, never decremented, and its state what S carries into that month per
contract: its survival `lives_if(d)` and persistency `surr_if(d)` over its count, its fund
`av_pp(d)` and, on the life shape, its strike `annuity_pp(d)`; so the row continues the S
projection from there. Point 11 opens with a survival of 0.995855, a fund of ₩93,596,996
and the strike of ₩403,369.60. Its `policy_id` is the S row's with the month appended,
`IA-000001-M14`, and a future row's carries the months to purchase, `IA-000006-F13`. Row
`t` of a generated point is month `t + source_mth` of its S point.

## Counts and timings

`policy_count()` is the contracts the point stands for, `Immediate_KR_S`'s `pols_if_init`
renamed, and the count is `SPIA_US_SEC`'s chassis: it is never decremented, and every flow
is the count times `Immediate_KR_S`'s probabilities per contract. `pols_if_init()` is the
count in payment at the valuation date: `policy_count` for a point already in payment, 0
for any other. `pols_new_biz(t)` is `policy_count` in the month of sale, the month with
`duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` takes two timings:

- `BEF_NB`, the contracts carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and `policy_count()` after
  it, a closed form; 0 outside the frame;
- `BEF_DECR`, that count plus `pols_new_biz(t)`, the count that weights every cash flow of
  month `t`.

Any other timing raises. The survival `lives_if(t)`, the persistency `surr_if(t)` and the
fund `av_pp(t)` are chains of their own, each one cell a month, based at `t_entry()` on
the opening state, 0 before it. On a model just read, a cold `net_cf` in the last month
runs 7 cells deeper than one a month on the life shape, 798 deep at the longest frame,
from issue age 45 to the limiting age, bought now or 120 months on, and 11 on the other
two, 370 deep at their longest terms of 30 years. The count opens once: `Immediate_KR_S`
opens both its survival and its persistency at its count, so that each product of the two
meets the count squared, which every shipped count of 1 hides (KRLIB-SEC-PLAN.md §6.10,
*Decided* 7); here the two are per contract, and the count enters once.

The obligations roll forward as

```
pols_if(t) − pols_exit(t) = pols_if_at(t, BEF_DECR) × obligation_if(t + 1)
```

at every `t` of every frame, `pols_exit(t)` the obligations ending in the month: on the
certain shape the surrenders; on the inheritance shape the deaths and the surrenders; and
on the life shape nothing inside the guarantee but in its last month, when the cohort dead
inside it exits at once, and the deaths after it. The left side's carried count is not
`pols_if(t + 1)`, which holds the next month's new business on a point bought then.

The frame is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Immediate_KR_S`'s own
frame from inception on the policy clock, and outside it, before inception and from the
frame's end on, every flow is zero. No cell reads a rate there, and no table is read at an
attained age or a policy year the contract does not have: the rates, the retention, the
annuity, the decrements and the payment weight are zero outside the frame, before any
table or rate is read. The cells on the books, the survival, the persistency, the fund and
the obligation, answer at the frame's closing time, `t = proj_len()`, which the
roll-forward and the maturity read.

The pricing at inception, the life annuity's factor, its survival and its discount, and the
inheritance shape's retention shortfall, are keyed by the policy month or the policy year
from inception, `lives_if_pm(k)`, `disc_factor(k)`, `crediting_rate_py(y)`, so that the
strike of a contract bought at the valuation date or later is the same at whatever month
of the valuation clock its inception falls, and reads no cell of the projection. A
contract in payment never asks them: its strike is the column it carries, and the inception
identity's residual, `check_annuity_basis_resid()`, is 0.0 on it, the exchange having
closed before the valuation date, where look-back stops (§6.10, *Decided* 2).

The checks whose residuals weigh the count scale their tolerances by it,
`max(policy_count(), 1)`: the obligations' roll-forward, the payment weight's and the cash
flow statement's, the last at `val_tol` times the single premium. A residual is rounding on
that many contracts. The checks of a probability or an amount per contract keep
`Immediate_KR_S`'s tolerances. At one contract or fewer the tolerances are
`Immediate_KR_S`'s.

## Departures from Immediate_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read of a schedule at a month passed as `t` is a read keyed by the policy year or at the
policy month, and each recursion opens at `t_entry()` from the opening state. Nineteen
cells are new with running in force, and five References; none of `Immediate_KR_S`'s went
with it, and the C step dropped one, `charge_basis()`, whose shape the charges are now
read by (*The compiled model*). The twin identity compares every cell the two share on
the twins of `Immediate_KR_S`'s points, and a cell of `Immediate_KR_S`'s that this model
lacked would fail it, but `charge_basis()`, which the spec exempts by name.

| Cells | `Immediate_KR_S` | `Immediate_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`, `proj_years`; `end_mth`, new | `12 N_y` from inception | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, past the frame, and on a Reference outside its domain | The frame starts at the valuation date |
| `pols_if_init`; `policy_count`, `pols_if_at`, `pols_new_biz`, new | the column's count, opening the survival and the persistency | the count in payment, 0 unless in payment; the count carried, `BEF_NB` and `BEF_DECR`, never decremented | Contracts in payment open the count; new business joins it in its month of sale, once |
| `pols_if`; `obligation_if`, new | the obligation measure on the count squared where survival meets persistency | `pols_if_at(t, BEF_DECR) × obligation_if(t)`, the obligation per contract on the count | `obligation_pols_if` (§9 item 15); S's squared count left in S (§6.10, *Decided* 7) |
| `lives_if`, `surr_if`; `lives_if_init`, `surr_if_init`, new | from the count at `t = 0` | from the opening state per contract at `t_entry()`, 0 before it | The survival and the persistency carried in |
| `av_pp`, `av_pp_init`; `av_pp_issue`, new | from the issue value at `t = 0`, `av_pp_init()` the issue value | from `av_pp_init()` at `t_entry()`, the fund carried in payment, `av_pp_issue()` on new business | The fund is history (§6.10, *Decided* 3, the issue value renamed as `PA_UK_SEC` renames it) |
| `annuity_pp`; `annuity_pp_init`, new | the life strike recomputed from today's tables | the strike carried on a life contract in payment; struck at the valuation date's tables at inception | The strike is history (K14) |
| `annuity_factor`, `pricing_factor`, `disc_factor`; `lives_if_pm`, `mort_rate_mth_pm`, `crediting_rate_py`, `crediting_rate_mth_py`, `min_guar_rate_py`, new | keyed by months passed as `t`, through the projection's survival and crediting | keyed by the policy month or year from inception, one cell a month from inception | The pricing reads no month of the valuation clock |
| `min_guar_rate`, `crediting_rate`, `crediting_rate_mth`, `mort_rate`, `mort_rate_mth`; `mort_rate_at_age`, new | read at `t`; a band or an age the table lacks a `ValueError` naming no point or a `KeyError` | the policy year's or the policy month's, 0 outside the frame; a basis, a band or an age the tables lack refused naming the point | The schedules run on the policy clock |
| `lapse_rate`, `retention_pp`, `pols_death`, `pols_lapse`, `pols_exit`, `payment_factor`, `claims` | the final year, the guarantee, the term's months left and the maturity at `t` | at `duration_mth(t)`; 0 outside the frame, before any rate is read | Each event is a policy month |
| `premiums`, `commissions`, `expenses` | on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)` | A contract in payment bears none, one bought later bears them in its month of sale |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t, BEF_DECR) × obligation_if(t + 1)` | The next month's new business is no part of month `t`'s movement |
| `check_lives_roll_fwd_resid`, `check_av_roll_fwd_resid` | rebuilt from the count or the issue value at `t = 0` | rebuilt from the opening state at `t_entry()`; 0 before it | No month before the books open is read |
| `check_surr_value` | over the frame from `t = 0` | from `t_entry()` | No month before the books open is read, and no rate before inception |
| `check_annuity_basis_resid` | the identity at inception | the same on a point bought at or after the valuation date; 0.0 on a point in payment | The exchange closed before the valuation date (§6.10, *Decided* 2) |
| `check_net_cf_resid` | raises at `t = proj_len()`, a row `result_cf()` lacks | 0 at and past `proj_len()` | Every cell of `t` answers in the month after the frame |
| `check_pols_roll_fwd`, `check_payment_factor`, `check_net_cf` | `roll_fwd_tol` and `val_tol` absolute | the same times `max(policy_count(), 1)` | The residuals are rounding on that many contracts |
| every `check_*` | — | reads `proj_len()` first | No check answers on a point the frame refuses |
| `result_cf` | `range(proj_len())` from inception | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rate 0 outside the frame | The contracts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

`Immediate_KR_S`'s own defects are left in it (§6.10, *S's own defects met*): its squared
count, which every shipped count of 1 hides; a surrender rate on the life shape, which it
never reads; and the states and the bounds the contract does not write, which it
projects. Here each is refused or does not arise. The life annuity factor raises
`Immediate_KR_S`'s own `ValueError` off the life shape, where no formula reads it.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (KRLIB-SEC-PLAN.md KR2, M16).
Compiling changed how each cell reads its inputs and spells its codes, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-10 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points and on the full splice grid, 3,528,764 of
them, was this one's, bit for bit, when the change was made, but the strike carried on the
174 rows where it is blank, `annuity_pp_init()`, which was NaN and is 0.0 beside a flag
that says it is blank, and which no formula reads there. The two engine cells, whose
formulas this one writes out where it reads them (below), give the in-force model's
67,028 values at its arguments.
Cell by cell, at every argument a full modelx sweep evaluates, the compiled model computes
what modelx computes, bit for bit, on the committed points, on the points of the splice
grid, which take the branches they do not, at the contract's longest frames and its
oldest attained age, on a crediting basis of 0%, on points counting no contract and on
keys written as floats. The compile tests hold it so on x86-64, and to 1e-12 relative
elsewhere, where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py immediate_annuity                     # in place, beside the model
python build_sec_cy.py immediate_annuity --out /tmp/annuity  # elsewhere, with the CSVs
```

The tool exports the model to `Immediate_KR_SEC_nomx/`, the Python package modelx's
`export` writes, which runs without modelx. It copies the CSVs beside the export when it
builds anywhere but here, because the package reads the CSVs of the directory that holds
it. It then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `Immediate_KR_SEC_nomx_cy/`, whose spaces are C
extension types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/immediate_annuity")    # the directory holding the build
from Immediate_KR_SEC_nomx_cy import mx_model as model
model.Projection[10].result_cf()                   # point 11, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`omega_age` say, leaves every value computed before as it was, in the base `Projection`
and in every ItemSpace made before, and only an ItemSpace made afterwards computes with
it. Set every Reference on a model just imported, before anything is computed, where
modelx would recompute; a test holds the compiled model to this.

A build takes two to three minutes with gcc, 122 s and 183 s here beside other agents' work
at a 1-minute load of 3 to 7, and needs modelx-cython, which needs a C compiler, so the
models do not require it: `pip install modelx-cython`, or `pip install -r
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
taught first (USLIB-SEC-PLAN.md R1 to R17), and uslib's `SPIA_US_SEC`, uklib's
`PA_UK_SEC` and krlib's `Term_KR_SEC` after it:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[10]` is point 11, and `point_id()` returns the
  label, which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `annuity_term()` is `int(data.annuity_term()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The four columns of opening state are
  vectors too.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the payout shape into the row of the
  charge table it selects, `shape_code`, life 0, inheritance 1 and certain 2, which the
  flags `is_life()`, `is_inheritance()` and `is_certain()` read; the sex into the row of
  the mortality table, `sex_code`, M 0 and F 1; the retention basis into the flag
  `is_as_ordered`; and the crediting basis into its number in the crediting table,
  `basis_code`, the bases numbered in the sorted order of their `basis_id`, −1 where the
  table has none. The strike carried, blank on every point but a life contract in
  payment, is a value, 0.0 where blank, beside a 0/1 flag, `has_annuity_pp_init`, which
  the life annuity reads, so that no formula tests for NaN; and the fund carried, blank on
  a contract not yet in payment, is 0.0 there, where no formula reads it. Each decodes as
  `Immediate_KR_S` reads the column, which a test holds on every value a column can hold,
  and what it cannot hold it refuses (below). `Immediate_KR_S`'s `charge_basis()`, the
  shape a charge was keyed by, is gone: the shape's row is the code itself.
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from the table's first age, `mort_age_first`, so that the index is
  the age less the first, 71 wide as shipped, ages 40 to 110: sized by the table's own
  ages, which `Data` holds to one row an age, it pads nothing below the first, so that a
  table moved whole to far ages is no wider (JPLIB-SEC-PLAN.md §4, *Decided at the review
  of M8*, which KRLIB-SEC-PLAN.md §4 carries). The charge table's seven rates are seven
  vectors by the shape's row. The crediting table's declared rate is a vector by basis,
  `decl_rate`, the first line's, as `Immediate_KR_S` reads it; and its 최저보증이율 bands
  are held line by line, each band's basis, its first and last policy years and its floor
  a vector beside their count, `band_count`, which `min_guar_rate_py(y)` scans as
  `Immediate_KR_S`'s `iterrows` does, so that no array is sized by a year the file
  writes, 999 among them (§4, *Decided at the review of M8*). The one cell that reads
  each table checks its key first, naming the point: `mort_rate_at_age` either side of
  the mortality table, `decl_rate` a basis the crediting table lacks, and
  `min_guar_rate_py` a policy year past a basis's bands. Compiled cells hold no text, so
  the crediting table's two refusals say "its crediting_basis" where the in-force model's
  printed the basis, which the point's row holds.
- **Codes.** A timing or a kind, which `Immediate_KR_S` spells as text, is an int Reference
  named as the text: `BEF_NB = 0` and `BEF_DECR = 1`, in the order of their instants
  within the month, and `DEATH = 0`, `LAPSE = 1` and `MATURITY = 2`, in `result_cf()`'s
  order. A call reads as before, less the quotes: `pols_if_at(t, BEF_DECR)`. A string
  argument would give the cell a dictionary for a cache, where a code indexes a C array,
  so codes are numbered from 0 without a gap. Their three kinds set the width of
  `claims`' cache, and so of `pols_if_at`'s, whose two timings leave the code 2 inside the
  width, a timing it refuses (below). `net_cf` keeps `Immediate_KR_S`'s expression, its
  three claims added in `result_cf()`'s order, and the cash flow statement's residual is
  rebuilt from the same cells, where the in-force model read them out of `result_cf()`.
- **The sums, written out.** `Immediate_KR_S` sums two quantities with `sum` over a
  generator, which a compiled cell would run as a Python object: the life annuity's
  factor, `annuity_factor()`, the survival and the discount over up to 792 policy months,
  and the inception identity's present value, `check_annuity_basis_resid()`, the annuity
  priced over the same months. Each adds the same terms in the same order in a loop
  compensated as `sum` compensates floats from Python 3.12, Neumaier's improvement of
  Kahan's summation, and returns `Immediate_KR_S`'s number to the last bit, which a test
  holds by `float.hex` on every twin, on every shape and on the splice grid's variants.
  On Python 3.11, whose `sum` adds left to right, `Immediate_KR_S`'s factor parts from
  this one in its last bits on the five life twins, and with it the annuity struck from
  it, the flows it pays and the fund it is paid from, by at most 1.2e-12 relative; and the
  two residuals that are roundings about zero, the fund's roll-forward and the identity's,
  part by at most 3.0e-15 and 2.8e-15 of the twin's premium. The twin identity compares
  those two there at a tenth of their checks' tolerance on the twin, 1e-13 of the premium;
  no other cell moves at 1e-9, and the bit tests skip there, naming Python 3.11.
- **The limiting age, a float.** `omega_age` is a parameter the projection computes with,
  the end of the life frame, where the contract's bounds, `issue_age_min`,
  `issue_age_max` and `omega_age_max`, are read by `proj_len()`'s refusals alone. So it
  ships as 110.0, a C `double` compiled, and a limiting age that is not a whole number,
  109.5, is held as set and refused in both engines, the message printing it as the float
  it is, where an int Reference would hold 109.5 as 109 compiled and project on that age
  without a word (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*).
- **No Python call kept** but one. No formula outside the reporting cells calls a Python
  builtin outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and
  `range`, which Cython turns into C on C numbers, and every `int` but one is of a C
  integer, an element of an int64 vector or an int Reference. The one is `int(omega_age)`,
  a double, in `proj_years()` and in `proj_len()`'s check of a term against the limiting
  age: compiled, a Python int converted back to a C integer, once a point, each cell being
  cached.
- **The engine cells, written out.** `Immediate_KR_S` reads the certain annuity's present
  value, `annuity_factor_certain(m, i)`, and the accumulation's, `accum_factor(m, i)`, at a
  float rate, and a cell keyed by a float compiles with a dictionary for a cache
  (USLIB-SEC-PLAN.md R14). So each formula is written out where it is read, in
  `annuity_pp`, `retention_pp` and the fund's roll-forward residual, in its own order of
  operations, and the two cells stay for `Immediate_KR_S`'s tests and the twin identity,
  called by no compiled formula, which the registry names as engine cells.
- **Powers past the largest float, checked.** Python's float power raises `OverflowError`
  past the largest float where C's `pow` gives an infinity, so each power an accepted input
  can push there calls Python's own power where its value is infinite from a finite base,
  and raises the platform's message in both engines, as `Immediate_KR_S` raises it
  (uslib's *Record — M22* form): the life annuity's discount, `v^(k+1)`, the certain
  annuity's `(1 + j)^(−m)` and the retention's accumulation `(1 + j)^m`, and in the
  fund's roll-forward residual its life branch's closed form `(1 + j0)^n` and its certain
  and inheritance branches' own discounts and accumulation, which a point in payment
  reaches first (*What it refuses*, below). From a base that is not finite, the power
  carries the infinity or the NaN on in both engines, as Python's does.
- **No zero divisor.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. No
  input the frame accepts brings a divisor of this model to 0: the monthly crediting
  rate's base, `1 + j`, is the twelfth root of an annual base above 0, about 0.05 at the
  least, the crediting table refusing a rate at or below −1; a monthly rate other than 0
  is a whole number of ulps of 1, so that the certain annuity and the accumulation, each
  divided by it, are never 0 above it; and the life factor holds its first month's
  discount, above 0 at any finite rate. The rate-0 branches divide by nothing.
- **`max`'s arguments in order.** Cython's `max` of two C numbers evaluates its last
  argument first, where Python's evaluates its first. Where both are cells that can
  refuse, the crediting rate's declared rate and floor, on a point whose basis the table
  lacks, each is read into a local first, in `Immediate_KR_S`'s order, so that both
  engines name the declared rate's refusal; `proj_years()` reads its term and the
  limiting age the same way.
- **Reporting cells stay Python.** `model_point()`, the label accessors `shape()`, `sex()`,
  `retention_basis()` and `crediting_basis()`, and the two reports return a table row,
  text and DataFrames, for a reader, for `run_sec.py` and for the comparison with
  `Immediate_KR_S`. No other cell calls them, so they cost the projection nothing. The
  first three labels validate their column, as `Immediate_KR_S`'s do, so each returns
  text or raises, and compiles to `str`; `crediting_basis()`, a raw key, is declared
  `object` in `spec_sec.py`. The eleven checks compile to C, each a `bint`.

The `Data` docstring lists its 32 vectors, arrays, extents and counts, each with the
column or file it comes from. The eight readers stay Python, returning DataFrames and a
path, and no `Projection` cell but `model_point()` reads them. Every other cell of
`Projection`, 99 of its 108, returns a C `bint`, `long long` or `double`, and
caches a single value, or a C array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 914 by `t`, of `double`, `long long` or `bint` | the 40 cells of `t` alone: every count, probability, rate, amount and cash flow; the policy clock, its year and the attained age; the checks' residuals; and the flag `is_active` |
| a C array of 914 by 3 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 793 by policy month | `mort_rate_mth_pm(k)`, `lives_if_pm(k)`, `pricing_factor(k)` and `disc_factor(k)`, the pricing at inception |
| a C array of 67 by policy year | `min_guar_rate_py(y)`, `crediting_rate_py(y)` and `crediting_rate_mth_py(y)` |
| a C array of 111 by attained age | `mort_rate_at_age(x)` |
| one `bint`, `long long` or `double` | the 49 other cells without a parameter: the point's numbers, codes, flags and opening state, the charges and the declared rate, the ends of its frame, the issue value, the 만기보험금, the life factor, the dispute's shortfall, the identity's residual, and the eleven checks |
| a dictionary, by a month count and a rate | the two engine cells, `annuity_factor_certain(m, i)` and `accum_factor(m, i)`, which no compiled cell calls |
| a Python object, or `str` | the seven reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary but the two engine
cells'.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell
the run never calls compiles as a Python object. So `sample_sec.py` runs the two reports
and the eleven checks on every committed point, and then the cells no report reaches:
`model_point()` and the four label accessors, which only a reader asks for; `point_id()`,
which only a refusal names; the statement cells no report reads, `annuity_pp_annual`,
`claims_death`, `claims_lapse` and `claims_maturity`; `age` and `mort_rate`, which the
monthly rate reads by the policy month instead; `min_guar_rate`, which the crediting rate
reads by the policy year instead, each in every month of the frame and the month after
it; and the two engine cells at a month count and a monthly rate. It runs the committed
points alone: the export reads the CSVs of the directory the build is made in, which in
place is the product directory. The committed points leave branches untaken: a declared
rate of 0, which takes the certain annuity's and the retention's rate-0 branch, and a
power past the largest float. That still types every cell, because every branch of a cell
returns the one type its others return, a count or an amount a float in every branch,
`0.0` or `False` outside cover, and on points that take those branches the compiled model
computes modelx's numbers (above). The sample also raises the recursion limit, which
modelx raises and its export does not (*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and
in the month after it, `t = proj_len()`, which the roll-forward reads and the compile
tests' full sweep evaluates every monthly cell at; plus one because the index starts at
0, and no more but the two 2-D caches, which take `t`'s outer size, one row past their
own largest argument; a test holds each size to the spec's own derivation:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 914 | 913. The longest frame is the life shape from `issue_age_min`, 45, to the limiting age, `omega_age_max`, 110, 66 years; bought 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, its frame is 12 × 66 + 120 = 912 months, `t = 0 … 911`, and the month after, 912, whose roll-forward residual reads the obligation at its end, 913 |
| `t`, `timing`; `t`, `kind` | 914 by 3 | 912, by the two timings and by the three kinds: no formula reads the count by timing or the claims by kind past the frame's closing time, `t = proj_len()`, where the roll-forward and the compile tests' full sweep ask them. The two take `t`'s outer size all the same, one row past that, so that every cache of `t` is one size, derived once, and only the compiled refusal test reads their last row, 913, asking `pols_if_at(913, 2)` there. Every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2). So the timing 2, inside the width, is a code `pols_if_at` refuses, in either engine |
| `k` | 793 | 792: the pricing's policy month from inception, the survival and the discount at the end of the longest frame from inception, 12 × 66 months |
| `y` | 67 | 66: the policy year, the floor's and the crediting rate's, up to the 66th of the longest frame |
| `x` | 111 | 110: the attained age, up to the limiting age, `omega_age_max` |

`proj_len()` refuses an issue age outside `issue_age_min` to `issue_age_max`, a limiting
age above `omega_age_max` and a term past the limiting age, in modelx as compiled, and
`Data` a term off the menus and a point bought more than `future_horizon_mth` months
ahead, so no report on a point the model projects runs past these caches. Those
References, the menus and the horizon are the contract the sizes are derived from. Lower
`issue_age_min`, raise `omega_age_max`, widen the menus or lengthen the horizon, and a
report runs past the caches in the compiled model alone: an argument past its size raises
`IndexError`, naming nothing, where modelx projects. Each needs the sizes derived again,
as `spec_sec.py` derives them, and a rebuild; a longer horizon, `t` raised to
12 × 66 + the horizon + 2.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `b` in `min_guar_rate_py(y)`, stays a Python object, though the
cell is typed `double`; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of every
decrement here, and `(1 + r)^(1/12) − 1`, the monthly crediting rate, are complex
powers, which gcc computes with `cpow` rather than `pow`, and their last bits can differ
from Python's; and gcc fuses a multiply and an add where the target has the instruction,
one rounding where Python rounds twice. The tool's docstring has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the
measurements that put each there. With all four, every compiled value here agrees with
modelx bit for bit. The compile tests hold each directive in the module's first line, and
a static test holds the tool's line to the two and no other: `cdivision=True` would make
`//` on C integers truncate where Python floors, which only a full sweep would meet,
through the policy year of a point bought later, before inception, and
`boundscheck=False` or `wraparound=False` would change what an `idx` outside the table
reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of
543,736 bytes, the type's basic size, which holds every cell's cache, and
deleting it, `del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in
reference cycles, and only Python's cyclic collector frees it. That is why `run_sec.py
--block` collects after each release, in its frame pass and in its projections (*Run
it*, above), and a test runs the compiled runner on the committed points and finds no
ItemSpace but the base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no
limit raised. What it needs is stack. The deepest call the contract allows is in the last
month of the longest frame, the life shape from 45 to the limiting age, 792 months, now
or 120 months on: the fund's chain, `av_pp`, called cold there, runs back to
`t_entry()`, one cell a month, and so do the survival's, the persistency's and `net_cf`'s
over them; the pricing's survival and discount run from the end of the frame from
inception back to inception, one cell a policy month. Compiled with gcc, the fund's
chain, `av_pp` called cold in the last month or at the frame's closing time, and
`check_av_terminal()`, which reads it there, each need between 144 and 152 KiB: each ran
on a thread of 152 KiB and not of 144. `net_cf`, the survival and the persistency each
ran on 144 and not on 136, and the pricing's survival and discount on 136 and not on
128; the 30-year inheritance and certain shapes' heads ran on 112, the bracket's floor. A
test runs every chain head of every shape at the longest frame in a thread of 1 MiB, the
stack Windows gives a program's main thread unless the program is linked for more, and
again on the main thread, which is where `run_sec.py --cython` runs. MSVC's frames may be
larger than gcc's, and the `cython_kr` CI job, which runs the test on Windows too, is the
check on them. The export recurses in Python instead: the deepest cold call there,
`check_av_terminal()` reading the fund at the frame's end, needs a recursion limit of
1,620, the fund itself 1,618 and the discount 1,616, and the reports and checks, which run
in ascending `t`, need 128, so `sample_sec.py` sets 7,000.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table, each assumption table a reader cannot read, each point the
frame refuses, each Reference refused, a key read beyond a table, either side, and what the
vectors cannot hold, in a cell typed `long long` or `double` as in a Python one, each
naming its point's label on an extract whose labels are no row's position plus one.

A message prints each Reference as the compiled model holds it: a rate, an amount, a
tolerance and the limiting age as a float, and an age bound as an int. Each bound,
`issue_age_min`, `issue_age_max`, `omega_age_max` and `Data`'s `future_horizon_mth`, is an
int, a C `long long` compiled. modelx refuses one not finite by name on every point, and
one not whole too, the horizon in `Data`; the compiled model raises as NaN or an infinity
is set, naming nothing, before anything computes, and truncates a float as it is set:
`issue_age_min` 45.5 runs compiled as 45, which modelx refuses by name, and the horizon
119.5 as 119 and −0.5 as 0, which `Data` refuses as not a whole number of months. A test
holds what the compiled model does as each is set. No formula but the refusals reads a
bound, so it changes no number of a point both engines accept. So set each bound as a
whole number.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; an issue
  age, a term or a duration that is not a whole number, or is `2**53` or more in size,
  which an int64 vector cannot hold whole and numpy would cast without a word; and, as
  since the in-force step, a code that names no payout shape, sex or retention basis. A key
  written as a float, an age `60.0`, is read by its value, as `Immediate_KR_S`'s lookups
  match it, and an assumption table's key `2**53` or more in size is refused, naming the
  file, the column and its lines.
- A key beyond a table, by the one cell that reads it, where `Immediate_KR_S`'s lookup
  raised `KeyError` or named no point: `point_id 5: mort_table.csv has no rate at attained
  age 110`, from `mort_rate_at_age(110)` on point 5, the table cut at 109, and the same
  below the table; a crediting basis the table lacks, from `decl_rate()`, and a policy year
  past a basis's bands, from `min_guar_rate_py(y)`, each naming the point.
- A power past the largest float, by the cell whose power it is, in Python's words
  (above). Only an input far outside the product reaches one. Over the longest frames, 66
  years on the life shape and 30 on the others, a power passes the largest float from a
  crediting rate about 2.1e-5 above −1 a year in the life annuity's discount, 5.3e-11
  above −1 in the certain annuity's, 1.9e10 a year in the inheritance shape's
  accumulation and 4.7e4 a year in the life fund's closed form. A test reaches each at a
  rate past that: −0.9999999 a year over the anchor's 612-month frame, −0.99999999999
  over a 30-year certain term, 1e31 a year over a 10-year inheritance term and 1e7 a year
  over the anchor's frame. On a point in payment the fund's roll-forward residual meets
  the certain annuity's or the accumulation's power first, before any annuity is struck:
  its check asks it at `t = 1`, and it raises there the error the annuity would raise one
  call later.
- A timing or a kind no cell takes, by the cell, as `Immediate_KR_S`'s are: `invalid
  timing`, and `unknown claim kind: 3`.

An argument outside a cache raises `IndexError` in the compiled model alone:
`net_cf(914)` or `net_cf(-1)`, which modelx answers with 0, the month being outside the
frame; `pols_if_at(t, 3)` and `claims(t, 3)`, which modelx refuses as a timing and a kind
it does not take; `lives_if_pm(793)` and `mort_rate_mth_pm(793)`, which modelx refuses by
the age the mortality table lacks, and `disc_factor(793)`, which it computes;
`min_guar_rate_py(67)`, `crediting_rate_py(67)` and `crediting_rate_mth_py(67)`, which it
computes, the last band holding to the end; and `mort_rate_at_age(111)`, which it refuses
by name. So do the cells inside their caches that read past another's: the count's
roll-forward residual in the `t` cache's last month, 913, which reads the obligation at
914 and which modelx answers with 0; and on a point whose frame from inception ends before
792 months, the anchor's 612, the pricing's survival, its weight and the monthly mortality
at the `k` cache's last month, which read the mortality table past the `x` cache and which
modelx refuses by the first age past the table. An `idx` past the last row is refused in both, with an `IndexError` at the first
read of a vector, and `Projection[-1]` reads every vector at its last element in both, so
it is the table's last point, under that point's own `point_id()`; the compiled refusal
test holds both against modelx.

### Speed

`python tools/bench_sec_cy.py krlib/immediate_annuity` builds the model into a temporary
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
| compiled | 6,003 | 0.133 ms (0.130–0.138) | 0.609 ms (0.548–0.673) | 86–87 MB |
| export | 609 | 1.60 ms (1.41–1.76) | 2.12 ms (2.12–2.23) | 86–87 MB |
| modelx | 145 | 48.3 ms (47.9–51.0) | 62.0 ms (55.4–63.4) | 115–116 MB |

On `net_cf` the compiled model runs 12.3 times its export (10.7 to 12.8 over the three), and
on `result_cf`, where building the DataFrame takes about four fifths of its time, 3.5 times
(3.2 to 4.1); it runs 369 times modelx on `net_cf` (364 to 370) and 94.2 on `result_cf`
(91.0 to 113). uslib's `SPIA_US_SEC`, timed the same way on its own points, ran 9.5 and 6.4
times its export, and `Term_KR_SEC` 13.5 and 6.3. The release keeps a block flat: the
compiled model's peak grew by less than 0.1 MB over its 6,003 points in every run, where
modelx's grew by 28.6 to 29.0 MB over its 145. Reading the four files and building every
`Data` vector and array for those points took 0.03 s, and asking every point for its frame,
the runner's first pass, 0.06 s. Every engine, loop and run summed `net_cf` over a copy of
the table to the same -8,152,496,139, to 1e-9 relative.

Measured on 2026-12-25 on a shared machine, no other heavy run beside it: 4 CPUs (an Intel
Xeon at 2.10 GHz), each engine's run starting at a 1-minute load between 1.01 and 1.42, no
run of the tool set aside; Linux, Python 3.13.18 and gcc 13.3.0, with modelx 0.33.0,
modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, on one build of the model,
`--build`.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`Immediate_KR_S`'s ten points, every cell `Immediate_KR_S` caches agrees with this model's
at the same arguments, to 1e-9 relative with no absolute floor, the residuals among them,
so every golden of `tests/test_immediate_annuity_kr.py` holds here with no number copied.
The kinds and timings are compared as the codes of the same names. On Python 3.11, whose
`sum` adds left to right, the two residuals in money that rebuild the factor's sums, the
fund's roll-forward and the inception identity's, are compared at a tenth of their checks'
tolerance on each twin, 1e-13 of its single premium (*The compiled model*), and a test
holds that floor to where `sum` adds left to right, and to those two cells. It also holds
the family's other rules: every frame opens at `t = 0`, new business enters
once, and nothing happens before inception; and it confines `obligation_pols_if` to this
model. Two of its conventions skip the model, each saying why: the count before decrements,
by the registry's `obligation_pols_if`, and the count that opens the period, by `pols_if`'s
docstring, its "payment obligation remains", the obligation measure being neither; the
model's own module holds `pols_if`'s definition, the opening obligation and its
roll-forward.

`tests/test_immediate_annuity_kr_sec.py` holds the rest:

- **The splice**: each S point and ten variants, restated in payment at months that
  straddle the product's events — the first month and the first anniversary, the floor's
  steps, the guarantee's last month, its end and the month after, a fund crossing 0, the
  limiting age's year, the final policy year, the term's last month and the frame's —
  continues its S projection from there, in every cell, the statement cells no report
  reads among them. The variants put the certain shape
  on the floor-only basis with surrender, the inheritance shape as ordered on it, the
  female life with a 20-year guarantee and from 45, the inheritance shape for 30 years
  from 45, the certain shape for 5 years, a guarantee ending with the frame at 75, the
  100세 guarantee at 60, the inheritance shape to 109 from female 80, and the certain shape
  for 30 years from 80.
- **Future new business**: bought `k` months on, a point is S's projection moved `k`
  months, with zeros before inception and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, no call of the pricing at inception reads a cell
  of `t`, the policy clock is a closed form, each chain, called cold, runs one cell a month
  at the longest frame of each shape, and no cell a chain recurses through formats a
  refusal.
- **The count algebra**: the count carried and the obligations' roll-forward,
  `result_pols` against S's, the count scaled by 2.5 scaling every flow and moving no
  per-contract value, the checks closing on a million contracts, where each of the
  three residuals the scale serves passes its unscaled tolerance, and the count entering
  once where `Immediate_KR_S` squares it.
- **Validation**: each malformed table or assumption table refused by name, each term off
  the contract's menus, a surrender rate on the life shape, a contract owing nothing and
  every int column's `2**53` bound among them, each table relabelled off its positions so
  that each refusal names the rows at fault by their labels, and `Data`'s rules held in
  their order; each range and threshold read at its edge and refused one float past it, rule
  15's guarantee among them, its last month still owing an instalment and the month after
  owing nothing; every member of the term menus read; each bound of the contract refusing
  the value one float past it, written as an int and as a float, the message whole, and a
  twin once the bound moves past it; each Reference refused alike on every point where a
  value would be read as another, a check vacuous or a refusal unformable; and every state
  `Immediate_KR_S` reaches accepted in payment, on the shipped inputs and on two more the
  module accepts, a surrender rate of 1 and a mortality rate of 1 at male 100, on which S
  reaches contracts owing nothing after the valuation date: `Data` refuses those, rightly,
  and the test sets them aside by name.
- **Regeneration**: the committed table is what the generator makes of `Immediate_KR_S`
  today, and a point S counts 2 contracts on gives a count twice S's at 1 and the state per
  contract the same.
- **History**: the life strike read and not recomputed by every cell that pays it, the
  annuity, the payments and the annuity-period charge, inside the guarantee and past it, a
  declared rate or a mortality table revised at the valuation date reaching back over no
  month already run; the fund, the survival and the persistency read at the valuation
  instant; and each opening column read by value.
- The contract's events on the policy clock; the inception identities; a NaN that reaches
  a `max` staying NaN; each check failing a residual or a state that is not a number, the
  state's other months its own, and the cash flow residual's own guard read in the frame's
  first and last months; each residual's floor in a comparison a tenth of its check's
  tolerance, the fund's ten times its largest parting rounded up to one figure, 6e-13 of
  the premium, where a tenth lies less than ten times above it, the parting and the figure
  read from the comment that records them, each check read at the edge of its own; the
  values outside the frame; the block; an in-force extract without the generator's
  columns; the runner; the docstrings; and what the default run's core of the splice grid
  reaches.
- **The C step's representation**, in modelx, in seconds: the two sums, the life annuity's
  factor and the inception identity's present value, are `Immediate_KR_S`'s by their bits
  on every twin, each bit test skipped on Python 3.11, whose `sum` adds left to right, and
  the factor summed to an infinity is S's infinity, and so is the inception identity's
  present value on a crediting basis that steps from 0% to a rate near −1, each loop's
  finite guard holding; every value each text column can hold decodes as `Immediate_KR_S`
  reads it, the sex's row of the mortality array holding S's rates at every age; each
  reader refuses a key outside its table at both ends on an extract labelled otherwise
  than by position; the mortality array is held from the table's first age, so that on a
  table moved whole by `2**40` it is the shipped array and the first point is refused by
  name; each charge, rate and band vector is the file's on tables whose shapes and bases
  differ in every value and whose crediting lines are out of their sorted order, a third
  basis among them, a basis's declared rate its first line's, and the twins
  `Immediate_KR_S`'s there, their crediting rates and life factors by their bits; each
  `Data` vector is the int64 or float64, of the shape and from the column or file, the
  `Data` docstring's table states, each code the value the `Projection` docstring's
  *Codes* states, and each parameterless cell returns a Python number, the life factor
  raising `Immediate_KR_S`'s own refusal off the life shape; `spec_sec.py`'s sizes, and
  each cell's parameters they size it by, and `sample_sec.py`'s recursion limit are what
  their comments derive; the runner rebuilds in place exactly when a source is newer than
  its build; a label the vectors cannot hold and a code no cell takes are refused; and
  each power past the largest float raises what `Immediate_KR_S` raises, and a power from
  a base that is not finite returns what it returns.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, at the contract's longest
  frames and its oldest attained age, on a crediting basis of 0%, on points counting no
  contract, on keys written as floats, at a life factor and an inception identity summed
  to an infinity and on tables that move every vector, bit for bit on x86-64; `Data`'s
  mortality array, on a table moved whole by `2**40`, is modelx's, the shipped array; it
  refuses what modelx refuses, message for message, every refusal of the in-force suite
  among them, each naming its point's label on an extract labelled otherwise than by
  position, and raises `IndexError` past its caches and past the table's last row; an int
  Reference set to NaN raises `ValueError`, and one set to an infinity `OverflowError`, as
  it is set, naming nothing, and a bound set to a value that is not whole is truncated;
  the deepest cold call of every chain at the longest frame runs on a stack of 1 MiB and
  on the main thread; a Reference set late clears no cache; and `run_sec.py --cython`
  prints what modelx prints. A test with no compiler holds every C4 comparison's `also` to
  the codes each cell takes in modelx, row by row.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #krlib-std
<!-- END generated citation links -->
