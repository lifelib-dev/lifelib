# In-Force Implementation Notes

**Status:** Draft, 2026-12-23. `Riester_DE_SEC` is [`Riester_DE_S`](model.md) taught to
project from any valuation date. `Riester_DE_S` opens on policies in force, but only on a
policy anniversary. This model takes them on any day, saving, *beitragsfrei* or with their
annuity in payment, and beside them policies issued at the valuation date and policies to be
written in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what running
in force changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E`
for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`.

The product is closed to new business from 1 January 2027, the valuation date of the shipped
tables, and the contracts in force keep their rules ([`product-spec.md`](product-spec.md)).
So a book holds no policy issued on that date or after it: points 2, 24 and 25, issued then,
show the mechanics.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Riester_DE_S` on another time axis, and it reads `Riester_DE_S`'s assumption tables in
> place, every assumption unchanged: the subsidy's rules are the statute's, and every
> charge, factor, declared rate, expense and behavioural level is a **[std]**
> standardization. Replace them with company data before drawing any conclusion from the
> numbers.

## Run it

```bash
python products/riester_rente/run_sec.py            # point 1, saving, three years in force
python products/riester_rente/run_sec.py 21         # point 21, its annuity in payment
python products/riester_rente/run_sec.py --block    # every model point, summed
python products/riester_rente/run_sec.py 21 --cython # on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in a minute or two, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves is committed, and `.gitignore`
covers it.

Three lines to the same thing for point 21, from this directory:

```python
import modelx as mx
model = mx.read_model("Riester_DE_SEC")
model.Projection[20].result_cf()     # point 21, the table's twenty-first row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does: `Projection[20]` is point 21, and its `point_id()` says so. `result_cf()` has
`Riester_DE_S`'s fourteen columns with one row per month from the valuation date, `t = 0 …
proj_len() − 1`; `result_cf_annual()` sums it into policy years; and `result_acct()` is the
annual state behind it, the subsidy, the charges, the two accounts and the guarantee. Both
reports by year open on the policy year month 0 falls in, whose row holds what is left of
it.

## Two clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and `proj_len()` is the
  number of months from the valuation date to the end of the mortality table.
- **`duration_mth(t)`, the policy clock**, counts policy months from issue:
  `duration_mth_init() + t`, with `duration_mth_init()` read from the model point, the
  policy months begun before the valuation date. The contract runs on it, through
  `duration(t) = duration_mth(t) // 12`, `contract_year(t) = duration(t) + 1` and `age(t) =
  issue_age() + duration(t)`.

What the contract does once a year takes **`y`**, the 0-based policy year from issue: the
contribution, the *Zulage*, the charges, the interest, both accounts, the
*Beitragsgarantie*. `y_start()` is the policy year month 0 falls in. `y_next()` is the
first to open in month 0 or after it, whose contributions are the first to come.

`Riester_DE_S` counts months from the valuation date too, and years, its `k`, from there as
well: `y` is `k` plus the whole years a policy has been in force. One clock serves it
because all its policies stand on an anniversary. Inside a policy year the year of the
contract and the year of the calendar turn in two different months.

Point 21 is 286 months old: at `t = 0` it is ten months into contract year 24, at attained
age 70, and its frame has 482 rows. Point 24 is the new-business cell issued three months
after the valuation date: it is on the books from `t_entry() = 3`, rows 0 to 2 are zeros,
and its frame has 771.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the contribution year, the credit of its *Zulage* a policy year later, the two charges and the five years of the acquisition charge, the *Beitragsfreistellung*, the credit of interest, the surrender and transfer table, the attained age, the *Rentenbeginn* and the *Rentengarantiezeit* | the saver's earnings and the *Zulage* drivers, `val_year(y)`; the declared rate, `decl_year(y)`; the year the annuitants' mortality is improved to, `calendar_year(t)`; and expense inflation, `inflation_factor(t) = 1.02 ^ (t // 12)` |

**The paths go by years from the valuation date.** *income_schedule.csv*,
*zulage_schedule.csv* and *surplus_scenario.csv* hold what the saver earns and is entitled
to, and what the insurer declares in the years after it, the same years for every point. A
contribution reads the entitlement of the year it falls due in, and the earnings of the year
before that; where it falls due in the first year they are `income_init`. The interest of a
policy year is credited at the rate of the year the policy year closes in.

So does each policy meet those years where it stands. Point 14 is five months old. Its
interest falls due in month 6, at the rate of the first year. Its second contribution falls
due in month 7 and is struck on `income_init`, 42,000 €, and on the first year's children;
its third, in month 19, on the first year's earnings and the second year's children.

**They are the calendar's years where the valuation date is a 1 January**, as the shipped
one is. On another day a year of the paths holds the end of one and the beginning of the
next. Valued on 1 July 2027, a contribution due in September and one due the February after
it both read the first. Let *Kindergeld* end with 2027: both are struck on 475.00 € of
*Zulage* and are 1,205.00 €, where the second falls due in 2028, which grants 175.00 €, and
should be 1,505.00 €. Each point names its own paths: a policy whose contribution falls due
after the turn of the year is given an `income_id` and a `zulage_id` whose paths begin with
the later year, and one whose interest does, a `scenario_id` whose path does. The
improvement of the annuitants' mortality is one for all points, and on that day a
`valuation_year` of 2027.5 puts it between the two years.

Because row `t` is the same month for every point, the frames of a block line up and sum row
by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[i].result_cf()
          for i in range(len(model.Data.model_point_table()))]
