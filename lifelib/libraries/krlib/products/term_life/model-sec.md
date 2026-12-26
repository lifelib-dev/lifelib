# In-Force Implementation Notes

**Status:** Draft, 2026-12-20. `Term_KR_SEC` is [`Term_KR_S`](model.md) taught to project
from a valuation date. Besides policies issued at that date, it takes policies already in
force there, in any month of any 보험기간 (*boheom gigan*, policy term) or 갱신형
(*gaengsinhyeong*, renewable) cycle, and policies to be written in the ten years after it,
as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the
one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`: the same formulas compile under modelx-cython, from
`sample_sec.py` and `spec_sec.py` beside the model (KRLIB-SEC-PLAN.md KR2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Term_KR_S` on another time axis, and it reads `Term_KR_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, and so are the
> anchor cell's ₩15,080 a month and the 갱신형 renewal ladder [S12] [S7]; everything
> else is a **[std]** standardization, the mortality table a documented construction.
> Replace them with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/term_life/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/term_life/run_sec.py 15         # point 15: the 갱신형 anchor in force 130 months
python products/term_life/run_sec.py --block    # every model point, summed row by row
python products/term_life/run_sec.py 15 --cython # point 15 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute and a
half, and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer
than the build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints the twelve rows `run.py` prints for `Term_KR_S`'s point 1, with the
policy counts behind them. Three lines to the same thing for point 15:

```python
import modelx as mx
model = mx.read_model("products/term_life/Term_KR_SEC")
model.Projection[14].result_cf()     # point 15, the table's fifteenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `Term_KR_S`'s takes a `point_id`: `Projection[14]` is point 15, the 갱신형 anchor
in its second cycle, and its `point_id()` says so. `result_cf()` has `Term_KR_S`'s columns —
`pols_if`, `premiums`, `claims_death`, `claims_acc_death`, `claims_accel`,
`claims_maturity`, `claims_lapse`, `claim_expenses`, `expenses`, `commissions` and `net_cf`
— with one row per month from the valuation date, `t = 0 … proj_len() − 1`. `result_pols()`
sets out the counts behind it on the same rows: `Term_KR_S`'s columns, with `pols_new_biz`,
the policies issued in the month, second.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "jeonggi boheom", the
renewal structures "gaengsin" and "bi-gaengsin", the age basis "boheom nai", and amounts
are in KRW.

The runner is jplib Term's, and `--build DIR` runs a build made elsewhere (*The compiled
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
  1`, the lapse curve's year, `age(t) = age_at_entry() + duration_mth(t) // 12`, the
  attained 보험나이 (*boheom nai*, insurance age) the mortality table is read at, and the
  renewal index `k = 1 + (duration_mth(t) // 12) // n` on a 갱신형 point. `end_mth()` is
  `Term_KR_S`'s frame from issue on that clock, the policy month cover ends at.
  `BasicTerm_SE` reaches the same numbers by adding one a month, a recursion as long as
  the frame; the closed form needs no such chain of calls.

Point 15 is the 갱신형 anchor in force 130 months. At `t = 0` it is in policy year 11,
its second cycle, at attained 보험나이 50, and its frame has 350 rows, `t = 0 … 349`;
`Term_KR_S` projects the same months as its rows 130 to 479. Its second cycle ends at
`t = 109`, policy month 239, and its third, priced at today's scale, starts at
`t = 110`. Point 23 is the same anchor to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are
zeros, and its frame has 493 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained 보험나이; the lapse curve by policy year over the 납입기간 (*nabip gigan*, premium-paying period); the renewal index, and through it the premium of each cycle and the months it renews in; the renewal decline in a cycle's last month; the months the premium is payable in, to 납입완료 (*nabip wallyo*, the end of premium payment); the waiver's reset in a renewed cycle's first month; renewal commission from the second policy year; the commission at 갱신 in a renewed cycle's first month; the maturity at the end of cover | expense inflation, `inflation_factor(t) = 1.02^(t // 12)` |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in valuation-date won, for every point alike. Acquisition,
₩120,000 per policy issued, and the initial commission, 60% of the first cycle's annualized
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
`Term_KR_S` computes: every cell the two models share agrees at every argument `Term_KR_S`
evaluates in its sweep, but two whose meaning changed, `pols_if_init()`, now the count
already in force at the valuation date, 0 for new business, and `model_point()`, a row of
another table; and `result_pols()`, which gains `pols_new_biz`. Beyond those arguments one
cell departs where no formula reads it: on a 갱신형 point, `cum_prem_pp(t)` from the first
갱신 on, which `Term_KR_S` sums over the premiums each cycle was priced at and this model,
reading it on a 만기환급형 alone, takes as the month's premium times the months.
`Term_KR_S` charges acquisition and the initial commission on the count in force at
`t = 0`, which on such a point is the count issued, so the two agree at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Term_KR_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and
two columns of opening state; the 부활 (*buhwal*, reinstatement) pool goes in a companion,
`lapse_pool_sec.csv`. Each is measured at the **valuation instant**, the start of month 0,
after month −1's reinstatements and before any month-0 event. An event that falls at the
valuation date itself is month 0's, the projection's first, made at the References and the
tables of the valuation date, as it is on a policy issued then, and is not history
(USLIB-SEC-PLAN.md D6, precised at its M7): on a point valued in the first month of a
renewed cycle, that 갱신 is priced at today's scale, the waiver resets and the commission
at 갱신 falls at `t = 0`. Each column is what the policy has had, never re-derived from a
Reference or a table, which is an assumption from the valuation date on, so that an
assumption changed there reaches back over no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0, after month −1's reinstatements; for any other, its issue month | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `premium_mth_pp_init` | whole won a month, above 0 | the start of the 보험기간 under way, at the scale then in force | the monthly premium of the 보험기간 under way, one cycle on a 갱신형 point and the whole term on a 비갱신형 (*bigaengsinhyeong*, non-renewable) one: history, since rate cards, the class table, the mortality table behind the unpublished cells and the 적용이율 (*jeogyong iyul*, pricing rate) are repriced; present only on a point in force whose term under way began before the valuation month, and blank elsewhere, where the term under way, if any, starts at the valuation date or later and is priced at today's scale |
| `wop_waived_frac_init` | a share of the policies in force, 0 to 1 | the start of month 0 | the share whose premium is waived under the 보험료 납입면제 (*boheomryo nabip myeonje*, premium waiver); 0 without the waiver, in a 갱신형 cycle's first month, where it resets [S6], and from 납입완료 on. The 장해 (*janghae*, disability) test sits in the trigger, so there is no deferral and no pipeline |

The companion `lapse_pool_sec.csv` is keyed `(point_id, lag)` and holds, for each point in
force, one row for each of its last `min(W, duration_mth)` months, `W` the 부활 window in
months, 36.0 as shipped [S2]:

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `lag` | whole months, 1 to `min(W, duration_mth)` | — | the vintage: the lapses of the policy month `lag` months before the valuation date |
| `lapse_pool_init` | lives, counted as the policies are, 0 or more | the start of month 0 | that vintage's lives still in the 부활 window, after the reinstatements of the `lag − 1` months since, `L(d − lag)(1 − ρ)^(lag − 1)`, `L` the lapses as `policy_count` counts the policies and `ρ` the monthly reinstatement rate |

Every point in force carries its pool, whether the reinstatement module is on or off, as
`Term_KR_S` tracks and publishes the pool either way, and a Reference can switch the module
on at the valuation date (KRLIB-SEC-PLAN.md §9 item 12). The pool is measured at the
valuation instant, not at each vintage's lapse: held as the lapses, the months already run
would be run again at today's reinstatement rate. It is not a ratio to the count in force,
so a point in cover that counts no policy in force keeps the lapses its pool can take back,
and reinstates them. It has one column where jplib's Term carries two: `Term_KR_S` has no
selective lapsation, so no share of the issued cohort reads the pool, and the same lives per
policy issued would have no reader.

