# In-Force Implementation Notes

**Status:** Draft, 2026-12-13. `LTC_JP_SEC` is [`LTC_JP_S`](model.md) taught to project
from a valuation date. Besides policies issued at that date, it takes policies already in
force there, in any month of their cover, and policies to be written in the ten years after
it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is
the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`:
the same formulas compile under modelx-cython, from `sample_sec.py` and `spec_sec.py`
beside the model (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `LTC_JP_S` on another time axis, and it reads `LTC_JP_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, the either/or
> public-certification and company-basis trigger, the once-only 介護一時金 that does not
> terminate the contract, the survival-tested 介護年金 in advance with its ten-instalment
> cap, the waiver firing one grade below the lump sum and the nil surrender value, which
> [`model.md`](model.md) cites, and the morbidity basis is built in public from the
> government's 認定率 and grade composition; everything else is a **[std]**
> standardization, the mortality table, a constructed proxy for 第三分野標準生命表2018, the
> care-state mortality multiple, the logistic through the 認定率, the lapse table, the
> expense scale and the premium among it. Replace the assumption tables with company data
> before drawing any conclusion from the numbers.

## Run it

```bash
python products/nursing_care/run_sec.py             # point 1: the anchor cell, issued at t = 0
python products/nursing_care/run_sec.py 11          # point 11: the anchor cell in force 240 months
python products/nursing_care/run_sec.py --block     # every model point, summed row by row
python products/nursing_care/run_sec.py 11 --cython # point 11 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in under two minutes,
and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and
`.gitignore` covers it.

The first prints point 1's first twelve rows, `t = 0 … 11`, which are `LTC_JP_S`'s point
1's, with the policy counts behind them. Three lines to the same thing for point 11:

```python
import modelx as mx
model = mx.read_model("products/nursing_care/LTC_JP_SEC")
model.Projection[10].result_cf()     # point 11, the table's eleventh row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `LTC_JP_S`'s takes a `point_id`: `Projection[10]` is point 11, and its
`point_id()` says so. `result_cf()` has `LTC_JP_S`'s columns — `pols_if`, `pols_act`, the
three care ledgers `care_w`, `care_l` and `care_n`, `premiums`, the four claim lines
`claims_lump`, `claims_annuity`, `claims_dementia` and `claims_lapse`, `expenses`,
`claim_expenses`, `commissions` and `net_cf` — with one row per month from the valuation
date, `t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same
rows: `LTC_JP_S`'s columns, the count, the active lives, the deaths, lapses and
terminations, the entrants at each threshold, the instalments falling due and the three
published rates, with `pols_new_biz`, the policies issued in the month, second.

For a point in force the runner prints, beside its frame, the state it opens with: the
shares of its count active, on waiver, paid the lump sum, in the annuity ledger and paid
the 認知症一時金特約's benefit; the annuity cohorts in payment, how many and their share of
the count; the lapse ratio the selective loading reads; and the share of the issued cohort
still in force and active.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "kaigo hoken (nursing care)", the
certification grades are the codes the tables use, `care1` for 要介護1 and so on, and
amounts are in JPY.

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
  attained 満年齢, at which the mortality table, the certification prevalence, its
  derivative and the sub-65 特定疾病 gate are read. `end_mth()` is `LTC_JP_S`'s frame from
  issue on that clock, the policy month cover ends at: `12 (omega_age() − x + 1)`, to the
  end of the terminal age of the point's sex, 116 male and 118 female.
  `BasicTerm_SE` reaches the same numbers by adding one a month, a recursion as long as the
  frame; the closed form needs no such chain of calls.

Point 11 is the anchor cell in force 240 months. At `t = 0` it is in policy year 21, at
attained age 80, and its frame has 444 rows, `t = 0 … 443`; `LTC_JP_S` projects the same
months as its rows 240 to 683. Point 23 is the simplified-underwriting point to be issued
13 months after the valuation date: `duration_mth(0) = −13`, it is on the books from
`t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 961 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age, healthy and in care; the prevalence logistic, its derivative and the grade shares at the attained age; the sub-65 特定疾病 gate; the lapse table by policy year; the 1-year 不担保期間 and the rider's 認知症診断責任開始期; renewal commission from the second policy year; the end of cover at the terminal age | expense inflation, `expense_maint(t) = 250 × 1.01^(t // 12)` |

The annuity cohorts run on neither: each counts the months since its 介護年金支払基準日, a
difference of months both clocks measure alike. Expense inflation alone runs on `t`,
stepping on each anniversary of the valuation date, so the maintenance charge is in
valuation-date yen, for every point alike. Acquisition, ¥20,000 per policy issued, and the
initial commission, 1.5 times the annualized premium per policy issued, are charged in the
issue month and not inflated, as in `basiclife/BasicTerm_SE`.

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
`LTC_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `LTC_JP_S` charges acquisition and the initial commission once a point, at
`t = 0`, whatever the point's count, where this model charges them per policy issued; the
two agree at a count of one policy, the count every `LTC_JP_S` point carries.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `LTC_JP_S`'s columns, its
count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and seven
columns of opening state, each a scalar; a companion, `ann_cohorts_sec.csv`, holds the
eighth, the annuity cohorts in payment, by the months since each one's
介護年金支払基準日. Each is measured at the **valuation instant**, the start of month 0,
before any month-0 incidence, death, lapse or termination: what `LTC_JP_S` carries into the
month the point is valued at. An event that falls at the valuation date itself is month
0's, the projection's first, made at the References and the tables of the valuation date,
as it is on a policy issued then, and is not history (USLIB-SEC-PLAN.md D6, precised at its
M7): on the anchor cell valued in its 108th policy month, its oldest cohort takes its tenth
and last instalment at `t = 0` and leaves the ledgers there. Each column is what the policy
has had, never re-derived from a Reference or a table, which is an assumption from the
valuation date on, so that an assumption changed there reaches back over no month already
run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Meaning |
|---|---|---|
| `policy_count` | policies, not necessarily whole | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `pols_act_init` | a share of the policies in force, 0 to 1 | active: in force, not yet certified at the waiver grade `G_W`, paying premium and exposed to lapse; with `care_w_init` it sums to 1 within `state_sum_tol`, `1e-10` |
| `care_w_init` | a share of the policies in force, 0 to 1 | certified at `G_W` or above, the premium waived for life; read, never rebuilt as `1 − pols_act_init`, which cancels |
| `care_l_init` | a share of the policies in force, 0 to 1, no more than `care_w_init` | paid the 介護一時金 (*kaigo ichijikin*, care lump sum): a paid life is never paid again |
| `care_n_init` | a share of the policies in force, 0 to 1, no more than `care_l_init` | `LTC_JP_S`'s annuity ledger, the lives that entered the annuity grade `G_N`, which new 介護年金 entrants are drawn from the rest of; not its cohorts' sum (S's first defect, below) |
| `care_dem_init` | a share of the policies in force, 0 to 1 | paid the 認知症一時金特約's (*ninchishō ichijikin tokuyaku*, dementia lump-sum rider) benefit; 0 without the rider, and before its 認知症診断責任開始期 at policy month 6 |
| `lapse_cum_init` | a share of the policies issued, 0 to 1 | the issued cohort's lapses, `LTC_JP_S`'s `lapse_cum`, which the selective-lapse loading on incidence compares with `sel_lapse_ref` |
| `cohort_frac_init` | a share of the policies issued, 0 to 1 | the share of the issued cohort in force and active, `LTC_JP_S`'s active count on its one policy issued, from which the lapsed share goes on; 1 on a point not yet in force |

Every care share is 0 at a `duration_mth` of the waiting months or less, 12 under the
1-year 不担保期間 (*futanpo kikan*, exclusion period) and 0 without it, before any entry is
covered.

`ann_cohorts_sec.csv` holds, for each point in force, one row a `z`, the months since a
cohort's 介護年金支払基準日 (*kaigo nenkin shiharai kijunbi*, the annuity's reference date),
from 1 to `min(12 (n_A − 1), duration_mth − W)`, `n_A` the point's `annuity_max` and `W`
its waiting months: `ann_coh_init`, the lives that entered `G_N` in policy month
`duration_mth − z` and survive in the care state to the valuation instant, a share of the
policies in force, `LTC_JP_S`'s `pols_entry_n(d − z) × care_surv(d − z, d) / pols_if(d)`.
`LTC_JP_S` pays each cohort of the last `12 (n_A − 1)` months on its anniversaries, the
first instalment in advance on its entry date, and extinguishes it at its last permitted
instalment, so the cohorts are history no scalar holds. `z` fixes the instalments paid,
`(z − 1) // 12 + 1`, the next at `t = 12 ⌈z / 12⌉ − z` and the last at
`t = 12 (n_A − 1) − z`, where `pols_term` takes the cohort out of the ledgers, so the
companion needs no counter column. A point holds a row for each `z`, 0 or not, since no
cohort enters inside the waiting period, so the window fills over its first
`W + 12 (n_A − 1)` months, 108 on the anchor cell and 60 on the simplified-underwriting
point; a point not yet in force holds none. `point_id` is the only key to a point. Every
cohort survives from the valuation date on one product, `care_surv(t, t − t_entry())`,
the survival over the months from the valuation date to `t`, since the care-state
mortality goes by attained age and recovery is flat.