block = pd.concat(frames).groupby(level="t").sum()
```

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Riester_DE_S`'s columns
but two, and eight of its own. The first two of the thirteen below are
`basiclife/BasicTerm_SE`'s:

| Column | Measured at | Meaning |
|---|---|---|
| `policy_count` | the start of month 0 for a point in force, before any event of the month; the issue month for any other | the policies in force at the valuation date, none that has ended by then, and past the *Rentenbeginn* those whose annuitant is alive; or the policies issued. Not necessarily whole |
| `duration_mth` | the valuation date | the policy months **begun before** it: positive in force, 0 for a policy issued on it or less than a month after it, `−k` for one issued `k` months after it, `k` at most `Data.future_horizon_mth`, 120 |

Month 0 is the policy's first month to begin on the valuation date or after it. A policy
whose tenth anniversary is the valuation date is 120, and pays its eleventh year's
contribution in month 0. So is one whose tenth anniversary is two weeks after it. One whose
tenth anniversary was two weeks before it is 121, has paid that contribution, and pays its
next at `t = 11`; one issued two weeks before it is 1, its first contribution and its
acquisition cost behind it.

The other eleven are what a policy in force brings with it as month 0 opens, before anything
that falls in it. They are per policy but for the count, and 0 on any other, `income_init`
aside. The first five are `Riester_DE_S`'s:

| Column | What it is | Why today's basis cannot give it |
|---|---|---|
| `dk_pp_init` | the *Deckungskapital*, with its sign: it stands below 0 in the first years of a contract whose charges exceed its contributions | the contributions, charges and interest of the years behind it |
| `surplus_pp_init` | the *Überschussguthaben* beside it | the declarations of the years behind it |
| `guar_pp_init` | the *Beitragsgarantie*: the contributions and *Zulagen* credited, less what a rider carved out and what an *Eigenheimbetrag* or a *Versorgungsausgleich* has taken off it | the contributions as they were paid |
| `zulage_init_pp` | the *Zulage* in flight: the one the last contribution year has earned, credited on the first policy anniversary at the valuation date or after it | granted on the law, the earnings and the contribution of that year |
| `income_init` | the earnings the first contribution to come is struck on, where it falls due within a year; a policy still to be issued needs it too | they are the year before the path's first |
| `prem_freq_load_init` | the *Ratenzuschlag* multiplier the contract pays, by its own tariff, 1.03 for 3 % | a term of the contract: a surcharge changed since is new business's |
| `annuity_month_pp_init` | the monthly annuity in payment | struck at the *Rentenbeginn*, on the capital and the *Rentenfaktor* of that day |
| `pols_conv_init` | the policies a running *Rentengarantiezeit* pays, all that reached the *Rentenbeginn*: those of `policy_count` and those whose annuitant has died since. A count of its own like `policy_count`, and no share of it | the dead among them, whom `policy_count` leaves out |
| `zulage_cum_pp_init` | the *Zulagen* credited so far | the years behind it |
| `pool_gefoerdert_pp_init`, `pool_ungefoerdert_pp_init` | the subsidised contributions credited so far, the *Zulagen* among them, and the unsubsidised | the same |

The last three open the totals a contract keeps for its tax statement and for the
*Rückzahlungsbetrag*. They are diagnostics, and enter no cash flow.

**What an account column holds goes by `duration_mth`, and not by the date.** Everything
annual on this contract falls when a policy year opens, but the interest, which closes it.

- **On a multiple of 12** month 0 opens a policy year, and the columns hold the balances
  that year opens on. The interest and the surplus of the year before are in them; the
  contributions, the *Zulage* and the charges of month 0 are not. `zulage_init_pp` is what
  the year before has earned, and is credited in month 0. That is a policy on its
  anniversary, and also one whose anniversary is less than a month ahead. On the valuation
  date the interest of the second is still to be made, and no month of the projection makes
  it: its balances are brought forward to the anniversary.
- **On any other number** a policy year is under way. Its contributions are paid and its
  charges are taken, and the columns hold the balances after them and before the year's
  interest. `zulage_init_pp` is what that year has earned. Point 14, five months old, has
  paid 1,205.00 € and borne 228.20 € of charges: `dk_pp_init` is 976.80 € and `guar_pp_init`
  1,205.00 €, and the 475.00 € of `zulage_init_pp` are credited at `t = 7`, with its second
  contribution.

