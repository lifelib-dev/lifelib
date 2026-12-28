# In-Force Implementation Notes

**Status:** Draft, 2026-12-23. `Index_DE_SEC` is [`Index_DE_S`](model.md) taught to project
from a valuation date. Besides policies issued at that date, it takes policies already in
force there and policies to be written in the ten years after it, as lifelib's
`basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Index_DE_S` on another time axis, and it reads `Index_DE_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, and every Cap, Quote,
> declared surplus, charge, decrement and index path is a **[std]** standardization. Replace
> them with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/indexpolice/run_sec.py             # point 1, issued at t = 0
python products/indexpolice/run_sec.py 8           # point 8, in force
python products/indexpolice/run_sec.py 15          # point 15, part-way through an Indexjahr
python products/indexpolice/run_sec.py --block     # every model point, summed
python products/indexpolice/run_sec.py 15 --cython # on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves is committed, and `.gitignore`
covers it.

Three lines to the same thing for point 8, from this directory:

```python
import modelx as mx
model = mx.read_model("Index_DE_SEC")
model.Projection[7].result_cf()      # point 8, the table's eighth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does: `Projection[7]` is point 8, and its `point_id()` says so. `result_cf()` has
`Index_DE_S`'s eight columns with one row per month from the valuation date, `t = 0 …
proj_len() − 1`; `result_cf_annual()` sums it into policy years; and `result_index()` is the
annual state behind both, one row per policy year from the one under way.

## Two clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and `proj_len()` is the
  number of months from the valuation date to *Rentenbeginn*.
- **`duration_mth(t)`, the policy clock**, counts policy months from issue:
  `duration_mth_init() + t`, with `duration_mth_init()` read from the model point, the
  policy months begun before the valuation date. It is `Index_DE_S`'s `t`, and the contract
  runs on it.

What the contract does once a year takes the 0-based policy year `k`, counted from issue as
in `Index_DE_S`: the premium and its charges, the account, the whole *Indexjahr*, the
ledger, the guarantee and the three benefits. `duration(t)` is the policy year of a month,
`k_start()` the policy year the projection opens in, and `t_year(k)` the first month of a
policy year in the projection.

Point 8 is 96 months in force: at `t = 0` it opens policy year 9, `k = 8`, at attained age
48, and its frame has 228 rows. `Index_DE_S` runs the same policy from its month 96 to its
month 323, in rows labelled so. Point 24 is the anchor cell issued three months after the
valuation date: it is on the books from `t_entry() = 3`, rows 0 to 2 are zeros, and its
frame has 327.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the premium and its paying term, the charges, the *Indexjahr* and its twelve months, the *Wahlrecht*, the lapse table and the zero of the final policy year, the attained age | the monthly index returns; the Cap, the Quote and the *Überschussanteilsatz*; expense inflation, `inflation_factor(t) = 1.015 ^ (t // 12)` |

`Index_DE_S` reads all of the second column from issue. Here each is what it is in the
world:

- **The index is one path for every policy.** Month `t` of the projection is month `t` of
  *index_return_table.csv*, row `t // 12` and column `t % 12 + 1`, whatever month of its own
  *Indexjahr* a policy is in. Two policies whose anniversaries lie half a year apart meet
  the same crash, one early in its *Indexjahr* and one late.
- **A declaration is made for a date.** An *Indexjahr* takes the Cap, the Quote and the
  surplus of the year from the valuation date it begins in, `val_year(k) = (12 k −
  duration_mth_init()) // 12`: point 15, 101 months in, opens its next in month 7, on the
  tables' year 0.
- **Expenses are in valuation-date euros**, for every point alike.

The *Wahlrecht* is the policyholder's own path and stays on the policy clock:
`switch_at_15` leaves the index after fifteen policy years, whenever the valuation date
falls. The election for a year is made before it begins, so the year under way brings its
own, `elect_index_init`, and the path is read from the next year on.

Because row `t` is the same month for every point, the frames of a block line up and sum row
by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[i].result_cf()
          for i in range(len(model.Data.model_point_table()))]
block = pd.concat(frames).groupby(level="t").sum()
```

The shipped paths hold forty years. `Index_DE_S` needs no more, its longest contract being
one of forty from issue. Here a policy issued years after the valuation date with a long
*Aufschubdauer* reaches past them, and is refused by name until the files are extended.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Index_DE_S`'s columns but
two, and twelve of its own. The first two are `basiclife/BasicTerm_SE`'s:

