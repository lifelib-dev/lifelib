# In-Force Implementation Notes

**Status:** Draft, 2026-12-23. `Basis_DE_SEC` is [`Basis_DE_S`](model.md) taught to project
from a valuation date that falls anywhere in a policy's life. `Basis_DE_S` already opens a
policy in force, but on a policy anniversary, and all paying or all *beitragsfrei*. This
model takes a block in any month of any policy year, with both its ledgers and the annuities
running on in a *Rentengarantiezeit*, and policies to be written in the ten years after the
valuation date, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The
product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Basis_DE_S` on another time axis, and it reads `Basis_DE_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, and every charge,
> declared rate, *Rentenfaktor* and behavioural level is a **[std]** standardization.
> Replace them with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/basisrente/run_sec.py             # point 1, issued at t = 0
python products/basisrente/run_sec.py 14          # point 14, in force
python products/basisrente/run_sec.py --block     # every model point, summed
python products/basisrente/run_sec.py 14 --cython # on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves is committed, and `.gitignore`
covers it.

Three lines to the same thing for point 14, from this directory:

```python
import modelx as mx
model = mx.read_model("Basis_DE_SEC")
model.Projection[13].result_cf()     # point 14, the table's fourteenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does: `Projection[13]` is point 14, and its `point_id()` says so. `result_cf()` has
`Basis_DE_S`'s eleven columns with one row per month from the valuation date, `t = 0 …
proj_len() − 1`; `result_pols()` is the annual state behind it, the two ledgers, the rates,
the *Deckungskapital* and the annuity, one row per policy year; `result_cf_annual()` sums
`result_cf()` into policy years.

## Two clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and `proj_len()` is the
  number of months from the valuation date to the end of the mortality table.
- **`duration_mth(t)`, the policy clock**, counts policy months from issue:
  `duration_mth_init() + t`, with `duration_mth_init()` read from the model point, the
  policy months begun before the valuation date. The contract runs on it, through
  `duration(t) = duration_mth(t) // 12`, `policy_year(t) = duration(t) + 1` and `age(t) =
  entry_age() + duration(t)`.

What the contract does once a year is a cell of the **policy year** `y`, the years completed
when it begins: `prem_pp(y)`, `cred_rate(y)`, `av_pp(y)`, `ann_pp(y)`. `Basis_DE_S` numbers
its years `k` from the valuation date, which its month 0 requires to be an anniversary; on a
policy issued there the two are one. `t_year(y)` is the first month of policy year `y` in
the frame, `anniv_mth(y)` its last, and `y_start()` the year under way or opening at `t =
0`.

Point 14 is 125 months in force: at `t = 0` it is in policy year 11, at attained age 55, and
its frame has 799 rows. Point 23 is the anchor cell issued three months after the valuation
date: it is on the books from `t_entry() = 3`, rows 0 to 2 are zeros, and its frame has 927.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the *Beitrag*, its *Dynamik* and the *Zuzahlung* plan, the five years of the *Zillmerung*, the behaviour table, *Rentenbeginn* (`ret_mth()`), the end of the *Rentengarantiezeit* (`gtd_end_mth()`), the attained age, and the calendar year of the generational mortality, `conclusion_year` and the policy years since | the unit costs but the acquisition expense, `inflation_factor(t) = 1.015 ^ (t // 12)`; the declared rate and the *Überschussrente* uplift, of the valuation year a policy year **ends** in, `decl_year(y)` |

A policy year is credited its interest at its end, so the year under way at the valuation
date takes today's declaration, and so does the first year of a policy issued on it. Because
row `t` is the same month for every point, the frames of a block line up and sum row by row,
which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[i].result_cf()
          for i in range(len(model.Data.model_point_table()))]
block = pd.concat(frames).groupby(level="t").sum()
```

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Basis_DE_S`'s columns but
three, and eight of its own. The first two are `basiclife/BasicTerm_SE`'s:

| Column | Measured at | Meaning |
|---|---|---|
| `policy_count` | the start of month 0 for a point in force, before any event of the month; the issue month for any other | the policies in force at the valuation date, those a death has ended since issue no part of them; or the policies issued. Not necessarily whole |
| `duration_mth` | the valuation date | the policy months **begun before** it: positive in force, 0 for a policy issued on it or less than a month later, `−k` for one issued `k` whole months later, `k` at most `Data.future_horizon_mth`, 120 |