An extract that has the balances before the close can give a policy in the last month of its
policy year one month fewer, `12k − 1`. Month 0 then credits the year's interest, at the
first rate of the declared path, and month 1 opens the next year; no contribution is taken
twice. Two weeks before its first anniversary the contract of point 14 is 12, with 979.24 €
in `dk_pp_init` and 20.02 € in `surplus_pp_init`, or it is 11, with 976.80 € and 0. Given as
12 with 976.80 € and 0, it lacks the year's 22.47 € for good.

The same holds at the *Rentenbeginn*. A policy on it, or less than a month before it, has
not been converted yet: its last *Zulage*, its conversion and its first instalment are month
0's, and it has no annuity to give. Point 20 is such a policy. Point 18 is 119 months old
and reaches its own at 120: it brings the balances before the close of its last year, and is
converted in month 1.

**A saver who pays by instalment is taken to have paid the year.** The contributions of a
policy year are taken whole in the month it opens, the surcharge with them, as in
`Riester_DE_S`. So the columns of a policy with a year under way hold them whole, however
many of the instalments are paid: in the account after all the year's charges, in the
guarantee, and in the *Zulage* they earn. The instalments still due are in the account and
in no month of `premiums`. An account that holds only those paid is too low by the others,
less the charges on them. Point 16 pays monthly and is five months into its eighteenth year.
Its 29,766.62 € of *Deckungskapital* hold that year's 1,793.39 €, of which seven
instalments, 1,046.14 €, are still due. The next premium the model collects is the
nineteenth year's, at `t = 7`.

**A column is asked for where a cash flow reads it.** Elsewhere it may be blank, or hold
what the administration system holds:

- the terms of the contribution, its two paths and `prem_freq_load_init`, while the saver's
  contributions are still to come; `bfs_year` and `rider_prem_pp` while a contribution year
  is, paid up or not;
- `income_init` where the first of those contributions falls due within a year of the
  valuation date;
- `beitragssumme` on a policy not in force, and on one in force until the last acquisition
  charge is taken;
- the *Rechnungszins* and the declared path while interest is still to be credited;
- the two accounts, the guarantee and the *Zulage* in flight, with every term the
  *Rentenbeginn* reads, until it is past;
- `annuity_month_pp_init` once it is, and `pols_conv_init` in the *Rentengarantiezeit*;
- the three running totals nowhere: a blank opens them at 0.

A number nothing asks for is handed on as it is given, in its column's range or not;
anything else, a blank among it, as 0, and in `bfs_year` as −1.

`Riester_DE_S`'s `pols_if_init` is `policy_count` here, and its `duration_init`, in whole
years, is replaced by `duration_mth`. Its `bfs_year` counted from the valuation date and
counts from issue here, as every policy year does: point 10, a year old, stops paying on its
fourth anniversary, which was S's year 3. The other columns carried over mean what they mean
there, and `issue_age` is the age at **issue**.

**What the extract must hold for the projection to be the contract's:**

- **The contract as it stands.** The contribution, the rider, the surcharge, the
  *Rentenbeginn* and the terms of the payout are read for what is still to come. A contract
  changed since its issue is given with what it pays and promises now; what it paid before
  is in its accounts and its guarantee. An *Eigenheimbetrag* or a *Versorgungsausgleich* has
  lowered both. With 5,000 € taken off each, point 18 converts 16,000.00 €; with its
  guarantee left at the contributions credited it would convert 21,000.00 €.
- **Its `beitragssumme`** as the acquisition charge was struck on it, whatever the
  contribution has become since. Each contract year left to the fifth takes a fifth of 2.5 %
  of it, and nothing else reads it in force. A contract that bears another charge is given
  200 times the charge of a year, and one that bears none 0.01. From the sixth year on there
  is none, so the charge on an increase made since cannot be stated.
- **What the year of its conclusion decided.** The *Rechnungszins* and the guaranteed
  *Rentenfaktor*, which may be by sex on a contract of before 2006, are its columns. So is
  the *Rentenbeginn*, which is at 62 or later, or at 60 or later on a contract of before
  2012. The model asks for no year of conclusion, and checks none of the three against it. A
  contract that guarantees no *Rentenfaktor* is given 1, and today's strikes its annuity.
- **The premium of a rider as 0, where it is a fifth of all contributions or less**, its own
  and the *Zulagen* among them. The statute then guarantees the contributions and *Zulagen*
  without it, and so does the model on a `rider_prem_pp` of 0, a column nothing but the
  guarantee reads. The premium itself would lower the guarantee by its whole amount, as in
  `Riester_DE_S` (below). For a larger rider 0 leaves the guarantee short, each year, of the
  premium less a fifth of all contributions: at point 9, of 400 − 240 = 160.00 €. No cash
  flow reads the guarantee before the *Rentenbeginn*, so on a policy in force `guar_pp_init`
  can hold in advance what the years to come will lack. Whatever the column holds, the
  *Mindesteigenbeitrag* is tested on the contribution without the rider's premium.