| Column | Measured at | Meaning |
|---|---|---|
| `policy_count` | the start of month 0 for a point in force, before any event of the month; the issue month for any other | the policies still in force at the valuation date, not those once issued; or the policies issued; not necessarily whole |
| `duration_mth` | the valuation date | the policy months **begun before** it: positive in force, 0 for a policy issued on it or less than a month after it, `−k` for one issued `k` months later, `k` at most `Data.future_horizon_mth`, 120 |

Month 0 is the policy's first month to begin on the valuation date or after it. A policy
whose tenth anniversary is the valuation date, or falls two weeks after it, is 120, and pays
its eleventh premium in month 0; one whose tenth anniversary was two weeks before it is 121,
and has paid it; one issued two weeks before it is 1, its first premium and its acquisition
expense behind it.

Thirteen columns are what a policy in force brings with it, per policy, and are 0 on any
other. Six are its own in whatever month of its policy year it is, three of them
`Index_DE_S`'s:

| Column | What it is | Why today's basis cannot give it |
|---|---|---|
| `av_pp_init` | the *Deckungskapital* as month 0 opens: on an anniversary, the balance before that year's premium; inside a policy year, the balance after its premium, the charges on it and the charge on the account, and before its interest | the premiums, the charges and the credits of the years behind it |
| `av_min_pp_init` | the same balance with the acquisition cost spread over five years, § 169 Abs. 3 VVG, which floors the surrender value | the same. `Index_DE_S` has no column for it, and opens it at the account |
| `guar_locked_init` | the *Höchststandsicherung* ledger, every credit made so far | the *Indexjahre* behind it |
| `prem_paid_init` | the annual-mode premiums of the policy years begun before the valuation date, each of them whole | the *Beitragsgarantie* stands on what was paid |
| `freq_load_init` | the *Ratenzahlungszuschlag* multiplier of its *Zahlweise*, 1.05 for 5 % | part of the premium it was written at: a surcharge changed since is new business's |
| `acq_charge_pp_init` | the acquisition charge struck at issue, the whole of it, which its first five premiums bear in equal parts | struck on the *Beitragssumme* and the tariff of that day: its premium may have changed since, and the *Höchstzillmersatz* has, from 40 ‰ to 25 ‰ in 2015 |

The other seven are of the *Indexjahr* it is part-way through, `duration_mth` no multiple of
12:

| Column | What it is | Why today's basis cannot give it |
|---|---|---|
| `index_base_pp_init` | the capital the *Indexjahr* participates on, the balance it opened with | `av_pp_init` has that year's premium in it |
| `elect_index_init` | the share of its surplus elected to the index, 0 to 1 | elected before it began: *election_table.csv* says what is elected from now on |
| `surplus_rate_init` | the *Überschussanteilsatz* declared for it, its option budget | declared before it began, and spent |
| `index_cap_init` | its monthly Cap | fixed before it began, and binding for its length |
| `index_quote_init` | its *Partizipationsquote* | the same |
| `index_sum_init` | the sum of its months behind month 0, `duration_mth % 12` of them, each capped above and not floored below | the path begins at the valuation date |
| `index_return_year_init` | the index's growth over the same months, compounded and uncapped | the same |

**A month under way on the valuation date is one of those behind.** It has begun, so
`duration_mth` counts it, and month 0 is the next. The sum and the growth hold it with its
return so far, or with the return expected of it; left out, it is in no month at all. Of
point 15's five the fifth lost 3.70 %. Given the four before it alone, which sum to 3.30 %
and not to −0.40 %, its *Indexjahr* credits 1,989.24 € instead of 1,271.17 €.

**The balances are those month 0 opens on.** `duration_mth` says which those are, and not
the date.

- **A multiple of 12**: month 0 opens on an anniversary, the valuation date or a day in the
  month after it. The interest and the credits of the policy year that closes there are in
  the accounts and the ledger, even where they are still to be made on the valuation date,
  because no month of the projection makes them. The premium of the year that opens is not.
  None of the seven columns of an *Indexjahr* is read, and `index_base_pp_init` must be 0 or
  blank: a base there is that of a year no month would close, and is refused.