The incidence needs no column. `LTC_JP_S` reads it as the prevalence-to-incidence identity
at the attained age,

```
i_G(x) = f_age(x) [ prev_G'(x) / (1 − prev_G(x)) + prev_G(x) (μ_C(x) − μ_H(x)) ]
```

from the logistic and its **analytic** derivative read at that age, with no difference of
prevalences, no far read and no look-back across ages, so a point in force reads the
incidence of any month at that month's age alone.

The model reads every column of `model_point_table_sec.csv` but the three that record where
the generator took each shipped row from, `row_kind`, `source_policy_id` and `source_mth`:
no cell or check reads them, and an administration extract need not carry them.
`run_sec.py`'s report reads them where the table has `row_kind`, to name the row of
`LTC_JP_S`'s table each point was taken from, and leaves that out where the table has none;
a table with `row_kind` but without either of the other two meets `KeyError` there.
`policy_id`, which no formula reads, `Data` holds to text, the label `policy_id()` returns,
and the report names each point by it. The model reads every column of
`ann_cohorts_sec.csv`.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the columns a formula or a check reads,
`point_id` among them; a `point_id` twice; a count that is not a number, zero or more; a
`duration_mth` that is not a whole number of months below `2**53` in size, or that issues a
policy more than `future_horizon_mth` months after the valuation date, the horizon itself
refused when it is not a finite, whole number of months, 0 or more; a flag, `company_limb`,
`dementia_rider` or `waiting_1y`, that is not True or False, or 0 or 1, since `LTC_JP_S`
reads each with `bool`, and `bool` of a blank or of the text "False" is True; a
`policy_id` that is not text; a sex, an annuity test, a premium mode but monthly or a
premium period but whole of life, which `LTC_JP_S` reads nowhere (S's third defect); a
grade off the certification scale, one `grade_share_table.csv` gives no share for, or the
three thresholds out of their order, `G_W ≤ G_L ≤ G_N`; an issue age or an `annuity_max`
that is not a whole number below `2**53` in size, which `LTC_JP_S` reads with `int`; an
amount, a premium, a loading or the MCI fraction that is not a number, zero or more, and a
recovery rate outside 0 to 1; an opening share outside 0 to 1; an active and a waived share
not summing to 1 within `state_sum_tol`, `1e-10`; a lapsed share and a cohort's share
summing past 1, being shares of one cohort that no life is in twice; a point not yet in
force with any state but its issue values; a care share other than 0 at a `duration_mth`
of the waiting months or less; and the rider's share other than 0 without the rider.

`Data.ann_cohorts()` refuses a key that is not whole or is `2**53` or more in size, a
`point_id` that is no point of the table, a point and `z` twice, a cohort on a point not
yet in force, a `z` outside 1 to the point's `12 (n_A − 1)` and `duration_mth − W`, a share
outside 0 to 1, and a point whose cohorts do not sum to `care_n_init` or more, within
`state_sum_tol`. `LTC_JP_S` holds that in every state it reaches: its annuity ledger is its
cohorts' sum until the first termination and runs below it after (S's first defect, below).
Nothing holds the sum at or below `care_l_init`, nor at or below the count: the same defect
takes the lump-sum and waived ledgers below the cohorts too, every check of `LTC_JP_S`'s
closing. The generator's rows of S point 1 with its lump sum at its annuity's grade pass
`care_l_init` from month 109; of the rider's point at its own `sel_lapse_lambda` of 5, from
473 to 535, and `care_w_init` from 485 to 529; and of S point 7 with the rider and a
loading of 3 under a `sel_lapse_ref` of 0 and no rider's wait, the count in force from 738.
The ledgers' own order, `care_n ≤ care_l ≤ care_w`, the frame holds (below), and a state
the defect takes below 0, which no life is in, is refused by the first rule it breaks: S's
first defect, below, names the three.

`Data` also checks each assumption table before a value of it is read: each key whole,
below `2**53` in size and unique, the mortality table's ages running one row an age from
its first to each sex's last and the lapse table's policy years from 1, each without a gap,
every fault named from the keys it holds; every rate a number from 0 to 1; the
prevalence's three parameters present and finite, its ceiling above 0 and no more than 1
and its slope 0 or more, where `LTC_JP_S`'s incidence would turn negative; and each grade
share on the scale, from 0 to 1, not rising up it.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point, in this order:

- first, on every point, a Reference outside the domain it has on every point, so that
  every point refuses it alike: each bound of the contract, `issue_age_min`,
  `issue_age_max`, `omega_age_max`, `instalments_min` and `instalments_max`, and the gate's
  age, `sub65_age`, when it is not whole, since at NaN or an infinity it would bound
  nothing, and the rider's wait, `dementia_wait_mths`, a whole number of months, 0 or more,
  each printed as the float it is; each Reference any point reads, every point or some,
  when it is not a finite number, `f_sub65`, `f_sub65_no_limb` and `dementia_share`
  whichever points read them; and each Reference every point reads outside its domain:
  `mort_be_factor`, zero or more; `care_mort_mult`, 1 or more, where the identity's second
  term would turn the incidence negative; `sel_lapse_ref`, from 0 to 1; and `roll_fwd_tol`
  finite;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 40 to 79, where `LTC_JP_S` raises in the table below 40 and projects
  above 79; a terminal age of the point's sex, the mortality table's last for the sex,
  above `omega_age_max`, 118, or below the issue age; and an `annuity_max` outside
  `instalments_min` to `instalments_max`, 2 to 10, where at one instalment `LTC_JP_S`'s
  ledger goes negative and at none its termination reads ahead. So no frame runs past the
  end of age `omega_age_max`: from an issue age of `issue_age_min` or more, at most 948
  months, the contract's longest cover, which the compiled model's `t` cache is sized
  from;
- a point whose cover ended at or before the valuation date;
- an annuity cohorts' companion that does not hold exactly the cohorts the point reads;
- a rate outside its range on the points that read it, each from 0 to 1: `f_sub65` on a
  point with the company-basis limb, `f_sub65_no_limb` on one without, and
  `dementia_share` on a point with the rider;
- an opening state `check_nesting` would fail in month 0: `care_l_init` above
  `care_w_init`, or `care_n_init` above `care_l_init`, by more than `roll_fwd_tol / 2`,
  half the check's tolerance, the other half bounding the rounding a frame adds; and a
  rider's ledger above 0 at a `duration_mth` of `dementia_wait_mths` or less, before the
  rider covers a diagnosis.

Expense and commission levels and expense inflation are not refused: a non-finite one
reaches `net_cf` and fails `check_net_cf`.

## The model points