- **A *Rentenbeginn* on an anniversary**, `rentenbeginn_age − issue_age` years after the
  issue. One still to come is taken there. In payment `duration_mth` is 12 times those years
  and the months begun since the annuity did, whichever month of a policy year that was, and
  the annuitant's age turns with the years of the annuity. One that began in month 246 and
  has been paid for 46 months is given 286, as point 21 is, and 74 months of its ten years
  are left. By its months from the issue, 292, it would have 68.
- **One tariff.** The charges, the *Stornoabzug*, the charge on a transfer and the caps are
  References of `Projection`, one value for every point, as in `Riester_DE_S`. A book
  written on two tariffs runs as two models.
- **No commuted contract.** One paid off as a *Kleinbetragsrente* is no longer in force.

`Data.model_point_table()` checks the whole table as it is read, and names every point at
fault: a column missing, a number that is not one its column can hold, a `point_id` given
twice, a *Rentenbeginn* no later than the issue, a `bfs_year` of 0 or past the
*Rentenbeginn*, an opening state on a policy that is not in force, and one that contradicts
itself. An annuity before the *Rentenbeginn*, an *Überschussguthaben* before the first
anniversary, and a guarantee that pays fewer annuities than there are annuitants are each
refused; the counts are compared to 1 %, so an extract may round them. The table needs none
of the three columns the generator adds, `row_kind`, `source_policy_id` and `source_mth`,
which no formula reads. `Projection.proj_len()` refuses a point the tables cannot follow to
its end: one whose *Rentenbeginn* lies past `omega_age`, the last age of the mortality
tables, or whose *Rentengarantiezeit* outlasts them.

**A 0 is refused where the contract has an amount**, because it is what an extract holds
that leaves the amount out: a *Deckungskapital* and a guarantee up to the *Rentenbeginn*, a
contribution while contributions are still to come, a guaranteed *Rentenfaktor*, an annuity
in payment, and a *Beitragssumme* while it is charged, which `proj_len()` asks for in force.
An amount that is 0 in truth is given as 0.01, which costs the projection a cent or two:
the `beitragssumme` of a contract that bears no acquisition charge, or the account of one
whose capital has been withdrawn whole or used up by its charges.

**A number in another unit is refused where its range or the model shows it.** A surcharge
given as 0.03 or 103, a `contrib_ratio` given as 100, a *Teilkapital* given as 30, a
*Rentenfaktor* given for one euro of capital and a `bfs_year` given as a year of the
calendar lie outside their ranges. A guaranteed *Rentenfaktor* is held to today's as well,
`rentenfaktor_curr()`: `proj_len()` refuses one below a third of it, or above three times
it. Point 1's is 27.95 €, so neither 2.90 €, the factor on 1,000 €, nor 348.00 €, a year's,
is taken for its 29.00 €. The other amounts are taken as they are: those of one policy and
not of the block, a year's contribution and rider, and a month's annuity.

**Three bounds say which contracts the model takes**, and an older book may hold others. In
modelx a bound is a Reference, and to widen it is to set it. The caches of the compiled
model have a fixed length, so there it takes the sizes of `spec_sec.py` and a rebuild too:

| Bound | Ships at | What widening it takes besides |
|---|---|---|
| `Projection.issue_age_min` | 16, the first age of *mort_table_accum.csv* | rows of that table for the younger ages a projection still passes through, none where the saver is 16 by the valuation date; the sizes by `t`, `y` and `j` |
| `Projection.omega_age` | 110, the last age of both mortality tables | rows of both from 110, whose rate ships at 1, to the year before the new last age; the sizes by `t`, `y`, `x` and `j` |
| `Data.future_horizon_mth` | 120, how far ahead a policy may be issued | the sizes by `t` and `j` |

The other bounds are rows, and a contract that runs past them is refused by the file's name
and the year or the age it lacks: sixty contract years in *lapse_table.csv*, sixty years
from the valuation date in *income_schedule.csv* and *zulage_schedule.csv* and ninety in
*surplus_scenario.csv*, and the ages from 55 on in *annuity_mort_table.csv*.

## What a policy in force keeps, and what of today reaches it

**The *Zulage* in flight is the policy's.** It was earned by a contribution already paid, on
the law and the earnings of its year. Let the *Grundzulage* be 250 € in place of 175 €:
point 14 is still credited 475.00 € at `t = 7`. The contribution due that day falls from
1,205.00 € to 1,130.00 €, because the statutory minimum is net of the year's entitlement,
and what it earns, credited from `t = 19` on, is 550.00 €.

**The contribution keeps its surcharge.** `prem_freq_load()` returns the column on a policy
in force, and reads *freq_loading.csv* only where a policy is issued at the valuation date
or after it. Whatever is charged for monthly payment today, point 16 pays the 3 % of its own
tariff.