- **Any other number**: month 0 falls inside a policy year. That year's premium and charges
  are in the accounts. Its interest and its credits are not: the model makes them as the
  year ends.

Seven months on, two weeks before its ninth anniversary, point 15 is at 108. Its
`av_pp_init` is then 23,168.89 €, with the 216.81 € of interest and the 1,271.17 € its ninth
*Indexjahr* is about to credit in it. An extract that has the 21,680.91 € from before the
close gives 107 instead, with the seven columns and eleven months behind. Month 0 is then
that *Indexjahr*'s twelfth, its return the path's; the model closes the year, and the
anniversary falls in month 1. No premium is taken twice, as there is one a year. A policy
less than a month before its *Rentenbeginn* is given in that way alone, as point 22 is, at
443 months of 444: at 444 it is refused, as one past its *Rentenbeginn*.

**A year's premium is taken whole as the year opens**, whatever the *Zahlweise*, as in
`Index_DE_S`. A policy that pays by instalment brings the whole premium of each policy year
begun, in `prem_paid_init` and in its accounts. The instalments of the year under way that
are still to be paid are in them, and in no month of the projection. Point 18 has paid three
instalments of 210 €: its `prem_paid_init` is 2,400 €, the year's premium before the
*Ratenzahlungszuschlag*, and the nine still to come, 1,890 €, are in no row of
`result_cf()`.

A column is asked for where a cash flow reads it. The seven are read part-way through a
policy year after the first, whose base is zero: the base and the election always, the
declared rate where some of the surplus is left to the *sichere Verzinsung*, the Cap and the
sum where a Cap pays the rest, the Quote and the growth where a Quote does. `av_min_pp_init`
is read until the final policy year, in which nobody surrenders; `freq_load_init`, and
`prem_gross_pp` itself, until the last premium has fallen due; `acq_charge_pp_init` until
the fifth has, or the last of fewer; and `prem_paid_init` where the policy has a
*Garantieniveau* or a floor under its death benefit. Elsewhere, the base at a multiple of 12
aside, a column may be blank, or hold what the administration system holds. No cash flow
reads it, and it is handed on as given, not made a 0. The row of `result_index()` for the
year under way prints the terms of both designs, and what is struck on such a number, or on
a blank, says nothing there.

`Index_DE_S`'s `pols_if_init` is `policy_count` here, and its `dur_init`, in whole policy
years, is replaced by `duration_mth`. For a policy in force the columns carried over mean
what they mean there: `entry_age` is the age at **issue**, and `prem_term_y` counts the
premiums from issue.

`Data.model_point_table()` checks the whole table as it is read, and names every point at
fault: a column missing, a number that is not one its column can hold, a paying term that
runs past *Rentenbeginn*, an opening state on a policy that is not in force, and one that
contradicts itself. The account holds every credit, so the ledger is no more than the
account, and it holds the base of the *Indexjahr* but for that year's charges; the
acquisition charge is no more than the first five premiums, where those paid are asked for;
no month adds more than its Cap to the sum. Numbers are compared to 1 %, so an extract may
round them. An account of 0 or below is refused as one the extract left out: on this tariff
every policy in force has one. The table needs none of the three columns the generator adds,
`row_kind`, `source_policy_id` and `source_mth`, which no formula reads.

An amount far from what it must agree with is refused too. Where the premiums paid are asked
for, the account is no more than half as much again as they and the ledger with their
interest, so the three instalments point 18 has paid, 630 €, are refused for its 2,400 €;
and the premium to come is no more than ten times a year's average of them, so the whole
term's premiums, of more than ten years, are refused for one year's. An acquisition charge
above 0 is no less than a thousandth of that premium, so a rate, 0.025, is refused for the
amount.

A rate is a decimal, and one given in per cent is refused where it lies past what the rate
can be: a *Rechnungszins* above 0.1, a declared surplus above 0.2, a Cap or a return above
1, a Quote above 10.

What a true contract might hold passes, right or wrong. A Cap of 0.9 % given as 0.9 caps
nothing. One monthly instalment given for `prem_gross_pp` reads as a contract cut to a
twelfth. The *Beitragssumme* of the whole term given for `prem_paid_init` reads as one
topped up by the premiums still to come, and the guarantee holds those twice. The
instalments paid so far pass for the premiums of whole years once they come near them, as
seven of point 18's twelve do in its first year, and a single one in point 15's ninth. The
sum of an *Indexjahr* passes without its month under way. And the balances from before the
close of an *Indexjahr* pass at a multiple of 12 where no base is beside them; no month then
makes that year's interest and credits.

