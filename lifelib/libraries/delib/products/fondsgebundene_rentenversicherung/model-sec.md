# In-Force Implementation Notes

**Status:** Draft, 2026-12-23. `FRV_DE_SEC` is [`FRV_DE_S`](model.md) taught to project from
a valuation date. Besides policies issued at that date, it takes policies already in force
there and policies to be written in the ten years after it, as lifelib's
`basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`.

> **This is a mechanics demonstration, not a pricing, reserving or disclosure result.** The
> model is `FRV_DE_S` on another time axis, and it reads `FRV_DE_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are sourced, and the levels
> of the charges, the lapses, the expenses and the fund's return are almost entirely
> **[std]** standardizations, as [`model.md`](model.md) sets out. Replace them with company
> data before drawing any conclusion from the numbers. Nothing here is an
> *Effektivkostenquote* or a PRIIPs performance scenario.

## Run it

```bash
python products/fondsgebundene_rentenversicherung/run_sec.py              # point 1, new
python products/fondsgebundene_rentenversicherung/run_sec.py 17           # in force
python products/fondsgebundene_rentenversicherung/run_sec.py --block      # all, summed
python products/fondsgebundene_rentenversicherung/run_sec.py 17 --cython  # compiled
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves is committed, and `.gitignore`
covers it.

Three lines to the same thing for point 17, from this directory:

```python
import modelx as mx
model = mx.read_model("FRV_DE_SEC")
model.Projection[16].result_cf()     # point 17, the table's seventeenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does: `Projection[16]` is point 17, and its `point_id()` says so. `result_cf()` has
`FRV_DE_S`'s nineteen columns with one row per month from the valuation date, `t = 0 …
proj_len() − 1`; `result_fund()` sets out the unit fund and the rates behind it, in
`FRV_DE_S`'s thirteen.

## Two clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and `proj_len()` is the
  number of months from the valuation date to *Rentenbeginn*.
- **`duration_mth(t)`, the policy clock**, counts policy months from issue:
  `duration_mth_init() + t`, with `duration_mth_init()` read from the model point, the
  policy months begun before the valuation date. It is `FRV_DE_S`'s `t`, and the contract
  runs on it, through `policy_year(t) = duration_mth(t) // 12 + 1` and `age(t) =
  entry_age() + policy_year(t) − 1`.

Point 17 is 40 months in force: at `t = 0` it is in policy year 4, at attained age 28, and
its frame has 464 rows. Point 6 is 96 months in, and `FRV_DE_S` runs the same policy from
its month 96 to its month 443, in rows labelled so; here they are rows 0 to 347. Point 23 is
point 9's contract issued three months after the valuation date: it is on the books from
`t_entry() = 3`, rows 0 to 2 are zeros, and its frame has 387.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the cycle of the premium, which starts at issue, its term and its *Beitragsdynamik*; the *Beitragsfreistellung*, the *Zuzahlung* and the *Teilentnahme*; the months the acquisition charge is spread over; both mortality rates; the lapse table with its tax step; the *Ablaufmanagement* glide; and the last month, in which nobody surrenders | the fund's return and TER, at `scenario_year(t) = t // 12 + 1`; expense inflation, `1.02 ^ (t / 12)` |

**A return path is the market's.** `fund_scenario_table.csv` keys its paths by year, and
`FRV_DE_S` reads year `k` in the contract's own policy year `k`. In a block of policies of
every age that would give each its own market. Here year 1 of a path is the twelve months
after the valuation date for every point. Points 12 and 22 are one contract on the `stress`
path, issued at the valuation date and thirty months in force, and both lose a fifth of
their unit price in their first twelve rows. The price point 22 opens at comes from a
projection that had the fall behind it. Nothing here ties the two together: an opening price
is data, and the path after it an assumption.

A path must last as long as the frame, and a point whose frame outruns its path is refused.
The shipped paths end with year 50. Point 5's 42 years fit into that when they begin up to
96 months after the valuation date; a month later they do not, and the point is refused:
`point_id 5: fund_scenario_table.csv has no return for year 51`.