Month 0 is the policy's first month to begin on the valuation date or after it. A policy
whose tenth anniversary is the valuation date is 120, and pays its eleventh annual *Beitrag*
in month 0. So is one whose tenth anniversary is two weeks ahead: its hundred and twentieth
month is under way, and month 0 is the anniversary's. One whose tenth anniversary was two
weeks before it is 121, has paid that *Beitrag*, and pays its next at `t = 11`; one issued
two weeks before it is 1, its first *Beitrag* and its acquisition cost behind it.

Eight columns hold what a policy in force brings with it, and are 0 on any other. Six are
this model's own; `av_pp_init` and `ann_pp_init` are `Basis_DE_S`'s:

| Column | What it is | Why today's basis cannot give it |
|---|---|---|
| `pols_paidup_init` | the share of `policy_count` that is *beitragsfrei*, from 0 to 1; 0 or 1 for a single policy, and 0 on an *Einmalbeitrag* | the *Beitragsfreistellungen* of the years behind it |
| `av_pp_init` | the *Deckungskapital* of a policy that still pays | the contributions, charges and interest of the years behind it |
| `av_pu_pp_init` | the *Deckungskapital* of a *beitragsfreie* policy, the average of the block | what each brought when it stopped paying, and the *Stückkosten* and interest since |
| `ann_pp_init` | the annual annuity in payment | struck at *Rentenbeginn* on the fund and the *Rentenfaktor* of that day, and uplifted since |
| `pols_gtd_init` | the annuities running on to survivors in the *Rentengarantiezeit*: a count of its own like `policy_count`, and no part of it | the deaths since *Rentenbeginn* |
| `beitragssumme_pp_init` | the *Beitragssumme* its *Zillmerung* was struck on at issue | the contributions still to come belong to another sum where it has declined an increase since, or cut its *Beitrag* |
| `prem_freq_load_init` | the *Ratenzahlungszuschlag* multiplier of its *Zahlweise*, 1.05 for 5 % | part of the *Beitrag* agreed: a surcharge changed since is new business's |
| `rf_option_factor_init` | what the *Rentengarantiezeit* and the survivor's annuity leave of its *Rentenfaktor*, 0.93 for 7 % off | part of the *Rentenfaktor* guaranteed at conclusion |

**The columns hold the state at the start of month 0, and `duration_mth` says which that
is,** not the date. The *Beitrag*, the *Zuzahlung* and the charges fall on the first day of
a policy year; its interest, its *Beitragsfreistellungen* and the uplift of an annuity on
its last.

- **At a multiple of 12, month 0 opens a policy year**, and the columns are what the year
  before leaves: the accounts with its whole interest and without the new year's *Beitrag*
  and charges, the share with the policies that go *beitragsfrei* on the anniversary, and
  the annuity in payment with its uplift. Where the anniversary is still ahead, all of this
  is still to be made on the valuation date. It belongs in the columns all the same, for no
  month of the projection makes it. An extract that has the accounts as they stand can give
  one month fewer instead, 119 for 120: month 0 is then the last of the tenth year, with its
  deaths and costs, and closes it. An annuity in payment cannot, for month 0 would pay the
  instalment of the month under way a second time.
- **At any other, the valuation date is inside a policy year**, and the accounts are the
  balances after its *Beitrag* and charges, with none of its interest.
- **The year's *Beitrag* is paid whole on its first day, whatever the *Zahlweise*,** which
  moves its amount and not its day. The instalments of a monthly payer still to fall due in
  the year under way, and a *Zuzahlung* still to come in it, are in the accounts, less their
  charges, and in no month.

**A column is asked for where the projection turns on it.** Elsewhere it may be blank, and
what it holds instead reaches no cash flow:

- `pols_paidup_init` up to *Rentenbeginn*, and with it `av_pp_init` where some policy still
  pays and `av_pu_pp_init` where some policy is *beitragsfrei*. Either account may stand
  below 0, as in the first years of a heavily zillmered contract, and neither may be exactly
  0, which is what an extract holds that leaves the account out. One still below 0 at
  *Rentenbeginn* converts as it stands, to an annuity below 0, as in `Basis_DE_S`. Past
  *Rentenbeginn* nobody pays, and the share weights nothing but the `pols_paying` column of
  the report;
- `prem_freq_load_init` and the *Beitrag* columns while a *laufender Beitrag* is still to
  fall due, and `beitragssumme_pp_init` while an instalment of the *Zillmerung* is;
