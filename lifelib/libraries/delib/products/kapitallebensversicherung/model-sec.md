# In-Force Implementation Notes

**Status:** Draft, 2026-12-23. `KLV_DE_SEC` is [`KLV_DE_S`](model.md) taught to project from
a valuation date. Besides policies issued at that date, it takes policies already in force
there and policies to be written in the ten years after it, as lifelib's
`basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `KLV_DE_S` on another time axis, and it reads `KLV_DE_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, and every mortality
> basis, loading, expense, commission, terminal-bonus and lapse level is a **[std]**
> standardization, because no German insurer publishes them. Replace them with company data
> before drawing any conclusion from the numbers.

## Run it

```bash
python products/kapitallebensversicherung/run_sec.py             # point 1, issued at t = 0
python products/kapitallebensversicherung/run_sec.py 10          # point 10, in force
python products/kapitallebensversicherung/run_sec.py --block     # every model point, summed
python products/kapitallebensversicherung/run_sec.py 10 --cython # on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves is committed, and `.gitignore`
covers it.

Three lines to the same thing for point 10, from this directory:

```python
import modelx as mx
model = mx.read_model("KLV_DE_SEC")
model.Projection[9].result_cf()      # point 10, the table's tenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does: `Projection[9]` is point 10, and its `point_id()` says so. `result_cf()` has
`KLV_DE_S`'s nine columns with one row per month from the valuation date, `t = 0 …
proj_len() − 1`; `result_cf_annual()` sums it into policy years; and `result_surplus()` is
the annual state behind it, the declaration, the reserve, the surplus credited and its
balances, from the policy year under way at the valuation date on.

## Two clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and `proj_len()` is the
  number of months from the valuation date to the *Ablauf*.
- **`duration_mth(t)`, the policy clock**, counts policy months from issue:
  `duration_mth_init() + t`, with `duration_mth_init()` read from the model point, the
  policy months begun before the valuation date. It is `KLV_DE_S`'s `t`, and the contract
  runs on it, through `duration(t) = duration_mth(t) // 12`, `policy_year(t) = duration(t) +
  1` and `age(t) = issue_age() + duration(t)`.

What the contract states once a year takes **`k`**, the 0-based policy year from issue, as
in `KLV_DE_S`: the equivalence, the reserves, the § 169 value, the paid-up purchase, the
surplus. `k_start()` is the policy year under way at the valuation date, and `anniv_mth(k)`
the month that closes year `k`.

Point 10 is 168 months in force: at `t = 0` it is in policy year 15, at attained age 54, and
its frame has 192 rows. `KLV_DE_S` runs the same policy from its month 168 to its month 359,
in rows labelled so. Point 26 is the anchor cell issued three months after the valuation
date: it is on the books from `t_entry() = 3`, rows 0 to 2 are zeros, and its frame has 303.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| both mortality bases, the § 161 window, the surrender rates and the *Stornoabzug* scale, the zero of the final policy year, the *Beitragszahlungsdauer*, the paid-up election, the reserves, the renewal commission, and the instalment cycle of the *Zahlweise*, which starts at issue | expense inflation, `inflation_factor(t) = 1.018 ^ (t // 12)`; and the surplus declaration, read at `decl_year(k) = anniv_mth(k) // 12 + 1` |

The two DeckRV ceilings are on neither: they are read at the policy's `issue_year`.

**The declaration is the insurer's, not the policy's.** An insurer declares for a year, and
credits every policy on its anniversary in that year. `surplus_rate_table.csv` numbers the
years of each scenario from 1. `KLV_DE_S` reads them as policy years, which on new business
are the years from the valuation date; here they are the years from the valuation date on
every point, and policy year `k` takes the rates of the one its credit falls in. Point 15,
126 months in, closes its eleventh policy year in month 5 and is credited the rates of year
1; it closes its twelfth in month 17, on year 2's. Point 26 closes its first in month 14,
and is credited year 2's. Past a path's last year its last rate is held.

Expenses inflate on `t` too, so the maintenance expense is in valuation-date euros for every
point alike; `KLV_DE_S` inflates it from issue. Because row `t` is the same month for every
point, the frames of a block line up and sum row by row, which is what `run_sec.py --block`
prints:

```python
import pandas as pd
frames = [model.Projection[i].result_cf()
          for i in range(len(model.Data.model_point_table()))]
block = pd.concat(frames).groupby(level="t").sum()
```

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `KLV_DE_S`'s columns but
two, and eight of its own. The first two of the ten below are `basiclife/BasicTerm_SE`'s:

| Column | Measured at | Meaning |
|---|---|---|
| `policy_count` | the start of month 0 for a point in force, before any event of the month; the issue month for any other | the policies still in force at the valuation date, those that have left since issue not among them, or the policies issued; not necessarily whole |
| `duration_mth` | the valuation date | the policy months **begun before** it: positive in force, 0 for a policy issued on it, `−k` for one issued `k` months later, `k` at most `Data.future_horizon_mth`, 120 |

Month 0 is the policy's first month to begin on the valuation date or after it. A policy
whose tenth anniversary is the valuation date is 120, and pays its eleventh annual premium
in month 0. So is one whose tenth anniversary is two weeks ahead: month 0 is that
anniversary's. One whose tenth anniversary was two weeks before is 121, and has paid that
premium; one issued two weeks before is 1, its first premium and its acquisition cost behind
it.

The other eight are what a policy in force brings with it, per policy, and are 0 or blank on
any other. `av_sur_pp_init` and `bonus_si_init` are `KLV_DE_S`'s. The balances among them
are those of the policy's **opening anniversary**, number `duration_mth // 12`, the one on
which its policy year under way in month 0 opens:

| Column | What it is | Why today's basis cannot give it |
|---|---|---|
| `prem_gross_pp_init` | the guaranteed *Bruttobeitrag* a year, before the *Ratenzahlungszuschlag* | struck at issue on the tariff of that day, and guaranteed for the term |
| `prem_freq_load_init` | the *Ratenzahlungszuschlag* multiplier agreed for its *Zahlweise*, 1.05 for 5 %, and 1 where nothing is paid in instalments | part of the guaranteed premium: a surcharge changed since is new business's |
| `unisex_share_1st_init` | the male weight of the first-order death rates its tariff was struck on: 0.5 as shipped, and 1 for a man or 0 for a woman on a sex-distinct tariff, as written before 21 December 2012 | every reserve is struck on those rates, and the blend is the tariff's |
| `av_sur_pp_init` | the *Überschussguthaben*, after the interest and the credit of the opening anniversary | the declarations of the years behind it |
| `bonus_si_init` | the *beitragsfreie Bonussumme* bought up to that anniversary and at it | the same |
| `term_bonus_pp_init` | the *Schlussüberschussanteil* credited up to that anniversary and at it | the same |
| `surplus_credit_pp_init` | the surplus credited at that anniversary, which under *Beitragsverrechnung* the bills of the policy year under way are net of: the whole of it, whatever the bills already paid have used | the declaration of that anniversary |
| `bfz_si_pp_init` | the *beitragsfreie Versicherungssumme* of a contract paid up at that anniversary or before | bought with the § 169 value of that day, and tested then |

A column is asked for where a cash flow reads it: the first two while the premiums run, to
the end of the *Beitragszahlungsdauer* or of `bfz_year`; `surplus_credit_pp_init` where
*Beitragsverrechnung* takes it off a bill still to come in the policy year under way;
`bfz_si_pp_init` from the anniversary `bfz_year` on; and the other four on every policy in
force. Elsewhere it may be blank, or hold what the administration system holds, and is
handed on as it stands, 0 for a blank alone. Some values are refused there all the same:

- any but 0 on a policy not in force;
- a `prem_gross_pp_init` that is no number, 0 or more, on a policy whose premiums are over:
  its reserves read it when no bill does;
- a `bfz_si_pp_init` on a contract that has not gone *beitragsfrei*, its `bfz_year` 0 or
  still ahead, and one above the sum insured on any.

No column holds a premium paid: the bills still to come in the policy year under way are
billed in their months, whatever the *Zahlweise*.

**What the balances hold goes by `duration_mth`, not by the date.** The contract credits
once a year, as a policy year closes. For a policy inside a policy year the opening
anniversary is its last one, and nothing has accrued since that a column would have to
bring; in the first year it is the issue, and the balances are 0. Where `duration_mth` is a
multiple of 12, it is the anniversary month 0 opens on: the valuation date, or a day less
than a month ahead. The year that closes with it is no month of the model, so the columns
hold its interest and its credit, though the insurer may still have to make them, and
`bfz_si_pp_init` the sum of a contract whose `bfz_year` is that anniversary. On the balances
of its ninth anniversary the anchor cell at its tenth would be paid 573.33 € less at the
*Ablauf*.

An extract that has the balances before that close gives one month fewer, `12k − 1`. Month 0
is then the month under way, and closes the year itself, at the declaration of the first
valuation year. It bills a monthly payer, and no other, for that month a second time, so a
monthly payer's balances are brought forward instead, and the model does it: `av_sur_pp(k)`,
`bonus_si_pp(k)`, `term_bonus_pp(k)`, `surplus_credit_pp(k − 1)` and, where the election
falls on that day, `bfz_si_pp()`, of the point at `12k − 1`, are what its columns hold at
`12k`.

A contract whose *Ablauf* is less than a month ahead has begun every month of its cover,
which is refused as past it. It too is given one month fewer, and month 0 pays it out. If it
has paid monthly to the end, it owes no bill in that month: it is given as an annual payer,
whose `prem_freq_load_init` is 1.

`KLV_DE_S`'s `pols_if_init` is `policy_count` here, and its `duration_init`, in whole years,
is replaced by `duration_mth`. For a policy in force the columns carried over mean what they
mean there: `issue_age` is the age at **issue**, and `policy_term`, `prem_term` and
`bfz_year` count from issue.

**What the extract must hold for the reserves to be the contract's.** They are struck on
the basis of its premium, § 169 VVG's *Rechnungsgrundlagen der Prämienkalkulation*, and the
model has that basis from the point:

- its `rechnungszins`, `rating_factor` and `zillmer_on`, and the premium and the share
  above;
- its `cost_id`, the row of `cost_table.csv` whose `alpha_rate` is the *Zillmersatz* of its
  tariff. The rows are a register of tariffs. A new tariff takes a new `cost_id`, and the
  three loadings of a row some policy was written on are never edited. The six columns
  beside them, the expenses and the commission, are today's assumptions for every policy;
- its `issue_year`, which decides the floor under the surrender value;
- the one first-order table of `mort_table.csv`.

A book written on two tables runs as two models. So does one on which two *Stornoabzug*
scales were agreed, or none where the clause is void, or two minimum sums for an election
still ahead: `lapse_table.csv` holds one scale, and `bfz_min_si` is one sum.

**A contract whose terms have changed since issue is stated as its parts**, each a point of
its own. The net premium, the acquisition cost on the *Beitragssumme* and so every reserve
are struck from the sum, the premium, the terms and the `rating_factor` of the point, as
though those had stood since issue. One point with today's sum and today's premium would
give the contract the reserve of another. Take the anchor cell after ten increases of 5 %,
126 months in: today's sum is 81,444.73 € and today's premium 3,723.56 €. As one point it
has a § 169 value of 33,314.89 € at the end of its eleventh year, and as the eleven
contracts it is made of 27,568.63 €. Nothing refuses the one point, but its
`check_equivalence_resid(0)` is 9,369.79 €, and theirs are 0.

| What has changed | The points |
|---|---|
| an increase, a step of a *Dynamik* among them | the contract as it was; and each increase as a contract of its own from the day it took effect: the sum and the premium it added, the age and the years left on that day, a `duration_mth` counted from it, the tariff it was struck on, and the `issue_year` of the contract that agreed it. A step that was declined is none |
| a premium reduced, and the rest *beitragsfrei* | two of the contract's own `duration_mth`, which share its sum and its balances: the part still paid for, at the premium now paid; and the part made *beitragsfrei*, with its `bfz_year` and `bfz_si_pp_init` |
| a part surrendered | what is left: the sum, the premium and the balances that remain |
| anything else, a term or a *Risikozuschlag* | the *beitragsfreie* sum the reserve of that day buys, as a contract paid up; and the rest of the sum insured as a contract from that day for the premiums since, with `zillmer_on` 0 unless acquisition cost was charged anew |

Every amount is in proportion to the sum, the premium and the balances, so parts of a
contract pay together what it pays. Three things go by the part, though. Each bears the
expenses of a policy, eleven parts 495 € of maintenance a year for 45 €, and counts as one
in `pols_if`; so all but one take a `cost_id` with the loadings of their tariff and no
expenses. An increase leaves, and bears the *Stornoabzug*, at the rates of its own policy
years, and can be stated only at an age the model takes, 18 to 60. And an election ahead is
tested on the sum of each part.

A contract made *beitragsfrei* between two anniversaries gives as `bfz_year` the anniversary
before that day. A changed *Zahlweise* or *Überschussverwendung* needs no parts: the columns
hold the present one, and a balance of the former stands beside it.

`Data.model_point_table()` checks the whole table as it is read, and names every point at
fault: a column missing, a number that is not one its column can hold, a paying term or an
election past the cover, an opening state on a policy that is not in force, and one that
contradicts itself. A `rechnungszins` of 0.25 was given in per cent, and so was a
`rating_factor` of 150; it is the whole multiple, from 1 to 10, so 0.5 for a
*Risikozuschlag* of 50 % is refused too. An annual payer, or an *echt* one, pays no
surcharge; no man was written on women's rates alone, nor anyone since 2013; nothing is
credited before the first anniversary; and a paid-up sum needs an election behind it, and is
no larger than the sum it replaces, to 1 %, so that an extract may round it to the cent. It
needs none of the three columns the generator adds, `row_kind`, `source_policy_id` and
`source_mth`, which no formula reads.

**A premium that runs is held to the contract's own net premium.** `proj_len()`, which every
report and every check reads first, refuses a `prem_gross_pp_init` below
`prem_net_level_pp()`, by more than a cent, or above twice it. A right one lies above it by
its loadings: 1.06 to 1.25 times it on the tariff as shipped, and up to 1.29 times at the
40 ‰ allowed until 2014. One below it was given per instalment or per half-year, or for part
of the sum; one above twice it, for the whole term. A policy fee large enough to double the
premium of a small contract is left out of it.

**Three bounds say which contracts the model takes**, and `proj_len()` refuses one outside
them. In modelx a bound is a Reference, and to widen it is to set it. The compiled model has
caches of a fixed length, so some take a size in `spec_sec.py` and a rebuild too:

| Bound | Ships at | What widening it takes |
|---|---|---|
| `issue_age_min` | 18. The product is issued from 25, and an older book holds contracts written younger | nothing more: `mort_table.csv` starts at age 0 |
| `issue_age_max` | 60 | the size of `x`, and a rebuild. `mort_table.csv` has rows to age 120, the last a contract may reach |
| `policy_term_max` | 40, where `lapse_table.csv` ends | rows of `lapse_table.csv` for the years past 40, or its last row stands for them; the sizes of `t`, `k` and `x`; and a rebuild |

`Data.future_horizon_mth`, 120, is a fourth, on how far ahead a policy may be issued. To
raise it takes the size of `t` and a rebuild.

## What a policy in force keeps, and what of today reaches it

**The premium and the reserves are the contract's.** `prem_gross_pp()` and
`prem_freq_load()` return the columns on a policy in force; the equivalence is struck on
today's tariff, and the surcharge read from *freq_loading_table.csv*, only where a policy is
issued at the valuation date or after it. *β-Kosten* of 5 % for 3 % and *γ-Kosten* of 2 ‰
for 1.5 ‰ raise point 1's premium from 2,004.04 € to 2,074.69 € and leave point 15's at
2,004.04 €. The first-order rate `mort_rate_at_age(x)` weighs the sexes by
`unisex_share_1st()`, the contract's share, so `unisex_share` prices new business and moves
no *Rückkaufswert*. The **net** premium behind the reserves, `prem_net_level_pp()`, is no
column: a net premium follows from the basis alone, on any date.

**The floor under a surrender value is that of the year of conclusion.** § 169 Abs. 3 VVG
came with the VVG of 2008, and spreads the acquisition cost of a contract over its first
five years. An older contract is worth at least half of its *ungezillmerte Deckungskapital*,
the minimum the *Bundesgerichtshof* has read into its terms: entry R36 of
`references/regulatory-and-actuarial-references.md`, which cites those judgments and has not
read them, so that level is **[unverified]**. `res_min_pp(k)` takes the one or the other by
`issue_year`. Point 10, of 2012, is surrendered for 25,279.28 € in month 0; as a contract of
2007 it would be worth its *gezillmerte* reserve, and fetch 24,631.10 €. The right to unwind
an old contract whose policyholder was not properly told of the right to withdraw is not
modelled.

**The guarantees stand; the participation is declared anew, from the next anniversary.**
§ 153 VVG entitles a policyholder to participate, not to a level. But what a policy year
fixed when it began holds until it ends. The three balances move at an anniversary and
nowhere else, and a bill under *Beitragsverrechnung* is net of a credit already made. Halve
the declaration: point 15, whose next anniversary falls at the end of month 5, is paid
52,020.04 € on a death in any of months 0 to 4 as before, and 52,150.84 € for 52,478.77 € in
month 5. Point 21, valued on its ninth anniversary, pays the bill of month 0 less the
267.70 € credited that day, 1,736.34 €, as before, and that of month 12 rises to 1,942.02 €
from 1,702.79 €.

**An election already made is not made again.** Points 23 and 24 went *beitragsfrei* at
their tenth anniversary, and run on the 21,403.08 € they bought, whatever sum
`bfz_min_si` asks today. The election of point 25 is six months ahead. It would buy
897.49 €, below the 2,500 € of the *Mindestversicherungsleistung*, so § 165 VVG makes it a
surrender, and the point ends with month 5, as in `KLV_DE_S`.

**What of today reaches a policy in force**, every Reference and every column of the tables:

| | Reaches it | Does not |
|---|---|---|
| the References | `mort_be_factor`; `suicide_share` inside the § 161 window; `bfz_min_si` for an election still ahead; `term_surr_share` and `bwr_rate`, which ship at 0 | `unisex_share`; the bounds on what is issued, which refuse a point and move none; `roll_fwd_tol`; and `beta_shock`, `lapse_gap_a` and `ref_rate`, which no cell reads |
| `mort_table.csv` | the rates of its own sex, as the decrement; and the first-order rates of its reserves | |
| `lapse_table.csv` | the surrender rates and the *Stornoabzug* | |
| `surplus_rate_table.csv` | the three declared rates, from its next anniversary on | |
| `cost_table.csv`, the row of its `cost_id` | the expenses of maintenance and of a claim, their inflation, the renewal commission; and `alpha_rate` | `beta_rate`, `gamma_rate`, the acquisition expense and the *Abschlussprovision* |
| `freq_loading_table.csv` | the number of instalments its *Zahlweise* stands for | the surcharge |
| `deckrv_table.csv` | | both ceilings, which two checks read and no flow |

Two of them are the contract's and not today's: the first-order rates of `mort_table.csv`,
and the `alpha_rate` of a row. An edit there reprices the book. At 40 ‰ for 25 ‰ point 18
is surrendered for 2,184.56 € in month 0, and not for 2,590.38 €.

## The model points

`model_point_table_sec.csv` is generated by `tools/gen_sec_points.py` from `KLV_DE_S` and
its table, and the tests regenerate it and compare, so no row is typed by hand:

| Points | What they are |
|---|---|
| 1–14 | the twins of `KLV_DE_S`'s fourteen points: thirteen issued at the valuation date, and point 10, which `KLV_DE_S` already opened fourteen years in force |
| 15 | the anchor cell in force 126 months, mid-year |
| 16 | the single-premium cell, five years in |
| 17 | the abbreviated paying term, 180 months in, its last premium behind it |
| 18 | the monthly *unecht* cell, 30 months in, inside the § 161 window |
| 19 | the female quarterly cell in its last month |
| 20 | the *Bonussystem* cell, 90 months in |
| 21, 22 | the *Beitragsverrechnung* cell on its ninth anniversary, and on its twenty-fourth, its last bill due |
| 23, 24 | the cell that goes *beitragsfrei* after ten years, on that anniversary and five months after it |
| 25 | the cell whose election fails, half a year before it does |
| 26, 27 | the anchor cell issued 3 months after the valuation date, and the monthly *echt* cell issued 7 months after it |

A restated point opens with what S carries into that month, its count among it, 0.683 of a
policy at month 126, and from there on its premiums, claims and commissions are S's, the
shipped declarations being level. Its expenses are not, nor are point 10's: they inflate
from the valuation date, S's from issue. Point 10 opens with the 6,000 € of
*Überschussguthaben* `KLV_DE_S` gives it, and with no *Schlussüberschussanteil*, which that
model has no column for. A restated point also keeps S's `issue_year`, 2026, so the points
of this table share no one valuation date. The model reads that year for the rules the
contract was written under, and dates nothing by it.

## Counts and timings

| Instant | `pols_if_at(t, …)` | |
|---|---|---|
| the month opens | `BEF_NB` | what month `t − 1` carried in; at `t = 0`, `pols_if_init()` |
| new business joins | `BEF_DECR` | plus `pols_new_biz(t)`: this is `pols_if(t)`, which weights the row, its premium and its maintenance |
| deaths have left | `AFT_MORT` | what surrenders are taken from, and in the last month the *Ablauf* |
| surrenders have left | `AFT_LAPSE` | what month `t + 1` opens with |

A point in force opens with its `policy_count` and has no new business. One issued at or
after the valuation date opens with none, and its `policy_count` arrives in its issue month
as `pols_new_biz(t)`, which alone bears the acquisition expense and the
*Abschlussprovision*: on a policy in force both are sunk. The expense is not inflated,
however late the issue, as in `basiclife/BasicTerm_SE`. Before issue every count and every
cash flow is an exact zero.

A policy year closes at the end of month `anniv_mth(k)`, with the year's interest, its
credit and, in the election year, the paid-up purchase; a claim of that month is paid the
balances after the credit. So a policy that has begun a multiple of 12 months has them
behind it, and that anniversary's premium in month 0.

## Departures from KLV_DE_S

On a point issued at `t = 0` for one policy, under an `issue_year` since 2008, the model
computes what `KLV_DE_S` computes, in every cell the two share, in every month of the frame
and every policy year of the cover. Past the frame S's rates and sums go on as though the
cover did, and here they are 0. What differs besides, and where:

| Cell | Here | Why |
|---|---|---|
| `proj_len()` | months from the valuation date; refuses a point past its cover, one the contract does not issue, a premium in force that is no year's, and a Reference that is no number | S counted from issue, and projected whatever it was given |
| `pols_if_init()` | the count in force at the valuation date, 0 for new business | `BasicTerm_SE`'s meaning |
| `prem_gross_pp()`, `prem_freq_load()`, `mort_rate_at_age(x)` | the premium, the surcharge and the blend of the point in force | above |
| `term_bonus_pp(k)`, `surplus_credit_pp(k)`, `is_paid_up(k)`, `bfz_si_pp()` | open on the columns; S opened its in-force point on 0, on no credit, and on an election tested again | above |
| `res_min_pp(k)` | half the net reserve for an `issue_year` before 2008 | S gives every contract § 169's floor, and ships none as old |
| `decl_rate(k)`, `term_rate(k)`, `ans_rate(k)` | the rates of year `decl_year(k)`, and 0 for a policy year closed before the valuation date | the valuation clock |
| `inflation_factor(t)` | on `t`, where S's takes the policy year | the valuation clock |
| `expenses(t)`, `commissions(t)` | acquisition on `pols_new_biz(t)`; the renewal commission from the second **policy** year | S took the first at `t = 0`, and counted the second from the first year of its frame |
| `check_equivalence()` | asked where this model strikes the premium, and True in force | below |
| `prem_gross_pp()`, `mort_rate_at_age(x)` | refuse loadings that exceed the annuity, an age the table does not give, and a rate that reaches 1, naming the point | S returned a negative premium, or raised without a name |
| `av_sur(k)`, `av_sur_at(k, timing)` | weighted by `pols_if_y(k)`, the policies in force when year `k` opens, or at the valuation date in the year under way | S weighted by its month `12 k`, which on this clock is another month |
| `pols_exit_cum(t)` | the running sum of the exits, which `check_decrement_closure()` closes on | S summed them anew in every month |
| `claims(t, ALL)` | S's `claims(t)`, the three kinds together | a compiled cell takes no default of `None` |

S's `duration_init()`, `t_start()` and `proj_len_y()` have no counterpart: the first is a
column this table does not carry, the frame always starts at 0, and the third was
`policy_term()` by another name.

**The renewal commission of point 10.** `KLV_DE_S` pays the *Bestandsprovision* from the
second policy year of its frame, so its in-force point earns none on the premium of month
168. The policy is then in its fifteenth year, and here the commission is paid: 1.5 % of
1,531.21 €, 22.97 € in month 0. Expense inflation apart, it is the one payment in which a
twin of an S point parts from S.

**The equivalence of a premium already struck.** A premium in force is given, to the cent
and perhaps with a policy fee in it, so `check_equivalence()` asserts nothing there. Its
residual is formed all the same. `check_equivalence_resid(0)` is the distance, in present
value at issue, between the premium given and the one the point's own basis strikes. A large
one says that the extract's `cost_id`, `rechnungszins` or share is another tariff's, or that
the contract has changed since issue and stands in one row.

**Five things S does are kept**, and a user of either model should know them:

- **A surrender forfeits the *Bonussumme*.** Under the *Bonussystem* `surr_value_pp` pays
  nothing for it, though § 169 Abs. 7 VVG makes a surplus already allocated payable with the
  *Rückkaufswert*. Point 20 has one that holds a reserve of 747.07 €, and is surrendered for
  11,825.72 € with it or without it. Point 8 at the end of its twentieth year is surrendered
  for 37,870.06 €, and 6,860.32 € are lost beside them. Of all its surrenders, weighted by
  their rates, the model pays 7,967.46 €, and 1,046.39 € are lost.
- Nor is a *Rückkaufswert* held to what a death that day would pay, as § 169 Abs. 2 VVG
  has it. That matters where `death_ratio` is below 1: point 14, at 0.6, is surrendered for
  20,279.67 € at the end of its ninth year, when a death pays 18,000 €.
- A credit that finds no bill under *Beitragsverrechnung* is paid nowhere: what exceeds the
  year's premium, every credit once the premiums are over, and the last policy year's. Point
  9 is credited 850.00 € in its last month, and its *Ablauf* does not pay it. On a paying
  term of 15 years for 25 the same policy would lose 8,907.87 € of the 14,009.81 € it is
  credited.
- `beta_shock`, `lapse_gap_a` and `ref_rate` are the parameters of two dynamic lapse
  constructions that `KLV_DE_S` describes. No cell of either model reads them, so they move
  nothing at any value.
- An election that fails in the last policy year, `bfz_year` equal to `policy_term`,
  surrenders the cohort in the month of the *Ablauf*, which pays it again.
  `check_decrement_closure()` and `check_pols_roll_fwd()` are False there. No shipped point
  does it.

The shipped numbers agree to about 1e-12 rather than to the last bit, because the sums are
plain loops here and `sum()` in S, which Python 3.12 made a compensated sum.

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
python build_sec_cy.py kapitallebensversicherung                  # in place
python build_sec_cy.py kapitallebensversicherung --out /tmp/klv   # elsewhere, with the CSVs
```

It exports the model to `KLV_DE_SEC_nomx/`, which runs without modelx, then compiles that
into `KLV_DE_SEC_nomx_cy/`, whose spaces are C extension types. It needs
`pip install modelx-cython` and a C compiler, and takes about a minute. The result imports
as a package from the directory that holds it, and reads the CSVs beside it:

```
>>> from KLV_DE_SEC_nomx_cy import mx_model as model
>>> model.Projection[9].result_cf()               # point 10, compiled
```

**Compiled, no cache is ever cleared.** An ItemSpace takes the References when it is made
and keeps what it computes until it is deleted, so set every Reference on a model just
imported, before anything is computed, where modelx would recompute.

### What compiling changed, and why

- **Inputs are vectors.** No projection cell reads a DataFrame. `Data` hands each point's
  attributes over as int64 or float64 vectors read at `idx`, and each table as an array
  indexed by the integers that key it, padded from 0 so that the index is the attained age
  or the 1-based year of the file.
- **Text is decoded in `Data`.** Sex, *Zahlweise*, premium form, *Überschussverwendung*,
  scenario and tariff become the numbers they select, and a text that selects nothing is
  refused there, naming every point that carries it.
- **Timings and kinds are int References** named as the strings they replace:
  `claims(t, DEATH)`, `pols_if_at(t, BEF_DECR)`.
- **Sums are loops** and every branch of a cell returns one type, so every cell a projection
  runs, and every check, is a C `double`, `long long` or `bint`. The reports,
  `model_point()` and the eight label accessors stay Python: only a reader calls them.

### The sample and the spec

`sample_sec.py` is the run mx2cy types each cell from. It calls every cell on every
committed point, and the labels once more on a copy whose labels are blank, so that they
compile to Python objects and return a blank as modelx does.

`spec_sec.py` sizes each cell's C-array cache from the contract the model's own References
state, `policy_term_max` 40, `issue_age_max` 60 and `Data.future_horizon_mth` 120:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 602 | the month after the longest frame: forty years of cover issued 120 months on |
| `t`, `timing` and `t`, `kind` | 602 by 4 | the four codes of each |
| `k` | 42 | policy year 40's end |
| `k`, `timing` | 42 by 5 | the instants of the reserve and of the *Überschussguthaben*, coded 0 to 4 |
| `x` and `sex_code`, `x` | 101 and 2 by 101 | attained age 99 |

`proj_len()` refuses a point outside those bounds in modelx as compiled, so no report runs
past a cache. Raise one of the three, and the sizes must be derived again and the model
rebuilt; [The in-force interface](#the-in-force-interface) says what else each takes.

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
rate, a path with a gap; an age the mortality table does not give,
`point_id 1: mort_table.csv has no rate at age 61`; a point past its cover,
`point_id 10: duration_mth 360 is at or past the end of cover, policy month 360`; one the
contract does not issue, `point_id 14: issue_age 61 is above issue_age_max, 60`; a premium
that is not a year's, `point_id 18: prem_gross_pp_init 167.0 is below the net premium of its
basis, 1811.15 a year`; a tariff no premium can be struck on; and a Reference that is no
number, or lies outside its domain, `suicide_share must be a number from 0 to 1, not nan`.
An argument past a cache raises `IndexError` in the compiled model alone. An int Reference
given a fraction is cut to a whole number on the compiled model as it is set, before any
formula sees it: `Data.future_horizon_mth` 2.5, which modelx refuses, is 2 there.

### Speed

`python tools/bench_sec_cy.py delib/kapitallebensversicherung` times one block run on three
engines: modelx, the export and the compiled model. Each runs the committed table repeated,
in a process of its own, projecting and releasing a point at a time as `run_sec.py --block`
does. `net_cf` is `net_cf(t)` summed over the frame, the projection alone, as
`basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is the report, which
builds a DataFrame for each point.

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,021 | 0.312 ms | 0.8 ms | 88 MB |
| export | 621 | 3.29 ms | 3.76 ms | 88 MB |
| modelx | 135 | 105 ms | 110 ms | 108 MB |

On `net_cf` the compiled model runs 10.5 times its export and 336 times modelx. Each time is
the fastest of three runs, on 4 vCPUs of an Intel Xeon at 2.10 GHz with Python 3.13 and gcc
13.3 at a load of 0.9 to 1.1, taken 2026-12-27; the engines agreed on the block's `net_cf`
to 1e-9.

## Tests

`tests/test_kapitallebensversicherung_de_sec.py` holds what this page says, and
`tests/test_model_conventions_de.py` and `tests/test_compiled_conventions_de.py` hold the
model to what every `_DE_SEC` model must do.

- **The twin identity**: on the thirteen new-business twins every cell of `KLV_DE_S`'s
  agrees at every argument its reports evaluate, so the worked example of
  [`technical-notes.md`](technical-notes.md) holds here with no number restated.
- **The splice**: S's points, and four variants of them that take *Beitragsverrechnung* in
  monthly bills its credit outgrows, a woman's *Bonussystem* made *beitragsfrei*, a tariff
  of 40 ‰ whose *Zillmerung* outweighs the first year's reserve, and an election after the
  last premium, are restated in force at sixty-four chosen months, first and last months,
  anniversaries and the ends of the paying terms and of the § 161 windows among them, and
  continue the S projection in every cell; with what ships off switched on, expense
  inflation off, and uneven declarations moved to the valuation date. And every eleventh
  month of every S point, or every month on the full grid, opens on S's.
- **Future new business**: issued `k` months on, a point is the S projection `k` months on,
  behind exact zeros.
- **The count**: 2.5 times `policy_count` is 2.5 times every flow and moves nothing per
  policy; the checks close on no policy and on a million, and each fails on a fault of its
  kind, of a euro or so a contract, at one contract, a million and a thousand million.
- **The valuation clock**: two policies credited in one month are credited one rate,
  whatever their ages, today's reaches a policy at its next anniversary, and a month's
  maintenance costs the same on every policy.
- **The opening anniversary**: a contract given with the balances after a close less than a
  month ahead, and one given a month fewer with those before it, are one contract; and one
  whose *Ablauf* is less than a month ahead is paid out in month 0.
- **What a contract keeps**: today's tariff moves no premium and no reserve in force; the
  surrender value of a policy in force is the one a recursion outside the model forms on the
  contract's own basis, on men's rates, women's or the blend, and before 2008; what of today
  reaches a policy is the list above, no more and no less; and a contract cut in two pays
  what it paid whole, and one with ten increases is the eleven it is made of.
- **What is refused**, each by its whole message, in modelx and compiled; the premium's two
  bounds, to a cent; the bounds on what is issued, which, widened, let S's projection
  through; and what is not asked for, because no cash flow of the point reads it.
- **The compiled model** against modelx, bit for bit, as above; its stack, its caches and
  its runner.
- **The committed table** is what `KLV_DE_S` generates, and every committed point computes
  what it computed when it was frozen.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #delib-std
[unverified]: #delib-unverified
<!-- END generated citation links -->