Expense inflation runs on `t` too, so the maintenance expense is in valuation-date euros for
every point alike; `FRV_DE_S` inflates it from issue. Because row `t` is the same month for
every point, the frames of a block line up and sum row by row, which is what `run_sec.py
--block` prints:

```python
import pandas as pd
frames = [model.Projection[i].result_cf()
          for i in range(len(model.Data.model_point_table()))]
block = pd.concat(frames).groupby(level="t").sum()
```

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `FRV_DE_S`'s columns but
two, in their place the two of `basiclife/BasicTerm_SE`, and two of its own. The two that
replace S's:

| Column | Measured at | Meaning |
|---|---|---|
| `policy_count` | the start of month 0 for a point in force, before any event of the month; the issue month for any other | the policies in force at the valuation date, or the policies issued; not necessarily whole |
| `duration_mth` | the valuation date | the policy months **begun before** it: positive in force, 0 for a policy issued on it, `−k` for one issued `k` months later, `k` at most `Data.future_horizon_mth`, 120 |

Month 0 is the policy's first month to begin on the valuation date or after it. A policy
whose tenth anniversary is the valuation date is 120, and pays its eleventh annual premium
in month 0; one whose tenth anniversary was two weeks before it is 121, and has paid it; one
issued two weeks before it is 1, its first premium and its acquisition cost behind it.

Five columns are what a policy in force brings with it, per policy, before any event of
month 0, each read by the cell of its own name. The first three are `FRV_DE_S`'s. The other
two are terms the contract was concluded on, which today's inputs cannot give back:

| Column | What it is | On a policy not in force |
|---|---|---|
| `unit_price_init` | the *Anteilspreis* month 0 opens at | the price at issue, 100.00 € on the shipped points |
| `units_init` | the *Anteileinheiten* that open month 0; 0 once the charges have used up the fund | 0 |
| `cum_prem_init` | the gross premiums paid, any *Zuzahlung* among them: what the *Beitragsrückgewähr* returns, and what the dynamic lapse compares the fund with | 0 |
| `charge_acq_pp_init` | the instalment of the acquisition charge, struck at issue: what each premium still inside its window gives up; 0 where the tariff takes none | 0 or blank |
| `lapse_tax_age_init` | the year of life the tax law asks it to have completed, on which the lapse rate steps up: 62; 60 for a contract of 2005 to 2011; 0, none, for an older one | 62, today's law, for which 0 or a blank stands too |

**The units are those that open month 0.** Month 0 is the first policy month to begin on the
valuation date or after it. A policy valued inside a policy month therefore brings its units
net of the charges the end of that month still takes: no row of the frame takes them.

**The acquisition instalment is the contract's.** It was struck at issue on the premiums
payable then, and it stays when they change. Point 14, a year in force, gives up 30.00 € to
month 47 and nothing from month 48, and point 17 its fifth and last annual instalment,
630.00 €, in month 8. How many are left follows from the policy month. A policy that pays at
another frequency than it did states what falls on each premium now: point 14, had it paid
by the year from its first anniversary on, 12 × 30.00 = 360.00 €. What was paid before the
valuation date is no column, because no cash flow asks for it: `cum_charge_acq_pp(t)`, the
ledger, counts from the valuation date on, as `FRV_DE_S`'s does on point 6.

**`prem_pp` gives the premiums still to come, at the level of policy year 1**, as in
`FRV_DE_S`, and the *Beitragsdynamik* takes it to today's. Point 21 states 150.00 € and is
billed 179.11 € in month 0, its seventh policy year at 3 per cent. A policy whose increases
were declined, or whose premium was cut, states its present premium, that of the policy year
month 0 lies in, divided by `(1 + dynamik_rate) ** (policy_year(0) − 1)`:

- had point 21 declined its last two increases, it would pay 168.83 € now, state
  168.83 / 1.03 ** 6 = 141.39 €, and pay 173.89 € from its next anniversary, in month 7;
- point 14, its 200.00 € cut to 100.00 and no *Beitragsdynamik* on it, states 100.00 €, and
  each premium to month 47 still gives up 30.00 €.