**The accounts stand, and earn from there on.** The *Rechnungszins* is the point's. The
declared rate is today's, from the next credit on.

**A *Rentenbeginn* ahead is struck today, and one behind is not struck again.** Points 1 and
21 are one contract, three years old and almost twenty-four. Let the margin in today's
*Rentenfaktor* be 20 % in place of 30 %. The factor rises from 27.95 to 31.94, above the
29.00 guaranteed, and the annuity point 1 will draw from 92.89 € to 102.30 € a month; point
21 goes on drawing its 92.89 €. Let the threshold of the *Kleinbetragsrente* be 100 € a
month. Point 1 will be paid its capital in one sum; point 21 stays in payment, because the
threshold is tested once. Where the *Rentenbeginn* is past, `is_converted()`, the cells that
convert the account are 0, and the accounts with them.

**The *Rentengarantiezeit* pays the policies converted.** Point 21 has 0.745939 of a policy
in force and pays 0.767588 annuities, the dead's among them, to `t = 73`. From `t = 74`, ten
years after its *Rentenbeginn*, it pays its 0.671644 survivors. An annuity whose annuitant
has died in the guarantee is a point with a `policy_count` of 0, and is paid to its end.

What of today reaches a policy, table by table and Reference by Reference:

| On a policy | What moves it |
|---|---|
| with contributions to come | the earnings and the *Zulage* drivers, on their paths; the three amounts and the bonus of §§ 84 and 85 EStG, the 4 % and the *Sockelbeitrag* of § 86 and the ceiling of § 10a |
| with a contribution or a *Zulage* to be credited | the administration charge on it, and the renewal commission |
| before its *Rentenbeginn*, paid up or not | the declared rates; the acquisition charge, to the fifth contract year; the fixed administration charge; the cap on what a rider takes out of the guarantee; the rates of death, surrender and transfer, and the best-estimate factor of the first; the *Stornoabzug* and the charge on a transfer; the maintenance expense and its inflation |
| the same, at the *Rentenbeginn* | the *Schlussüberschuss* and the *Bewertungsreserven*, the cap on the *Teilkapital*, the threshold of the *Kleinbetragsrente*, and today's *Rentenfaktor*: its interest, its margin and its correction for instalments |
| that is to be paid an annuity, or is paid one | the annuitants' mortality and its improvement, with the base year and the valuation year it counts from, and their best-estimate factor; the expense of a year of payment |
| of any kind | the expense of a death, a surrender or a transfer; and `omega_age`, the last age of the mortality tables |
| not issued yet, alone | *freq_loading.csv*, the acquisition expense and the initial commission |

## The model points

`model_point_table_sec.csv` is generated by `tools/gen_sec_points.py` from `Riester_DE_S`
and its table, and the tests regenerate it and compare, so no row is typed by hand:

| Points | What they are |
|---|---|
| 1–13 | the twins of `Riester_DE_S`'s thirteen points: point 2 issued at the valuation date, and twelve that `Riester_DE_S` already opened one to nine years in force |
| 14 | the contract of point 2, five months old |
| 15 | the rider cell, 41 months in |
| 16 | the monthly payer on the older *Rechnungszins*, 209 months in |
| 17 | the paid-up cell, four months after its *Beitragsfreistellung* |
| 18 | the cell on the low declared rate, a month before its *Rentenbeginn*, where the guarantee binds |
| 19 | the *Sockelbeitrag* cell, four months before its own, where it will be commuted |
| 20 | the anchor cell on its *Rentenbeginn* |
| 21 | the anchor cell 46 months into payment, inside a policy year and inside its *Rentengarantiezeit* |
| 22 | the cell with an unsubsidised contribution beside the subsidised, in payment, past its guarantee |
| 23 | the cell that saves longest, four months into payment |
| 24, 25 | the contract of point 2, issued 3 and 15 months after the valuation date |

Points 1 and 3 to 13 open with S's columns. S has none for the three running totals and
opens them at 0 whatever the policy's age, and so do these points; an extract gives what has
been credited.

A restated point opens with what S carries into that month, its count among it, 0.904 of a
policy at point 16. From there on it is a contract of today, and no longer S's projection:
its paths begin at their first year, and its calendar at 2027, where S's had moved on. The
next contribution of point 16 is struck on the 50,193.89 € S gave it for the year before,
and the one after it on 42,840.00 €, the earnings of the path's first year.
The tests move the paths with the rows, and there a restated point continues S to the end.

## Counts and timings

| Instant | `pols_if_at(t, …)` | |
|---|---|---|
| the month opens | `BEF_NB` | what month `t − 1` carried in; at `t = 0`, `pols_if_init()` |
| new business joins | `BEF_DECR` | plus `pols_new_biz(t)`: this is `pols_if(t)`, which weights the row, its contribution and its *Zulage* |
| the month closes | `AFT_DECR` | after deaths, surrenders, transfers and, at the *Rentenbeginn* of a contract too small to be paid out by the month, the commutations |