The model reads every column of `model_point_table_sec.csv` but five, `policy_id`, `note`
and the three that record where the generator took each shipped row from, `row_kind`,
`source_policy_id` and `source_mth`: no cell or check reads them, and an administration
extract need not carry the generator's three. `run_sec.py`'s report reads those three where
the table has `row_kind`, to name the row of `Term_KR_S`'s table each point was taken from,
and leaves that out where the table has none; a table with `row_kind` but without either of
the other two meets `KeyError` there. The report names each point by its `policy_id`, and
meets `KeyError` on a table without the column; `note`, the description `Term_KR_S`'s table
gives each point for its reader, it does not read. The model reads every column of
`lapse_pool_sec.csv`.

The premiums paid to date, which the 만기환급형's (*mangi hwangeuphyeong*, return of
premium) maturity benefit returns, need no column: a 만기환급형 point is 비갱신형, which
`Data` holds, so they are the premium of its one term times the months it has fallen due,
`premium_mth_pp(t) × min(duration_mth(t) + 1, 12 n_p)`, `Term_KR_S`'s sum over the months
from issue exactly, each premium a whole number of won (KRLIB-SEC-PLAN.md §6.1, *Decided*
2).

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault, by 18 rules in turn, the first that fails raising: a table without
one of the columns a formula or a check reads, `point_id` among them; a `point_id` twice;
a count that is not a number, zero or more; a `duration_mth` that is not a whole number of
months below `2**53` in size, or that issues a policy more than `future_horizon_mth` months
after the valuation date, a horizon itself refused unless it is a whole number of months,
0 or more; a module flag, `acc_death`, `waiver`, `accel` or `reinstatement`, that is not 0
or 1, since `Term_KR_S` reads each with `bool`, and `bool` of a blank is True; a `sex`, a
renewal structure, a rate class, a maturity form, a premium mode or a contract boundary it
does not know, `premium_mode` other than `monthly` among them, which `Term_KR_S` projects as
월납 (*wollap*, monthly payment) whatever the column says; an issue age, a term, a payment
period or a ceiling that is not a whole number below `2**53` in size, and an `expiry_age`
on a 세만기 (*semangi*, to-age) point, `term_y` 0, each of which `Term_KR_S` reads with
`int`, cutting a fraction off without a word (JPLIB-SEC-PLAN.md §4, *Decided at the review
of M17*); a sum assured that is not a number above 0; a term, an expiry, a payment period
or a unit of cover the contract does not write (`product-spec.md`): a 년만기 (*nyeonmangi*,
fixed-year) term of 10, 20 or 30 years, a 세만기 expiry of 60, 65, 70, 80 or 90, the
갱신형's 10-year cycle, 전기납 (*jeongi-nap*, whole-term pay) or 10 or 20 years, 전기납 on a
갱신형 point, and cover in units of ₩10,000,000, each held to its menu as a code is to its
set; a 갱신형 만기환급형, which the contract does not write (§6.1, *Decided* 2); a 세만기
expiry or a 갱신형 ceiling at or below the issue age, and a shortened payment period not
shorter than the term; a waived share outside 0 to 1, or other than 0 where `Term_KR_S`
holds it 0; and a premium of the term under way that is missing where it is read, not a
whole number of won above 0, or present where it is not. The decline at the end of the
cycle under way divides by that premium, so a premium of 0 is no state a policy can hold
(§6.1, *Decided* 4). `Data.lapse_pool()` refuses a pool row naming a point the table lacks,
a lag twice, a lag that predates issue, and lives that are not a number, zero or more. Each
assumption table is checked before a value of it is read, in the cell the projection asks
first: a key that is not whole, gapped or repeated, a code no point holds, and a rate that
is blank, text, infinite or outside its range, a mortality rate of 0 and a first-year lapse
rate of 0 among them, which the accidental share and the lapse curve divide by, each named
with its lines; and a read past the mortality table's ages is refused naming the point.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
  Term's pool*, *of M5* and *of M7*): a contract bound on an age, `issue_age_min`,
  `issue_age_max` or `renew_ceiling_max`, which only refusals read, not a finite number, at
  NaN bounding nothing and at an infinity bounding nothing or its refusal's `int()` raising
  `OverflowError` in place of the message, or not a whole number; `sum_assured_min` or
  `sum_assured_max` not a finite number; an infinity of `mort_be_factor`, which the
  mortality cap would read as certain death, NaN in it staying accepted; `roll_fwd_tol` or
  `cash_tol` not finite, at infinity passing every check and at NaN or minus infinity
  failing each, every check reading `proj_len()` first; and every Reference a module, the
  renewal structure or a payment period reads not finite, the elasticity of the decline
  and the commission at 갱신 among them, on every point, where their ranges below are
  refused on the points that read them. `Data` refuses `future_horizon_mth` not finite the
  same way, and not a whole number of months;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 19 to 65; a 갱신형 ceiling above `renew_ceiling_max`, 보험나이 80; and a
  sum assured outside `sum_assured_min` to `sum_assured_max`, ₩30,000,000 to ₩500,000,000
  (`product-spec.md`). `Term_KR_S` projects an issue age of 85 on a 20-year point to 104,
  every check True, raises `KeyError` at 18, and projects a ceiling of 85 over 540 months;
- a point whose cover ended at or before the valuation date;
- a `lapse_be_factor` below 0, or one that takes the lapse table's largest rate past 1,
  where `Term_KR_S`'s monthly rate `1 − (1 − w)^(1/12)` has no real value and its counts go
  complex with every check passing;
- on a shortened-pay point, a `prem_int_rate` at or below −1, where the uplift's discount
  factor is not positive;
- on a 갱신형 point, `renewal_decline_base` or `renewal_decline_max` outside 0 to 1, a
  domain chosen, a share's range: past 1 the decline would take more lives than are left,
  and below 0 it would add lives;
- on an acceleration point, `accel_cap` or `accel_full_limit` below 0; `accel_share_max` or
  `accel_take_up` outside 0 to 1, a take-up past 1 paying negative death claims;
  `accel_disc_rate` at or below −1; and `accel_prognosis_months` that is not a whole number
  of months, 0 or more, a domain chosen, where `Term_KR_S` takes 6.5 without a word;
- on a waiver point, `wop_inc_rate` or `wop_rec_rate` outside 0 to 1, and on a
  reinstatement point, `reinstate_rate`: past 1, the monthly rate `1 − (1 − r)^(1/12)` has
  no real value, which `Term_KR_S` projects as a complex number, and below 0 it is real
  and negative, refused as a domain chosen, a probability's range;
- a `reinstate_window` that is not a whole number of months, 0 or more: a domain chosen,
  the contract's window being 36 months [S2], where 30.5 would project, and below 0 no
  pool could hold its lags. It ships as the float 36.0, and `accel_prognosis_months` as
  12.0, so that a value that is not whole is refused as set, where an int Reference would
  be truncated once the model compiles (§6.1, *Decided* 5);
- a point in force whose pool does not hold exactly one lag for each of its last
  `min(W, duration_mth)` months.

A Reference the frame accepts at a value that is not finite changes a number only on a
point where a check then fails: NaN of `mort_be_factor`, and the expense inflation, the
three expenses and the initial and renewal commission rates at NaN or either infinity,
make the cash flow statement's residual NaN wherever they reach. Where one reaches no month
nothing changes: the inflation on the two committed points whose frames end within a year,
NaN or an infinity to the power 0 being 1. A test holds each such value on every committed
point, naming those points.