- `rf_option_factor_init` up to *Rentenbeginn*;
- `ann_pp_init` past *Rentenbeginn*, and `pols_gtd_init` there while the guarantee runs. A
  policy whose *Rentenbeginn* is the valuation date, or less than a month ahead, brings its
  accounts, closed as above, and converts them in month 0.

`Basis_DE_S`'s `pols_if_init` is `policy_count` here; its `duration_init`, in whole years,
is replaced by `duration_mth`; and its `paidup_at_init`, 0 or 1, by the share. For a policy
in force the columns carried over mean what they mean there: `entry_age` is the age at
**conclusion**, `conclusion_year` the year of it, and `zuzahlung_end_dur` counts policy
years from issue.

**What the extract must hold for the projection to be the contract's:**

- **The *Beitrag* of the first policy year.** `prem_base_pp` is a year's *Beitrag* before
  the surcharge as it stood in the first policy year, and `prem_dyn_rate` raises it on every
  anniversary. A policy that has declined an increase needs the pair that gives the
  contributions still to come: where the next one is `P` with its surcharge, falls due `y`
  whole years after the issue and grows by `r` a year from there, that is `r` and
  `prem_base_pp = P / prem_freq_load_init / (1 + r) ** y`. Point 16, declining its first
  increase, pays 3,150 € again in month 0, one year after its issue, and has `prem_base_pp`
  2,912.62. Its *Zillmerung* runs on the `beitragssumme_pp_init` it was struck on, 787.54 €
  a year, whatever it has declined.
- **Who pays, and who is *beitragsfrei*.** A policy may have stopped in its first year:
  § 165 VVG lets it at the end of the *Versicherungsperiode*, which is a month where the
  *Beitrag* is calculated by the month (§ 12 VVG). An *Einmalbeitrag* that has been paid is
  not stopped. Its policy counts among those that pay, with a share of 0 and its account in
  `av_pp_init`: the instalments of its *Zillmerung* still to come are struck from that
  account, and a *beitragsfreie* policy bears none.
- **The guaranteed *Rentenfaktor* before its options.** The model multiplies
  `rentenfaktor_gtd` by `rf_option_factor_init`. A policy document that prints the factor
  already reduced gives the column divided by it, or the options are paid for twice. One
  that quotes a year's annuity gives a twelfth of it, as every `rf_curr` is a month's.
- **Its own tariff.** A row of `charge_table.csv` is a tariff's: a new tariff takes a new
  `tariff_id`, and a row some policy was written on keeps its charges. Its `unit_cost_pp` is
  what the first valuation year is charged, and `expense_infl` raises it from there.
- **One spread of the *Zillmerung*.** `zill_spread_y`, five years, is one Reference for
  every policy. A book written on two runs as two models.
- **One valuation date.** `conclusion_year` and `duration_mth` say it twice, the year of the
  contract and the policy months since. The costs and the declared path start from it on
  every row alike, and the mortality improves from `conclusion_year`, so the rows of a table
  must share it. Nothing here checks that they do.

What changed with the year of conclusion, the *Höchstrechnungszins*, the *Höchstzillmersatz*
and the earliest *Rentenbeginn*, 60 before 2012 and 62 since, is the point's own in
`gtd_rate`, `tariff_id` and `ret_age`, and the model holds none of them to today's: point 6,
of 2009, retires at 60 on 2.25 % and was charged 40 ‰.

**A contract changed since its issue is given as it stands now.** Its past is in the columns
and none of it is rebuilt, so one point does, but for an increase on terms of its own:

| What has changed | How it is given |
|---|---|
| an increase declined, or the *Beitrag* cut or raised on the contract's own terms | the pair above, for the contributions still to come; the whole account in `av_pp_init`; and in `beitragssumme_pp_init` the sum that gives the instalment still charged, that instalment times `zill_spread_y` over the `zill_rate`. A *Beitrag* cut in half is no half *beitragsfreie* policy: `pols_paidup_init` is a share of policies |
| an increase with a *Rechnungszins*, a guaranteed *Rentenfaktor* or a *Zillmerung* of its own | a point of its own, dated from the increase: `duration_mth`, `entry_age` and `conclusion_year` are those of its day, and the *Beitrag*, the account and the *Beitragssumme* what it added |
| a *Beitragsfreistellung*, or its end | a policy *beitragsfrei* today has a share of 1 and `av_pu_pp_init`; one that pays again, a share of 0 and `av_pp_init` |
| the *Zahlweise*, the *Rentenbeginn* or an option | what is agreed now: `prem_freq_load_init`; `ret_age`, and the `rentenfaktor_gtd` of that age; `guarantee_period_y`, `surv_annuity_rate` and `rf_option_factor_init` |

