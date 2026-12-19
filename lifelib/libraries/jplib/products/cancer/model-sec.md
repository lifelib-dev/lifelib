# In-Force Implementation Notes

**Status:** Draft, 2026-12-08. `Cancer_JP_SEC` is [`Cancer_JP_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of their cover, and policies to be written in the ten
years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The
product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`:
the same formulas compile under modelx-cython, from `sample_sec.py` and `spec_sec.py`
beside the model (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Cancer_JP_S` on another time axis, and it reads `Cancer_JP_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are sourced, and so is the
> incidence basis, the 罹患率 of 全国がん登録 by five-year age band, which
> [`model.md`](model.md) cites; everything else is a **[std]** standardization, the sex
> split of that basis, the mortality table, a documented proxy for 第三分野標準生命表2018,
> the post-diagnosis survival, the relapse hazard, the care frequencies, the expense scale
> and the premium among it. Replace the assumption tables with company data before drawing
> any conclusion from the numbers.

## Run it

```bash
python products/cancer/run_sec.py             # point 1: the anchor cell, issued at t = 0
python products/cancer/run_sec.py 10          # point 10: the anchor cell in force 27 months
python products/cancer/run_sec.py --block     # every model point, summed row by row
python products/cancer/run_sec.py 10 --cython # point 10 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about two minutes,
and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints point 1's first twelve rows, `t = 0 … 11`, which are `Cancer_JP_S`'s
point 1's, with the policy counts and the ledgers behind them. Three lines to the same
thing for point 10:

```python
import modelx as mx
model = mx.read_model("products/cancer/Cancer_JP_SEC")
model.Projection[9].result_cf()      # point 10, the table's tenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `Cancer_JP_S`'s takes a `point_id`: `Projection[9]` is point 10, and its
`point_id()` says so. `result_cf()` has `Cancer_JP_S`'s columns — `pols_if`, `pols_healthy`,
`pols_cancer`, `premiums`, the nine claim lines from `claims_diag` to `claims_lapse`,
`expenses`, `claim_expenses`, `commissions` and `net_cf` — with one row per month from the
valuation date, `t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on
the same rows: `Cancer_JP_S`'s columns, the three states, the decrements, the triggers, the
in-situ allowance, the two ledgers and the rates, with `pols_new_biz`, the policies issued
in the month, second.

For a point in force the runner prints, beside its frame, the state it opens with: the
shares of its count never diagnosed, locked in a two-year cycle and out of one; the
上皮内新生物 allowance per never-diagnosed policy; the treatment months and the 先進医療
reimbursements paid per diagnosed policy, the rider marked when it is exhausted; the lapse
ratio the selective loading reads; and the 定期 repricing so far.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "gan hoken (cancer insurance)", the chassis
"shushin" and "teiki", and amounts are in JPY.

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
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`, the lapse table's key, and `age(t) = issue_age() + duration_mth(t) // 12`, the
  attained 満年齢, which keys the mortality table, the 罹患率 band and its sex factor, and
  the stay table's band. `end_mth()` is `Cancer_JP_S`'s frame from issue on that clock, the
  policy month cover ends at: `12 (omega_age() − x + 1)`, to the end of the terminal age of
  the point's sex. `BasicTerm_SE` reaches the same numbers by adding one a month, a
  recursion as long as the frame; the closed form needs no such chain of calls.

Point 10 is the anchor cell in force 27 months. At `t = 0` it is in policy year 3, at
attained age 42, and its frame has 897 rows, `t = 0 … 896`; `Cancer_JP_S` projects the
same months as its rows 27 to 923. Point 21 is the no-waiver point to be issued 13 months
after the valuation date: `duration_mth(0) = −13`, it is on the books from
`t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 901 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age; the 罹患率 band, its sex factor and the stay table's band at the attained age; the lapse table by policy year; the 90-day waiting period; the 65歳払済 premium end; the ten-year renewals of the 定期 flag; renewal commission from the second policy year; the end of cover at the terminal age | expense inflation, `expense_maint(t) = 250 × 1.01^(t // 12)` |

The two-year cycle runs from each payment trigger, a difference of months both clocks
measure alike. Expense inflation alone runs on `t`, stepping on each anniversary of the
valuation date, so the maintenance charge is in valuation-date yen, for every point alike.
Acquisition, ¥20,000 per policy issued, and the initial commission, 1.5 times the
annualized premium per policy issued, are charged in the issue month and not inflated, as
in `basiclife/BasicTerm_SE`.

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
`Cancer_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `Cancer_JP_S` charges acquisition and the initial commission once a point,
in its first month, whatever the point's count, where this model charges them per policy
issued; the two agree at a count of one policy, the count every `Cancer_JP_S` point
carries.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Cancer_JP_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and
nine columns of opening state, each a scalar; a companion, `locked_pipeline_sec.csv`,
holds the tenth, the lives inside a two-year cycle, by the months since its trigger. Each
is measured at the **valuation instant**, the start of month 0, before any month-0 event:
what `Cancer_JP_S` carries into the month the point is valued at. An event that falls at
the valuation date itself is month 0's, the projection's first, made at the References and
the tables of the valuation date, as it is on a policy issued then, and is not history
(USLIB-SEC-PLAN.md D6, precised at its M7): on the 定期 point valued in its 120th policy
month, its first renewal falls at `t = 0` and reprices at the valuation date's
`renew_reprice_rate`. A cycle that runs out at the valuation instant is open, as
`Cancer_JP_S`'s state entering that month already holds the cohort it releases. Each
column is what the policy has had, never re-derived from a Reference or a table, which is
an assumption from the valuation date on, so that an assumption changed there reaches back
over no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Meaning |
|---|---|---|
| `policy_count` | policies, not necessarily whole | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `pols_healthy_init` | a share of the policies in force, 0 to 1 | never diagnosed with an 悪性新生物: the lives that pay premium on the composite and still carry the first-diagnosis benefit |
| `pols_open_init` | a share of the policies in force, 0 to 1 | diagnosed, the cycle run out: eligible for a repeat payment; 0 before policy month `C + W`, 27 as shipped |
| `insitu_avail_init` | a probability per never-diagnosed policy, 0 to 1 | that the once-only 上皮内新生物 (*jōhinai shinseibutsu*, carcinoma in situ) tier is unused |
| `treat_months_init` | months per diagnosed life, zero or more, to the point's `treat_cap` within what its check allows | the がん治療給付金 months paid toward the lifetime cap, the cohort average first diagnoses have diluted |
| `adv_paid_init` | yen per diagnosed life, zero or more, to the cap it draws on within what its check allows | the 先進医療 (*senshin iryō*, advanced medicine) 技術料 paid toward the lifetime cap, diluted likewise; 0 without the rider |
| `adv_capped_init` | 0 or 1 | whether the 先進医療 rider was exhausted before the valuation date, its ledger having reached the cap; 0 without the rider |
| `lapse_cum_init` | a share of the policies issued, 0 to 1 | the issued cohort's lapses while never diagnosed, `Cancer_JP_S`'s `lapse_cum`, which the selective-lapse loading on incidence compares with `sel_lapse_ref` |
| `cohort_frac_init` | a share of the policies issued, 0 to 1 | the share of the issued cohort in force and never diagnosed, `Cancer_JP_S`'s count on its one policy issued, from which the lapsed share goes on; 1 on a point not yet in force |
| `premium_factor_init` | a factor, above 0 | the repricing the 定期 flag's renewals before the valuation date have given; 1 on the 終身 chassis |

`locked_pipeline_sec.csv` holds, for each point in force, one row a `lag`, the months since
the payment trigger that started a cohort's cycle, from 1 to `cycle_months − 1`:
`pols_locked_init`, the cohort carried to the valuation instant on the diagnosed survival,
a share of the policies in force. The diagnosis benefit repeats at most once in `C` months
from the previous trigger, and `Cancer_JP_S` writes that as a delay, each cohort unlocking
`C` months after its trigger, carried on the diagnosed decrements alone, so the locked
lives are history no scalar holds: the cohort at lag `k` unlocks at `t = C − k`. A point
holds a row for each lag from 1 to `min(C − 1, duration_mth − W)`, 0 or not, since no
trigger falls inside the waiting period, so the pipeline fills over the first `C + W − 1`
months, 26 as shipped; a point not yet in force holds none. `point_id` is the only key to
a point. Diagnosed lives are not carried by the months since diagnosis: the excess hazard
is flat over the diagnosed lifetime, so the diagnosed state needs no cohorts but the
cycle's.

A value standing for an event is carried with a flag beside it (UKLIB-SEC-PLAN.md §6.2,
*Record — M3*): read off the ledger alone, a 先進医療 rider exhausted before the valuation
date would reopen under a cap raised at it, where `Cancer_JP_S`'s room, `max(0, cap − V)`,
reads room again. The ledger is an expected value per diagnosed life, diluted each month
by the month's first diagnoses, so it reaches its cap only where a month's frequency is 1,
`adv_freq` at the 12 a year `proj_len()` allows, and nobody is newly diagnosed, as on a
female point past 100, where the sex limb is 0; no `Cancer_JP_S` run at the shipped
frequency sets the flag. The treatment ledger needs none: its cap is the point's
`treat_cap`, a term of the contract no Reference moves.

The model reads every column of `model_point_table_sec.csv` but five, `issue_date` and the
four that record where the generator took each shipped row from, `row_kind`,
`source_policy_id`, `source_mth` and `source_refs`: no cell or check reads them, and an
administration extract need not carry the generator's four. `run_sec.py`'s report reads the
first three of those where the table has `row_kind`, to name the row of `Cancer_JP_S`'s
table each point was taken from, and leaves that out where the table has none; a table with
`row_kind` but without either of the other two meets `KeyError` there. It does not read
`source_refs`, the References a row was read from `Cancer_JP_S` under, nor `issue_date`, the
calendar date `Cancer_JP_S`'s table carries for its reader. `policy_id`, which no formula
reads, `Data` holds to text, the label `policy_id()` returns, and the report names each
point by it. The model reads every column of `locked_pipeline_sec.csv`.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the columns a formula or a check reads,
`point_id` among them; a `point_id` twice; a count that is not a number, zero or more; a
`duration_mth` that is not a whole number of months below `2**53` in size, or that issues a
policy more than `future_horizon_mth` months after the valuation date, a horizon itself
refused unless it is a whole number of months, 0 or more; a flag, `adv_rider`, `disch_rider`
or `repeat_conditioned`, that is not True or False, or 0 or 1, since `Cancer_JP_S` reads
each with `bool`, and `bool` of a blank or of the text "False" is True; a `policy_id` that
is not text, which `Cancer_JP_S` reads with `str`, so that a blank would be the label `nan`;
a chassis, a sex, a premium period, a premium mode or a waiver trigger it does not know; an
issue age, a cycle, a waiting period or a treatment cap that is not a whole number below
`2**53` in size, which `Cancer_JP_S` reads with `int`, so that a cycle of 2.5 would be 2;
an amount that is not a number, zero or more, a premium that is not a number above 0, and
an in-situ grading outside 0 to 1; an opening share outside 0 to 1, a treatment or 先進医療
ledger below 0, which `proj_len()` holds to its cap, a flag that is not 0 or 1 and a
repricing factor that is not above 0; a lapsed share and a cohort's share summing past 1,
being shares of one cohort that no life is in twice; a point not yet in force with any
state but its issue values; a 先進医療 ledger or flag other than 0 without the rider, and a
repricing factor other than 1 off the 定期 chassis; and a share out of its cycle before
policy month `C + W`. `Data.locked_pipeline()` refuses a key that is not whole, a
`point_id` that is no point of the table, a point and lag twice, a lag outside 1 to the
point's `C − 1` and `duration_mth − W`, a share outside 0 to 1, and a point whose three
states do not sum to 1 within `state_sum_tol`, `1e-10`. `Data` also checks each assumption
table before a value of it is read: each key whole, below `2**53` in size and unique, the
mortality table's ages running one row an age from its first to each sex's last, the lapse
table's policy years from 1 and the 罹患率 bands five years apart, each without a gap, every
rate a number in its range, the sex factor among them, which `Cancer_JP_S`'s clamp would
read blank as 0.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point, in this order:

- first, on every point, a Reference outside the domain it has on every point, so that
  every point refuses it alike: each Reference any point reads, every point or some, when
  it is not a finite number, `cancer_death_share` whatever `net_of_cancer`; each bound of
  the contract, `issue_age_min`, `issue_age_max`, `omega_age_max` and `cycle_months_max`,
  when it is not whole, since at NaN or an infinity it would bound nothing; a terminal age
  that is not a whole number of years, 0 or more; and each Reference every point reads
  outside its domain: `mort_be_factor`, the incidence, stay, surgery and outpatient
  frequencies and `sel_lapse_lambda`, zero or more; `mort_age_offset`, `sel_lapse_ref` and
  `treat_prob`, from 0 to 1; each switch, `net_of_cancer`, `hosp_age_gradient` and
  `void_adjust`, True or False, or 0 or 1; `rel_rate` from 0 to 12, so that a month's
  relapse is a probability; `adv_topup_cap` and `adv_cap`, zero or more, since every
  point's claim and ledger residual read them; `comm_renewal_start` a whole number of
  months, zero or more; and `roll_fwd_tol` finite;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 20 to 75, as `Cancer_JP_S` refuses, naming no point; a terminal age of
  the point's sex above `omega_age_max`, 118, above the mortality table's last age for the
  sex, or below the issue age; a cycle outside 1 to `cycle_months_max`, 24, the pipeline's
  width, where `Cancer_JP_S`'s look-back recurses without end at 0; and a 65歳払済 point
  issued at 65 or later, which pays no premium. So no frame runs past the end of age
  `omega_age_max`: from an issue age of `issue_age_min` or more, at most 1,188 months, the
  contract's longest cover, which the compiled model's `t` cache is sized from;
- a point whose cover ended at or before the valuation date;
- a cycle pipeline that does not hold exactly the lags the point reads;
- a Reference outside its range on the points that read it: `cancer_death_share`, from 0
  to 1, where `net_of_cancer` is on; on a 先進医療 point, `adv_freq` from 0 to 12, so that
  a month's frequency is at most 1 and the reimbursements never pass the room left, and
  `adv_sev` and `adv_topup_rate` zero or more; on a 退院一時金 point, `disch_mult` zero or
  more and `disch_qual_share` from 0 to 1; `lapse_canc_factor`, zero or more, on a point
  whose waiver does not fire on diagnosis; and on a 定期 point, `renew_reprice_rate` above
  −1, and `renewal_months` a whole number of months, 1 or more. A cap that bounds a `min`
  second would lose a NaN there without a word, `min(x, nan)` being `x`, and an infinity
  would bound nothing;
- a ledger opened past the cap it draws on by more than half what its check allows in the
  valuation month, where the draw is 0: `treat_months_init` above the point's `treat_cap`
  by more than `roll_fwd_tol / 2`, and on a 先進医療 point `adv_paid_init` above
  `adv_cap_eff()` by more than `roll_fwd_tol` times `adv_cap`, halved. The other half is
  the rounding's: a ledger past its cap draws nothing and moves only by its dilution, whose
  two roundings carry it up by at most 2⁻⁵² of itself a month, so over a frame of at most
  1,308 months by 3.5e-12 months on a 12-month cap and 1.7e-11 on a 60-month one, under
  half the shipped tolerance on any cap of 172 months or less, and by 2.9e-13 of the
  先進医療 cap. So a ledger the frame accepts closes its check in every month; every state
  `Cancer_JP_S` reaches is accepted, a ledger a few ulps past its cap among them; and a
  ledger flagged capped, which draws on itself, is not refused, a cap lowered below it
  leaving the rider closed;
- a diagnosed lapse loading under which a month's lapse could pass 1: `lapse_canc_factor`
  times the lapse table's largest monthly rate, `Data.lapse_rate_mth_max()`, must be 1 or
  less on a point that reads it;
- a loading under which a month's incidence could pass 1, each path bounded in its cell's
  own order, so that the bound is the largest value the cell can take, float for float:
  the incidence table's largest rate on either sex limb, `Data.inc_rate_max()`, times the
  loading at a lapse ratio of 1, `1 + sel_lapse_lambda (1 − sel_lapse_ref)`, and a twelfth
  of that, as `inc_rate_mth` takes it, must be 1 or less, where the never-diagnosed lives
  would go below 0; and `insitu_share` times the loaded rate, and a twelfth of that, as
  `insitu_rate_mth` takes it, must be 1 or less, where the in-situ tier would go below 0.

Expense and commission levels and expense inflation are not refused: a non-finite one
reaches `net_cf` and fails `check_net_cf`.

## The model points

No row of `model_point_table_sec.csv`, and no row of `locked_pipeline_sec.csv`, is typed by
hand. Every one is generated from `Cancer_JP_S` and its table by `tests/jp_sec_support.py`,
from the `Cancer_JP_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and
compare, so an edit to a `Cancer_JP_S` row reaches them or fails the suite. In the source
repository, `python tools/gen_sec_points.py Cancer_JP_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 8 | twin | S points 1 to 8 | issued at `t = 0`: `Cancer_JP_S`'s worked example, the anchor cell, and its variants: both sexes, both chassis, the three in-situ gradings, the 12-month treatment cap, the 65歳払済 period, the oldest issue age, the no-waiver design and both riders |
| 9 | derived | S point 1 at S month 12 | the anchor cell at its first anniversary: its pipeline nine lags deep, no cycle yet run out, renewal commission from `t = 0` |
| 10 | derived | S point 1 at S month 27 | at `C + W`: the pipeline full and the first cycles run out at the valuation instant |
| 11 | derived | S point 1 at S month 51 | at `W + 2C`: the first repeats' cycles running out at the valuation instant |
| 12 | derived | S point 6 at S month 2 | the oldest point, issued at 75, inside its waiting period: cover attaching at `t = 1` |
| 13 | derived | S point 3 at S month 120 | the 定期 point at its first renewal, at `t = 0`, its repeats conditioned on treatment |
| 14 | derived | S point 4 at S month 276 | its 12-month treatment cap binding at `t = 0`: 11.9471 months paid, 0.0529 left |
| 15 | derived | S point 4 at S month 481 | past 100, where the female limb is 0 and nobody is newly diagnosed: its treatment ledger at the cap |
| 16 | derived | S point 5 at S month 540 | the 65歳払済 point issued at 20 at its premium end: no premium from `t = 0` |
| 17 | derived | S point 8 at S month 120 | the 退院 rider's 65歳払済 point at its premium end |
| 18 | derived | S point 7 at S month 60 | the no-waiver point: its diagnosed lives paying premium and lapsing |
| 19 | derived | S point 1 at S month 720 | the anchor cell at 100, the 100+ band, where the sex factor's clamp binds |
| 20 | derived | S point 1 at S month 912 | the anchor cell in the first month of its terminal age: every policy dies in month 0 |
| 21 | future | S point 7, 13 months on | to be issued at `t = 13` |
| 22 | derived, under `adv_freq` 12 | S point 1 at S month 240 | its 先進医療 ledger ¥19,806,837.88, its room of ¥193,162.12 binding at `t = 0` and reopening as first diagnoses dilute it |
| 23 | derived, under `adv_freq` 12 | S point 7 at S month 660 | its 先進医療 ledger ¥19,981,903.12, nobody newly diagnosed past 100, its room binding in every month in force |
| 24 | derived, under `adv_freq` 12 | S point 7 at S month 700 | its 先進医療 ledger at the cap since S month 661, and flagged |
| 25 | derived, under `renew_reprice_rate` 0.05 | S point 3 at S month 245 | its two renewals' repricing, 1.1025, carried, the third falling at `t = 115` |

A derived row's `policy_count` is the count `Cancer_JP_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection
from there: point 10 opens with 0.831357 policies, 0.997110 of them never diagnosed,
0.002770 locked in a cycle and 0.000120 out of one, an in-situ allowance of 0.999640,
1.1457 treatment months and ¥6,874.50 of 先進医療 reimbursements per diagnosed life, and a
lapsed share of 0.166323 of its cohort, 0.828955 of which is in force and never
diagnosed. Its `policy_id` is the S row's with the month appended, `CA-000001-M27`, and a
future row's carries the months to issue, `CA-000007-F13`. Row `t` of a generated point is
month `t + source_mth` of its S point.

At the shipped References the 先進医療 ledger peaks at ¥299,764 of its ¥20,000,000 cap and
the 定期 renewals do not reprice, so on rows 9 to 21 a 先進医療 ledger or a repricing lost at
the valuation date would move no cash flow; the treatment cap, a column of the point,
binds on rows 14 and 15. Rows 22 to 25 are read from `Cancer_JP_S` under References of
their own, which `source_refs` records, each at a month where its path decides the cash
flow, so that the model's fingerprint, which projects the committed rows at the shipped
References, holds each: the 先進医療 room binding and reopening, the room binding in every
month, the rider exhausted and flagged, and the repricing carried (UKLIB-SEC-PLAN.md
§6.2, *Record — M3*). Projected at the shipped References, each is a policy whose history
ran under another assumption.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other: the count issued, before the
validity adjustment, which acquisition and the initial commission are charged on.
`pols_if_at(t, timing)` keeps `Cancer_JP_S`'s three timings and adds
`basiclife/BasicTerm_SE`'s `BEF_NB`, each an int code named as `Cancer_JP_S`'s text (*The
compiled model*):

- `BEF_NB`, 0, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if(t)` less the policies issued in month `t` that enter it, so 0 in a point's
  issue month and `pols_if(t)` in every other;
- `BEF_DECR`, 1, that count plus the policies issued in month `t`, less the validity
  adjustment where `void_adjust` is on, before month `t`'s decrements, which `pols_if(t)`
  returns;
- `BEF_LAPSE`, 2, after the month's deaths, before its lapses, summed over the two
  states, each decremented on its own mortality basis;
- `AFT_DECR`, 3, the end of the month, after the deaths and the lapses: `BEF_NB` at
  `t + 1`, so that next month's new business is no part of this month's survivors. In the
  last month of cover these are `Cancer_JP_S`'s survivors, 0 at the shipped rates, the
  terminal age's rate of 1 having taken every life in its first month.

Any other timing raises, and so does a kind of claim other than `DIAG`, `INSITU`, `HOSP`,
`SURGERY`, `TREAT`, `OUTPATIENT`, `ADVANCED`, `DISCHARGE` and `LAPSE`, 0 to 8, and their
total, `ALL`, 9. A first diagnosis is not a decrement: it moves a life from the
never-diagnosed state to the diagnosed one before the month's decrements, leaving
`pols_if` the same at every timing.

Each state is carried **per policy counted**, as a share of the point's `policy_count`
that holds no count: `pols_healthy_frac`, `pols_locked_frac` and `pols_open_frac`, with
the month's transitions beside them, `diag_first_frac`, `diag_rep_frac`, `trig_frac`,
`insitu_ev_frac` and `unlock_frac`, run `Cancer_JP_S`'s recursions in its own products and
order, and each count is `policy_count()` times its share. So a count scaled moves no
per-policy value: the treatment and 先進医療 ledgers, diluted by first diagnoses, and the
in-situ tier's consumption, which `Cancer_JP_S` writes as ratios of its counts, read the
shares, and a point that counts no policy carries its ledgers as one that counts one. The
share of the issued cohort in force and never diagnosed, `cohort_frac(t)`, is a chain of
its own beside them, `Cancer_JP_S`'s never-diagnosed recursion on its one policy issued,
opening from `cohort_frac_init`. The lapsed share `lapse_cum(t)` adds each month that
share's own lapses, `(c(t) − c(t) i(t) cover(t)) (1 − q(t)) w(t)` on `cohort_frac`, where
`Cancer_JP_S` divides the month's never-diagnosed lapses by its count at issue, as
`Term_UK_SEC` carries its lapse ratio. Neither holds a count, so a count scaled moves
neither, nor the incidence their loading loads. The in-situ allowance, the treatment
months and the 先進医療 ledger each open at `t_entry()` from their columns, at their issue
values on a point issued at or after the valuation date, and run one cell a month. On a
model just read, a cold `net_cf` in the last month runs 12 cells deeper than one a month
on the composite and 13 on the no-waiver design, 1,200 deep, the count's chain 10, the
locked share, the treatment months and the 先進医療 ledger 9, the never-diagnosed share and
the in-situ allowance and its use 7, and the open share, the cohort's share and the
lapsed share 5, at the longest cover of each design, issued at 20, now and 120 months on,
with both riders and every switch on (*The compiled model*).

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB) = pols_death(t) + pols_lapse(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds the policies month `t + 1` issues to
the count on the left. The diagnosed state closes as `Cancer_JP_S`'s does,

```
pols_cancer(t + 1) = (pols_cancer(t) + diag_first(t)) × sc(t)
```

against the separate locked and open recursions, the pipeline's cohorts among them, and the
locked state as the triggers of the last `C` months carried on the diagnosed survival, the
pipeline's cohorts standing in for the months before the valuation date.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Cancer_JP_S`'s own frame from
issue on the policy clock, and outside it, before issue and from the end of cover on, every
flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have: the mortality, incidence, relapse
and lapse rates, the stay, the treatment and 先進医療 draws, every claim, the premium and
the expenses are zero outside cover, before any table or rate is read. The waiting period
is `cover(t)`, 1 from policy month `W` inside cover: a point in force past it has it
behind it, and one inside it runs out the rest of it on the policy clock, as point 12
does, its cover attaching at `t = 1`.

## Departures from Cancer_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read at an age or a policy year derived from `t` derives it from the policy clock, each
recursion opens at `t_entry()` from the opening state, and each count is the point's count
times a share. Twenty-seven cells of `Projection` are new with running in force, and
fourteen of `Data`; six more of `Projection` with compiling, `point_id`, `sex_code`,
`is_teiki`, `is_short_pay`, `is_diag_waiver` and `inc_band_index`, and the vectors, arrays
and extents of `Data` (*The compiled model*). None of `Cancer_JP_S`'s is gone. The twin
identity compares every cell the two share on the twins of `Cancer_JP_S`'s points, and a
cell of `Cancer_JP_S`'s that this model lacked would fail it.

| Cells | `Cancer_JP_S` | `Cancer_JP_SEC` | Why |
|---|---|---|---|
| `age`, `policy_year`; `duration_mth_init`, `duration_mth`, new | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `t_entry`, `is_active`, new | `12 (ω − x + 1)`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, on a bound or computation Reference not whole, past cover, on a pipeline that does not hold the lags the point reads, on a Reference outside its domain, on a loading that would carry a month's incidence or diagnosed lapse past 1 and on a ledger past its cap by more than its check allows | The frame starts at the valuation date, and no frame outruns the contract's longest cover |
| `issue_age`, `omega_age` | `issue_age` raises outside 20 to 75, naming no point; `omega_age` the Reference as it stands | `issue_age` the column, its bounds refused in `proj_len()` by name; `omega_age` an int, its Reference refused in `proj_len()` when not whole | A refusal names its point, and sits where no chain recurses |
| `pols_if_init`; `policy_count`, `pols_new_biz`, new | the column times `1 − void_prob()`, at `t = 0` | `policy_count()` on a point in force, 0 on any other; new business enters in its issue month, less the validity adjustment | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `pols_healthy`, `pols_locked`, `pols_open`, `diag_first`, `diag_rep`, `trig`, `unlock`, `insitu_ev`; each one's share, `_frac`, new; `pols_healthy_init`, `pols_open_init`, `pols_locked_init`, new | recursions on the counts, from `pols_if_init()` never diagnosed at `t = 0` | `policy_count()` times a share that runs `Cancer_JP_S`'s recursion, opening at `t_entry()` from the opening shares and the pipeline | The count enters once, and the per-policy values hold no count |
| `unlock` | the trigger cohort of month `t − C`, none before `t = C` | where `t − C` is before the valuation date, the pipeline's cohort at lag `C − t`, carried on from month 0; 0 at `t = 0` on a point in force, the cohort whose cycle runs out at the valuation instant being in `pols_open_init` already | The cycle's locked cohorts are history no scalar holds |
| `pols_if_at` | three timings; `"AFT_DECR"` is `pols_if(t + 1)` | `BEF_NB` added; `AFT_DECR` is `BEF_NB` at `t + 1` | The next month's new business is no part of month `t`'s survivors |
| `pols_if_at`, `claims` | the timings and kinds as text, `claims(t, kind=None)` totalling with `sum` | int codes, `BEF_NB` 0 to `AFT_DECR` 3, and `DIAG` 0 to `LAPSE` 8 and their total `ALL` 9, a loop over the kinds compensated as `sum` compensates from Python 3.12 | A string and a default do not compile, nor a call of `sum` (*The compiled model*); the twin identity compares `Cancer_JP_S`'s `claims(t)` with `claims(t, ALL)` |
| `check_net_cf_resid` | `result_cf()`'s row, its claim columns summed with `sum` | the month's own cells, the nine kinds added left to right from 0, as `sum` adds the row's numpy floats; a month before the valuation date refused by name | A report is no value a compiled cell reads (USLIB-SEC-PLAN.md R17); the residual no longer reads `proj_len()`, so on a point holding no locked cohort it refuses nothing the frame refuses, returning 0.0 or NaN at a Reference or a table `proj_len()` refuses; on a point in force holding one, its counts open on `pols_locked_init`, which asks `proj_len()`, and it is refused as before; and its check, reading `proj_len()` first, refuses on every point, as before |
| `sex`, `chassis`, `prem_period_type`, `waiver_trigger`; `sex_code`, `is_teiki`, `is_short_pay`, `is_diag_waiver`, new | the text, compared where a formula meets it | labels, which no formula reads, beside `Data`'s decode of each: the sex's row of the tables, M 0 and F 1, and a flag for the 定期 chassis, the 65歳払済 period and the waiver on diagnosis, `disability` reading as `none` | A C cell holds no text (USLIB-SEC-PLAN.md R17) |
| `policy_id` | `str` of the column: a number's digits, `nan` for a blank | `str` of the column, which `Data` refuses where it is not text, naming the point; compiled, a Python object, which `spec_sec.py` declares | C5's label check holds a label to its point's column as the table holds it, which `str` of a number or a blank is not (USLIB-SEC-PLAN.md R17), and C3 lets a label compile to `str` only where its own formula refuses a column that is not text (USLIB-SEC-PLAN.md §6.2) |
| `prem_mode` | the column as read | the column where it is a mode, refused otherwise, `Data` refusing any other first | A label returns text or raises, and compiles to `str` |
| `mort_rate`, `mu_ex`, `surv_5y`, `mort_rate_canc_mth`, `lapse_rate`, `inc_rate_both`, `inc_rate`, `hosp_stay_days`, `pols_locked_init`; `inc_band_index`, new | the tables read through pandas each call: the mortality table by `mort_rate_at_age(a)`, the sex limb by `sex_factor(a)` at the band's midpoint, the stay table filtered and sorted, `math.log` and `math.exp` on the survival ratio | `Data`'s arrays read by element: the mortality table by sex and age, read inline as `mort_rate_at_age` reads it; the incidence and its sex limb by the band's position, the limb `Data`'s at each band's midpoint; the survival ratio, its hazard and the month's excess survival by sex, computed in `Data` once; the stay table's rows by basis, scanned to their count; the pipeline by position and lag | A cell is C when it reads numbers alone, and a cell of a float key has a dictionary for a cache (USLIB-SEC-PLAN.md R13, R14); `mort_rate_at_age` and `sex_factor` stay, engine cells no compiled cell calls |
| the switches `net_of_cancer`, `hosp_age_gradient` and `void_adjust` | False | 0.0, floats | A C `bint` would read NaN, 2 or 0.5 as on, where `proj_len()` refuses every value but 0 and 1 |
| `void_prob` | the incidence of month 0, on every point | the incidence of the issue month, on new business; 0 on a point in force | The validity adjustment is made at issue, and a count in force has had it |
| `lapse_cum`; `cohort_frac`, `lapse_cum_init`, `cohort_frac_init`, new | `lapse_cum(t − 1) + lapsed(t − 1) / pols_if_init()`, from 0 at `t = 0` | `lapse_cum(t − 1)` plus the lapses of `cohort_frac`, a count-free chain from `cohort_frac_init`; from `lapse_cum_init` at `t_entry()` | The loading reads the lapses of the cohort *issued*, which a point counted from its valuation date would otherwise read as whole; the chains hold no count |
| `insitu_avail`, `insitu_used`, `treat_months`, `adv_paid`; `insitu_avail_init`, `treat_months_init`, `adv_paid_init`, new | from 1 and 0 at `t = 0`, the ledgers diluted by the counts | from the column at `t_entry()`, the ledgers diluted by the shares; so on a row derived where `Cancer_JP_S` has no lives left, opening on a never-diagnosed share of 1, the in-situ use moves on where `Cancer_JP_S`'s, no lives over no lives, reads 0, and no money moves | The ledgers carried in (K14) |
| `adv_pay`, `check_adv_cap_resid`; `adv_capped_init`, `adv_cap_eff`, new | the room against today's `adv_cap` | the room against `adv_cap_eff()`, the ledger itself once the rider was exhausted before the valuation date, whatever today's cap; 0 outside cover | An exhausted rider stays closed under a cap raised at the valuation date |
| `premium_factor`; `premium_factor_init`, new | `(1 + r)^(t // 120)`, 1 at `r = 0` | `premium_factor_init()` times `(1 + r)` for each renewal from the valuation instant on, on the policy clock; 1 outside cover | The repricing so far is history, and a renewal at the valuation instant is month 0's |
| `sel_lapse_factor`, `paid_months`, `adv_pay`, `sex_factor`, the cap checks' residuals | `max(0.0, …)`, `min(2.0, max(0.0, …))` | `max(…, 0.0)`, `min(max(…, 0.0), 2.0)`, value first | A NaN stays NaN, and fails the check it reaches; the two agree in value, a zero's sign apart |
| `paid_months`, `adv_pay` | `min(p, room)` | the room itself where it is NaN, else `min(p, room)` | `min(p, nan)` is `p`, which would pay a NaN ledger in full; a NaN draw fails the ledger's check |
| `cover`, `premiums`, `expenses`, `commissions`, `claims`, `claim_expenses`, `maint_expenses`, `mort_rate`, `mort_rate_canc_mth`, `lapse_rate`, `lapse_rate_canc_mth`, `inc_rate`, `inc_rate_both`, `relapse_rate_mth`, `hosp_rate_mth`, `hosp_stay_days`, `surv_canc`; `pols_death`, `pols_lapse`, `pols_if_at`'s `BEF_LAPSE` and `AFT_DECR`, `diag_first_frac`, `diag_rep_frac`, `insitu_ev_frac` and `check_net_cf_resid` | unguarded: no `Cancer_JP_S` frame has a month outside cover | zero outside cover, and `surv_canc` 1, before any table or rate is read; `cover` from policy month `W` | Before issue `Cancer_JP_S`'s lapse lookup reads policy year 0, and its age reads fall below its tables |
| `expenses`, `commissions` | acquisition and the initial commission once a point at `t = 0`, whatever its count; renewal from `t ≥ 12` | on `pols_new_biz(t)`, per policy issued; renewal from `duration_mth(t) ≥ 12` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `inflation_factor`, `premium_factor` | Python's power | the same power, raising `OverflowError` where it is infinite from a finite base, as modelx's power does first | The compiled model's power returns infinity there (USLIB-SEC-PLAN.md, *Record — M22*) |
| `mort_rate_at_age`, `inc_band_at_age`, `sex_factor`, `surv_5y`, `lapse_rate`, `hosp_stay_days` | the tables read as they stand | each table checked by `Data` before a value of it is read; a read below the mortality or stay table refused naming the point and the age | A blank rate is NaN, an infinite one certain death under the cap, a blank sex factor 0 under the clamp, and a key gapped or repeated a `KeyError` only where a projection reaches it |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_cycle_ledger_resid` | the triggers of the last `C` months | the same from `t_entry()`, and the pipeline's cohorts for the months before the valuation date | The locked lives at the valuation date are the pipeline's |
| `check_pols_roll_fwd`, `check_cancer_roll_fwd`, `check_cycle_ledger`, `check_net_cf` | `roll_fwd_tol` times `max(pols_if_init(), 1)`, and the premium for `check_net_cf` | the same times `max(policy_count(), 1)` | The residuals are rounding on that many policies, `pols_if_init()` being 0 on new business |
| `check_insitu_ledger` | the months with `pols_healthy(t) > 0` | the months with `pols_healthy_frac(t) > 0` | A point that counts no policy is checked as one that counts one |
| `Data.inc_rate_max`, `Data.lapse_rate_mth_max`, new | — | the largest incidence and monthly lapse the tables give | The loadings' bounds in `proj_len()` |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Every `max` that `Cancer_JP_S` writes bound first, `max(0.0, …)`, is written value first,
in the projection's cells and in its checks' residuals alike, so that a NaN reaches what
reads it: a check's residual then fails the check. The two forms agree in value; they can
differ in the sign of a zero. The mortality cap keeps `Cancer_JP_S`'s form, `min(q, 1.0)`,
its bound second since M0. Each other `min` takes a bound that is not a literal second —
the treatment room, the 先進医療 room and the top-up cap — and `proj_len()` holds every
input of each to a finite number. And a room that is NaN is the draw, which `min` would
lose, so that a ledger that were NaN would draw NaN and fail its check.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (JPLIB-SEC-PLAN.md J2, M12).
Compiling changed how each cell reads its inputs and spells its codes, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-12 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points, on the Reference edges its tests set and on
the full splice grid, 19,018,483 of them, every code of each cell among them, was this
one's, bit for bit, when the change was made, the six cells added aside, but for the
cash flow's residual at a month before the valuation date, which raised `KeyError` then
and names the point and the month now. Cell by cell, at every argument a full modelx sweep
evaluates and at every code, the compiled model computes what modelx computes, bit for
bit, on the committed points, on the points of the splice grid, which take the branches
they do not, at the contract's extremes, where each ledger binds, on the rows the history
tests build under the References they set, on keys written as floats and on assumption
tables longer than the contract. The compile tests hold it so on x86-64, and to 1e-12
relative elsewhere, where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py cancer                      # in place, beside the model
python build_sec_cy.py cancer --out /tmp/cancer    # elsewhere, with the CSVs
```

The tool exports the model to `Cancer_JP_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `Cancer_JP_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/cancer")               # the directory holding the build
from Cancer_JP_SEC_nomx_cy import mx_model as model
model.Projection[9].result_cf()                     # point 10, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about two minutes with gcc, 133 s here, and needs modelx-cython,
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
`Term_JP_SEC`, `IncomeTerm_JP_SEC`, `Medical_JP_SEC`, `WholeLife_JP_SEC` and
`Endowment_JP_SEC` before this model:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[9]` is point 10, and `point_id()` returns the
  label, which every refusal names, and which no other cell reads. The position is what
  indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `issue_age()` is `int(data.issue_age()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The columns of opening state are vectors
  too, and the cycle pipeline a table by point and lag, `locked_pipeline_array`, each
  point's cohorts in the order of their lags beside its count, `locked_pipeline_count`, so
  that `pols_locked_init(lag)` is the element at the point's row and the lag, once
  `proj_len()` has held the point's lags to 1 to its count.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the sex into the row of the mortality
  table, the survival ratios and the incidence's sex limbs it selects, `sex_code`, M 0 and
  F 1; the chassis, the premium period and the waiver trigger into a flag each,
  `is_teiki`, `is_short_pay` and `is_diag_waiver`, `disability` reading as `none`, as
  `Cancer_JP_S` reads it; and each flag column into an int. `policy_id` and the premium
  mode stay labels, which no formula reads. Each decodes as `Cancer_JP_S` reads the column,
  which a test holds on every value a column can hold, and what it cannot hold it refuses
  (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from its first age, `mort_age_first`, so that the index is the age
  less the first, to the last age, 99 wide as shipped, beside each sex's last,
  `mort_age_last`: sized by the table's own ages, which `Data` holds to one row an age, it
  pads nothing below the first, so that a table moved whole to far ages is no wider
  (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*); `mort_rate` reads it inline at
  the attained age and the next, each less the first, as `Cancer_JP_S`'s
  `mort_rate_at_age` interpolates them. The lapse table is a vector by policy year,
  `lapse_table_array`, padded at year 0, beside its last year. The incidence table is held
  by its bands' positions, five years apart from the first, `inc_rate_per_100k` and the
  sex limb `inc_limb` by sex, each limb `Cancer_JP_S`'s `sex_factor` at the band's
  midpoint, clamped, and `inc_band_index(t)` is the position of the band `inc_band_at_age`
  gives, −1 outside cover. The survival ratio is a vector by sex, `survival_rates`, beside
  the excess hazard and the month's excess survival it gives, `mu_ex` and
  `excess_surv_mth`, `−ln(S5) / 5` and `exp(−μ / 12)`, computed in `Data` once per sex as
  `Cancer_JP_S` computes them in its cells. The stay table is held by basis, `all_ages` 0
  and `age_band` 1, its rows' ages and days in the order of the ages, `hosp_stay_age_from`
  and `hosp_stay_mean_days`, beside each basis's count, `hosp_stay_count`, and
  `hosp_stay_days` scans the basis to its count for the last row at or below the attained
  age, as `Cancer_JP_S` sorts and filters it. The padding holds NaN where an array holds
  floats and 0 where it holds ints, and nothing reads it: each cell that reads a table
  checks its key against the table's extent first, `mort_rate` and `hosp_stay_days`
  refusing an age below the table by name, the lapse table's year held at its last and the
  band at the first and the last, as `Cancer_JP_S` holds them.
- **Codes.** A timing or a kind, which `Cancer_JP_S` spells as text, is an int Reference
  named as the text: `BEF_NB = 0`, `BEF_DECR = 1`, `BEF_LAPSE = 2` and `AFT_DECR = 3`, in
  the order of their instants within the month, and `DIAG = 0`, `INSITU = 1`, `HOSP = 2`,
  `SURGERY = 3`, `TREAT = 4`, `OUTPATIENT = 5`, `ADVANCED = 6`, `DISCHARGE = 7` and
  `LAPSE = 8`, in `result_cf()`'s order. A call reads as before, less the quotes:
  `pols_if_at(t, BEF_DECR)`. A string argument would give the cell a dictionary for a
  cache, where a code indexes a C array, so codes are numbered from 0 without a gap.
- **The claims' total, a code of its own.** `Cancer_JP_S` totals the nine kinds as
  `claims(t)`, its `kind` defaulted to `None`, with Python's `sum`. A default compiles as a
  keyword parameter the typing guard refuses, and `None` is no C integer, so the total is
  `claims(t, ALL)`, `ALL = 9`, and `net_cf` reads it.
- **The sum, written out.** `Cancer_JP_S` sums its nine kinds with Python's `sum`, which a
  compiled cell would run as Python objects. The total is now a loop over the same kinds in
  the same order, compensated as `sum` compensates floats from Python 3.12, Neumaier's
  improvement of Kahan's summation, so that it returns `Cancer_JP_S`'s number to the last
  bit, which a test holds by `float.hex` on every committed point, in every month of its
  frame and the month after it; left to right, the total would part from `sum`'s in
  6,251 of those 16,148 months. Up to eight kinds are non-zero in one month, and the
  kinds' order shows on a row of its own, where a test holds it too. The cash flow's
  residual adds the nine kinds left to right, from 0, as `Cancer_JP_S` sums `result_cf()`'s
  row, whose numpy floats `sum` does not compensate. On Python 3.11, whose `sum` adds left
  to right, `Cancer_JP_S`'s total parts from this one in its last bits, in 2,631 of the
  6,744 months of the eight twins, and with it the residual that rebuilds the cash flow
  statement out of it, a rounding about zero, by at most 1.8e-12. The twin identity
  compares the residual there at an absolute floor of 1e-9; no other cell moves at 1e-9,
  and the bit tests skip there, naming Python 3.11.
- **No Python call kept.** No formula outside the reporting and engine cells calls a
  Python builtin outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and
  `range`, which Cython turns into C on C numbers, and the checks' `all` over a `range`,
  which it turns into a loop: `math.log` and `math.exp` are `Data`'s, once per sex. Every
  `int` is of a C integer, an element of an int64 vector or an int Reference. Each
  refusal of a cell a chain recurses through, and of the cells of a code, is one constant
  message, formatted in no cell (UKLIB-SEC-PLAN.md K12).
- **A power past the largest float.** Python's float power raises `OverflowError` past the
  largest float, where C's `pow` gives an infinity. Expense inflation and the 定期
  repricing call Python's own power where theirs is infinite from a finite base, so that
  the compiled model raises the platform's message as modelx does (uslib's *Record — M22*
  form), rather than carry an infinity on; each takes an input far outside the product,
  which a test reaches. Every other power is a decrement's monthly rate, whose base lies
  from 0 to 1.
- **No zero divisor.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. No
  divisor an input the model accepts can be 0: the ledgers' dilution divides by the
  diagnosed lives entering the month, and the in-situ tier's use by the never-diagnosed
  lives, each checked above 0 first; the sex limb by the sex factor table's span of ages,
  which `Data` holds to two ages or more, none twice; the 定期 renewals by
  `renewal_months`, which `proj_len()` holds to 1 or more on a 定期 point, the one it is
  read on; and every other division is by a constant.
- **Reporting cells stay Python.** `model_point()`, the label accessors `policy_id()`,
  `chassis()`, `sex()`, `prem_period_type()`, `prem_mode()` and `waiver_trigger()`, and
  the two reports return a table row, text and DataFrames, for a reader, for `run_sec.py`
  and for the comparison with `Cancer_JP_S`. No other cell calls them, so they cost the
  projection nothing. Each label returns text on every table `Data` accepts. `policy_id()`
  returns `str` of its column, as `Cancer_JP_S`'s does, on a column `Data` holds to text,
  and refuses nothing, so it compiles to a Python object, which `spec_sec.py` declares (*The
  sample and the spec*, below). Each other label validates its column, as `Cancer_JP_S`'s
  `chassis`, `sex`, `prem_period_type` and `waiver_trigger` do, on a column `Data` holds to
  its codes, and compiles to `str`. The seven checks compile to C, each a `bint`. Two engine cells of a
  float age, `mort_rate_at_age(a)` and `sex_factor(a)`, `Cancer_JP_S`'s own, which its
  tests call, compile with a dictionary for a cache: no compiled cell calls either, the
  mortality table being read inline and the sex factor held by `Data` at each band's
  midpoint.

The `Data` docstring lists its 52 vectors, arrays, extents and counts, each with the column
or file it comes from. The eight readers, the input directory and the stay table's checked
rows stay Python, returning DataFrames, a path and the rows, and no `Projection` cell but
`model_point()`, the two engine cells and `proj_len()`'s refusals reads the readers. Every
other cell of `Projection`, 120 of its 131, returns a C `bint`, `long long` or `double`,
and caches a single value, or a C array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,310 by `t`, of `double`, `long long` or `bint` | the 68 cells of `t` alone: every count and share, every rate, factor, premium and cash flow, the ledgers, the policy clock, its years and attained ages, the band's position, the checks' seven monthly residuals, and the flag `is_active` |
| a C array of 1,310 by 10 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 119 by age | `inc_band_at_age(x)` |
| a C array of 25 by lag | `pols_locked_init(lag)` |
| one `bint`, `long long` or `double` | the 48 other cells without a parameter: the point's numbers, flags and opening state, the ends of its frame, the survival ratio and its hazard, the validity adjustment, the 先進医療 frequency and the cap the ledger draws on, and the seven checks |
| a dictionary by age | `mort_rate_at_age(a)` and `sex_factor(a)`, the engine cells |
| a Python object, or `str` | the nine reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary but the engine
cells'.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell
the run never calls compiles as a Python object. So `sample_sec.py` runs the two reports and
the seven checks on every committed point, and then the cells no report reaches:
`model_point()` and the label accessors, which only a reader asks for; `point_id()`, which
only a refusal names; the survival ratio and its hazard, which `Data` turns into the month's
factor the diagnosed mortality reads; the cohorts unlocking, `unlock(t)`, whose share the
recursions read instead; the count at the timings no formula reads, in every month of the
frame and the month after it; and the two engine cells, in every month of cover, at the ages
`Cancer_JP_S` reads them at. It runs the committed points alone: the export reads the CSVs
of the directory the build is made in, which in place is the product directory. The
committed points leave branches untaken: the selective-lapse loading, the age offset, the
cancer-free mortality, the stay bands by age, the validity adjustment and the 定期
repricing, which the splice grid's References switch on; the 先進医療 room binding, which
the points read under References of their own hold; the disability trigger; a power past
the largest float; and the contract's longest cover. That still types every cell, because
every branch of a cell returns the one type its others return, a count a float in every
branch, `0.0`, `−1` or `False` outside cover, and on points that take those branches the
compiled model computes modelx's numbers (above). The sample also raises the recursion
limit, which modelx raises and its export does not (*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and in
the month after it, `t = proj_len()`, which the roll-forwards read and the compile tests'
full sweep evaluates every monthly cell at; plus one because the index starts at 0, and no
more, but where two 2-D caches of one outer size share one inner width. The longest cover
is a female point issued at `issue_age_min`, 20, covered to the terminal age
`omega_age_max`, 118: 1,188 months, 99 years, on either chassis and design.

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,310 | 1,309. The longest cover issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, ends at 1,308 months, `t = 0 … 1,307`; the month after it, 1,308, has two roll-forward residuals that read the month after that, the count carried into 1,309 and the diagnosed count there: `12 × (omega_age_max + 1 − issue_age_min) + future_horizon_mth + 2` |
| `t`, `timing`; `t`, `kind` | 1,310 by 10 | `t` as above, by the nine kinds and their total, 10, and by the four timings, widened to 10: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them through one temporary, which gcc and clang refuse to share between two widths (USLIB-SEC-PLAN.md §7.2; UKLIB-SEC-PLAN.md §6.3, *Record — M8*). So the timings 4 to 9, inside the width, are codes the count refuses, in either engine |
| `x` | 119 | 118: the attained age `inc_band_at_age` is read at, from `issue_age_min` to the terminal age, `omega_age_max`: `omega_age_max + 1` |
| `lag` | 25 | 24: a locked cohort's months since its trigger, 1 to `C − 1` in the pipeline, and `C`, which `unlock_frac(0)` reads, the cohort that unlocked at the valuation instant, 0 there; `C` is at most `cycle_months_max`: `cycle_months_max + 1` |

`proj_len()` refuses an issue age below `issue_age_min`, a terminal age above
`omega_age_max` and a cycle longer than `cycle_months_max`, and `Data` a point issued more
than `future_horizon_mth` months ahead, so no report on a point the model projects runs
past these caches. Those three References and the horizon are the contract the sizes are
derived from; the assumption tables bound none, since each cell reads them through
`Data`'s arrays, sized from each file, which a compile test holds on tables running past
the contract's ages, years and bands. Lower `issue_age_min`, raise `omega_age_max` or
`cycle_months_max`, or lengthen the horizon, and a report runs past the caches in the
compiled model alone: an argument past its size raises `IndexError`, naming nothing, where
modelx projects. Each needs the sizes derived again, as `spec_sec.py` derives them, and a
rebuild; a longer horizon, `t` raised to `12 × (omega_age_max + 1 − issue_age_min)` + the
horizon + 2.

The spec gives one return type, `policy_id()`'s, a Python object. The run calls the label
on text alone, so mx2cy would type it `str`, and the compile tests let a label compile to
`str` only where its own formula refuses a column that is not text, read past `Data`'s
checks, as each other label's does: a label that returns its column as read would raise
`TypeError` compiled on a column it cannot hold (USLIB-SEC-PLAN.md §6.2). `policy_id()`
returns `str` of its column and refuses nothing, `Data` refusing a `policy_id` that is not
text, so it is declared as every reporting cell that refuses nothing compiles.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `found` in `hosp_stay_days()` or `lo` in `mort_rate()`, stays a
Python object, though the cell is typed; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly
rate of mortality and of lapse here, is a complex power, which gcc computes with `cpow`
rather than `pow`, and its last bits can differ from Python's; and gcc fuses a multiply and
an add where the target has the instruction, one rounding where Python rounds twice, which
would part the total's compensation from `sum`'s. The tool's docstring has the detail, and
uslib's [`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the
measurements that put each there. With all four, every compiled value here agrees with
modelx bit for bit. The compile tests hold each directive in the module's first line, and
a static test holds the tool's line to the two and no other: `cdivision=True` would make
`//` on C integers truncate where Python floors, which only a full sweep would meet,
through a future point's `age(t)`, `policy_year(t)` and renewals before issue, and
`boundscheck=False` or `wraparound=False` would change what an `idx` outside the table
reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 1,381,232
bytes, the type's basic size, which holds every cell's cache: the 70 caches of `t` take
1,378,120 bytes of it, values and flags. Deleting it, `del model.Projection[idx]`, frees
nothing by itself: an ItemSpace sits in reference cycles, and only Python's cyclic
collector frees it. That is why `run_sec.py --block` collects after each release, in its
frame pass and in its projections (*Run it*, above), and a test runs the compiled runner on
the committed points and finds no ItemSpace but the base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no
limit raised. What it needs is stack. At the contract's longest cover, 1,188 months from
issue at 20 to the female terminal age, on the composite and on the no-waiver design, both
riders and every switch that ships off on, issued now or 120 months on, a cold `net_cf` in
the last month runs the chains back to `t_entry()`, 1,200 cells deep in modelx on the
no-waiver design, one cell a month and 13 more, which a test holds. Compiled with gcc, each
head on a row and in a child of its own, `Data` read at the chain's foot, the 先進医療
ledger needs the most, between 232 and 240 KiB: it ran on a thread of 240 KiB and not of
232; every other head needs between 224 and 232, alike on either design, issued now or 120
months on. With `Data` read first, `net_cf` and the 先進医療 ledger need between 224 and 232
KiB and every other head between 208 and 216; and every head in one child, `Data` read by
the first, between 224 and 232. That leaves 1 MiB 4.3 times what the deepest chain needs,
where JPLIB-SEC-PLAN.md K15 asks for twice, so no chain is blocked by policy year, where
§6.7 put the chains at about 280 KiB and would have blocked them past 256; at uklib's CI
factors of 1.6 to 3.2 they would need 384 to 768 KiB there, which a dispatched `cython_jp`
run is to show. A test runs every chain head at the longest cover of each design, issued
now and 120 months on, in a thread of 1 MiB, the stack Windows gives a program's main
thread unless the program is linked for more, and again on the main thread, which is where
`run_sec.py --cython` runs. MSVC's frames may be larger than gcc's, and the `cython_jp` CI
job, which runs the test on Windows too, is the check on them. The export recurses in
Python instead: the same calls need a recursion limit of 2,413 there, and the reports and
checks, which run in ascending `t`, need 128, so `sample_sec.py` sets 10,000.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message, on a
table labelled otherwise than by position: each malformed row of the table and of the
pipeline, each pipeline that does not hold the lags its point reads, each assumption table
a reader cannot read, each point the frame refuses, each Reference refused off its domain,
each switch at 2, 0.5 and NaN among them, each ledger opened past its cap, each loading one
float past its edge, a point past its cover, a read below the mortality or the stay table,
and what the vectors cannot hold, in a cell typed `long long` or `double` as in a Python
one.

A message prints each Reference as the compiled model holds it: a rate, a switch or a
tolerance as a float, and a bound as an int. So a rate written as an int, or a bound
written as a float, 20.0, gives one message in both engines, which a test holds for each
Reference a refusal prints. Each bound, `issue_age_min`, `issue_age_max`,
`omega_age_max`, `cycle_months_max` and `Data`'s `future_horizon_mth`, is an int, a C
`long long` compiled, and a float set on one is truncated as it is set: `issue_age_min`
20.5 runs compiled as 20, which admits an issue age of 20 that modelx refuses, and the
horizon 12.5 runs as 12 and −0.5 as 0, which modelx refuses as not a whole number of
months. That changes which points are refused, and never a number of a point both engines
accept, since no formula but the refusals reads a bound. So set each bound as a whole
number. A bound that is not finite cannot be set compiled at all: NaN raises `ValueError`
and an infinity `OverflowError` as it is set, where modelx refuses it by name on every
point (a test holds both). A rate, a switch or a tolerance not finite is refused alike in
both.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; a
  `policy_id` that is not text, as the table is read, its label returning `str` of the
  column; and, as since the in-force step, an issue age, a cycle, a waiting period, a
  treatment cap or a duration that is not whole, or is `2**53` or more in size, which an
  int64 vector cannot hold whole and numpy would cast without a word, a code that names no
  chassis, sex, premium period, premium mode or waiver trigger, and a flag other than True
  or False, or 0 or 1. A key written as a float, an age `35.0`, is read by its value, as
  `Cancer_JP_S`'s lookups match it, and an assumption table's key `2**53` or more in size
  is refused, naming the file, the column and its lines.
- A key below the mortality or the stay table, by the one cell that reads it, where
  `Cancer_JP_S`'s lookup raised `KeyError` or `IndexError`: `point_id 5: mort_table.csv
  has no rate at attained age 20.0`, from `mort_rate`, and from the engine cell
  `mort_rate_at_age`, on a table that starts at 21, and `point_id 5: hosp_stay_table.csv
  has no all_ages row at attained age 20`, from `hosp_stay_days`, on a basis that starts
  there. Above either table a read takes the last row, as `Cancer_JP_S`'s does.
- A power past the largest float, with the platform's `OverflowError`, by the cell that
  meets it (above).
- A timing or a kind no cell takes, by the cell, as `Cancer_JP_S`'s are, each by one
  message: `invalid timing`, `invalid kind`.

An argument outside a cache raises `IndexError` in the compiled model alone: `net_cf(1310)`
or `net_cf(−1)`, which modelx answers with 0, the month being outside the frame;
`pols_if_at(t, 10)` and `claims(t, 10)`, which modelx refuses as a timing and a kind it
does not take; `pols_locked_init(25)` and `pols_locked_init(−1)`, which modelx answers with
0, no cohort being locked there; `inc_band_at_age(119)` and `inc_band_at_age(−1)`, which
modelx clamps to the last band and the first; and `check_net_cf_resid(−1)` on any point:
modelx refuses it on a point in force, as a month before the valuation date, naming the
point, and answers 0.0 on one not yet issued, the month being before issue. An `idx` past
the last row is refused in both, with an `IndexError` at the first read of a vector, and
`Projection[-1]` reads every vector at its last element in both, so it is the table's last
point, under that point's own `point_id()`; the compiled refusal test holds both against
modelx.

An annual mortality above 1 is not refused but capped, in both: `mort_rate` caps the
product at 1, its bound second, as `Cancer_JP_S` does, and a compile test holds the two
engines equal at the contract's extremes, where the cap binds at the terminal age. A NaN
would stay NaN through the cap, the floors, the clamp and the draws, in both: a cap is a
comparison that keeps the value unless the bound is smaller, each floor and the clamp are
written value first, and a draw whose room is NaN is the room. A test sends a NaN through
each of them, and through each check's residual at both ends of its range, on a build of
its own, and finds each value compiled what modelx computes, and each check failing on a
NaN.

### Speed

`python tools/bench_sec_cy.py jplib/cancer` builds the model into a temporary directory and
times one block run on three engines: modelx, the export and the compiled model. Each
engine runs the committed table repeated, its cycle pipeline with it, in a process of its
own, as `run_sec.py --block` runs a block, each point projected and then released. `net_cf`
is `net_cf(t)` summed over the frame, the projection alone, as `basiclife/BasicTerm_SC` is
timed on its `pv_net_cf()`; `result_cf` is the report `run_sec.py` prints, which builds a
DataFrame for each point. Each run of the tool takes the fastest of three runs of each
engine and loop. The tool was run on one build of the model, `--build`, until three of its
runs had every engine's run start below a 1-minute load of 2, as the tool reports it; each
time below is the median of those three, with the range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 1.89 ms (1.87–1.93) | 3.20 ms (2.82–3.23) | 90–92 MB |
| export | 600 | 22.7 ms (22.6–26.0) | 23.4 ms (23.4–25.4) | 90–92 MB |
| modelx | 125 | 807 ms (762–816) | 896 ms (813–897) | 195 MB |

On `net_cf` the compiled model runs 12.1 times its export (11.9 to 13.5 over the three),
and on `result_cf`, where reading the report's columns and building the DataFrame take
about two fifths of its time, 7.9 times (7.3 to 8.3); it runs 424 times modelx on `net_cf`
(403 to 431) and 280 on `result_cf` (278 to 288). A point costs 1.3 times one of
`Medical_JP_SEC`'s in modelx and 0.64 times compiled, over frames that average 645 months,
where Medical's average 606: a month about 1.25 ms in modelx, against Medical's 1.02, and
2.9 µs compiled, against its 4.9. Each of Medical's months carries four sums over a band's
stays; each of this model's carries the three states' shares and their transitions, the
cohort unlocking that month carried over its cycle, a product of up to 24 months' survival,
and the in-situ, treatment and 先進医療 ledgers, in an ItemSpace of 1.38 MB, against
Medical's 1.21, which is allocated and cleared, then freed, in turn. The release keeps a
block flat: the compiled model's peak grew by less than 0.1 MB over its 6,000 points in
every run, where modelx's grew by 103 to 105 MB over its 125. Reading the eight files and
building every `Data` vector and array for those points took 0.04 to 0.15 s, and asking
each of the compiled block's 6,000 points for its frame, the runner's first pass, 0.22 to
0.25 s, each point's `proj_len()` checking the References, its contract, its pipeline and
its ledgers. Every engine, loop and run summed `net_cf` over a copy of the table to the
same 438,475.287, to 1e-9 relative.

Measured on 2026-12-08 on a shared machine, other work running beside the runs at times: 4
CPUs (an Intel Xeon at 2.10 GHz), the engines' runs starting at a 1-minute load between
0.09 and 1.66; Linux, Python 3.13.18 and gcc 13.3.0, with modelx 0.33.0, modelx-cython
0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, on one build of the model, `--build`.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`Cancer_JP_S`'s eight points, every cell `Cancer_JP_S` caches agrees with this model's at
the same arguments, to 1e-9 relative with no absolute floor, the residuals among them, but
the cash flow's residual on Python 3.11 (*The compiled model*), so every golden of
`tests/test_cancer_jp.py` holds here with no number copied. It also holds the family's
other rules: every frame opens at `t = 0`, `pols_if` is the `BEF_DECR` count, new business
enters once, and nothing happens before issue.

`tests/test_cancer_jp_sec.py` holds the rest:

- **The splice**: each S point and its variants, restated in force at months that straddle
  the product's events — the first months, the waiting period's end, the anniversary, the
  pipeline filling and the first cycles running out, the lapsed share crossing the
  loading's reference, the 定期 renewals, the 65歳払済 premium end, the 罹患率 bands' edges
  and the 100+ band, the caps binding, the mortality cap at the terminal age and the last
  months — continues its S projection from there, in every cell, with every switch that
  ships off switched on and expense inflation at 0. A row derived where S has no lives
  left, at the shipped switches, moves no money and parts from S in the in-situ use alone.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover of each design, and no cell a
  chain recurses through formats a refusal, whose code a compiled frame would hold at
  every level of the chain.
- **The count algebra**: the roll-forwards, `result_pols` against S's, the count scaled
  with every switch on scaling every flow and moving no per-policy value, bit for bit, the
  ledgers among them, and the checks closing on ten million policies.
- **Validation**: each malformed model point table, pipeline or assumption table refused by
  name, each range held one float past its edge, a key written as a float read as
  `Cancer_JP_S` reads it, and each table read the same with its rows in any order; each
  bound of the contract refusing the value just past it; each Reference refused outside its
  domain, NaN and infinity among it, and each loading that would carry a month's incidence
  or diagnosed lapse past 1, one float past its edge, each path in its cell's order; each
  ledger opened past its cap by more than half what its check allows refused, and one at
  the edge projecting and closing its check in every month; each check failing a residual
  that is NaN; and every state `Cancer_JP_S` reaches accepted in force.
- **Regeneration**: the committed table and its pipeline are what the generator makes of
  `Cancer_JP_S` today.
- **History**: each opening column read and not recomputed, read from S under References
  of its own and asserted by value, and worked by hand where it departs from what the
  References give: the three states and the pipeline, each cohort unlocking at
  `t = C − lag`; the in-situ allowance; the treatment ledger binding its room from `t = 0`;
  the 先進医療 ledger and the flag that keeps an exhausted rider closed under a raised cap;
  the lapsed share and the cohort's share; and the repricing carried.
- The policy clock under the premium end, the waiting period, renewal commission and the
  定期 renewals; the claims' total in `Cancer_JP_S`'s order; the mortality cap binding in
  both models and a NaN that reaches a bound staying NaN, a NaN ledger drawing NaN among
  them; the values outside cover; the block; an in-force extract without the generator's
  columns; the runner; the docstrings; and what the default run's core of the splice grid
  reaches.
- **The C step's representation**, in modelx: `claims(t, ALL)` is `Cancer_JP_S`'s sum by
  its bits on every committed point, in every month of its frame and the month after it,
  and on a row where the order of the kinds shows, and the cash flow's residual adds its
  claims as `Cancer_JP_S`'s report does, the bit tests skipped on Python 3.11, whose `sum`
  adds left to right; every value each text column can hold decodes as `Cancer_JP_S`
  reads it, and each sex's rows of the mortality table, the incidence limb, the survival
  ratio and its hazard are `Cancer_JP_S`'s; each padded array holds NaN, or 0 where it
  holds ints, where no file does, and nothing else, and its readers read inside it alone;
  the mortality array is held from the table's first age, so that on a table moved whole by
  `2**40` it is the shipped array and the first point is refused by name; each `Data`
  vector is the int64 or float64, of the shape and from the column or file, the `Data`
  docstring's table states, each code the value the `Projection` docstring's *Codes*
  states, and each parameterless cell returns a Python number; `spec_sec.py`'s sizes and
  `sample_sec.py`'s recursion limit are what their comments derive; the runner rebuilds in
  place exactly when a source is newer than its build; and a label the vectors cannot hold
  and a code no cell takes are refused.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, at the contract's longest cover
  and oldest ages, where each ledger binds, on the history tests' rows under their own
  References, on keys written as floats and on assumption tables longer than the
  contract, bit for bit on x86-64; `Data`'s mortality array, on a table moved whole by
  `2**40`, is modelx's, the shipped array; each 2-D cache is unpickled through a temporary
  of its own shape; every check fails a residual that is not a number as in modelx, and on
  a build of its own a NaN sent to each bound, draw and residual stays NaN; it refuses what
  modelx refuses, message for message, every refusal of the in-force suite among them,
  raises `IndexError` past its caches and past the table's last row, and raises as a bound
  not finite is set; the deepest cold call of every chain at the longest cover runs on a
  stack of 1 MiB and on the main thread; a Reference set late clears no cache; and
  `run_sec.py --cython` prints what modelx prints. A test with no compiler holds every C4
  comparison's `also` to the codes each cell takes in modelx, row by row.

The default run covers a core of the splice grid, and of the tests that project committed
rows or Reference edges one at a time; `JPLIB_SEC_FULL=1` runs every case. The model's
fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is frozen
at the end of the module, and every later version, the compiled one among them, must
reproduce it, as this one does.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #jplib-std
<!-- END generated citation links -->