### A contract that has changed, or is of another day

A contract is given as it stands at the valuation date, on the terms it was written on.

- **Its premium was changed**: raised, cut, or made paid-up in part. `prem_gross_pp` is
  today's, what falls due from now on, and `prem_paid_init` what was paid, at the premiums
  there were. The *Beitragssumme*, which a death benefit's floor stands on, is the two
  together: point 14, cut from 2,400 € to 1,200 € after its first premium, has 2,400 +
  26 × 1,200 = 33,600 €. Its acquisition charge stays the 1,620 € struck at issue, and its
  next four premiums bear 324 € each.
- **It was made paid-up**: `prem_term_y` is the number of premiums it paid.
- **Its paying term was cut to fewer than five years**, or drawn out from fewer, while its
  premiums bear the acquisition charge. The model divides `acq_charge_pp_init` by the number
  of premiums that bear it, the first five or all of a shorter term, so give the instalment
  still charged times that number. Cut from 27 years to 3 after one premium, point 14 has
  two premiums to come. It gives 972 € where each goes on bearing the 324 € struck at issue,
  and 1,944 € where they bear the 1,296 € left, 648 € each. On the 1,620 € struck they would
  bear 540 € each, which is neither.
- **It was topped up**, or a premium was waived: `prem_paid_init` and the accounts hold what
  was paid.
- **Part of it was withdrawn**: the accounts, the base, the ledger and `prem_paid_init` are
  what the withdrawal left of them.
- **It is older than a rule of today's.** The bounds of what is issued are asked of new
  business alone. One of them is a *Rentenbeginn* from 62 on, the age § 20 EStG ties its
  relief to for contracts concluded from 2012 on; for an older one it is 60. Its
  *Rechnungszins*, its *Garantieniveau* and the floor under its death benefit, which § 20
  EStG asks for since April 2009, are columns of its own. A contract whose terms have no
  § 169 Abs. 3 VVG floor gives its `av_pp_init` as its `av_min_pp_init`.
- **It was raised on other terms**, as each step of a *Dynamik* may be: a *Garantieniveau*
  or a *Rechnungszins* of the new premiums' own, and an acquisition charge spread over five
  years from the step. `Index_DE_S` models none, and there is no column for them. Such a
  step can be a row of its own, its months counted from the step, its premium, accounts and
  charge its own. That row lapses and elects by its own policy years, has its guarantee
  struck apart, and brings a second maintenance expense.

An older book also holds longer terms and younger lives than what is issued today. These are
the bounds, and what a wider one takes:

| Bound | Asked of | A wider one takes |
|---|---|---|
| `proj_len_y_max`, an *Aufschubdauer* of 40 years | every point, in force or not | the Reference; for each policy year past the fortieth, a row of *lapse_table.csv* and one of the point's election in *election_table.csv*; to compile, the sizes of `spec_sec.py` and a rebuild |
| the ages of *mort_table.csv*, 20 to 100 | every point, from its age on the valuation date to its *Rentenbeginn* | rows, for both sexes |
| the forty years from the valuation date that *index_return_table.csv*, *index_param_table.csv* and *surplus_rate_table.csv* hold | every point, to its *Rentenbeginn* | rows |
| `Data.future_horizon_mth`, 120 months | a policy issued later | the Reference; to compile, the sizes and a rebuild |
| `entry_age_min`, `entry_age_max`, `ann_start_age_min`, `ann_start_age_max` and `proj_len_y_min` | new business alone | the Reference |

A contract from 20 to 67, forty-seven years, runs once the first row is met: in force for
seven of them, it needs no more of the index than the files hold.

## The *Indexjahr* under way

A policy may be valued in any month of its *Indexjahr*, and the product credits nothing
before that year ends. The year is then in three parts.

- **Behind the valuation date**: the premium, the charges on it and the charge on the
  account, which fell due as the year began. The opening accounts hold them, and in that
  year `prem_base_pp(k)`, the charges and `av_charge_pp(k)` are zero. `is_opening_year_y(k)`
  says which year that is.
