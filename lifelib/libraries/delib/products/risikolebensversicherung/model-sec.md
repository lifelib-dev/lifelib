# In-Force Implementation Notes

**Status:** Draft, 2026-12-23. `RLV_DE_SEC` is [`RLV_DE_S`](model.md) taught to project from
a valuation date. Besides policies issued at that date, it takes policies already in force
there and policies to be written in the ten years after it, as lifelib's
`basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `RLV_DE_S` on another time axis, and it reads `RLV_DE_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, and every price,
> charge, margin and behavioural level is a **[std]** standardization, because no German
> insurer publishes them. Replace them with company data before drawing any conclusion from
> the numbers.

## Run it

```bash
python products/risikolebensversicherung/run_sec.py            # point 1, issued at t = 0
python products/risikolebensversicherung/run_sec.py 8          # point 8, in force
python products/risikolebensversicherung/run_sec.py --block    # every model point, summed
python products/risikolebensversicherung/run_sec.py 8 --cython # on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves is committed, and `.gitignore`
covers it.

Three lines to the same thing for point 8, from this directory:

```python
import modelx as mx
model = mx.read_model("RLV_DE_SEC")
model.Projection[7].result_cf()      # point 8, the table's eighth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does: `Projection[7]` is point 8, and its `point_id()` says so. `result_cf()` has
`RLV_DE_S`'s eleven columns with one row per month from the valuation date, `t = 0 …
proj_len() − 1`; `result_pols()` sets out the counts, rates and per-policy amounts behind
it, `RLV_DE_S`'s and `pols_new_biz`; `result_cf_annual()` sums `result_cf()` into policy
years.

## Two clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and `proj_len()` is the
  number of months from the valuation date to the end of the *Versicherungsdauer*.
- **`duration_mth(t)`, the policy clock**, counts policy months from issue:
  `duration_mth_init() + t`, with `duration_mth_init()` read from the model point, the
  policy months begun before the valuation date. It is `RLV_DE_S`'s `t`, and the contract
  runs on it, through `duration(t) = duration_mth(t) // 12`, `policy_year(t) = duration(t) +
  1` and `age(t) = issue_age() + duration(t)`.

Point 8 is 144 months in force: at `t = 0` it is in policy year 13, at attained age 42, and
its frame has 216 rows. `RLV_DE_S` runs the same policy from its month 144 to its month 359,
in rows labelled so. Point 22 is the anchor cell issued three months after the valuation
date: it is on the books from `t_entry() = 3`, rows 0 to 2 are zeros, and its frame has 303.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the *Versicherungssumme* schedule, the *Nachversicherungsgarantie* and every tranche's § 161 window, the *Beitragszahlungsdauer*, the lapse table and the zero of the final policy year, both mortality bases, the renewal commission, and the instalment cycle of the *Zahlweise*, which starts at issue | expense inflation, `inflation_factor(t) = 1.02 ^ (t // 12)` |

Expense inflation alone runs on `t`, so the administration charge is in valuation-date euros
for every point alike; `RLV_DE_S` inflates it from issue. Because row `t` is the same month
for every point, the frames of a block line up and sum row by row, which is what
`run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[i].result_cf()
          for i in range(len(model.Data.model_point_table()))]
block = pd.concat(frames).groupby(level="t").sum()
```

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `RLV_DE_S`'s columns but
three, and seven of its own. The first two are `basiclife/BasicTerm_SE`'s:

| Column | Measured at | Meaning |
|---|---|---|
| `policy_count` | the start of month 0 for a point in force, before any event of the month; the issue month for any other | the policies in force at the valuation date, or the policies issued; not necessarily whole |
| `duration_mth` | the valuation date | the policy months **begun before** it: positive in force, 0 for a policy issued on it, `−k` for one issued `k` months later, `k` at most `Data.future_horizon_mth`, 120 |

Month 0 is the policy's first month to begin on the valuation date or after it. A policy
whose tenth anniversary is the valuation date, or falls less than a month after it, is 120,
and pays its eleventh annual premium in month 0; one whose tenth anniversary was two weeks
before it is 121, and has paid it; one issued two weeks before it is 1, its first premium
and its acquisition cost behind it.

The other five are what a policy in force brings with it, per policy, and are 0 on any
other:

| Column | What it is | Why today's basis cannot give it |
|---|---|---|
| `prem_gross_level_pp_init` | the guaranteed level *Bruttobeitrag* a year, before the *Ratenzahlungszuschlag* | struck at issue on the tariff of that day, and guaranteed for the term (§ 163 VVG apart) |
| `prem_freq_load_init` | the *Ratenzahlungszuschlag* multiplier of its *Zahlweise*, 1.05 for 5 % | part of the guaranteed premium: a surcharge changed since is new business's |
| `risk_margin_rate_init` | the tariff's mortality margin as a share of that *Bruttobeitrag*, `(m/(1+m)) A / (G ä)` | fixed with the premium; the declaration returns a part of it |
| `prem_paid_pp_init` | the annual *Zahlbeitrag* of the policy year under way, surcharge included; where `duration_mth` is a multiple of 12, of the year month 0 has behind it | billed at the declaration that year opened on, which today's need not be |
| `lapse_cum_init` | the share of the issued cohort lapses have taken, deaths left out | the lapses of the years behind it |

The four premium columns are asked for while the paying term runs. Once it is over no cash
flow reads them, and they may be 0. So may the margin where no bill is left to be declared,
or none participates.

`RLV_DE_S`'s `pols_if_init` is `policy_count` here, its `duration_y`, in whole years, is
replaced by `duration_mth`, and `issue_date`, which its frame reported and no cash flow
read, is dropped. For a policy in force the columns carried over mean what they mean there:
`issue_age` is the age at **issue**, and `policy_term` and `prem_term` count from issue.

**A contract changed since its issue** is entered as it stands, in one row, because its
premium, its margin and its bill are its own columns. `sum_assured` is what the two sum
schedules are measured on, so where cover was changed it is the sum insured now, divided by
their factors for the policy year under way. An increase made outside *nvg_schedule.csv* has
no § 161 window of its own: in its first three years give it a row to itself, issued when it
was made. The first-order diagnostics below are those of a contract that had these terms
from issue, and enter no cash flow.

**The contracts it takes** are those of three References: `issue_age_min`, 18,
`policy_term_max`, 40 years, and `end_age_max`, 75. An older book may hold others. A lower
`issue_age_min` asks for the younger ages in *mort_table.csv*, which starts at 18, and
nothing else. A longer term or a later end asks for the rows of the tables it reaches, and,
for the compiled model, whose caches the two size, for new sizes in `spec_sec.py` and a new
build.

`Data.model_point_table()` checks the whole table as it is read, and names every point at
fault: a column missing, a number that is not one its column can hold, a paying term longer
than the cover, an opening state on a policy that is not in force, and one that contradicts
itself. A bill above the premium it is part of is a premium given per instalment, or a
surcharge given as 0.05; a bill below it needs a margin to come from, and a policy that
participates; a margin is a share, not a number of per cent, and `rating_factor` the whole
multiple, from 1 to 10: 1.5 for a *Risikozuschlag* of 50 %, for which neither 0.5 nor 150 is
taken. Amounts are compared to 1 %, so an extract may round them to the cent. A single
life's `issue_age2` and `smoker2` may hold anything, a blank included. An administration
extract needs none of the three columns the generator adds, `row_kind`, `source_policy_id`
and `source_mth`, which no formula reads.

## What a policy in force keeps, and what of today reaches it

The product sells two premiums, and running in force is where they part.

**The *Bruttobeitrag* is the policy's.** `prem_gross_level_pp()` and `prem_freq_load()`
return the columns on a policy in force; the first-order equivalence is struck on today's
References, and the surcharge read from *freq_loading_table.csv*, only where a policy is
issued at the valuation date or after it. So a new *Rechnungszins*, a new
*Sicherheitszuschlag* or a new *Ratenzahlungszuschlag* reprices new business and moves no
premium already guaranteed: had the model solved every premium anew, a change of tariff
would have rewritten the book.

**The *Zahlbeitrag* is today's, from the next anniversary.** What the policy is billed is
its own *Bruttobeitrag* less its own mortality margin times today's declaration,
`min(v_max, decl_scale × surplus_share × risk_margin_rate())`: § 153 VVG entitles a
policyholder to participate, not to a level. But a bill is a policy year's. In the year
under way at the valuation date, where `is_opening_year(t)` holds, it stays what that year
opened on, `prem_paid_pp_init`. The valuation date is point 8's twelfth anniversary, so half
the declaration raises its bill from 319.32 € to 434.62 € a year at once; point 18, 100
months in, pays its old instalment to month 7 and the new one, 426.55 € a year for 312.84 €,
from month 8. Their guarantees stay at 549.91 € and 540.25 €.

**And its holders remember the last bill.** With the shock lapse on, `shock_lapse_lambda`
above 0, `RLV_DE_S` compares each policy year's *Zahlbeitrag* with the year's before, and
raises the lapses of the whole year where it rose. On one level declaration it never does,
and there the module is inert. Here the first year to open at the valuation date or after it
is compared with `prem_paid_pp_init`, so a declaration cut since the last anniversary is met
by lapses for the twelve months of that year, and by none beyond them. The bill before the
one under way is no part of the opening state: the rest of the year under way lapses at the
table's rate. Selective lapsation, `sel_lapse_lambda`, goes on from `lapse_cum_init`.

The § 161 window needs no column: each *Nachversicherungsgarantie* tranche's runs three
years from the policy year that opened it, on the policy clock, so a policy bought in at
month 66 is still inside the window of an increment granted at month 60. Its length,
`suicide_years`, is the statute's, § 161 VVG's three years, and one Reference for every
policy.

Three quantities are **not** the policy's own and are said so: `prem_net_level_pp()`,
`res_pp_at` and `res_zill_pp_at` are struck on today's tariff References on every point,
though the Zillmer balance the last takes off is a share of the policy's own
*Bruttobeitrag*. They are the first-order diagnostics `RLV_DE_S` publishes beside the cash
flows, and enter none.

## The model points

`model_point_table_sec.csv` is generated by `tools/gen_sec_points.py` from `RLV_DE_S` and
its table, and the tests regenerate it and compare, so no row is typed by hand:

| Points | What they are |
|---|---|
| 1–14 | the twins of `RLV_DE_S`'s fourteen points: thirteen issued at the valuation date, and point 8, which `RLV_DE_S` already opened twelve years in force |
| 15, 16 | the anchor cell in force 12 and 126 months, the second mid-year |
| 17 | the female cell in its last month |
| 18 | the *linear fallend* cell, monthly mode, 100 months in |
| 19 | the abbreviated paying term, 135 months in, nine before it ends |
| 20 | the *Nachversicherungsgarantie* cell at month 66, inside its first increment's § 161 window |
| 21 | the two-life cell, 29 months in |
| 22, 23 | the anchor cell issued 3 months after the valuation date, and the *linear fallend* cell issued 7 months after it |

A restated point opens with what S carries into that month, its count among it, 0.682 of a
policy at month 126, and from there on its premiums, claims and commissions are S's. Its
expenses are not: they inflate from the valuation date, S's from issue.

## Counts and timings

| Instant | `pols_if_at(t, …)` | |
|---|---|---|
| the month opens | `BEF_NB` | what month `t − 1` carried in; at `t = 0`, `pols_if_init()` |
| new business joins | `BEF_DECR` | plus `pols_new_biz(t)`: this is `pols_if(t)`, which weights the row, its premium and its maintenance |
| deaths have left | `BEF_LAPSE` | what lapses are taken from |
| the month closes | `AFT_DECR` | after deaths, lapses and, in the last month, the expiry |

A point in force opens with its `policy_count` and has no new business. One issued at or
after the valuation date opens with none, and its `policy_count` arrives in its issue month
as `pols_new_biz(t)`, which alone bears the acquisition cost and the *Abschlussprovision*:
on a policy in force both are sunk. Before issue every count and every cash flow is an exact
zero.

## Departures from RLV_DE_S

On a point issued at `t = 0` for one policy the model computes what `RLV_DE_S` computes, in
every cell the two share, in every month of the frame and every policy year of the cover.
Past the frame S's rates and sums go on as though the cover did, and here they are 0. What
differs besides, and where:

| Cell | Here | Why |
|---|---|---|
| `proj_len()` | months from the valuation date; refuses a point past its cover, one the contract does not issue, and a Reference that is no number | S counted from issue, and projected whatever it was given |
| `pols_if_init()` | the count in force at the valuation date, 0 for new business | `BasicTerm_SE`'s meaning |
| `prem_gross_level_pp()`, `prem_freq_load()`, `risk_margin_rate()` | read from the point in force | above |
| `prem_rebate_pp(t)` | in the policy year under way, what leaves that year's bill | above |
| `shock_lapse_factor(t)`, `lapse_cum(t)` | open on the bill and the lapses before the valuation date | above |
| `inflation_factor(t)` | on `t` | the valuation clock |
| `expenses(t)`, `commissions(t)` | acquisition on `pols_new_biz(t)` | S charged it at `t = 0` |
| `mort_rate(t)`, `lapse_rate(t)` | capped at 1 | past 1 the monthly rate has no real value; no shipped point comes near |
| `prem_gross_level_pp()` | refuses a tariff whose loadings exceed the annuity, naming the point, one that comes to no premium, and a first-order rate that reaches 1 | S raised without a name, or divided by zero |
| `claims(t, ALL)` | S's `claims(t)`, the three kinds together | a compiled cell takes no default of `None` |
| `benefit_factor_y`, `benefit_pp_y`, `benefit_paid_pp_y`, `mort_rate_blend_y`, `mort_rate_tar_y` | the cell of a policy year behind S's cell of a month | S passed the policy month `12 y` to a monthly cell, which on this clock is another month |
| `lapse_surv(t)` | the running product behind `lapse_cum(t)` | S formed it anew in every month |

S's `duration_y()`, `issue_date()`, `proj_start()` and `proj_len_y()` have no counterpart:
the first two are columns this table does not carry, and the frame always starts at 0.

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
python build_sec_cy.py risikolebensversicherung                  # in place
python build_sec_cy.py risikolebensversicherung --out /tmp/rlv   # elsewhere, with the CSVs
```

It exports the model to `RLV_DE_SEC_nomx/`, which runs without modelx, then compiles that
into `RLV_DE_SEC_nomx_cy/`, whose spaces are C extension types. It needs
`pip install modelx-cython` and a C compiler, and takes about a minute. The result imports
as a package from the directory that holds it, and reads the CSVs beside it:

```
>>> from RLV_DE_SEC_nomx_cy import mx_model as model
>>> model.Projection[7].result_cf()               # point 8, compiled
```

**Compiled, no cache is ever cleared.** An ItemSpace takes the References when it is made
and keeps what it computes until it is deleted, so set every Reference on a model just
imported, before anything is computed, where modelx would recompute.

### What compiling changed, and why

- **Inputs are vectors.** No projection cell reads a DataFrame. `Data` hands each point's
  attributes over as int64 or float64 vectors read at `idx`, and each table as an array
  indexed by the integers that key it, padded from 0 so that the index is the attained age
  or the contractual policy year. One cell reads each table, and refuses an age or a year
  outside it.
- **Text is decoded in `Data`.** Sex, smoker status, *Zahlweise*, premium form, surplus form
  and the schedule ids become the numbers they select, and a text that selects nothing is
  refused there, naming every point that carries it.
- **Timings and kinds are int References** named as the strings they replace:
  `claims(t, DEATH)`, `pols_if_at(t, BEF_DECR)`.
- **Sums are loops** and every branch of a cell returns one type, so every cell a projection
  runs, and every check, is a C `double`, `long long` or `bint`. The reports,
  `model_point()` and the ten label accessors stay Python: only a reader calls them.

### The sample and the spec

`sample_sec.py` is the run mx2cy types each cell from. It calls every cell on every
committed point, and the labels once more on a copy whose labels are blank, so that they
compile to Python objects and return a blank as modelx does.

`spec_sec.py` sizes each cell's C-array cache from the contract the model's own References
state, `policy_term_max` 40, `end_age_max` 75 and `Data.future_horizon_mth` 120:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 602 | the month after the longest frame: forty years of cover issued 120 months on |
| `t`, `timing` and `t`, `kind` | 602 by 4 | the four codes of each |
| `y` | 42 | policy year 40's end |
| `y`, `timing` | 42 by 2 | the reserve's two instants |
| `sex_code`, `smoker_code`, `x` | 2 by 2 by 76 | attained age 74 |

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
rate, a schedule with a gap; an age or a policy year a table does not give, `point_id 5:
mort_table.csv has no rate at age 61`; a point past its cover, `point_id 8: duration_mth 360
is at or past the end of cover, policy month 360`; one the contract does not issue,
`point_id 14: policy_term 41 is above policy_term_max, 40`; a tariff no premium can be
struck on; and a Reference that is no number, or lies outside its domain, `rechnungszins
must be a number from 0 to 0.1, not nan`. An argument past a cache raises `IndexError` in
the compiled model alone. An int Reference given a fraction is cut to a whole number on the
compiled model as it is set, before any formula sees it: `Data.future_horizon_mth` 2.5,
which modelx refuses, is 2 there.

### Speed

`python tools/bench_sec_cy.py delib/risikolebensversicherung` times one block run on three
engines: modelx, the export and the compiled model. Each runs the committed table repeated,
in a process of its own, projecting and releasing a point at a time as `run_sec.py --block`
does. `net_cf` is `net_cf(t)` summed over the frame, the projection alone, as
`basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is the report, which
builds a DataFrame for each point.

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,003 | 0.261 ms | 0.765 ms | 86 MB |
| export | 621 | 2.52 ms | 3.25 ms | 86 MB |
| modelx | 138 | 73.7 ms | 82.2 ms | 109 MB |

On `net_cf` the compiled model runs 9.6 times its export and 282 times modelx. Each time is
the fastest of three runs, on 4 vCPUs of an Intel Xeon at 2.10 GHz with Python 3.13 and gcc
13.3 at a load of 0.9 to 1.2, taken 2026-12-27; the engines agreed on the block's `net_cf`
to 1e-9.

## Tests

`tests/test_risikolebensversicherung_de_sec.py` holds what this page says, and
`tests/test_model_conventions_de.py` and `tests/test_compiled_conventions_de.py` hold the
model to what every `_DE_SEC` model must do.

- **The twin identity**: on the thirteen new-business twins every cell of `RLV_DE_S`'s
  agrees at every argument its reports evaluate, so the worked example of
  [`technical-notes.md`](technical-notes.md) holds here with no number restated.
- **The splice**: S's points, and three variants of them that put a smoker on the second
  life, an increment on a falling sum and a paying term inside a rated cover, are restated
  in force at thirty-seven chosen months, first and last months and the ends of the paying
  terms and of the § 161 windows among them, and continue the S projection in every cell;
  with both behavioural loadings on, and expense inflation off, whose clocks part. And every
  eleventh month of every S point, or every month on the full grid, opens on S's.
- **Future new business**: issued `k` months on, a point is the S projection `k` months on,
  behind exact zeros.
- **The count**: 2.5 times `policy_count` is 2.5 times every flow and moves nothing per
  policy; the checks close on no policy and on a million.
- **What a policy keeps**: today's tariff, its surcharge table among it, moves no premium in
  force; today's declaration moves every bill at its next anniversary; and a cut one shocks
  the lapses of the policy year it raises.
- **What is refused**, each by its whole message, in modelx and compiled; and what is not
  asked for, because no cash flow of the point reads it.
- **The compiled model** against modelx, bit for bit, as above; its stack, its caches and
  its runner.
- **The committed table** is what `RLV_DE_S` generates, and every committed point computes
  what it computed when it was frozen.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #delib-std
<!-- END generated citation links -->