A *Beitrag* cut by more than nine tenths while the *Zillmerung* runs leaves a sum more than
ten times the contributions to come, and `proj_len()` refuses it, as below. It is given on a
`tariff_id` of its own, with ten times the `zill_rate` and a tenth of the sum, which charge
the same instalment; one raised more than tenfold, the other way round.

The flows are in proportion to the contributions and the accounts, so the points of one
contract pay together what it pays, with two things to mind. Each bears a policy's
*Stückkosten* and costs, so all but one take a `tariff_id` whose `unit_cost_pp`,
`maint_expense_pp` and `annuity_admin_pp` are 0. And each counts as a policy in `pols_if`,
and goes *beitragsfrei* at the rates of its own policy years.

`Data.model_point_table()` checks the whole table as it is read, and names every point at
fault: a column missing, a number that is not one its column can hold, an opening state on a
policy that is not in force, a share of *beitragsfreie* policies on an *Einmalbeitrag*
before *Rentenbeginn*, an annuity up to it, and a continuation where no *Rentengarantiezeit*
runs. A share, a surcharge, an option factor, a *Rechnungszins* or a *Dynamik* given in per
cent is refused by its range, and so is a declared rate or a reserve charge in the tables:
even 0.25 %, the least *Höchstrechnungszins* there has been, is above the 0.1 a `gtd_rate`
may be. The table needs none of the three columns the generator adds, `row_kind`,
`source_policy_id` and `source_mth`, which no formula reads.

**An amount can pass its range and not be the contract's.** Three have a number of the
model's own to be held against, and are refused where they are far from it:

- a guaranteed *Rentenfaktor* below a third of today's for the same age, or above three
  times it: one quoted on 1,000 €, or a year's annuity;
- a `guarantee_period_y` that runs past the last age of the mortality table: ten years given
  as 120 months;
- while the *Zillmerung* runs, a `beitragssumme_pp_init` below a tenth of `prem_base_pp`
  over the years to *Rentenbeginn*, or above ten times it with its *Dynamik*. Below it, on a
  contract of more than ten years, one year's *Beitrag* is given for the sum of them, or
  their sum for a year's; above it, a monthly instalment for a year's *Beitrag*.

The others are taken as they are. `prem_base_pp` and `zuzahlung_pp` are a year's amounts,
whatever the *Zahlweise*, and `ann_pp_init` is twelve instalments; the accounts and the
*Beitragssumme* are one policy's and not the block's.

**The bounds are those of new business, and an older book may lie outside them.** A refusal
names the bound or the table it comes from. All but the last can be widened:

| Bound | It leaves out | Widening it takes |
|---|---|---|
| `Projection.entry_age_min`, 18 | a younger entry | the Reference; and for the compiled model, for each year of age, twelve months and a year more in `spec_sec.py`, and a rebuild |
| `Projection.omega_age_max`, 121 | a mortality table that runs on | the same |
| `Data.future_horizon_mth`, 120 | a policy issued later | the Reference; and for the compiled model as many months more in `spec_sec.py`, and a rebuild |
| the ages of *mort_table.csv*, 20 to 121 | a life below 20 in its first month here | rows |
| the ages of *rentenfaktor_table.csv*, 60 to 75 | another `ret_age`, on a policy that has still to convert | rows |
| a `ret_age` above `entry_age` | an immediate annuity, drawn from the month of its issue | in payment it is given as concluded a year earlier: a year less in `entry_age` and `conclusion_year` and 12 months more in `duration_mth` leave its ages, its calendar years and its instalments where they are |

A policy that entered at 16 and is 26 today takes the first alone. No term is too long, for
*behaviour_table.csv* and *surplus_table.csv* go on with their last row; and a policy in
force needs no row of *option_table.csv*.

## What a policy in force keeps, and what of today reaches it

**The *Beitrag* and the guaranteed *Rentenfaktor* are the policy's.** `prem_freq_load()` and
`rf_option_factor()` return the columns on a policy in force, and read *option_table.csv*
only where a policy is issued at the valuation date or after it. Points 3 and 17 are one
contract, issued today and 100 months in. Price the quarterly *Zahlweise* at 1.02 for 1.03
and the survivor's annuity at 0.92 for 0.93: point 3's first *Beitrag* falls from 7,416.00 €
to 7,344.00 € and its annuity from 539.39 € to 529.36 € a month, and point 17's next
*Beitrag* and its annuity stay at 8,862.81 € and 546.40 €. The reduction agreed for the
options applies to whichever *Rentenfaktor* converts, the guaranteed one or today's.