- **Fixed when it began, and kept to its end**: the base, the election, the declared
  surplus, and the Cap or the Quote. What is elected or declared today reaches a policy at
  its next anniversary.
- **Still to come**: the year's interest, whole; its credits, whole, given to the survivors
  at its end; and the months of the index ahead. The sum of the capped returns goes on from
  `index_sum_init()`, and the compounded growth from `index_return_year_init()`.

Point 15 is the anchor cell 101 months in, five months into its ninth *Indexjahr*. Those
five months, each capped at 3.00 %, sum to −0.40 %, and the path's first seven add 6.95 %.
So the year closes at 6.55 % on a base of 19,407.24 €, and credits 1,271.17 € at the end of
month 6. Halve today's Caps, and that credit stays: the tenth *Indexjahr*, which opens in
month 7, is the first at 1.50 %. Halve the elections of *election_table.csv* instead, and it
is the first with half its surplus in the index. The first cash flow to move is month 19's.
An exit is paid the balance before its year's credits, so the tenth year's credit is first
paid out in the eleventh.

The *Ratenzahlungszuschlag* is the policy's own for as long as it pays. Raise today's by two
points, and a new monthly policy, point 4, pays 2,568 € a year instead of 2,520 €, while
point 18, three months in force on the same terms, goes on paying 2,520 €.

**The budget ratio.** `index_budget_ratio()` divides the credits of a projection by its
option budgets. On a policy in force it covers the policy years from `k_start()` on, the
*Indexjahr* under way whole, its budget with its credit; or neither of the two, where the
point leaves `surplus_rate_init` blank, as a policy wholly in the index arm may.

## What of today's basis reaches a policy in force

Every table but the model points, and every Reference of the basis:

| When | What |
|---|---|
| in the policy year under way | the months ahead of *index_return_table.csv*; that policy year's row of *lapse_table.csv*; *mort_table.csv*; `storno_rate`, the *Stornoabzug*; `exp_fixed_pp`, the maintenance expense |
| in month 12 | `exp_infl`, which compounds from the valuation date for every policy |
| from its next anniversary | *election_table.csv*; the Cap and the Quote of *index_param_table.csv*; *surplus_rate_table.csv*; `exp_prem_rate` and `exp_av_rate`, the charges on the premium and on the account; `zill_years`, the number of premiums the acquisition charge is spread over, while one of them is still to fall due |
| in a report alone | `rentenfaktor_guar` and `rentenfaktor_curr`, which `ann_monthly_pp()` reads |
| never | *freq_load_table.csv*; `acq_cost_rate` and `zill_cap_rate`, the acquisition charge of new business; `acq_expense_rate`, the insurer's expense at issue; `entry_age_min`, `entry_age_max`, `ann_start_age_min`, `ann_start_age_max` and `proj_len_y_min`, the bounds of what is issued |

An anniversary that falls in month 0, on the valuation date or less than a month after it,
is the next one.

The charges, `zill_years`, the *Stornoabzug* and the *Rentenfaktor* are the tariff's, and
the model holds one, as `Index_DE_S` does. A new value moves policies in force with the
rest, so a book written on two tariffs runs as two.

## The model points

`model_point_table_sec.csv` is generated by `tools/gen_sec_points.py` from `Index_DE_S` and
its table, and the tests regenerate it and compare, so no row is typed by hand:

| Points | What they are |
|---|---|
| 1–13 | the twins of `Index_DE_S`'s thirteen points: eleven issued at the valuation date, and points 8 and 13, which `Index_DE_S` already opens at their eighth and fourth anniversaries |
| 14, 15 | the anchor cell at its first anniversary, and 101 months in |
| 16, 17 | the *Partizipationsquote* on the equity path, 125 months in, and on the house path, 41 |
| 18 | the monthly mode three months in, inside a first *Indexjahr*, whose base is zero |
| 19 | the *Einmalbeitrag*, 30 months in |
| 20 | the flat path, 100 months in, on which nothing is ever credited and the guarantee binds |
| 21 | the election that switches after fifteen policy years, in its sixteenth |
| 22 | the longest contract, thirty-seven years, in the last month before *Rentenbeginn* |
| 23 | the abbreviated paying term, twelve years, in the thirteenth policy year |
| 24, 25 | the anchor cell issued 3 months after the valuation date, and the monthly mode issued 7 months after it |