**The tax step has the age of the contract's own law.** Half the gain is free of tax once a
contract has run twelve years and its holder has completed a year of life, and the lapse
rate is 2.5 times the table's in the policy year both are met. The age is 62 on a contract
concluded from 2012 on and 60 on one of 2005 to 2011 (EStG § 52 Abs. 28); one concluded
before 2005 is not under that law, and 0 puts its step at the twelve years alone **[std]**.
A contract entered at 40 and valued at its month 216 has its step in rows 48 to 59 with 62,
and in rows 24 to 35 with 60.

`FRV_DE_S`'s `pols_if_init` is `policy_count` here, and its `duration_init_m` is
`duration_mth`. For a policy in force the columns carried over mean what they mean there:
`entry_age` is the age at **issue**, `prem_term_y` counts from issue, and `pup_month`,
`topup_month` and `wd_month` are policy months, whichever side of the valuation date they
fall on.

A column no cash flow of a point reads is not asked for there. It may be blank, and whatever
it holds is not refused:

| Column | The points that read it |
|---|---|
| `prem_term_y` | those with recurring premiums, `laufend` |
| `pup_month` | `laufend`, until the paying term is over |
| `prem_mode_months` | `laufend`, until the premiums stop |
| `prem_pp` | those with an instalment, or the *Einmalbeitrag*, still to pay |
| `dynamik_rate` | `laufend`, with an instalment still to pay |
| `db_pct` | those whose death benefit is a multiple of the fund, `pct_fund` |
| `sum_assured` | those whose death benefit has a fixed minimum, `sum_assured` |
| `topup_amount`, `wd_amount` | those whose *Zuzahlung* or *Teilentnahme* is still to come |
| `cum_prem_init` | those whose death benefit returns the premiums; and every policy in force where `lapse_dyn_beta` is above 0 |
| `charge_acq_pp_init` | `laufend` in force, with an instalment of the acquisition charge still to pay |
| `lapse_tax_age_init` | in force, before the last month, where a policy year from the present one on can be the tax step's: the thirteenth, or a later one at an attained age of 60 or 62 |

Where `cum_prem_init` is left blank, `cum_prem_pp` is blank in `result_fund()`, and no other
column is.

`Data.model_point_table()` checks the whole table as it is read, and names every point at
fault: a column missing; a number that is not one its column can hold, a rate or a multiple
given in per cent and a premium or a guaranteed sum of 0 among them; a paying term longer
than the *Aufschubzeit*; units, premiums paid, an instalment struck or an older tax law on a
policy that is not in force; a policy in force whose death benefit returns premiums it is
said not to have paid; and one that has still to pay an instalment of the acquisition charge
and states 0, unless the `alpha_rate` of its `charge_id` is 0. An administration extract
needs none of the three columns the generator adds, `row_kind`, `source_policy_id` and
`source_mth`, which no formula reads.

## What a policy in force keeps, and what of today reaches it

**Its tariff is its own, by name.** `charge_id` and `rentenfaktor_id` name the charge scale
and the *Rentenfaktoren* the contract was written on, so new business on new terms takes an
id of its own in `charge_table.csv` or `rentenfaktor_table.csv`, and moves no policy in
force. Editing the rows of an id moves every policy written on it.

**The first-order death table is not.** `mort_table.csv` is one file keyed by age alone, so
a new table moves the *Risikobeitrag* of the policies in force with that of new business. A
company whose tariffs stand on different tables needs a key to tell them apart, and so does
one with contracts from before 21 December 2012, whose tariffs need not be unisex.

**Its acquisition cost is behind it.** The issue expense and the *Abschlussprovision* fall
on `pols_new_biz(t)`, the policies issued in the month; the expense is not inflated, however
late the issue, as in `basiclife/BasicTerm_SE`. A policy in force bears neither, and what it
still owes of the acquisition charge recovers a cost already spent.

**Everything else is today's**, on a policy in force as on new business:

- the second-order mortality, `mort_be_factor` times the first-order table;
- the lapses: `lapse_table.csv`, its cap `lapse_cap`, and `lapse_dyn_beta`;
- the maintenance, claim, surrender and annuitisation expenses, and their inflation;
- the renewal commission, `comm_renew_rate`;
- the return path with the fund's TER on it, and of the *Ablaufmanagement* the months it
  takes, `glide_months`, and the return it glides to, `mmkt_return_ann`.

Each is one table or one number for the whole block. A contract written on another renewal
commission or another glide cannot say so.

**The dynamic lapse ships off**, at a `lapse_dyn_beta` of 0. With it on, the fund before the
month's money is set against premiums that include it, as in `FRV_DE_S`. So a new policy
opens at the base rate plus the whole `lapse_dyn_beta`: at 0.15, point 1's 6 per cent a year
is 21 in month 0 and 15.02 in month 1.

**Its yield runs from the valuation date.** `irr_ann()`, `gross_return_ref()` and
`reduction_in_yield()` cover the whole contract on a policy issued at the valuation date or
later. The opening state of a policy in force does not say when its premiums were paid, so
its yield is that of the months it has left: the fund it holds and the premiums still to
come go in, and what it withdraws and the fund at *Rentenbeginn* come out. `FRV_DE_S` treats
point 6 so. The two do not compare. The charges cost point 2's *Einmalbeitrag* 1.23 per cent
a year from issue, and cost point 15, the same contract five years in, 0.81: the 6.5 per
cent taken on receipt, 2.5 of *Zuzahlungskosten* and 4 of *beitragsbezogene* charge, is
behind it.

**The reduction in yield is the cost of the charges on a level path only.** It is
`FRV_DE_S`'s definition: the path's return, in which every month weighs alike, less the
policyholder's yield, in which each weighs by the money in it. Where the path moves, or the
*Ablaufmanagement* glide does, the two part before any charge is taken. With every charge,
the TER and the death rates at 0 the reduction is 0 on a level path, but −1.67 per cent a
year on point 12, which pays in over the year its path falls and the year after, and +0.29
on point 8, whose fund is at its largest in the glide. And without a fund, or with next to
none, it says nothing. `irr_ann()` is sought between −99 and 500 per cent, and where there
is nothing to earn a yield on it is one end or the other: with no units point 18 would show
a reduction of −500 per cent, and with one, which its charges use up, of +99.

## The model points

`model_point_table_sec.csv` is generated by `tools/gen_sec_points.py` from `FRV_DE_S` and
its table, and the tests regenerate it and compare, so no row is typed by hand:

| Points | What they are |
|---|---|
| 1–13 | the twins of `FRV_DE_S`'s thirteen points: twelve issued at the valuation date, and point 6, which `FRV_DE_S` already opened eight years in force |
| 14 | the anchor cell at its first anniversary, inside the sixty months of its acquisition charge |
| 15 | the *Einmalbeitrag* five years in |
| 16 | the half-yearly payer with a death benefit of 110 per cent of the fund, in its last month |
| 17 | the annual payer, 40 months in: between two premiums, on the tariff that carries a *Stornoabzug* |
| 18 | the *beitragsfrei* contract at month 150, thirty months after its premiums stopped |
| 19 | the *Ablaufmanagement* contract at month 200, twenty months into its glide |
| 20 | the contract with a *Zuzahlung* and a *Teilentnahme*, at month 130, between the two |
| 21 | the *Beitragsdynamik* contract at month 77, mid-year, its premium raised six times |
| 22 | the two-year paying term on the `stress` path at month 30, its premiums over |
| 23, 24 | point 9's contract issued 3 months after the valuation date, and the *Einmalbeitrag* issued 14 months after it |

A restated point opens with what S carries into that month, its count among it, 0.725 of a
policy on point 15. From there on its fund, its charges and its claims are S's, but for
point 22, whose path starts again. Its expenses are not: they inflate from the valuation
date, S's from issue.

## Counts and timings

| Instant | `pols_if_at(t, …)` | |
|---|---|---|
| the month opens | `BEF_NB` | what month `t − 1` carried in; at `t = 0`, `pols_if_init()` |
| new business joins | `BEF_DECR` | plus `pols_new_biz(t)`: this is `pols_if(t)`, which weights the row and every charge taken in it |
| deaths have left | `AFT_DEATH` | what lapses are taken from |
| the month closes | `AFT_DECR` | after deaths and lapses; in the last month, those who reach *Rentenbeginn* |

