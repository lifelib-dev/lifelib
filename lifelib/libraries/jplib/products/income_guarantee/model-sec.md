# In-Force Implementation Notes

**Status:** Draft, 2026-11-30. `IncomeTerm_JP_SEC` is [`IncomeTerm_JP_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, at any month of their term or of the run-off of their claims past
the expiry date, and policies to be written in the ten years after it, as lifelib's
`basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and [`technical-notes.md`](technical-notes.md)
models, 収入保障保険 (*shūnyū hoshō hoken*, survivor income term): a death benefit paid as a
level monthly income from the insured event to a fixed expiry date, floored by the
最低支払保証期間 (*saitei shiharai hoshō kikan*, minimum payment guarantee period). This page
says what running in force changes, and how the model compiles. The suffix adds lifelib's
letters to `S`: `E` for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`: the same formulas compile under modelx-cython, from
`sample_sec.py` and `spec_sec.py` beside the model (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `IncomeTerm_JP_S` on another time axis, and it reads `IncomeTerm_JP_S`'s assumption tables
> in place, every assumption unchanged: the contractual mechanics are sourced, as is the
> anchor cell's published ¥2,565 premium, and every other quantitative assumption is a
> **[std]** standardization, the mortality table a documented proxy for
> 生保標準生命表2018（死亡保険用）. Replace them with company data before drawing any
> conclusion from the numbers.

## Run it

```bash
python products/income_guarantee/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/income_guarantee/run_sec.py 10         # point 10: the anchor cell in force 130 months
python products/income_guarantee/run_sec.py 13         # point 13: the anchor cell at the expiry date
python products/income_guarantee/run_sec.py --block    # every model point, summed row by row
python products/income_guarantee/run_sec.py 10 --cython # point 10 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute and a
half, and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer
than the build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints the twelve rows `run.py` prints for `IncomeTerm_JP_S`'s point 1, with the
policy counts behind them. Three lines to the same thing for point 10:

```python
import modelx as mx
model = mx.read_model("products/income_guarantee/IncomeTerm_JP_SEC")
model.Projection[9].result_cf()      # point 10, the table's tenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `IncomeTerm_JP_S`'s takes a `point_id`: `Projection[9]` is point 10, and its
`point_id()` says so. `result_cf()` has `IncomeTerm_JP_S`'s columns — `pols_if`,
`annuities_if`, `premiums`, `claims_annuity`, `claims_commutation`, `claims_living_needs`,
`claims_lapse`, `claim_expenses`, `annuity_expenses`, `expenses`, `commissions` and
`net_cf` — with one row per month from the valuation date, `t = 0 … proj_len() − 1`.
`result_pols()` sets out the counts behind it on the same rows: `IncomeTerm_JP_S`'s columns,
with `pols_new_biz`, the policies issued in the month, second.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "shuunyuu hoshou hoken", the term "sai
manryo", and amounts are in JPY.

The runner is uklib's, and `--build DIR` runs a build made elsewhere (*The compiled
model*). The tool goes with the library, into lifelib and into a `lifelib.create()` copy,
so `--cython` builds there as here.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the end of the frame.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `policy_year(t) = 1 + duration_mth(t) //
  12`, the lapse table's key, and `age(t) = issue_age() + duration_mth(t) // 12`, the
  mortality table's. It has two ends: cover, `term_m()`, `N = 12 (expiry_age − issue_age)`
  policy months, and the frame, `end_mth() = N + G − 1`, `IncomeTerm_JP_S`'s frame from
  issue, after the last instalment any claim can make, `G = guar_m()` the guarantee in
  months. `is_active(t)` is cover, `in_frame(t)` the frame. `BasicTerm_SE` reaches the same
  numbers by adding one a month, a recursion as long as the frame; the closed form needs no
  such chain of calls.

Point 10 is the anchor cell in force 130 months. At `t = 0` it is in policy year 11, at
attained age 40, and its frame has 313 rows, `t = 0 … 312`; `IncomeTerm_JP_S` projects the
same months as its rows 130 to 442. Its cover ends at `t = 290`, policy month 420, and the
23 months after carry the run-off of its claims alone. Point 21 is the waiver point to be
issued 13 months after the valuation date: `duration_mth(0) = −13`, it is on the books from
`t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 156 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age; the lapse table by policy year; the months a half-yearly or annual premium falls due, from issue; renewal commission from the second policy year; the living-needs bar in the last twelve months of cover; the instalments a claim makes, `max(N − m, G)` at its policy month `m`, and the lump sum that settles them; the 復活 lag back to a lapse; the end of cover and the end of the frame | expense inflation, `inflation_factor(t) = 1.01^(t // 12)` |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in valuation-date yen, for every point alike. Acquisition,
¥15,000 per policy issued, and the initial commission, half the first year's annualized
premium, are charged in the issue month and not inflated, as in `basiclife/BasicTerm_SE`.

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
`IncomeTerm_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `IncomeTerm_JP_S` charges acquisition and the initial commission on the
count in force at `t = 0`, which on such a point is the count issued, so the two agree at
any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `IncomeTerm_JP_S`'s
columns, its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s
names, and three columns of opening state; the streams the guarantee carries past the
expiry date go in a companion, `annuities_guar_sec.csv`, and the 復活 (*fukkatsu*,
reinstatement) pipeline in another, `reinst_pipeline_sec.csv`. Each is measured at the
**valuation instant**, the start of month 0, before any month-0 event, the reinstatements
returning at the start of month 0 among them. An event that falls at the valuation date
itself is month 0's, the projection's first, made at the References and the tables of the
valuation date, as it is on a policy issued then, and is not history (USLIB-SEC-PLAN.md
D6, precised at its M7): a lapse returning at `t = 0` returns at today's `reinst_rate`.
Each column is what the policy has had, never re-derived from a Reference or a table, which
is an assumption from the valuation date on, so that an assumption changed there reaches
back over no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0, before its reinstatements; for any other, its issue month | the policies in cover at the valuation date, for a point already in force, `IncomeTerm_JP_S`'s end-of-month count of month −1; the policies issued, for one issued at or after it. A point in force may count 0 in cover, its policies having all claimed or lapsed: it still holds its streams in payment and, on a reinstatement point, the lapses yet to return, which come back into cover. 0 from the expiry date on |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `annuities_expiry_init` | streams, counted as the policies are, 0 or more | the start of month 0 | the streams in payment that end at the expiry date: those of the claims at policy months 0 to `min(d − 1, N − G)`, every one of whose last instalments falls at policy month `N − 1`. History: claims already made, at the election then in force. 0 on a point not yet in force, from the expiry date on, and where the guarantee outlasts the term |
| `wop_waived_frac_init` | a share of the policies in force, 0 to 1 | the start of month 0 | the share whose premium is waived (*hokenryō haraikomi menjo*, 保険料払込免除); 0 without the waiver. The 180-day test sits in the trigger, so there is no deferral and no pipeline |
| `cohort_frac_init` | a share of the policies issued, 0 to 1 | the start of month 0 | the share of the issued cohort in cover, `IncomeTerm_JP_S`'s count on its one policy issued, which loads mortality under selective lapsation; 1 on a point not yet in force, 0 from the expiry date on |

The companion `annuities_guar_sec.csv` is keyed `(point_id, j)` and holds, for each point
in force, one row for each stream the guarantee carries past expiry that it is paying at
the valuation date, `j` from `max(1, G − N, d − N + 1)` to `min(G − 1, d − 1 − N + G)`,
`d` its months in force:

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `j` | whole months, 1 to `G − 1` | — | the months past expiry the stream's last instalment falls, at policy month `N + j − 1`: the stream of the claim at policy month `N − G + j`. A stream keeps its `j` at every valuation date, where a lag would move with it |
| `annuities_guar_init` | streams, counted as the policies are, 0 or more | the start of month 0 | the streams of that claim still paying at the valuation instant: `IncomeTerm_JP_S`'s `annuities_open(N − G + j)`, never decremented |

The companion `reinst_pipeline_sec.csv` is keyed `(point_id, lag)` and holds, for each
reinstatement point in force, one row for each of its last `min(L, duration_mth)` months,
`L` the 復活 lag, 6 months as shipped:

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `lag` | whole months, 1 to `min(L, duration_mth)` | — | the lapses of the policy month `lag` months before the valuation date |
| `reinst_pipeline_init` | lives, counted as the policies are, 0 or more | the start of month 0 | that month's lapses, yet to return, counted as `policy_count` counts the policies: nothing decrements them, and `reinst_rate` applies at their return, at `t = L − lag`, a future event. The count's reinstatements read it with no factor |
| `reinst_pipeline_frac_init` | lives per policy issued, 0 or more | the start of month 0 | the same lapses as a share of the issued cohort, as `cohort_frac_init` measures the policies in cover, which the cohort's share takes back. Scaling the policies leaves it alone |

`IncomeTerm_JP_S` tracks no pipeline on a point without the reinstatement module, and none
is carried there. The pipeline is held as the lapses, not as the returns: held as the
returns, a reinstatement rate changed at the valuation date would not reach the lapses
still to come back. The lapses, like the streams, are counts beside `policy_count`, never a
share of it, and their share of the issued cohort is a column of its own, so that neither
divides by the count: past expiry no policy is left to divide by, and a point in cover can
count 0, every policy having claimed or lapsed, while it still holds streams and, on a
reinstatement point, lapses that come back into cover (JPLIB-SEC-PLAN.md §9 item 13; §6.1,
*Record — M1*, *Carried*). Held per policy in force, as M15 first held them, the lapses of
such a point were lost, and its reinstatements with them.

The model reads every column of `model_point_table_sec.csv` but four, `policy_id` and the
three that record where the generator took each shipped row from, `row_kind`,
`source_policy_id` and `source_mth`: no cell or check reads them, and an administration
extract need not carry the generator's three. `run_sec.py`'s report reads those three where
the table has `row_kind`, to name the row of `IncomeTerm_JP_S`'s table each point was taken
from, and leaves that out where the table has none; a table with `row_kind` but without
either of the other two meets `KeyError` there. The report names each point by its
`policy_id`, and meets `KeyError` on a table without the column. The model reads every
column of `annuities_guar_sec.csv` and every column of `reinst_pipeline_sec.csv`.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without `point_id` or a column the projection reads; a
`point_id` twice; a count that is not a number, zero or more; a `duration_mth` that is not a
whole number of months below `2**53` in size, or that issues a policy more than
`future_horizon_mth` months after the valuation date, a horizon itself refused unless it is
a whole number of months, 0 or more; a module flag, `commutation`,
`living_needs`, `wop` or `reinstatement`, that is not 0 or 1, True or False, since
`IncomeTerm_JP_S` reads each with `bool`, and `bool` of a blank is True: a blank
`commutation` commutes every claim; a `sex`, a premium mode or a rate class it does not
know; an issue age that is not a finite number below `2**53` in size, read with its
fraction discarded as `IncomeTerm_JP_S` reads it; an expiry age that is not a whole number
below `2**53` in size, or not above the issue age; a guarantee the contract does not
write, other than 24 or 60 months (`product-spec.md`), held to that menu as a code is to its
set, where `IncomeTerm_JP_S` read 24.5 as 24; a 年金月額 that is not a whole number of
¥10,000 steps from ¥50,000, where `IncomeTerm_JP_S` accepted ¥150,000.4; a premium that is
not a whole number of yen above 0; a share outside 0 to 1, or streams that are not a
number, zero or more; a point not yet in force with a share waived, a cohort's share other
than 1 or streams; a share waived without the waiver; and streams to the expiry date where
none can be paying, from expiry on or where the guarantee outlasts the term.
`Data.annuities_guar()` refuses a stream row naming a point the table lacks, a `j` twice or
outside 1 to `G − 1`, a stream whose claim fell before issue or not before the valuation
date, one that ended before the valuation date, a count that is not a number, zero or
more, and a point that does not hold one row for each stream it is paying past expiry.
`Data.reinst_pipeline()` refuses a pipeline row naming a point the table lacks, a lag twice,
a lag that predates issue, a point without the reinstatement module, lapses, counted or
per policy issued, that are not a number, zero or more, and a point whose two columns are
not the same lives over one count issued: on every lag `reinst_pipeline_init` is `N` times
`reinst_pipeline_frac_init`, `N` the point's `policy_count` over its `cohort_frac_init`
where that share is above 0, and otherwise the ratio at its largest lag, to `1e-12` of the
larger of the two, naming the lines that part.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*, as the W1
  probe found): a bound of the contract, which only refusals read, `issue_age_min`,
  `issue_age_max`, `expiry_age_min`, `expiry_age_max`, `annuity_pv_max` or the 復活 window
  `reinst_window_m`, not a finite number, at NaN bounding nothing and at an infinity
  bounding nothing or its refusal's `int()` raising `OverflowError` in place of the
  message; an infinity of `mort_be_factor` or `sel_lapse_lambda`, which the mortality cap
  would read as certain death, NaN in each staying accepted; `roll_fwd_tol` or `cash_tol`
  not finite, at infinity passing every check and at NaN or minus infinity failing each,
  every check reading `proj_len()` first; and `ln_take_up`, `ln_cap`, `ln_defer_m`,
  `wop_inc_rate`, `wop_rec_rate`, `reinst_rate` or `reinst_lag_m` not finite, on every
  point, where their ranges below are refused on the points that read them. `Data` refuses
  `future_horizon_mth` not finite the same way, and not a whole number of months, which the
  compiled model would cut as it is set;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 20 to 70, a 歳満了 (*sai manryō*) expiry outside `expiry_age_min` to
  `expiry_age_max`, 45 to 90, and a 年金現価保険金額 at issue, the 年金月額 over the
  instalments a claim at issue makes valued at `commute_rate`, above `annuity_pv_max`,
  ¥300,000,000 (`product-spec.md`), which `IncomeTerm_JP_S` does not hold. Below a
  `commute_rate` of 0 the cap is compared by building `v^k` by multiplication, refusing as
  soon as the 年金月額 times `v^k` passes it, since the annuity-certain is at least `v^n`
  there: a rate near −1, at which `v ** n` would overflow and raise naming nothing, is
  refused by the cap, by name;
- a point whose frame ended at or before the valuation date, which owes nothing;
- a point valued at or past the expiry date with a policy in cover, a count or a cohort's
  share above 0;
- a `commute_rate` that is not a finite number above −1, on every point, which values a
  lump sum with the module on or off;
- on a living-needs point, a `ln_take_up` outside 0 to 1, a `ln_cap` that is not a finite
  number, zero or more, and a `ln_defer_m` that is not a whole number of months, zero or
  more: the payout's clamp, `max(0, min(ln_cap, gross))`, keeps `IncomeTerm_JP_S`'s order,
  in which no order of the cap keeps every NaN, so the inputs that would make either side
  NaN are refused;
- on a waiver point, `wop_inc_rate` or `wop_rec_rate` outside 0 to 1, past which the
  monthly rate `1 − (1 − r)^(1/12)` has no real value, which `IncomeTerm_JP_S` projects as
  a complex premium;
- on a reinstatement point, a `reinst_rate` outside 0 to 1, a `reinst_lag_m` that is not a
  whole number of months, 1 or more, where `IncomeTerm_JP_S` raises `DeepReferenceError` at
  0 and projects 6.5 on float keys, and a `reinst_lag_m` past `reinst_window_m`, the
  three-year window;
- with selective lapsation on, a `sel_lapse_ref` that is not a finite number above 0, which
  the loading divides by;
- a reinstatement point in force whose pipeline does not hold exactly one lag for each of
  its last `min(L, duration_mth)` months.

A Reference the frame accepts at a value that is not finite changes a number only on a
point where a check then fails: NaN of the mortality factor and of the loading, the
expense inflation, the four expenses and the initial and renewal commission rates at NaN
or either infinity make the cash flow statement's residual, or the count's, NaN wherever
they reach. Where one reaches no month nothing changes: the mortality factor, the loading
and the acquisition and maintenance expenses on the three points valued at or past
expiry, which carry their streams alone; the inflation on those and on the two points
whose cover ends within a year, NaN or an infinity to the power 0 being 1; and the
loading's reference, which the loading reads only while it is on, on every point. A test
holds each such value on every committed point, naming those points.

## The model points

No row of `model_point_table_sec.csv` or of its companions is typed by hand. Every one is
generated from `IncomeTerm_JP_S` and its table by `tests/jp_sec_support.py`, from the
`IncomeTerm_JP_SEC` entry in its `SEC_SPECS`, and the tests regenerate all three and
compare, so an edit to an `IncomeTerm_JP_S` row reaches them or fails the suite. In the
source repository, `python tools/gen_sec_points.py IncomeTerm_JP_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `IncomeTerm_JP_S`'s worked example, its classes, modes, guarantees and modules |
| 10 | derived | S point 1 at S month 130 | the anchor cell mid-term, 0.526802 in cover, its streams one column |
| 11 | derived | S point 1 at S month 398 | `N − G + 2`: its first stream past expiry, `j = 1` |
| 12 | derived | S point 1 at S month 419 | its last covered month, 22 streams past expiry, its survivors maturing at `t = 0` |
| 13 | derived | S point 1 at S month 420 | the expiry date: no policy in cover, 23 streams past expiry, the companion at its widest |
| 14 | derived | S point 1 at S month 442 | the last month of its frame: one stream, a one-row frame |
| 15 | derived | S point 8 at S month 7 | the reinstatement point, its guarantee its term: its pipeline full, six streams past expiry |
| 16 | derived | S point 8 at S month 61 | the same past expiry: 58 streams, its pipeline of no lapses |
| 17 | derived | S point 7 at S month 64 | the waiver point mid-year, a share waived |
| 18 | derived | S point 6 at S month 302 | the five-year guarantee at its `N − G + 2`, half-yearly, its next premium at `t = 4` |
| 19 | derived | S point 5 at S month 228 | the living-needs point in its final year, barred |
| 20 | derived | S point 4 at S month 100 | the commutation point, which opens no stream |
| 21 | future | S point 7, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the count `IncomeTerm_JP_S` carries into that month before
its reinstatements, its `pols_if_at(d − 1, "AFT_DECR")`, and its state what S carries
there, so the row continues the S projection from there. Its `policy_id` is the S row's
with the month appended, `IG-JP-0001-M130`, and a future row's carries the months to issue,
`IG-JP-0007-F13`. Row `t` of a generated point is month `t + source_mth` of its S point.
The streams hold 123 rows over eight points, and the pipeline 6 lags on each of the two
reinstatement points in force.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`IncomeTerm_JP_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`, each an int
code named as `IncomeTerm_JP_S`'s text (*The compiled model*):

- `BEF_NB`, 0, the count carried in, before month `t`'s new business: the survivors of
  month `t − 1`'s deaths and lapses plus the reinstatements returning at the start of month
  `t`, as `IncomeTerm_JP_S`'s `pols_if` adds them; at `t_entry()`, the first month on the
  books, `pols_if_init()` and that month's reinstatements; 0 from the expiry date on;
- `BEF_DECR`, 1, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, 2, after the month's deaths, before its lapses;
- `AFT_DECR`, 3, the end of the month, 0 in the last month of cover, whose survivors mature.

Any other timing raises. The survivors carried into month `t` are those of month `t − 1`'s
`BEF_DECR` count, which `BEF_NB` forms itself, and takes through the two decrements in one
product, in `IncomeTerm_JP_S`'s order: the same products, so the same numbers, and the chain
of calls from month `t` back to `t_entry()` is one cell a month, where `IncomeTerm_JP_S`'s
`pols_if` chain runs three. The share of the issued cohort in cover, `cohort_frac(t)`, which
loads mortality under selective lapsation, is a chain of its own beside it, one cell a month
too: `IncomeTerm_JP_S`'s count recursion on its one policy issued, opening from
`cohort_frac_init`, with its reinstatements, `cohort_reinst_frac(t)`, out of the frame's
lapses on the share or the pipeline per policy issued, `reinst_pipeline_frac_init`, with no
division. It holds no count, so a count scaled moves none of it, nor the mortality it loads.
On a model just read, at the contract's longest cover, 70 years from issue age 20 under the
five-year guarantee, issued now and 120 months on, every module but commutation and the
loading on, each chain called cold runs one cell a month back to `t_entry()` and 3 to 12
cells more; `IncomeTerm_JP_S`'s cold `net_cf` in the last month of cover runs 2,524 deep
there (JPLIB-SEC-PLAN.md §6.2).

The roll-forward closes as

```
pols_if(t) + pols_reinst(t + 1) − pols_if_at(t + 1, BEF_NB)
    = pols_death(t) + pols_lapse(t) + pols_maturity(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < term_m()`, and outside it, before issue and
from the expiry date on, every count of policies and every flow it carries is zero: no
decrement rate is evaluated there, and no table is read at an attained age or a policy year
the policy does not have in cover. The frame is `in_frame(t)`, `0 ≤ duration_mth(t) <
end_mth()`: the streams in payment, the lump sum a claim would take and the waived share
are defined over it, as `IncomeTerm_JP_S` evaluates them over its frame, and are zero
outside it.

## The streams in payment

The ledger is the product. A claim at policy month `m` opens a stream of `max(N − m, G)`
monthly instalments, its last at policy month `max(N − 1, m + G − 1)`, and
`annuities_if(t)`, the streams paying in month `t`, rolls forward as

```
annuities_if(t) = annuities_if(t − 1) − annuities_ended(t) + annuities_open(t)
```

from `annuities_if_init()` at `t_entry()`, the streams carried in: `annuities_expiry_init`
and every companion row. The streams that made their last instalment in month −1 are not
carried, so `annuities_ended` is 0 at `t_entry()`. At the expiry date, policy month `N`,
every stream of a claim up to `N − G` ends at once: the column's, and those opened on the
books since, summed in `IncomeTerm_JP_S`'s order. Past it, at policy month `N + j`, the
stream of the claim `G` months before ends: `annuities_open(t − G)` where that claim is on
the books, the companion's row `j` where it is carried in, none where it would predate
issue. A point valued at or past the expiry date is projected for the instalments its
streams still owe, and nothing on a policy. `annuities_cum(t)`, the instalments due to date,
restarts at the valuation date, and `check_annuity_total` reconciles it to the streams
carried in and the claims since.

## Departures from IncomeTerm_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
claim month passed as `t` is a policy month, and each recursion opens at `t_entry()` from
the opening state. Nineteen cells are new with running in force, and three more with
compiling, `point_id`, `sex_code` and `rate_class_code` (*The compiled model*); none of
`IncomeTerm_JP_S`'s is gone. The twin identity compares every cell the two share on the
twins of `IncomeTerm_JP_S`'s points, and a cell of `IncomeTerm_JP_S`'s that this model
lacked would fail it.

| Cells | `IncomeTerm_JP_S` | `IncomeTerm_JP_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `is_active`, `in_frame`, new | `N + G − 1` from issue | `end_mth() − duration_mth_init()` from the valuation date; raises outside the contract's bounds, past the frame, in cover past expiry, on a Reference outside its domain and on a short pipeline | The frame starts at the valuation date |
| `issue_age`, `expiry_age`, `guar_m`, `annuity_mth` | raise outside the envelope as first read, `int()` of the guarantee, the steps after rounding | the column; `Data` and `proj_len()` refuse a point the contract does not issue before anything is projected | A refusal names the point up front |
| `pols_if`, `pols_if_at`, `pols_if_init` | a recursion through `"AFT_DECR"`, three cells a month, from the column's 1.0 at `t = 0` | `BEF_DECR`, one cell a month from `t_entry()`, the reinstatements in `BEF_NB`; `pols_if_init()` is 0 unless in force | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `sel_lapse_factor`; `cohort_frac`, `cohort_reinst_frac`, new | `1 + λ max(0, 1 − l(t)/l_ref)`, `l(t)` the count | `1 + λ max(1 − l(t)/l_ref, 0)`, `l(t)` the cohort's share in cover, a count-free chain from `cohort_frac_init` | The loading reads the share of the cohort *issued*, which a point counted from its valuation date would otherwise read as whole; held as a ratio to the count, it would move with the count by an ulp and divide by zero at a count of 0, which a point in cover can have, every policy having claimed or lapsed; its reinstatements before the valuation date are the pipeline per policy issued, `reinst_pipeline_frac_init`, read with no factor; the `max` is written value first, so a NaN stays NaN |
| `pols_reinst`; `reinst_pipeline_init`, `reinst_pipeline_frac_init`, new | `reinst_rate × pols_lapse(t − L)` from `t ≥ L` | the same on the books; where the lapse precedes the valuation date, the pipeline's lag, counted as the policies are, with no factor; 0 where it precedes issue; the lag a float counted to | The lapses still to return, carried in, whatever the count at the valuation instant, 0 included |
| `wop_waived_frac` | 0 at `t ≤ 0` | `wop_waived_frac_init()` at `t_entry()`; on over the frame, as S's | The waived share carried in |
| `annuities_ended`, `annuities_if`, `annuities_cum`; `annuities_expiry_init`, `annuities_guar_init`, `annuities_guar_first`, `annuities_guar_last`, `annuities_if_init`, new | the ledger from issue, its sum at `N` from policy month 0 | the ledger from the streams carried in, the column ending at `N` with the frame's claims, the companion's row `j` at `N + j`; the instalments to date from the valuation date | The streams in payment are history (K14): a stream keeps its claim's election and its key |
| `commute_pp`, `ln_benefit_pp` | `pay_count(t)`, `t` the claim month; `t ≥ N − 12` | `pay_count(duration_mth(t))`; the bar `duration_mth(t) ≥ N − 12`, in cover; 0 before issue, where S's count would pass `N` | The claim month is a policy month |
| `annuity_certain_factor` | divides by `1 − v` | `n` at `v = 1` | At a `commute_rate` of 0 `IncomeTerm_JP_S` raises `ZeroDivisionError` on every point, all of which value a lump sum |
| `prem_due_pp`, `prem_mode_months` | `t % p == 0`; a dict | `duration_mth(t) % p == 0`, 0 outside cover; `Data`'s decode of the mode, by `IncomeTerm_JP_S`'s dict | The payment clock runs from issue; a compiled cell holds no dict |
| `inflation_factor` | `1.01^(policy_year(t) − 1)`, from issue | `1.01^(t // 12)`, from the valuation date | Unit costs in valuation-date yen |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_if(t)` at `t = 0`; renewal from `t ≥ 12` | on `pols_new_biz(t)`; renewal from `duration_mth(t) ≥ 12` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `mort_rate_base`, `mort_rate`, `lapse_rate`, `pols_death`, `pols_lapse`, `pols_maturity`, `pols_payer` | guarded on `t` from issue | zero outside cover, before any table or rate is read | Before issue S's lookups raise at policy year 0 and below the table's ages |
| `mort_rate_base`, `lapse_rate`, `class_factor`, `rate_class` | the tables read as they stand | each table checked by `Data` before a value of it is read, the class factor at the point's class; a mortality read past the table's ages refused by name | A blank rate is NaN, an infinite one certain death under the cap, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_annuity_ledger_resid`, `check_annuity_total_resid` | rebuilt from policy month 0 | rebuilt from the streams carried in and the claims since | The ledger and its total open at the valuation date |
| `check_pay_count_resid` | keyed `t`, a claim month | keyed `m`, the policy month | The same claim wherever the valuation date falls |
| `check_expired_cover_resid` | `t ≥ N` | `duration_mth(t) ≥ N` | Expiry is a policy month |
| `check_pols_roll_fwd`, `check_annuity_ledger`, `check_annuity_total`, `check_expired_cover`, `check_net_cf` | `roll_fwd_tol` and `cash_tol` absolute | the same times `max(policy_count() + annuities_if_init(), 1)` | The residuals are rounding on the count on the books: the streams are in the scale for the ledger, its total and the cash flow statement, whose residuals round on them too, past expiry on them alone; the roll-forward's residual holds no stream, and they only loosen its tolerance, by at most `1 + streams / policies`; at one policy or fewer, `IncomeTerm_JP_S`'s tolerances |
| `claims` | `claims(t, kind=None)`, the kinds by name and, with no kind, their total by `sum` | `claims(t, kind)`, no default: the codes `ANNUITY`, `COMMUTATION`, `LIVING_NEEDS` and `LAPSE`, and the total `ALL`, a loop compensated as `sum` compensates from Python 3.12 | A default and `None` do not compile, and three kinds can be paid in one month, where a total written left to right is not `sum`'s (*The compiled model*); the twin identity compares `IncomeTerm_JP_S`'s `claims(t)` with `claims(t, ALL)` |
| `annuities_ended` at `N` | `sum` of a generator over the claims to `N − G` | the frame's claims to `N − G` in the same order, in the same compensated loop, and the column carried in | A compiled cell cannot run a generator, and the loop is `sum`'s float to the last bit |
| `inflation_factor`, `annuity_certain_factor`, `ln_benefit_pp`, `prem_arrears_pp` | Python's power, which raises `OverflowError` past the largest float | the same power, and Python's own called where it is infinite from a finite base | Compiled, C's `pow` gives an infinity where Python's raises (uslib's *Record — M22*) |
| `sel_lapse_factor` | divides by `sel_lapse_ref` | checks it first, raising `float division by zero` | A compiled division by a C double raises Cython's words, `float division` |
| `result_cf` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Two of the contract's quantities, `reinst_lag_m` and `ln_defer_m`, ship as floats, 6.0,
where `IncomeTerm_JP_S`'s are ints: each is a count of months the projection computes with,
which a compiled model holding it as an int would truncate as it is set, 6.5 to 6, without
a word; as a float it is held as set and refused when not whole, in both engines. The
bounds, `issue_age_min`, `issue_age_max`, `expiry_age_min`, `expiry_age_max`,
`reinst_window_m` and `Data.future_horizon_mth`, stay ints: no formula but a refusal reads
one, so a float set on one changes which points are refused, never a number of a point both
engines accept. Set them as whole numbers.

`IncomeTerm_JP_S`'s own defects are refused here rather than fixed in it, so that the twin
identity and the splice hold without exemptions (JPLIB-SEC-PLAN.md §9 items 7 and 8): a
blank flag, which `IncomeTerm_JP_S` reads as True; a blank premium, NaN in every row; a
negative one, which projects; a blank mortality rate, certain death under its old cap; a
lapse rate past 1, which makes the counts complex; each Reference S projects outside its
domain, the reinstatement lag, the waiver's rates, the living-needs take-up and the
selective-lapse reference among them, and, from the C step, the 復活 arrears' interest at or
below −1, outside an interest rate's range, where `IncomeTerm_JP_S`'s premium is complex at
the shipped lag; and streams in payment below 0. With both settlement modules on,
`IncomeTerm_JP_S` opens `D - (D - LN) - LN` streams a month, 0 but for rounding of either
sign, so its ledger runs on rounding as low as -3.7e-20, which its ledger check passes. This
model computes the same rounding from the same formulas, so the splice reproduces it, but an
opening state holding streams below 0 is refused by name: a count of streams below 0 is no
state a policy holds, rounding or not. Set it to 0.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (JPLIB-SEC-PLAN.md J2, M16).
Compiling changed how each cell reads its inputs and spells its codes, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-12 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points and on the full splice grid, 3,451,312 of
them, every code of each cell among them, was this one's, bit for bit, when the change was
made. Cell by cell, at every argument a full modelx sweep evaluates and at every code, the
compiled model computes what modelx computes, bit for bit, on the committed points, on the
points of the splice grid, which take the branches they do not, at the contract's longest
cover, where the cap on mortality binds, on a reinstatement point counting no policy in
cover, where three kinds of claim and the ledger's rounding meet, on keys written as floats
and on assumption tables longer than the contract. The compile tests hold it so on x86-64,
and to 1e-12 relative elsewhere, where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py income_guarantee                       # in place, beside the model
python build_sec_cy.py income_guarantee --out /tmp/income     # elsewhere, with the CSVs
```

The tool exports the model to `IncomeTerm_JP_SEC_nomx/`, the Python package modelx's
`export` writes, which runs without modelx. It copies the CSVs beside the export when it
builds anywhere but here, because the package reads the CSVs of the directory that holds it.
It then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `IncomeTerm_JP_SEC_nomx_cy/`, whose spaces are C
extension types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/income_guarantee")     # the directory holding the build
from IncomeTerm_JP_SEC_nomx_cy import mx_model as model
model.Projection[9].result_cf()                     # point 10, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about a minute and a half with gcc, 91 s here, and needs modelx-cython,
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
`Term_JP_SEC` before this model:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[9]` is point 10, and `point_id()` returns the label,
  which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element: `guar_m()`
  is `int(data.guar_m()[idx])`. Compiled, the vector is a typed memoryview, and the read
  is a load from memory. The three columns of opening state are vectors too, and so are the
  two companions, the streams past expiry by point and `j` and the 復活 pipeline by point
  and lag.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the sex into the row of the mortality
  table it selects, `sex_code`, M 0 and F 1; the rate class into the element of the class
  factors it selects, `rate_class_code`, `nonsmoker_preferred` 0 to `smoker_standard` 3;
  the premium mode into the months between payments, `prem_mode_months`, 1, 6 or 12, by
  `IncomeTerm_JP_S`'s own dict; and each module flag into an int. Each decodes as
  `IncomeTerm_JP_S` reads the column, which a test holds on every value a column can hold,
  and what it cannot hold it refuses (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from the table's first age, `mort_age_first`, so that the index is
  the age less the first, 70 wide as shipped: sized by the table's own ages, which `Data`
  holds to one row an age, it pads nothing below the first, so that a table moved whole to
  far ages is no wider (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*); the lapse
  rates `lapse_table_array`, by policy year, padded at year 0; the class factors
  `class_factor_array`, by class, as the table holds them, beside the normalization's
  residual, `class_factor_norm_resid`, the mix-weighted mean less 1, which
  `check_class_factor_norm` reads, `IncomeTerm_JP_S`'s own pandas sum; the streams past
  expiry `annuities_guar_init`, by point and `j`, padded at `j` 0 and past each point's
  last; and the pipeline's two columns, by point and lag, padded at lag 0 and past each
  point's last lag, beside each point's count of lags and its last. The padding holds NaN,
  and nothing reads it. The one cell that reads each table checks its key against the
  table's extent first: `mort_rate_base` either side, `annuities_guar_init` from the
  point's first `j` to its last, and the pipeline's two accessors from lag 1 to the
  point's last. `lapse_rate` holds the policy year at the table's last above, as
  `IncomeTerm_JP_S` does, and reads in cover alone, where the year is 1 or more.
- **The 復活 pipeline, in counts and per policy issued.** The lapses yet to return are
  held twice: counted as the policies are, `reinst_pipeline_init(lag)`, which
  `pols_reinst` reads with no factor, and per policy issued,
  `reinst_pipeline_frac_init(lag)`, which the cohort's share, `cohort_reinst_frac`, reads
  with no factor. Neither divides by the count in force, so a point counting no policy in
  cover brings its lapses back into its count and its share, compiled as in modelx, which
  a compile test holds under a cap binding mid-term and with every survivor lapsing in
  policy year 2. `Data` holds the column per policy issued from 0 to 1, a share of the
  issued cohort, as it holds `cohort_frac_init`. This is the form Term's 復活 pool takes
  after this model (JPLIB-SEC-PLAN.md §7).
- **Codes.** A timing or a kind, which `IncomeTerm_JP_S` spells as text, is an int
  Reference named as the text: `BEF_NB = 0`, `BEF_DECR = 1`, `BEF_LAPSE = 2` and
  `AFT_DECR = 3`, in the order of their instants within the month, and `ANNUITY = 0`,
  `COMMUTATION = 1`, `LIVING_NEEDS = 2` and `LAPSE = 3`. A call reads as before, less the
  quotes: `pols_if_at(t, BEF_DECR)`. A string argument would give the cell a dictionary for
  a cache, where a code indexes a C array, so codes are numbered from 0 without a gap.
- **The claims total, a code of its own.** `IncomeTerm_JP_S` totals the four kinds as
  `claims(t)`, its `kind` defaulted to `None`, with Python's `sum`. A default compiles as a
  keyword parameter the typing guard refuses, and `None` is no C integer, so the total is
  `claims(t, ALL)`, `ALL = 4`, and `net_cf` reads it. Three kinds can be paid in one month,
  the instalments and both lump sums, where both settlement modules are on, and there a
  total written left to right is not `sum`'s, which compensates from Python 3.12. So the
  total is a loop over the four kinds in `IncomeTerm_JP_S`'s order, compensated as `sum`
  compensates floats, Neumaier's improvement of Kahan's summation, and a test holds it to
  `IncomeTerm_JP_S`'s by its bits, on months where none, one, two and three kinds are paid.
- **The sums, written out.** At the expiry date `IncomeTerm_JP_S` ends together the streams
  of every claim up to policy month `N − G`, `sum` over a generator of up to 817 terms,
  which a compiled cell would run as a Python object. `annuities_ended` sums the frame's
  claims to `N − G` in the same order, in the same compensated loop, and adds the streams
  carried in, 0.0 on a twin, so that it returns `IncomeTerm_JP_S`'s number to the last bit,
  which a test holds by `float.hex` on every twin. On Python 3.11, whose `sum` adds left to
  right, `IncomeTerm_JP_S`'s sums part from these in their last bits, the total where three
  kinds meet and the streams ending at expiry on seven of the nine twins, and with them the
  three residuals that rebuild the ledger, the instalments to date and the cash flow
  statement out of those streams, each a rounding about zero, by at most 2.1e-17, 4.4e-16
  and 1.2e-13: the twin identity compares those three there at an absolute floor of 1e-9, no
  other cell moves at 1e-9, and the bit tests skip there, naming Python 3.11. The ledger's
  rounding of either sign with both settlement modules on, `D − (D − LN) − LN` streams a
  month, is computed from the same subtraction in the same order, and compiles to the same
  bits.
- **No Python call kept.** No formula outside the reporting cells calls a Python builtin
  outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and `range`, which
  Cython turns into C on C numbers, and the checks' `all` over a `range`, which it turns
  into a loop. Every `int` is of a C integer, an element of an int64 vector or an int
  Reference.
- **Powers past the largest float.** Python's float power raises `OverflowError` past the
  largest float, where C's `pow` gives an infinity. Expense inflation, the annuity-certain
  that values a lump sum, the living-needs payout's six months' discount and the 復活
  arrears' growth each call Python's own power where theirs is infinite from a finite base,
  so that the compiled model raises the platform's message as modelx does (uslib's
  *Record — M22* form), rather than carry an infinity on. The annuity-certain's cannot
  overflow on a point `proj_len()` admits, since the 年金現価 cap refuses, without forming
  the power, every `commute_rate` at which it would; the others take an input far outside
  the product. A test reaches each.
- **A zero divisor, checked.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. So
  `sel_lapse_ref`, which the selective-lapse factor divides the cohort's share by in every
  month in cover while the loading is on, is checked first, and raises Python's words in
  both engines, as `IncomeTerm_JP_S` raises them. Every other division is by a constant, by
  `1 − v` where the annuity-certain returns `n` at `v = 1`, or, in `Data`, by the mix
  weights' sum, which `Data` refuses at 0.
- **A domain the C step chooses.** `reinst_int_rate`, the 復活 arrears' interest, is read
  on every point, whose premiums carry the arrears' growth, `(1 + i)^(reinst_lag_m / 24)`,
  with the module on or off. `proj_len()` refuses a rate that is not a finite number above
  −1, on every point, naming it, in both engines: an interest rate's own range, as
  `commute_rate`'s is. It is a domain chosen, not one a real result asks for, wider than
  uslib's rule of refusing only where Python has no real result: at −1 the growth is 0.0
  in both engines, and below −1 it is real at a whole power, at a lag of 24 months, and
  complex in `IncomeTerm_JP_S` only at a fractional one, at the shipped 6, where a
  compiled one would be NaN.
- **Reporting cells stay Python.** `model_point()`, the label accessors `sex()`,
  `rate_class()` and `premium_mode()`, and the two reports return a table row, text and
  DataFrames, for a reader, for `run_sec.py` and for the comparison with
  `IncomeTerm_JP_S`. No other cell calls them, so they cost the projection nothing. Each
  label validates its column, as `IncomeTerm_JP_S`'s does, so each returns text or raises,
  and compiles to `str`. The seven checks compile to C, each a `bint`.

The `Data` docstring lists its 32 vectors, arrays, extents and counts and its one residual,
each with the column or file it comes from. The eight readers stay Python, returning
DataFrames, a Series and a path, and no `Projection` cell but `model_point()` reads them.
Every other cell of `Projection`, 89 of its 95, returns a C `bint`, `long long` or `double`,
and caches a single value, or a C array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,021 by `t`, of `double`, `long long` or `bint` | the 43 cells of `t` alone: every count, rate, factor, premium and cash flow; the streams in payment, opened, ended and to date; the policy clock, its years and the attained age; the checks' residuals; and the flags `is_active` and `in_frame` |
| a C array of 1,021 by 5 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 899 by policy month | `pay_count(m)`, `pay_end(m)` and `check_pay_count_resid(m)` |
| a C array of 841 by instalments | `annuity_certain_factor(n)` |
| a C array of 60 by month past expiry | `annuities_guar_init(j)` |
| a C array of 37 by lag | `reinst_pipeline_init(lag)` and `reinst_pipeline_frac_init(lag)` |
| one `bint`, `long long` or `double` | the 37 other cells without a parameter: the point's numbers, flags and opening state, the streams carried in, the ends of its frame, the class factor, the commutation's discount and the arrears' growth, and the seven checks |
| a Python object, or `str` | the six reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell
the run never calls compiles as a Python object. So `sample_sec.py` runs the two reports
and the seven checks on every committed point, and then the cells no report reaches:
`model_point()` and the three label accessors, which only a reader asks for; `point_id()`,
which only a refusal names; the cohort's share in cover, `cohort_frac(t)`, and through it
its reinstatements and the pipeline per policy issued, which only the selective-lapse
loading reads, off as shipped; and the count at `AFT_DECR`, which no formula reads, each in
every month of the frame and the month after it. It runs the committed points alone: the
export reads the CSVs of the directory the build is made in, which in place is the product
directory. The committed points leave branches untaken: the selective-lapse loading, a
living-needs payout beside a commutation, the cap on mortality, a power past the largest
float and a zero divisor. That still types every cell, because every branch of a cell
returns the one type its others return, a count a float in every branch, `0.0` or `False`
outside cover, and on points that take those branches the compiled model computes modelx's
numbers (above). The sample also raises the recursion limit, which modelx raises and its
export does not (*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and
in the month after it, `t = proj_len()`, which the roll-forward reads and the compile
tests' full sweep evaluates every monthly cell at; plus one because the index starts at
0, and no more, which a test holds to the spec's own derivation:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,021 | 1,020. The longest cover is 70 years, from `issue_age_min`, 20, to `expiry_age_max`, 90, 840 months, and the longer guarantee's run-off past it 59 months: a frame from issue of 899 months, which issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, ends at 1,019 months, `t = 0 … 1,018`; the month after it, 1,019, has a roll-forward residual that reads the count carried into 1,020 |
| `t`, `timing`; `t`, `kind` | 1,021 by 5 | `t` as above, by the four kinds and their total, and by the four timings, widened to the kinds' 5: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2). So the timing 4, inside the width, is a code `pols_if_at` refuses, in either engine |
| `m` | 899 | 898: the policy month of a claim in the frame's last month, which values its lump sum at `pay_count` of that month; `check_pay_count` reads the months of cover |
| `n` | 841 | 840: the instalments a claim at issue makes on the longest cover; a claim makes at most the cover's months and at least the shorter guarantee's 24 |
| `j` | 60 | 59: the months past expiry the longer guarantee's last stream runs, on the menu's 60 months |
| `lag` | 37 | 36: a lapse lies at most `reinst_lag_m` months before the valuation date on a point that reads its pipeline, and `proj_len()` holds the lag within `reinst_window_m`, 36 months |

`proj_len()` refuses an issue age below `issue_age_min`, an expiry above `expiry_age_max`
and a reinstatement point whose lag is past `reinst_window_m`, in modelx as compiled, and
`Data` a guarantee off the menu and a point issued more than `future_horizon_mth` months
ahead, so no report on a point the model projects runs past these caches. Those three
References, the menu and the horizon are the contract the sizes are derived from; the
assumption tables bound none, since each cell reads them through `Data`'s arrays, sized
from each file, which a compile test holds on tables running from age 0 to 120 and to
policy year 100. Lower `issue_age_min`, raise `expiry_age_max` or `reinst_window_m`, widen
the menu past 60 months or lengthen the horizon, and a report runs past the caches in the
compiled model alone: an argument past its size raises `IndexError`, naming nothing, where
modelx projects. Each needs the sizes derived again, as `spec_sec.py` derives them, and a
rebuild; a longer horizon, `t` raised to 12 × 70 + 59 + the horizon + 2.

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
integers truncate where Python floors, which only a full sweep would meet, through a
future point's `policy_year(t)` and `age(t)` before issue, and `boundscheck=False` or
`wraparound=False` would change what an `idx` outside the table reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of
686,464 bytes, the type's basic size, which holds every cell's cache, and deleting it,
`del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference
cycles, and only Python's cyclic collector frees it. That is why `run_sec.py --block`
collects after each release, in its frame pass and in its projections (*Run it*, above),
and a test runs the compiled runner on the committed points and finds no ItemSpace but the
base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no
limit raised: the deepest call the contract allows runs under a limit of 25. What it needs
is stack. A cold `net_cf` at the contract's longest cover, a point issued at 20 and covered
to 90 under the five-year guarantee, every module but commutation on, now or 120 months on,
runs the chains back to `t_entry()`: in the last month of cover the count's, 849 cells
deep in modelx, one cell a month and 10 more, and in the last month of the frame, past
cover, the streams', 910 deep, one a month and 12 more, which a test holds. Compiled with
gcc, with every switch that ships off on, the first needs the more stack, between 216 and
224 KiB: it ran on a thread of 224 KiB and not of 216, and the count's own head on one of
216 and not of 208. The second needs between 160 and 168 KiB, the streams in payment and
the instalments to date, each called cold on its own, between 152 and 160, the cohort's
share, whose chain is the second in the C stack, beside the count's, between 160 and 168,
and the waived share between 168 and 176. That leaves the stack below more than four times
what the deepest chain needs, where JPLIB-SEC-PLAN.md K15 asks for twice. A test runs every
chain head at the longest cover in a thread of 1 MiB, the stack Windows gives a program's
main thread unless the program is linked for more, and again on the main thread, which is
where `run_sec.py --cython` runs. MSVC's frames may be larger than gcc's, and the
`cython_jp` CI job, which runs the test on Windows too, is the check on them. The export
recurses in Python instead: the same calls need a recursion limit of 1,843 there in the
last month of the frame and 1,723 in the last month of cover, and the reports and checks,
which run in ascending `t`, need 128, so `sample_sec.py` sets 8,000.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table or of either companion, each assumption table a reader cannot
read, each point the frame refuses, each module rate refused, a key read beyond a table,
either side, and what the vectors cannot hold, in a cell typed `long long` or `double` as
in a Python one.

A message prints each Reference as the compiled model holds it: a rate, the 復活 lag and the
living-needs deferral as a float, and an age bound or the window as an int. So a rate or a
lag written as an int, 2 or 7, or a bound written as a float, 31.0, gives one message in
both engines, which a test holds for each Reference a refusal prints: the four module rates,
`commute_rate`, `reinst_int_rate`, `ln_cap`, `ln_defer_m`, `sel_lapse_ref` and the lag each
refused once written as an int, printed as `float()` prints it. Each bound, `issue_age_min`,
`issue_age_max`, `expiry_age_min`, `expiry_age_max`, `reinst_window_m` and `Data`'s
`future_horizon_mth`, is an int, a C `long long` compiled, and a float set on one is
truncated as it is set: `issue_age_min` 20.5 runs compiled as 20, which admits an issue age
of 20 that modelx refuses, and the horizon 12.5 as 12 and −0.5 as 0, which `Data` refuses
as not a whole number of months. That changes which points are refused, and never a number
of a point both engines accept, since no formula but the refusals reads a bound. So set
each bound as a whole number. Not one may be NaN or an infinity: modelx refuses each by
name on every point, the horizon in `Data`, and the compiled model raises as one is set,
naming nothing, before anything computes, which a test holds.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; an issue
  age, an expiry age or a duration `2**53` or more in size, which an int64 vector cannot
  hold whole and numpy would cast without a word; a pipeline's lapses per policy issued
  above 1; and, as since the in-force step, a code that names no sex, premium mode or rate
  class, and a module flag other than 0 or 1. A key written as a float, an age `35.0`, is
  read by its value, as `IncomeTerm_JP_S`'s lookups match it, and an assumption table's key
  `2**53` or more in size is refused, naming the file, the column and its lines.
- A key beyond a table, by the one cell that reads it, where `IncomeTerm_JP_S`'s lookup
  raised `KeyError`: `point_id 1: mort_table.csv has no rate at attained age 30`, from
  `mort_rate_base`, on a table that starts at 31, and the same at an age past its last; a
  stream past expiry a point does not hold, below its first `j` or past its last, from
  `annuities_guar_init`; and a lag a point's pipeline does not hold, below 1 or past its
  last, from either of the pipeline's accessors.
- A `reinst_int_rate` that is not a finite number above −1, on every point (above).
- A power past the largest float, with the platform's `OverflowError`, and a divisor of 0,
  in Python's words, by the cell that meets it (above).
- A timing or a kind no cell takes, by the cell, as `IncomeTerm_JP_S`'s are:
  `invalid timing`, `invalid kind`.

An argument outside a cache raises `IndexError` in the compiled model alone:
`net_cf(1021)` or `net_cf(-1)`, which modelx answers with 0, the month being outside the
frame; `pols_if_at(t, 5)` and `claims(t, 5)`, which modelx refuses as a timing and a kind
it does not take; `annuities_guar_init(60)` and the pipeline's accessors at lag 37, which
modelx refuses as a stream and a lag the point does not hold; and `pay_count(899)` and
`annuity_certain_factor(841)`, which modelx computes. An `idx` past the last row is refused
in both, with an `IndexError` at the first read of a vector, and `Projection[-1]` reads
every vector at its last element in both, so it is the table's last point, under that
point's own `point_id()`; the compiled refusal test holds both against modelx.

An annual mortality above 1 is not refused but capped, in both: `mort_rate` caps the
product at 1, as `IncomeTerm_JP_S` does, and a compile test holds the two engines equal on
points where the cap binds, new business and in force, one of them opened with a policy
where `IncomeTerm_JP_S` counts none. A NaN would stay NaN through the cap, in both, which
the compiled model computes as a comparison that keeps the value unless the bound is
smaller.

### Speed

`python tools/bench_sec_cy.py jplib/income_guarantee` builds the model into a temporary
directory and times one block run on three engines: modelx, the export and the compiled
model. Each engine runs the committed table repeated, in a process of its own, as
`run_sec.py --block` runs a block, each point projected and then released, and the two
companions repeated with it, each copy's rows under its own points. `net_cf` is `net_cf(t)`
summed over the frame, the projection alone, as `basiclife/BasicTerm_SC` is timed on its
`pv_net_cf()`; `result_cf` is the report `run_sec.py` prints, which builds a DataFrame for
each point. Each run of the tool takes the fastest of three runs of each engine and loop.
The tool was run on one build of the model, `--build`, until three of its runs had every
engine's run start at a 1-minute load below 2, as the tool's own line reports it, and each
time below is the median of those three, with the range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,006 | 0.171 ms (0.157–0.181) | 0.735 ms (0.729–0.791) | 88 MB |
| export | 609 | 2.14 ms (2.13–2.15) | 2.64 ms (2.60–2.72) | 88 MB |
| modelx | 126 | 70.0 ms (69.7–73.8) | 74.5 ms (73.8–76.2) | 110–111 MB |

On `net_cf` the compiled model runs 12.6 times its export (11.8 to 13.5 over the three),
and on `result_cf`, where building the DataFrame takes about three quarters of its time,
3.6 times (3.3 to 3.7); it runs 409 times modelx on `net_cf` (385 to 470) and 101 on
`result_cf` (96 to 101). A point costs a fifth to a quarter of one of `Term_JP_SEC`'s on
every engine: the committed points' frames average 196 months, where Term's average 330,
and a month here carries no sum over a pool's 36 vintages. The release keeps a block flat:
the compiled model's peak grew by less than 0.1 MB over its 6,006 points in every run,
where modelx's grew by 22.5 to 23.1 MB over its 126. Reading the six files and building
every `Data` vector and array for those points took 0.08 to 0.09 s, and asking every point
for its frame, the runner's first pass, 0.08 to 0.10 s. Every engine, loop and run summed
`net_cf` over a copy of the table to the same −1,399,652.223, to 1e-9 relative.

Measured on 2026-12-01 on a shared machine: 4 CPUs (an Intel Xeon at 2.10 GHz), each
engine's run starting at a 1-minute load between 1.45 and 1.96, other agents' work beside
it, a fourth run of the tool set aside for a start at 2.25; Linux, Python 3.13.18 and gcc
13.3.0, with modelx 0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas
3.0.5, on one build of the model, `--build`. The times are upper bounds: other work shared
the machine throughout.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`IncomeTerm_JP_S`'s nine points, every cell `IncomeTerm_JP_S` caches agrees with this
model's at the same arguments, to 1e-9 relative with no absolute floor, the residuals
among them, so every golden of `tests/test_income_guarantee_jp.py` holds here with no
number copied. It also holds the family's other rules: every frame opens at `t = 0`,
`pols_if` is the `BEF_DECR` count, new business enters once, and nothing happens before
issue.

`tests/test_income_guarantee_jp_sec.py` holds the rest:

- **The splice**: each S point and seven variants, restated in force at months that
  straddle the product's events — the first month, the half-yearly premium and a full
  pipeline, the anniversary and the annual premium, the last lapse row, the last claim
  whose stream ends at expiry, the first past it and the companion's first row, the
  living-needs cap ceasing to bind, the final-year bar, maturity, the run-off past expiry
  and a one-row frame — continues its S projection from there, in every cell, with the
  selective-lapse loading switched on and expense inflation at 0. The variants put living
  needs on the anchor cell, the waiver and 復活 on an annual payer, the waiver on the
  five-year guarantee, 復活 on the anchor cell, living needs and the waiver where the
  guarantee is the term, both settlement modules together, and a guarantee longer than
  the term.
- **A point counting no policy in cover**: the reinstatement point restated at 25, 26
  and 29 under a mortality cap binding from policy month 24, and at 13 and 15 under a
  lapse rate of 1 in policy year 2, each counting no policy in cover and holding lapses
  yet to return, continues its S projection in every cell, those lapses coming back into
  cover.
- **Another lag**: the 復活 points restated under lags of 3 and 36 months, 36 the window,
  continue S's projection under that lag in every cell; a lag of 1, with one pipeline
  line, and a lag equal to the window are read.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the contract's longest cover, and no cell a chain
  recurses through formats a refusal, whose code a compiled frame would hold at every level
  of the chain.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count on the
  books, policies, streams and lapses yet to return, scaled by 2.5 with the loading on
  scaling every flow and moving no per-policy value, the pipeline per policy issued among
  them, bit for bit, and the checks closing on ten million policies.
- **Validation**: each malformed table, companion or assumption table refused by name, a
  guarantee off the contract's menu and a 年金月額 off its steps among them, each bound of the
  contract refusing the value just past it, and a twin once the bound moves past it, each
  module's Reference refused outside its domain, the reinstatement lag and the 復活 arrears'
  interest among them, a `commute_rate` near −1 refused by the 年金現価 cap rather than by an
  overflow, a pipeline's lapses per policy issued above 1, the pipeline's two columns held
  to one count issued for each point, a point's lapses per policy issued doubled and a lag
  3e-12 off refused, 5e-13 off and a count doubled with its lapses read; each Reference
  refused alike on every point where the W1 probe found a value read as another, a check
  vacuous or a refusal unformable, the message whole on an extract labelled otherwise than
  by position, and each value no point refuses failing a check or changing no number on
  every committed point, the points where none changes named; and every state
  `IncomeTerm_JP_S` reaches accepted in force, but the streams below 0 its rounding reaches
  with both settlement modules on, set aside and shown refused by name.
- **Regeneration**: the committed table and companions are what the generator makes of
  `IncomeTerm_JP_S` today.
- **History**: the streams in payment read and not recomputed, a commutation elected after
  them leaving them in payment, each stream past expiry keeping its key at every valuation
  date; the pipeline, the waived share and the cohort's share read at the valuation
  instant, a reinstatement or incidence rate changed at the valuation date reaching back
  over no month already run.
- The run-off past expiry; the zero discount; the cap on mortality binding through the
  product in both models, and a NaN that reaches a bound staying NaN; every check failing a
  residual that is not a number, at either end of its own range, and a NaN mortality factor
  and a NaN and an infinite expense inflation making one NaN; the values outside cover and
  outside the frame; the block; an in-force extract without the generator's columns; the
  runner; the docstrings; and what the default run's core of the splice grid reaches.
- **The C step's representation**, in modelx, in seconds: `claims(t, ALL)` is
  `IncomeTerm_JP_S`'s total by its bits on every twin's month, on months where none, one,
  two and three kinds are paid, and the streams ending together at expiry are
  `IncomeTerm_JP_S`'s sum by its bits on every twin, each bit test skipped on Python 3.11,
  whose `sum` adds left to right; every value each text column can hold decodes as
  `IncomeTerm_JP_S` reads it, each fraction of an issue age above .5 so that a decode that
  rounded would part; each padded array holds NaN where no file does and nothing else, and
  its one reader refuses a key outside it at both ends, the streams past expiry and the
  pipeline's two columns among them; the mortality array is held from the table's first
  age, so that on a table moved whole by `2**40` it is the shipped array and the first
  point is refused by name; each `Data` vector is the int64 or float64, of the shape and
  from the column or file, the `Data` docstring's table states, each code the value the
  `Projection` docstring's *Codes* states, and each parameterless cell returns a Python
  number; `spec_sec.py`'s sizes and `sample_sec.py`'s recursion limit are what their
  comments derive; the runner rebuilds in place exactly when a source is newer than its
  build; a label the vectors cannot hold and a code no cell takes are refused; and the zero
  divisor and each power past the largest float raise what `IncomeTerm_JP_S` raises, and a
  power from an infinite base returns what it returns, its every column S's in cover.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, at the contract's longest cover,
  where the cap on mortality binds, on a reinstatement point counting no policy in cover,
  where three kinds of claim and the ledger's rounding meet, on keys written as floats, on
  assumption tables longer than the contract and from an expense inflation that is NaN or
  infinite, bit for bit on x86-64; `Data`'s mortality array, on a table moved whole by
  `2**40`, is modelx's, the shipped array; it refuses what modelx refuses, message for
  message, every refusal of the in-force suite among them and every float Reference not
  finite, and raises `IndexError` past its caches and past the table's last row; an int
  Reference set to NaN raises `ValueError`, and one set to an infinity `OverflowError`, as
  it is set, naming nothing; the deepest cold call of every chain at the longest cover runs
  on a stack of 1 MiB and on the main thread; a Reference set late clears no cache; and
  `run_sec.py --cython` prints what modelx prints. A test with no compiler holds every C4
  comparison's `also` to the codes each cell takes in modelx, row by row.

The default run covers a core of the splice grid; `JPLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #jplib-std
<!-- END generated citation links -->
