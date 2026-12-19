# In-Force Implementation Notes

**Status:** Draft, 2026-11-30. `Medical_JP_SEC` is [`Medical_JP_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of their cover, and policies to be written in the ten
years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The
product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`:
the same formulas compile under modelx-cython, from `sample_sec.py` and `spec_sec.py` beside
the model (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Medical_JP_S` on another time axis, and it reads `Medical_JP_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are sourced, and every
> quantitative assumption is a **[std]** standardization, the mortality table a documented
> proxy for 第三分野標準生命表2018 and the incidence and length-of-stay tables
> constructions on 患者調査 statistics. Replace them with company data before drawing any
> conclusion from the numbers.

## Run it

```bash
python products/medical/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/medical/run_sec.py 10         # point 10: the anchor cell in force 60 months
python products/medical/run_sec.py --block    # every model point, summed row by row
python products/medical/run_sec.py 10 --cython # point 10 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute and
three quarters, and again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is
newer than the build, and says so on stderr. Nothing the build leaves there is committed,
and `.gitignore` covers it.

The first prints the twelve rows `run.py` prints for `Medical_JP_S`'s point 1, with the
policy counts and the benefit-day ledgers behind them. Three lines to the same thing for
point 10:

```python
import modelx as mx
model = mx.read_model("products/medical/Medical_JP_SEC")
model.Projection[9].result_cf()      # point 10, the table's tenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `Medical_JP_S`'s takes a `point_id`: `Projection[9]` is point 10, and its
`point_id()` says so. `result_cf()` has `Medical_JP_S`'s columns — `pols_if`, `premiums`,
`claims_hosp`, `claims_surgery`, `claims_advanced`, `claims_lump`, `claims_lapse`,
`expenses`, `claim_expenses`, `commissions` and `net_cf` — with one row per month from the
valuation date, `t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on
the same rows: `Medical_JP_S`'s columns, with `pols_new_biz`, the policies issued in the
month, second. `result_days()` is `Medical_JP_S`'s too: the days per hospitalization and
the ledgers, per surviving policy.

For a point in force the runner prints, beside its frame, the ledgers it opens with: the
days spent against each limb's 通算 limit, the 先進医療 reimbursements paid, the 入院一時金
payments made, each rider's marked when it is exhausted, and the share waived.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "iryo hoken", the chassis "shushin" and
"teiki", and amounts are in JPY.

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
  1`, the lapse table's key, and `age(t) = issue_age() + duration_mth(t) // 12`, the attained
  満年齢, which keys the mortality table and the 受療率 and length-of-stay bands.
  `end_mth()` is `Medical_JP_S`'s frame from issue on that clock, the policy month cover
  ends at: the terminal age of the point's sex on the 終身 (*shūshin*) chassis, the final
  ten-year renewal on the 定期 (*teiki*) one. `BasicTerm_SE` reaches the same numbers by
  adding one a month, a recursion as long as the frame; the closed form needs no such chain
  of calls.

Point 10 is the anchor cell in force 60 months. At `t = 0` it is in policy year 6, at
attained age 45, and its frame has 864 rows, `t = 0 … 863`; `Medical_JP_S` projects the
same months as its rows 60 to 923. Point 17 is the waiver point to be issued 13 months
after the valuation date: `duration_mth(0) = −13`, it is on the books from
`t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 577 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age; the 受療率 and length-of-stay bands at the attained age; the lapse table by policy year; the 65歳払済 premium end, where the premiums stop, the surrender value starts and the 特定三疾病 waiver's incidence closes; renewal commission from the second policy year; the end of cover, at the terminal age or the 定期 point's final expiry | expense inflation, `expense_maint_pp(t) = 250 × 1.01^(t // 12)` |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in valuation-date yen, for every point alike. Acquisition,
¥20,000 per policy issued, and the initial commission, 1.5 times the annualized premium,
are charged in the issue month and not inflated, as in `basiclife/BasicTerm_SE`.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
points = range(len(model.Data.model_point_table()))
frames = [model.Projection[i].result_cf() for i in points]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Medical_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `Medical_JP_S` charges acquisition and the initial commission on the count
in force at `t = 0`, which on such a point is the count issued, so the two agree at any
count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Medical_JP_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and
nine columns of opening state, each a scalar; there is no companion, since `Medical_JP_S`
resolves a hospitalization in full in the month it starts, so no stay straddles the
valuation date. Each is measured at the **valuation instant**, the start of month 0, before
any month-0 event: what `Medical_JP_S` carries into the month the point is valued at. An
event that falls at the valuation date itself is month 0's, the projection's first, made at
the References and the tables of the valuation date, as it is on a policy issued then, and
is not history (USLIB-SEC-PLAN.md D6, precised at its M7): on the 65歳払済 point valued in
its 240th policy month, the premium end falls at `t = 0`. Each column is what the policy has
had, never re-derived from a Reference or a table, which is an assumption from the
valuation date on, so that an assumption changed there reaches back over no month already
run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Meaning |
|---|---|---|
| `policy_count` | policies, not necessarily whole | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `lapse_cum_init` | a share of the policies issued, 0 to 1 | the issued cohort's lapses since issue, `Medical_JP_S`'s `lapse_cum`, which the selective-lapse loading on incidence compares with `sel_lapse_ref` |
| `cohort_frac_init` | a share of the policies issued, 0 to 1 | the share of the issued cohort still in force, `Medical_JP_S`'s count on its one policy issued, from which the lapsed share goes on; 1 on a point not yet in force |
| `agg_days_dis_init`, `agg_days_acc_init` | days per surviving policy, 0 to the point's `limit_agg` | the days spent against the 疾病 (*shippei*, sickness) and 災害 (*saigai*, accident) limbs' 通算 (*tsūsan*, aggregate) limits, every spell begun before month 0 counted in full |
| `adv_paid_init` | yen per surviving policy, 0 or more | the 先進医療 (*senshin iryō*, advanced medicine) reimbursements paid toward the lifetime cap; 0 without the rider |
| `adv_exhausted_init` | 0 or 1 | whether the 先進医療 rider was exhausted before the valuation date, its reimbursements having reached the cap; 0 without the rider |
| `lump_count_init` | payments per surviving policy, 0 or more | the 入院一時金 (*nyūin ichijikin*, hospitalization lump sum) payments made toward their 通算 count; 0 without the rider |
| `lump_exhausted_init` | 0 or 1 | whether the 入院一時金 count was used up before the valuation date; 0 without the rider |
| `waived_init` | a share of the policies in force, 0 to 1 | the share on 保険料払込免除 (*hokenryō haraikomi menjo*, premium waiver), by the 特定三疾病 特則 or by the base contract's disability waiver, which `Medical_JP_S` gives no incidence |

A value standing for an event is carried with a flag beside it (UKLIB-SEC-PLAN.md §6.2,
*Record — M3*): read off the ledger alone, a rider exhausted before the valuation date would
reopen under a cap or a count limit raised at it, where `Medical_JP_S`'s room, `max(0, cap −
V)`, reads room again. An expected-value ledger reaches its cap only where a month's
frequency is 1, `adv_freq` at the 12 a year `proj_len()` allows, and otherwise approaches
it and never reaches it, so no `Medical_JP_S` run at the shipped frequency sets the 先進医療
flag; the 入院一時金 count reaches its limit exactly, once the room left is less than a
month's incidence. Two ledgers both at the point's `limit_agg` are a state the contract
ends: cover ceases when both limbs are exhausted [S9], and the model reads it as
`Medical_JP_S`'s timing reads it, month 0 the last month of cover and the policies leaving
at its close. [S9], read strictly, would end cover a month earlier: the contract is
extinguished when the second limit is reached, which under S's spell convention is by a stay
begun in month −1, so that at the valuation instant the contract would be gone and month 0's
premium and surgery not due. The model keeps S's month, as the technical notes' step 5
does, accepting a distortion confined to the termination's boundary, because the twin
identity and the splice compare the two models month by month. One limb at its limit ends
nothing, [S9] needing both.

The model reads every column but six, `policy_id`, `issue_date` and the four that record
where the generator took each shipped row from, `row_kind`, `source_policy_id`, `source_mth`
and `source_refs`: no cell or check reads them, and an administration extract need not carry
the generator's four. `run_sec.py`'s report reads the first three of those where the table
has `row_kind`, to name the row of `Medical_JP_S`'s table each point was taken from, and
leaves that out where the table has none; a table with `row_kind` but without either of the
other two meets `KeyError` there. It does not read `source_refs`, the References a row was
read from `Medical_JP_S` under, nor `issue_date`, the calendar date `Medical_JP_S`'s table
carries for its reader. The report names each point by its `policy_id`, and meets
`KeyError` on a table without the column.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the columns a formula or a check reads,
`point_id` among them; a `point_id` twice; a count that is not a number, zero or more; a
`duration_mth` that is not a whole number of months below `2**53` in size, or that issues a
policy more than `future_horizon_mth` months after the valuation date; a flag, `min_days_5`,
`adv_rider`, `lump_rider`, `tokusoku_3dis`, `waiver_3dis` or `surg_after_limit`, that is not
True or False, or 0 or 1, since `Medical_JP_S` reads each with `bool`, and `bool` of a blank
or of the text "False" is True; a chassis, a sex, a premium period or a premium mode it does
not know; an issue age that is not a finite number below `2**53` in size; a
per-hospitalization limit other than 60 or 120 days, or a daily amount other than ¥3,000,
¥5,000, ¥8,000, ¥10,000, ¥12,000 or ¥15,000, the contract's menus (`product-spec.md`), held
as a code is to its set; an aggregate limit or a premium that is not a number above 0, or a
surgery multiple that is not a number, zero or more; a share outside 0 to 1, a day ledger
outside 0 to the point's `limit_agg`, a rider's ledger that is not a number, zero or more,
and a flag that is not 0 or 1; a point not yet in force with any state but its issue values,
nothing lapsed, the whole cohort in force and every ledger, flag and share 0; and a rider's
ledger or flag other than 0 on a point without the rider. `Data` also checks each assumption
table before a value of it is read: each key whole, below `2**53` in size and unique, the
mortality table's ages running one row an age from its first to each sex's terminal age,
every rate a number in its range, and each length-of-stay band's probabilities summing to 1
within `los_prob_tol`, `1e-12`. Each of its two References is refused by name where it is
not a finite number, which every point reads alike: `future_horizon_mth`, which at NaN or
infinity would admit a policy issued any time and at minus infinity break its own message,
and `los_prob_tol`, which at infinity would pass any band and at NaN or minus infinity fail
every one; and the horizon where it is not a whole number of months, which the compiled
model would cut as it is set.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point, a bound of the contract that is not a finite number, `issue_age_min`,
  `issue_age_max` or `omega_age_max`: no comparison with NaN holds, so at NaN a bound
  bounds nothing, and at an infinity it bounds nothing or its message's `int()` raises
  `OverflowError` in the message's place (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of
  M10, M4 and Term's pool*);
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 20 to 80; a terminal age of the point's sex above `omega_age_max`, 118;
  an aggregate limit other than `limit_agg_short` or `limit_agg_long`, 1,000 or 1,095 days,
  each of the two first refused by name unless it is a whole number of days, 1 or more; on
  a 定期 point, a `teiki_expiry_age` above `omega_age_max + 1`, 119, and an issue age that
  leaves no complete renewal term before it, above 70 as shipped; and a 65歳払済 point
  issued at or above `prem_period_end_age`, which pays no premium. So no frame on either
  chassis runs past age `omega_age_max + 1`, the 終身 point's to its terminal age and the
  定期 point's to its final expiry: from an issue age of `issue_age_min` or more, at most
  1,188 months, the contract's longest cover, which the compiled model's `t` cache is sized
  from. The 定期 bound is `omega_age_max + 1` and not the contract's 80, so that
  `teiki_expiry_age` stays a parameter the projection computes with, which a sensitivity can
  move within the mortality basis, under the one bound that sizes every frame.
  `Medical_JP_S` projects an issue age of 85, an aggregate limit of 30 days and a 定期
  expiry of 200, and refuses the last two of the contract's points deep in a formula, naming
  no point. T2 moves the two aggregate limits to 5 and 30 for its variants whose rooms bind
  from issue;
- a `teiki_expiry_age`, `teiki_renewal_term` or `prem_period_end_age` that is not a whole
  number of years, the second 1 or more: the projection computes with them, and a value not
  whole would move a frame or a premium end without a word;
- a point whose cover ended at or before the valuation date;
- a Reference outside its domain, on the points that read it: `mort_be_factor`,
  `sel_lapse_lambda` and the surgery frequencies, finite and zero or more; the age basis
  offset, the two limbs' shares, `sel_lapse_ref` and, on a 特則 point, `share_3dis`, from 0
  to 1, the limbs' shares summing to 1 within `limb_split_tol`; on a 先進医療 point, the
  frequency from 0 to 12, so that a month's frequency is at most 1 and the reimbursements
  never pass the room left, and the severity, the top-up's rate and cap and the lifetime
  cap, finite and zero or more; on a 入院一時金 point, the lump sum and the count limit,
  finite and zero or more; on a waiver point, `waiver_inc_mult` from 0 to 12, so that the
  monthly incidence is a probability; and on a 65歳払済 point, `cv_mult_short_pay`, finite
  and zero or more; and on every point the three tolerances, `limb_split_tol`,
  `roll_fwd_tol` and `cash_tol`, each a finite number: at infinity the limbs' sum test and
  every check would pass whatever they compare, and at NaN or minus infinity fail whatever
  they compare. A cap that bounds a `min` second, the top-up's, the lifetime cap and the
  count limit, would lose a NaN there without a word, `min(x, nan)` being `x`, and an
  infinity would bound nothing;
- a rider's Reference that every point reads, not a finite number, on every point, before
  its range above: `adv_sev`, `adv_topup_rate`, `adv_topup_cap` and `adv_cap`, which a
  point without the 先進医療 rider reads in its reimbursement, times a frequency of 0, and
  in its ledger's residual; and `lump_amount` and `lump_max_count`, which a point without
  the 入院一時金 rider reads in its claim, times a count of 0, and in its count's residual.
  NaN or an infinity times 0 is NaN, and a cap of NaN or of minus infinity fails the
  ledger's check, so each made a point the frame accepted project NaN or fail a check
  (JPLIB-SEC-PLAN.md §4, *Settled by WholeLife's E step*; M10's review). A point without a
  module reads none of its other References;
- a loading under which a month's incidence on a limb could pass 1: the incidence table's
  largest rate, `Data.inc_rate_max()`, loaded at a lapse ratio of 1, `1 +
  sel_lapse_lambda (1 − sel_lapse_ref)`, a twelfth of it a month, times the larger limb's
  share, must be 1 or less. A day ledger steps by `i s min(d_pay, room)`, which stays within
  its room while `i s` is 1 or less; past it, at `sel_lapse_lambda` 50, the 疾病 ledger of
  the row read at 600 under a loading of 3 reaches 1,097.17 days against 1,095. At the
  shipped tables and limbs the largest loading admitted is 24.021160741192464;
- a rider's opening ledger past its cap: `adv_paid_init` above `adv_cap`, or
  `lump_count_init` above `lump_max_count`, each a product-wide Reference.

Every other Reference every point reads stays accepted at NaN and at either infinity, and
shows where it reaches a number. The three expenses and the two commission rates reach the
cash flow statement in every month of cover, the acquisition expense and the initial
commission times a count issued of 0 on a point in force, so that its residual is NaN and
`check_net_cf` fails on every committed point; the expense inflation reaches no month
before the valuation date's first anniversary, NaN or an infinity to the power 0 being 1,
so the two points whose frames end before it, 14 and 16, change no number, and every other
fails the same check. A test holds each value so on every committed point.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`Medical_JP_S` and its table by `tests/jp_sec_support.py`, from the `Medical_JP_SEC` entry
in its `SEC_SPECS`, and the tests regenerate it and compare, so an edit to a `Medical_JP_S`
row reaches it or fails the suite. In the source repository,
`python tools/gen_sec_points.py Medical_JP_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `Medical_JP_S`'s worked example, both chassis, both limits of each kind, the floor, both riders, the 特則, the waiver and the 65歳払済 point |
| 10 | derived | S point 1 at S month 60 | the anchor cell five years in: its lapsed share, 0.2852, past the loading's reference, its ledgers under way |
| 11 | derived | S point 3 at S month 120 | the 120-day limit, the floor and the 入院一時金 rider, its count under way |
| 12 | derived | S point 7 at S month 60 | the waiver point, 2.6% of its policies waived |
| 13 | derived | S point 4 at S month 240 | the 65歳払済 point at its premium end: no premium, a surrender value of ¥50,000 from `t = 0`, the waiver closed, the 特則 elected |
| 14 | derived | S point 6 at S month 479 | the 定期 point in its last covered month: a one-row frame, its survivors maturing |
| 15 | derived | S point 9 at S month 180 | the point issued at 20, its stay band moving to the 35–64 row at `t = 0` |
| 16 | derived | S point 1 at S month 912 | the anchor cell at its mortality cap: every policy dies in month 0 |
| 17 | future | S point 7, 13 months on | to be issued at `t = 13` |
| 18 | derived, under `s_dis` 0, `s_acc` 1 and `sel_lapse_lambda` 3 | S point 3 at S month 590 | its 災害 ledger 1,093.79 days, its room binding in every month in force; its 疾病 ledger 0 |
| 19 | derived, under `adv_freq` 12 | S point 1 at S month 133 | its 先進医療 ledger ¥19,950,000, its room of ¥50,000 binding in every month in force |
| 20 | derived, under `lump_max_count` 2 | S point 3 at S month 200 | its 入院一時金 count used up at S month 189, and flagged |
| 21 | derived, under `sel_lapse_lambda` 3 | S point 3 at S month 600 | its 疾病 ledger 1,086.66 days, its room binding in every month in force |
| 22 | derived, under `s_dis` and `s_acc` 0.5 and `sel_lapse_lambda` 20 | S point 3 at S month 450 | both ledgers 1,094.89 days, both rooms binding in every month in force; its count used up and flagged |

A derived row's `policy_count` is the count `Medical_JP_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection
from there: point 10 opens with 0.710016 policies, 71.0% of the cohort, 3.2596 days spent
against its 疾病 limit and 0.2834 against its 災害 limit, and ¥300 of 先進医療
reimbursements. Its `policy_id` is the S row's with the month appended, `MED-JP-0001-M60`,
and a future row's carries the months to issue, `MED-JP-0007-F13`. Row `t` of a generated
point is month `t + source_mth` of its S point.

At the shipped References no ledger binds on rows 10 to 17, so a ledger lost at the
valuation date would move no cash flow there. Rows 18 to 22 are read from `Medical_JP_S`
under References of their own, which `source_refs` records, each at a month where its path
binds, so that the model's fingerprint, which projects the committed rows at the shipped
References, holds every path on which a ledger decides the benefit: the 災害 room, the
先進医療 room, a count used up and flagged, the 疾病 room, and both rooms (UKLIB-SEC-PLAN.md
§6.2, *Record — M3*). Projected at the shipped References, each is a policy whose history
ran under another assumption, and each room, once binding, binds in every month after.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`Medical_JP_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`, each an int
code named as `Medical_JP_S`'s text (*The compiled model*):

- `BEF_NB`, 0, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and after it the
  survivors of month `t − 1`'s deaths, lapses and benefit-driven terminations; 0 carried
  into `t = proj_len()`, the survivors of the last month leaving by maturity, as
  `Medical_JP_S`'s `pols_if(proj_len())` is 0;
- `BEF_DECR`, 1, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, 2, after the month's deaths, before its lapses;
- `AFT_DECR`, 3, the end of the month, after the deaths, the lapses and the terminations, 0
  in the last month of cover, whose survivors mature.

Any other timing raises. The survivors carried into month `t` are those of month `t − 1`'s
`BEF_DECR` count, which `BEF_NB` forms itself, and takes through the three decrements in
one product, in `Medical_JP_S`'s order: the same products, so the same numbers, and the
chain of calls from month `t` back to `t_entry()` is one cell a month, where
`Medical_JP_S`'s `pols_if` chain runs three. The share of the issued cohort in force,
`cohort_frac(t)`, is a chain of its own beside it, one cell a month too: `Medical_JP_S`'s
count recursion on its one policy issued, opening from `cohort_frac_init`. The lapsed share
`lapse_cum(t)` adds each month the share's own lapses, `l(t)(1 − q(t)) w(t)` on
`cohort_frac`, where `Medical_JP_S` divides the month's lapses by its count at issue, as
`Term_UK_SEC` carries its lapse ratio. Neither holds a count, so a count scaled moves none of
them, nor the incidence their loading loads. The day ledgers, the 先進医療 ledger, the
入院一時金 count and the waived share each open at `t_entry()` from their columns, 0 on a
point issued at or after the valuation date, and run one cell a month. On a model just read,
a cold `net_cf` in the last month runs 12 cells deeper than one a month, the count's chain
and the cohort's share 6, the lapsed share 5, each day ledger 7, the 入院一時金 count 9, the
waived share 4 and the 先進医療 ledger 3, at the longest cover of each chassis, issued at
20, now and 120 months on, with every rider, 特則 and switch on; `Medical_JP_S`'s runs 3,568
deep on its 1,188 months.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB)
    = pols_death(t) + pols_lapse(t) + pols_term(t) + pols_maturity(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Medical_JP_S`'s own frame from
issue on the policy clock, and outside it, before issue and from the end of cover on, every
flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have: the rates, the bands, the days per
hospitalization, the riders' payments, the waiver's incidence and the surrender value are
zero outside cover, before any table or rate is read.

## Departures from Medical_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read at an age or a policy year derived from `t` derives it from the policy clock, and each
recursion opens at `t_entry()` from the opening state. Seventeen cells are new with running
in force, and six more with compiling, `point_id`, `sex_code`, `is_teiki`, `is_short_pay`,
`inc_band_index` and `los_band_index`; two of `Medical_JP_S`'s are gone with compiling,
`los_days` and `los_probs`, whose tuples `Data`'s stay arrays replace (*The compiled
model*). The twin identity compares every cell the two share on the twins of
`Medical_JP_S`'s points, and reaches those two through the four stay sums that read them;
any other cell of `Medical_JP_S`'s that this model lacked would fail it.

| Cells | `Medical_JP_S` | `Medical_JP_SEC` | Why |
|---|---|---|---|
| `age`, `policy_year`; `duration_mth_init`, `duration_mth`, new | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `t_entry`, `is_active`, new | `12 (ω − x + 1)` on 終身, `12 (expiry − x)` on 定期, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, a menu or computation Reference not whole, a 定期 expiry past `omega_age_max + 1`, past cover, on a Reference outside its domain, on a rider's Reference every point reads that is not finite, on a loading that would take a day ledger past its limit and on a rider's ledger past its cap | The frame starts at the valuation date, and no frame outruns the contract's longest cover |
| `expiry_age`, `omega_age` | `expiry_age` raises on 終身 and on a 定期 point with no renewal term; `omega_age` the table's last age | `expiry_age` the end of cover's age on either chassis, a float; the 定期 refusal in `proj_len()`, by name; `omega_age` read off the checked table | A refusal names its point, and sits where no chain recurses |
| `prem_end_month` | `min(12 (65 − x), proj_len())`, an int, raising on a 65歳払済 point issued at 65 or more | `min(12 (prem_period_end_age − x), end_mth())`, a float; the refusal in `proj_len()`, by name | `prem_period_end_age` is a float the projection computes with, held to whole years by `proj_len()`; the frame's end is the policy month cover ends at |
| `pols_if`, `pols_if_at`, `pols_if_init`; `policy_count`, `pols_new_biz`, new | a recursion through `"AFT_DECR"`, three cells a month, from the column's 1.0 at `t = 0` | `BEF_DECR`, one cell a month from `t_entry()`; `pols_if_init()` is 0 unless in force; `BEF_NB` added | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `lapse_cum`; `cohort_frac`, `lapse_cum_init`, `cohort_frac_init`, new | `lapse_cum(t − 1) + pols_lapse(t − 1) / pols_if_init()`, from 0 at `t = 0` | `lapse_cum(t − 1) + l(t − 1)(1 − q)(w)`, `l` the cohort's share in force, a count-free chain from `cohort_frac_init`; from `lapse_cum_init` at `t_entry()` | The loading reads the lapses of the cohort *issued*, which a point counted from its valuation date would otherwise read as whole; the chains hold no count |
| `sel_lapse_factor`, `room_dis`, `room_acc`, the five checks' residuals with an overflow term | `max(0.0, …)` | `max(…, 0.0)`, value first | A NaN stays NaN, and fails the check it reaches; the two agree in value, a zero's sign apart |
| `agg_days_dis`, `agg_days_acc`, `adv_paid`, `lump_count`, `waived`; their `_init` cells, new | from 0 at `t = 0` | from the column at `t_entry()` | The ledgers and the waived share carried in (K14) |
| `adv_pay_pp`, `lump_claims_pp`; `adv_exhausted_init`, `lump_exhausted_init`, new | the room against today's cap or count limit | 0 once the rider was exhausted before the valuation date, whatever today's cap; 0 outside cover | An exhausted rider stays closed under a cap raised at the valuation date |
| `premiums`, `cv_pp`, `waiver_inc_mth` | `t >= prem_end_month()` | `duration_mth(t) >= prem_end_month()`; 0 outside cover | The premium end is a policy month |
| `pols_maturity` | at `t == proj_len() − 1` | at `duration_mth(t) == end_mth() − 1`, in cover | The last month of cover is a policy month |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_if(t)` at `t = 0`; renewal from `t ≥ 12` | on `pols_new_biz(t)`; renewal from `duration_mth(t) ≥ 12` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `mort_rate_at_age`, `inc_band`, `los_band`, `lapse_rate` | the tables read as they stand | each table checked by `Data` before a value of it is read; a read below the mortality, incidence or stay table refused naming the point and the age | A blank rate is NaN, an infinite one certain death under the cap, a key gapped or repeated a `KeyError` only where a projection reaches it, a band's probabilities off 1 stays scaled without a word |
| `mort_rate_base`, `lapse_rate`, `inc_band`, `inc_rate_base`, `inc_rate`, `los_band`, `d_raw`, `d_pay_capped`, `d_ben_capped`, `d_ben_raw`, `term_rate`, `surg_ih_eff`, `pols_*`, `pols_payer`, `claims`, `claim_expenses` | unguarded: no `Medical_JP_S` frame has a month outside cover | zero outside cover, before any table or rate is read | Before issue `Medical_JP_S`'s lapse lookup raises `KeyError` at policy year 0, and its age reads fall below its tables |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_agg_days_resid`, `check_day_limits_resid` | read at every `t` of the frame | 0 outside cover | No incidence or stay is read before issue |
| `Data.inc_rate_max`, new | — | the incidence table's largest rate, as `inc_rate_base` computes it | The loading's bound in `proj_len()` |
| `check_pols_roll_fwd`, `check_net_cf` | `roll_fwd_tol` and `cash_tol` absolute | the same times `max(policy_count(), 1)` | The residuals are rounding on that many policies; at one policy or fewer, `Medical_JP_S`'s tolerances |
| `result_cf`, `result_days` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date; the days per hospitalization 0 outside cover | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |
| `claims` | `claims(t, kind=None)`, the kinds by name and, with no kind, their total by `sum` | `claims(t, kind)`, no default: the codes `HOSP`, `SURGERY`, `ADVANCED`, `LUMP` and `LAPSE`, and the total `ALL`, a loop compensated as `sum` compensates from Python 3.12 | A default and `None` do not compile, and as many as four kinds are paid in one month, where a total written left to right can part from `sum`'s (*The compiled model*); the twin identity compares `Medical_JP_S`'s `claims(t)` with `claims(t, ALL)` |
| `d_raw`, `d_pay_capped`, `d_ben_capped`, `d_ben_raw`; `los_days`, `los_probs`, gone | `sum` of a generator over `los_days(b)` and `los_probs(b)`, tuples read off the stay table at the band's edge | a loop over the band's stays in `Data.los_stay_days` and `Data.los_prob`, at `los_band_index(t)`, compensated as `sum` compensates from Python 3.12 | No C type holds a tuple, and a compiled cell cannot run a generator; the loop is `sum`'s float to the last bit |
| `inc_band`, `los_band`; `inc_band_index`, `los_band_index`, new | the largest edge at or below the attained age, the key each table is read at | the same edge, from the band's position, which the incidence's and the stay table's vectors are read at, found by a loop over the edges | A compiled cell reads an array by an integer position, not by a label |
| `mort_rate_at_age`, `lapse_rate`, `inc_rate_base`; `sex_code`, `is_teiki`, `is_short_pay`, new | `mort_table().loc[(sex(), a)]`, the lapse and incidence tables by key; `sex()`, `chassis() == "teiki"`, `prem_period_type() == "to_65"` | `Data`'s arrays by integer index; `Data`'s decodes of the three columns, read as numbers | A compiled cell holds no DataFrame and no text |
| `mort_rate_base` | the lower age `int(a // 1)` | the attained age counted up while the next is at or below `a`, the same age | An `int` of a C double held in a local compiles as a Python object |
| `expense_maint_pp` | Python's power, which raises `OverflowError` past the largest float | the same power, and Python's own called where it is infinite from a finite base; from a NaN or an infinite one the power carried on, as Python's gives it | Compiled, C's `pow` gives an infinity where Python's raises (uslib's *Record — M22*) |

Every `max` that `Medical_JP_S` writes bound first, `max(0.0, …)`, is written value first,
in the projection's cells and in its checks' residuals alike, so that a NaN reaches what
reads it: a check's residual then fails the check. The two forms agree in value; they can
differ in the sign of a zero, as where a cap of `−0.0`, which the domain admits, gives
`adv_pay_pp` `−0.0` where `Medical_JP_S` gives 0.0. The mortality cap keeps
`Medical_JP_S`'s form, `min(q, 1.0)`, its bound second since M0. Each other `min` takes a
bound that is not a literal second — a limb's room, the 先進医療 room and top-up cap, the
入院一時金 room — and `proj_len()` holds every input of each to a finite number.

A blank flag, which `Medical_JP_S` reads as True, is refused here by `Data`, `Medical_JP_S`
left as it is, so that the twin identity holds without exemptions.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas as before (JPLIB-SEC-PLAN.md J2, M10).
Compiling changed how each cell reads its inputs and spells its codes, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-12 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points, on the full splice grid and on its variants
whose aggregate limits bind, 13,300,915 of them, every code of each cell among them, was
this one's, bit for bit, when the change was made. Cell by cell, at every argument a full
modelx sweep evaluates and at every code, the compiled model computes what modelx computes,
bit for bit, on the committed points, on the points of the splice grid, which take the
branches they do not, on its variants whose aggregate limits of 30 and 5 days bind, at the
contract's longest cover on each chassis, where both limbs end cover, on keys written as
floats and on assumption tables past the contract. The compile tests hold it so on x86-64,
and to 1e-12 relative elsewhere, where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py medical                      # in place, beside the model
python build_sec_cy.py medical --out /tmp/medical   # elsewhere, with the CSVs
```

The tool exports the model to `Medical_JP_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `Medical_JP_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/medical")              # the directory holding the build
from Medical_JP_SEC_nomx_cy import mx_model as model
model.Projection[9].result_cf()                     # point 10, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made,
and keeps the values it computes until it is deleted; the base `Projection` and `Data`
keep theirs for good. So a Reference set on `Projection` after it has computed,
`inflation_rate` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is
computed, where modelx would recompute; a test holds the compiled model to this.

A build takes about a minute and three quarters with gcc, 107 s here, and needs
modelx-cython, which needs a C compiler, so the models do not require it: `pip install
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
taught first (USLIB-SEC-PLAN.md R1 to R17), uklib's `Term_UK_SEC` after it, and jplib's
`Term_JP_SEC` and `IncomeTerm_JP_SEC` before this model:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from
  0, as `BasicTerm_SC` is: `Projection[9]` is point 10, and `point_id()` returns the label,
  which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `limit_agg()` is `float(data.limit_agg()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The nine columns of opening state are
  vectors too.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column a
  formula branches on into the number it selects, for every point at once: the sex into
  the row of the mortality table and of the incidence's sex factors it selects,
  `sex_code`, M 0 and F 1; the chassis into the flag `is_teiki`, 1 on the 定期 chassis;
  the premium-paying period into the flag `is_short_pay`, 1 on 65歳払済; and each of the
  six flag columns into an int, 1 exactly where `Medical_JP_S`'s `bool` of the value is
  True. The premium mode stays a label, which no formula reads: `Medical_JP_S` projects
  every point monthly. Each decodes as `Medical_JP_S` reads the column, which a test holds
  on every value a column can hold, and what it cannot hold it refuses (below).
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, held from its first age, `mort_age_first`, so that the index is the age
  less the first, to the last age, 99 wide as shipped, each sex's terminal age beside it:
  sized by the table's own ages, which `Data` holds to one row an age, it pads nothing
  below the first, so that a table moved whole to far ages is no wider (JPLIB-SEC-PLAN.md
  §4, *Decided at the review of M8*); the lapse rates `lapse_table_array`, by policy year,
  padded at year 0; the incidence table band by band, in its rows' order, each column a
  vector and the sex factors `inc_factor`, by sex and band; and the length-of-stay table
  by band, in the order the bands first appear, each band's lower edge and number of stays
  beside its stays and their probabilities, `los_stay_days` and `los_prob`, a row each as
  wide as the widest band, in the file's order. The padding holds NaN where an array holds
  floats and 0 where it holds ints, and nothing reads it. The one cell that reads each
  table checks its key first: `mort_rate_at_age` refuses an age below the table's first,
  and reads an age past the sex's terminal age at it, as `Medical_JP_S` does; `lapse_rate`
  holds the policy year at the table's last, as `Medical_JP_S` does, and reads in cover
  alone, where the year is 1 or more; and each stay sum reads its band's stays to the
  band's own number of them.
- **Bands by position.** `Medical_JP_S` finds a point's 受療率 band and its stay band as
  the largest lower edge at or below the attained age, `inc_band(t)` and `los_band(t)`,
  and reads each table at that edge, a label. This model keeps both edges, which the twin
  identity compares, and adds each band's position in `Data`'s vectors,
  `inc_band_index(t)` and `los_band_index(t)`, found by the same rule in a loop over the
  edges, which keeps the largest edge it meets at or below the age, whatever order the
  table's rows are in, as a test holds on an incidence table in descending order; so the
  two tables are read by position. Each refuses an attained age below its table's first
  band, naming the point. Outside cover an edge is 0 and a position −1, and no table is
  read.
- **The stay table, as arrays.** `Medical_JP_S` returns a band's stay lengths and their
  probabilities as tuples, `los_days(band)` and `los_probs(band)`, which no C type holds,
  so they are gone: `Data`'s `los_stay_days` and `los_prob` hold them band by band, and
  the four stay sums, `d_raw`, `d_pay_capped`, `d_ben_capped` and `d_ben_raw`, read them
  stay by stay. The twin identity exempts the two tuples and reaches them through every
  sum in every month, and a test holds each band's row to `Medical_JP_S`'s tuples, on the
  shipped table and on one reshaped, its bands of four and six stays and one out of order.
- **Codes.** A timing or a kind, which `Medical_JP_S` spells as text, is an int Reference
  named as the text: `BEF_NB = 0`, `BEF_DECR = 1`, `BEF_LAPSE = 2` and `AFT_DECR = 3`, in
  the order of their instants within the month, and `HOSP = 0`, `SURGERY = 1`,
  `ADVANCED = 2`, `LUMP = 3` and `LAPSE = 4`, in `result_cf`'s order. A call reads as
  before, less the quotes: `pols_if_at(t, BEF_DECR)`. A string argument would give the
  cell a dictionary for a cache, where a code indexes a C array, so codes are numbered from
  0 without a gap.
- **The claims total, a code of its own.** `Medical_JP_S` totals the five kinds as
  `claims(t)`, its `kind` defaulted to `None`, with Python's `sum`, and its cash flow check
  reads it. A default compiles as a keyword parameter the typing guard refuses, and `None`
  is no C integer, so the total is `claims(t, ALL)`, `ALL = 5`, which
  `check_net_cf_resid` reads; `net_cf` subtracts the five kinds one by one, as
  `Medical_JP_S`'s does. As many as four kinds are paid in one month, and where more than
  two are, a total written left to right can part from `sum`'s, which compensates from
  Python 3.12. So the total is a loop over the five kinds in `Medical_JP_S`'s order,
  compensated as `sum` compensates floats, Neumaier's improvement of Kahan's summation, and
  a test holds it to `Medical_JP_S`'s by its bits in every month of every twin, on months
  where none, two, three and four kinds are paid. The order of the kinds shows only where
  one is about 1e-30 of the total, as under a 先進医療 severity of 1e-23, which the frame
  accepts, in three months of `Medical_JP_S` point 3's twin; the test holds the total
  there to the kinds' compensated sum in `Medical_JP_S`'s order, which a sum in another
  order parts from by an ulp.
- **The sums, written out.** `Medical_JP_S` takes each of the four stay sums with `sum`
  over a generator, a band's stays weighted by their probabilities, which a compiled cell
  would run as a Python object. Each is now a loop over the band's stays in the file's
  order, in the same compensated form, so that it returns `Medical_JP_S`'s number to the
  last bit, which a test holds by `float.hex` in every month of every twin, of a point
  issued at 20 with the five-day floor, whose 15–34 band a plain sum rounds apart from
  `sum`, and of three twins on the reshaped table. On Python 3.11, whose `sum` adds left
  to right, `Medical_JP_S`'s claims total parts from this one in its last bits, in a
  quarter to a third of the months of eight of the nine twins, and with it the residual
  that rebuilds the cash flow statement out of the total, a rounding about zero, by at
  most 1.8e-12: the twin identity compares that one there at an absolute floor of 1e-9, no
  other cell moves at 1e-9, and the bit tests skip there, naming Python 3.11. The stay
  sums part from `Medical_JP_S`'s there on no twin, and on the point with the floor.
- **No Python call kept.** No formula outside the reporting cells calls a Python builtin
  outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and `range`, which
  Cython turns into C on C numbers, and the checks' `all` over a `range`, which it turns
  into a loop. Every `int` is of a C integer, an element of an int64 vector or an int
  Reference: an `int` of a C double held in a local compiles as a Python object. So
  `mort_rate_base`, which interpolates between the attained age and the next under the
  age-basis offset, counts the lower age up from the attained age while the next is at or
  below the offset age, where `Medical_JP_S` takes `int(a // 1)`: the same age at every
  offset from 0 to 1, the domain `proj_len()` holds it to. And each stay's probability and
  length are multiplied as floats, `float(p) * float(g)`: with an element of an int64
  vector in the product, Cython infers the running total a Python object.
- **A power past the largest float.** Python's float power raises `OverflowError` past the
  largest float, where C's `pow` gives an infinity. Expense inflation,
  `250 × (1 + inflation_rate)^(t // 12)`, calls Python's own power where C's is infinite
  from a finite base, so that the compiled model raises the platform's message as modelx
  does (uslib's *Record — M22* form), rather than carry an infinity on. Only an input far
  outside the product reaches it, an inflation of 1e20 a year; a test reaches it. From a
  base that is not a finite number, an inflation of NaN or of infinity, which no refusal
  reads, Python's power gives the NaN or the infinity C's does and raises nothing, so the
  cell calls it only from a finite base and otherwise carries the power on, as
  `Medical_JP_S`'s does: the expense is NaN or infinite from the valuation date's first
  anniversary and the cash flow statement's check fails, in both engines, as tests hold.
  The monthly rates' powers, `1 − (1 − q)^(1/12)`, cannot pass it, each rate being at most
  1, and no formula divides by an input that can be 0.
- **Reporting cells stay Python.** `model_point()`, the label accessors `chassis()`,
  `sex()`, `prem_period_type()` and `prem_mode()`, and the three reports return a table
  row, text and DataFrames, for a reader, for `run_sec.py` and for the comparison with
  `Medical_JP_S`. No other cell calls them, so they cost the projection nothing. Each
  label validates its column, `prem_mode()` among them, which `Medical_JP_S` returns
  unchecked, so each returns text or raises, and compiles to `str`. The seven checks
  compile to C, each a `bint`.

The `Data` docstring lists its 47 vectors, arrays, extents and counts, each with the column
or file it comes from. The five readers stay Python, returning DataFrames, and so does
`input_dir()`, a path; no `Projection` cell but `model_point()` reads them. Every other
cell of `Projection`, 113 of its 121, returns a C `bint`, `long long` or `double`, and
caches a single value, or a C array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 1,310 by `t`, of `double`, `long long` or `bint` | the 65 cells of `t` alone: every count, rate, ledger, room, premium and cash flow; the stays' expectations and the days payable; the policy clock, its years and the attained age; the bands' edges and positions; the checks' residuals; and the flag `is_active` |
| a C array of 1,310 by 6 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 120 by attained age | `mort_rate_at_age(x)` |
| one `bint`, `long long` or `double` | the 45 other cells without a parameter: the point's numbers, flags and opening state, the ends of its frame, its terminal age and the end of cover's age, the premium end, the five-day floor, the share free of the 通算 limit, the 先進医療 frequency a month, and the seven checks |
| a Python object, or `str` | the eight reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell
the run never calls compiles as a Python object. So `sample_sec.py` runs the three reports
and the seven checks on every committed point, and then the cells no report reaches:
`model_point()` and the four label accessors, which only a reader asks for; `point_id()`,
which only a refusal names; the bands' edges, `inc_band(t)` and `los_band(t)`, which this
model's reads take by position instead; and the count at `AFT_DECR`, which no formula
reads, each in every month of the frame and the month after it. It runs the committed
points alone: the export reads the CSVs of the directory the build is made in, which in
place is the product directory. The committed points leave branches untaken: the
selective-lapse loading, the age-basis offset, the riders' caps binding, the waiver on the
定期 and 65歳払済 points, the aggregate limits of 30 and 5 days, both limbs exhausted and a
power past the largest float. That still types every cell, because every branch of a cell
returns the one type its others return, a count a float in every branch, `0.0`, `0`, `−1`
or `False` outside cover, and on points that take those branches the compiled model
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
| `t` | 1,310 | 1,309. The longest cover is 99 years, 1,188 months, from `issue_age_min`, 20, to `omega_age_max + 1`, 119: the female 終身 point's to her terminal age, 118, and a 定期 point's renewing to an expiry of 119 alike, the furthest `proj_len()` admits. Issued 120 months after the valuation date, the furthest ahead `Data.future_horizon_mth` admits as shipped, it ends at 1,308 months, `t = 0 … 1,307`; in the month after it, 1,308, four residuals read the month after that: the count's roll-forward and the 先進医療, 入院一時金 and waiver ledgers' |
| `t`, `timing`; `t`, `kind` | 1,310 by 6 | `t` as above, by the five kinds and their total, and by the four timings, widened to the kinds' 6: every 2-D cache of one outer size shares one inner width, since Cython's unpickle code converts them with one function, and two widths are refused by gcc 14, as uslib's `WholeLife_US_SEC` found (USLIB-SEC-PLAN.md §7.2). So the timings 4 and 5, inside the width, are codes `pols_if_at` refuses, in either engine |
| `x` | 120 | 119: the attained ages of cover run from 20 to 118, and under the age-basis offset, at most 1, the mortality table is read at the next age, 119, in the last year of the longest cover; an age past a sex's own terminal age is read at it |

`proj_len()` refuses an issue age below `issue_age_min`, a mortality table whose terminal
age for the point's sex is above `omega_age_max` and a 定期 expiry above
`omega_age_max + 1`, in modelx as compiled, and `Data` a point issued more than
`future_horizon_mth` months ahead, so no report on a point the model projects runs past
these caches. Those three References and the horizon are the contract the sizes are
derived from; the assumption tables bound none, since each cell reads them through
`Data`'s arrays, sized from each file, which a compile test holds on tables past the
contract: the mortality table from age 0, the lapse table to policy year 40, incidence
bands below every issue age and above every attained age, and the stay table reshaped. No
cell takes a band or a stay as a parameter, so neither has a size. Lower
`issue_age_min`, raise `omega_age_max` or lengthen the horizon, and a report runs past the
caches in the compiled model alone: an argument past its size raises `IndexError`, naming
nothing, where modelx projects. Each needs the sizes derived again, as `spec_sec.py`
derives them, and a rebuild; a longer horizon, `t` raised to 12 × 99 + the horizon + 2.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `found` in `inc_band_index()`, stays a Python object, though the
cell is typed `long long`; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of
mortality and of lapse here, is a complex power, which gcc computes with `cpow` rather
than `pow`, and its last bits can differ from Python's; and gcc fuses a multiply and an
add where the target has the instruction, one rounding where Python rounds twice. The
tool's docstring has the detail, and uslib's
[`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the measurements
that put each there. With all four, every compiled value here agrees with modelx bit for
bit. The compile tests hold each directive in the module's first line, and a static test
holds the tool's line to the two and no other: `cdivision=True` would make `//` on C
integers truncate where Python floors, which only a full sweep would meet, through a
future point's `policy_year(t)` and `age(t)` before issue, and `boundscheck=False` or
`wraparound=False` would change what an `idx` outside the table reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 1,207,840
bytes, the type's basic size, which holds every cell's cache, and deleting it,
`del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference
cycles, and only Python's cyclic collector frees it. That is why `run_sec.py --block`
collects after each release, in its frame pass and in its projections (*Run it*, above),
and a test runs the compiled runner on the committed points and finds no ItemSpace but the
base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no
limit raised: the deepest call the contract allows runs under a limit of 25. What it needs
is stack. That call, a cold `net_cf` in the last month of the contract's longest cover,
1,188 months from issue at 20, every rider, 特則 and switch that ships off on, now or 120
months on, runs the chains back to `t_entry()`, 1,200 cells deep in modelx, one cell a
month and 12 more, which a test holds. Compiled with gcc it needs the most on the 定期
point renewing every year to 119, between 304 and 312 KiB: it ran on a thread of 312 KiB
and not of 304, and so does the count's own head; there the cohort's share and the lapsed
share need between 224 and 232 KiB, the 先進医療 ledger between 216 and 224, and the day
ledgers, the 入院一時金 count and the waived share between 208 and 216. On the female 終身
point to her terminal age, `net_cf` and the count need between 296 and 304 KiB, the lapsed
share and the 先進医療 ledger between 224 and 232, the cohort's share between 216 and 224,
and the rest between 208 and 216; and on the 定期 point renewing every ten years to 80, as
shipped, 720 months, `net_cf` and the count between 192 and 200 KiB, and the rest between
136 and 152. That leaves 1 MiB 3.28 times what the deepest chain needs, where
JPLIB-SEC-PLAN.md K15 asks for twice. A test runs every chain head of the three at the end
of its frame in a thread of 1 MiB, the stack Windows gives a program's main thread unless
the program is linked for more, and again on the main thread, which is where `run_sec.py
--cython` runs. MSVC's frames may be larger than gcc's, and the `cython_jp` CI job, which
runs the test on Windows too, is the check on them; CI's Ubuntu runners have taken two to
three times this machine's stack, which a dispatched run of the job will bracket. The
export recurses in Python instead: the same call needs a recursion limit of 2,420 there, on
either chassis, and the reports and checks, which run in ascending `t`, need 128, so
`sample_sec.py` sets 10,000.

### What it refuses

The compiled model refuses what modelx refuses, with the same message. modelx raises its
`FormulaError`, which quotes the error; compiled, the `ValueError` itself propagates. A
test holds the in-force suite's refusals to modelx's, compiled, message for message: each
malformed row of the table, each assumption table a reader cannot read, each point the
frame refuses, each Reference refused outside its domain, a rider's Reference every point
reads refused not finite, a rider's ledger past its cap, a key read below a table, and what
the vectors cannot hold, in a cell typed `long long` or `double` as in a Python one. Its
table is labelled otherwise than by position, as the module's tests of the frame's
refusals are in modelx, so that a refusal naming its point by its position names another.

A message prints each Reference as the compiled model holds it: a rate, a share, a cap, the
limbs' tolerance and the 定期 and premium-period ages and term as a float, and an age bound
or an aggregate limit as an int. So a rate written as an int, 2, or a bound written as a
float, 21.0, gives one message in both engines, which a test holds for each Reference a
refusal prints, at each refusal that prints it, the message asserted whole. Each
bound, `issue_age_min`, `issue_age_max`, `omega_age_max`, `limit_agg_short`,
`limit_agg_long` and `Data`'s `future_horizon_mth`, is an int, a C `long long` compiled,
and a float set on one is truncated as it is set: `limit_agg_long` 1094.5 runs compiled as
1,094, which admits an aggregate limit of 1,094 days that modelx refuses, the horizon 12.5
runs as 12 and −0.5 as 0, which `Data` refuses as not a whole number of months, and a NaN
or an infinity cannot be set at all, and raises as it is set. That changes which points are
refused, and never a number of a point both engines accept, since no formula but the
refusals reads a bound. So set each bound as a whole number.

- What `Data` cannot decode or hold, when the vector is first read, naming every point at
  fault: a `point_id` that is not a whole number, or is `2**53` or more in size; an issue
  age or a duration `2**53` or more in size, which an int64 vector cannot hold whole and
  numpy would cast without a word; and, as since the in-force step, a code that names no
  chassis, sex, premium period or premium mode, and a flag other than True or False, or 0
  or 1. A key written as a float, an age `35.0`, is read by its value, as
  `Medical_JP_S`'s lookups match it, and an assumption table's key `2**53` or more in size
  is refused, naming the file, the column and its lines.
- A key below a table, by the one cell that reads it, where `Medical_JP_S`'s lookup raised
  `KeyError` or found no band: `point_id 1: mort_table.csv has no rate at attained age 40`,
  from `mort_rate_at_age`, on a table that starts above the age read, and `point_id 1:
  incidence_table.csv has no band at attained age 40` and the same of `los_table.csv`,
  from `inc_band_index` and `los_band_index`, on a table whose first band starts above it.
  Past a table's last key the rate of the terminal age, the last policy year or the last
  band is read, as `Medical_JP_S` reads it.
- A power past the largest float, with the platform's `OverflowError`, by
  `expense_maint_pp` (above).
- A timing or a kind no cell takes, by the cell, as `Medical_JP_S`'s are:
  `invalid timing`, `invalid kind`.

An argument outside a cache raises `IndexError` in the compiled model alone:
`net_cf(1310)` or `net_cf(-1)`, which modelx answers with 0, the month being outside
cover; `pols_if_at(t, 6)` and `claims(t, 6)`, which modelx refuses as a timing and a kind
it does not take; and `mort_rate_at_age(120)`, which modelx reads at the terminal age. An
`idx` past the last row is refused in both, with an `IndexError` at the first read of a
vector, and `Projection[-1]` reads every vector at its last element in both, so it is the
table's last point, under that point's own `point_id()`; the compiled refusal test holds
both against modelx.

An annual mortality above 1 is not refused but capped, in both: `mort_rate` caps the
product at 1, as `Medical_JP_S` does, and the compile tests hold the two engines equal
where the cap binds, on the committed anchor cell at its terminal age and in the last year
of the contract's longest covers. Every check fails a residual that is not a number,
compiled as in modelx: an input that makes the residuals NaN refuses every check by name,
and each residual replaced by NaN makes its check False, compiled in every month, as a
compile test holds, and in modelx at the first and at the last month of the check's range
on every committed point, as a test of the module holds. A NaN or an infinite expense
inflation, which the frame accepts, makes the cash flow statement's residual NaN from the
valuation date's first anniversary, and its check False, every other check True, compiled
as in modelx.

### Speed

`python tools/bench_sec_cy.py jplib/medical` builds the model into a temporary directory and
times one block run on three engines: modelx, the export and the compiled model. Each
engine runs the committed table repeated, in a process of its own, as `run_sec.py --block`
runs a block, each point projected and then released. `net_cf` is `net_cf(t)` summed over
the frame, the projection alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`;
`result_cf` is the report `run_sec.py` prints, which builds a DataFrame for each point.
Each run of the tool takes the fastest of three runs of each engine and loop. The tool was
run three times, on one build of the model, `--build`, and each time below is the median
of its three, with the range of the three beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,006 | 2.97 ms (2.75–3.06) | 3.81 ms (3.52–3.88) | 89 MB |
| export | 616 | 27.6 ms (25.9–28.4) | 27.3 ms (24.4–29.6) | 89 MB |
| modelx | 132 | 616 ms (561–637) | 635 ms (587–675) | 173–178 MB |

On `net_cf` the compiled model runs 9.3 times its export (9.3 to 9.4 over the three), and on
`result_cf`, where building the DataFrame takes about a fifth of its time, 7.0 times (6.9 to
7.8); it runs 207 times modelx on `net_cf` (204 to 208) and 167 on `result_cf` (164 to 177).
A point costs about twice one of `Term_JP_SEC`'s in modelx and three and a half times
compiled: the committed points' frames average 606 months, where Term's average 330, and
each month carries the two limbs' rooms and ledgers, the four stay sums over a band's stays
and the riders' ledgers. The release keeps a block flat: the compiled model's peak grew by
less than 0.1 MB over its 6,006 points in every run, where modelx's grew by 84 to 90 MB over
its 132. Reading the five files and building every `Data` vector and array for those points
took 0.05 to 0.10 s, and asking every point for its frame, the runner's first pass, 0.14 to
0.32 s. Every engine, loop and run summed `net_cf` over a copy of the table to the same
767,756.299, to 1e-9 relative.

Measured on 2026-12-01 on a shared machine with no other work running: 4 CPUs (an Intel Xeon
at 2.10 GHz), a 1-minute load average between 0.37 and 0.41 as each run of the tool started,
and between 0.37 and 1.11 as each engine's run started; Linux, Python 3.13.18 and gcc
13.3.0, with modelx 0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5,
on one build of the model, `--build`.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`Medical_JP_S`'s nine points, every cell `Medical_JP_S` caches agrees with this model's at
the same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so
every golden of `tests/test_medical_jp.py` holds here with no number copied. It also holds
the family's other rules: every frame opens at `t = 0`, `pols_if` is the `BEF_DECR`
count, new business enters once, and nothing happens before issue.

`tests/test_medical_jp_sec.py` holds the rest:

- **The splice**: each S point and five variants, restated in force at months that straddle
  the product's events — the first months, the anniversary, the lapsed share crossing the
  loading's reference, the ultimate lapse years, the 定期 renewals, the 65歳払済 premium
  end, the 受療率 and stay bands' edges, the riders' rooms binding, the mortality cap at the
  terminal age and the last two months — continues its S projection from there, in every
  cell, with every switch that ships off switched on, the riders' caps lowered so that they
  bind, and expense inflation at 0. The variants put the waiver on the 65歳払済 and 定期
  points and the floor on the youngest point, and hold the aggregate limit at 30 and 5
  days, where the 疾病 and 災害 rooms bind, on a second model whose menu holds them.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each of the
  eight chains, called cold, runs one cell a month at the longest cover of each chassis, and
  no cell a chain recurses through formats a refusal, whose code a compiled frame would hold
  at every level of the chain.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count scaled by
  2.5 with every switch on scaling every flow and moving no per-policy value, bit for bit,
  the ledgers among them, and the checks closing on a million policies.
- **Validation**: each malformed table or assumption table refused by name, a limit or a
  daily amount off the contract's menu among them, each range held one float past its edge;
  each bound of the contract refusing the value just past it, and a twin once the bound
  moves past it, a menu Reference not whole and a 定期 expiry past `omega_age_max + 1` among
  them, so that no frame outruns the contract's longest cover; a rider's ledger one float
  past its cap, a flagged one among them; each Reference refused outside its domain, NaN and
  infinity among it, and a loading that would take a day ledger past its limit, one float
  past its edge; the riders' six References every point reads refused at NaN, infinity and
  minus infinity on a point without the rider; each Reference a refusal prints written as an
  int, and each bound as a whole float, printed as the compiled model holds it; every
  refusal of the frame naming its point on a table labelled otherwise than by position; each
  bound and tolerance not finite refused by name on every point, and each value no point
  refuses of the other References every point reads failing a check, or changing no number,
  on every committed point; each check failing a residual that is NaN at the first and at
  the last month of its range, on every committed point; a NaN and an infinite expense
  inflation failing the cash flow statement's check alone, compiled as in modelx, the
  expense Python's power of the base, and the infinite one returning `Medical_JP_S`'s values
  in the cell and the report; and every state `Medical_JP_S` reaches accepted in force, on
  each set of inputs on which those states differ.
- **Regeneration**: the committed table is what the generator makes of `Medical_JP_S` today.
- **History**: each opening column read and not recomputed, worked by hand where it departs
  from what the References give: the lapsed share and the cohort's share, each limb's ledger
  binding its room from `t = 0`, both limbs at their limit ending cover at the close of
  month 0 and one limb at its limit, the other one float short, ending nothing, the
  先進医療 ledger and the flag that keeps an exhausted rider closed under a raised cap, the
  入院一時金 count and its flag, and the waived share, the base waiver's among it.
- The policy clock under the premium end, the surrender value, the waiver's close, renewal
  commission and the 定期 final expiry; the mortality cap binding in both models and a NaN
  that reaches a bound staying NaN; the values outside cover; the block; an in-force extract
  without the generator's columns; the runner; the docstrings; and what the default run's
  core of the splice grid reaches.
- **The C step's representation**, in modelx, in seconds: `claims(t, ALL)` is
  `Medical_JP_S`'s total by its bits in every month of every twin, on months where none,
  two, three and four kinds are paid, and the kinds' compensated sum in `Medical_JP_S`'s
  order on a row where their order shows, under a 先進医療 severity of 1e-23; the four stay
  sums are `Medical_JP_S`'s by their bits on every twin, on the point with the five-day
  floor and on a reshaped table, each band's stay arrays `Medical_JP_S`'s tuples, each bit
  test skipped on Python 3.11, whose `sum` adds left to right; the incidence bands are read
  as `Medical_JP_S` reads them with the table's rows in descending order; every value each
  text column can hold decodes as
  `Medical_JP_S` reads it, each fraction of an issue age above .5 so that a decode that
  rounded would part; each padded array holds NaN or 0 where no file does and nothing else,
  and its one reader refuses a key below it, a band narrower than the stay table's width
  among them; the mortality array is held from the table's first age, so that on a table
  moved whole by `2**40` it is the shipped array and the first point is refused by name;
  each `Data` vector is the int64 or float64, of the shape and from the column or file, the
  `Data` docstring's table states, each code the value the `Projection` docstring's *Codes*
  states, and each parameterless cell returns a Python number; `spec_sec.py`'s sizes and
  `sample_sec.py`'s recursion limit are what their comments derive; the runner rebuilds in
  place exactly when a source is newer than its build; a label the vectors cannot hold and
  a code no cell takes are refused; and the power past the largest float raises what
  `Medical_JP_S` raises.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and
  every code, on the committed points, on the splice grid and its bound variants, at the
  contract's longest cover on each chassis, where both limbs end cover, on keys written as
  floats and on assumption tables past the contract, bit for bit on x86-64; `Data`'s
  mortality array, on a table moved whole by `2**40`, is modelx's, the shipped array; it
  refuses what modelx refuses, message for message, every refusal of the in-force suite
  among them, raises `IndexError` past its caches and past the table's last row, and fails
  every check whose residual is not a number; the deepest cold call of every chain at the
  longest cover runs on a stack of 1 MiB and on the main thread; a Reference set late
  clears no cache; and `run_sec.py --cython` prints what modelx prints. A test with no
  compiler holds every C4 comparison's `also` to the codes each cell takes in modelx, row
  by row.

The default run covers a core of the splice grid, and of the tests that project committed
rows or Reference edges one at a time; `JPLIB_SEC_FULL=1` runs every case. The model's
fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is frozen
at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #jplib-std
<!-- END generated citation links -->