A point in force opens with its `policy_count` and has no new business. One issued at or
after the valuation date opens with none, and its `policy_count` arrives in its issue month
as `pols_new_biz(t)`. Before issue every count and every cash flow is an exact zero, the
fund holds no units, and their price stands at `unit_price_init`.

The fund's four balances inside a month, `av_pp_at(t, …)`, are `FRV_DE_S`'s: `BEF_CHARGE`
after the premium and the month's return, `AFT_CHARGE`, `AFT_WD`, and `BEF_DECR` less the
*Risikobeitrag*. The guaranteed minimum and the *riskiertes Kapital* are measured on the
third, before the *Risikobeitrag* they price, so nothing within a month is circular.

A fund its charges use up stays at zero, and the contract in force: the charges take what is
there, a surrender then pays nothing, and what a death pays above the fund is the insurer's
alone. `FRV_DE_S` does the same, and no shipped point comes to it.

## Departures from FRV_DE_S

On a point issued at `t = 0` for one policy the model computes what `FRV_DE_S` computes, in
every cell the two share, in every month of the frame. Past the frame S's rates and sums go
on as though the cover did, and here they are 0. What differs besides, and where:

| Cell | Here | Why |
|---|---|---|
| `proj_len()` | months from the valuation date; refuses a point at or past *Rentenbeginn*, one whose ages the contract does not admit, one whose *Beitrag* does not cover the charges taken from it, and a Reference that is no number | S counted from issue, and projected whatever it was given |
| `pols_if_init()` | the count in force at the valuation date, 0 for new business | `BasicTerm_SE`'s meaning |
| `prem_pp(t)` | the cycle of the premium starts at issue, and an *Einmalbeitrag* falls at issue alone | S starts the cycle again where a point in force opens, and takes the *Einmalbeitrag* there a second time; its one point in force opens on an anniversary and pays monthly |
| `check_acq_charge_resid(t)` | counts the instalments the policy's own calendar puts after the valuation date | the same |
| `charge_acq_pp(t)` | in force, the instalment is `charge_acq_pp_init` | S strikes it on the premium its table states, which is today's |
| `lapse_tax_step(t)` | in force, waits for the age of `lapse_tax_age_init` | S has 62 for every contract |
| `fund_return_gross_ann(t)`, `fund_ter_ann(t)` | read at `scenario_year(t)` | the valuation clock |
| `expense_maint_pp(t)` | on `t` | the valuation clock |
| `expenses(t)`, `commissions(t)` | acquisition on `pols_new_biz(t)` | S charged it at its `t = 0` |
| `units_pp(t)`, `unit_price_open(t)`, `pols_if_at(t, BEF_NB)` | each steps from its own value a month before | one cell a month on the C stack |
| `mort_rate_mth(t)` | capped at 1 | past it the count falls below none; no shipped point comes near |
| `fund_return_net_ann(t)` | refuses a return of −100 per cent or less, naming the point | it leaves no price to buy units at |
| `acq_instalments()` | refuses a spread shorter than one payment period, naming the point | S divided by zero |
| `irr_ann()` | rolls the money up month by month, and halves its bracket until no rate lies inside | S raises each flow to its own power, and halves two hundred times |
| `claims(t, ALL)` | the three kinds together | S leaves the sum to the reader |
| the `check_…()` cells | allow a share of the amounts they add | S measures its check of the units against those held as the month opens, none at issue, and rounding alone fails it on a contract a million times the size |

S's `proj_start()`, `duration_init_m()` and `charge_row()` have no counterpart: the frame
always starts at 0, the second is a column this table does not carry, and the third is a row
of the charge scale, whose seven numbers each have a cell of their own.