**The *Überschussbeteiligung* is today's, from the year under way on.** § 153 VVG entitles a
policyholder to participate, not to a level. Halve the declared rates, and the policy year
under way is credited 1.3 % for 2.6 %, and point 14's annuity falls from 642.33 € to
570.09 € a month. The *Rechnungszins*, 1 %, is its own, and the least it is credited. An
annuity in payment holds to the next policy anniversary: point 18 draws 449.76 € in months 0
and 1, and 454.26 € from month 2, today's uplift on it.

**The *aktueller Rentenfaktor* is the insurer's at *Rentenbeginn*,** so today's table
reaches every conversion still ahead, and none behind. With factors a tenth lower point 14
converts at 28.35 € and draws 578.10 €; a fifth lower, it converts at its guaranteed 28.00 €
and draws 570.96 €. The annuity of point 18 was struck 70 months ago, and
`rentenfaktor_curr()` and `fund_at_conv()` are 0 on it.

**The policy year under way is billed once.** The valuation date is five months into point
14's eleventh policy year, where `is_opening_year(10)` holds: `prem_pp(10)`, `zuz_pp(10)`
and every charge of the year are 0, being in the 104,452.93 € a paying policy opens with. At
the end of month 6 the account takes the year's whole interest, for it is struck per
*Versicherungsjahr*, and 2 % of the policies still paying go *beitragsfrei*; month 7
collects the next *Beitrag*, 7,460.25 € a policy.

**The *Rentengarantiezeit* runs from its own *Rentenbeginn*.** Point 18 has drawn seventy
instalments of a guarantee of a hundred and twenty, and opens with 0.0241 annuities running
on beside 0.8946 of a policy. In month 49 the survivors of the deaths since are paid beside
them, and from month 50 nobody is.

**Input by input**, a change in the tables or the References does one of three things to a
policy in force:

- **It reaches it, as it should**: the declared surplus, `decl_rate`, `ann_bonus_rate` and
  the *Schlussüberschussanteil*, `terminal_bonus_rate`; the *aktueller Rentenfaktor*,
  `rf_curr`; the behaviour, `bf_rate` and `zuz_take_up`; the deaths, `qx`, `trend`,
  `mort_base_year` and `mort_be_factor`, and the chance that one leaves an eligible
  survivor, `elig_surv_prob`; and the insurer's costs, `maint_expense_pp`,
  `annuity_admin_pp`, `comm_renew_rate`, and `expense_infl`, which raises the *Stückkosten*
  of its account too.
- **It rewrites its contract**, so a change for new business needs a row, or a model, of its
  own: the charges of its tariff's row, `zill_rate`, `alpha_zuz_rate`, `beta_prem`,
  `gamma_av` and `unit_cost_pp`; and, one for every policy, `zill_spread_y` and the capital
  a *Rentenfaktor* is quoted on, `rf_unit`.
- **It does not reach it**, being new business's alone: `acq_expense_pp`, `comm_init_rate`
  and every `factor` of *option_table.csv*.

`entry_age_min`, `omega_age_max`, `future_horizon_mth` and `roll_fwd_tol` bound what the
model takes and how close its checks close, and move no flow. `ann_freq` is 12, the
instalments of a year, and no other is taken.

## The model points

`model_point_table_sec.csv` is generated by `tools/gen_sec_points.py` from `Basis_DE_S` and
its table, and the tests regenerate it and compare, so no row is typed by hand:

| Points | What they are |
|---|---|
| 1–13 | the twins of `Basis_DE_S`'s thirteen points: ten issued at the valuation date, and the three it opened in force, point 6, 17 years in and paying, point 7, 12 years in and *beitragsfrei*, and point 8, 20 years in and drawing its annuity |
| 14, 15 | the anchor cell 125 months in, inside a policy year, and 264 months in, on the day of its *Rentenbeginn* |
| 16 | the monthly cell on its first anniversary, the year's *Beitragsfreistellungen* just made |
| 17 | the cell with the survivor's annuity, 100 months in |
| 18, 19 | two annuities in payment inside their *Rentengarantiezeit*: the ten-year one at month 250, between two anniversaries, and the twenty-year one with the survivor's annuity at month 300, on one |
| 20 | the *Einmalbeitrag* cell 30 months in, two instalments of its *Zillmerung* to come |
| 21 | the cell that converts at its guaranteed *Rentenfaktor*, in its last month before *Rentenbeginn* |
| 22 | the cell at the *Höchstbetrag*, in its last month of all |
| 23, 24 | the anchor cell issued 3 months after the valuation date, and the ten-year guarantee issued 7 months after it |