A restated point opens with what S carries into that month, its count among it, 0.732 of a
policy at month 101. From there on it leaves S's projection: S goes on along its path from
that month, and here the path begins at the valuation date. The tests move the path to meet,
and then the two agree.

For the same reason point 8 does not meet Examples A and B of
[`technical-notes.md`](technical-notes.md) in its first two years, as it does in
`Index_DE_S`: those are years 8 and 9 of the path. Its first *Indexjahr* here is the path's
first, and credits 12.04 %, 6,020.00 €, instead of 8.90 % and 4,450.00 €.

## Counts and timings

| Instant | `pols_if_at(t, …)` | |
|---|---|---|
| the month opens | `BEF_NB` | what month `t − 1` carried in; at `t = 0`, `pols_if_init()` |
| new business joins | `BEF_DECR` | plus `pols_new_biz(t)`: this is `pols_if(t)`, which weights the row, its premium and its maintenance |
| deaths have left | `AFT_DEATH` | what surrenders are taken from |
| the month closes | `AFT_LAPSE` | after both; in the last month of a policy year, the survivors the credits are given to, and in the last month of all, the maturities |

A point in force opens with its `policy_count` and has no new business. One issued at or
after the valuation date opens with none, and its `policy_count` arrives in its issue month
as `pols_new_biz(t)`. The acquisition expense falls in that month alone: on a policy in
force it is sunk. Before issue every count and every cash flow is an exact zero.

What a policy year moves at fund level is struck on `pols_if_y(k)`, the policies in force as
it begins, or at the valuation date where it had begun before.

| Instant of policy year `k` | `av_pp_at(k, …)` | In the year under way at the valuation date |
|---|---|---|
| it opens | `BEF_PREM` | `av_pp_init()` |
| the premium is in, net of its charges | `AFT_PREM` | `av_pp_init()` |
| the charge on the account is taken | `AFT_CHARGE` | `av_pp_init()`, the balance at this instant |
| the interest is credited; what a death or a surrender is paid on | `AFT_GUAR` | the opening balance and the year's interest |
| the two credits are made | `AFT_CREDIT` | and its credits |

## Departures from Index_DE_S

On a point issued at `t = 0` for one policy the model computes what `Index_DE_S` computes,
in every cell the two share, in every month of the frame and every policy year to
*Rentenbeginn*. Past the frame S's rates go on as though the contract did, and here they are
0. What differs besides, and where:

| Cell | Here | Why |
|---|---|---|
| `proj_len()` | months from the valuation date; refuses a point past *Rentenbeginn*, new business the contract does not issue, an acquisition charge of 0 where a premium still bears it, and a Reference that is no number | S counted from issue, and projected whatever it was given |
| `pols_if_init()` | the count in force at the valuation date, 0 for new business | `BasicTerm_SE`'s meaning |
| `freq_load()` | read from the point in force | above |
| `prem_sum()` | of a policy in force, the premiums paid and those still to fall due | S multiplies today's premium by the paying term, as though it had never changed |
| `prem_charge_acq_pp(k)`, `prem_charge_acq_min_pp(k)` | of a policy in force, parts of its `acq_charge_pp_init()` | S strikes the charge on today's premium and tariff |
| `prem_base_pp(k)`, `prem_charge_acq_pp(k)`, `prem_charge_acq_min_pp(k)`, `av_charge_pp(k)` | 0 in the year under way; an *Einmalbeitrag* and its charge in the first policy year alone | they are behind the valuation date. S bills a single premium in the first year of its frame, which on a policy in force would be a second time |
| `av_pp(k)`, `av_min_pp(k)`, `prem_paid_pp(k)` | in the year under way, after its premium and charges; `av_min_pp(k)` on its own column | the balance before them is history |
| `index_base_pp(k)`, `elect_index(k)`, `surplus_rate(k)`, `index_cap(k)`, `index_quote(k)` | read from the point in the year under way; the last three at `val_year(k)` in every other | above |
| `index_sum(k)`, `index_return_year(k)` | go on from the point's in the year under way | above |
| `index_return_mth(t)` | month `t` of the path from the valuation date | above |
| `index_return(k, m)`, `index_return_capped(k, m)` | refuse a month behind month 0 | the path begins there |
| `index_budget_ratio()` | over the policy years of the projection | above |
| `exp_maint_pp(t)`, `inflation_factor(t)` | on `t`; S's `exp_maint_pp` takes the policy year | the valuation clock |
| `claims(t, ALL)` | S's `claims(t)`, the three kinds together | a compiled cell takes no default of `None` |
| `mort_rate(t)`, `lapse_rate_base(t)`, `index_return_mth(t)` | 0 outside the *Aufschubphase* | a month before issue or past *Rentenbeginn* has no rate |
| `check_av_roll_fwd()`, `check_pols_roll_fwd()` | within a tolerance for each policy the point stands for | a point may stand for a million |
| `check_index_credit_resid(k)` | in the year under way, bounds the credit by the point's `index_sum_init` and a Cap for each month ahead | the months behind are the extract's, and may be rounded |

