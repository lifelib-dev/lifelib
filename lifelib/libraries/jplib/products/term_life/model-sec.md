# In-Force Implementation Notes

**Status:** Draft, 2026-11-30. `Term_JP_SEC` is [`Term_JP_S`](model.md) taught to project
from a valuation date. Besides policies issued at that date, it takes policies already in
force there, in any month of any term (*hoken kikan*, 保険期間), and policies to be written
in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what
running in force changes, and how the model compiles. The suffix adds lifelib's letters to
`S`: `E` for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`: the same formulas compile under modelx-cython, from
`sample_sec.py` and `spec_sec.py` beside the model (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Term_JP_S` on another time axis, and it reads `Term_JP_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, as is the anchor
> cell's published premium [S2], and every other quantitative assumption is a **[std]**
> standardization, the mortality table a documented proxy for
> 生保標準生命表2018（死亡保険用）. Replace them with company data before drawing any
> conclusion from the numbers.

## Run it

```bash
python products/term_life/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/term_life/run_sec.py 10         # point 10: the anchor cell in force 130 months
python products/term_life/run_sec.py --block    # every model point, summed row by row
python products/term_life/run_sec.py 10 --cython # point 10 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute and a
half, and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer
than the build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints the twelve rows `run.py` prints for `Term_JP_S`'s point 1, with the
policy counts behind them. Three lines to the same thing for point 10:

```python
import modelx as mx
model = mx.read_model("products/term_life/Term_JP_SEC")
model.Projection[9].result_cf()      # point 10, the table's tenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `Term_JP_S`'s takes a `point_id`: `Projection[9]` is point 10, and its
`point_id()` says so. `result_cf()` has `Term_JP_S`'s columns — `pols_if`, `premiums`,
`claims_death`, `claims_living_needs`, `claims_lapse`, `claim_expenses`, `expenses`,
`commissions` and `net_cf` — with one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`Term_JP_S`'s columns, with `pols_new_biz`, the policies issued in the month, second.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "teiki hoken", the shapes "nen manryo" and
"sai manryo", and amounts are in JPY.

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
  from the model point. The contract runs on it: `duration(t) = duration_mth(t) // 12`,
  `policy_year(t) = duration(t) + 1`, the lapse table's key,
  `age(t) = age_at_entry() + duration(t)`, the mortality table's, and the term index
  `k = 1 + duration(t) // n` on a 年満了 (*nen manryō*) point. `end_mth()` is `Term_JP_S`'s
  frame from issue on that clock, the policy month cover ends at. `BasicTerm_SE` reaches
  the same numbers by adding one a month, a recursion as long as the frame; the closed form
  needs no such chain of calls.