No row of `model_point_table_sec.csv`, and no row of `ann_cohorts_sec.csv`, is typed by
hand. Every one is generated from `LTC_JP_S` and its table by `tests/jp_sec_support.py`,
from the `LTC_JP_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare,
so an edit to an `LTC_JP_S` row reaches them or fails the suite. In the source repository,
`python tools/gen_sec_points.py LTC_JP_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 8 | twin | S points 1 to 8 | issued at `t = 0`: `LTC_JP_S`'s worked example, the anchor cell, and its variants: both sexes, issue ages from 40 to 79, the company-basis limb written off, the state-tested annuity with recovery, the 認知症一時金特約, the five-instalment simplified-underwriting design with its 1-year 不担保期間, and the anti-selective lapse loading with the waiver and lump-sum thresholds at one grade |
| 9 | derived | S point 1 at S month 12 | the anchor cell at its first anniversary: twelve annuity cohorts, the oldest's second instalment at `t = 0`, renewal commission from `t = 0` |
| 10 | derived | S point 1 at S month 108 | the window full: 108 cohorts, the oldest taking its tenth and last instalment at `t = 0` |
| 11 | derived | S point 1 at S month 240 | at 80: 16.6% of its count on waiver, 11.5% paid the lump sum, 108 cohorts in payment |
| 12 | derived | S point 1 at S month 540 | at 105, the month the care-state mortality first reaches 1 |
| 13 | derived | S point 1 at S month 672 | the first month of its terminal age, 116: every policy dies in month 0 |
| 14 | derived | S point 2 at S month 120 | the female point at 65, the sub-65 gate lifting at `t = 0` |
| 15 | derived | S point 4 at S month 240 | the point without the company-basis limb at 65, its gate lifting from 0.05 at `t = 0` |
| 16 | derived | S point 5 at S month 240 | the state-tested point at 85, recovering: its annuity ledger below its cohorts by the recoveries |
| 17 | derived | S point 6 at S month 7 | the rider's point a month past its 認知症診断責任開始期: its first diagnoses paid |
| 18 | derived | S point 6 at S month 240 | the rider's point at 80: 4.68% of its count paid the rider's benefit |
| 19 | derived | S point 7 at S month 13 | the simplified-underwriting point a month past its 不担保期間: one cohort, entered in its first month of cover |
| 20 | derived | S point 7 at S month 60 | at its first termination: 48 cohorts, the oldest taking its fifth and last instalment at `t = 0` |
| 21 | derived | S point 8 at S month 43 | the selective-lapse point as its lapse ratio passes the loading's reference, 0.200273 against 0.20 |
| 22 | derived | S point 8 at S month 120 | at 89, its window full: 40.3% of its count on waiver and paid the lump sum, its two thresholds one grade |
| 23 | future | S point 7, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the count `LTC_JP_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection
from there: point 11 opens with 0.234761 policies, 0.833893 of them active and 0.166107 on
waiver, 0.115406 paid the lump sum and 0.073560 in the annuity ledger, 108 annuity cohorts
summing to 0.073670 of the count, a lapsed share of 0.573647 of its issued cohort and
0.195765 of the cohort in force and active. Its `policy_id` is the S row's with the month
appended, `LTC-000001-M240`, and a future row's carries the months to issue,
`LTC-000007-F13`. Row `t` of a generated point is month `t + source_mth` of its S point.

No row is read from `LTC_JP_S` under References of its own. The one path the shipped points
and References leave unbound is the rider's `min`, which bounds its ledger by the count in
force: at the shipped References the ledger peaks at 17% of the count on the rider's point,
and no state `LTC_JP_S` leaves there from 28 months on under a `dementia_share` of 1, with
a care-state mortality multiple of 1, 1.5 or the shipped 2.75, binds it when projected at
the shipped References. It binds on a heavy lapse table, a file and not a Reference, on
which the tests project the rider's point in both models; and through a point's own column:
the rider's point at a `sel_lapse_lambda` of 5, every other column, Reference and table
shipped, binds it from month 450 to 508, before the care-state mortality's cap at 540. A
derived row takes References alone, so no committed row holds either path: the tests
restate both in force, before the bind and inside it, and compare the compiled model with
this one on both, bit for bit. The care-state mortality's cap binds on rows
12 and 13 and the healthy one at each terminal age; the incidence's cap at 1 binds on no
shipped row, the monthly entry rate peaking at 0.10.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other: the count issued, every policy
active, which acquisition and the initial commission are charged on.
`pols_if_at(t, timing)` keeps `LTC_JP_S`'s three timings and adds
`basiclife/BasicTerm_SE`'s `BEF_NB`, each an int code named as `LTC_JP_S`'s text (*The
compiled model*):

- `BEF_NB`, 0, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if(t)` less the policies issued in month `t`, so 0 in a point's issue month and
  `pols_if(t)` in every other;
- `BEF_DECR`, 1, that count plus the policies issued in month `t`, before month `t`'s
  incidence and decrements, which `pols_if(t)` returns: the active and the waived lives
  together, `pols_act(t) + care_w(t)`;
- `BEF_LAPSE`, 2, after the month's incidence and deaths, before its lapses: the active
  lives not entering the waiver grade surviving the healthy mortality, and the waived lives
  with the month's entrants surviving the care-state mortality;