A point in force opens with its `policy_count` and has no new business. One issued at or
after the valuation date opens with none, and its `policy_count` arrives in its issue month
as `pols_new_biz(t)`, which alone bears the acquisition expense and the initial commission:
on a policy in force both are sunk. The expense is not inflated, however late the issue, as
in `basiclife/BasicTerm_SE`. Before issue every count and every cash flow is an exact zero.

The annuity is paid on `pols_annuity_pay(t)`: the policies converted, `pols_conv()`, in the
*Rentengarantiezeit*, and `pols_if(t)` after it. An amount of a policy year is weighted by
the policies in force in that year's first month of the projection, `t_year(y)`.

## Departures from Riester_DE_S

On a point issued at `t = 0` for one policy the model computes what `Riester_DE_S` computes,
in every cell the two share, in every month of the frame and every policy year to the end of
the mortality table. On S's twelve points in force it does so too but for the maintenance
expense, and `net_cf` with it: inflation starts at the valuation date here, and at issue
there. What differs besides, and where:

| Cell | Here | Why |
|---|---|---|
| `proj_len()` | months from the valuation date; refuses a point at or past the end of the mortality table, one the contract does not issue, and a Reference that is no number | S projected whatever it was given |
| `pols_if_init()` | the count in force at the valuation date, 0 for new business | `BasicTerm_SE`'s meaning |
| the cells of a year | take `y`, the policy year from issue, where S's took `k`, the projection year | above |
| `eigenbeitrag_pp(y)`, `zulage_granted_pp(y)`, `zulage_pp(y)`, the charges of year `y` | 0 in the policy year under way at the valuation date | they are in the opening columns |
| `income_ref(y)`, `zulage_entitlement_pp(y)`, `decl_rate(y)` | read their path at the year after the valuation date the contribution, or the interest, falls due in | above |
| `prem_freq_load()`, `zulage_cum_pp(y)`, `pool_gefoerdert_pp(y)`, `pool_ungefoerdert_pp(y)` | open on the point's column; S read the first from the table and opened the others at 0 | above |
| `account_conv_pp()`, `capital_conv_pp()`, `ann_factor()`, the *Rentenfaktoren*, `teilkapital_pp()`, `annuity_capital_pp()` and what they are formed of | 0 on a policy past its *Rentenbeginn* | above |
| `annuity_month_pp()`, `pols_conv()`, `is_kleinbetrag()` | the two columns and False there | above |
| `expenses(t)` | maintenance inflated by `inflation_factor(t)`, on `t` | the valuation clock |
| `expenses(t)`, `commissions(t)` | acquisition on `pols_new_biz(t)` | S charged it at `t = 0` of a point whose `duration_init` is 0 |
| `annuity_mort_rate(x, j)` | takes the years `j` after the valuation year, where S took the calendar year; and is at most 1 | a cache counts from 0; a table improved backwards from its base year passes 1 |
| `mort_rate_at_age(x)`, `annuity_mort_rate(x, j)`, `lapse_rate(t)`, `transfer_rate(t)` and the three that read a path | refuse an age or a year their table does not give, naming the point | S raised without a name |
| `claims(t, ALL)` | S's `claims(t)`, the six kinds together | a compiled cell takes no default of `None` |
| `check_net_cf_resid(t)` | formed from the cells | S read a row of its report, which a compiled cell cannot |
| the checks but `check_pols_roll_fwd()` | allow `roll_fwd_tol` of the amounts they compare, those of the block where the residual is the block's and of one policy where it is a policy's | S allowed it of the guarantee of one policy, whatever the count; and an annuity in payment is asked for no guarantee |
| `contrib_extra_pp_y(y)`, `pols_commute(t)` | cells of their own | S formed the first anew wherever it read it, and the second inside its check |

S's `k_conv()` and `proj_len_y()` are `y_conv()` and `y_end()` here, counted from issue. Its
`proj_year(t)`, the year in which month `t` reads the cells of a year, is `duration(t)`; its
`duration_y(k)` is `y` itself; and its `calendar_year_y(k)` has no counterpart, because a
policy year may lie in two years of the calendar.

**What S does with these is kept**, and a user of either model should know it:

- A rider lowers the guarantee by its whole premium. The statute guarantees all
  contributions, the rider's premium among them, and takes that premium off them up to a
  fifth of them all: § 1 Abs. 1 Satz 1 Nr. 3 AltZertG, quoted at R1 of
  [`sources.md`](sources.md). `guar_pp(y)` takes the same off the contributions without it.
  Point 9 pays 625.00 € a year, is credited 175.00 € and has a rider of 400.00 €. Its
  guarantee should rise by 1,200 − 240 = 960.00 € a year and rises by 560.00 €, to
  13,095.00 € at the *Rentenbeginn* and not 19,895.00 €. The *Schlussüberschuss* struck on
  it is 261.90 € for 397.90 €, and the annuity 43.06 € a month for 43.34 €. On the `low`
  path the statute's guarantee binds: it converts 19,895.00 €, pays 5,968.50 € at once and
  40.39 € a month. The model's does not: it pays off the 17,523.80 € of the account as a
  *Kleinbetragsrente*. Pitfall 8 of [`technical-notes.md`](technical-notes.md) states the
  same reading, and that a rider past the cap lowers the guarantee no further, where each
  further euro lowers it by 20 cents.
