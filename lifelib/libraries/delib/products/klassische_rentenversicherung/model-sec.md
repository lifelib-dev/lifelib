# In-Force Implementation Notes

**Status:** Draft, 2026-12-23. `RV_DE_SEC` is [`RV_DE_S`](model.md) taught to project from a
valuation date. Besides policies issued at that date, it takes policies already in force
there, paying premiums, *beitragsfrei* or with their annuity in payment, and policies to be
written in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what running
in force changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E`
for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `RV_DE_S` on another time axis, and it reads `RV_DE_S`'s assumption tables in place, every
> assumption unchanged: the contractual mechanics are sourced, and every charge, factor,
> expense and behavioural level is a **[std]** standardization. Replace them with company
> data before drawing any conclusion from the numbers.

## Run it

```bash
python products/klassische_rentenversicherung/run_sec.py            # point 1, new business
python products/klassische_rentenversicherung/run_sec.py 21         # point 21, in payment
python products/klassische_rentenversicherung/run_sec.py --block    # every point, summed
python products/klassische_rentenversicherung/run_sec.py 21 --cython # the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in a minute or two, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves is committed, and `.gitignore`
covers it.

Three lines to the same thing for point 21, from this directory:

```python
import modelx as mx
model = mx.read_model("RV_DE_SEC")
model.Projection[20].result_cf()     # point 21, the table's twenty-first row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does: `Projection[20]` is point 21, and its `point_id()` says so. `result_cf()` has
`RV_DE_S`'s ten columns with one row per month from the valuation date, `t = 0 …
proj_len() − 1`; `result_cf_annual()` sums it into policy years; and `result_pols()` is the
annual state behind it, the rates, the premium and its charges, the accounts, the surrender
value and the death benefit, from the policy year under way at the valuation date on.

## Two clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and `proj_len()` is the
  number of months from the valuation date to the terminal age.
- **`duration_mth(t)`, the policy clock**, counts policy months from issue:
  `duration_mth_init() + t`, with `duration_mth_init()` read from the model point, the
  policy months begun before the valuation date. It is `RV_DE_S`'s `t`, and the contract
  runs on it, through `duration(t) = duration_mth(t) // 12`, `policy_year(t) = duration(t) +
  1` and `age(t) = issue_age() + duration(t)`.

What the contract does once a year takes **`k`**, the 0-based policy year from issue, as in
`RV_DE_S`: the premium and its charges, the two accounts, the § 169 floor, the surrender
value, the *Überschussrente*. `k_start()` is the policy year month 0 lies in, or opens.

Point 6 is 240 months in force: at `t = 0` it is in policy year 21, at attained age 62, and
its frame has 708 rows. `RV_DE_S` runs the same policy from its month 240 to its month 947,
in rows labelled so. Point 24 is the *Einmalbeitrag* cell issued five months after the
valuation date: it is on the books from `t_entry() = 5`, rows 0 to 4 are zeros, and its
frame has 797.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the premium and its *Dynamik*, the charges, both accounts and their credits, the § 169 spread, the surrender table, the *Beitragsfreistellung*, the *Rentenbeginn* with the commutation the month before it, the *Rentengarantiezeit*, both mortality bases, the declared rate, and the steps of the *Überschussrente* | expense inflation, `inflation_factor(t) = 1.02 ^ (t // 12)` |

**The calendar is the contract's.** Policy year `k` begins in the calendar year
`issue_year + k`, and the mortality trend and the declared rate are read there. So
*decl_rate_table.csv* holds what was declared for each calendar year, and a policy year is
credited, at its end, at the rate of the year it began in. A new declaration is a new row,
and reaches each policy at its next anniversary.

Expenses alone inflate on `t`, so the administration cost is in valuation-date euros for
every point alike; `RV_DE_S` inflates it from issue. Because row `t` is the same month for
every point, the frames of a block line up and sum row by row, which is what
`run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[i].result_cf()
          for i in range(len(model.Data.model_point_table()))]
block = pd.concat(frames).groupby(level="t").sum()
```

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `RV_DE_S`'s columns but
two, and nine of its own. The first two of the thirteen below are
`basiclife/BasicTerm_SE`'s:

| Column | Measured at | Meaning |
|---|---|---|
| `policy_count` | the start of month 0 for a point in force, before any event of the month; the issue month for any other | the policies in force at the valuation date, or the policies issued; not necessarily whole |
| `duration_mth` | the valuation date | the policy months **begun before** it: positive in force, 0 for a policy issued on it, `−k` for one issued `k` months later, `k` at most `Data.future_horizon_mth`, 120 |

Month 0 is the policy's first month to begin on the valuation date or after it. A policy
whose tenth anniversary is the valuation date, or comes within a month after it, is 120, and
pays its eleventh annual premium in month 0; one whose tenth anniversary was two weeks
before it is 121, has paid it, and pays its next at `t = 11`; one issued two weeks before it
is 1, its first premium and its acquisition cost behind it.

The other eleven are what a policy in force brings with it, and are 0 or blank on any other.
All but the last are per policy, and the first four are `RV_DE_S`'s:

| Column | What it is | Why today's basis cannot give it |
|---|---|---|
| `av_pp_init` | the *Deckungskapital*, with its sign: a zillmered account may stand below 0 in its first years | the premiums, charges and interest of the years behind it |
| `av_sur_pp_init` | the *Ansammlungsguthaben* | the declarations of the years behind it |
| `prem_cum_pp_init` | the premiums paid, which the *Beitragsrückgewähr* returns | the premiums as they were, a *Dynamik* step declined among them |
| `alpha_amort_pp_init` | the part of the acquisition charge those premiums have met | the same |
| `spread_diff_pp_init` | the § 169 Abs. 3 account, its acquisition charge spread over five years, less `av_pp_init` | the charges of the years behind it and the interest on them |
| `alpha_total_pp_init` | the whole acquisition charge | struck at issue on the premiums as they were then to come |
| `freq_load_init` | the *Ratenzahlungszuschlag* multiplier the premium was written with, 1.05 for 5 % | part of the premium agreed: a surcharge changed since is new business's |
| `annuity_guar_mth_pp_init` | the guaranteed annuity in payment, a month | struck at the *Rentenbeginn*, on the capital and the *Rentenfaktor* of that day |
| `annuity_sur_level_mth_pp_init` | the level part of the *Überschussrente* beside it, a month, as last paid | declared for the policy year under way |
| `annuity_sur_dyn_mth_pp_init` | its growing part, a month, as last paid | the rises granted so far |
| `pols_annuity_init` | the annuities a running *Rentengarantiezeit* pays, the annuitant alive or not: a count of its own like `policy_count`, and no share of it | those begun at the *Rentenbeginn*, whose dead `policy_count` leaves out |

**What an account column holds is decided by `duration_mth`, not by the date.** Everything
annual on this contract falls when a policy year opens, but the interest and the surplus
credit, which close it.

- **`duration_mth` is no multiple of 12.** Month 0 lies inside a policy year, whose premium
  is paid and whose charges are taken. The columns hold the balances after them and before
  the year's interest. Point 15, thirty months in, has paid three annual premiums of
  1,890.00 €: `prem_cum_pp_init` is 5,670.00 €, `av_pp_init`, 4,184.89 €, stands after the
  third, and its next premium falls at `t = 6`.
- **`duration_mth` is a multiple of 12.** Month 0 opens a policy year, and the columns hold
  the balances it opens on. The interest and the surplus credit of the year before are in
  them. The premium and the charges of the year that opens are not: they are month 0's.

The § 169 difference is measured at the same instant as `av_pp_init`.

The second holds although the anniversary may still be days ahead: two weeks before its
tenth, a policy has 120 months begun, and the close of its year lies in no month of the
projection. **An extract whose balances are from before that close gives one month fewer**,
and the model closes the year itself. On point 1 the interest and the surplus credit of the
tenth year are 774.74 €. Given 119 months and the balances before them, it converts the
59,670.82 € it converts from issue. Given 120 months and the same balances it never has
them, and converts 58,728.72 €. The same goes for the *Rentenbeginn*: two weeks before it no
annuity is struck and no *Kapitalabfindung* paid, and the policy is given as `12 aufschub_y
− 1` months old, as point 20 is, so that both fall in month 0.

**A payer by instalments is taken to have paid the year.** The model takes a year's premium
whole as the policy year opens, whatever the *Zahlweise*, as `RV_DE_S` does. So
`av_pp_init`, `prem_cum_pp_init`, `alpha_amort_pp_init` and `spread_diff_pp_init` count the
premiums of the policy years begun, whole. An administration system that books by the month
has thirty instalments of 157.50 € on point 15, 4,725.00 €, where `prem_cum_pp_init` wants
5,670.00 €. The 945.00 € still due in the year under way belong in the columns, in the
accounts net of their charges, and are in no month of the projection. Without them the death
benefit stays 945.00 € short up to the *Rentenbeginn*.

**A column is asked for where a cash flow reads it.** Elsewhere on a policy in force it may
be blank, or hold what the administration system holds, short of what contradicts the state
the policy is in, a `pols_annuity_init` past the *Rentengarantiezeit* for one (below):

- `freq_load_init`, `prem_gross_pp`, `dynamik_rate` and `alpha_amort_pp_init` while a
  premium is still to come. The *Einmalbeitrag* of a policy in force is behind it, and
  `premium_single_pp` is not asked for;
- `alpha_total_pp_init` while a premium is still to come or a year of the § 169 spread still
  to be charged;
- `prem_cum_pp_init` in the *Aufschubzeit*, where the death benefit returns the premiums;
- the other three accounts in the *Aufschubzeit*, with every term of the contract that ends
  there, `kapitalwahl_rate` and the *Rentenfaktoren* among them;
- `annuity_guar_mth_pp_init` once the annuity is in payment; the level part inside a policy
  year, in a system that has one, because an anniversary declares it anew; and the growing
  part from the second payout year on, in a system that grows;
- `pols_annuity_init` in the *Rentengarantiezeit*. An annuity whose annuitant has died in it
  is a point with a `policy_count` of 0, and is paid to its end.

The *Rentenbeginn* itself belongs to the annuity: a policy `12 aufschub_y` months old is
past its commutation, which falls in the month before, and has drawn no instalment, so its
`policy_count` is the annuities begun, and so is its `pols_annuity_init` where a guarantee
runs.

`RV_DE_S`'s `pols_if_init` is `policy_count` here, and its `duration_init`, in whole years,
is replaced by `duration_mth`. For a policy in force the columns carried over mean what they
mean there: `issue_age` is the age at **issue**, and `aufschub_y`, `prem_term_y` and
`pup_year` count from issue.

**What the extract must hold for the projection to be the contract's:**

- **The premium of the first policy year.** `prem_gross_pp` is a year's premium before the
  *Ratenzahlungszuschlag* as it stood in policy year 1, and the *Dynamik* raises it by
  `dynamik_rate` on every anniversary of the contract. A policy that has declined a step, or
  whose steps were unequal, needs the pair that gives the premiums still to come. Where the
  next one, of policy year `k`, is `P` with its surcharge, and rises by `r` a year from
  there, that is `r` and `prem_gross_pp = P / freq_load_init / (1 + r) ** k`; where the
  *Dynamik* has ended, `r` is 0. The acquisition charge does not follow the premium so
  stated: it is `alpha_total_pp_init`, and what of it is still to be met that less
  `alpha_amort_pp_init`.
- **Its own charge set.** The rows of `charge_table.csv` under one `charge_id` are a
  tariff's: the *Zillmersatz*, the charges, the *Stornoabzug* and the
  *Mindestversicherungsleistung* agreed. A new tariff takes a new `charge_id`, and a set
  some policy was written on is never edited.
- **Its own least surrender value.** The five-year spread of § 169 Abs. 3 VVG is the rule of
  contracts concluded from 2008 on, and the model, like `RV_DE_S`, keeps that account for
  every contract. One concluded before has another minimum, and gives it in the same
  column: `spread_diff_pp_init` is that minimum less `av_pp_init`, below 0 where it is the
  lower, and earns the *Rechnungszins* from there on. Point 6, of 2005, carries `RV_DE_S`'s
  0, and is paid the tariff value in every year.
- **One first-order table.** `mort_table.csv` is the tariff table of every point. A book
  written on two runs as two models.
- **One surrender table.** `lapse_table.csv` steps up in the twelfth policy year, for the
  tax rule of contracts concluded from 2005 on, and every contract reads it. A block
  concluded earlier, whose surrenders and commutations `product-spec.md` puts close to nil
  and which `RV_DE_S` leaves out, needs a table of its own, and runs as its own model; its
  commutations are the point's, `kapitalwahl_rate`.
- **Its `issue_year`**, from which the calendar above is counted.

**A contract changed since its issue is one row, as it now stands.** Its accounts are given
and nothing behind the valuation date is struck again, so the row need not say what it was:

| What has changed | The row |
|---|---|
| a *Dynamik* step declined, or the *Dynamik* ended | the premiums still to come, as above |
| the premium reduced | the premium now paid, the accounts and the charge as they are: what of the charge is outstanding is taken from the premiums to come. A premium cut to under a tenth is refused (below), and the contract is two rows, which share the accounts and the charge: the part paid up, with a `pup_year`, and the part still paid for |
| a part surrendered | what is left of the premium, the accounts, the charge and `guar_capital_pp` |
| *beitragsfrei* inside a policy year | `pup_year` is that policy year. No instalment of it is still due, so the columns hold the premiums paid |
| the *Zahlweise*, the *Rentenbeginn*, the *Rentengarantiezeit*, the *Überschussrente* | as they now are, and `annuity_rate_guar` for the age at the present *Rentenbeginn* |
| an increase on an anniversary, with a *Rechnungszins*, a *Rentenfaktor* or an acquisition charge of its own | a second row, which counts its `duration_mth` from that day: the premium it added, the accounts it has built, and the age, the years left and the `issue_year` of that day. The two rows bear the expenses of two policies, count as two, and leave each at the rates of its own policy years |

`Data.model_point_table()` checks the whole table as it is read, and names every point at
fault: a column missing, a number that is not one its column can hold, an opening state on a
policy that is not in force, an election outside the *Aufschubzeit*, and a state that
contradicts itself. An *Ansammlungsguthaben* before the first anniversary, premiums that
have met more of the acquisition charge than there is, an annuity before the *Rentenbeginn*,
a level part on a `volldynamisch` annuity, growth on a `konstant` one or in the first payout
year, a guarantee that pays fewer annuities than there are annuitants, and a count of
annuities where no guarantee runs are each refused.

So is an opening state that cannot be:

- a *Deckungskapital* of exactly 0 before the *Rentenbeginn*, which is what an extract holds
  that leaves the account out. Where the charges have taken the whole of the first premiums,
  the account is given with its sign;
- a § 169 difference of exactly 0 while a year of the spread is still to be charged, which
  puts the floor of the years to come below the *Deckungskapital*. Only a
  *Beitragsfreistellung* makes the two accounts one;
- on a policy that still pays, a premium its acquisition charge says is no year's: the
  charge is less than a tenth of the one the premium would be written with over its paying
  term, or more than ten times that one with the *Dynamik* in it. The premiums of a term
  over ten years, given for one year's, are refused so, and a monthly instalment. Half a
  year's premium is not, because it looks like a premium halved since;
- on a policy that still pays, premiums paid, where the death benefit returns them, of less
  than a tenth of a year's premium, and an acquisition charge met of less than that, or than
  a tenth of the whole charge where that is less. One instalment for the premiums paid is
  refused so, and a rate for the amount. It is a tenth and no more, because the premium may
  have been raised since.

A rate given in per cent, `dynamik_rate` 5, is refused by its range, and so is a surcharge
without its 1 or in per cent, `freq_load_init` 0.05 or 105. The table needs none of the
three columns the generator adds, `row_kind`, `source_policy_id` and `source_mth`, which no
formula reads.

**Three bounds say which contracts the model takes.** `proj_len()` refuses a point outside
the first two, and `Data` one outside the third. In modelx a bound is a Reference, and to
widen it is to set it; the caches of the compiled model have a fixed length, so there it
takes the sizes of `spec_sec.py` and a rebuild too:

| Bound | Ships at | What widening it takes besides |
|---|---|---|
| `issue_age_min` | 18, the youngest entry of `product-spec.md` and the first age of `mort_table.csv`. A book may hold contracts written on children | rows of `mort_table.csv` for the ages under 18 a projection still passes through, none where every insured is 18 by the valuation date; the size of `k`, and of `t` where a frame is longer |
| `omega_age_max` | 121, the age after the last of `mort_table.csv` | `omega_age` in `param_table.csv`, and the rows of `mort_table.csv` below it; the sizes of `t`, `k` and `x` |
| `Data.future_horizon_mth` | 120, how far ahead a policy may be issued | the size of `t` |

The *Aufschubzeit* and the paying term have no bound of their own: the *Rentenbeginn* must
fall before `omega_age`, and one still ahead at an age `rentenfaktor_table.csv` gives, 60 to
75 as shipped. `lapse_table.csv` ends at policy year 40, whose rate stands for every later
one.

## What a policy in force keeps, and what of today reaches it

**The premium keeps its surcharge.** `freq_load()` returns the column on a policy in force,
and reads *freq_load_table.csv* only where a policy is issued at the valuation date or after
it. A surcharge of 6 % for monthly payers in place of 5 % raises point 3's premium from
1,890.00 € to 1,908.00 € and leaves point 15's, the same contract thirty months in, at
1,890.00 €.

**The acquisition charge is not struck again.** `alpha_total_pp()` too returns the column.
Halve the premium of point 15 from its next anniversary, and its § 169 account is still
charged 255.15 € in each of the two years left to it, a fifth of the 1,275.75 € the contract
was written with. New business on half the premium, point 3's contract, is charged half.

**The accounts stand, and earn from there on.** The *Rechnungszins* is the point's, and the
declared rate that of the calendar year each policy year began in. The two accounts of
point 16, 101 months in, are credited at the end of month 6 what was declared for 2034, the
year its policy year under way began in, whatever is declared for 2035.

**A *Beitragsfreistellung* behind the valuation date is not made again.** Point 18 went
*beitragsfrei* at the end of month 107 and is valued at month 150. It pays no premium, its
account is the one it brings, and neither `pup_value_pp()` nor `pup_cashout()` is formed
again, because a policy cashed out under § 165 VVG would not be in force. On the very
anniversary it takes effect, `12 (pup_year − 1)` months in, a policy brings the account it
was reset to. Point 17 is the same contract eight months before the event, and its paid-up
value, 30,303.91 €, is the projection's own.

**A *Rentenbeginn* behind the valuation date is not struck again.** Points 15 and 22 are one
contract, thirty months in and 54 months into payment. Factors a tenth higher than today's
table raise the guaranteed annuity point 15 will draw from 216.79 € to 238.47 € a month, and
leave the 216.79 € point 22 draws. `capital_conv_pp()`, the *Bewertungsreserven* and
`pols_surv_rb()` are 0 where the conversion is behind.

**What the annuity has been granted is the policy's; what it is declared next is today's.**
One column could not hold a *teildynamische Rente*, whose two parts part ways on the next
anniversary, so there are two:

- the **level part**, `annuity_sur_level_mth_pp(k)`, holds as last paid to the end of the
  policy year under way, and is today's scale from the next anniversary on. It is declared
  for a year and guaranteed for none, so it can fall;
- the **growing part**, `annuity_sur_dyn_mth_pp(k)`, is never taken back. At each
  anniversary the guaranteed annuity and the growth granted so far rise together, by
  today's rate.

Halve the scale, `sur_ann_rate` to 6 % and `sur_ann_growth` to 0.75 %. Point 21,
`teildynamisch`, draws 216.85 € to month 4 on either; from month 5 its level part falls from
12.10 € to 6.05 € and its growing part rises from 3.04 € to 3.80 €, where it would have
risen to 4.57 €. Point 22, `konstant`, draws 242.80 € to month 5 and 229.80 € after it.
Point 23, `volldynamisch` and valued on an anniversary, was last paid 309.96 €, and draws
312.28 € for 314.60 € from month 0.

**The *Rentengarantiezeit* pays the annuities begun.** Point 21 has 0.290771 of a policy in
force and pays 0.293737 annuities, the dead's among them, until the guarantee ends at
policy month 384, `t = 89`; from there on it pays its survivors.

**Table by table, this is what of today reaches a policy in force:**

| Table | What of it reaches a policy in force |
|---|---|
| `mort_table.csv` | the first-order death rates of the years ahead, which its *Risikobeitrag* is struck on, and which `mort_be_factor` raises to its best-estimate deaths |
| `decl_rate_table.csv` | in the *Aufschubzeit*, the declared rates from the policy year under way on |
| `rentenfaktor_table.csv` | the *aktueller Rentenfaktor* at a *Rentenbeginn* still ahead, where it beats the guaranteed one |
| `charge_table.csv` | in the *Aufschubzeit*, its own charge set, but for the *Zillmersatz*, whose charge it brings |
| `lapse_table.csv` | in the *Aufschubzeit*, the surrender rates ahead |
| `freq_load_table.csv` | nothing |
| `param_table.csv` | the maintenance, annuity and settlement expenses and their inflation, `mort_be_factor` and the base year of the mortality trend, the terminal age, the *Bewertungsreserven* rate at a *Rentenbeginn* still ahead, and the surplus scale of the annuity, from the next anniversary where it is in payment; the acquisition expense is new business's, and the tolerance the checks' |

The References hold no assumption: they are the file names, the codes, and the bounds of
what the model takes.

## The model points

`model_point_table_sec.csv` is generated by `tools/gen_sec_points.py` from `RV_DE_S` and its
table, and the tests regenerate it and compare, so no row is typed by hand:

| Points | What they are |
|---|---|
| 1–14 | the twins of `RV_DE_S`'s fourteen points: twelve issued at the valuation date, and points 6 and 14, which `RV_DE_S` already opened twenty and eight years in force |
| 15 | the 15-year guarantee cell, monthly mode, 30 months in, its § 169 spread still running |
| 16 | the *Dynamik* cell, 101 months in |
| 17, 18 | the paid-up cell, eight months before its *Beitragsfreistellung* and 42 months after it |
| 19 | the *Einmalbeitrag* cell, 17 months in |
| 20 | the anchor cell in the last month of its *Aufschubzeit* |
| 21 | the *teildynamisch* cell in payment, inside a policy year and inside its *Rentengarantiezeit* |
| 22 | the contract of point 15 in payment, `konstant`, inside a policy year and inside its *Rentengarantiezeit* |
| 23 | the *volldynamisch* cell in payment, past its guarantee, on its thirty-sixth anniversary |
| 24, 25 | the *Einmalbeitrag* cell issued 5 months after the valuation date, and the *Dynamik* cell issued 13 months after it |

A restated point opens with what S carries into that month, its count among it, 0.871 of a
policy at month 30, and from there on its premiums, claims and annuities are S's. Its
expenses are not, nor are those of points 6 and 14: they inflate from the valuation date,
S's from issue.

Points 6 and 14 open with S's columns, and with a § 169 difference of 0, because `RV_DE_S`
has no column for it and opens it at 0. An extract gives the difference the account has
reached: the spread account has earned interest on what it had not yet been charged, so it
stays above the zillmered one for good.

## Counts and timings

| Instant | `pols_if_at(t, …)` | |
|---|---|---|
| the month opens | `BEF_NB` | what month `t − 1` carried in; at `t = 0`, `pols_if_init()` |
| new business joins | `BEF_DECR` | plus `pols_new_biz(t)`: this is `pols_if(t)`, which weights the row and its premium |
| deaths have left | `BEF_LAPSE` | what surrenders are taken from |
| the month closes | `AFT_DECR` | after deaths, surrenders and, in the last month of the *Aufschubzeit*, the commutations |

A point in force opens with its `policy_count` and has no new business. One issued at or
after the valuation date opens with none, and its `policy_count` arrives in its issue month
as `pols_new_biz(t)`, which alone bears the acquisition expense: on a policy in force it is
sunk. The expense is not inflated, however late the issue, as in `basiclife/BasicTerm_SE`.
Before issue every count and every cash flow is an exact zero.

The annuity is paid on `pols_annuity(t)`: the annuities begun, `pols_annuitized()`, in the
*Rentengarantiezeit*, and `pols_if(t)` after it. An annual movement of an account is
weighted by `pols_if_y(k)`, the policies in force when year `k` opens, or at the valuation
date in the year under way.

## Departures from RV_DE_S

On a point issued at `t = 0` for one policy the model computes what `RV_DE_S` computes, in
every cell the two share, in every month of the frame and every policy year to the terminal
age. What differs besides, and where:

| Cell | Here | Why |
|---|---|---|
| `proj_len()` | months from the valuation date; refuses a point at or past the terminal age, one the contract does not issue, and a terminal age the caches do not reach | S counted from issue, and projected whatever it was given |
| `pols_if_init()` | the count in force at the valuation date, 0 for new business | `BasicTerm_SE`'s meaning |
| `prem_pp(k)`, the charges of year `k` | 0 in the policy year under way at the valuation date | they are in the opening columns |
| `freq_load()`, `alpha_total_pp()`, `spread_diff_pp(k)` | on a policy in force the point's column, which the third opens on; S read the first from the table, struck the second on the premiums and opened the third on 0 | above |
| `pup_value_pp()`, `pup_cashout()`, `pup_uplift(k)` | formed where the paid-up year lies ahead, `pup_ahead()`, and 0 or False behind it | above |
| `capital_gross_pp()`, `val_reserve_pp()`, `capital_conv_pp()`, `pols_surv_rb()` | 0 on an annuity in payment, `in_payment()` | above |
| `annuity_guar_mth_pp()`, `annuity_sur_mth_pp(k)`, `pols_annuity(t)` | open on the columns on an annuity in payment, the second as the sum of its two parts | above |
| `expenses_pp(t)` | inflated by `inflation_factor(t)`, on `t` | the valuation clock |
| `expenses(t)` | acquisition on `pols_new_biz(t)` | S charged it at `t = 0` |
| `mort_rate_guar_y(k)`, `mort_rate_y(k)`, `lapse_rate_y(k)`, `pols_if_y(k)` | the cell of a policy year behind S's cell of a month | S passed the policy month `12 k` to a monthly cell, which on this clock is another month |
| `mort_rate_at_age(x)`, `improve_rate(x)`, `annuity_rate_curr()` | refuse an age the table does not give, naming the point | S raised without a name |
| `claims(t, ALL)` | S's `claims(t)`, the three kinds together | a compiled cell takes no default of `None` |
| `check_decrement_closure()` | closes on `pols_exit_cum(t)`, a running sum, and asks besides that nobody is left at the terminal age | S summed the exits anew in every month, and passes a frame that ends with annuitants alive, on an `omega_age` below the death table's last or a `mort_be_factor` below 1 |
| `check_net_cf_resid(t)` | formed from the cells | S read a row of its report, which a compiled cell cannot |

S's `t_start()` has no counterpart: the frame always starts at 0.

**What S does is kept**, or refused, and a user of either model should know it. Points 12
and 25, the *Dynamik* cell, meet the first of these in their first policy year; no shipped
point meets any other:

- An account below 0 is treated like any other. The charges take 1,503.95 € from point 12's
  first premium of 1,500.00 €, so its *Deckungskapital* is −3.98 € at the end of the year.
  The *Rechnungszins* and the interest surplus on it are negative, and the
  *Ansammlungsguthaben* opens the second year at −0.06 €. The death benefit of this cell is
  the two together, −4.05 €, so `claims_death` is below 0 in the first twelve months, by
  0.004 € in all. Its surrenders are paid the § 169 floor, 1,162.72 €.
- The surrender value is the larger of two amounts and has no floor of 0. Both are below 0
  where the *Dynamik* swells the *Beitragssumme* enough: on a *Zillmersatz* of 40 ‰ and
  forty premiums that begin at 1,500.00 € and rise by 5 % a year, `cv_pp(0)` is −9.69 €, and
  a surrender pays the insurer.
- A *Beitragsfreistellung* inside the five years does not end the § 169 charge. The two
  accounts are one from that day, and the charge of the years left takes the floor below the
  *Deckungskapital*, so that a surrender is paid the tariff value alone. Point 7's contract
  at a premium of 30,000 €, paid up from the third year on (`pup_year` 3) and on the `low`
  declaration, is worth 51,524.49 € at the end of that year, on a *Deckungskapital* of
  52,046.26 €.
- A *Beitragsfreistellung* does not reduce `guar_capital_pp`. With 60,000 € guaranteed,
  point 17 converts 60,000.00 € from accounts of 43,761.39 €.
- On an *Aufschubzeit* under five years the § 169 charge runs on past the *Rentenbeginn*,
  and `cv_floor_pp(k)` is negative in those years. No surrender is paid there, so no cash
  flow reads it.
- A `pup_year` of 1, or past `aufschub_y`, is refused here. S reads the first at the policy
  year before issue, and books the second's reset in the year of the *Rentenbeginn*, where
  `check_av_roll_fwd()` fails.

Eleven of the twelve twins issued at the valuation date are S's to the last bit, in every
cell but the checks' residuals, which are roundings about 0. The twelfth, the *Dynamik*
cell, is S's to 1e-13: the *Beitragssumme* of its unequal premiums is a plain loop here and
`sum()` in S, which Python 3.12 made a compensated sum.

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
python build_sec_cy.py klassische_rentenversicherung                 # in place
python build_sec_cy.py klassische_rentenversicherung --out /tmp/rv   # elsewhere, with CSVs
```

It exports the model to `RV_DE_SEC_nomx/`, which runs without modelx, then compiles that
into `RV_DE_SEC_nomx_cy/`, whose spaces are C extension types. It needs
`pip install modelx-cython` and a C compiler, and takes a minute or two. The result imports
as a package from the directory that holds it, and reads the CSVs beside it:

```
>>> from RV_DE_SEC_nomx_cy import mx_model as model
>>> model.Projection[20].result_cf()              # point 21, compiled
```

**Compiled, no cache is ever cleared.** An ItemSpace takes the References when it is made
and keeps what it computes until it is deleted, so set every Reference on a model just
imported, before anything is computed, where modelx would recompute.

### What compiling changed, and why

- **Inputs are vectors.** No projection cell reads a DataFrame. `Data` hands each point's
  attributes over as int64 or float64 vectors read at `idx`, each table as an array indexed
  by the integers that key it, padded from 0 so that the index is the attained age, the
  calendar year or the contractual policy year, and the scalar assumptions as one array read
  at the References that name its items. An age outside its table is refused; a year outside
  reads the first or the last year held, as in S.
- **Text is decoded in `Data`.** The sex, the *Zahlweise*, the premium form, the death
  benefit, the payout system, the charge set and the two scenarios become the numbers they
  select, and a text that selects nothing is refused there, naming every point that carries
  it.
- **Timings and kinds are int References** named as the strings they replace:
  `claims(t, DEATH)`, `av_pp_at(k, AFT_INT)`.
- **Sums are loops** and every branch of a cell returns one type, so every cell a projection
  runs is a C `double`, `long long` or `bint`. The reports and `model_point()` stay Python:
  only a reader calls them.

### The sample and the spec

`sample_sec.py` is the run mx2cy types each cell from. It calls every cell on every
committed point.

`spec_sec.py` sizes each cell's C-array cache from the contract the model's own References
state, `issue_age_min` 18, `omega_age_max` 121 and `Data.future_horizon_mth` 120:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1358 | the month after the longest frame: an age of 18 issued 120 months on and projected to 121 |
| `t`, `timing` and `t`, `kind` | 1358 by 4 | the four codes of each |
| `k` | 105 | the policy year after the last |
| `k`, `timing` | 105 by 3 | the three instants of an account |
| `x` | 122 | attained age 120 |

`proj_len()` refuses a point outside those bounds in modelx as compiled, so no report runs
past a cache. Raise a bound, and the sizes must be derived again and the model rebuilt.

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
by its label: every rule of the table above; a file with a missing column, a rate that is no
rate, a run of ages or years with a gap, a charge set with an item missing; an age a table
does not give, `point_id 1: mort_table.csv has no rate at age 101`; a point past its
horizon, `point_id 23: duration_mth 828 is at or past the terminal age, policy month 828`;
and one the contract does not issue, `point_id 8: issue_age 17 is below issue_age_min, 18`.
An argument past a cache raises `IndexError` in the compiled model alone. An int Reference
given a fraction is cut to a whole number on the compiled model as it is set, before any
formula sees it: `Data.future_horizon_mth` 2.5, which modelx refuses, is 2 there.

### Speed

`python tools/bench_sec_cy.py delib/klassische_rentenversicherung` times one block run on
three engines: modelx, the export and the compiled model. Each runs the committed table
repeated, in a process of its own, projecting and releasing a point at a time as
`run_sec.py --block` does. `net_cf` is `net_cf(t)` summed over the frame, the projection
alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is the report,
which builds a DataFrame for each point.

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 0.74 ms | 1.66 ms | 89 MB |
| export | 600 | 8.15 ms | 8.97 ms | 89 MB |
| modelx | 125 | 271 ms | 311 ms | 130 MB |

On `net_cf` the compiled model runs 11.0 times its export and 366 times modelx. Each time is
the fastest of three runs, on 4 vCPUs of an Intel Xeon at 2.10 GHz with Python 3.13 and gcc
13.3 at a load of 1.0 to 1.1, taken 2026-12-27; the engines agreed on the block's `net_cf`
to 1e-9.

## Tests

`tests/test_klassische_rentenversicherung_de_sec.py` holds what this page says, and
`tests/test_model_conventions_de.py` and `tests/test_compiled_conventions_de.py` hold the
model to what every `_DE_SEC` model must do.

- **The twin identity**: on the twelve new-business twins every cell of `RV_DE_S`'s agrees
  at every argument its reports evaluate, so the worked example of
  [`technical-notes.md`](technical-notes.md) holds here with no number restated.
- **The splice**: S's points, and seven variants of them that carry an acquisition charge
  over two years, a *Rentenbeginn* before the § 169 spread is over, a guarantee that
  outlasts the terminal age, the greater of two death benefits with the surplus, a half
  commuted and unguaranteed annuity, and a *Beitragsfreistellung* at the first anniversary
  and at the last, are restated in force at fifty-seven chosen months, on both sides of the
  paid-up year, the *Rentenbeginn* and the end of the guarantee among them, and continue the
  S projection in every cell, with expense inflation off, whose clocks part. And every month
  on a stride through every S point opens on S's.
- **Future new business**: issued `k` months on, a point is the S projection `k` months on,
  behind exact zeros.
- **The count**: 2.5 times the two counts is 2.5 times every flow and moves nothing per
  policy; the policies carried into a row of the splice are the exits of its months; the
  checks close on no policy and on a million, and on one policy and on a million each is
  False on a fault of a cent a policy or of one policy in 100,000; and a guarantee whose
  annuitant has died is paid to its end.
- **What the opening columns hold**: the premium and the charges of a policy year under way;
  the balances of a year in its last month, which the projection closes itself, before an
  anniversary and before the *Rentenbeginn*; and the instalments still due.
- **What a policy keeps**: a granted *Überschussrente* that is not today's scale's, in the
  three systems; today's *Rentenfaktoren* and surcharges, which move no annuity in payment
  and no premium in force; the acquisition charge of a contract whose premium was cut since;
  a contract whose *Dynamik* has ended, which surrenders and converts for what the premium
  it now pays gives; a declaration, which waits for the next anniversary; and a conversion,
  which is not tested again.
- **What is refused**, each by its whole message, in modelx and compiled, and a premium and
  an opening account on either side of what they can be; what is not asked for, because no
  cash flow of the point reads it; and the three bounds, each widened as the table above
  says: a contract written on a child of 10 is then `RV_DE_S`'s.
- **The compiled model** against modelx, bit for bit, as above; its stack, its caches and
  its runner.
- **The committed table** is what `RV_DE_S` generates, and every committed point computes
  what it computed when it was frozen.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #delib-std
<!-- END generated citation links -->