## The model points

No row of `model_point_table_sec.csv` or of `lapse_pool_sec.csv` is typed by hand. Every
one is generated from `Term_KR_S` and its table by `tests/kr_sec_support.py`, from the
`Term_KR_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare, so an
edit to a `Term_KR_S` row reaches them or fails the suite. In the source repository,
`python tools/gen_sec_points.py Term_KR_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `Term_KR_S`'s worked example, its renewal structures, boundaries, payment periods, forms and modules |
| 11 | derived | S point 1 at S month 130 | the anchor cell mid-term, its premium of ₩15,080 carried, a full pool of 36 lags, the module off |
| 12 | derived | S point 1 at S month 239 | the anchor cell in its last month: a one-row frame and a maturity at `t = 0` |
| 13 | derived | S point 3 at S month 119 | the 갱신형 anchor in its first cycle's last month: the decline at `t = 0` divides the renewed premium by the ₩9,000 carried |
| 14 | derived | S point 3 at S month 120 | the 갱신형 anchor's first 갱신 at `t = 0`, at today's scale: no premium carried, the waived share reset |
| 15 | derived | S point 3 at S month 130 | the 갱신형 anchor in its second cycle, its ₩21,000 carried, a share waived and the pool full |
| 16 | derived | S point 4 at S month 64 | the `current_term` point mid-cycle, a share waived: its frame ends with the first cycle, at policy month 120 |
| 17 | derived | S point 5 at S month 130 | the shortened payer past 납입완료: its ₩6,620 carried, and no premium payable |
| 18 | derived | S point 6 at S month 120 | the 만기환급형 mid-term, its premiums paid derived from its ₩44,250 |
| 19 | derived | S point 7 at S month 170 | the 세만기 point from 65 in its last year |
| 20 | derived | S point 8 at S month 125 | the reinstatement point, the pool reinstating |
| 21 | derived | S point 9 at S month 235 | the 세만기 20년납 payer in its last paying months, its acceleration at the cap deducting premium |
| 22 | derived | S point 10 at S month 120 | the 재해사망 (*jaehae samang*, accidental death) point mid-term |
| 23 | future | S point 3, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the count `Term_KR_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection
from there: point 15 opens with 0.571606 policies and a premium of ₩21,000 to the end of
its second cycle. Its `policy_id` is the S row's with the month appended,
`KR-TL-0003-M130`, and a future row's carries the months to issue, `KR-TL-0003-F13`. Row
`t` of a generated point is month `t + source_mth` of its S point. The pool holds 36 lags
for each of the twelve points in force.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`Term_KR_S`'s four timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`:

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and after it the
  survivors of month `t − 1`'s deaths, lapses and declines plus its reinstatements, less
  its maturities, as `Term_KR_S`'s `pols_if` adds and takes them; carried into
  `t = proj_len()`, where it is 0.0, every survivor of the last month having matured, as
  `Term_KR_S`'s `pols_if(proj_len())` is;
- `BEF_DECR`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, after the month's deaths, before its ordinary lapses;
- `BEF_DECLINE`, after its lapses, before the renewal decline;
- `AFT_DECR`, the end of the month, after all three, before any reinstatement and before
  the maturity.