S's `dur_init()` and `t_start()` have no counterpart: the first is a column this table does
not carry, and the frame always starts at 0.

The shipped numbers agree to the bit, but the residual of the account's roll-forward, which
sums each year's exits. The sums are plain loops here and `sum()` in S, which Python 3.12
made a compensated sum.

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
python build_sec_cy.py indexpolice                    # in place
python build_sec_cy.py indexpolice --out /tmp/index   # elsewhere, with the CSVs
```

It exports the model to `Index_DE_SEC_nomx/`, which runs without modelx, then compiles that
into `Index_DE_SEC_nomx_cy/`, whose spaces are C extension types. It needs
`pip install modelx-cython` and a C compiler, and takes about a minute. The result imports
as a package from the directory that holds it, and reads the CSVs beside it:

```
>>> from Index_DE_SEC_nomx_cy import mx_model as model
>>> model.Projection[7].result_cf()               # point 8, compiled
```

**Compiled, no cache is ever cleared.** An ItemSpace takes the References when it is made
and keeps what it computes until it is deleted, so set every Reference on a model just
imported, before anything is computed, where modelx would recompute.

### What compiling changed, and why

- **Inputs are vectors.** No projection cell reads a DataFrame. `Data` hands each point's
  attributes over as int64 or float64 vectors read at `idx`, and each table as an array
  indexed by the integers that key it: the number of an index path and the month from the
  valuation date, the number of an election and the policy year, the sex and the attained
  age. One cell reads each table, and refuses an age, a year or a month outside it.
- **Text is decoded in `Data`.** Sex, *Zahlweise*, premium form, payoff form, the
  *Kapitalwahlrecht* and the two path ids become the numbers they select, and a text that
  selects nothing is refused there, naming every point that carries it.
- **Timings and kinds are int References** named as the strings they replace:
  `claims(t, DEATH)`, `av_pp_at(k, AFT_GUAR)`.
- **Sums are loops** and every branch of a cell returns one type, so every cell a projection
  runs is a C `double`, `long long` or `bint`. The reports, `model_point()` and the eight
  label accessors stay Python: only a reader calls them.

### The sample and the spec

`sample_sec.py` is the run mx2cy types each cell from. It calls every cell on every
committed point, and the labels once more on a copy whose labels are blank, so that they
compile to Python objects and return a blank as modelx does.

`spec_sec.py` sizes each cell's C-array cache from the contract the model's own References
state, `proj_len_y_max` 40 and `Data.future_horizon_mth` 120:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 602 | the month after the longest frame: forty years of *Aufschub* issued 120 months on |
| `t`, `timing` and `t`, `kind` | 602 by 4 | the four codes of each |
| `k` | 42 | policy year 40's end, *Rentenbeginn* |
| `k`, `m` and `k`, `timing` | 42 by 13 | month 12 of an *Indexjahr*; the account's five instants share the size |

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
rate, a path with a gap; a month, a year or an age a table does not give, `point_id 1:
index_return_table.csv has no return of its index at month t = 240`; a point past
*Rentenbeginn*, `point_id 8: duration_mth 324 is at or past Rentenbeginn, policy month 324`;
one the contract does not issue, `point_id 7: an Aufschubdauer of 41 years is above
proj_len_y_max, 40`; a policy in force that says it bears no acquisition charge where it
does; and a Reference that is no number, or lies outside its domain,
`exp_prem_rate must be a number from 0 to 1, not nan`. An argument past a cache raises
`IndexError` in the compiled model alone. An int Reference given a fraction is cut to a
whole number on the compiled model as it is set, before any formula sees it:
`Data.future_horizon_mth` 90.5, which modelx refuses, is 90 there, and `entry_age_min` 25.5,
which modelx compares as given, is 25.

### Speed

`python tools/bench_sec_cy.py delib/indexpolice` times one block run on three engines:
modelx, the export and the compiled model. Each runs the committed table repeated, in a
process of its own, projecting and releasing a point at a time as `run_sec.py --block` does.
`net_cf` is `net_cf(t)` summed over the frame, the projection alone, as
`basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is the report, which
builds a DataFrame for each point.

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 0.269 ms | 0.716 ms | 88 MB |
| export | 600 | 2.51 ms | 2.99 ms | 88 MB |
| modelx | 125 | 70.1 ms | 75.6 ms | 105 MB |