A restated point opens with what S carries into that month, its count among it, 0.979 of a
policy at month 125. From there on its counts and its contributions are S's. Its fund is
not, nor the annuity it buys: the *Stückkosten* inflate, and the declared path starts, at
the valuation date, where S's started at issue. A restated point also keeps S's
`conclusion_year`, 2026, so the points of this table share no one valuation date.

## Counts and timings

| Instant | `pols_if_at(t, …)` | |
|---|---|---|
| the month opens | `BEF_NB` | what month `t − 1` carried in; at `t = 0`, `pols_if_init()` |
| new business joins | `BEF_DECR` | plus `pols_new_biz(t)`: this is `pols_if(t)`, which weights the row |
| deaths have left | `AFT_DEATH` | what a *Beitragsfreistellung* is taken from |
| the month closes | `AFT_FREEZE` | the same number, for a *Beitragsfreistellung* moves a policy between the ledgers and removes none |

A point in force opens with its `policy_count` and has no new business. One issued at or
after the valuation date opens with none, and its `policy_count` arrives in its issue month
as `pols_new_biz(t)`, which alone bears the acquisition cost and the *Abschlussprovision*:
on a policy in force both are sunk. The acquisition cost is not inflated, however late the
issue, as in `basiclife/BasicTerm_SE`. Before issue every count and every cash flow is an
exact zero.

Deaths take the paying and the *beitragsfreie* policies at one rate, so the two ledgers are
shares of one count: `pols_paidup_share(y)` moves once a policy year, by the year's
*Beitragsfreistellungen*, and `check_pols_roll_fwd()` rolls each ledger forward on its own.

## Departures from Basis_DE_S

On a point issued at `t = 0` for one policy the model computes what `Basis_DE_S` computes,
in every cell the two share, in every month of the frame and every policy year to the end of
the mortality table. On the three points S opens in force it does too, but for one
commission, the second row below. What differs besides, and where:

| Cell | Here | Why |
|---|---|---|
| `proj_len()` | months from the valuation date; refuses a point at or past the end of the mortality table, or guaranteed beyond it, one the contract does not issue, a table the caches do not reach, and a Reference that is no number | S projected whatever it was given |
| `commissions(t)` | the renewal commission on month 0's *Beitrag* of a policy in force is paid | S pays it from its month 1, which spares the first policy year, and with it that *Beitrag* |
| `pols_gtd(t)`, `gtd_end_mth()` | on an annuity in payment the guarantee runs from *Rentenbeginn* and opens on `pols_gtd_init` | S counts it from the valuation date, with no continuation running; none of its points in payment has one |
| `pols_if_init()` | the count in force at the valuation date, 0 for new business | `BasicTerm_SE`'s meaning |
| `beitragssumme_pp()`, `prem_freq_load()`, `rf_option_factor()` | the point's own column in force | above |
| `prem_pp(y)`, `zuz_pp(y)`, `alpha_amort_pp(y)`, `unit_cost_pp(y)`, `prem_to_av_pp(y)` | 0 in a policy year begun before the valuation date | above |
| `decl_rate(y)`, `ann_bonus_rate(y)` | at `decl_year(y)`, and 0 in a policy year that ended before the valuation date | the valuation clock |
| `expenses(t)`, `commissions(t)` | acquisition on `pols_new_biz(t)` | S charged it at `t = 0` where `duration_init` is 0 |
| `proj_len_y()`, `ret_y()` | policy years from issue | S counts them from the valuation date, and `ret_y()` is below 0 there on an annuity in payment |
| `pols_paying(t)`, `pols_paidup(t)` | `pols_if(t)` times a share | S runs a recursion for each and adds them |
| `av_pu_at(y, timing)` | `av_pu_pp_at(y, timing)`, the account a *beitragsfreie* policy, times their number | S rolls the block's total, and divides it for `db_pu_pp` |
| `ann_pp(y)` | struck on `fund_at_conv_pp()`, the fund a policy | S divides the fund by the count |
| `mort_rate_base(t)` | reads the table, and refuses an age it does not give, naming the point | S read it through `mort_rate_at_age(x, y)`, and raised without a name |
| `claims(t, ALL)` | S's `claims(t)`, the three kinds together | a compiled cell takes no default of `None` |
| `check_net_cf_resid(t)` | formed from the cells | S reads a row of its report |
| `zill_spread_y` | a whole number of years, or refused | S would strike a part of a year as a whole instalment |
| `ann_freq` | 12, or refused | S divides the year's annuity by it and pays the instalment every month all the same: at 1 it pays point 8 the 7,200 € of a year in every month |

