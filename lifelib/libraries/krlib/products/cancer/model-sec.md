# In-Force Implementation Notes

**Status:** Draft, 2026-12-21. `Cancer_KR_SEC` is [`Cancer_KR_S`](model.md) taught to project
from a valuation date. Besides policies issued at that date, it takes policies already in
force there, in any month from issue to the 100세 계약해당일 (*baeksse gyeyak haedangil*, the
contract anniversary at 100), and policies to be written in the ten years after it, as
lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and [`technical-notes.md`](technical-notes.md)
models; this page says what running in force changes, and how the model compiles. The
suffix adds lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`, and `C` for
the compiled form, as in `basiclife/BasicTerm_SC`: the same formulas compile under
modelx-cython, from `sample_sec.py` and `spec_sec.py` beside the model (KRLIB-SEC-PLAN.md
KR2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Cancer_KR_S` on another time axis, and it reads `Cancer_KR_S`'s assumption tables in
> place, every assumption unchanged: the incidence is the 보험개발원 참조순보험요율 grid
> [R5], the tier shares, the select survival, the care intensities, the lapse and the
> expenses **[std]** standardizations, and the mortality table a documented construction.
> Replace them with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/cancer/run_sec.py            # point 1: the anchor, issued at t = 0
python products/cancer/run_sec.py 16         # point 16: the anchor in force 240 months
python products/cancer/run_sec.py --block    # every model point, summed row by row
python products/cancer/run_sec.py 16 --cython # point 16 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about three minutes,
and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints the twelve rows `run.py` prints for `Cancer_KR_S`'s point 1, with the
policy counts behind them. Three lines to the same thing for point 16:

```python
import modelx as mx
model = mx.read_model("products/cancer/Cancer_KR_SEC")
model.Projection[15].result_cf()     # point 16, the table's sixteenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `Cancer_KR_S`'s takes a `point_id`: `Projection[15]` is point 16, the anchor at
the end of its 20년납, and its `point_id()` says so.
`result_cf()` has `Cancer_KR_S`'s columns, one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`Cancer_KR_S`'s columns, with `pols_new_biz`, the policies issued in the month, second.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "am boheom", the tiers
"ilban-am", "teukjeong soaek-am" and "yusa-am", the account "gyeyakja jeoklipaek", the age
basis "man nai", and amounts are in KRW.

The runner is Term's, and `--build DIR` runs a build made elsewhere (*The compiled
model*). The tool goes with the library, into lifelib and into a `lifelib.create()` copy,
so `--cython` builds there as here.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the 100세 계약해당일, the frame's last row.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`; `age(t) = issue_age() + duration_mth(t) // 12`, the attained 만나이 (*man nai*, age
  last birthday); the 면책기간 (*myeonchaek gigan*, the 90-day waiting period); the
  감액기간 (*gamaek gigan*, the reduced-benefit period); the lapse curve and the 납입기간
  (*napip gigan*, the payment period); the 해약공제액's run-off; the ten-year 갱신
  (*gaengsin*, renewal) repricing; and renewal commission. `end_mth()` is `Cancer_KR_S`'s
  frame from issue on that clock, `12 (100 − x) + 1` months.

Point 16 is the anchor cell in force 240 months. At `t = 0` it is in policy year 21, at
attained 만나이 60, and its frame has 481 rows, `t = 0 … 480`; `Cancer_KR_S` projects the
same months as its rows 240 to 720. Its 20년납 has just ended, so it pays no premium from
`t = 0`. Point 29 is the no-waiver point to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros,
and its frame has 614 rows.

A third clock is each diagnosed cohort's own: the months since its diagnosis, on which the
excess hazard, the care intensities, the treatment ledger and the graduations between the
select buckets run. No valuation date moves it. `treat_cum_pp(t)` is `Cancer_KR_S`'s, its
`t` the months since a diagnosis at month 0, a function of the care table alone, read by
`check_treat_ledger` over the frame's months.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality and incidence tables at the attained 만나이; the 면책기간 and the 감액기간; the lapse curve and the premium's end; the 미지급형 cliff at the 납입기간's end; the 해약공제액's run-off; the 갱신 repricing every 120 policy months; renewal commission from policy month 12; the 100세 계약해당일 | the expense inflation, `inflation_factor(t) = (1 + inflation_rate)^(t // 12)` |

Expense inflation alone runs on the valuation clock (KRLIB-SEC-PLAN.md D7): its text is
`Cancer_KR_S`'s, now stepping on each anniversary of the valuation date, so the maintenance
charge is in valuation-date won for every point of a block alike. Acquisition and the
initial commission are charged per policy issued, in the issue month, and not inflated, as
in `BasicTerm_SE`: a point in force at the valuation date pays neither.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
points = range(len(model.Data.model_point_table()))
frames = [model.Projection[i].result_cf() for i in points]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and every cell the two models share
agrees at every argument `Cancer_KR_S` evaluates inside its frame, but `pols_if_init()`, now
the count already in force at the valuation date, 0 for new business, `model_point()`, a
row of another table, and `result_pols()`, which gains `pols_new_biz`. Outside the frame,
at a month before issue or past its last row, this model's rates are 0 where
`Cancer_KR_S`'s lookups read its tables: on the anchor's twin S's `mort_rate(-1)` is
0.00102747, this model's 0.0.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Cancer_KR_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and
the opening state, each column measured at the valuation instant, the start of month 0,
before any month-0 event, a share or a value per policy in force:

| Column | What it holds at the valuation instant |
|---|---|
| `policy_count` | the policies in force; for a point not yet issued, the policies to be issued |
| `duration_mth` | the months in force, `0` for a policy issued at the valuation date, `−k` for one issued `k` months on, at most `Data.future_horizon_mth`, 120 |
| `pols_healthy_init` | the share never diagnosed with an invasive cancer |
| `pols_waived_ult_init` | the 일반암 / 고액암 (*ilban-am* / *gohaek-am*) lives more than 60 months from their diagnosis, premium waived |
| `pols_minor_ult_init` | the 특정소액암 (*teukjeong soaek-am*) lives more than 60 months from their diagnosis, still paying |
| `similar_avail_init` | the probability the once-only 유사암 (*yusa-am*) benefit is unused |
| `av_pp_init` | the 계약자적립액 (*gyeyakja jeoklipaek*, the policyholder's account) per policy in force |
| `premium_factor_init` | on the 10년 갱신형 (*gaengsinhyeong*, ten-year renewable) flag, the repricing the renewals before the valuation instant have given; 1 on every other point |

A point not yet in force, `duration_mth` 0 or less, holds the issue values: a healthy share
of 1, nothing diagnosed, the 유사암 benefit unused, no account and a factor of 1. The
healthy share, the cohorts and the two ultimates are every policy in force and sum to 1,
within `Data.state_sum_tol`, 1e-10. On a point counting 0 they may instead each be 0, as
the generator writes a row restated where every life has died or lapsed: `Cancer_KR_S`
holds no life there in any state, and its account is charged no 위험보험료 and its 유사암
tier used by no one, which shares of 0 reproduce and a split as at issue would not.

**The diagnosed cohorts** are the companion `diag_cohorts_sec.csv`, one row a point and a
lag: `point_id`, `lag`, the months since the cohort's diagnosis, 1 to 60, and its two
shares, `pols_waived_init` and `pols_minor_init`, each carried to the instant on its own
buckets' survival. The cohort at lag `l` is in select bucket `ceil(l / 12)` and graduates
to the next at `t = 12 ceil(l / 12) + 1 − l`: each bucket's twelve vintages leave on twelve
different months, which no bucket total can say, so the two columns of 60 lags are what
`Cancer_KR_S`'s formulas fix, and no Reference or column moves the length. A point holds
lags 1 to `min(60, duration_mth − W)`, `W` the 면책기간, three months on the shipped tier
table, since nothing is diagnosed inside it; a point valued in its first `W` months holds
none. A graduation at the valuation instant is in the opening state already: its cohort is
in the bucket it enters, so the graduation flows read 0 at `t = 0` on a point in force.

Each column is history. `Cancer_KR_S` rebuilds every one from issue on today's incidence,
tier, survival, care and lapse tables, `prem_int_rate` and the repricing rate; here they are
read as the row holds them, and a row read from `Cancer_KR_S` under References of its own
carries the history of that basis (UKLIB-SEC-PLAN.md K14). An event that falls at the
valuation date itself is month 0's, made at the valuation date's References and tables, as
on a point issued then: a 갱신 at the valuation instant reprices at today's rate.

`Data.model_point_table` refuses a table any formula could not read, as it is read, naming
the file, the column and every point at fault, and a state `Cancer_KR_S` never brings a
point to: the issue values on a point not yet in force, a repricing factor on a 비갱신형
point, the 유사암 tier used on a point without the diagnosis module, which pays it, and an
ultimate before the first cohort can leave its fifth select year; `Data.diag_cohorts`
refuses the companion the same way, naming its lines; and `Projection.proj_len` refuses a
point the contract does not issue, outside the issue ages 15 to 65 or past the 100세
계약해당일, a point past its frame, a point whose cohorts do not hold its lags, a 갱신형
point repriced before its first 갱신, and a Reference outside its domain, naming the
point. The model reads every column of `model_point_table_sec.csv` but `note`,
which describes the row for a reader, and the four that record where the generator took
each shipped row from: `row_kind`, `source_policy_id`, `source_mth` and `source_refs`. An
administration extract without them reads and projects the same numbers; `run_sec.py`
reads `policy_id`, and the generator's columns where the table carries them, to say where
a point came from.

## The model points

No row of `model_point_table_sec.csv` or `diag_cohorts_sec.csv` is typed by hand. Every one
is generated from `Cancer_KR_S` and its table by `tests/kr_sec_support.py`, from the
`Cancer_KR_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare, so an
edit to a `Cancer_KR_S` row reaches them or fails the suite. In the source repository,
`python tools/gen_sec_points.py Cancer_KR_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `Cancer_KR_S`'s worked example and its designs |
| 11 | derived | S point 1 at S month 2 | inside the 면책기간: no cohort, cover attaching at `t = 1` |
| 12 | derived | S point 1 at S month 12 | the 감액기간's end and the anniversary at `t = 0`, nine cohorts |
| 13 | derived | S point 1 at S month 16 | the first graduation, the month-3 cohort, at the instant |
| 14 | derived | S point 1 at S month 63 | the cohorts full, 60 lags, the ultimates still empty |
| 15 | derived | S point 1 at S month 64 | the ultimates opened at the instant |
| 16 | derived | S point 1 at S month 240 | the 20년납 end at `t = 0`, premiums stopping |
| 17 | derived | S point 1 at S month 447 | the account exhausted at `t = 0` |
| 18 | derived | S point 1 at S month 720 | the 100세 계약해당일: a one-row frame and the maturity at `t = 0` |
| 19 | derived | S point 2 at S month 64 | the female anchor, the ultimates opened |
| 20 | derived | S point 3 at S month 120 | the 갱신형 point's first 갱신 at `t = 0`, at today's rate |
| 21 | derived | S point 4 at S month 24 | the two-year 감액기간's end at `t = 0` |
| 22 | derived | S point 5 at S month 1020 | the youngest issue age's 100세 계약해당일, the longest cover's last row |
| 23 | derived | S point 6 at S month 120 | the oldest point at its 10년납 end |
| 24 | derived | S point 7 at S month 540 | the diagnosis-only point's 100세 계약해당일 |
| 25 | derived | S point 8 at S month 64 | the point without the diagnosis module |
| 26 | derived | S point 9 at S month 84 | the no-waiver 표준형 point, its surrender charge run off |
| 27 | derived | S point 9 at S month 240 | the no-waiver point at its 20년납 end |
| 28 | derived | S point 10 at S month 360 | the 30년납 point at the 70% 유사암 ratio, at its payment end |
| 29 | future | S point 9, 13 months on | to be issued at `t = 13` |
| 30 | derived | S point 3 at S month 245, under a 5% repricing | the 갱신형 point between its second and third 갱신, carrying 1.1025 |

A derived row's `policy_count` is the count `Cancer_KR_S` carries into that month, its
`pols_if(d)`, and its state what S holds there, so the row continues the S projection from
there: point 16 opens with 0.720477 policies, 94.5379% never diagnosed, 1.9659% and
0.8551% in the two ultimates, the 유사암 benefit unused at 97.7805%, and an account of
₩8,157,073.57 a policy. Its `policy_id` is the S row's with the month appended,
`KR-CA-0001-M240`, and a future row's carries the months to issue, `KR-CA-0009-F13`. Row
`t` of a generated point is month `t + source_mth` of its S point. Point 30 is read from
`Cancer_KR_S` run under a 5% repricing, which `source_refs` names, and projected at the
shipped 0%: its factor of 1.1025 is the history of another basis, which no row restated at
the shipped References holds, and the model's fingerprint holds the premiums it carries.

## Counts and timings

Every count of lives is `policy_count()` times a share per policy counted, a recursion that
holds no count, as in jplib's `Cancer_JP_SEC`: the never-diagnosed lives,
`pols_healthy_frac`; the two diagnosed states' twelve select buckets, `pols_waived_dur_frac`
and `pols_minor_dur_frac`, each one cell a month, reading the month before directly, where
`Cancer_KR_S`'s buckets ran two cells a month through their exposures; the month's
diagnoses and graduations, the `*_frac` cells; and the risk premium the account is charged,
`claims_frac`. So the count enters the projection once, and no value per policy, the
account, the surrender value, the 유사암 ledger, moves with it.

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`Cancer_KR_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`:

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if` less the month's new business as it enters, the policies voided by the
  validity adjustment left out where `void_adjust` is on;
- `BEF_DECR`, `pols_if(t)`, the count that weights row `t`, healthy plus diagnosed;
- `BEF_LAPSE`, after the month's deaths;
- `AFT_DECR`, after its lapses, which is the count carried into `t + 1`.

The recursions' base is `t_entry()`, the first month on the books: 0 for a point in force
or issued at the valuation date, `k` for one issued `k` months on, and nothing is counted
before it. At the frame's last row, the 100세 계약해당일, `pols_maturity` takes the lives
left and no cash flow moves, so the count carried into `t = proj_len()` is 0.0.

The validity adjustment, `void_adjust` on, voids at issue the policies diagnosed inside the
면책기간, on new business alone: a point in force at the valuation date carries its state.

Each check's tolerance that a count enters is scaled by `max(policy_count(), 1)`, and
`check_net_cf`'s by the sum assured too, where `Cancer_KR_S`'s are absolute: a residual is
rounding on that many lives, and the checks close on ten million policies.

## Departures from Cancer_KR_S

Each rewritten formula, and why. A formula not named here is `Cancer_KR_S`'s own.

| Cells | Why |
|---|---|
| `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`, `end_mth`, `is_active`, `pols_new_biz` | the two clocks and the count, new; `duration_mth` a closed form, not `BasicTerm_SE`'s recursion |
| `pols_healthy_init`, `pols_waived_init`, `pols_minor_init`, `pols_waived_ult_init`, `pols_minor_ult_init`, `similar_avail_init`, `av_pp_init`, `premium_factor_init` | the opening state's accessors, new; the cohorts read from the companion |
| the `*_frac` cells, and every count as `policy_count()` times one | count-free shares, as in `Cancer_JP_SEC` |
| `pols_waived_dur`, `pols_minor_dur`, `waived_grad`, `minor_grad` | one cell a month, based at `t_entry()`; a graduation from the cohorts read at its own month |
| `pols_if_at`, `pols_if_init`, `pols_death`, `pols_lapse`, `pols_maturity`, `result_pols` | `BEF_NB`, the count in force at the valuation date, the outflows inside the frame, and the new business beside the count |
| `age`, `policy_year`, `cover`, `cover_similar`, `reduction_factor`, `in_force`, `prem_payable`, `pay_months` | the policy clock, each answering for a month outside the frame |
| `mort_rate`, `lapse_rate`, `inc_rate`, `tier_share`, `excess_hazard`, `benefit_ratio`, `tier_wait_months`, `mort_rate_waived_mth`, `mort_rate_minor_mth` | 0 outside the frame, and each table read through the `Data` cell that checked it; no rate is read before issue, the diagnosis shares, `result_pols`' rates and two residuals answering 0 there without reading one |
| `similar_avail`, `similar_used`, `treat_avail`, `treat_cum_pp` | the 유사암 ledger opening at the tier used before the valuation date; the treatment ledger on the cohort's clock |
| `premium_factor` | the factor read, and stepped at each 갱신 after the valuation date |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_new_biz(t)` alone |
| `av_pp`, `surr_chg_pp` | the account opened at `av_pp_init`, its floor written value first, `max(V, 0.0)`, so that a NaN stays NaN and fails a check, where `Cancer_KR_S` wrote `max(0.0, V)`; the surrender charge's run-off on the policy clock |
| `cv_pp` | the 미지급형 cliff at the 납입기간's end on the policy clock, `duration_mth(t)` |
| `risk_prem_pp` | the 위험보험료 the account is charged, read from the shares per policy counted, 0 where no policy is |
| `void_prob` | the validity adjustment on new business alone |
| `claims`, `claim_expenses`, `diag_*` | the claims on the shares, kind by kind |
| `proj_len` | the frame from the valuation date, and every refusal named above |
| the ten checks | the count's three checks' tolerances scaled with `policy_count()`, where `Cancer_KR_S`'s read `pols_if_init()`, and `check_net_cf`'s with it too, beside the sum assured; each floor value first; the duration ledger reading the companion's cohorts; the statement's residual 0 from `t = proj_len()` on, where `Cancer_KR_S`'s lookup raised `KeyError` |
| `Data.model_point_table`, and the new `Data` cells | the in-force interface, the menus and the ranges; each assumption table checked before a value of it is read |

What `Cancer_KR_S`'s own checks reject the frame refuses by name instead: a stay cap below
the longest mean stay, a 미지급형 value during the 납입기간 other than nil, a post-payment
ratio outside 0 to 1. And the loadings each have their bound, found float by float: the
incidence loading may not take a month's invasive or 유사암 incidence past 1, nor the
diagnosed lapse loading the largest monthly lapse rate.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (KRLIB-SEC-PLAN.md KR2, M12).
Compiling changed how each cell reads its inputs and spells its codes, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-10 of each column's largest value (*Tests*, below); and every value a
full sweep of the in-force model cached on the committed points and on the full splice
grid, with every code a cell takes, 50,628,943 of them, was this one's, bit for bit, when
the change was made. Beyond what a sweep asks, the treatment benefit still unused,
`treat_avail(k)`, is refused here at a bucket outside 1 to 6, `invalid bucket`, where
`Cancer_KR_S` and stage "E" computed it, 1.0 at 0 and 0.20804518235702046 at 7, which no
formula reads. Two `Data` cells hold what they held in another form: the incidence and the
유사암 ratio each age of the two grids is read at, rows of a table then, two arrays now,
each over its own table's ages, and the count of each point's cohorts, a series by
`point_id` then, a vector by position now. Cell by cell, at every argument a full modelx
sweep evaluates, the compiled model computes what modelx computes, bit for bit, on the
committed points, on the core of the splice grid, whose points take every branch the full
grid's take and the committed points do not, where the mortality cap binds, at the
contract's longest cover, at the in-force interface's edges, a point counting no policy
among them, on tables that move every array, on keys written as floats, where the claims
total and the risk premium pass the largest float and where a sum's order shows. The
compile tests hold it so on x86-64, and to 1e-12 relative elsewhere, where no run has
shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py cancer                         # in place, beside the model
python build_sec_cy.py cancer --out /tmp/cancer       # elsewhere, with the CSVs
```

The tool exports the model to `Cancer_KR_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `Cancer_KR_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/cancer")                 # the directory holding the build
from Cancer_KR_SEC_nomx_cy import mx_model as model
model.Projection[15].result_cf()                      # point 16, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`expense_maint` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about three minutes with gcc, 188 s here at a load of 2 to 3,
its peak 1,382 MiB, and needs modelx-cython, which needs a C compiler, so the models do not
require it: `pip install modelx-cython`, or `pip install -r requirements-cython.txt` in the
source repository, which pins the release the compile tests run. `run_sec.py --cython`
builds in place when it finds no build, or one older than the model, the sample, the spec
or the tool, and `--build DIR` runs a build made with `--out DIR`. Nothing a build writes is
committed. All of it derives from committed files, and an extension module is built for one
operating system, processor and Python (`_mx_classes.cpython-313-x86_64-linux-gnu.so`
here); in place, `.gitignore` covers all of it. The tool is the library's own, so lifelib
and a `lifelib.create()` copy build as the source repository does.

### What compiling changed, and why

A compiled cell is fast when its body is C, and types alone do not make it so: a cell
whose body still looks a value up in a DataFrame or compares text runs Python under its C
declaration. So each input now reaches a cell as a number, as uslib's `Term_US_SEC` was
taught first (USLIB-SEC-PLAN.md R1 to R17), and krlib's `Term_KR_SEC` and
`Medical_KR_SEC` before this model:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[15]` is point 16, and `point_id()` returns the
  label, which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `premium_mth_pp()` is `float(data.premium()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The six scalars of the opening state are
  vectors too, and the diagnosed cohorts two arrays by point and lag, a column a state,
  61 wide: lags 1 to 60, which `Cancer_KR_S`'s formulas fix, NaN at lag 0 and past each
  point's last lag, which `proj_len()` holds the point to before a lag is read.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes the sex into the row of
  the mortality, incidence, tier share and survival arrays it selects, `sex_code`, M 0 and
  F 1, and the chassis, the waiver trigger and the surrender-value form into the one flag
  each of `Cancer_KR_S`'s formulas branches on, `is_gaengsin`, `is_diag_waiver` and
  `is_pyojun`; the four module flags are ints, as `Cancer_KR_S` reads them with `int`.
  The labels `sex()`, `chassis()`, `waiver_trigger()` and `cv_form()` still validate their
  columns and return their text, and `policy_id()` its column, for a reader. Each decodes
  as `Cancer_KR_S` reads the column, which a test holds on every value a column can hold,
  and what it cannot hold it refuses (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from the table's first age, `mort_age_first`, so that the index is
  the age less the first, 86 wide as shipped, ages 15 to 100: sized by the table's own
  ages, which `Data` holds to one row an age, it pads nothing below the first, so that a
  table moved whole to far ages is no wider (KRLIB-SEC-PLAN.md §4, *Decided at M2*). The
  incidence grid and the tier shares, keyed by sex and an anchor age, are
  `inc_rate_by_age` and `tier_share_by_age`, the annual incidence and the three shares at
  every whole age from its own table's first age to its last, 0 to 100 and 20 to 80 as
  shipped, 2 by 101 and 3 by 2 by 61, each formed in `Data` as `Cancer_KR_S` forms it at
  that age, the incidence's log-linear interpolation with `math`, before the loading, and
  the shares' linear one: `inc_rate(t)` and `tier_share(col, t)` read their point's row at
  the attained age held to their table's span, its first and last row where `Cancer_KR_S`
  clamps to them, and `proj_len()`'s bound on the incidence loading reads every age of
  the contract so. Each table's check refuses two consecutive ages of a sex more than 20
  years apart, the published grid's being ten and the shares' anchors twenty, so that each
  array is sized by its own file's rows: a far age among the others, which would stretch
  an array past any memory in both engines, is named by its line before any array is
  made, and a table moved whole to far ages is read as it stands (KRLIB-SEC-PLAN.md §6.5,
  M12's review, finding 2). The survival table is two arrays by sex, tier code and select
  year 1 to 6, the excess hazard and the month's excess survival, `exp(−μ / 12)`, formed
  in `Data` with `math`, NaN where the table holds no row, at the 고액암 and 유사암 tiers
  and at year 0; the care table five vectors by select year, 1 to 6, NaN at 0, beside the
  treatment benefit still unused in each bucket, `exp(−H)`, formed in `Data` with `math`;
  the tier table two vectors by tier code; and the lapse table three floats. Each is read
  by one cell, which checks its key first: `mort_rate` refuses an attained age below the
  table by name and holds one past it at the last, `excess_hazard` and `excess_surv_mth`
  refuse a tier the survival table does not hold and a bucket outside 1 to 6, and the care
  readers, `hosp_adm_yr` to `treat_hazard_yr`, and `treat_avail` a bucket outside 1 to 6.
- **Codes.** A timing, a kind, a tier or a tier share, which `Cancer_KR_S` spells as text,
  is an int Reference named as the text: `BEF_NB = 0` to `AFT_DECR = 3`, in the order of
  their instants within the month; `DIAG_GEN = 0` to `MATURITY = 9`, in `result_cf()`'s
  order; `HIGH = 0` to `SIMILAR = 3`, in the tier table's; and `MINOR_SHARE = 0` to
  `SIMILAR_SHARE = 2`, in the tier share table's, a tier and a share, which `Cancer_KR_S`
  names in lower case, in capitals. A call reads as before, less the quotes:
  `pols_if_at(t, BEF_DECR)`, `excess_hazard(GENERAL, k)`, `tier_share(MINOR_SHARE, t)`. A
  string argument would give the cell a dictionary for a cache, where a code indexes a C
  array, so codes are numbered from 0 without a gap. The select buckets stay
  `Cancer_KR_S`'s ints, 1 to 6.
- **The claims total, a code of its own.** `Cancer_KR_S` totals the ten kinds as
  `claims(t)`, `kind` defaulted to `None`, with Python's `sum`. A default compiles as a
  keyword parameter the typing guard refuses, and `None` is no C integer, so the total is
  `claims(t, ALL)`, `ALL = 10`, and `net_cf` reads it. Up to nine kinds are paid in a
  month, and a total added left to right parts from `sum`'s, which compensates since
  Python 3.12 (KRLIB-SEC-PLAN.md §6.5, *C*, *Sums*). So the total is `sum`'s loop written
  out, as the sums below are, and a test holds it to `Cancer_KR_S`'s by its bits in every
  month of every twin it compares. Its eleven codes set the width of the claims' caches,
  and so of `pols_if_at`'s and of the buckets' cells of a month.
- **The sums, written out.** `Cancer_KR_S` sums with `sum` over a generator, which a
  compiled cell would run as a Python object: the risk premium's seven kinds,
  `risk_prem_pp`, and each diagnosed state's six buckets, `pols_waived_frac` and
  `pols_minor_frac`, beside the claims total. Each adds the same terms in the same order
  in a loop compensated as `sum` compensates floats from Python 3.12, Neumaier's
  improvement of Kahan's summation, its error added back only where it is a finite number,
  and returns `Cancer_KR_S`'s number to the last bit, which a test holds by `float.hex`,
  past the largest float too, and on rows of its own where each sum's order shows. On
  Python 3.11, whose `sum` adds left to right, `Cancer_KR_S`'s sums part from these in
  their last bits: the bit tests skip there, naming Python 3.11, and four residuals the
  sums reach part from S's, the two counts' roll-forwards and the duration ledger's by at
  most 1.1e-16 and the cash flow statement's by at most 5.8e-11 won, which the twin
  identity holds at a tenth of each check's tolerance there (*Tests*, below).
- **The cash-flow statement's residual, on its cells.** `Cancer_KR_S`'s
  `check_net_cf_resid(t)` rebuilds `net_cf` from the report's row, its `claims_*`
  columns added with `sum` over numpy's floats, on which `sum` does not compensate. A
  report is a reporting cell no compiled cell may call, so the residual reads the cells
  each column is made of, the ten kinds added left to right from 0, as `sum` adds the
  row: the same floats in the same order, on every Python.
- **Values formed with `math`, in `Data`.** `Cancer_KR_S` takes `math.exp` and
  `math.log` in its formulas: the incidence's interpolation, the excess survival of a
  diagnosed life's month and the treatment benefit still unused. A compiled cell calls
  no Python, so each is formed once in `Data`, by the same expression on the same floats,
  and read: `inc_rate(t)`, `excess_surv_mth(tier, k)`, new, and `treat_avail(k)`.
- **Powers past the largest float.** The 갱신형 repricing, `(1 + r)^n`, and expense
  inflation, `(1 + π)^(t // 12)`, call Python's own power where theirs is infinite from a
  finite base, so that the compiled model raises the platform's `OverflowError` as modelx
  does (uslib's *Record — M22* form), rather than carry an infinity on: a repricing of
  about 1e60 a 갱신 reaches it at the sixth, and an inflation of 1e38 a year in the tenth
  year. From a base that is not finite, an inflation of NaN or an infinity, which the
  frame holds, the power is Python's NaN or infinity in both engines. Every other power
  raises a base the frame and `Data` hold from 0 to 1, or 1 plus the 예정이율, above 0, to a
  fraction of 1 or less, or to the 면책기간's months, an int.
- **No divisor reaches 0.** Every division in a projection cell is by a constant, a
  Reference the frame holds above 0, or behind a test of its divisor: the lapse curve by
  its first year's rate, which `Data` holds above 0, and by the payment years less one,
  2 or more; the amounts by `sa_ref`; the 갱신 count by `renewal_months`, 1 or more; the
  surrender charge's run-off by its months, 12 or more; and the risk premium and the
  유사암 tier's use by the policies in force, each tested above 0 first.
- **No Python call kept.** No formula outside the reporting cells calls a Python builtin
  outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and `range`, which
  Cython turns into C on C numbers, and every `int` is of a C integer, an element of an
  int64 vector.
- **Reporting cells stay Python.** `model_point()`, the five label accessors and the two
  reports return a table row, text and DataFrames, for a reader, for `run_sec.py` and for
  the comparison with `Cancer_KR_S`. No other cell calls them, so they cost the projection
  nothing. The ten checks compile to C, each a `bint`.

The `Data` docstring lists its 50 vectors, arrays, extents and rates, each with
the column or file it comes from. The readers and checks stay Python, returning
DataFrames, a series and a path, and no `Projection` cell but `model_point()` reads them.
Every other cell of `Projection`, 158 of its 166, returns a C `bint`, `long long`
or `double`, and caches a single value, or a C array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,143 by `t`, of `double`, `long long` or `bint` | the 78 cells of `t` alone: every count, share, rate and cash flow of the month; the policy clock, its year and the attained age; the month's residuals; `is_active`; and the treatment ledger, on its own clock |
| a C array of 1,143 by 11 | the 18 cells of `t` and a code or a bucket: `pols_if_at(t, timing)`, `claims(t, kind)` and `claims_frac(t, kind)`, and the buckets' cells of `t` and `k`, their survival, mortality, exposures, counts, shares and graduations |
| a C array of 3 by 1,143 | `tier_share(col, t)` |
| a C array of 4 by 11 | `excess_hazard(tier, k)` and `excess_surv_mth(tier, k)` |
| a C array of 7 by bucket | `treat_avail(k)` and the care table's five readers |
| a C array of 61 by lag | `pols_waived_init(lag)` and `pols_minor_init(lag)` |
| a C array of 4 by tier | `benefit_ratio(tier)` and `tier_wait_months(tier)` |
| one `bint`, `long long` or `double` | the 49 other cells without a parameter: the point's numbers, flags and opening state, the ends of its frame, the amounts, the surrender charge's period, and the ten checks |
| a Python object, or `str` | the eight reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell the
run never calls compiles as a Python object. So `sample_sec.py` runs the two reports and
the ten checks on every committed point, and then the cells no report reaches:
`model_point()` and the five labels, which only a reader asks for; `point_id()`, which only
a refusal names; `pols_if_init()` and `prem_int_rate_used()`, which no formula reads;
`excess_hazard`, whose month's survival the diagnosed mortality reads instead; the counts
of the first diagnoses from each state and of the graduations, whose shares the recursions
read instead; and the count at `BEF_DECR`, `BEF_LAPSE` and `AFT_DECR`, which no formula
reads, in every month of the frame and the month after it. It runs the committed points
alone: the export reads the CSVs of the directory the build is made in, which in place is
the product directory. The committed points leave branches untaken: the validity
adjustment, the 갱신형 repricing, the diagnosed lapse loading and the incidence loading,
which the splice grid's References switch on; the mortality cap, which the capped splice
reaches; and a power past the largest float, which the refusals reach. That still types
every cell, because every branch of a cell returns the one type its others return, a count
a float in every branch, `0.0` or `False` outside cover, and on points that take those
branches the compiled model computes modelx's numbers (above). The sample also raises the
recursion limit, which modelx raises and its export does not (*What a compiled run needs*,
below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and
in the month after it, `t = proj_len()`, which the roll-forwards read and the compile
tests' full sweep evaluates every monthly cell at; plus one because the index starts at
0, and no more, which a test holds to the spec's own derivation:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,143 | 1,142. The longest cover runs from `issue_age_min`, 15, to `expiry_age_max`, 100, 1,021 months to the 100세 계약해당일; issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, its frame is 1,141 months, `t = 0 … 1,140`, and the month after, 1,141, whose roll-forwards' residuals read the count and the diagnosed count carried into 1,142 |
| `t`, `timing`; `t`, `kind`; `t`, `k` | 1,143 by 11 | `t` as above, by the four timings, by the ten kinds and their total, and by the select buckets 1 to 6: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2); the timings 4 to 10, the kinds past a cell's and the buckets 0 and 7 to 10, inside it, each cell refuses |
| `col`, `t` | 3 by 1,143 | the tier shares 0 to 2, by `t` as above |
| `tier`, `k` | 4 by 11 | the tiers 0 to 3, by the buckets of the cells of `t` and `k`, whose diagnosed mortality reads the survival at its own bucket, so that a bucket inside their width reaches the survival's refusal in both engines |
| `k` | 7 | 6: the care table's years and the treatment benefit unused, the sixth the ultimate |
| `lag` | 61 | 60: five select years of twelve months, which `Cancer_KR_S`'s formulas fix |
| `tier` | 4 | 3: the tiers of the benefit ratio and the 면책기간 |

`proj_len()` refuses an issue age outside `issue_age_min` to `issue_age_max` and an expiry
above `expiry_age_max`, in modelx as compiled, and `Data` a point issued more than
`future_horizon_mth` months ahead, so no report on a point the model projects runs past
these caches. Those three References and the horizon are the contract the sizes are
derived from; no cache is keyed by a table's key, an age or a lag past the companion's
sixty, so no input bounds one. Lower `issue_age_min`, raise `expiry_age_max` or lengthen
the horizon, and a report runs past the caches in the compiled model alone: an argument
past its size raises `IndexError`, naming nothing, where modelx projects. Each needs the
sizes derived again, as `spec_sec.py` derives them, and a rebuild; a longer horizon, `t`
raised to 12 × (100 − 15) + 3 + the horizon.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `n` in `premium_factor(t)`, stays a Python object, though the cell
is typed `double`; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of every
decrement here, is a complex power, which gcc computes with `cpow` rather than `pow`, and
its last bits can differ from Python's; and gcc fuses a multiply and an add where the
target has the instruction, one rounding where Python rounds twice. The tool's docstring
has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the measurements
that put each there. With all four, every compiled value here agrees with modelx bit for
bit. The compile tests hold each directive in the module's first line, and a static test
holds the tool's line to the two and no other: `cdivision=True` would make `//` on C
integers truncate where Python floors, which only a full sweep would meet, through a
future point's policy year before issue, and `boundscheck=False` or `wraparound=False`
would change what an `idx` outside the table reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of
3,827,104 bytes, the type's basic size, which holds every cell's cache, and deleting it,
`del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference
cycles, and only Python's cyclic collector frees it. That is why `run_sec.py --block`
collects after each release, in its frame pass and in its projections (*Run it*, above),
and a test runs the compiled runner on the committed points and finds no ItemSpace but the
base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no limit
raised. What it needs is stack. The deepest calls the contract allows run its chains back
to `t_entry()`, one cell a month, at the longest cover, issued at 15 and run to the 100세
계약해당일, 1,021 months, now or 120 months on: compiled with gcc a cold `net_cf` or claims
total in the last month needs 247 KiB, between 246 and 248, on the same point restated in
force at 4, inside its 감액기간, its one cohort read at the chains' foot, 1,017 months, and
246, between 244 and 246, on the points issued now and later, as does every other chain's
head but the never-diagnosed share's, between 179 and 181, and the account's, between 197
and 199. The treatment ledger, whose months count from a diagnosis at month 0, runs back
to 0, 1,142 cells on the point issued later, and needs between 212 and 214 KiB. A test
runs each head on those rows in a thread of 1 MiB, the stack Windows gives a program's main
thread unless the program is linked for more, and again on the main thread, which is where
`run_sec.py --cython` runs; 1 MiB is four times the deepest. MSVC's frames may be larger
than gcc's, and the `cython_kr` CI job, which runs the test on Windows too, is the check on
them. The export recurses in Python instead, and the deepest of the cells the last month
and the month after it read, each bisected called cold, is the treatment ledger's residual
in the month after the frame on the point issued later: it needs a recursion limit of
2,298, where `net_cf` needs 2,092 and the account 2,084, and the reports and checks, which
run in ascending `t`, 50; so `sample_sec.py` sets 10,000, four times the deepest, rounded
up to the thousand.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table and of the cohorts, each assumption table a reader cannot read,
each point the frame refuses, each Reference outside its domain, a key read beyond a
table, and what the vectors cannot hold, in a cell typed `long long` or `double` as in a
Python one, each naming its point's label on an extract whose labels are no row's position
plus one.

A message prints each Reference as the compiled model holds it: a rate, an amount, a
loading and the cover's References as a float, and an age bound as an int. So a rate
written as an int, or a bound written as a float, gives one message in both engines,
which a test holds for each Reference a refusal prints. Each bound, `issue_age_min`,
`issue_age_max`, `expiry_age_max` and `Data`'s `future_horizon_mth`, is an int, a C
`long long` compiled. modelx refuses one not finite by name on every point, and one not
whole too, the horizon in `Data`; the compiled model raises as NaN or an infinity is set,
naming nothing, before anything computes, and truncates a float as it is set:
`issue_age_min` 15.5 runs compiled as 15, which modelx refuses by name, and the horizon
12.5 as 12 and −0.5 as 0, which `Data` refuses as not a whole number of months. A test
holds what the compiled model does as each is set. No formula but the refusals reads a
bound, so it changes no number of a point both engines accept. So set each bound as a
whole number.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; and, as
  since the in-force step, a duration, an age, a term, a wait, a 감액기간 or a module flag
  that is not a whole number below `2**53` in size, a sex other than M and F and a chassis,
  a waiver trigger or a surrender-value form off its menu. A key written as a float, an
  age `35.0`, is read by its value, as `Cancer_KR_S`'s lookups match it.
- A key beyond a table, by the one cell that reads it, where `Cancer_KR_S`'s lookup raised
  `KeyError`: `point_id 1: mort_table.csv has no rate at attained age 40`, from
  `mort_rate(t)` on a table starting at 41.
- A power past the largest float, which Python's float power refuses with
  `OverflowError` where C's `pow` gives an infinity: the 갱신형 repricing and expense
  inflation, from a finite base (above).
- A timing or a kind no cell takes, by the cell, as `Cancer_KR_S`'s are: `invalid timing`
  and `invalid kind`. And a tier, a share or a bucket no cell takes, by the cell, this
  model's own: `invalid tier`, `invalid share` and `invalid bucket`, where `Cancer_KR_S`
  read a tier's and a share's row by `.loc`, raising `KeyError`, and computed the
  treatment benefit still unused at any bucket, as stage "E" did.
- An age far past a grid's others, by the grid's check, the file, the line and the age
  named: `incidence_table.csv: the ages of each sex must lie at most 20 years apart, one
  row to the next; sex M age 1000000000 on line 24 lies 999999900 years past age 100 on
  line 12`.

An argument outside a cache raises `IndexError` in the compiled model alone: a cell of `t`
at 1,143 or −1, `net_cf(1143)` say, which modelx answers with 0, the month being outside
cover, or the 1 of a survival, and the count's, the claims' and a bucket's at 1,143;
`pols_if_at(t, 11)`, `claims(t, 11)`, `claims_frac(t, -1)` and a cell of a bucket at 11,
which modelx refuses as a timing, a kind or a bucket it does not take, or answers with 0
as a graduation does; `tier_share(3, t)`, `excess_hazard(4, k)`, `excess_hazard(tier, 11)`,
`benefit_ratio(4)` and each care reader at 7, which modelx refuses as a share, a tier or a
bucket; `pols_waived_init(61)` and `pols_waived_init(-1)`, which modelx answers with 0, no
cohort being held there; the treatment ledger at 1,143, which modelx runs on its own clock;
and, inside the `t` cache, `check_pols_roll_fwd_resid(1142)` and
`check_cancer_roll_fwd_resid(1142)`, which read the counts at 1,143, past it, where modelx
answers 0.0. An `idx` past the last row is refused in both, with an `IndexError` at the
first read of a vector, and `Projection[-1]` reads every vector at its last element in
both, so it is the table's last point, under that point's own `point_id()`; the compiled
refusal test holds both against modelx.

### Speed

`python tools/bench_sec_cy.py krlib/cancer` builds the model into a temporary directory and
times one block run on three engines: modelx, the export and the compiled model. Each engine
runs the committed table repeated, in a process of its own, as `run_sec.py --block` runs a
block, each point projected and then released, and the diagnosed cohorts' companion repeated
with it, each copy's rows under its own points. `net_cf` is `net_cf(t)` summed over the
frame, the projection alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`;
`result_cf` is the report `run_sec.py` prints, which builds a DataFrame for each point. Each
run of the tool takes the fastest of three runs of each engine and loop. The tool was run on
one build of the model, `--build`, until three of its runs had every engine's run start at a
1-minute load below 2, by the load the tool records as each starts, and each time below is
the median of those three, with the range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 2.67 ms (2.62–3.60) | 3.52 ms (3.51–4.16) | 112–113 MB |
| export | 600 | 56.7 ms (51.5–80.7) | 57.7 ms (52.9–79.2) | 112–113 MB |
| modelx | 120 | 1,770 ms (1,710–2,110) | 1,900 ms (1,820–2,130) | 367–368 MB |

On `net_cf` the compiled model runs 21.6 times its export (19.3 to 22.4 over the three), and
on `result_cf`, where building the DataFrame takes about a quarter of its time, 16.4 times
(15.0 to 19.0); it runs 642 times modelx on `net_cf` (588 to 675) and 518 on `result_cf`
(512 to 539). jplib's `Cancer_JP_SEC`, timed the same way on its own points, ran 12.1 times
its export on `net_cf` (11.9 to 13.5) and 7.9 on `result_cf` (7.3 to 8.3), and `Term_KR_SEC`
13.5 and 6.3. The release keeps a block flat: the compiled model's peak grew by less than
0.1 MB over its 6,000 points in every run, where modelx's grew by 254.1 to 255.3 MB over its
120. Reading the nine files and building every `Data` vector and array for those points took
0.22 s, and asking every point for its frame, the runner's first pass, 1.02 to 1.11 s. Every
engine, loop and run summed `net_cf` over a copy of the table to the same -247,340,850.2, to
1e-9 relative.

Measured on 2026-12-24 and 2026-12-25 on a shared machine, no other heavy run beside it: 4
CPUs (an Intel Xeon at 2.10 GHz), each engine's run starting at a 1-minute load between 0.92
and 1.19, no run of the tool set aside; Linux, Python 3.13.18 and gcc 13.3.0, with modelx
0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, on one build of the
model, `--build`.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`Cancer_KR_S`'s ten points, every cell `Cancer_KR_S` caches agrees with this model's at the
same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so every
golden of `tests/test_cancer_kr.py` holds here with no number copied. The timings, kinds,
tiers and shares are compared as the codes of the same names, `Cancer_KR_S`'s claims total,
`claims(t)`, with `claims(t, ALL)`. On Python 3.11, whose `sum` adds left to right, four
residuals the sums reach, the two counts' roll-forwards, the duration ledger's and the cash
flow statement's, are held at a tenth of each check's tolerance on the twin, and every
other cell as everywhere (*The compiled model*). It also holds the family's other rules:
every frame opens at `t = 0`, `pols_if` is the `BEF_DECR` count, new business enters once,
and nothing happens before issue.

`tests/test_cancer_kr_sec.py` holds the plan's tests (KRLIB-SEC-PLAN.md §5) and the
product's facts: the splice, each S point restated in force at months that straddle the
product's events and continuing S's projection in every cell, and where the mortality cap
takes every life; future new business, S's projection `k` months on; the recursions' rules
and the chains one cell a month, and no cell a chain recurses through building text; the
count algebra on the committed points; the malformed tables and cohorts, the contract's
bounds and each Reference's domain, each refused value written as an int too; regeneration;
and the Phase 1 fingerprint. By default it runs a core of the splice grid, which a test
holds to reach every branch the full grid reaches, the 갱신형 point issued later, before its
first 갱신, among its rows since M12's review (finding 8); with `KRLIB_SEC_FULL=1` it runs
the rest. And:

- **The C step's representation**, in modelx: the claims total, the risk premium's seven
  kinds and the two diagnosed states' six buckets are each its month's own terms summed as
  `sum` adds them, in every month of every committed point, none, one, eight and nine kinds
  paid together among them, and `Cancer_KR_S`'s sums by their bits on the twins compared
  with S, S's order written out on rows of the test's own where the reverse order parts
  from it, and S's infinity where the claims pass the largest float, and where the risk
  premium's seven kinds do on a row the frame accepts, the account taking it at its
  floor; each bit test skipped on Python 3.11, whose `sum` adds left to right, but the
  risk premium's past the largest float, held there to 1e-15 where finite and by its bits
  where not, which the `test` job's 3.11 step runs; every value each decoded column can hold
  decodes as `Cancer_KR_S` reads it, the sex's row of the mortality and survival arrays
  holding S's values at every age and bucket; each array holds its table as S reads it on
  tables in the reverse of their keys' order, the tier table's four benefit ratios apart,
  the twins on them S's, and a grid moved whole to far ages at its own span; the cohorts',
  the survival table's and the care table's padding holds NaN where no file does and nothing
  else, and each reader refuses a key outside its array, the mortality rate an age below
  the table on an extract labelled otherwise than by position; the mortality array is held
  from the table's first age, so that on a table moved whole by `2**40` it is the shipped
  array and the first point is refused by name; each `Data` vector is the int64 or float64,
  of the shape and from the column or file, the `Data` docstring's table states, each code
  the value the `Projection` docstring's *Codes* states, and each parameterless cell
  returns a Python number; `spec_sec.py`'s sizes, and each cell's parameters they size it
  by, and `sample_sec.py`'s recursion limit are what their comments derive; the runner
  rebuilds in place exactly when a source is newer than its build; a label the vectors
  cannot hold and a code no cell takes are refused; and each power past the largest float
  raises what `Cancer_KR_S` raises, and a power from a base that is not finite returns
  what it returns.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid's core, where the mortality cap
  binds, at the contract's longest cover, at the in-force interface's edges, a point
  counting no policy among them, on tables that move every array, on keys written as
  floats, where the claims total and the risk premium pass the largest float and where a
  sum's order shows, bit for bit on x86-64, each row projecting in its chunk; `Data`'s
  mortality array, on a table moved whole by `2**40`, is modelx's, the shipped array; a
  residual NaN from an input the frame accepts reaches its check as in
  modelx; it refuses what modelx refuses, message for message, every refusal of the
  in-force suite among them, each naming its point's label on an extract labelled
  otherwise than by position, and raises `IndexError` past its caches, from the two
  roll-forwards' residuals inside the `t` cache that read past it, and past the table's last
  row; an int Reference set to NaN raises `ValueError`, and one set to an infinity
  `OverflowError`, as it is set, naming nothing, and a bound set to a value that is not
  whole is truncated; the deepest cold call of every chain at the longest cover and on
  the row in force at 4, and the treatment ledger's, runs on a stack of 1 MiB and on the
  main thread; a Reference set
  late clears no cache; and `run_sec.py --cython` prints what modelx prints. A test with
  no compiler holds every C4 comparison's `also` to the codes each cell takes in modelx,
  row by row.

The model's fingerprint, every committed point's `result_cf()` and `result_pols()` in
brief, is frozen at the end of the module, and every later version, the compiled one among
them, must reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[R5]: #krlib-cancer-r5
[std]: #krlib-std
<!-- END generated citation links -->