On the twelve new-business twins the agreement is to the last bit, `irr_ann()` and
`reduction_in_yield()` apart, which agree to 1e-14.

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
python build_sec_cy.py fondsgebundene_rentenversicherung                 # in place
python build_sec_cy.py fondsgebundene_rentenversicherung --out /tmp/frv  # with the CSVs
```

It exports the model to `FRV_DE_SEC_nomx/`, which runs without modelx, then compiles that
into `FRV_DE_SEC_nomx_cy/`, whose spaces are C extension types. It needs
`pip install modelx-cython` and a C compiler, and takes about a minute. The result imports
as a package from the directory that holds it, and reads the CSVs beside it:

```
>>> from FRV_DE_SEC_nomx_cy import mx_model as model
>>> model.Projection[16].result_cf()              # point 17, compiled
```

**Compiled, no cache is ever cleared.** An ItemSpace takes the References when it is made
and keeps what it computes until it is deleted, so set every Reference on a model just
imported, before anything is computed, where modelx would recompute.

### What compiling changed, and why

- **Inputs are vectors.** No projection cell reads a DataFrame. `Data` hands each point's
  attributes over as int64 or float64 vectors read at `idx`, and each table as an array
  indexed by the integers that key it, padded from 0 so that the index is the attained age
  or the 1-based year. The cell that reads a table refuses an age or a year outside it.
- **Text is decoded in `Data`.** The premium form, the shape of the *Todesfallleistung* and
  the ids of a tariff and a return path become the numbers they select, and a text that
  selects nothing is refused there, naming every point that carries it. `sex`,
  `kapitalwahl` and `rentenfaktor_id` enter no cash flow, so one the model cannot use is
  refused by the cell that reads it, for its own point, and stops no projection.
- **Timings, kinds and shapes are int References** named as the strings they replace:
  `claims(t, DEATH)`, `av_pp_at(t, AFT_WD)`.
- **The chains run one cell a month.** S's fund went from one month to the next through five
  cells. Here `units_pp(t)` takes the month before's charges off itself, in S's order and to
  its last bit, and `av_pp_at` reads the month's four balances from the units that open it.
- **Sums are loops** and every branch of a cell returns one type, so every cell but the
  reports, `model_point()` and the seven label accessors is a C `double`, `long long` or
  `bint`. Those stay Python: only a reader calls them.

### The sample and the spec

`sample_sec.py` is the run mx2cy types each cell from. It calls every cell on every
committed point, and the labels once more on a copy whose labels are blank, so that they
compile to Python objects and return a blank as modelx does.

`spec_sec.py` sizes each cell's C-array cache from the contract the model's own References
state, `entry_age_min` 18, `annuity_age_max` 85 and `Data.future_horizon_mth` 120:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 926 | 924, the month after the longest frame: 67 years of deferment issued 120 months on |
| `t`, `timing` | 926 by 7 | the seven codes the count and the fund share |
| `t`, `kind` | 926 by 7 | the four codes of a kind, in a cache of the same shape |
| `x` | 86 | attained age 84 |

`proj_len()` refuses a point outside those bounds in modelx as compiled, so no report runs
past a cache. Raise a bound, and the sizes must be derived again and the model rebuilt. The
issue limits of [`product-spec.md`](product-spec.md) that size no cache, the highest entry
age, the earliest *Rentenbeginn*, the shortest *Aufschubzeit* and the smallest premium, are
not enforced: a contract outside them is projected, as `FRV_DE_S` projects it.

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
by its label: every rule of the interface above; a file with a missing column, a rate that
is no rate, a return or a TER given in per cent, a scenario whose years leave a gap; an age,
a policy year or a year of the path a table does not give; a point past its cover, `point_id
6: duration_mth 444 is at or past Rentenbeginn, policy month 444`; one the contract does not
admit, `point_id 13: annuity_age 86 is above annuity_age_max, 85`; one in force without the
premiums it has paid where the dynamic lapse asks for them; and a Reference that is no
number, or lies outside its domain, `lapse_cap must be a number from 0 to 1, not nan`. An
argument past a cache raises `IndexError` in the compiled model alone. An int Reference
given a fraction is cut to a whole number on the compiled model as it is set, before any
formula sees it: `Data.future_horizon_mth` 2.5, which modelx refuses, is 2 there.

**A premium must cover the charges taken from it.** An instalment of the acquisition charge
and the *beitragsbezogene* charge may take a premium whole and no more, on a policy issued
and on one in force: `point_id 14: a Beitrag of 31.0 does not cover the charges taken from
it, 30.0 for acquisition and 1.24 for administration`. An acquisition charge spread over too
few months comes to that too. `FRV_DE_S` buys a negative number of units there, and its
*Stückkosten*, capped at a fund that is below 0, give the shortfall back, with every check
holding.

### Speed

`python tools/bench_sec_cy.py delib/fondsgebundene_rentenversicherung` times one block run
on three engines: modelx, the export and the compiled model. Each runs the committed table
repeated, in a process of its own, projecting and releasing a point at a time as
`run_sec.py --block` does. `net_cf` is `net_cf(t)` summed over the frame, the projection
alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is the report,
which builds a DataFrame for each point.

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 0.536 ms | 1.39 ms | 88 MB |
| export | 600 | 5.35 ms | 6.67 ms | 88 MB |
| modelx | 120 | 173 ms | 207 ms | 136 MB |

On `net_cf` the compiled model runs 10.0 times its export and 322 times modelx. Each time is
the fastest of three runs, on 4 vCPUs of an Intel Xeon at 2.10 GHz with Python 3.13 and gcc
13.3 at a load of 1.0 to 1.1, taken 2026-12-27; the engines agreed on the block's `net_cf`
to 1e-9.

## Tests

`tests/test_fondsgebundene_rentenversicherung_de_sec.py` holds what this page says, and
`tests/test_model_conventions_de.py` and `tests/test_compiled_conventions_de.py` hold the
model to what every `_DE_SEC` model must do.

- **The twin identity**: on the twelve new-business twins every cell of `FRV_DE_S`'s agrees
  at every argument its reports evaluate, so the worked example of
  [`technical-notes.md`](technical-notes.md) holds here with no number restated.
- **The splice**: S's points, and six variants of them, are restated in force at chosen
  months and continue the S projection in every cell; with the dynamic lapse on, and expense
  inflation off, whose clocks part. The variants are two paid-up funds, one the
  *Risikobeitrag* uses up and one the *Stückkosten*; a four-year paying term billed by the
  quarter, under a glide; a single premium with a *Zuzahlung* and a *Teilentnahme* of all it
  holds; a *Beitragsdynamik* on a path that changes every year; and a contract that ends in
  the policy year its holder is 60. A row on a path that is not level reads one of its own,
  S's from the policy year the row opens in, so that the splice holds the market's clock
  too. And every eleventh month of every S point, or every month on the full grid, opens on
  S's.
- **The opening state** of the nine restated points is what a second account of each
  contract comes to at its month, kept from issue in euros and outside both models.
- **Future new business**: issued `k` months on, a point is the S projection `k` months on,
  behind exact zeros.
- **The count**: 2.5 times `policy_count` is 2.5 times every flow and moves nothing per
  policy; the checks close on no policy, on a million, and on contracts a million times the
  size, and each of the seven fails, on one contract and on a million, for a fault of the
  kind it is for.
- **The policy's calendar and the market's**: which month bills a policy valued between two
  premiums, a single premium paid once, and one year of the path for every point.
- **The terms of the contract**: which instalments of the acquisition charge it still owes,
  and that a premium changed since moves none; and the tax step under each of the three
  laws.
- **The fund and the last month**: a fund used up stays in force, nobody surrenders in the
  month that ends at *Rentenbeginn*, and the two ways to a month's closing fund agree to the
  last bit.
- **The yield of a policy in force**, counted a second way, flow by flow; and a reduction in
  yield of 0 where nothing is charged and the path is level.
- **What is refused**, each by its whole message, in modelx and compiled; and what is not
  asked for: each column is asked for on exactly the points whose cash flows read it.
- **The compiled model** against modelx, bit for bit, as above; its stack, its caches and
  its runner.
- **The committed table** is what `FRV_DE_S` generates, and every committed point computes
  what it computed when it was frozen.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #delib-std
<!-- END generated citation links -->
