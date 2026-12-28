# In-Force Implementation Notes

**Status:** Draft, 2026-12-23. `Sofort_DE_SEC` is [`Sofort_DE_S`](model.md) taught to
project from a valuation date. Besides contracts concluded at that date, it takes contracts
already in force there, waiting for their first instalment or in payment, and contracts to
be concluded in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what running
in force changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E`
for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Sofort_DE_S` on another time axis, and it reads `Sofort_DE_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are sourced, and every level,
> the mortality above all, is a **[std]** standardization, because DAV 2004 R is proprietary
> and no German insurer publishes its charges. Replace them with company data before drawing
> any conclusion from the numbers.

## Run it

```bash
python products/sofortrente/run_sec.py             # point 1, issued at t = 0
python products/sofortrente/run_sec.py 10          # point 10, in force
python products/sofortrente/run_sec.py --block     # every model point, summed
python products/sofortrente/run_sec.py 10 --cython # on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves is committed, and `.gitignore`
covers it.

Three lines to the same thing for point 10, from this directory:

```python
import modelx as mx
model = mx.read_model("Sofort_DE_SEC")
model.Projection[9].result_cf()      # point 10, the table's tenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does: `Projection[9]` is point 10, and its `point_id()` says so. `result_cf()` has
`Sofort_DE_S`'s eight columns with one row per month from the valuation date, `t = 0 …
proj_len() − 1`; `result_pols()` sets out the survival, the payment factor and the amounts
per contract behind it, `Sofort_DE_S`'s and `pols_new_biz`.

## Two clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the contract, and `proj_len()` is the
  number of months from the valuation date to the end of the contract's frame.
- **`duration_mth(t)`, the policy clock**, is the policy month whose events month `t` holds,
  counted from 0 at *Vertragsbeginn*: `duration_mth_init() + t`, with `duration_mth_init()`
  read from the model point, the policy months begun before the valuation date. It is
  `Sofort_DE_S`'s `t`, and the contract runs on it, through `duration(t) = duration_mth(t)
  // 12`, `policy_year(t) = duration(t) + 1` and `age(t, life) = entry_age(life) +
  duration(t)`. A cell of a policy month takes `k`, as `Sofort_DE_S`'s `tariff_lives(k,
  life)` does.

Point 10 is 156 months in force: at `t = 0` its fourteenth policy year begins, its annuitant
is 78, and its frame has 516 rows. `Sofort_DE_S` runs the same contract in rows labelled 156
to 671. Point 24 is the refund cell concluded four months after the valuation date: it is on
the books from `t_entry() = 4`, rows 0 to 3 are zeros, and its frame has 676.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the *Aufschubzeit*, the months an instalment falls due in, the *Rentengarantiezeit*, the instalments the refund is net of, the anniversaries the *Überschussrente* steps at, the attained ages, and the calendar years of the generational surface and of the *Höchstrechnungszins* | expense inflation, `infl_factor(t) = 1.015 ^ (t // 12)` |

Mortality improvement needs no valuation date. A life attains age `x` in the year
`birth_year(life) + x`, whenever it is valued, and reads that year's rate. The shipped rows
keep the years of the points they were taken from, so at their common `t = 0` they stand at
different calendar dates; the contracts of a real block share one.

Expense inflation alone runs on `t`. It inflates the maintenance and the payment run, whose
two References are therefore in valuation-date euros for every point alike; `Sofort_DE_S`
inflates them from *Vertragsbeginn*. The acquisition cost is not inflated, of a contract
concluded in ten years no more than of one concluded today. Because row `t` is the same
month for every point, the frames of a block line up and sum row by row, which is what
`run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[i].result_cf()
          for i in range(len(model.Data.model_point_table()))]
block = pd.concat(frames).groupby(level="t").sum()
```

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Sofort_DE_S`'s columns,
with `duration_mth` in place of `duration_mth_init`, and four of its own. The first two here
are `basiclife/BasicTerm_SE`'s:

| Column | Measured at | Meaning |
|---|---|---|
| `policy_count` | the valuation date for a point in force; the issue month for any other | the contracts that still owe something, or the contracts concluded; not necessarily whole. A contract whose annuitant has died owes something while its guarantee or its survivor's annuity runs. Where a life's survival is a share, below, a point in force also counts contracts concluded |
| `duration_mth` | the valuation date | the policy months **begun before** it: positive in force, 0 for a contract concluded on it, `−k` for one concluded `k` months later, `k` at most `Data.future_horizon_mth`, 120 |

Month 0 is the contract's first month to begin on the valuation date or after it. A contract
whose tenth anniversary is the valuation date is 120, and is paid that anniversary's
instalment in month 0; one whose tenth anniversary was two weeks before it is 121, and has
been paid it; one concluded two weeks before it is 1, its *Einmalbeitrag* and its
acquisition cost behind it.

The other four are what a contract in force brings with it, per contract:

| Column | What it is | Why today's basis cannot give it |
|---|---|---|
| `annuity_pp_init` | the *garantierte Rente* per instalment, above 0: the annuitant's in full, whoever is alive. It is `Sofort_DE_S`'s own column: on a contract not in force, 0 has today's tariff strike the annuity, and a value above 0 is a quoted one | struck at *Vertragsbeginn* on the tariff of that day, and guaranteed for life (§ 163 VVG apart) |
| `annuity_surp_pp_init` | the *Überschussrente* per instalment, the annuitant's in full too, as it stands in the last policy month begun before the valuation date, an instalment paid of it or not | granted at *Rentenbeginn* and raised since on the scales of those years, which today's need not be |
| `lives_if_init_1` | the probability that the annuitant is alive at the valuation date: 1 or 0 from an insurer's records, a share of the contracts concluded where the point stands for a cohort | a fact by then, where a survival rolled forward from *Vertragsbeginn* is an estimate |
| `lives_if_init_2` | the same of the second life | the same |

The last three are 0 on a contract not in force.

**The deaths are in the shares or in the count, never in both.** With each life given as 1
or 0, `policy_count` is the contracts that still owe something at the valuation date. With a
share, it is the contracts as concluded, those ended since among them, because their deaths
are in the share.

The model multiplies the shares of two lives as independent, which they are not among
contracts that are still running. So a group on two lives is entered as one row for each
state of its lives. Of 100 contracts like point 18's, let 40 have both lives alive, 20 the
annuitant alone and 40 the second life alone. As three rows they are paid 30,128 € in month
0. As one row of 100 with the shares 0.6 and 0.8 they would be paid 28,406 €, eight of them
taken for ended.

**A survivor is paid `surv_pct` of the two annuities.** An extract that holds the 60 % in
payment is divided by 0.6 before it is entered, or the survivor is paid 36 %.

What nothing reads is not asked for, and may be blank:

| Columns | Asked for on |
|---|---|
| `surv_age`, `surv_birth_year`, `surv_sex`, `lives_if_init_2` | a contract with a second life, `surv_pct` above 0 |
| `single_prem` | a contract not in force, which pays it, and one with a refund, which is measured from it |
| `tariff_int_rate`, `entry_year` | a contract whose annuity today's tariff strikes. Where another gives them, the year must be one and agree with the years of birth, and `check_tariff_int_rate()` holds the rate to the cap of that year |

`Data.model_point_table()` checks the whole table as it is read, and names every point at
fault: a column missing; a number that is not one its column can hold, such as a share or an
interest rate in per cent; an opening state on a contract that is not in force; a contract
in force without its annuity; a surplus annuity before *Rentenbeginn*, or on a contract
without surplus; a contract whose last life died in its *Aufschubzeit*, which that death
ended; and a life whose year of birth is more than a year off `entry_year` less its age at
entry, whose mortality would be another generation's. A surplus annuity of 0 is accepted in
payment, since a contract written at a high *Rechnungszins* may have been granted none. An
administration extract needs none of the three columns the generator adds, `row_kind`,
`source_policy_id` and `source_mth`, which no formula reads.

## What a contract in force keeps, and what of today reaches it

**The *garantierte Rente* is the contract's.** `annuity_guar_pp(t)` returns the column on a
contract in force. Today's tariff, its first-order table, its unisex blend and its two
loadings, strikes an annuity only where one is concluded at the valuation date or after it:
had the model struck every annuity anew, a change of tariff would have rewritten the book.
`check_equivalence()` is True on a given annuity and asserts nothing, as in `Sofort_DE_S`,
and `check_tariff_int_rate()` holds the contract to the *Höchstrechnungszins* of the year it
was concluded in.

**The *Überschussrente* granted is the contract's; what is declared next is today's.** A
surplus annuity is promised for one policy year at a time. So `annuity_surp_pp(t)` pays
`annuity_surp_pp_init` until the next policy anniversary, and steps it there and at each one
after by today's `surplus_growth`. Point 15, thirty months in, is paid the 37.00 € it was
granted to month 5 and 37.37 € from month 6, its third anniversary; at a growth of 3 % in
place of 1 % it is paid 38.11 € there, and nothing before moves. A grant that today's scale
would not have given is carried on as it is.

Where `duration_mth` is a multiple of 12, month 0 is an anniversary's, on the valuation date
or less than a month after it. The column is then the annuity before that step, and month 0
takes the step: point 16, 120 months in, brings 39.66 € and is paid 40.06 € in month 0.

The opening share of the scale, `surplus_init_pct`, is granted once, at *Rentenbeginn*.
Today's reaches new business and a contract whose *Rentenbeginn* is month 0's or a later
one, and no other: one paid in arrears and waiting for its first instalment has its grant
already.

**The lives are the contract's.** Survival opens on the two columns and rolls forward from
there. Death takes a life and never the count, so a contract in its *Rentengarantiezeit*
pays in full with nobody alive: with its annuitant dead, point 15 pays the beneficiaries the
ninety instalments left, and then nothing. Point 18, twenty-five years into a joint-life
annuity of 358.67 €, pays 215.20 € with the annuitant dead and the second life alive. A
contract that owes nothing any more projects zeros to the end of its frame, as the last rows
of `Sofort_DE_S` do.

**The instalments already paid need no column.** The guaranteed annuity has never changed
and the payment months are the contract's, so `cum_annuity_guar_pp(t)` opens on the annuity
times `instalments_paid_pm(k)`, the instalments fallen due by policy month `k`. The
*Kapitalrückgewähr* is net of the guaranteed instalments alone, and follows: point 17 has
been paid 333, its refund is 189.18 € once month 0's is paid, and nothing from month 1 on.
The *Rentengarantiezeit* is a window of policy months, and follows too. Only § 163 VVG can
change the annuity. Where it did, a contract with a refund is entered with `single_prem` as
the refund it still owes plus the annuity as it now stands times the instalments already
fallen due.

**The rest is today's, from month 0 on.** The second-order mortality, with its improvement
and `mort_base_year`, and the cost of keeping a contract and of paying an instalment, with
its inflation, reach every contract; and its frame runs to `omega_age`, or to the end of a
longer guarantee. Beside these and the surplus scale no input moves a contract in force: the
first-order rates, `mix_male` and the two loadings strike new annuities alone, the
acquisition cost falls on new contracts alone, and the *Höchstrechnungszins* history is read
by a check alone.

Three quantities are **not** the contract's own and are said so: `annuity_factor()`,
`annuity_pp_derived()` and `refund_pv()` are today's tariff on every point. On a contract in
force they say what its *Einmalbeitrag* would buy at its own *Rechnungszins* on today's
first-order table, where the row gives both, and enter nothing.

## The model points

`model_point_table_sec.csv` is generated by `tools/gen_sec_points.py` from `Sofort_DE_S` and
its table, and the tests regenerate it and compare, so no row is typed by hand:

| Points | What they are |
|---|---|
| 1–14 | the twins of `Sofort_DE_S`'s fourteen points: thirteen concluded at the valuation date, and point 10, which `Sofort_DE_S` already opened thirteen years in force |
| 15, 16 | the anchor cell in force 30 months, inside its guarantee, and 120 months, its guarantee just over |
| 17 | the refund cell in the last month its refund is above 0 |
| 18, 19 | the two joint-life cells: 300 months in, with no guarantee, and 100 months in, inside one of twenty years |
| 20 | the deferred cell, 30 months into an *Aufschubzeit* of five years |
| 21 | the quarterly cell, between two instalments |
| 22 | the cell in arrears a month after *Vertragsbeginn*, its first instalment month 0's |
| 23 | point 10's contract 200 months in, its guarantee over |
| 24, 25 | the refund cell concluded 4 months after the valuation date, and the deferred cell concluded 7 months after it |

A restated point opens with what S carries into that month, the survival of each life among
it, 0.840 at month 120, and from there on its instalments, its surplus and its refund are
S's. Its expenses are not: they inflate from the valuation date, S's from *Vertragsbeginn*.

## Counts and timings

| Instant | `pols_if_at(t, …)` | |
|---|---|---|
| the month opens | `BEF_NB` | what month `t − 1` carried in; at `t = 0`, `pols_if_init()` |
| new business joins | `BEF_DECR` | plus `pols_new_biz(t)`: this weights every cash flow of the row |

No instant follows the deaths, because the count is not decremented. Death takes a life's
survival, `lives_if(t, life)`, and every amount per contract is weighted by it, as
`Sofort_DE_S` weights its own by a constant number of contracts.

`pols_if(t)` is another measure, and keeps `Sofort_DE_S`'s meaning: the contracts on which a
payment obligation remains, all of them while the guarantee runs or the annuitant lives. It
carries the maintenance expense. It falls as the lives die, so it is not the count before
decrements that `pols_if(t)` is on the library's other models. The guarantee runs from the
month of its first instalment, so a contract paid yearly in arrears whose annuitant has died
counts for nothing until that month.

A point in force opens with its `policy_count` and has no new business. One concluded at or
after the valuation date opens with none, and its `policy_count` arrives in its issue month
as `pols_new_biz(t)`, which alone brings the *Einmalbeitrag* and bears the acquisition cost:
on a contract in force both are behind it. Before issue every count and every cash flow is
an exact zero.

## Departures from Sofort_DE_S

On a point concluded at `t = 0` the model computes what `Sofort_DE_S` computes, to the last
bit on the shipped points, in every cell the two share and in every month of the frame. Past
the frame S's amounts go on as though the contract did, and here they are 0. What differs
besides, and where:

| Cell | Here | Why |
|---|---|---|
| `proj_len()` | months from the valuation date; refuses a contract past its end, a life older than the mortality table, a guarantee that outruns every life, and a Reference that is no number | S counted from *Vertragsbeginn*, and projected whatever it was given; `end_mth()` is the length it counted |
| `pols_if_init()` | the count in force at the valuation date, 0 for new business | `BasicTerm_SE`'s meaning |
| `annuity_guar_pp(t)`, `annuity_surp_pp(t)`, `lives_if(t, life)`, `cum_annuity_guar_pp(t)` | open on what the contract in force brings | above |
| `infl_factor(t)` | on `t` | the valuation clock |
| `premiums(t)`, `expenses(t)` | the *Einmalbeitrag* and the acquisition cost on `pols_new_biz(t)` | S took them at `t = 0` |
| `annuity_pp_derived()` | refuses, naming the point, a tariff on which no instalment is ever paid, and one on which the loadings and the refund leave nothing of the *Einmalbeitrag* | S divided by zero on the first, and struck an annuity of 0 on the second |
| `max_tariff_int_rate()` | infinity on a given annuity whose year the file has no band for | no tariff of this model struck it; S raised |
| `check_annuity_roll_fwd()` | asks month 0 for no less than the annuity paid before the valuation date | the ratchet of a contract in force |
| `check_refund_run_off()` | counts the instalments from *Vertragsbeginn*, and accepts a refund they had exhausted by the valuation date, and one they do not exhaust before the frame ends | S failed both |
| the tolerance of a `check_*()` | `roll_fwd_tol` of the flows the check compares in the month, or of an amount or a probability of one contract | S's is of the *Einmalbeitrag* times the number of contracts: nothing to hold a flow to where a row in force leaves the premium blank, and on a large count enough to pass a wrong instalment |
| `mort_rate_gen(x, table_sex, life, basis)` | takes the life where S takes its year of birth | a cache is sized by its arguments, and a point has two lives at most |
| `annuity_payments(t, ALL)`, `claims(t, ALL)` | S's `annuity_payments(t)` and `claims(t)`, the two kinds together | a compiled cell takes no default of `None` |
| `is_payment_pm`, `instalments_paid_pm`, `certain_floor_pm`, `mort_rate_tariff_y`, `mort_rate_tariff_mth_y`, `tariff_death_pv` | the cell of a policy month or a policy year that the tariff reads, behind S's cell of `t` or beside it | S passed a policy month to a cell of `t`, which on this clock is another month |

S's `t_start()` has no counterpart: the frame always starts at 0.

**A guarantee behind an *Aufschubzeit* is paid for annuitants who never reached it.** S pays
an instalment of the *Rentengarantiezeit* whoever is alive, so the beneficiaries of an
annuitant who died before *Rentenbeginn* are paid the whole guarantee, and the tariff
charges for it. This model computes what S computes. `Data` still refuses a contract in
force whose last life died in its *Aufschubzeit*, since such a death pays the refund, where
one was bought, and ends the contract. No shipped point has both an *Aufschubzeit* and a
guarantee. Point 6 with ten years of guarantee in place of its refund pays 6,184 € of
guarantee claims, 2,513 € of them for annuitants dead by *Rentenbeginn*.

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
python build_sec_cy.py sofortrente                    # in place
python build_sec_cy.py sofortrente --out /tmp/sofort  # elsewhere, with the CSVs
```

It exports the model to `Sofort_DE_SEC_nomx/`, which runs without modelx, then compiles that
into `Sofort_DE_SEC_nomx_cy/`, whose spaces are C extension types. It needs
`pip install modelx-cython` and a C compiler, and takes about a minute. The result imports
as a package from the directory that holds it, and reads the CSVs beside it:

```
>>> from Sofort_DE_SEC_nomx_cy import mx_model as model
>>> model.Projection[9].result_cf()               # point 10, compiled
```

**Compiled, no cache is ever cleared.** An ItemSpace takes the References when it is made
and keeps what it computes until it is deleted, so set every Reference on a model just
imported, before anything is computed, where modelx would recompute.

### What compiling changed, and why

- **Inputs are vectors.** No projection cell reads a DataFrame. `Data` hands each point's
  attributes over as int64 or float64 vectors read at `idx`, and the mortality and the
  improvement table as arrays indexed by the integers that key them, padded from 0 so that
  the index is the attained age. One cell reads each table, and takes an age outside it at
  the nearest age it gives, as `Sofort_DE_S` does.
- **Text is decoded in `Data`.** Sex, refund form, payment timing and surplus form become
  the numbers they select, and a text that selects nothing is refused there, naming every
  point that carries it.
- **Timings, kinds, sexes and bases are int References** named as the strings they replace:
  `claims(t, REFUND)`, `mort_rate_at_age(x, U, FIRST)`. The four kinds have four codes, so
  each of the two flows refuses the other's.
- **The refund's tariff is a loop.** `Sofort_DE_S` lists the months a death can fall in,
  then bisects over the list. Here the list is a cell, `tariff_death_pv(k)`, read in the
  same order, so the bisection ends on the same bits.
- **Sums are loops** and every branch of a cell returns one type, so every cell a projection
  runs is a C `double`, `long long` or `bint`. The two reports, `model_point()` and the five
  label accessors stay Python: only a reader calls them.

### The sample and the spec

`sample_sec.py` is the run mx2cy types each cell from. It calls every cell on every
committed point, and the labels once more on a copy whose labels are blank, so that they
compile to Python objects and return a blank as modelx does.

`spec_sec.py` sizes each cell's C-array cache from the contract the model's own References
state, `omega_age` 121 and `Data.future_horizon_mth` 120:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1574 | the month after the longest frame: a life insured from birth, issued 120 months on |
| `t`, `life`; `t`, `timing`; `t`, `kind` | 1574 by 5 | the five kinds; gcc names a cache by its first size, so the three share the second |
| `k` | 1454 | the policy month after the last of that frame |
| `k`, `life` | 1454 by 3 | life 2 |
| `y`, `life` | 122 by 3 | 121 completed policy years |
| `x`, `basis`; `x`, `table_sex`, `basis`; `x`, `table_sex`, `life`, `basis` | 242 by 2; by 3 by 2; by 3 by 3 by 2 | attained age 240, an annuitant of 120 beside a second life insured from birth |
| `life` | 3 | life 2 |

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
by its label: every rule of *The in-force interface* above; a file with a missing column, a
rate that is no rate, a series of ages with a gap; a contract past its end, `point_id 15:
duration_mth 672 is at or past the end of the contract, policy month 672`; a life the
mortality table does not reach, `point_id 1: entry_age 121 is not below omega_age, 121`; a
tariff no annuity can be struck on, `point_id 3: the loadings and the refund leave nothing
of the Einmalbeitrag on the tariff basis, so no annuity can be struck`; and a Reference that
is no number, or lies outside its domain, `mix_male must be a number from 0 to 1, not nan`.
An argument past a cache raises `IndexError` in the compiled model alone. An int Reference
given a fraction, `omega_age` 121.5, raises in modelx, and on the compiled model is cut to
121 as it is set, before any formula sees it.

### Speed

`python tools/bench_sec_cy.py delib/sofortrente` times one block run on three engines:
modelx, the export and the compiled model. Each runs the committed table repeated, in a
process of its own, projecting and releasing a point at a time as `run_sec.py --block` does.
`net_cf` is `net_cf(t)` summed over the frame, the projection alone, as
`basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is the report, which
builds a DataFrame for each point.

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 0.705 ms | 1.38 ms | 86 MB |
| export | 600 | 9.43 ms | 10 ms | 86 MB |
| modelx | 125 | 257 ms | 268 ms | 125 MB |

On `net_cf` the compiled model runs 13.4 times its export and 364 times modelx. Each time is
the fastest of three runs, on 4 vCPUs of an Intel Xeon at 2.10 GHz with Python 3.13 and gcc
13.3 at a load of 1.0 to 1.1, taken 2026-12-27; the engines agreed on the block's `net_cf`
to 1e-9.

## Tests

`tests/test_sofortrente_de_sec.py` holds what this page says, and
`tests/test_model_conventions_de.py` and `tests/test_compiled_conventions_de.py` hold the
model to what every `_DE_SEC` model must do.

- **The twin identity**: on the thirteen new-business twins every cell of `Sofort_DE_S`'s
  agrees at every argument its reports evaluate, so the worked example of
  [`technical-notes.md`](technical-notes.md) holds here with no number restated; and the
  tariff agrees to the last bit.
- **The splice**: S's points, and four variants of them that put an annual annuity in
  arrears behind an *Aufschubzeit*, quote an annuity, set a guarantee beside a survivor's
  annuity and insure a second life under the table's first age, are restated in force at
  fifty-one chosen months, *Rentenbeginn*, the end of the guarantee, the anniversaries and
  the last month among them, and continue the S projection in every cell, with expense
  inflation off, whose clocks part. And every eleventh month of every S point, or every
  month on the full grid, opens on S's.
- **Future new business**: concluded `k` months on, a point is the S projection `k` months
  on, behind exact zeros.
- **The count**: 2.5 times `policy_count` is 2.5 times every flow and moves nothing per
  contract. The checks close on no contract, and on a million whose premium is left blank;
  and each is False on a million for the fault it is there to find.
- **What a contract keeps**: today's tariff moves no annuity in force; a grant today's scale
  would not have given is paid to the anniversary, then steps by today's growth.
- **Its lives and its past**: a guarantee runs on with the annuitant dead, a survivor is
  paid from the valuation date, a group on two lives is a row for each state of them, an
  instalment due before the date is not paid again, and the refund is net of every one that
  was.
- **What is refused**, each by its whole message, in modelx and compiled; and what is not
  asked for, because no cash flow of the point reads it.
- **The compiled model** against modelx, bit for bit, as above; its stack, its caches and
  its runner.
- **The committed table** is what `Sofort_DE_S` generates, and every committed point
  computes what it computed when it was frozen.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #delib-std
<!-- END generated citation links -->