On `net_cf` the compiled model runs 9.4 times its export and 261 times modelx. Each time is
the fastest of three runs, on 4 vCPUs of an Intel Xeon at 2.10 GHz with Python 3.13 and gcc
13.3 at a load of 1.1 to 1.3, taken 2026-12-27; the engines agreed on the block's `net_cf`
to 1e-9.

## Tests

`tests/test_indexpolice_de_sec.py` holds what this page says, and
`tests/test_model_conventions_de.py` and `tests/test_compiled_conventions_de.py` hold the
model to what every `_DE_SEC` model must do.

- **The twin identity**: on the eleven new-business twins every cell of `Index_DE_S`'s
  agrees at every argument its reports evaluate, so the worked example of
  [`technical-notes.md`](technical-notes.md) holds here with no number restated.
- **The splice**: S's points, and five variants of them, are restated in force at
  forty-four chosen months, first and last months and anniversaries among them, and continue
  the S projection in every cell, on index paths, Caps and Quotes moved to meet. Three of
  the variants share the surplus between the arms under a Quote, buy a *Leibrente* with an
  *Einmalbeitrag* and let a full guarantee bind; the other two are in force on ages today's
  bounds would not issue. The acquisition charge is at its cap, the five-year floor binds,
  and expense inflation, whose clocks part, is off. And every eleventh month of every S
  point, or every month on the full grid, opens on S's.
- **The *Indexjahr* under way**: what is behind it is zero, what is to come is S's, and its
  months ahead are S's one by one. The opening columns of four rows are worked out from the
  input files and the tariff, with no model read.
- **An anniversary less than a month ahead**: with the balances from after the close at a
  multiple of 12 months, or from before it at one month fewer, a policy has the same years
  from there on; and with the base of the *Indexjahr* that closes at the first, it is
  refused.
- **Future new business**: issued `k` months on, a point is the S projection `k` months on,
  behind exact zeros.
- **What of today's basis reaches a policy in force, and when**: every table and Reference,
  against the list above.
- **The clocks**: a Cap, a Quote and a surplus are those of the year an *Indexjahr* begins
  in; every policy reads one month of the index at one `t`; the election is by policy year,
  and made before it begins; and a declaration that changes each year splices as a level one
  does.
- **A contract that has changed**: its premium cut or raised, its paying term cut, made
  paid-up, waived or topped up, against numbers worked by hand; an acquisition charge that
  stays the contract's on any tariff of today's; and one of forty-seven years, refused until
  the bounds above are widened and projected then.
- **The count**: 2.5 times `policy_count` is 2.5 times every flow and moves nothing per
  policy.
- **The checks** close on no policy and on a million, on an extract rounded to the cent and
  on one that leaves blank what no cash flow reads; and each fails on the fault it is for,
  on one policy and on a million.
- **What a policy keeps**: neither today's *Ratenzahlungszuschlag* nor today's acquisition
  charge moves a policy in force, and a single premium is billed once.
- **What is refused**, each by its whole message, in modelx and compiled; what passes,
  right or wrong, as a true contract might hold it; and what is not asked for, because no
  cash flow of the point reads it, and is handed on as given.
- **The compiled model** against modelx, bit for bit, as above; its stack, its caches and
  its runner.
- **The committed table** is what `Index_DE_S` generates, and every committed point computes
  what it computed when it was frozen.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #delib-std
<!-- END generated citation links -->