S's `duration_y(k)` and `mort_rate_at_age(x, y)` have no counterpart, and `ret_mth()` and
`gtd_end_mth()` stand for its `ret_t()` and `gtd_end_t()`, on the policy clock.

The shipped numbers agree to about 1e-14 rather than to the last bit: the sums are plain
loops here and `sum()` in S, which Python 3.12 made a compensated sum, and the two ledgers
round apart.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas. Cell by cell, at every argument a full sweep
evaluates, the compiled model computes what modelx computes, bit for bit: on the committed
points, on every row of the splice, at the contract's longest frames and where the caps
bind. The compile tests hold it so on x86-64, and to 1e-12 relative elsewhere.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py basisrente                    # in place
python build_sec_cy.py basisrente --out /tmp/basis   # elsewhere, with the CSVs
```

It exports the model to `Basis_DE_SEC_nomx/`, which runs without modelx, then compiles that
into `Basis_DE_SEC_nomx_cy/`, whose spaces are C extension types. It needs
`pip install modelx-cython` and a C compiler, and takes about a minute. The result imports
as a package from the directory that holds it, and reads the CSVs beside it:

```
>>> from Basis_DE_SEC_nomx_cy import mx_model as model
>>> model.Projection[13].result_cf()              # point 14, compiled
```

**Compiled, no cache is ever cleared.** An ItemSpace takes the References when it is made
and keeps what it computes until it is deleted, so set every Reference on a model just
imported, before anything is computed, where modelx would recompute.

### What compiling changed, and why

- **Inputs are vectors.** No projection cell reads a DataFrame. `Data` hands each point's
  attributes over as int64 or float64 vectors read at `idx`, and each table as an array
  indexed by the integers that key it: the attained age, the policy year, the valuation
  year, the tariff's row.
- **Text is decoded in `Data`.** The premium form, the *Zahlweise*, the tariff and the three
  scenario ids become the numbers they select, and so do the formatted numbers that key
  *option_table.csv*, `"10"` years and `"0.60"`. A text that selects nothing is refused
  there, naming every point that carries it.
- **Timings and kinds are int References** named as the strings they replace:
  `claims(t, DEATH)`, `av_pp_at(y, AFT_INT)`.
- **Sums are loops** and every branch of a cell returns one type, so every cell a projection
  runs is a C `double`, `long long` or `bint`. The three reports and `model_point()` stay
  Python: only a reader calls them.

### The sample and the spec

`sample_sec.py` is the run mx2cy types each cell from. It calls every cell on every
committed point.

`spec_sec.py` sizes each cell's C-array cache from the contract the model's own References
state, `entry_age_min` 18, `omega_age_max` 121 and `Data.future_horizon_mth` 120:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1370 | the month after the longest frame: from age 18 through 121, issued 120 months on |
| `t`, `timing` and `t`, `kind` | 1370 by 4 | the four codes of each |
| `y` | 106 | the year after age 121's |
| `y`, `timing` | 106 by 3 | an account's three instants |

`proj_len()` refuses a point outside those bounds in modelx as compiled, so no report runs
past a cache. Widen one, `entry_age_min` down or another up, and the sizes must be derived
again and the model rebuilt.

### What a compiled run needs

**The release.** A compiled ItemSpace is one C struct that holds every cell's cache, and
`del model.Projection[idx]` frees nothing by itself: an ItemSpace sits in reference cycles
only Python's cyclic collector frees. `run_sec.py --block` therefore collects after each
release, and a test holds that no point outlives its turn.

**Stack, not recursion limit.** A compiled chain of cells runs on the C stack. The deepest
call the contract allows, a cold `net_cf` in the last month of the longest frame, runs one
cell a month back to `t_entry()`, and a test runs it on a thread of 1 MiB, the stack Windows
gives a program's main thread.

### What it refuses

The compiled model refuses what modelx refuses, with the same message, which names the point
by its label: every rule of the tables above; a file with a missing column, a rate that is
no rate, a year or an age left out; a policy without the *Beitragssumme* its *Zillmerung*
still reads, `point_id 20: beitragssumme_pp_init must be a number above 0 while the
Zillmerung runs`, or with one far from its contributions; an age the mortality table does
not give, `point_id 2: mort_table.csv has no rate at age 35`; a point past the table,
`point_id 22: duration_mth 864 is at or past the end of the mortality table, policy month
864`, or guaranteed beyond it, `point_id 18: guarantee_period_y 120 runs past the last age
of mort_table.csv, 121`; one the contract does not issue, `point_id 1: entry_age 17 is below
entry_age_min, 18`; and a Reference that is no number, or lies outside its domain,
`mort_be_factor must be a number, 0 or more, not nan`. An argument past a cache raises
`IndexError` in the compiled model alone. An int Reference given a fraction is cut on the
compiled model as it is set, before any formula sees it: `future_horizon_mth` 2.5, which
raises in modelx, to 2, and `entry_age_min` 17.5, which in modelx keeps out a life of 17, to
17.

### Speed

`python tools/bench_sec_cy.py delib/basisrente` times one block run on three engines:
modelx, the export and the compiled model. Each runs the committed table repeated, in a
process of its own, projecting and releasing a point at a time as `run_sec.py --block` does.
`net_cf` is `net_cf(t)` summed over the frame, the projection alone, as
`basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is the report, which
builds a DataFrame for each point.

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 0.712 ms | 1.67 ms | 88 MB |
| export | 600 | 6.7 ms | 7.95 ms | 88 MB |
| modelx | 120 | 230 ms | 271 ms | 130 MB |