Point 10 is the anchor cell in force 130 months. At `t = 0` it is in policy year 11, its
second term, at attained age 40, and its frame has 470 rows, `t = 0 … 469`; `Term_JP_S`
projects the same months as its rows 130 to 599. Its second term ends at `t = 109`, policy
month 239, and its third, priced at today's scale, starts at `t = 110`. Point 18 is the
waiver point to be issued 13 months after the valuation date: `duration_mth(0) = −13`, it
is on the books from `t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 373 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age; the lapse table by policy year; the term index, and through it the premium of each term and the months it renews in; the renewal decline at a term's last month; the months a half-yearly or annual premium falls due, from issue; renewal commission from the second policy year; the commission at 更新 in a renewed term's first month; the living-needs bar in the last twelve months of cover; the end of cover | expense inflation, `inflation_factor(t) = 1.01^(t // 12)` |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in valuation-date yen, for every point alike. Acquisition,
¥15,000 per policy issued, and the initial commission, half the first term's annualized
premium, are charged in the issue month and not inflated, as in `basiclife/BasicTerm_SE`.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
points = range(len(model.Data.model_point_table()))
frames = [model.Projection[i].result_cf() for i in points]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Term_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `Term_JP_S` charges acquisition and the initial commission on the count in
force at `t = 0`, which on such a point is the count issued, so the two agree at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Term_JP_S`'s columns, its
count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and three
columns of opening state; the 復活 (*fukkatsu*, reinstatement) pool goes in a companion,
`lapse_pool_sec.csv`. Each is measured at the **valuation instant**, the start of month 0,
after month −1's reinstatements and before any month-0 event. An event that falls at the
valuation date itself is month 0's, the projection's first, made at the References and the
tables of the valuation date, as it is on a policy issued then, and is not history
(USLIB-SEC-PLAN.md D6, precised at its M7): on a point valued in the first month of a
renewed term, that 更新 (*kōshin*, renewal) is priced at today's scale and its commission at
更新 falls at `t = 0`. Each column is what the policy has had, never re-derived from a
Reference or a table, which is an assumption from the valuation date on, so that an
assumption changed there reaches back over no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0, after month −1's reinstatements; for any other, its issue month | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `premium_mth_pp_init` | whole yen a month, above 0 | the start of the term under way, at the scale then in force | the monthly premium of the 保険期間 under way: history, since rate cards are repriced; present only on a point in force whose term under way began before the valuation month, and blank elsewhere, where the term under way, if any, starts at the valuation date or later and is priced at today's scale |
| `wop_waived_frac_init` | a share of the policies in force, 0 to 1 | the start of month 0 | the share whose premium is waived (*hokenryō no haraikomi no menjo*, 保険料の払込の免除); 0 without the waiver. The 180-day test sits in the trigger, so there is no deferral and no pipeline |
| `cohort_frac_init` | a share of the policies issued, 0 to 1 | the start of month 0 | the share of the issued cohort still in force, `Term_JP_S`'s count on its one policy issued, which loads mortality under selective lapsation; 1 on a point not yet in force |

The companion `lapse_pool_sec.csv` is keyed `(point_id, lag)` and holds, for each point in
force, one row for each of its last `min(W, duration_mth)` months, `W` the 復活 window in
months, 36 as shipped:

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `lag` | whole months, 1 to `min(W, duration_mth)` | — | the vintage: the lapses of the policy month `lag` months before the valuation date |
| `lapse_pool_init` | lives, counted as the policies are, 0 or more | the start of month 0 | that vintage's lives still in the 復活 window, after the reinstatements of the `lag − 1` months since, `L(d − lag)(1 − ρ_m)^(lag − 1)`, `L` the lapses as `policy_count` counts the policies |
| `lapse_pool_frac_init` | lives per policy issued, 0 to 1 | the start of month 0 | the same lives per policy issued, a share of the issued cohort as `cohort_frac_init` is |

Every point in force carries its pool, whether the reinstatement module is on or off, as
`Term_JP_S` tracks and publishes the pool either way, and a Reference can switch the module
on at the valuation date (JPLIB-SEC-PLAN.md §9 item 12). The pool is measured at the
valuation instant, not at each vintage's lapse: held as the lapses, the months already run
would be run again at today's reinstatement rate.

Neither column is a ratio to the count (JPLIB-SEC-PLAN.md §4). The count reads the lives
counted with no factor, and a count scaled scales them; the cohort's share reads the lives
per policy issued, which a count scaled leaves alone, as it leaves `cohort_frac_init`. So
a point in cover that counts no policy in force keeps the lapses its pool can take back,
and reinstates them, where a pool written per policy in force would hold none.

The model reads every column of `model_point_table_sec.csv` but five, `policy_id`, `note`
and the three that record where the generator took each shipped row from, `row_kind`,
`source_policy_id` and `source_mth`: no cell or check reads them, and an administration
extract need not carry the generator's three. `run_sec.py`'s report reads those three where
the table has `row_kind`, to name the row of `Term_JP_S`'s table each point was taken from,
and leaves that out where the table has none; a table with `row_kind` but without either of
the other two meets `KeyError` there. The report names each point by its `policy_id`, and
meets `KeyError` on a table without the column; `note`, the description `Term_JP_S`'s table
gives each point for its reader, it does not read. The model reads every column of
`lapse_pool_sec.csv`.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the columns a formula or a check reads,
`point_id` among them; a `point_id` twice; a count that is not a number, zero or more; a
`duration_mth` that is not a whole number of months below `2**53` in size, or that issues a
policy more than `future_horizon_mth` months after the valuation date, a horizon itself
refused unless it is a whole number of months, 0 or more; a module flag, `living_needs`,
`wop` or `reinstatement`, that is not 0 or 1, since `Term_JP_S` reads each with `bool`, and
`bool` of a blank is True; a `sex`, a term shape, a premium mode or a contract boundary it
does not know; an issue age, a ceiling or the term's own column, `term_y` on a 年満了 point
and `expiry_age` on a 歳満了 (*sai manryō*) one, that is not a finite number below `2**53`
in size; a sum assured that is not a number above 0; a 歳満了 expiry the contract does not
write, other than 60, 65, 70 or 80 (`product-spec.md`), held to that menu as a code is to
its set; a 歳満了 expiry or a 年満了 ceiling at or below the issue age; a share outside 0
to 1; a point not yet in force with a share waived or a cohort's share other than 1; a
share waived without the waiver; and a premium of the term under way that is missing where
it is read, not a whole number of yen above 0, or present where it is not. Every premium
holds the ¥248 policy fee [S2], and the decline at the end of the term under way divides
by this one, so a premium of 0 is no state a policy can hold. `Data.lapse_pool()` refuses a pool row naming a point the table
lacks, a lag twice, a lag that predates issue, lives counted that are not a number, zero
or more, lives per policy issued that are not a number from 0 to 1, a share of the
issued cohort as `cohort_frac_init` is, and a point whose two columns are not the same
lives over one count issued: on every lag `lapse_pool_init` is `N` times
`lapse_pool_frac_init`, `N` the point's `policy_count` over its `cohort_frac_init` where
that share is above 0, and otherwise the ratio at its largest lag, to `1e-12` of the
larger of the two, many times the rounding a file written in full carries, naming the
lines that part.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*, as the step's
  W1 probe found): a contract bound, `issue_age_min`, `issue_age_max`, `term_y_min`,
  `term_y_max` or `renew_ceiling_max`, which only refusals read, not a finite number, at
  NaN bounding nothing and at an infinity bounding nothing or its refusal's `int()` raising
  `OverflowError` in place of the message, or not a whole number; `mort_age_shift` other
  than 0 or 1, which `not` would read as on; an infinity of `mort_be_factor`,
  `sel_lapse_lambda`, `sel_lapse_ref`, `decline_beta` or `comm_new_term_rate`, which the
  mortality cap, the loading's floor, the decline's cap or the commission's `<= 0.0` would
  read as certain death, as no loading or as off, NaN in each staying accepted;
  `roll_fwd_tol` or `cash_tol` not finite, at infinity passing every check and at NaN or
  minus infinity failing each, every check reading `proj_len()` first; and `ln_cap`,
  `ln_take_up`, `wop_inc_rate`, `wop_rec_rate`, `reinstate_rate`, `decline_base` or
  `decline_max` not finite, on every point, where their ranges below are refused on the
  points that read them. `Data` refuses `future_horizon_mth` not finite the same way, and
  not a whole number of months, which the compiled model would cut as it is set;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 20 to 65; and on a 年満了 point, a term other than the contract's 10
  years, below `term_y_min` or above `term_y_max`, both 10, or a ceiling above
  `renew_ceiling_max`, 80 (`product-spec.md`). T2 raises `term_y_max` to 20 for its 20-year
  variant. `Term_JP_S` projects an issue age of 85 or a 歳満了 expiry at the issue age as an
  empty frame whose checks pass vacuously, a term of 0 as `ZeroDivisionError`, a ceiling of
  85 as `KeyError`, and a 15-year term, or a 歳満了 expiry of 75, as the contract issues
  neither;
- a point whose cover ended at or before the valuation date;
- on a living-needs point, a sum assured above `ln_cap`, which would be accelerated in part,
  out of scope, where `Term_JP_S` raises only when `ln_amount()` is first reached; a
  年満了 point under `current_term`, where the frame's last twelve months, which
  `Term_JP_S` bars, are the last year of a term the contract renews; and a `ln_take_up`
  outside 0 to 1, a domain chosen, a share's range: below 0 the death claims would pass
  the sum assured, and past 1 the accelerations would pass the decrement;
- on a waiver point, `wop_inc_rate` or `wop_rec_rate` outside 0 to 1, and on a
  reinstatement point, `reinstate_rate`: past 1, the monthly rate `1 − (1 − r)^(1/12)` has
  no real value, which `Term_JP_S` projects as a complex number, and below 0 it is real
  and negative, refused as a domain chosen, a probability's range;
- on a 年満了 point, `decline_base` or `decline_max` outside 0 to 1, a domain chosen, a
  share's range: past 1 the decline would take more lives than are left, and below 0 it
  would add lives;
- a `reinstate_window` that is not a whole number of years, 0 or more: a domain chosen,
  the contract's window being whole years [S1], where a window of whole months, 2.5
  years, would project, and below 0 no pool could hold its lags;
- a point in force whose pool does not hold exactly one lag for each of its last
  `min(W, duration_mth)` months.

A Reference the frame accepts at a value that is not finite changes a number only on a
point where a check then fails: NaN of the five whose infinities are refused, the expense
inflation, the three expenses, the initial and renewal commission rates and the
living-needs discount rate at NaN or either infinity make the cash flow statement's
residual NaN wherever they reach. Where one reaches no month nothing changes: the
inflation on the two points whose frames end within a year, NaN or an infinity to the
power 0 being 1; the commission at 更新 and the decline's elasticity on the points with no
renewal in their frames; and the discount rate on the points without living needs. A test
holds each such value on every committed point, naming those points.

## The model points

No row of `model_point_table_sec.csv` or of `lapse_pool_sec.csv` is typed by hand. Every
one is generated from `Term_JP_S` and its table by `tests/jp_sec_support.py`, from the
`Term_JP_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare, so an
edit to a `Term_JP_S` row reaches them or fails the suite. In the source repository,
`python tools/gen_sec_points.py Term_JP_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `Term_JP_S`'s worked example, its shapes, modes, boundaries and modules |
| 10 | derived | S point 1 at S month 130 | the anchor cell in its second term, its premium of ¥1,823 carried, a full pool of 36 lags |
| 11 | derived | S point 1 at S month 120 | the anchor cell on its first renewal: the 更新 at `t = 0`, priced at today's scale, no premium carried |
| 12 | derived | S point 7 at S month 64 | the waiver point mid-year, a share waived, its next half-yearly premium at `t = 2` |
| 13 | derived | S point 8 at S month 125 | the reinstatement point in its second term, the pool reinstating |
| 14 | derived | S point 4 at S month 485 | the truncated five-year final term, 75 to 80, its premium carried |
| 15 | derived | S point 9 at S month 170 | the oldest 歳満了 point inside the living-needs bar, its last premium paid before the valuation date |
| 16 | derived | S point 5 at S month 60 | the `current_term` point mid-term: its frame ends with the first term, at policy month 120 |
| 17 | derived | S point 1 at S month 599 | in its last covered month: a one-row frame |
| 18 | future | S point 7, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the count `Term_JP_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection
from there: point 10 opens with 0.446804 policies, 44.7% of the cohort, and a premium of
¥1,823 to the end of its term. Its `policy_id` is the S row's with the month appended,
`JP-TL-0001-M130`, and a future row's carries the months to issue, `JP-TL-0007-F13`. Row
`t` of a generated point is month `t + source_mth` of its S point. The pool holds 36 lags
for each of the eight points in force.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`Term_JP_S`'s four timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`, each an int code
named as `Term_JP_S`'s text (*The compiled model*):

- `BEF_NB`, 0, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and after it the
  survivors of month `t − 1`'s deaths, lapses and declines plus its reinstatements, as
  `Term_JP_S`'s `pols_if` adds them; carried into `t = proj_len()`, where it is the
  survivors whose cover expires, `Term_JP_S`'s `pols_if(proj_len())`;
- `BEF_DECR`, 1, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, 2, after the month's deaths, before its ordinary lapses;
- `BEF_DECLINE`, 3, after its lapses, before the renewal decline;
- `AFT_DECR`, 4, the end of the month, after all three, before any reinstatement.

Any other timing raises. The survivors carried into month `t` are those of month `t − 1`'s
`BEF_DECR` count, which `BEF_NB` forms itself, and takes through the three decrements
in one product, in `Term_JP_S`'s order: the same products, so the same numbers, and the
chain of calls from month `t` back to `t_entry()` is one cell a month, where `Term_JP_S`'s
`pols_if` chain runs four. The share of the issued cohort in force, `cohort_frac(t)`, which
loads mortality under selective lapsation, is a chain of its own beside it, one cell a
month too: `Term_JP_S`'s count recursion on its one policy issued, opening from
`cohort_frac_init`, with its reinstatements out of the pool per policy issued,
`cohort_pool_frac(t)`, which opens from `lapse_pool_frac_init`. It holds no count, so a
count scaled moves none of it, nor the mortality it loads. On a model just read, a cold
`net_cf` in the last month runs 9 cells
deeper than one a month on the 年満了 point and 10 on the 歳満了 point, at the longest cover
of each term shape, 60 years from issue age 20, issued now and 120 months on, with every
module and switch on; `Term_JP_S`'s runs 2,885 deep on its 720 months.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB)
    = pols_death(t) + pols_lapse(t) + pols_decline(t) − pols_reinstate(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left. The pool's ledger closes over the opening vintages as over the frame's:

```
pols_lapse_pool(t) − pols_lapse_pool(t + 1)
    = pols_reinstate(t) + pols_lapse_expire(t) − pols_lapse(t)
```

where an opening vintage `k` leaves the window at `t = W − k`, carried on at
`(1 − ρ_m)^t` from the valuation instant.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Term_JP_S`'s own frame from
issue on the policy clock, and outside it, before issue and from the end of cover on,
every flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age, a policy year or a term the policy does not have: the term index, the rates,
the premiums, the waived share and the reinstatements are zero outside cover, before any
table or rate is read.

## Departures from Term_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read of a contractual schedule at a month passed as `t` is a read keyed by the term or at
the policy month, and each recursion opens at `t_entry()` from the opening state.
Seventeen cells are new with running in force, and five more with compiling, `point_id`,
`sex_code`, `is_nen`, `is_current_term` and `mort_table_mean_anchor` (*The compiled
model*); none of `Term_JP_S`'s is gone. The twin identity compares every cell the two share
on the twins of `Term_JP_S`'s points, and a cell of `Term_JP_S`'s that this model lacked
would fail it.

| Cells | `Term_JP_S` | `Term_JP_SEC` | Why |
|---|---|---|---|
| `duration`, `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, new | `12 N`, or `12 min(N, n)` under `current_term`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; under `current_term` the term in force at the valuation date, `12 min(N, k0 n)`; raises outside the contract's bounds, past cover, on a living-needs point the clause does not fit, on a module rate outside 0 to 1 and on a short pool | The frame starts at the valuation date |
| `pols_if`, `pols_if_at`, `pols_if_init` | a recursion through `"AFT_DECR"`, four cells a month, from the column's 1.0 at `t = 0`; `pols_if_at` 0 from `proj_len()` | `BEF_DECR`, one cell a month from `t_entry()`; `pols_if_init()` is 0 unless in force; `BEF_NB` carried into `proj_len()` | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `sel_lapse_factor`; `cohort_frac`, `cohort_pool_frac`, new | `1 + λ max(0, 1 − l(t)/l_ref)`, `l(t)` the count | `1 + λ max(1 − l(t)/l_ref, 0)`, `l(t)` the cohort's share in force, a count-free chain from `cohort_frac_init` and the pool's lives per policy issued, `lapse_pool_frac_init` | The loading reads the share of the cohort *issued*, which a point counted from its valuation date would otherwise read as whole; held as JPLIB-SEC-PLAN.md §6.1's `cohort_frac_init × pols_if(t) / policy_count()`, written left to right, the share moves the mortality it loads in 1,426 of the committed points' 5,940 months under T4's 2.5 times the count with its switches on, and divides by zero at a count of 0, where the chain moves none; the `max` is written value first, so a NaN stays NaN |
| `premium_mth_pp`; `premium_mth_pp_k`, `premium_held`, new | the scale of today's tables in every term | the term under way's `premium_mth_pp_init` where that term began before the valuation month, and today's scale in every later term | The premium of the term under way was fixed at its start, at the scale then in force, and rate cards are repriced (K14) |
| `prem_rate_m`; `prem_rate_m_k`, new | keyed by `t` | keyed by the term, read at `term_index(t)`; 0 outside cover | A term priced without a month passed as `t`; on the ceiling `Term_JP_S`'s `prem_rate_m(proj_len())` divides by zero |
| `comm_init_pp` | `comm_init_rate × prem_pp(0)` | `comm_init_rate × 12 P_m(1)`, term 1's premium at today's scale | S's month 0 is not the issue month on a point in force; the commission is charged on new business alone, and never clawed back |
| `decline_rate` | `(t + 1) % 12n == 0`, not at `t ≥ proj_len() − 1` | `(duration_mth(t) + 1) % 12n == 0`, not at `duration_mth(t) ≥ end_mth() − 1`; 0 outside cover | A boundary is a policy month; the first jump of a point in force divides by the premium carried |
| `prem_due_pp` | `t % p == 0`, from `t = 0` | `duration_mth(t) % p == 0`; 0 outside cover | The payment clock runs from issue |
| `ln_available` | `t < proj_len() − 12` | `duration_mth(t) < end_mth() − 12`, in cover | The bar is the year before the non-renewable expiry |
| `comm_new_term` | `t == (k − 1) 12n` | `duration_mth(t) == (k − 1) 12n`, in cover | A renewed term's first month is a policy month |
| `pols_lapse_pool`, `pols_lapse_expire`; `lapse_pool_init`, `lapse_pool_frac_init`, new | vintages from month 0, none before | the opening pool's vintages, `lapse_pool_init(k) (1 − ρ_m)^t` while `k ≤ W − t`, the lives counted with no factor, then the frame's from `t_entry()`; a vintage expiring before the valuation date the opening pool's; the cohort's share's pool the same from `lapse_pool_frac_init(k)` | The 復活 pool carried in, at the valuation instant, in counts and per policy issued, neither divided by the count, so that a point counting no policy keeps its pool |
| `wop_waived_frac` | 0 at `t ≤ 0` | `wop_waived_frac_init()` at `t_entry()`; 0 outside cover | The waived share carried in |
| `inflation_factor` | `1.01^(policy_year(t) − 1)`, from issue | `1.01^(t // 12)`, from the valuation date | Unit costs in valuation-date yen |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_if(t)` at `t = 0`; renewal from `t ≥ 12` | on `pols_new_biz(t)`; renewal from `duration_mth(t) ≥ 12` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `term_index`, `mort_rate_base`, `lapse_rate`, `prem_rate_m`, `premium_mth_pp`, `prem_due_pp`, `pols_*`, `pols_payer`, `pols_reinstate`, `ln_payout_pp`, `expenses` | unguarded: no `Term_JP_S` frame has a month outside cover | zero outside cover, before any table or rate is read | Before issue S raises `KeyError` below age 20 and at policy year 0, reads term index 0, and fires a decline at policy month −1 |
| `mort_rate_at_age`, `lapse_rate`, `policy_fee_m`, `prem_rate_m_k`, `omega_age` | the tables read as they stand | each table checked by `Data` before a value of it is read; a mortality read past the table's ages refused by name | A blank rate is NaN, an infinite one certain death under the cap, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_prem_level_resid` | 0 at `t ≤ 0` | 0 at `t ≤ t_entry()` | No month before the books open is read |
| `check_net_cf_resid` | raises at `t = proj_len()`, a row `result_cf()` lacks | 0 at and past `proj_len()` | Every cell of `t` answers in the month after the frame |
| `check_pols_roll_fwd`, `check_lapse_pool`, `check_pols_payer`, `check_net_cf` | `roll_fwd_tol` and `cash_tol` absolute | the same times `max(policy_count() + pols_lapse_pool(t_entry()), 1)`, the lives on the books at the first month, the policies and the pool's | The residuals are rounding on that many lives, and a point counting no policy can carry a pool; at one life or fewer, `Term_JP_S`'s tolerances |
| `claims` | `claims(t, kind=None)`, the kinds by name and, with no kind, their total by `sum` | `claims(t, kind)`, no default: the codes `DEATH`, `LIVING_NEEDS` and `LAPSE`, and the total `ALL`, written left to right | A default and `None` do not compile, and the total is `sum`'s to the last bit (*The compiled model*); the twin identity compares `Term_JP_S`'s `claims(t)` with `claims(t, ALL)` |
| `pols_lapse_pool`, `cohort_pool_frac`, `mort_table_mean`; `mort_table_mean_anchor`, new | `sum` of a generator; the anchor's mean `mort_table_mean` at the premium table's anchor | the same terms in the same order, summed in a loop compensated as `sum` compensates them from Python 3.12, Neumaier's; the anchor's mean a cell of its own, which reads the mortality table at the anchor's ages, each checked against the table's | A compiled cell cannot run a generator, and the loop is `sum`'s float to the last bit; the anchor's ages are the premium table's, an input's, which `mort_table_mean`'s cache, sized from the contract, need not hold |
| `premium_mode` | the column as read | the column, refusing a mode other than monthly, semiannual or annual, as `Term_JP_S`'s `prem_mode_months` does | A label compiles to `str` where it returns text or raises, as the other three do |
| `result_cf` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Three of `Term_JP_S`'s own defects are kept rather than fixed, so that the twin identity and
the splice hold without exemptions (JPLIB-SEC-PLAN.md §9 items 7 and 8): the living-needs
payout's six months of premium ignore a renewal inside them, which [S1] charges at the
renewed rate, and no point reaches it; the reinstatement arrears and the suicide and
contestability clocks are not monetized; and a blank flag, which `Term_JP_S` reads as True,
is refused here by `Data`, `Term_JP_S` left as it is.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (JPLIB-SEC-PLAN.md J2, M2). Compiling
changed how each cell reads its inputs and spells its codes, and no number: what its reports
computed on each committed point was frozen before the change, and they still compute it, to
1e-12 of each column's largest value (*Tests*, below); and every value the in-force model
cached on the committed points and on the full splice grid, 4,346,665 of them, was this
one's, bit for bit, when the change was made, but the premium of the term under way on the
73 rows where it is blank, which was NaN and is 0.0 beside a flag that says it is blank, and
which no formula reads there. So it was again when the 復活 window became a float, 4,348,005
values on the same points, all but the window's months, 36.0 where they were 36. Cell by
cell, at every argument a full modelx sweep evaluates, the compiled model computes what
modelx computes, bit for bit, on the committed points, on the points of the splice grid,
which take the branches they do not, at the contract's longest covers and its shortest last
term, on points where the caps on mortality and on the decline bind, on keys written as
floats and at a premium anchor past the contract's caches. The compile tests hold it so on
x86-64, and to 1e-12 relative elsewhere, where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py term_life                     # in place, beside the model
python build_sec_cy.py term_life --out /tmp/term     # elsewhere, with the CSVs
```

The tool exports the model to `Term_JP_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `Term_JP_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/term_life")           # the directory holding the build
from Term_JP_SEC_nomx_cy import mx_model as model
model.Projection[9].result_cf()                    # point 10, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about a minute and a half with gcc, 93 s here, and needs modelx-cython,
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
taught first (USLIB-SEC-PLAN.md R1 to R17) and uklib's `Term_UK_SEC` after it:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[9]` is point 10, and `point_id()` returns the label,
  which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `policy_term()` is `int(data.policy_term()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The three columns of opening state are
  vectors too, and so are the 復活 pool's two columns, by point and lag.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the sex into the row of the mortality
  table, of the premium cells and of the anchors it selects, `sex_code`, M 0 and F 1; the
  term shape into the flag `is_nen` and the contract boundary into `is_current_term`; the
  premium mode into the months between payments, `prem_mode_months`, 1, 6 or 12; each
  module flag into an int; and a 歳満了 point's term, its expiry less its issue age, into
  `policy_term` beside a 年満了 point's `term_y`. The premium of the term under way,
  blank where no term under way began before the valuation month, is a value, 0.0 where
  blank, beside a 0/1 flag, `has_premium_mth_pp_init`, which `premium_held(t)` reads, so
  that no formula tests for NaN. Each decodes as `Term_JP_S` reads the column, which a test
  holds on every value a column can hold, and what it cannot hold it refuses (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from the table's first age, `mort_age_first`, so that the index is
  the age less the first, 61 wide as shipped: sized by the table's own ages, which `Data`
  holds to one row an age, it pads nothing below the first, so that a table moved whole to
  far ages is no wider (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*); the lapse
  rates `lapse_table_array`, by policy year, padded at year 0; and the pool's two columns,
  `lapse_pool_init` and `lapse_pool_frac_init`, each by point and lag, padded at lag 0 and
  past each point's last lag, beside each point's count of lags and its last. The padding
  holds NaN, and nothing reads it. The premium table's published cells are held row by
  row, the sex, the issue age, the term and the rate each a vector, and `prem_rate_m_k(k)`
  looks its term's cell up by scanning them, as `Term_JP_S`'s lookup does by key; each
  sex's anchor, from which the **[std]** extension prices the cells no carrier publishes,
  is held by sex, its rate, issue age, term and policy fee. The one cell that reads each
  table checks its key against the table's extent first: `mort_rate_at_age` either side,
  `mort_table_mean_anchor` at each of the anchor's ages, and `lapse_pool_init` and
  `lapse_pool_frac_init` from lag 1 to the point's last. `lapse_rate` holds the policy
  year at the table's last above, as `Term_JP_S` does, and reads in cover alone, where the
  year is 1 or more.
- **The anchor's mean, a cell of its own.** The extension prices a term at the anchor's
  rate times the term's mean mortality, `mort_table_mean(x, m)`, over the anchor's,
  which `Term_JP_S` reads through the same cell. The term's start age and length are the
  contract's, and `spec_sec.py` sizes `mort_table_mean`'s cache from them; the anchor's
  are the premium table's, an input, which the cache need not hold. So the anchor's mean
  is `mort_table_mean_anchor()`, which reads the mortality table itself at the anchor's
  ages, refusing an age the table lacks by name, either side, and sums them as
  `mort_table_mean` does. A compile test holds it at an anchor of 61 years from 20, one
  past the cache's width, where a read through the cache would raise `IndexError`.
- **Codes.** A timing or a kind, which `Term_JP_S` spells as text, is an int Reference
  named as the text: `BEF_NB = 0`, `BEF_DECR = 1`, `BEF_LAPSE = 2`, `BEF_DECLINE = 3`
  and `AFT_DECR = 4`, in the order of their instants within the month, and `DEATH = 0`,
  `LIVING_NEEDS = 1` and `LAPSE = 2`. A call reads as before, less the quotes:
  `pols_if_at(t, BEF_DECR)`. A string argument would give the cell a dictionary for a
  cache, where a code indexes a C array, so codes are numbered from 0 without a gap.
- **The claims total, a code of its own.** `Term_JP_S` totals the three kinds as
  `claims(t)`, its `kind` defaulted to `None`, with Python's `sum`. A default compiles as
  a keyword parameter the typing guard refuses, and `None` is no C integer, so the total
  is `claims(t, ALL)`, `ALL = 3`, and `net_cf` reads it. It is written out,
  `0.0 + claims(t, DEATH) + claims(t, LIVING_NEEDS) + claims(t, LAPSE)`, left to right,
  which is `sum`'s float wherever at most two of the three are non-zero; `sum` compensates
  since Python 3.12, and so parts from the plain sum only where a third term is added. The
  lapse kind is 0.0 in every month, so the two cannot part, and a test holds the total to
  `Term_JP_S`'s by its bits, on months where the death claim and the acceleration are both
  paid among others.
- **The sums, written out.** `Term_JP_S` sums four quantities with `sum` over a
  generator, which a compiled cell would run as a Python object: the 復活 pool's frame
  vintages, `pols_lapse_pool`, and the same on the cohort's share, `cohort_pool_frac`, up
  to 36 terms; the premium extension's mean mortality over a term, `mort_table_mean`, up
  to 60; and the anchor's. Each adds the same terms in the same order in a loop
  compensated as `sum` compensates floats from Python 3.12, Neumaier's improvement of
  Kahan's summation, and returns `Term_JP_S`'s number to the last bit, which a test holds
  by `float.hex` on every twin. On Python 3.11, whose `sum` adds left to right,
  `Term_JP_S`'s sums part from these in their last bits: the two residuals that are
  roundings about zero, the pool's and the count's roll-forward on the reinstatement
  point, part by at most 1.2e-16, and the twin identity compares them there at an
  absolute floor of 1e-9; no other cell moves at 1e-9, a premium's whole yen among them,
  and the bit tests skip there, naming Python 3.11.
- **The 復活 window, a float.** `reinstate_window` is a parameter the projection computes
  with, where the contract's bounds, `issue_age_min` and the rest, are read by
  `proj_len()`'s refusals alone. So it ships as 3.0, a C `double` compiled, and a window
  that is not a whole number of years, 2.5 or −0.5, is held as set and refused in both
  engines, the message printing it as the float it is, where an int Reference would hold
  2.5 as 2 compiled and project every point in force two years or less on that window,
  without a word. Its months, `reinstate_window_m()`, are 36.0, compared with counts of
  months and never converted: the pool's loops count their bounds up to the window, the
  vintage that expires is found by counting to it, and `proj_len()` compares the pool's
  lags with `min(W, d)` as a float, printing it as a whole number.
- **No Python call kept** but one. No formula outside the reporting cells calls a Python
  builtin outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and `range`,
  which Cython turns into C on C numbers, and every `int` but one is of a C integer, an
  element of an int64 vector or an int Reference. The one is `premium_mth_pp_k`'s `int`
  of the rounded premium, `Term_JP_S`'s rounding half up to the yen, a double: compiled,
  a Python int converted back to a C double, exact at every finite value and raising as
  modelx raises at an infinity, once a term, the cell being cached by the term. The
  window's months take none (above).
- **Zero divisors, checked.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. So
  each divisor the accepted inputs can bring to 0 is checked first, and raises Python's
  words in both engines, as `Term_JP_S` raises them: `sel_lapse_ref`, which the
  selective-lapse factor divides by in every month; the premium the decline at the end of
  a term divides the next term's by, 0 on a premium table with no policy fee and a rate of
  0; and the anchor's term and its mean, which the extension divides by.
- **Reporting cells stay Python.** `model_point()`, the label accessors `sex()`,
  `term_type()`, `premium_mode()` and `contract_boundary()`, and the two reports return a
  table row, text and DataFrames, for a reader, for `run_sec.py` and for the comparison
  with `Term_JP_S`. No other cell calls them, so they cost the projection nothing. Each
  label validates its column, as three of `Term_JP_S`'s do and its `prem_mode_months`
  does the fourth, so each returns text or raises, and compiles to `str`. The five checks
  compile to C, each a `bint`.

The `Data` docstring lists its 37 vectors, arrays, extents and counts, each with the
column or file it comes from. The seven readers stay Python, returning DataFrames and a
path, and no `Projection` cell but `model_point()` reads them. Every other cell of
`Projection`, 95 of its 102, returns a C `bint`, `long long` or `double`, and caches a
single value, or a C array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 842 by `t`, of `double`, `long long` or `bint` | the 46 cells of `t` alone: every count, rate, factor, premium and cash flow; the policy clock, its years and the term index; the checks' residuals; and the flags `is_active`, `premium_held` and `ln_available` |
| a C array of 842 by 5 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 7 by term | `term_start_age(k)`, `term_len(k)`, `prem_rate_m_k(k)` and `premium_mth_pp_k(k)` |
| a C array of 720 by lag | `lapse_pool_init(lag)` and `lapse_pool_frac_init(lag)` |
| a C array of 81 by attained age | `mort_rate_at_age(x)` |
| a C array of 80 by 61 | `mort_table_mean(x, m)`, by a term's start age and its length in years |
| one `bint`, `long long` or `double` | the 39 other cells without a parameter: the point's numbers, flags and opening state, the ends of its frame, the module rates a month, the anchor's mean, and the five checks |
| a Python object, or `str` | the seven reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell
the run never calls compiles as a Python object. So `sample_sec.py` runs the two reports
and the five checks on every committed point, and then the cells no report reaches:
`model_point()` and the four label accessors, which only a reader asks for; `point_id()`,
which only a refusal names; `omega_age()`, which only the age-basis shift reads, off as
shipped; `prem_rate_m(t)`, the month's rate, which `Term_JP_S`'s premium read and this
model's reads by the term instead, `prem_rate_m_k(k)`; and the count at `AFT_DECR`, which
no formula reads, each in every month of the frame and the month after it. It runs the
committed points alone: the export reads the CSVs of the directory the build is made in,
which in place is the product directory. The committed points leave branches untaken: the
age-basis shift, the selective-lapse loading, the decline's elasticity and its cap, the
commission at 更新, the cap on mortality, a power past the largest float and a zero
divisor. That still types every cell, because every branch of a cell returns the one type
its others return, a count a float in every branch, `0.0` or `False` outside cover, and on
points that take those branches the compiled model computes modelx's numbers (above). The
sample also raises the recursion limit, which modelx raises and its export does not
(*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and
in the month after it, `t = proj_len()`, which the roll-forward reads and the compile
tests' full sweep evaluates every monthly cell at; plus one because the index starts at
0, and no more, which a test holds to the spec's own derivation:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 842 | 841. The longest cover is 60 years, from `issue_age_min`, 20, to `renew_ceiling_max`, 80, on either shape, a 年満了 point renewing to the ceiling or a 歳満了 point to the latest expiry on the contract's menu, 80; issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, its frame is 12 × 60 + 120 = 840 months, `t = 0 … 839`, and the month after, 840, whose roll-forward residual reads the count carried into 841 |
| `t`, `timing`; `t`, `kind` | 842 by 5 | `t` as above, by the five timings, and by the three kinds and their total, widened to the timings' 5: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2). So the kind 4, inside the width, is a code `claims` refuses, in either engine |
| `k` | 7 | 6: six terms of `term_y_min`, 10 years, in the 60 from 20 to 80 on a 年満了 point; a 歳満了 point has one. The decline reads the next term's premium only where the cover renews |
| `lag` | 720 | 719: a vintage of the pool, in either column, below the months in force, which are below the 720 months of the longest cover, at any window |
| `x` | 81 | 80: the attained ages of cover, 20 to 79, and with the age-basis shift the next age, 80 |
| `x`, `m` | 80 by 61 | 79 by 60: a term starts at an attained age from 20 to 79 and runs 1 to 60 years, the 歳満了 point from 20 to 80 the longest. Its outer size is no other cache's, so its inner width is its own |

`proj_len()` refuses an issue age below `issue_age_min`, a 年満了 term below `term_y_min`
and a ceiling above `renew_ceiling_max`, in modelx as compiled, and `Data` a 歳満了 expiry
off the menu and a point issued more than `future_horizon_mth` months ahead, so no report
on a point the model projects runs past these caches. Those three References, the menu and
the horizon are the contract the sizes are derived from; the premium table's anchor bounds
none, since its mean reads the mortality table, not a cache. Lower `issue_age_min` or
`term_y_min`, raise `renew_ceiling_max`, widen the menu past 80 or lengthen the horizon,
and a report runs past the caches in the compiled model alone: an argument past its size
raises `IndexError`, naming nothing, where modelx projects. Each needs the sizes derived
again, as `spec_sec.py` derives them, and a rebuild; a longer horizon, `t` raised to
12 × 60 + the horizon + 2. Raising `term_y_max`, as T2 does to 20 for its 20-year
variant, needs neither.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `held` in `proj_len()`, stays a Python object, though the cell is
typed `long long`; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of every
decrement here, is a complex power, which gcc computes with `cpow` rather than `pow`, and
its last bits can differ from Python's; and gcc fuses a multiply and an add where the
target has the instruction, one rounding where Python rounds twice. The tool's docstring
has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the measurements
that put each there. With all four, every compiled value here agrees with modelx bit for
bit. The compile tests hold each directive in the module's first line, and a static test
holds the tool's line to the two and no other: `cdivision=True` would make `//` on C
integers truncate where Python floors, which only a full sweep would meet, through point
18's `duration(t)` before issue, and `boundscheck=False` or `wraparound=False` would change
what an `idx` outside the table reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 633,960
bytes, the type's basic size, which holds every cell's cache, and deleting it,
`del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference
cycles, and only Python's cyclic collector frees it. That is why `run_sec.py --block`
collects after each release, in its frame pass and in its projections (*Run it*, above),
and a test runs the compiled runner on the committed points and finds no ItemSpace but the
base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no
limit raised: the deepest call the contract allows runs under a limit of 26. What it
needs is stack. That call, a cold `net_cf` in the last month of the longest cover, a
年満了 point renewing from 20 to the ceiling at 80 or a 歳満了 point from 20 to 80, every
module on, now or 120 months on, runs the count chain back to `t_entry()`, 729 cells deep
in modelx on the 年満了 point and 730 on the 歳満了 point, one cell a month and 9 or 10
more, which a test holds, and compiled with gcc, with every switch that ships off on, it
needs between 184 and 192 KiB: it ran on a thread of 192 KiB and not of 184, and so does
the count's own head. The cohort's share, whose chain is the second in the C stack, beside
the count's, needs between 152 and 160 KiB called cold on its own, and the waived share
between 136 and 144. A test runs every chain head of both shapes at the longest cover in
a thread of 1 MiB, the stack Windows gives a program's main thread unless the program is
linked for more, and again on the main thread, which is where `run_sec.py --cython` runs.
MSVC's frames may be larger than gcc's, and the `cython_jp` CI job, which runs the test on
Windows too, is the check on them. The export recurses in Python instead: the same call
needs a recursion limit of 1,484 there on the 歳満了 point and 1,468 on the 年満了 one, and
the reports and checks, which run in ascending `t`, need 128, so `sample_sec.py` sets
6,000.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table or the pool, each assumption table a reader cannot read, each
point the frame refuses, each module rate refused, a key read beyond a table, either
side, and what the vectors cannot hold, in a cell typed `long long` or `double` as in a
Python one.

A message prints each Reference as the compiled model holds it: a rate and the 復活 window
as a float, and an age or a term bound as an int. So a rate written as an int, 2, a window
written as an int, −1, or a bound written as a float, 31.0, gives one message in both
engines, which a test holds for each Reference a refusal prints. The window is a float, so
that 2.5 and −0.5 are refused as set in both, and so is the age-basis shift's flag,
`mort_age_shift`, 0.0 as shipped, refused in both unless 0 or 1, where a C `bint` would
read NaN or 2 as on. Each bound, `issue_age_min`, `issue_age_max`, `term_y_min`,
`term_y_max`, `renew_ceiling_max` and `Data`'s `future_horizon_mth`, is an int, a C `long
long` compiled. modelx refuses one not finite by name on every point, and one not whole
too, the horizon in `Data`; the compiled model raises as NaN or an infinity is set, naming
nothing, before anything computes, and truncates a float as it is set: `issue_age_min`
20.5 runs compiled as 20, which modelx refuses by name, and the horizon 12.5 as 12 and
−0.5 as 0, which `Data` refuses as not a whole number of months. A test holds what the
compiled model does as each is set. No formula but the refusals reads a bound, so it
changes no number of a point both engines accept. So set each bound as a whole number.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; an issue
  age, a ceiling or a term's column `2**53` or more in size, which an int64 vector cannot
  hold whole and numpy would cast without a word; and, as since the in-force step, a code
  that names no sex, term shape, premium mode or contract boundary, and a module flag
  other than 0 or 1. A key written as a float, an age `35.0`, is read by its value, as
  `Term_JP_S`'s lookups match it, and an assumption table's key `2**53` or more in size is
  refused, naming the file, the column and its lines.
- A key beyond a table, by the one cell that reads it, where `Term_JP_S`'s lookup raised
  `KeyError`: `point_id 1: mort_table.csv has no rate at attained age 30`, from
  `mort_rate_at_age`, on a table that starts at 31, and the same from
  `mort_table_mean_anchor` at an anchor's age the table lacks, below it or above it; and a
  lag a point's pool does not hold, below 1 or past its last, on a point holding the
  pool's whole width, fewer lags or none, from `lapse_pool_init` and from
  `lapse_pool_frac_init`.
- A power past the largest float, which Python's float power refuses with
  `OverflowError` where C's `pow` gives an infinity: expense inflation and the decline's
  elastic jump each call Python's own power where theirs is infinite from a finite base,
  so that the compiled model raises the platform's message as modelx does (uslib's
  *Record — M22* form), rather than carry an infinity on. Only an input far outside the
  product reaches one: an inflation above about 25,000 a year, or an elasticity above
  about 1,000 at a jump of 2; a test reaches each. From a base that is not finite, an
  inflation of NaN or infinity, the power carries the NaN or the infinity on in both
  engines, as `Term_JP_S`'s does, and the cash flow statement's check fails; tests hold
  both, the infinity against `Term_JP_S`.
- A divisor of 0, by the cell that divides, in Python's words (above).
- A timing or a kind no cell takes, by the cell, as `Term_JP_S`'s are: `invalid timing`,
  `invalid kind`.

An argument outside a cache raises `IndexError` in the compiled model alone:
`net_cf(842)` or `net_cf(-1)`, which modelx answers with 0, the month being outside
cover; `pols_if_at(t, 5)` and `claims(t, 5)`, which modelx refuses as a timing and a kind
it does not take; `lapse_pool_init(720)`, `lapse_pool_frac_init(720)` and
`mort_rate_at_age(81)`, which modelx refuses as lags the pool does not hold and an age past
the table; and `premium_mth_pp_k(7)`,
`mort_table_mean(80, 1)` and `mort_table_mean(20, 61)`, which modelx computes. An `idx`
past the last row is refused in both, with an `IndexError` at the first read of a vector,
and `Projection[-1]` reads every vector at its last element in both, so it is the table's
last point, under that point's own `point_id()`; the compiled refusal test holds both
against modelx.

An annual mortality above 1 and a decline above `decline_max` are not refused but capped,
in both: `mort_rate` caps the product at 1 and `decline_rate` the decline at its cap, as
`Term_JP_S` does, and a compile test holds the two engines equal on points where both caps
bind, new business and in force. A NaN would stay NaN through either cap, in both, which
the compiled model computes as a comparison that keeps the value unless the bound is
smaller.

### Speed

`python tools/bench_sec_cy.py jplib/term_life` builds the model into a temporary directory
and times one block run on three engines: modelx, the export and the compiled model. Each
engine runs the committed table repeated, in a process of its own, as `run_sec.py --block`
runs a block, each point projected and then released, and the 復活 pool repeated with it,
each copy's rows under its own points. `net_cf` is `net_cf(t)` summed over the frame, the
projection alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf`
is the report `run_sec.py` prints, which builds a DataFrame for each point. Each run of the
tool takes the fastest of three runs of each engine and loop. The tool was run on one build
of the model, `--build`, until three of its runs had every engine's run start at a
1-minute load below 2, as the tool's own line reports it, and each time below is the
median of those three, with the range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,012 | 0.819 ms (0.758–0.831) | 1.42 ms (1.30–1.50) | 97 MB |
| export | 612 | 11.3 ms (11.0–11.4) | 12.0 ms (11.6–12.6) | 97 MB |
| modelx | 126 | 274 ms (264–279) | 273 ms (266–284) | 149–150 MB |

On `net_cf` the compiled model runs 13.9 times its export (13.2 to 14.9 over the three), and
on `result_cf`, where building the DataFrame takes about two fifths of its time, 8.4 times
(8.2 to 9.2); it runs 341 times modelx on `net_cf` (330 to 348) and 189 on `result_cf` (187
to 210). A point costs more here than in uklib's `Term_UK_SEC` on every engine, its frames
running to 720 months, every one of them the count's chain, the cohort's beside it and the
pool's sums over 36 vintages; uklib's `Term_UK_SEC`, timed the same way on its own points on
2026-11-23, ran 12.8 and 4.5 times its export. The release keeps a block flat: the compiled
model's peak grew by less than 0.1 MB over its 6,012 points in every run, where modelx's
grew by 52.5 to 52.7 MB over its 126. Reading the five files and building every `Data`
vector and array for those points took 0.10 to 0.11 s, and asking every point for its
frame, the runner's first pass, 0.07 to 0.09 s. Every engine, loop and run summed `net_cf`
over a copy of the table to the same 2,194,547.498, to 1e-9 relative.

Measured on 2026-12-01 on a shared machine: 4 CPUs (an Intel Xeon at 2.10 GHz), each
engine's run starting at a 1-minute load between 1.02 and 1.76, other agents' work beside
it, eight runs of the tool set aside for a start at 2.06 to 3.31; Linux, Python 3.13.18
and gcc 13.3.0, with modelx 0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and
pandas 3.0.5, on one build of the model, `--build`. The times are upper bounds: other work
shared the machine throughout.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`Term_JP_S`'s nine points, every cell `Term_JP_S` caches agrees with this model's at the
same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so every
golden of `tests/test_term_life_jp.py` holds here with no number copied. The kinds and
timings are compared as the codes of the same names, and `Term_JP_S`'s claims total,
`claims(t)`, with `claims(t, ALL)`. On Python 3.11, whose `sum` adds left to right, the
two residuals that are roundings about zero, the pool's and the roll-forward's, are
compared at an absolute floor of 1e-9 (*The compiled model*), and a test holds that floor
to where `sum` adds left to right, and to those two cells. It also holds the family's
other rules: every frame opens at `t = 0`, `pols_if` is the `BEF_DECR` count, new business
enters once, and nothing happens before issue.

`tests/test_term_life_jp_sec.py` holds the rest:

- **The splice**: each S point and five variants, restated in force at months that straddle
  the product's events — the first vintage, the half-yearly and annual premiums, the
  anniversary, the first expiry from the pool, the ultimate lapse, each renewal and the
  month before it, the truncated final term, the living-needs bar and the last covered
  month — continues its S projection from there, in every cell, with every switch that
  ships off switched on and expense inflation at 0. The variants put every module on a
  年満了 annual payer and the three on a 歳満了 half-yearly payer and on the truncated point,
  a 歳満了 point under `current_term` with living needs, and a 20-year term.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover of each term shape, and no cell a
  chain recurses through formats a refusal, whose code a compiled frame would hold at
  every level of the chain.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count and the
  pool's lives counted scaled by 2.5 with every switch on, scaling every flow and moving
  no per-policy value, the pool's lives per policy issued among them, bit for bit; the
  checks closing on a million policies, and on a pool carried at a count of 0 on a point
  with every module on, where each of the four residuals the scale serves passes its
  unscaled tolerance, so that only the pool's lives in each tolerance close it; and a
  reinstatement point counting no policy in force taking its lapses back, and continuing
  its S projection in every cell.
- **Validation**: each malformed table, pool or assumption table refused by name, a 歳満了
  expiry off the contract's menu, a premium of 0 and every int column's `2**53` bound, at
  exactly `2**53`, among them, each table relabelled off its positions so that each refusal
  names the rows at fault by their labels, and each range read at its edge and refused one
  float past it and at an infinity, the pool's two columns and the tables' rates among
  them; the pool's two columns held to one count issued for each point, a point's lives per
  policy issued doubled and a lag 3e-12 off refused, 5e-13 off and a count doubled with its
  lives read; each bound of the contract refusing the value just past it, written as an int
  and as a float, the message whole, and a twin once the bound moves past it, the 年満了 term
  at 15 and 37 years among them; each module rate refused one float outside 0 to 1 and
  written as the int 2, and `ln_cap` written as an int, each message printing the float the
  compiled model holds; a 復活 window refused one float below 0 or past a whole number of
  years, at NaN and at an infinity; each Reference refused alike on every point where the
  W1 probe found a value read as another, a check vacuous or a refusal unformable, the
  message whole on an extract labelled otherwise than by position, and each value no point
  refuses failing a check or changing no number on every committed point, the points where
  none changes named; and every state `Term_JP_S` reaches accepted in force, the pool's two
  columns among the states compared.
- **Regeneration**: the committed table and pool are what the generator makes of
  `Term_JP_S` today, and a point S counts 2 policies issued on gives counted columns twice
  S's at 1 and the per-issued ones the same.
- **History**: the premium of the term under way read and not recomputed, a repriced scale
  reaching back over no month of it, and the elastic decline at its end dividing by it; a
  renewal at the valuation date priced at today's scale; the pool, the waived share and the
  cohort's share read at the valuation instant, a reinstatement or incidence rate changed
  at the valuation date reaching back over no month already run.
- The caps on mortality and on the decline, binding through the product in both models,
  each held at its bound and one float either side of it, and a NaN that reaches a bound
  staying NaN; each check failing a residual that is not a number, at the first and the
  last month of its range on every committed point, and on the inputs the frame accepts
  that make one NaN, a NaN mortality factor and a NaN and an infinite expense inflation;
  the values outside cover; `current_term` in a later term; the block; an in-force extract
  without the generator's columns; the runner; the docstrings; and what the default run's
  core of the splice grid reaches.
- **The C step's representation**, in modelx, in seconds: `claims(t, ALL)` is `Term_JP_S`'s
  total by its bits on every twin's month, and the four sums, the pool's, the cohort's
  share of it, `qbar` and the anchor's, are `Term_JP_S`'s by their bits on every twin, each
  bit test skipped on Python 3.11, whose `sum` adds left to right; every value each text
  column can hold decodes as `Term_JP_S` reads it, each fraction above .5 so that a decode
  that rounded would part, the sex's row of the mortality table holding S's rate at every
  age; each padded array holds NaN where no file does and nothing else, and its one reader
  refuses a key outside it at both ends on an extract labelled otherwise than by position,
  a point holding fewer lags than the pool's width and the anchor's ages either side of the
  table among them; the mortality array is held from the table's first age, so that on a
  table moved whole by `2**40` it is the shipped array and the first point is refused by
  name; each `Data` vector is the int64 or float64, of the shape and from the column or
  file, the `Data` docstring's table states, each code the value the `Projection`
  docstring's *Codes* states, and each parameterless cell returns a Python number;
  `spec_sec.py`'s sizes, and each cell's parameters they size it by, and `sample_sec.py`'s
  recursion limit are what their comments derive; the runner rebuilds in place exactly when
  a source is newer than its build; a label the vectors cannot hold and a code no cell
  takes are refused; and each zero divisor and each power past the largest float raises
  what `Term_JP_S` raises, and a power from an infinite base returns what it returns, its
  report `Term_JP_S`'s.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, at the contract's longest covers
  and its shortest last term, where the caps bind, on a point counting no policy in cover,
  on keys written as floats and at a premium anchor past the contract's caches, bit for bit
  on x86-64; `Data`'s mortality array, on a table moved whole by `2**40`, is modelx's, the
  shipped array; it refuses what modelx refuses, message for message, every refusal of the
  in-force suite among them, a window that is not a whole number of years too, both of the
  pool's columns at a lag outside them and every float Reference not finite, and raises
  `IndexError` past its caches and past the table's last row; an int Reference set to NaN
  raises `ValueError`, and one set to an infinity `OverflowError`, as it is set, naming
  nothing, and a bound set to a value that is not whole is truncated; the deepest cold call
  of every chain at the longest cover runs on a stack of 1 MiB and on the main thread; a
  Reference set late clears no cache; and `run_sec.py --cython` prints what modelx prints.
  A test with no compiler holds every C4 comparison's `also` to the codes each cell takes
  in modelx, row by row.

The default run covers a core of the splice grid; `JPLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #jplib-std
<!-- END generated citation links -->