Any other timing raises. The survivors carried into month `t` are those of month `t − 1`'s
`BEF_DECR` count, which `BEF_NB` forms itself, and takes through the three decrements in
one product, in `Term_KR_S`'s order: the same products, so the same numbers, and the chain
of calls from month `t` back to `t_entry()` is one cell a month, where `Term_KR_S`'s
`pols_if` chain runs four. The waived share, `wop_waived_frac(t)`, is a chain of its own
beside it, one cell a month too, based at `t_entry()` on `wop_waived_frac_init` and at each
renewed cycle's first month, where it resets. On a model just read, a cold `net_cf` in the
last month runs 9 cells deeper than one a month, 740 and 860 deep, at the longest cover of
each renewal structure, 61 and 71 years from issue age 19, issued now and 120 months on,
with every module and switch on; `Term_KR_S`'s runs 3,412 deep on the 852 months of the
longest.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB)
    = pols_death(t) + pols_lapse(t) + pols_decline(t) + pols_maturity(t) − pols_reinstate(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left. The pool's ledger closes over the opening vintages as over the frame's:

```
pols_lapse_pool(t) − pols_lapse_pool(t + 1)
    = pols_reinstate(t) + pols_lapse_expire(t) − pols_lapse(t)
```

where an opening vintage `k` leaves the window at `t = W − k`, carried on at `(1 − ρ)^t`
from the valuation instant. The window is a float, so each loop over it counts to it
rather than taking its `int`.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Term_KR_S`'s own frame from
issue on the policy clock, and outside it, before issue and from the end of cover on,
every flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age, a policy year or a cycle the policy does not have: the renewal index, the
rates, the premiums, the waived share and the reinstatements are zero outside cover,
before any table or rate is read. Under `current_term` the frame is the cycle in force at
the valuation date, `12 min(N_y, k0 n)`, `k0` the renewal index then, and 전기납 resolves to
it, `Term_KR_S`'s own formula: a point in force in its second cycle continues
`Term_KR_S`'s 갱신형 anchor with its ceiling lowered to that cycle's end (§6.1, *Decided*
1).

The checks of the counts and the cash flows scale their tolerances by the lives on the
books at the valuation instant, `max(policy_count() + pols_lapse_pool(t_entry()), 1)`: a
residual is rounding on that many lives, and a point counting no policy can carry a pool.
At one life or fewer the tolerances are `Term_KR_S`'s.

## Departures from Term_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read of a contractual schedule at a month passed as `t` is a read keyed by the cycle or at
the policy month, and each recursion opens at `t_entry()` from the opening state. Thirteen
cells are new with running in force, and five References; seven more with compiling,
`point_id`, the parameter's label now a cell, `sex_code`, `is_gaengsin`, `form_code`,
`is_rop`, `is_current_term` and `mort_table_mean_anchor`, and the eleven codes, References,
with `idx` the parameter (*The compiled model*); and none of `Term_KR_S`'s is gone. The
twin identity compares every cell the two share on the twins of `Term_KR_S`'s points,
and a cell of `Term_KR_S`'s that this model lacked would fail it.

| Cells | `Term_KR_S` | `Term_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age`, `term_index` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t`; `term_index` 0 outside cover | The policy clock, opened from the model point |
| `proj_len`, `proj_years`; `end_mth`, new | `12 N_y`, or `12 min(N_y, n)` under `current_term`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; under `current_term` the cycle in force at the valuation date, `12 min(N_y, k0 n)`; raises outside the contract's bounds, past cover, on a Reference outside its domain and on a short pool | The frame starts at the valuation date |
| `pols_if`, `pols_if_at`, `pols_if_init` | a recursion through `"AFT_DECR"`, four cells a month, from the column's count at `t = 0` | `BEF_DECR`, one cell a month from `t_entry()`; `pols_if_init()` is 0 unless in force; `BEF_NB` carried into `proj_len()` | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `premium_mth_pp`; `premium_mth_pp_k`, `premium_held`, `premium_mth_pp_init`, new | today's scale in every cycle | the term under way's `premium_mth_pp_init` where that term began before the valuation month, and today's scale in every later cycle | The premium of the term under way was fixed at its start, at the scale then in force, and rate cards and the 적용이율 are repriced (K14) |
| `prem_rate_mth`; `prem_rate_mth_k`, new | keyed by `t` | keyed by the cycle, read at `term_index(t)`; 0 outside cover | A cycle priced without a month passed as `t` |
| `comm_init_pp` | `comm_init_rate × prem_pp(0)` | `comm_init_rate × 12 P_m(1)`, cycle 1's premium at today's scale | S's month 0 is not the issue month on a point in force; the commission is charged on new business alone, and never clawed back |
| `renewal_decline_rate` | `(t + 1) % 12n == 0`, not at `t ≥ proj_len() − 1` | `(duration_mth(t) + 1) % 12n == 0`, not at `duration_mth(t) ≥ end_mth() − 1`; 0 outside cover | A boundary is a policy month; the first jump of a point in force divides by the premium carried; before issue S's form fires at policy month −1 |
| `prem_payable`, `cum_prem_pp` | `t < 12 n_p`; the sum of the premiums from month 0 | `duration_mth(t) < 12 n_p`; `premium_mth_pp(t) × min(duration_mth(t) + 1, 12 n_p)` | The payment clock runs from issue; the premiums paid are derived from the premium column (§6.1, *Decided* 2) |
| `comm_new_term`, `commissions` | `t == (k − 1) 12n`; renewal from `t ≥ 12` | `duration_mth(t) == (k − 1) 12n`, in cover; renewal from `duration_mth(t) ≥ 12` | A renewed cycle's first month and the second policy year are policy months |
| `pols_lapse_pool`, `pols_lapse_expire`; `lapse_pool_init`, new | vintages from month 0, none before | the opening pool's vintages, `lapse_pool_init(k) (1 − ρ)^t` while `k ≤ W − t`, then the frame's from `t_entry()`; a vintage expiring before the valuation date the opening pool's | The 부활 pool carried in, at the valuation instant, in counts, so that a point counting no policy keeps its pool |
| `wop_waived_frac`; `wop_waived_frac_init`, new | 0 at `t ≤ 0` | `wop_waived_frac_init()` at `t_entry()`; reset at each renewed cycle's first month on the policy clock; 0 outside cover | The waived share carried in |
| `wop_inc_rate_mth`, `wop_rec_rate_mth` | the rate's monthly form on every point | 0 off a waiver point, before the rate is read, as `reinstate_rate_eff` is off a reinstatement point | No formula reads either off a waiver point, and the frame refuses a rate outside 0 to 1 on a waiver point alone: past 1 the power is a complex number in modelx and NaN compiled, a setting the frame accepts on any other point (M2's review) |
| `expenses` | acquisition on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `mort_rate_base`, `acc_mort_share`, `lapse_rate`, `pols_*`, `pols_payer`, `pols_reinstate`, `accel_available`, `accel_payout_pp` | unguarded: no `Term_KR_S` frame has a month outside cover | zero outside cover, before any table or rate is read | Before issue S raises `KeyError` below age 19 and extrapolates the lapse curve at policy year 0 |
| `mort_rate_at_age`, `acc_mort_rate_at_age`, `class_mort_ratio`, `class_prem_ratio`, `lapse_rate`; `Data`'s checks | the tables read as they stand | each table checked by `Data` before a value of it is read; a mortality read past the table's ages refused by name; the lapse curve's three rates read once each | A blank rate is NaN, an infinite one certain death under the cap, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_prem_level_resid` | 0 at `t ≤ 0` | 0 at `t ≤ t_entry()` | No month before the books open is read |
| `check_net_cf_resid` | raises at `t = proj_len()`, a row `result_cf()` lacks | 0 at and past `proj_len()` | Every cell of `t` answers in the month after the frame |
| `check_pols_roll_fwd`, `check_lapse_pool`, `check_pols_payer`, `check_net_cf` | `roll_fwd_tol` and `cash_tol` absolute | the same times `max(policy_count() + pols_lapse_pool(t_entry()), 1)` | The residuals are rounding on that many lives |
| `check_decline_timing`, `check_waiver_reset` | the boundary and the reset on `t`; a decline compared `d > 0`, a share `abs(u) > tol` | on the policy clock, in cover; a decline or a share that is not a number fails | A NaN passed S's comparisons (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*) |
| `result_cf` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Two of `Term_KR_S`'s own defects are kept rather than fixed, so that the twin identity and
the splice hold without exemptions (KRLIB-SEC-PLAN.md §6.1, *Decided* 6, and §9 item 8):
the acceleration deducts twelve months of premium wherever the month is payable, in the
last eleven months before 납입완료 or expiry too, where fewer fall due, and it ignores a
갱신 inside the prognosis. The 부활 arrears and the suicide and contestability clocks are not
monetized, a scope `Term_KR_S` states and this model keeps (KRLIB-SEC-PLAN.md §6.1, *E —
the opening state*). A blank flag, which `Term_KR_S` reads as True, and the states the
contract does not write, which it projects, are refused here, `Term_KR_S` left as it is. A
zero divisor an input brings, a `prem_int_rate` of 0 on a shortened-pay point or a premium
that rounds to 0 at a 갱신, raises Python's `ZeroDivisionError` as `Term_KR_S` does.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (KRLIB-SEC-PLAN.md KR2, M2). Compiling
changed how each cell reads its inputs and spells its codes, and no number: what its reports
computed on each committed point was frozen before the change, and they still compute it, to
1e-10 of each column's largest value (*Tests*, below); and every value the in-force model
cached on the committed points and on the full splice grid, 3,994,895 of them, was this
one's, bit for bit, when the change was made, but the premium of the term under way on the
78 rows where it is blank, which was NaN and is 0.0 beside a flag that says it is blank, and
which no formula reads there. The anchor's mean, which the in-force model read through
`mort_table_mean` at the anchor's ages, is a cell of its own (below), and `Term_KR_S`'s to
the bit. Cell by cell, at every argument a full modelx sweep evaluates, the compiled model
computes what modelx computes, bit for bit, on the committed points, on the points of the
splice grid, which take the branches they do not, at the contract's longest covers and its
oldest attained age, on points where the caps on mortality, on the accidental share and on
the decline bind, on a point counting no policy, on keys written as floats, at a premium
anchor past the contract's caches, at a waiver rate past 1 on the points without the waiver,
where the death claim passes the largest float and where the claims total's order shows. The
compile tests hold it so on x86-64, and to 1e-12 relative elsewhere, where no run has shown
it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py term_life                     # in place, beside the model
python build_sec_cy.py term_life --out /tmp/term     # elsewhere, with the CSVs
```

The tool exports the model to `Term_KR_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `Term_KR_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/term_life")           # the directory holding the build
from Term_KR_SEC_nomx_cy import mx_model as model
model.Projection[14].result_cf()                   # point 15, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about a minute and a half with gcc, 80 s here, and 147 s at a load of 5, and
needs modelx-cython, which needs a C compiler, so the models do not require it: `pip install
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
taught first (USLIB-SEC-PLAN.md R1 to R17), and uklib's `Term_UK_SEC` and jplib's
`Term_JP_SEC` after it:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[14]` is point 15, and `point_id()` returns the
  label, which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `policy_term()` is `int(data.policy_term()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The two columns of opening state are
  vectors too, and so is the 부활 pool, by point and lag.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the sex into the row of the mortality
  table and of the premium scale it selects, `sex_code`, M 0 and F 1; the maturity form
  into the premium scale's form, `form_code`, pure 0 and rop 1, which `is_rop()` reads as
  a flag; the renewal structure into the flag `is_gaengsin` and the contract boundary into
  `is_current_term`; the rate class, with the sex, into the two relativities `Term_KR_S`
  reads from the rate-class table, `class_mort_ratio` and `class_prem_ratio`; each module
  flag into an int; and a 세만기 point's term, its expiry less its issue age, into
  `policy_term` beside a 년만기 point's `term_y`. The premium mode is held to monthly, the
  one mode the contract writes, and no formula reads it. The premium of the term under
  way, blank where the term under way began at the valuation date or later, is a value,
  0.0 where blank, beside a 0/1 flag, `has_premium_mth_pp_init`, which `premium_held(t)`
  reads, so that no formula tests for NaN. Each decodes as `Term_KR_S` reads the column,
  which a test holds on every value a column can hold, and what it cannot hold it refuses
  (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, and its accidental rate `acc_mort_table_array` beside it, each held from
  the table's first age, `mort_age_first`, so that the index is the age less the first,
  102 wide as shipped, ages 19 to 120: sized by the table's own ages, which `Data` holds
  to one row an age, it pads nothing below the first, so that a table moved whole to far
  ages is no wider (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*, which
  KRLIB-SEC-PLAN.md §4 carries); and the pool, `lapse_pool_init`, by point and lag,
  padded at lag 0 and past each point's last lag, beside each point's count of lags and
  its last. The padding holds NaN, and nothing reads it. The lapse table's three
  endpoints are three floats, each read once. The premium table's published cells are
  held row by row, the form, the sex, the issue age, the term and the rate each a vector,
  and `prem_rate_mth_k(k)` looks its cycle's cell up by scanning them, as `Term_KR_S`'s
  lookup does by key; each form's and sex's anchor, from which the **[std]** extension
  prices the cells no carrier publishes, is held by form and sex, its rate, issue age and
  term. The one cell that reads each table checks its key against the table's extent
  first: `mort_rate_at_age` and `acc_mort_rate_at_age` either side,
  `mort_table_mean_anchor` at each of the anchor's ages, and `lapse_pool_init` from lag 1
  to the point's last.
- **The anchor's mean, a cell of its own.** The extension prices a cycle at the anchor's
  rate times the cycle's mean table mortality, `mort_table_mean(x, m)`, over the anchor's,
  which `Term_KR_S` reads through the same cell. The cycle's start age and length are the
  contract's, and `spec_sec.py` sizes `mort_table_mean`'s cache from them; the anchor's
  are the premium table's, an input, which the cache need not hold. So the anchor's mean
  is `mort_table_mean_anchor()`, which reads the mortality table itself at the anchor's
  ages, refusing an age the table lacks by name, either side, and sums them as
  `mort_table_mean` does. A compile test holds it at an anchor of 72 years from 19, one
  past the cache's width, where a read through the cache would raise `IndexError`.
- **Codes.** A timing or a kind, which `Term_KR_S` spells as text, is an int Reference
  named as the text: `BEF_NB = 0`, `BEF_DECR = 1`, `BEF_LAPSE = 2`, `BEF_DECLINE = 3`
  and `AFT_DECR = 4`, in the order of their instants within the month, and `DEATH = 0`,
  `ACC_DEATH = 1`, `ACCEL = 2`, `MATURITY = 3` and `LAPSE = 4`, in `result_cf()`'s order.
  A call reads as before, less the quotes: `pols_if_at(t, BEF_DECR)`. A string argument
  would give the cell a dictionary for a cache, where a code indexes a C array, so codes
  are numbered from 0 without a gap.
- **The claims total, a code of its own.** `Term_KR_S` totals the five kinds as
  `claims(t)`, its `kind` defaulted to `None`, with Python's `sum`. A default compiles as
  a keyword parameter the typing guard refuses, and `None` is no C integer, so the total
  is `claims(t, ALL)`, `ALL = 5`, and `net_cf` reads it. Up to four kinds are paid in a
  month, the death claim, the accidental second sum assured, the acceleration and, at
  maturity, the 만기환급형's return, the lapse kind being 0.0 in every month; and where
  three or more are, a total added left to right parts from `sum`'s, which compensates
  since Python 3.12 (KRLIB-SEC-PLAN.md §6.1, *C*, *Sums*). So the total is `sum`'s loop
  written out, as the sums below are, and a test holds it to `Term_KR_S`'s by its bits in
  every month of every twin. Its six codes set the width of `claims`' cache, and so of
  `pols_if_at`'s, whose five timings leave the code 5 inside the width, a timing it
  refuses (below).
- **The sums, written out.** `Term_KR_S` sums three quantities with `sum` over a generator,
  which a compiled cell would run as a Python object: the 부활 pool's frame vintages,
  `pols_lapse_pool`, up to 36 terms; the premium extension's mean table mortality over a
  cycle, `mort_table_mean`, up to 71; and the anchor's. Each adds the same terms in the same
  order in a loop compensated as `sum` compensates floats from Python 3.12, Neumaier's
  improvement of Kahan's summation, and returns `Term_KR_S`'s number to the last bit, which
  a test holds by `float.hex` on every twin, and for `qbar` at every start age and length a
  cycle can have. On Python 3.11, whose `sum` adds left to right, `Term_KR_S`'s sums part
  from these in their last bits: the two residuals that are roundings about zero, the pool's
  on all ten twins and the count's roll-forward on the 부활 point, part by at most 5.5e-17 and
  4.3e-19, and the twin identity compares them there at an absolute floor of 1e-13, a tenth
  of the tolerance their checks hold them to on a twin, 1e-12 (KRLIB-SEC-PLAN.md §4,
  *Decided at the review of M15*, extended at the review of M9); no other cell moves at
  1e-9, a premium's whole won among them, and the bit tests skip there, naming Python 3.11.
  The premiums paid to date, which `Term_KR_S` also sums, are a product here since the
  in-force step (§6.1, *Decided* 2).
- **The 부활 window and the prognosis, floats.** `reinstate_window` and
  `accel_prognosis_months` are parameters the projection computes with, where the
  contract's bounds, `issue_age_min` and the rest, are read by `proj_len()`'s refusals
  alone. So they ship as 36.0 and 12.0, C `double`s compiled, and a window or a
  prognosis that is not a whole number of months, 30.5 or −0.5, is held as set and
  refused in both engines, the message printing it as the float it is, where an int
  Reference would hold 30.5 as 30 compiled and project on that window without a word
  (§6.1, *Decided* 5). The window's months are compared with counts of months and never
  converted: the pool's loops count their bounds up to the window, the vintage that
  expires is found by counting to it, and `proj_len()` compares the pool's lags with
  `min(W, d)` as a float, printing it as a whole number.
- **No Python call kept** but one. No formula outside the reporting cells calls a Python
  builtin outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and
  `range`, which Cython turns into C on C numbers, and every `int` but one is of a C
  integer, an element of an int64 vector or an int Reference. The one is
  `premium_mth_pp_k`'s `int` of the rounded premium, `Term_KR_S`'s rounding half up to
  10 won, a double: compiled, a Python int converted back to a C double, exact at every
  finite value and raising as modelx raises at an infinity, once a cycle, the cell being
  cached by the cycle.
- **Zero divisors, checked.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. So
  each divisor the accepted inputs can bring to 0 is checked first, and raises Python's
  words in both engines, as `Term_KR_S` raises them (§6.1, *Record — M1*, *Decided* 5):
  the shortened-pay uplift's denominator, `1 − v^m_p`, at a `prem_int_rate` of 0; the
  premium of the cycle under way, which the decline at its end divides the renewed
  premium by, 0 on a premium table with a rate of 0; and a term of no years, which
  `mort_table_mean` divides by, reached by no projection. `Data` refuses the others
  `Term_KR_S` meets, a table rate of 0 and a first-year lapse rate of 0, and the frame a
  `prem_int_rate` or an `accel_disc_rate` at −1.
- **Reporting cells stay Python.** `model_point()`, the label accessors `sex()`,
  `renewal_type()`, `rate_class()`, `maturity_form()`, `premium_mode()` and
  `contract_boundary()`, and the two reports return a table row, text and DataFrames, for
  a reader, for `run_sec.py` and for the comparison with `Term_KR_S`. No other cell calls
  them, so they cost the projection nothing. Each label validates its column, as
  `Term_KR_S`'s do, `premium_mode()` now among them, so each returns text or raises, and
  compiles to `str`. The seven checks compile to C, each a `bint`.

The `Data` docstring lists its 42 vectors, arrays, extents and counts, each with the
column or file it comes from. The nine readers stay Python, returning DataFrames and a
path, and no `Projection` cell but `model_point()` reads them. Every other cell of
`Projection`, 98 of its 107, returns a C `bint`, `long long` or `double`, and caches a
single value, or a C array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 974 by `t`, of `double`, `long long` or `bint` | the 45 cells of `t` alone: every count, rate, factor, premium and cash flow; the policy clock, its years, the attained age and the cycle index; the checks' residuals; and the flags `is_active`, `premium_held` and `accel_available` |
| a C array of 974 by 6 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 8 by cycle | `term_start_age(k)`, `term_len(k)`, `term_pay_years(k)`, `pay_factor(k)`, `prem_rate_mth_k(k)` and `premium_mth_pp_k(k)` |
| a C array of 852 by lag | `lapse_pool_init(lag)` |
| a C array of 95 by attained age | `mort_rate_at_age(x)` and `acc_mort_rate_at_age(x)` |
| a C array of 80 by 72 | `mort_table_mean(x, m)`, by a cycle's start age and its length in years |
| one `bint`, `long long` or `double` | the 41 other cells without a parameter: the point's numbers, flags and opening state, the ends of its frame, the module rates a month, the acceleration's amount, the anchor's mean, and the seven checks |
| a Python object, or `str` | the nine reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell the
run never calls compiles as a Python object. So `sample_sec.py` runs the two reports and the
seven checks on every committed point, and then the cells no report reaches: `model_point()`
and the six label accessors, which only a reader asks for; `point_id()`, which only a
refusal names; `accel_cap_binds()`, which no formula reads; `prem_rate_mth(t)`, the month's
rate, which `Term_KR_S`'s premium read and this model's reads by the cycle instead,
`prem_rate_mth_k(k)`; and the count at `AFT_DECR`, which only the maturity reads, in the
last covered month, each in every month of the frame and the month after it. It runs the
committed points alone: the export reads the CSVs of the directory the build is made in,
which in place is the product directory. The committed points leave branches untaken: the
decline's elasticity and its cap, the commission at 갱신, the acceleration's full payment and
every module on one point, which the splice grid's variants take, the one-year payment
period among them; the caps on mortality and on the accidental share; and a power past the
largest float and a zero divisor. That still types every cell, because every branch of a
cell returns the one type its others return, a count a float in every branch, `0.0` or
`False` outside cover, and on points that take those branches the compiled model computes
modelx's numbers (above). The sample also raises the recursion limit, which modelx raises
and its export does not (*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and
in the month after it, `t = proj_len()`, which the roll-forward reads and the compile
tests' full sweep evaluates every monthly cell at; plus one because the index starts at
0, and no more, which a test holds to the spec's own derivation:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 974 | 973. The longest cover is 71 years, the 세만기 to 90, the latest expiry on the contract's menu, from `issue_age_min`, 19; issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, its frame is 12 × 71 + 120 = 972 months, `t = 0 … 971`, and the month after, 972, whose roll-forward residual reads the count carried into 973 |
| `t`, `timing`; `t`, `kind` | 974 by 6 | `t` as above, by the five timings, and by the five kinds and their total: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2). So the timing 5, inside the width, is a code `pols_if_at` refuses, in either engine |
| `k` | 8 | 7: seven cycles of 10 years from 19 to the ceiling of 80, `renew_ceiling_max`, the last of one year, on a 갱신형 point; a 비갱신형 point has one. The decline reads the next cycle's premium only where the cover renews |
| `lag` | 852 | 851: a vintage of the pool, below the months in force, which are below the 852 months of the longest cover, at any window, `reinstate_window` having no contractual bound |
| `x` | 95 | 94: the attained ages of cover, 19 to 94, the 30-year term from 65, `issue_age_max`, the oldest |
| `x`, `m` | 80 by 72 | 79 by 71: a cycle starts at an attained age from 19 to 79 and runs 1 to 71 years, the 세만기 point from 19 to 90 the longest. Its outer size is no other cache's, so its inner width is its own |

`proj_len()` refuses an issue age outside `issue_age_min` to `issue_age_max` and a
ceiling above `renew_ceiling_max`, in modelx as compiled, and `Data` a term, an expiry or
a payment period off the menus and a point issued more than `future_horizon_mth` months
ahead, so no report on a point the model projects runs past these caches. Those three
References, the menus and the horizon are the contract the sizes are derived from; the
premium table's anchor bounds none, since its mean reads the mortality table, not a
cache. Lower `issue_age_min`, raise `issue_age_max` or `renew_ceiling_max`, widen the
menus or lengthen the horizon, and a report runs past the caches in the compiled model
alone: an argument past its size raises `IndexError`, naming nothing, where modelx
projects. Each needs the sizes derived again, as `spec_sec.py` derives them, and a
rebuild; a longer horizon, `t` raised to 12 × 71 + the horizon + 2.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `top` in `pols_lapse_pool(t)`, stays a Python object, though the
cell is typed `double`; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of every
decrement here, is a complex power, which gcc computes with `cpow` rather than `pow`, and
its last bits can differ from Python's; and gcc fuses a multiply and an add where the
target has the instruction, one rounding where Python rounds twice. The tool's docstring
has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the measurements
that put each there. With all four, every compiled value here agrees with modelx bit for
bit. The compile tests hold each directive in the module's first line, and a static test
holds the tool's line to the two and no other: `cdivision=True` would make `//` on C
integers truncate where Python floors, which only a full sweep would meet, through point
23's policy year before issue, and `boundscheck=False` or `wraparound=False` would change
what an `idx` outside the table reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 737,872
bytes, the type's basic size, which holds every cell's cache, and deleting it,
`del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference
cycles, and only Python's cyclic collector frees it. That is why `run_sec.py --block`
collects after each release, in its frame pass and in its projections (*Run it*, above),
and a test runs the compiled runner on the committed points and finds no ItemSpace but the
base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no limit
raised: the deepest call the contract allows runs under a limit of 26. What it needs is
stack. That call, a cold `net_cf` or `pols_maturity` in the last month of the longest cover,
the 세만기 point from 19 to 90, every module on, now or 120 months on, runs the count chain
back to `t_entry()`, 852 months, 860 cells deep in modelx, one cell a month and 8 more,
which a test holds, and compiled with gcc, with every switch that ships off on, it needs
between 232 and 240 KiB: it ran on a thread of 240 KiB and not of 232, and so does the
count's own head. On the 갱신형 point renewing from 19 to 80, 732 months, each needs between
200 and 208 KiB. The waived share, whose chain is the second in the C stack, beside the
count's, needs between 160 and 168 KiB called cold on its own on the 세만기 point, and about 64
to 72 KiB on the 갱신형 point, where it resets at each 갱신. A test runs every chain head of both
structures at the longest cover in a thread of 1 MiB, the stack Windows gives a program's
main thread unless the program is linked for more, and again on the main thread, which is
where `run_sec.py --cython` runs. MSVC's frames may be larger than gcc's, and the
`cython_kr` CI job, which runs the test on Windows too, is the check on them. The export
recurses in Python instead, and the deepest of the cells the last month reads that open the
count's chain, each bisected called cold, is the maturity, which reads the count at the
month's end: it needs a recursion limit of 1,754 there on the 세만기 point and 1,514 on the 갱신형
one, where `net_cf` needs 1,740 and 1,500, and the reports and checks, which run in
ascending `t`, 128; so `sample_sec.py` sets 8,000, four times the deepest, rounded up to the
thousand.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table or the pool, each assumption table a reader cannot read, each
point the frame refuses, each module rate refused, a key read beyond a table, either
side, and what the vectors cannot hold, in a cell typed `long long` or `double` as in a
Python one, each naming its point's label on an extract whose labels are no row's
position plus one.

A message prints each Reference as the compiled model holds it: a rate, an amount, the
부활 window and the prognosis as a float, and an age bound as an int. So a rate written
as an int, a window written as an int, −1, or a bound written as a float gives one
message in both engines, which a test holds for each Reference a refusal prints. Each
bound, `issue_age_min`, `issue_age_max`, `renew_ceiling_max` and `Data`'s
`future_horizon_mth`, is an int, a C `long long` compiled. modelx refuses one not finite
by name on every point, and one not whole too, the horizon in `Data`; the compiled model
raises as NaN or an infinity is set, naming nothing, before anything computes, and
truncates a float as it is set: `issue_age_min` 19.5 runs compiled as 19, which modelx
refuses by name, and the horizon 12.5 as 12 and −0.5 as 0, which `Data` refuses as not a
whole number of months. A test holds what the compiled model does as each is set. No
formula but the refusals reads a bound, so it changes no number of a point both engines
accept. So set each bound as a whole number.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; an issue
  age, a term, a payment period, a ceiling or an expiry that is not a whole number, or is
  `2**53` or more in size, which an int64 vector cannot hold whole and numpy would cast
  without a word; and, as since the in-force step, a code that names no sex, renewal
  structure, rate class, maturity form, premium mode or contract boundary, and a module
  flag other than 0 or 1. A key written as a float, an age `35.0`, is read by its value,
  as `Term_KR_S`'s lookups match it, and an assumption table's key `2**53` or more in
  size is refused, naming the file, the column and its lines.
- A key beyond a table, by the one cell that reads it, where `Term_KR_S`'s lookup raised
  `KeyError`: `point_id 11: mort_table.csv has no rate at attained age 18`, from
  `mort_rate_at_age(18)` on point 11, the table starting at 19, and the same from
  `acc_mort_rate_at_age`, either side of the table, and from `mort_table_mean_anchor` at
  an anchor's age the table lacks, below it or above it; and a lag a point's pool does
  not hold, below 1 or past its last, on a point holding the pool's whole width, fewer
  lags or none, from `lapse_pool_init`.
- A power past the largest float, which Python's float power refuses with
  `OverflowError` where C's `pow` gives an infinity: expense inflation, the decline's
  elastic jump, the shortened-pay uplift's two discount factors and the acceleration's
  two each call Python's own power where theirs is infinite from a finite base, so that
  the compiled model raises the platform's message as modelx does (uslib's *Record —
  M22* form), rather than carry an infinity on. Only an input far outside the product
  reaches one: an inflation above about 7,000 a year over the longest frame, an
  elasticity above about 840 at the 갱신형 anchor's first jump, 21,000 over 9,000, a
  `prem_int_rate` within 1e-9 of −1 on a 35-year term paid over 20, or an
  `accel_disc_rate` of −0.5 over a prognosis of 12,288 months; a test reaches each. From
  a base that is not finite, an inflation of NaN or infinity, the power carries the NaN
  or the infinity on in both engines, as `Term_KR_S`'s does, and the cash flow
  statement's check fails; tests hold both, the infinity against the in-force model's
  value.
- A divisor of 0, by the cell that divides, in Python's words (above).
- A timing or a kind no cell takes, by the cell, as `Term_KR_S`'s are: `invalid timing`,
  `invalid kind`.

An argument outside a cache raises `IndexError` in the compiled model alone:
`net_cf(974)` or `net_cf(-1)`, which modelx answers with 0, the month being outside
cover; `pols_if_at(t, 6)` and `claims(t, 6)`, which modelx refuses as a timing and a kind
it does not take; `lapse_pool_init(852)`, which modelx refuses as a lag the pool does not
hold; `premium_mth_pp_k(8)`, `mort_rate_at_age(95)`, `acc_mort_rate_at_age(95)`,
`mort_table_mean(80, 1)` and `mort_table_mean(19, 72)`, which modelx computes; and, inside
the `t` cache, `check_pols_roll_fwd_resid(973)` and `check_lapse_pool_resid(973)`, which
read the count and the pool at 974, past it, where modelx answers 0.0. An `idx`
past the last row is refused in both, with an `IndexError` at the first read of a vector,
and `Projection[-1]` reads every vector at its last element in both, so it is the table's
last point, under that point's own `point_id()`; the compiled refusal test holds both
against modelx.

An annual mortality above 1, an accidental share above 1 and a decline above
`renewal_decline_max` are not refused but capped, in both: `mort_rate` caps the product
at 1, `acc_mort_share` the share at 1 and `renewal_decline_rate` the decline at its cap,
as `Term_KR_S` does, and a compile test holds the two engines equal on points where the
caps bind, new business and in force. A NaN would stay NaN through any cap, in both,
which the compiled model computes as a comparison that keeps the value unless the bound
is smaller.

### Speed

`python tools/bench_sec_cy.py krlib/term_life` builds the model into a temporary directory
and times one block run on three engines: modelx, the export and the compiled model. Each
engine runs the committed table repeated, in a process of its own, as `run_sec.py --block`
runs a block, each point projected and then released, and the 부활 pool repeated with it, each
copy's rows under its own points. `net_cf` is `net_cf(t)` summed over the frame, the
projection alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is
the report `run_sec.py` prints, which builds a DataFrame for each point. Each run of the
tool takes the fastest of three runs of each engine and loop. The tool was run on one build
of the model, `--build`, until three of its runs had every engine's run start at a 1-minute
load below 2, by the load the tool records as each starts, and each time below is the median
of those three, with the range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,003 | 0.326 ms (0.309–0.389) | 0.846 ms (0.827–0.864) | 93 MB |
| export | 621 | 4.42 ms (4.41–4.47) | 5.22 ms (4.89–5.43) | 93 MB |
| modelx | 138 | 114 ms (99.6–125) | 113 ms (111–120) | 115–116 MB |

On `net_cf` the compiled model runs 13.5 times its export (11.3 to 14.5 over the three), and
on `result_cf`, where building the DataFrame takes about three fifths of its time, 6.3 times
(5.8 to 6.3); it runs 321 times modelx on `net_cf` (306 to 369) and 136 on `result_cf` (131
to 139). jplib's `Term_JP_SEC`, timed the same way on its own points on 2026-12-01, ran 13.9
and 8.4 times its export. The release keeps a block flat: the compiled model's peak grew by
less than 0.1 MB over its 6,003 points in every run, where modelx's grew by 22.2 to 23.3 MB
over its 138. Reading the six files and building every `Data` vector and array for those
points took 1.09 to 1.27 s, and asking every point for its frame, the runner's first pass,
0.08 to 0.10 s. Every engine, loop and run summed `net_cf` over a copy of the table to the
same 4,275,938.131, to 1e-9 relative.

Measured on 2026-12-25 on a shared machine, no other heavy run beside it: 4 CPUs (an Intel
Xeon at 2.10 GHz), each engine's run starting at a 1-minute load between 0.88 and 1.42, one
run of the tool set aside for a start at 3.90; Linux, Python 3.13.18 and gcc 13.3.0, with
modelx 0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, on one build
of the model, `--build`.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`Term_KR_S`'s ten points, every cell `Term_KR_S` caches agrees with this model's at the same
arguments, to 1e-9 relative with no absolute floor, the residuals among them, so every
golden of `tests/test_term_life_kr.py` holds here with no number copied. The kinds and
timings are compared as the codes of the same names, and `Term_KR_S`'s claims total,
`claims(t)`, with `claims(t, ALL)`. On Python 3.11, whose `sum` adds left to right, the two
residuals that are roundings about zero, the pool's and the roll-forward's, are compared at
an absolute floor of 1e-13, a tenth of their checks' tolerance (*The compiled model*), and a
test holds that floor to where `sum` adds left to right, to those two cells and to a tenth
of `roll_fwd_tol`. It also holds the family's other rules: every frame opens at `t = 0`,
`pols_if` is the `BEF_DECR` count, new business enters once, and nothing happens before
issue.

`tests/test_term_life_kr_sec.py` holds the rest:

- **The splice**: each S point and eleven variants, restated in force at months that
  straddle the product's events — the first vintage, the anniversary, the first expiry from
  the pool, the ultimate lapse, a share waived, each 갱신 and the months either side of it,
  납입완료, the 만기환급형's maturity, the acceleration's last year and the last covered month —
  continues its S projection from there, in every cell, with every switch that ships off
  switched on and expense inflation at 0. The variants put every module on the 갱신형 anchor,
  on the 만기환급형, on the `current_term` point and on the 세만기 20년납 payer, the waiver, the pool
  and the acceleration on the shortened payer, issue the 갱신형 anchor at 45, take a 세만기 term
  to 90 and a 30-year term from 65 to attained age 94, read the female 갱신형 ladder, price a
  만기환급형 cell off the published grid, female 45 over 30 years paid over 20, whose premiums
  paid stop at 납입완료, and take a one-year 세만기 term from 59 to 60, whose one year of payment
  reads the lapse curve's rate at 납입완료.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover of each renewal structure, and no
  cell a chain recurses through formats a refusal.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count and the
  pool's lives scaled by 2.5 with every switch on, scaling every flow and moving no
  per-policy value; the checks closing on a million policies, and on a pool carried at a
  count of 0 on a point with every module on, where each of the four residuals the scale
  serves passes its unscaled tolerance; and a reinstatement point counting no policy in
  force taking its lapses back, and continuing its S projection in every cell.
- **Validation**: each malformed table, pool or assumption table refused by name, an issue
  age, a term or a ceiling that is not a whole number, each term, expiry, payment period and
  unit of cover off the contract's menus, a 갱신형 만기환급형, a premium of 0 and every int column's
  `2**53` bound among them, each table relabelled off its positions so that each refusal
  names the rows at fault by their labels, and `Data`'s rules held in their order; each
  range read at its edge and refused one float past it, and each threshold at equality, the
  waived share at 납입완료 among them; each bound of the contract refusing the value just past
  it, written as an int and as a float, the message whole, and a twin once the bound moves
  past it; each module rate, the decline's shares, the acceleration's amounts, discount rate
  and prognosis, the 적용이율 and the lapse factor held to their domains, each with a refused
  case written as an int; a 부활 window refused one float below 0 or past a whole number of
  months, at NaN and at an infinity; each Reference refused alike on every point where a
  value would be read as another, a check vacuous or a refusal unformable, and each value no
  point refuses failing a check or changing no number on every committed point; and every
  state `Term_KR_S` reaches accepted in force.
- **Regeneration**: the committed table and pool are what the generator makes of
  `Term_KR_S` today, and a point S counts 2 policies issued on gives counted columns twice
  S's at 1 and the per-policy ones the same.
- **History**: the premium of the term under way read and not recomputed, by the premiums,
  the renewal commission and the acceleration, a repriced scale or a changed 적용이율
  reaching back over no month of it, and the elastic decline at its end dividing by it; a
  갱신 at the valuation date priced at today's scale; the pool and the waived share read at
  the valuation instant, a reinstatement or incidence rate changed at the valuation date
  reaching back over no month already run; and the premiums paid derived from the premium
  column.
- The caps on mortality, on the accidental share and on the decline, binding through the
  product in both models, each held at its bound and one float either side of it, and a NaN
  that reaches a bound staying NaN; each check failing a residual or a state that is not a
  number; a premium at a half of 10 won rounded half up; the values outside cover;
  `current_term` in a later cycle, and capped at the ceiling in a truncated final one; the
  block; an in-force extract without the generator's columns; the runner; the docstrings;
  and what the default run's core of the splice grid reaches.
- **The C step's representation**, in modelx, in seconds: `claims(t, ALL)` is `Term_KR_S`'s
  total by its bits in every month of every twin, three and four kinds paid together among
  them, S's order written out on a row of the test's own where the reverse order parts from
  it, and S's infinity where the death claim passes the largest float, and the three sums,
  the pool's, `qbar` and the anchor's, are `Term_KR_S`'s by their bits on every twin, `qbar`
  at all 3,896 keys of each sex a cycle can have, each bit test skipped on Python 3.11,
  whose `sum` adds left to right; every value each text column can hold decodes as
  `Term_KR_S` reads it, the sex's row of each mortality array holding S's rates at every
  age; each premium anchor's rate, issue age and term are its own form's and sex's on a
  table whose four anchors differ, and the twins priced off them are S's; the pool's padding
  holds NaN where no file does and nothing else, and each reader refuses a key outside its
  array at both ends on an extract labelled otherwise than by position, a point holding
  fewer lags than the pool's width and the anchor's ages either side of the table among
  them; the mortality arrays are held from the table's first age, so that on a table moved
  whole by `2**40` they are the shipped arrays and the first point is refused by name; each
  `Data` vector is the int64 or float64, of the shape and from the column or file, the
  `Data` docstring's table states, each code the value the `Projection` docstring's *Codes*
  states, and each parameterless cell returns a Python number; `spec_sec.py`'s sizes, and
  each cell's parameters they size it by, and `sample_sec.py`'s recursion limit are what
  their comments derive; the runner rebuilds in place exactly when a source is newer than
  its build; a label the vectors cannot hold and a code no cell takes are refused; and each
  zero divisor and each power past the largest float raises what `Term_KR_S` raises, and a
  power from an infinite base returns what it returns; and a waiver rate past 1 moves no
  point without the waiver, each of the two monthly waiver rates 0.0 there.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, at the contract's longest covers
  and its oldest attained age, the 부활 window as long as the longest cover, where the caps
  bind, on a point counting no policy, on keys written as floats, at a premium anchor past
  the contract's caches, at a waiver rate past 1 on the points without the waiver, where the
  death claim passes the largest float and on the row where the claims total's order shows,
  bit for bit on x86-64; `Data`'s mortality arrays, on a table moved whole by `2**40`, are
  modelx's, the shipped arrays; it refuses what modelx refuses, message for message, every
  refusal of the in-force suite among them, each naming its point's label on an extract
  labelled otherwise than by position, and raises `IndexError` past its caches, from two
  residuals inside the `t` cache that read past it, and past the table's last row; an int
  Reference set to NaN raises `ValueError`, and one set to an infinity `OverflowError`, as
  it is set, naming nothing, and a bound set to a value that is not whole is truncated; the
  deepest cold call of every chain at the longest cover runs on a stack of 1 MiB and on the
  main thread; a Reference set late clears no cache; and `run_sec.py --cython` prints what
  modelx prints. A test with no compiler holds every C4 comparison's `also` to the codes
  each cell takes in modelx, row by row.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #krlib-std
<!-- END generated citation links -->