On `net_cf` the compiled model runs 9.4 times its export and 323 times modelx. Each time is
the fastest of three runs, on 4 vCPUs of an Intel Xeon at 2.10 GHz with Python 3.13 and gcc
13.3 at a load of 1.0 to 1.3, taken 2026-12-27; the engines agreed on the block's `net_cf`
to 1e-9.

## Tests

`tests/test_basisrente_de_sec.py` holds what this page says, and
`tests/test_model_conventions_de.py` and `tests/test_compiled_conventions_de.py` hold the
model to what every `_DE_SEC` model must do.

- **The twin identity**: on the ten new-business twins every cell of `Basis_DE_S`'s agrees
  at every argument its reports evaluate, so the worked example of
  [`technical-notes.md`](technical-notes.md) holds here with no number restated; and on the
  three in force every cash flow does, but for the commission above.
- **The opening columns** are what a projection written from the notes, and from no model,
  leaves at each restated point's month. Given a past that ran on another basis than
  today's, and a *Zillmerung* struck on more than the contributions to come, the cash flows
  from the valuation date on are that projection's too. A policy whose anniversary is still
  ahead, or whose *Rentenbeginn* is, brings the year before it closed, or gives one month
  fewer and has it closed. One stopped in its first year is held to a calculation by hand.
- **A contract stated in another way** pays what it pays: as two points, on a tariff of its
  own where its *Beitrag* was cut below a tenth, or, an immediate annuity, as concluded a
  year earlier.
- **The splice**: S's points, and five variants of them, with both options on an account in
  force, *Zuzahlungen* on an *Einmalbeitrag* with the rider, a paid-up policy with both, a
  *Rentenbeginn* inside the *Zillmerung* and a policy valued inside it, are restated in
  force at chosen months, the last before *Rentenbeginn*, the day itself and the first after
  it, and the first and last of a *Rentengarantiezeit* among them, and continue the S
  projection in every cell; with the declared path moved to the valuation date and the
  inflation of the unit costs off, whose clocks part. And every eleventh month of every S
  point, or every month on the full grid, opens on S's.
- **Future new business**: issued `k` months on, a point is the S projection `k` months on,
  behind exact zeros.
- **The count**: 2.5 times `policy_count` and `pols_gtd_init` is 2.5 times every flow and
  moves nothing per policy; the checks close on no policy and on a million, and each is
  False on a million for the fault it is there to find.
- **What a policy keeps**, and what of today reaches it, as above: every column and every
  Reference of the three lists is changed alone.
- **What is refused**, each by its whole message, in modelx and compiled; what an older book
  widens; and what is not asked for, because no cash flow of the point reads it, and is
  handed on as given.
- **The compiled model** against modelx, bit for bit, as above; its stack, its caches and
  its runner.
- **The committed table** is what `Basis_DE_S` generates, and every committed point computes
  what it computed when it was frozen.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #delib-std
<!-- END generated citation links -->