- `AFT_DECR`, 3, the end of the month, after the deaths, the lapses and the terminations:
  `BEF_NB` at `t + 1`, so that next month's new business is no part of this month's
  survivors. In the last month of cover these are `LTC_JP_S`'s survivors: 0 at the shipped
  `mort_be_factor`, the terminal age's rate of 1 having taken every life in its first
  month, and above 0 at a factor below 1, where that rate is below 1 (S's fourth defect).

Any other timing raises, and so does a kind of claim other than `LUMP`, `ANNUITY`,
`DEMENTIA` and `LAPSE`, 0 to 3, and the three benefit limbs' total, `ALL`, 4. An entry
into a care grade is not a decrement: it moves a life
from the active state to the waived one, or into a ledger nested inside it, leaving
`pols_if` the same at every timing. The three care ledgers are cumulative first-entry
counters, `care_n ≤ care_l ≤ care_w ≤ pols_if`, never added together.

Each state is carried **per policy counted**, as a share of the point's `policy_count`
that holds no count: `pols_act_frac`, `care_w_frac`, `care_l_frac`, `care_n_frac` and
`care_dem_frac`, with the month's entrants and terminations beside them,
`pols_entry_w_frac`, `pols_entry_l_frac`, `pols_entry_n_frac`, `pols_entry_dem_frac` and
`pols_term_frac`, run `LTC_JP_S`'s recursions in its own products and order, and each count
is `policy_count()` times its share. So a count scaled moves no per-policy value, and a
point that counts no policy carries its ledgers as one that counts one. The instalments
falling due, `ann_count(t)`, sum each cohort's entrants on its survival, `LTC_JP_S`'s
explicit loop, the companion's cohorts on `care_surv(t, t − t_entry())` where a cohort
entered before the valuation date. The share of the issued cohort in force and active,
`cohort_frac(t)`, is a chain of its own beside them, `LTC_JP_S`'s active recursion on its
one policy issued, opening from `cohort_frac_init`. The lapsed share `lapse_cum(t)` adds
each month that share's own lapses, `(c(t) − c(t) i_W(t)) (1 − q_H(t)) w(t)` on
`cohort_frac`, where `LTC_JP_S` adds the month's lapses of its one policy issued, as
`Term_UK_SEC` carries its lapse ratio. Neither holds a count, so a count scaled moves
neither, nor the incidence their loading loads.

On a model just read, a cold `net_cf` in the last month runs 11 cells deeper than one a
month back to `t_entry()`, the count before new business 8, the rider's ledger 6, the
active share and the three care ledgers 5, and the cohort's share and the lapsed share 4,
at the longest cover, issued at 40 with ten instalments, the state test with recovery,
the loading and the rider on, now and 120 months on (*The compiled model*). The
care-state survival `care_surv(t, k)`, the survival over the `k` months to `t`, is a
product over those months, never a ratio of cumulative products, as in `LTC_JP_S`, whose
`care_surv(s, t)` is this model's `care_surv(t, t − s)`: called cold, it runs one cell a
month from `t` back `k` months, at most `12 (n_A − 1)`, 108 cells, whatever the frame.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB) = pols_death(t) + pols_lapse(t) + pols_term(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds the policies month `t + 1` issues to
the count on the left. The annuity ledger closes as `LTC_JP_S`'s does, `ann_count(t)`
against a rebuild that scans every month of the window and keeps those on an anniversary of
the entry month, the companion's cohorts standing in for the months before the valuation
date; and the ledgers' nesting is checked in every month, the closing state of the last
included.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `LTC_JP_S`'s own frame from
issue on the policy clock, and outside it, before issue and from the end of cover on, every
flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have: the mortality, incidence and lapse
rates, every claim, the premium and the expenses are zero outside cover, before any table
or rate is read. The 不担保期間 is `duration_mth(t) < waiting_mths()`, the entry rates 0
inside it, and the rider's 認知症診断責任開始期 `duration_mth(t) < dementia_wait_mths`, on
the policy clock: a point in force past either has it behind it, as point 17 has the
rider's, a month on, and one inside it runs out the rest of it, as the splice's rows
restated at months 5 and 6 of the rider's point and at month 11 of the
simplified-underwriting point do.

## Departures from LTC_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read at an age or a policy year derived from `t` derives it from the policy clock, each
recursion opens at `t_entry()` from the opening state, and each count is the point's count
times a share: twenty sites in nineteen cells. Twenty-seven cells of the projection are
new with running in force, and seven of `Data`; six more of the projection with compiling,
`point_id`, `sex_code`, `is_state_test`, `grade_share_w`, `grade_share_l` and
`grade_share_n`, and the vectors, arrays and extents of `Data` (*The compiled model*).
None of `LTC_JP_S`'s is gone. The twin identity compares every cell the two share on the
twins of `LTC_JP_S`'s points, and a cell of `LTC_JP_S`'s that this model lacked would fail
it.

| Cells | `LTC_JP_S` | `LTC_JP_SEC` | Why |
|---|---|---|---|
| `age`, `policy_year`; `duration_mth_init`, `duration_mth`, new | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `t_entry`, `is_active`, new | `12 (ω − x + 1)`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises on a bound not whole, on a Reference not finite or outside its domain, outside the contract's bounds, past cover, on a companion that does not hold the point's cohorts and on an opening state `check_nesting` would fail | The frame starts at the valuation date, and no frame outruns the contract's longest cover |
| `omega_age` | the table's last age for the sex, read as it stands | the same, through `Data.mort_age_last()`, which checks the table first; held at or below `omega_age_max` in `proj_len()` | The terminal age lengthens cover, so it is bounded where the compiled model is sized |
| `pols_if_init`; `policy_count`, `pols_new_biz`, new | the column, the count at issue | `policy_count()` on a point in force, 0 on any other; new business enters active in its issue month | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `pols_act`, `care_w`, `care_l`, `care_n`, `care_dem`, `pols_if`, `pols_entry_w`, `pols_entry_l`, `pols_entry_n`, `pols_entry_dem`, `pols_term`; each one's share, `_frac`, new; `pols_act_init`, `care_w_init`, `care_l_init`, `care_n_init`, `care_dem_init`, new | recursions on the counts, from `pols_if_init()` active at `t = 0` | `policy_count()` times a share that runs `LTC_JP_S`'s recursion, opening at `t_entry()` from the opening shares | The count enters once, and the per-policy values hold no count |
| `pols_term`, `ann_count`, `check_ann_ledger_resid`; `ann_coh_init`, new | the cohort of each month the window reaches back to, none before `t = 0` | where that month is before `t_entry()` on a point in force, the companion's cohort that many months before the valuation date, on `care_surv(t, t − t_entry())` | The annuity cohorts in payment are history no scalar holds |
| `care_surv` | `care_surv(s, t)`, the survival from a cohort's entry month `s` to `t` | `care_surv(t, k)`, the survival over the `k` months to `t`, `LTC_JP_S`'s product in its order, so that its `care_surv(s, t)` is `care_surv(t, t − s)` | A cache of two months would hold 1,070 by 1,070 values a point, where a cohort is carried at most 108 months (*The compiled model*) |
| `pols_if_at` | three timings; `"AFT_DECR"` is `pols_if(t + 1)` | `BEF_NB` added; `AFT_DECR` is `BEF_NB` at `t + 1` | The next month's new business is no part of month `t`'s survivors |
| `pols_if_at`, `claims` | the timings and kinds as text, `claims(t, kind=None)` totalling the three benefit limbs with an explicit `+` | int codes, `BEF_NB` 0 to `AFT_DECR` 3, and `LUMP` 0 to `LAPSE` 3 and the limbs' total `ALL` 4, the same `+` in the same order | A string and a default do not compile (*The compiled model*); the twin identity compares `LTC_JP_S`'s `claims(t)` with `claims(t, ALL)` |
| `sex`, `annuity_test`, `grade_waiver`, `grade_lump`, `grade_annuity`; `sex_code`, `is_state_test`, `grade_share_w`, `grade_share_l`, `grade_share_n`, new | the text, compared where a formula meets it, each grade's share read by name in each month | labels, which no formula reads, beside `Data`'s decode of each: the sex's row of the tables, M 0 and F 1, a flag for the state test, and each grade's share of the certified | A C cell holds no text (USLIB-SEC-PLAN.md R17) |
| `policy_id`, `grade_lump`, `grade_annuity`, `grade_waiver`, `prem_mode` | `str` of the column | the same, on a column `Data` holds to text; compiled, a Python object, which `spec_sec.py` declares | C3 lets a label compile to `str` only where its own formula refuses a column that is not text (USLIB-SEC-PLAN.md §6.2) |
| `mort_rate_base`, `lapse_rate`, `omega_age`, `prev_rate`, `prev_slope`, and every cell that reads a column of the point | the tables and the point's row read through pandas at each call, the logistic computed with `math.exp` at each call | `Data`'s vectors and arrays read by element: the point's column at its position, the mortality table by sex and age, the lapse table by policy year; and `Data`'s three parameters of the logistic, which `prev_rate` computes at the attained age with Python's `math.exp` at each call, as `LTC_JP_S` does | A cell is C when it reads numbers alone (USLIB-SEC-PLAN.md R5 to R8, R13); `math.exp` is the one Python call a compiled cell keeps, admitted in `prev_rate` alone, since the ages a frame reads it at are decided by `omega_age_max`, which `Data` cannot read (R16) |
| `inc_rate_w`, `inc_rate_l`, `inc_rate_n` and their monthly rates | `inc_rate(t, grade)` and `inc_rate_mth(t, grade)` at the limb's grade, text | written inline at the grade's share, `Data`'s, in `inc_rate`'s operations and order; `inc_rate`, `inc_rate_mth`, `prev_grade`, `grade_share` and `prev_param` kept, engine cells no compiled cell calls | A cell of a text parameter compiles with a dictionary for a cache |
| `inc_rate` and the three limbs' rates | the slope term divided by `1 − prev_G(x)`, raising `ZeroDivisionError` where it is 0 | the same, with Python's message, `float division by zero`, raised by name before the division | A C division says `float division` (*The compiled model*) |
| `lapse_cum`; `cohort_frac`, `lapse_cum_init`, `cohort_frac_init`, new | `lapse_cum(t − 1) + pols_lapse(t − 1)`, the lapses of its one policy issued, from 0 at `t = 0` | `lapse_cum(t − 1)` plus the lapses of `cohort_frac`, a count-free chain from `cohort_frac_init`; from `lapse_cum_init` at `t_entry()` | The loading reads the lapses of the cohort *issued*, which a point counted from its valuation date would otherwise read as whole; the chains hold no count |
| `inc_rate_mth`, `dem_inc_rate_mth` | from `t ≥ W` and `t ≥ dementia_wait_mths`; the entry rate unbounded | from `duration_mth(t) ≥ W` and `duration_mth(t) ≥ dementia_wait_mths`; the entry rate capped at 1 with the bound second, `min(r, 1.0)` | The waits run on the policy clock; a loading or a basis could carry a month's entry rate past 1, where the pool it draws from would go below 0, and the shipped points peak at 0.10, so the cap moves no shipped number |
| `sel_lapse_factor` | `max(0.0, w_cum − w_ref)`, the bound first | the same where the excess is a number, a zero's sign among it; the excess itself where it is NaN | `max(0.0, nan)` is 0, which would load nothing on a NaN lapse ratio; a NaN reaches the counts and fails the checks |
| `care_dem` | `min(carried, pols_if(t))` | the same where the bound is a number; the bound itself where it is NaN | `min(x, nan)` is `x`, which would lose a NaN count in force |
| `check_nesting_resid` | the `min` of the three slacks | the same where each is a number; NaN where one is not | `min` would lose a NaN slack in second or third place, and a NaN residual fails the check |
| `mort_rate_base`, `mort_rate`, `mort_rate_care`, `lapse_rate`, `inc_rate`, `inc_rate_mth`, `dem_inc_rate_mth`, `premiums`, `claims`, `claim_expenses`, `expenses`, `commissions`, `pols_death`, `pols_lapse`, the entrants' and the termination's shares, `ann_count`, and `pols_if_at`'s `BEF_LAPSE` and `AFT_DECR` | unguarded: no `LTC_JP_S` frame has a month outside cover | zero outside cover, before any table or rate is read | Before issue `LTC_JP_S`'s lapse lookup reads policy year 0, where it raises, and its mortality an age below the table at issue age 40, a younger age silently above it, as the prevalence, the gate and the incidence do |
| `expenses`, `commissions` | acquisition and the initial commission once a point at `t = 0`, whatever its count; renewal from `t ≥ 12` | on `pols_new_biz(t)`, per policy issued; renewal from `duration_mth(t) ≥ 12` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `inflation_factor` | Python's power | the same power, raising Python's `OverflowError` where it is infinite from a finite base | The compiled model's power returns infinity there (USLIB-SEC-PLAN.md, *Record — M22*) |
| `mort_rate_base`, `lapse_rate`, `prev_param`, `grade_share`, `omega_age` | the tables read as they stand | each table checked by `Data` before a value of it is read; a read below the mortality table refused naming the point and the age | A blank rate is NaN, an infinite one certain death under the cap, a `prev_ceil` above 1 a negative incidence, and a key gapped or repeated a `KeyError` only where a projection reaches it |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_pols_roll_fwd`, `check_nesting`, `check_ann_ledger`, `check_net_cf` | `roll_fwd_tol`, and 1e-6 yen for `check_net_cf` | the same times `max(policy_count(), 1)` | The residuals are rounding on that many policies, `pols_if_init()` being 0 on new business |
| `Data.mort_age_first`, `Data.mort_age_last`, `Data.lapse_last_year`, `Data.prevalence_params`, `Data.grade_shares`, `Data.ann_cohorts`, `Data.ann_cohorts_count`, new | — | each assumption table's check, the terminal ages and the lapse table's last year read from the checked tables, and the companion | A table is checked before a value of it is read, and the companion is read once per model |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Every `min` and `max` the projection takes keeps `LTC_JP_S`'s operands in its order wherever
they are numbers, and keeps a NaN that reaches it, so that a check reading it fails. The two
mortality caps, `min(q, 1.0)`, and the entry rate's new cap at 1 take their bound second,
so a NaN rate stays NaN there as it stands; `care_dem`'s bound, the count in force, and the
loading's bound, 0, are tested for NaN before the `min` or `max` reads them, `LTC_JP_S`'s
forms losing a NaN there, and `check_nesting_resid` is NaN wherever one of its slacks is.

`LTC_JP_S` has four defects this model meets:

1. **The terminating cohort leaves twice.** It is in `pols_death` in its last month, and
   `pols_term` then removes its whole start-of-month count, so the waived and lump-sum
   ledgers and the count lose the cohort's deaths twice, and the annuity ledger its
   recoveries too: the annuity ledger runs below its cohorts from the first termination
   on, and the lump-sum and waived ledgers can follow it below them, where the lump-sum
   and annuity grades are one, under a heavy selective lapse, or as the count collapses,
   every check passing. The twins keep it, as every formula of `LTC_JP_S` is kept;
   `care_n_init` is a column of its own for it, the cohorts summing to it or more, with no
   bound above. Three states it leaves hold no lives, and `Data` refuses each, by the first
   rule it breaks:
   - (a) the month after the care-state mortality first reaches 1, where the three ledgers
     are each `−pols_term`: the active share is above 1, or, where the waived ledger's
     `−pols_term` outweighs the active lives, the count itself below 0;
   - (b) the annuity ledger below 0, where the cohorts' deaths, taken out twice, outrun it:
     on S point 1 at two instalments with a care-state mortality multiple of 1, from month
     490 to its cap;
   - (c) the count collapsing before the cap, past (b): the lump-sum ledger below 0, then
     the waived ledger, the active share above 1, then the count itself, on S point 7 with
     the rider and a loading of 3 under a `sel_lapse_ref` of 0 and no rider's wait, from
     month 782 to 852.
2. **`Data` validates nothing.** This model's `Data` checks every table before a value of
   it is read, as the in-force interface above lists.
3. **`prem_mode` is never read,** and the premium period's check has no caller: `Data`
   refuses a premium mode but monthly and a premium period but whole of life, so neither
   can reach a projection that ignores it.
4. **Under the state test the cap counts per entry,** so a life that recovers and
   re-qualifies gets `n_A` more instalments, where the product allows `n_A` over the
   contract; and **the frame leaves its last lives in force.** At the shipped
   `mort_be_factor` the terminal age's rate is 1, which takes every life in its first
   month, so the frame ends empty; at a factor below 1, which the factor's domain accepts,
   that rate is below 1 and lives remain at the frame's end in both models, `LTC_JP_S`'s
   survivors in the last month's `AFT_DECR` count and in `pols_if(proj_len())`, with no
   cash flow after: 0.185 of a policy on point 8's twin at a factor of 0, and 1.7e-6 at
   0.5, every check closing. Both are kept: `LTC_JP_S` holds no state for the first, and
   the second is its frame.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (JPLIB-SEC-PLAN.md J2, M14). Compiling
changed how each cell reads its inputs and spells its codes, and no number: what its reports
computed on each committed point was frozen before the change, and they still compute it, to
1e-12 of each column's largest value (*Tests*, below); and every value the in-force model
cached on the committed points, at the edges of the References' domains and below the
shipped `mort_be_factor`, on the history tests' rows, at the contract's longest cover, on
the full splice grid, and under a terminal age of 120, with a table carried to it, and a
prevalence slope of 10, 81,616,790 of them, every code of each cell among them, was this
one's, bit for bit and kind for kind, when the change was made, the six cells added aside.
At each setting `proj_len()` refuses that the tests set, the frame was refused in both, in
the same words, and every cell asked on its own past that check computed what it computed
then; and before and after the frame, every cell did too, the prevalence's at an attained
age of 120, a year past a frame that ends at the terminal age, among them. Cell by cell, at
every argument a full modelx sweep evaluates and at every code, the compiled model computes
what modelx computes, bit for bit, on the committed points, on the points of the splice
grid, which take the branches they do not, on the two variants where the rider's `min`
binds, at the contract's extremes, where each bound binds, at the edges of the References'
domains, on the rows the history tests build under the References they set, on keys written
as floats, on assumption tables longer than the contract and where the prevalence is read
past what the shipped settings read. The compile tests hold it so on x86-64, and to 1e-12
relative elsewhere, where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py nursing_care                            # in place, beside the model
python build_sec_cy.py nursing_care --out /tmp/nursing_care    # elsewhere, with the CSVs
```

The tool exports the model to `LTC_JP_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `LTC_JP_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/nursing_care")         # the directory holding the build
from LTC_JP_SEC_nomx_cy import mx_model as model
model.Projection[10].result_cf()                    # point 11, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about two minutes with gcc, 112 s here, and needs modelx-cython,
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
`Term_JP_SEC`, `IncomeTerm_JP_SEC`, `Medical_JP_SEC`, `WholeLife_JP_SEC`,
`Endowment_JP_SEC` and `Cancer_JP_SEC` before this model:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[10]` is point 11, and `point_id()` returns the
  label, which every refusal names, and which no other cell reads. The position is what
  indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `issue_age()` is `int(data.issue_age()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The columns of opening state are vectors
  too, and the annuity cohorts a table by point and `z`, `ann_cohorts_array`, each point's
  cohort at its `z`, beside its count, `ann_cohorts_count`, so that `ann_coh_init(z)` is
  the element at the point's row and `z`, once `proj_len()` has held the companion to the
  cohorts the point reads.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column into
  the number it selects, for every point at once: the sex into the row of the mortality
  table it selects, `sex_code`, M 0 and F 1; the annuity test into a flag,
  `is_state_test`, 1 where it is `state`; each of the three grades into its share of the
  certified, `grade_share_w`, `grade_share_l` and `grade_share_n`, `share_ge` of the grade
  share table at the grade, as `LTC_JP_S`'s `grade_share` reads it; and each flag column
  into an int. `policy_id`, the grades themselves, the premium mode and the premium period
  stay labels, which no formula reads. Each decodes as `LTC_JP_S` reads the column, which a
  test holds on every value a column can hold, and what it cannot hold it refuses (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from its first age, `mort_age_first`, so that the index is the age
  less the first, to the last age, 79 wide as shipped, beside each sex's last,
  `mort_age_last`: sized by the table's own ages, which `Data` holds to one row an age, it
  pads nothing below the first, so that a table moved whole to far ages is no wider
  (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*); `mort_rate_base` reads it at the
  attained age less the first. The lapse table is a vector by policy year,
  `lapse_table_array`, padded at year 0, beside its last year, `lapse_last_year`, at which
  `lapse_rate` holds every later year, as `LTC_JP_S`'s lookup does. The prevalence is no
  table: `Data` holds the logistic's three parameters, `prev_ceil`, `prev_beta` and
  `prev_x_mid`, from which `prev_rate` computes it at the attained age it reads, as
  `LTC_JP_S` does (below). The padding holds NaN, and nothing reads it: each cell that
  reads a table checks its key against the table's extent first, `mort_rate_base` refusing
  an age below the table by name, the lapse table's year held at its last, and
  `ann_coh_init` reading a `z` from 1 to the point's count alone.
- **Codes.** A timing or a kind, which `LTC_JP_S` spells as text, is an int Reference
  named as the text: `BEF_NB = 0`, `BEF_DECR = 1`, `BEF_LAPSE = 2` and `AFT_DECR = 3`, in
  the order of their instants within the month, and `LUMP = 0`, `ANNUITY = 1`,
  `DEMENTIA = 2` and `LAPSE = 3`, in `result_cf()`'s order. A call reads as before, less
  the quotes: `pols_if_at(t, BEF_LAPSE)`. A string argument would give the cell a
  dictionary for a cache, where a code indexes a C array, so codes are numbered from 0
  without a gap.
- **The claims' total, a code of its own.** `LTC_JP_S` totals the three benefit limbs as
  `claims(t)`, its `kind` defaulted to `None`. A default compiles as a keyword parameter
  the typing guard refuses, and `None` is no C integer, so the total is `claims(t, ALL)`,
  `ALL = 4`, and `net_cf` reads it. `LTC_JP_S` adds the three with an explicit `+`, left
  to right, and not with `sum`, and so does this model, in its order: one IEEE addition at
  a time, in either engine and on every Python, 3.11 among them. So no loop compensates
  it, as `Cancer_JP_SEC`'s does, and no test skips on 3.11. A test holds the total to
  `LTC_JP_S`'s by `float.hex` where one limb alone pays and where all three do, and the
  compile tests hold it there compiled.
- **The care-state survival, re-keyed.** `LTC_JP_S`'s `care_surv(s, t)`, the survival in
  the care state from a cohort's entry month `s` to `t`, is `care_surv(t, k)` here, the
  survival over the `k` months to `t`, the same partial product, factor for factor and in
  its order (USLIB-SEC-PLAN.md R15), so that `LTC_JP_S`'s `care_surv(s, t)` is
  `care_surv(t, t − s)`. Keyed by two months, its cache would hold 1,070 by 1,070 values a
  point, about 13.7 MB with their flags, where a cohort is carried 108 months at most;
  keyed by the months carried, it holds 1,071 by 109, about 1.4 MB.
- **The grades' cells, written inline.** `LTC_JP_S` reads each limb's incidence at the
  limb's grade, text, through `inc_rate(t, grade)` and `inc_rate_mth(t, grade)`, which
  read `prev_grade(t, grade)`, `grade_share(grade)` and `prev_param(name)`: cells of a
  text parameter, which compile with a dictionary for a cache. So each limb's cell,
  `inc_rate_w`, `inc_rate_l` and `inc_rate_n`, and the monthly rate beside it, is written
  inline in `inc_rate`'s operations and order, at the grade's share `Data` decodes, and the
  five engine cells stay, which no compiled cell calls, for a reader and for the comparison
  with `LTC_JP_S`.
- **One Python call kept.** No formula outside the reporting and engine cells calls a
  Python builtin outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and
  `range`, which Cython turns into C on C numbers, and the checks' `all` over a `range`,
  which it turns into a loop. One calls a module's function: `prev_rate` computes the
  logistic with Python's `math.exp`, as `LTC_JP_S` does, at the attained age it reads. The
  ages a frame reads are decided by `omega_age_max`, which `Data` cannot read, so a vector
  of `Data`'s by age would have to freeze them (USLIB-SEC-PLAN.md R16). The registry admits
  the call in `prev_rate` alone, by its dotted name, `"python_calls"`, wrapped in
  `float(...)` so that every local stays a C double, and a compile test reads the generated
  C to hold that no other formula reaches a module and none computes on a Python object.
  Every `int` is of a C integer, an element of an int64 vector or an int Reference. Each
  refusal of a cell a chain recurses through, and of the cells of a code, is one constant
  message, formatted in no cell (UKLIB-SEC-PLAN.md K12).
- **A power past the largest float.** Python's float power raises `OverflowError` past the
  largest float, where C's `pow` gives an infinity. Expense inflation calls Python's own
  power where its factor is infinite from a finite base, so that the compiled model raises
  the platform's message as modelx does (uslib's *Record — M22* form), rather than carry
  an infinity on; it takes an inflation rate far outside the product, which a test
  reaches. The logistic's `math.exp` is Python's own in both engines, and raises Python's
  `OverflowError` where its exponent passes 709.78, at `prev_rate`, as `LTC_JP_S`'s does: a
  slope of 16 a year on a point issued at 40, which `Data` accepts and a test reaches. Each
  raises at the cell that meets it. Every other power is a monthly rate, of mortality,
  lapse or recovery, whose base lies from 0 to 1.
- **One zero divisor, raised by name.** A compiled division by a C double raises Cython's
  `ZeroDivisionError: float division`, where Python's says `float division by zero`. The
  incidence's slope term divides by `1 − prev_G(x)`, the share of lives not certified at
  the grade, which is 0 where the grade's prevalence is 1: a ceiling of 1, which `Data`
  accepts, at a grade whose share is 1, where the logistic rounds to its ceiling, from age
  105 at a slope of 2 and at no age the shipped slope reaches. `LTC_JP_S` raises Python's
  message there, so `inc_rate` and the
  three limbs test the divisor first and raise that message by name, in both engines,
  which the refusal test holds compiled. No other divisor an input the model accepts can
  be 0: `prev_slope` divides by the ceiling, which `Data` holds above 0, and every other
  division is by a constant.
- **Reporting cells stay Python.** `model_point()`, the label accessors `policy_id()`,
  `sex()`, `annuity_test()`, `grade_lump()`, `grade_annuity()`, `grade_waiver()`,
  `prem_mode()` and `prem_period_type()`, and the two reports return a table row, text and
  DataFrames, for a reader, for `run_sec.py` and for the comparison with `LTC_JP_S`. No
  other cell calls them, so they cost the projection nothing. Each label returns text on
  every table `Data` accepts. `policy_id()`, the three grades and `prem_mode()` return
  `str` of their column, as `LTC_JP_S`'s do, on a column `Data` holds to text, and refuse
  nothing, so each compiles to a Python object, which `spec_sec.py` declares (*The sample
  and the spec*, below). `sex()`, `annuity_test()` and `prem_period_type()` validate
  their column, as `LTC_JP_S`'s do, on a column `Data` holds to its codes, and compile to
  `str`. The four checks compile to C, each a `bint`. The five engine cells, `prev_param`,
  `grade_share`, `prev_grade`, `inc_rate` and `inc_rate_mth`, compile with a dictionary
  for a cache, keyed by text: no compiled cell calls them.

The `Data` docstring lists its 37 vectors, arrays, extents and parameters, each with the
column or file it comes from. The six readers, the input directory, the prevalence's
checked parameters and the grade table's checked shares stay Python, returning DataFrames,
a path and the rows, and no `Projection` cell but `model_point()` and two engine cells,
`prev_param` and `grade_share`, reads them. Every other cell of `Projection`, 103 of its
119, returns a C `bint`, `long long` or `double`, and caches a single value, or a C array
the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,070 by `t`, of `double`, `long long` or `bint` | the 60 cells of `t` alone: every count and share, every rate, factor, premium and cash flow, the ledgers and the cohorts' counts, the policy clock, its years and attained ages, the checks' four monthly residuals, and the flag `is_active` |
| a C array of 1,070 by 5 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 1,071 by 109 | `care_surv(t, k)` |
| a C array of 109 by `z` | `ann_coh_init(z)` |
| one `bint`, `long long` or `double` | the 39 other cells without a parameter: the point's numbers, flags, shares and opening state, the ends of its frame, the monthly recovery and premium, the initial commission, and the four checks |
| a dictionary keyed by text | the five engine cells |
| a Python object, or `str` | the eleven reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary but the engine
cells'.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell
the run never calls compiles as a Python object. So `sample_sec.py` runs the two reports and
the four checks on every committed point, and then the cells no report reaches:
`model_point()` and the eight label accessors, which only a reader asks for; `point_id()`,
which only a refusal names; `care_dem(t)`, the rider's ledger as a count, whose share the
recursions read instead; the count at the timings no formula reads, in every month of the
frame and the month after it; and the five engine cells, in every month of cover, at the
three grades `LTC_JP_S` reads them at, and `prev_param` at the logistic's three names. It
runs the committed points alone: the export reads the CSVs of the directory the build is
made in, which in place is the product directory. The committed points leave branches
untaken: the rider's `min` binding, which a heavy lapse table and the rider's point's own
loading reach, T2's last two variants; the entry rate's cap at 1; a NaN through each bound;
a power past the largest float and the zero divisor, which the refusals reach; and the
contract's longest cover. That still types every cell, because every branch of a cell
returns the one type its others return, a count a float in every branch, `0.0` or `False`
outside cover, and on points that take those branches the compiled model computes modelx's
numbers (above). The sample also raises the recursion limit, which modelx raises and its
export does not (*What a compiled run needs*, below).

`spec_sec.py` sizes each C-array cache, by the names of the cells' parameters, and a
compiled cache raises `IndexError` for an argument outside it. So each size covers the
largest argument a cell is called with on a point the contract allows, in its frame and in
the month after it, `t = proj_len()`, which the roll-forward reads and the compile tests'
full sweep evaluates every monthly cell at; plus one because the index starts at 0, and no
more, but where two 2-D caches of one outer size share one inner width, and the care-state
survival's outer size, one more than `t`'s. The longest cover is a female point issued at
`issue_age_min`, 40, covered to the terminal age `omega_age_max`, 118: 948 months, 79
years.

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1,070 | 1,069. The longest cover issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, ends at 1,068 months, `t = 0 … 1,067`; the month after it, 1,068, has the roll-forward's residual, which reads the count carried into 1,069: `12 × (omega_age_max + 1 − issue_age_min) + future_horizon_mth + 2` |
| `t`, `timing`; `t`, `kind` | 1,070 by 5 | `t` as above, by the four kinds and their total, 5, and by the four timings, widened to 5: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them through one temporary, which gcc and clang refuse to share between two widths (USLIB-SEC-PLAN.md §7.2; UKLIB-SEC-PLAN.md §6.3, *Record — M8*). So the timing 4, inside the width, is a code the count refuses, in either engine |
| `z` | 109 | 108: an annuity cohort's months since its 介護年金支払基準日 at the valuation instant, 1 to `12 (annuity_max − 1)`, at most `12 (instalments_max − 1)`: `12 × (instalments_max − 1) + 1` |
| `t`, `k` | 1,071 by 109 | `k` as `z`, the months a cohort is carried to `t`, 0 to 108, the cohort taking its last instalment; and `t` as above and one more, 1,070, which no call reaches, so that the outer size is no other 2-D cache's: one inner width would widen the count's and the claims' caches to 109 a month each, about 1.4 MB a point apiece. Cython's unpickle code pools its temporaries by the outer size, so the survival gets its own |

`proj_len()` refuses an issue age below `issue_age_min`, a terminal age above
`omega_age_max` and an `annuity_max` above `instalments_max`, and `Data` a point issued
more than `future_horizon_mth` months ahead, so no report on a point the model projects
runs past these caches. Those three References and the horizon are the contract the sizes
are derived from; the assumption tables bound none, since each cell reads them through
`Data`'s arrays, sized from each file, which a compile test holds on tables running past
the contract's ages and years, and the prevalence, which `prev_rate` computes at every
age, bounds none either. Lower `issue_age_min`, raise `omega_age_max` or
`instalments_max`, or lengthen the horizon, and a report can run past the caches in the
compiled model alone: an argument past its size raises `IndexError`, naming nothing, where
modelx projects. Each needs the sizes derived again, as `spec_sec.py` derives them, and a
rebuild; a longer horizon, `t` raised to `12 × (omega_age_max + 1 − issue_age_min)` + the
horizon + 2.

The spec gives five return types, `policy_id()`'s, the three grades' and `prem_mode()`'s,
each a Python object. The run calls each label on text alone, so mx2cy would type it
`str`, and the compile tests let a label compile to `str` only where its own formula
refuses a column that is not text, read past `Data`'s checks, as `sex()`'s,
`annuity_test()`'s and `prem_period_type()`'s do: a label that returns its column as read
would raise `TypeError` compiled on a column it cannot hold (USLIB-SEC-PLAN.md §6.2). Each
of the five returns `str` of its column and refuses nothing, `Data` refusing a `policy_id`
that is not text, a grade off the scale and a premium mode but monthly, so each is declared
as every reporting cell that refuses nothing compiles.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `a` in `mort_rate_base()` or `y` in `lapse_rate()`, stays a Python
object, though the cell is typed; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of
mortality, of lapse and of recovery here, is a complex power, which gcc computes with
`cpow` rather than `pow`, and its last bits can differ from Python's; and gcc fuses a
multiply and an add where the target has the instruction, one rounding where Python rounds
twice, which would part an incidence or a count from modelx's in its last bits. The tool's
docstring has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the
measurements that put each there. With all four, every compiled value here agrees with
modelx bit for bit. The compile tests hold each directive in the module's first line, and
a static test holds the tool's line to the two and no other: `cdivision=True` would make
`//` on C integers truncate where Python floors, which only a full sweep would meet,
through a future point's `age(t)` and `policy_year(t)` before issue, and
`boundscheck=False` or `wraparound=False` would change what an `idx` outside the table
reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 2,297,848
bytes, the type's basic size, which holds every cell's cache: the care-state survival's
takes 1,400,868 bytes of it, values and flags, and the 60 caches of `t` 766,120. Deleting
it, `del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference
cycles, and only Python's cyclic collector frees it. That is why `run_sec.py --block`
collects after each release, in its frame pass and in its projections (*Run it*, above),
and a test runs the compiled runner on the committed points and finds no ItemSpace but the
base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no
limit raised. What it needs is stack. At the contract's longest cover, 948 months from
issue at 40 to the female terminal age, at ten instalments with every module on, issued
now or 120 months on, a cold `net_cf` in the last month runs the chains back to
`t_entry()`, one cell a month and 11 more in modelx, which a test holds. Compiled with gcc,
each head on a row and in a child of its own, `Data` read at the chain's foot, the annuity
ledger's share, `care_n_frac`, needs the most, between 200 and 208 KiB: it ran on a thread
of 208 KiB and not of 200; `net_cf`, the count at `BEF_NB` and the instalments falling due
need between 176 and 184, the cohort taking its last instalment between 160 and 168, and
every other head between 184 and 192, alike issued now or 120 months on. With `Data` read
first, `care_n_frac` needs between 192 and 200 KiB, the cohort taking its last between 160
and 168, and every other head between 176 and 184; and every head in one child, `Data`
read by the first, between 184 and 192. That leaves 1 MiB 4.9 times what the deepest
chain needs, where JPLIB-SEC-PLAN.md K15 asks for twice, so no chain is blocked by policy
year; at uklib's CI factors of 1.6 to 3.2 it would need 333 to 666 KiB there, which a
dispatched `cython_jp` run is to show. A test runs every chain head and both cohorts'
readers at the longest cover, issued now and 120 months on, in a thread of 1 MiB, the stack
Windows gives a program's main thread unless the program is linked for more, and again on
the main thread, which is where `run_sec.py --cython` runs. MSVC's frames may be larger
than gcc's, and the `cython_jp` CI job, which runs the test on Windows too, is the check on
them. The export recurses in Python instead: the same calls need a recursion limit of 1,925
there, and the reports and checks, which run in ascending `t`, need 243, so
`sample_sec.py` sets 8,000.

### What it refuses

The compiled model refuses what modelx refuses, with the same message, and nothing more.
modelx raises its `FormulaError`, which quotes the error; compiled, the error itself
propagates. A test holds the in-force suite's refusals to modelx's, compiled, message for
message, on a table labelled otherwise than by position: each malformed row of the table
and of the companion, each companion that does not hold the cohorts its point reads, each
assumption table a reader cannot read, each point the frame refuses, each Reference
refused off its domain, NaN and infinity among it, each opening ledger past the one it
nests in by more than half its check, the rider's ledger inside its wait, a point past its
cover, a read below the mortality table, the incidence dividing by zero, each power past
the largest float, and what the vectors cannot hold, in a cell typed `long long` or
`double` as in a Python one.

A message prints each Reference it refuses as `float()` of it, and each bound it names as
`int()` of it, as the compiled model holds them: so a rate written as an int,
`mort_be_factor` −1 say, prints −1.0 in both engines, and a bound written as a float,
40.0, prints 40, which a test holds for each Reference a refusal prints. Each int
Reference, the contract's `issue_age_min`, `issue_age_max`, `omega_age_max`,
`instalments_min` and `instalments_max`, the age gate `sub65_age`, the rider's wait
`dementia_wait_mths`, and `Data`'s `future_horizon_mth`, is a C `long long` compiled, and
a float set on one is truncated as it is set: `issue_age_min` 40.5 runs compiled as 40,
which admits an issue age of 40 that modelx refuses, and the horizon 12.5 runs as 12 and
−0.5 as 0, which modelx refuses as not a whole number of months. That changes which points
are refused, and never a number of a point both engines accept, since modelx accepts each
only whole, as the compiled model holds it. So set each as a whole number. One not finite
cannot be set compiled at all: NaN raises `ValueError` and an infinity `OverflowError` as
it is set, where modelx refuses it by name on every point (a test holds both, and holds its
list of these values to exactly those of an int Reference the refusal cases leave out). A
rate or a tolerance not finite is refused alike in both.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; a
  `policy_id` that is not text, as the table is read, its label returning `str` of the
  column; and, as since the in-force step, an issue age, an `annuity_max` or a duration
  that is not whole, or is `2**53` or more in size, which an int64 vector cannot hold whole
  and numpy would cast without a word, a code that names no sex, annuity test, premium mode
  or premium period, a grade off the scale or one the grade table gives no share for, and a
  flag other than True or False, or 0 or 1. A key written as a float, an age `65.0`, is
  read by its value, as `LTC_JP_S`'s lookups match it, and an assumption table's key
  `2**53` or more in size is refused, naming the file, the column and its lines.
- A key below the mortality table, by the one cell that reads it, naming the point, where
  `LTC_JP_S`'s lookup raised `KeyError`: `mort_table.csv has no rate at attained age 40`,
  from `mort_rate_base`, on a table that starts at 41. Above it no frame reads, the
  terminal age closing cover.
- The incidence dividing by zero, and each power past the largest float, expense
  inflation's and the logistic's `math.exp`, each with Python's message, by the cell that
  meets it (above).
- A timing or a kind no cell takes, by the cell, as `LTC_JP_S`'s are, each by one
  message: `invalid timing`, `invalid kind`.

An argument outside a cache raises `IndexError` in the compiled model alone: `net_cf(1070)`
or `net_cf(−1)`, and the count at `t = 1070`, which modelx answers with 0, the month being
outside the frame; `pols_if_at(t, 5)` and `claims(t, 5)`, which modelx refuses as a timing
and a kind it does not take; `ann_coh_init(109)` and `ann_coh_init(−1)`, which modelx
answers with 0, without a read; `care_surv` at a `k` of −1 or 109, or at a `t` of −1 or
1,071, or at any `k` above `t`, which modelx computes, a survival over no months being 1;
and `check_net_cf_resid(−1)` on any point, which modelx answers with 0.0, the residual as of
a month on the policy clock. An `idx` past the last row is refused in both, with an
`IndexError` at the first read of a vector, and `Projection[-1]` reads every vector at its
last element in both, so it is the table's last point, under that point's own `point_id()`;
the compiled refusal test holds both against modelx.

An annual mortality above 1 is not refused but capped, in both: `mort_rate` and
`mort_rate_care` cap the product at 1, the bound second, as `LTC_JP_S` does, and a compile
test holds the two engines equal at the contract's extremes, where the caps bind at the
terminal age. A NaN would stay NaN through the caps, the entry rate's cap, the loading's
floor, the rider's `min` and the nesting residual's `min`, in both: a cap is a comparison
that keeps the value unless the bound is smaller, and each of `LTC_JP_S`'s operands that
would lose a NaN is tested for it first. A test sends a NaN through each of them, and
through each check's residual at both ends of its range, on a build of its own, and finds
each value compiled what modelx computes, and each check failing on a NaN.

### Speed

`python tools/bench_sec_cy.py jplib/nursing_care` builds the model into a temporary
directory and times one block run on three engines: modelx, the export and the compiled
model. Each engine runs the committed table repeated, its annuity cohorts with it, in a
process of its own, as `run_sec.py --block` runs a block, each point projected and then
released. `net_cf` is `net_cf(t)` summed over the frame, the projection alone, as
`basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is the report
`run_sec.py` prints, which builds a DataFrame for each point. Each run of the tool takes
the fastest of three runs of each engine and loop. The tool was run on one build of the
model, `--build`, until three of its runs had every engine's run start below a 1-minute
load of 2, as the tool reports it; each time below is the median of those three, with the
range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,003 | 1.46 ms (1.43–1.47) | 2.38 ms (2.30–2.44) | 103 MB |
| export | 621 | 27.3 ms (27.1–30.0) | 29.9 ms (28.2–30.4) | 103 MB |
| modelx | 138 | 1,030 ms (968–1,050) | 1,070 ms (1,050–1,150) | 289–298 MB |

On `net_cf` the compiled model runs 18.7 times its export (18.5 to 20.5 over the three), and
on `result_cf`, where reading the report's columns and building the DataFrame take nearly
two-fifths of its time, 12.6 times (11.9 to 13.0); it runs 703 times modelx on `net_cf` (675
to 718) and 450 on `result_cf` (450 to 473). The committed frames average 600 months, 13,798
over the 23 points: a month costs about 1.7 ms in modelx and 2.4 µs compiled. Each month
carries the active share and the four ledgers' shares, the waiver's, the lump sum's, the
annuity's and the rider's, with their entrants and terminations, the issued cohort's share
and its lapses, and the annuity cohorts in payment, each on its care-state survival, up to
108 months of it, in an ItemSpace of 2.30 MB, which is allocated and cleared, then freed, in
turn. The release keeps a block flat: the compiled model's peak grew by less than 0.1 MB
over its 6,003 points in every run, where modelx's grew by 186 to 195 MB over its 138.
Reading the six files and building every `Data` vector and array for those points took 0.26
to 0.31 s, and asking each of the compiled block's 6,003 points for its frame, the runner's
first pass, 0.39 to 0.71 s, each point's `proj_len()` checking the References, its contract,
its cohorts and its ledgers. Every engine, loop and run summed `net_cf` over a copy of the
table to the same 10,013,263.343, to 1e-9 relative.

Measured on 2026-12-13 on a machine with no other work running: 4 CPUs (an Intel Xeon at
2.30 GHz), the engines' runs starting at a 1-minute load between 0.61 and 1.19; Linux,
Python 3.13.18 and gcc 13.3.0, with modelx 0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy
2.5.3 and pandas 3.0.5, on one build of the model, `--build`.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`LTC_JP_S`'s eight points, every cell `LTC_JP_S` caches agrees with this model's at the
same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so every
golden of `tests/test_nursing_care_jp.py` holds here with no number copied. It also holds
the family's other rules: every frame opens at `t = 0`, `pols_if` is the `BEF_DECR`
count, new business enters once, and nothing happens before issue.

`tests/test_nursing_care_jp_sec.py` holds the rest:

- **The splice**: each S point and its variants, restated in force at months that straddle
  the product's events — the first months, the rider's wait, the 不担保期間's end and the
  anniversary, the month-0 cohort's second instalment, the selective-lapse ratio crossing
  the loading's reference, age 65 and the lapse years, the first termination and the
  window full, the care-state mortality's cap binding and the last months — continues its
  S projection from there, in every cell, with recovery, the loading and the rider
  switched on everywhere but the last variant and expense inflation at 0. The variants are
  the F40 point at ten instalments with every module on, two instalments, the rider inside
  the 不担保期間, the state test without the company-basis limb, a 要支援 threshold, the
  rider's `min` binding on a heavy lapse table, and the rider's `min` binding through the
  rider's point's own loading of 5, every other input shipped.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover, and no cell a chain recurses
  through formats a refusal, whose code a compiled frame would hold at every level of the
  chain, or holds any other text.
- **The count algebra**: the roll-forwards, `result_pols` against S's, the count scaled
  with every module on scaling every flow and moving no per-policy value, bit for bit, the
  ledgers and the cohorts among them, and the checks closing on ten million policies.
- **Validation**: each malformed model point table, companion or assumption table refused
  by name, each range accepted at its edge and refused one float past it, each key held
  below `2**53` and refused at it, a key written as a float read as `LTC_JP_S` reads it,
  and each table read the same with its rows in any order; each bound of the contract
  refusing the value just past it, the terminal age among them; each Reference refused
  outside its domain, NaN and infinity among it, and each whole one refused at a fraction;
  each opening ledger past the one it nests in by more than half what its check allows
  refused, and one at the edge projecting and closing its check in every month; each check
  failing a residual that is NaN; every state `LTC_JP_S` reaches accepted in force, on its
  own inputs, the splice's, the heavy lapse table and four sets that take its first defect
  past the cohorts and below 0, but the three states that defect leaves no life in, each
  refused by name; and the lives left at the frame's end at a `mort_be_factor` of 0 and of
  0.5 `LTC_JP_S`'s.
- **Regeneration**: the committed table and its companion are what the generator makes of
  `LTC_JP_S` today.
- **History**: each opening column read and not recomputed, read from S under References
  of its own and asserted by value, and worked by hand where it departs from what the
  References give: the active and waived shares, the lump sum paid, the annuity ledger and
  each cohort, terminating at `t = 12 (n_A − 1) − z`, the oldest at `t = 0`, `z = 1` at its
  last instalment, and the window full; the rider's ledger; and the lapsed share and the
  cohort's share.
- The policy clock under the waits and renewal commission; the claims' total in
  `LTC_JP_S`'s order; the mortality caps binding in both models, the entry rate's cap and a
  NaN that reaches a bound staying NaN; the values outside cover; the block; an in-force
  extract without the generator's columns; the runner; the docstrings; and what the
  default run's core of the splice grid reaches.
- **The C step's representation**, in modelx: `claims(t, ALL)` is `LTC_JP_S`'s explicit `+`
  of its three limbs by its bits, where one limb alone pays and where all three do, and
  `care_surv(t, t − s)` its `care_surv(s, t)`, by its bits, on every twin; every value each
  text column can hold decodes as `LTC_JP_S` reads it, each sex's rows of the mortality
  table and each grade's share among them; each padded array holds NaN where no file does,
  and nothing else, and its readers read inside it alone, to the last key and past it; the
  mortality array is held from the table's first age, so that on a table moved whole by
  `2**40` it is the shipped array and the first point is refused by name; the prevalence is
  `LTC_JP_S`'s logistic, by its bits, at every age a committed frame reads and past the
  frame, and under a terminal age of 120 and a slope of 10 every value is `LTC_JP_S`'s,
  where a slope of 16 raises Python's `OverflowError` at `prev_rate`, as `LTC_JP_S`'s does;
  each `Data` vector is the int64 or float64, of the shape and from the column or file, the
  `Data` docstring's table states, each code the value the `Projection` docstring's *Codes*
  states, and each parameterless cell returns a Python number; `spec_sec.py`'s sizes and
  `sample_sec.py`'s recursion limit are what their comments derive; the runner rebuilds in
  place exactly when a source is newer than its build; the incidence raises Python's
  message where it divides by zero; and a label the vectors cannot hold and a code no cell
  takes are refused.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid, on the two variants where the
  rider's `min` binds, at the contract's longest cover and oldest ages, where each bound
  binds, at the edges of the References' domains and below the shipped `mort_be_factor`,
  where the frame leaves lives at its end, on the history tests' rows under their own
  References, on keys written as floats, on assumption tables longer than the contract, and
  where the prevalence is read past the shipped settings and past the frame, bit for bit on
  x86-64; `Data`'s mortality array, on a table moved whole by `2**40`, is modelx's, the
  shipped array; the cohorts' loops, the lapse table and the claims' total hold at their
  edges; each 2-D cache is unpickled through a temporary of its own shape; only `prev_rate`
  reaches a module, calling `math.exp` as `float(...)` of it, and no formula computes on a
  Python object; every check fails a residual that is not a number as in modelx, and on a
  build of its own a NaN sent to each bound and residual stays NaN; it reads and refuses
  every state modelx does, and refuses what modelx refuses, message for message, every
  refusal of the in-force suite among them, raises `IndexError` past its caches and past
  the table's last row, and holds or raises as an int Reference it cannot hold is set; the
  deepest cold call of every chain and of the cohorts' readers at the longest cover runs on
  a stack of 1 MiB and on the main thread; a Reference set late clears no cache; and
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