- An account below 0 is credited, and paid, like any other. A saver who pays a tenth of the
  minimum on point 2's contract stands below 0 for five years, and a death or a surrender in
  them is a negative claim. No shipped point has one.
- A rate declared below the *Rechnungszins* credits less than the guaranteed interest, and
  drives the *Überschussguthaben* below 0. The shipped `low` path pays 0.5 %, and point 3 is
  guaranteed 0.9 %; no shipped point puts the two together.
- `guar_carve_out_pp(y)` goes on after a *Beitragsfreistellung*, so the guarantee of a
  paid-up contract with a rider falls every year once its last *Zulage* is credited. No
  shipped point has both.
- `garantieluecke_pp(y)` after the *Rentenbeginn* is the whole frozen guarantee, on which
  nothing is owed any more.
- `is_kleinbetrag()` commutes an annuity of 39.55 € a month or less, 1 % of the monthly
  *Bezugsgröße*, where § 93 Abs. 3 EStG says 1.5 %; and it tests the annuity left after the
  *Teilkapital*, where the GDV's model wording tests it before. The first commutes too few
  contracts and the second too many. [`technical-notes.md`](technical-notes.md) records
  both, and takes the second for too few as well.

Most of the input this model refuses, as above, S computes with. Two of the refusals take
away something S can state. One is a `zulage_lag` other than 1: the *Zulage* in flight is
one year's. S runs with a lag of 0, against its own check, and raises `KeyError` on one of
2. The other is a `bfs_year` of 0 while a contribution year is to come: counted from issue
it is a contract that never paid a contribution, and an extract may hold it for one that is
not paid up, which is -1.

On the point both models issue at the valuation date the shipped numbers are the same to the
last bit, two residuals aside, which are roundings about 0.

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
python build_sec_cy.py riester_rente                     # in place
python build_sec_cy.py riester_rente --out /tmp/riester  # elsewhere, with the CSVs
```

It exports the model to `Riester_DE_SEC_nomx/`, which runs without modelx, then compiles
that into `Riester_DE_SEC_nomx_cy/`, whose spaces are C extension types. It needs
`pip install modelx-cython` and a C compiler, and takes a minute or two. The result imports
as a package from the directory that holds it, and reads the CSVs beside it:

```
>>> from Riester_DE_SEC_nomx_cy import mx_model as model
>>> model.Projection[20].result_cf()              # point 21, compiled
```

**Compiled, no cache is ever cleared.** An ItemSpace takes the References when it is made
and keeps what it computes until it is deleted, so set every Reference on a model just
imported, before anything is computed, where modelx would recompute.

### What compiling changed, and why

- **Inputs are vectors.** No projection cell reads a DataFrame. `Data` hands each point's
  attributes over as int64 or float64 vectors read at `idx`, and each table as an array
  indexed by the integers that key it: the mortality tables by attained age and the exits by
  contract year, padded from 0, and the three paths by path and year. An age or a year
  outside its table is refused by the one cell that reads it.
- **Text is decoded in `Data`.** The contribution form, the payment frequency and the three
  path ids become the numbers they select, and a text that selects nothing is refused there,
  naming every point that carries it. The sex enters no rate, and is a label.
- **Timings and kinds are int References** named as the strings they replace:
  `claims(t, DEATH)`, `av_total_pp_at(y, AFT_INT)`.
- **Sums are loops** and every branch of a cell returns one type, so every cell a projection
  runs is a C `double`, `long long` or `bint`. The reports, `model_point()` and the label
  accessors stay Python: only a reader calls them.

### The sample and the spec

`sample_sec.py` is the run mx2cy types each cell from. It calls every cell on every
committed point, and the labels once more on a copy whose labels are blank, so that they
compile to Python objects and return a blank as modelx does.

`spec_sec.py` sizes each cell's C-array cache from the contract the model's own References
state, `issue_age_min` 16, `omega_age` 110 and `Data.future_horizon_mth` 120:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1262 | the second month after the longest frame: an age of 16 issued 120 months on and projected to the end of the year at 110 |
| `t`, `timing` and `t`, `kind` | 1262 by 7 | the six kinds of claim and their total |
| `y` | 97 | the policy year after the last, and the balance that year closes on |
| `y`, `timing` | 97 by 3 | the three instants of an account |
| `x` | 111 | attained age 110 |
| `x`, `j` | 111 by 105 | that age, and the years after the valuation date the longest frame reaches |

`proj_len()` refuses a point outside those bounds in modelx as compiled, so no report runs
past a cache. Widen a bound, and the sizes must be derived again and the model rebuilt.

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
by its label: every rule on the model point table; a file with a missing column, a rate that
is no rate, a run of ages or years with a gap; an age or a year a table does not give,
`point_id 1: mort_table_accum.csv has no rate at age 61`; a point past its horizon,
`point_id 22: duration_mth 768 is at or past the end of the mortality table, policy month
768`; one the contract does not issue, `point_id 2: issue_age 15 is below issue_age_min,
16`; one in force without the *Beitragssumme* it is still charged on; one whose guaranteed
*Rentenfaktor* is far from today's; and a Reference that is no number, or lies outside its
domain, `mindest_rate must be a number from 0 to 1, not nan`. An argument past a cache
raises `IndexError` in the compiled model alone. An int Reference given a fraction is cut to
a whole number on the compiled model as it is set, before any formula sees it: a
`zulage_lag` of 1.5 is 1 there, an `omega_age` of 109.5 is 109 and a
`Data.future_horizon_mth` of 2.5 is 2, where modelx stops on all three.

### Speed

`python tools/bench_sec_cy.py delib/riester_rente` times one block run on three engines:
modelx, the export and the compiled model. Each runs the committed table repeated, in a
process of its own, projecting and releasing a point at a time as `run_sec.py --block` does.
`net_cf` is `net_cf(t)` summed over the frame, the projection alone, as
`basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is the report, which
builds a DataFrame for each point.

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 0.563 ms | 1.64 ms | 89 MB |
| export | 600 | 6.61 ms | 7.95 ms | 89 MB |
| modelx | 125 | 216 ms | 255 ms | 134 MB |

On `net_cf` the compiled model runs 11.7 times its export and 383 times modelx. Each time is
the fastest of three runs, on 4 vCPUs of an Intel Xeon at 2.10 GHz with Python 3.13 and gcc
13.3 at a load of 1.0 to 1.1, taken 2026-12-27; the engines agreed on the block's `net_cf`
to 1e-9.

## Tests

`tests/test_riester_rente_de_sec.py` holds what this page says, and
`tests/test_model_conventions_de.py` and `tests/test_compiled_conventions_de.py` hold the
model to what every `_DE_SEC` model must do.

- **The twin identity**: on the new-business twin every cell of `Riester_DE_S`'s agrees at
  every argument its reports evaluate; and on every one of S's points, with expense
  inflation off, every cell and both annual reports.
- **The splice**: S's points, and five variants of them, are restated in force at chosen
  months, on both sides of a *Beitragsfreistellung*, of the *Rentenbeginn* and of the end of
  the guarantee among them, and continue the S projection in every cell. The variants carry
  a *Beitragsfreistellung* inside the years of the acquisition charge and one after them, a
  commutation, a rider, a level contribution, a lifelong annuity without a guarantee,
  accounts below 0 and a contract of two years. The earnings, the children and the declared
  rates are of no two years alike; expense inflation and the annuitants' improvement, whose
  clocks part, are off, and tested apart. And every eleventh month of every S point, or
  every month on the full grid, opens on S's.
- **Future new business**: issued `k` months on, a point is the S projection `k` months on,
  behind exact zeros.
- **The two lags**, the paths and the calendar across a valuation date inside a policy year,
  in figures worked by hand; and the policy year under way, cell by cell.
- **The month before an anniversary**: a policy given at the anniversary, its balances
  brought forward, and the same given one month fewer, with those before the close, are one
  contract a month apart, saving, paid up and at its *Rentenbeginn*. And a monthly payer's
  year is collected once, as it opens.
- **The count**: 2.5 times the two counts is 2.5 times every flow and moves nothing per
  policy; the checks close on no policy and on a million.
- **The checks**: each is False on a small fault of its own kind, for one policy and for a
  million.
- **What a policy keeps**: today's payout basis and surcharges, which move no annuity in
  payment and no contribution in force; and a guarantee paid on where no annuitant lives.
- **What of today reaches a policy**: every number of the tariff and the basis, a Reference
  or a column of a table, moves the policies of the table above and no other.
- **What an extract states another way**: a rider's premium of a fifth or less as 0,
  against the statute's guarantee worked by hand; an amount of 0 as 0.01, against S, which
  takes the 0; an annuity that began inside a policy year; and paths that begin with the
  later year of the calendar.
- **What is refused**, each by its whole message, in modelx and compiled; what is not asked
  for, because no cash flow of the point reads it, from which month on; and the three
  bounds, each widened as the table above says.
- **The compiled model** against modelx, bit for bit, as above; its stack, its caches and
  its runner.
- **The committed table** is what `Riester_DE_S` generates, and every committed point
  computes what it computed when it was frozen.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #delib-std
<!-- END generated citation links -->
