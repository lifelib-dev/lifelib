# In-Force Implementation Notes

**Status:** Draft, 2026-12-23. `BU_DE_SEC` is [`BU_DE_S`](model.md) taught to project a
group of policies from a valuation date. Besides policies issued at that date, it takes
policies already in force there, in every state the contract has, and policies to be written
in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what running
in force changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E`
for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `BU_DE_S` opened on a group of policies, and it reads `BU_DE_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are sourced, and every level
> is a **[std]** standardization, because the DAV tables may not be redistributed and no
> German insurer publishes a BU charge structure, lapse rate or rate card. Replace them with
> company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/berufsunfaehigkeit/run_sec.py            # point 1, issued at t = 0
python products/berufsunfaehigkeit/run_sec.py 7          # point 7, in claim at t = 0
python products/berufsunfaehigkeit/run_sec.py --block    # every model point, summed
python products/berufsunfaehigkeit/run_sec.py 7 --cython # on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves is committed, and `.gitignore`
covers it.

Three lines to the same thing for point 7, from this directory:

```python
import modelx as mx
model = mx.read_model("BU_DE_SEC")
model.Projection[6].result_cf()      # point 7, the table's seventh row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does: `Projection[6]` is point 7, and its `point_id()` says so. `result_cf()` has
`BU_DE_S`'s fourteen columns with one row per month from the valuation date, `t = 0 …
proj_len() − 1`, and `result_states()` its transitions, rates and per-policy amounts.

## Two clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and `proj_len()` is the
  number of months from the valuation date to the end of the *Versicherungsdauer*.
- **`duration_mth(t)`, the policy clock**, counts policy months from issue:
  `duration_mth_init() + t`, with `duration_mth_init()` read from the model point, the
  policy months begun before the valuation date.

`BU_DE_S`'s frame opens at the valuation date already: its `duration_init_months` is
`duration_mth` here, and its `t` is this `t`. What is new is a policy issued after that
date, and what a policy in force may open as.

Everything contractual runs on the policy clock, through
`policy_year(t) = duration_mth(t) // 12 + 1` and
`age(t) = entry_age() + duration_mth(t) // 12`: the insured *BU-Rente* and the premium of
the *Beitragsdynamik*, every decrement, the *Leistungsendalter* and the end of cover; and so
does the instalment cycle of the payment frequency, which starts at issue. A claim has a
clock of its own, the months since its onset, on which the reactivation rate, the
disabled-lives mortality, the *Karenzzeit* and the *Leistungsdynamik* run. Nothing in this
product inflates or follows a calendar, so nothing reads `t` itself.

Point 14 is 126 months in force: at `t = 0` it is in policy year 11, at attained age 35,
halfway between two annual bills, and its frame has 378 rows. Point 23 is the anchor cell
issued three months after the valuation date: it is on the books from `t_entry() = 3`, rows
0 to 2 are zeros, and its frame has 447.

Row `t` is the same month for every point, so the frames of a block line up and sum row by
row, which is what `run_sec.py --block` prints for the whole table. In modelx a point of it
holds up to 250 MB until it is released, so release each as you go:

```python
import pandas as pd
frames = []
for i in (6, 13):                    # points 7 and 14
    frames.append(model.Projection[i].result_cf())
    del model.Projection[i]
block = pd.concat(frames).groupby(level="t").sum()
```

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `BU_DE_S`'s columns but
four, and five of its own. The first two are `basiclife/BasicTerm_SE`'s:

| Column | Measured at | Meaning |
|---|---|---|
| `policy_count` | the start of month 0 for a point in force, before any event of the month; the issue month for any other | the policies still in force at the valuation date, not those once concluded, or the policies issued; not necessarily whole |
| `duration_mth` | the valuation date | the policy months **begun before** it: positive in force, 0 for a policy issued on it, `−k` for one issued `k` months later, `k` at most `Data.future_horizon_mth`, 120 |

Month 0 is the policy's first month to begin on the valuation date or after it. A policy
whose tenth anniversary is the valuation date is 120, and pays its eleventh annual premium
in month 0; one whose tenth anniversary was two weeks before it is 121, and has paid it; one
issued two weeks before it is 1, its first premium and its acquisition cost behind it. One
whose tenth anniversary is two weeks ahead is 120 too: month 0 is that anniversary's month,
and what the table and its companions hold is what the policy has then, the increases of
that day included.

Four columns hold what a policy in force brings with it. The first is one `BU_DE_S` has
already, put to a second use:

| Column | What it is | Why today's basis cannot give it |
|---|---|---|
| `gross_prem_ann` | the guaranteed annual *Bruttobeitrag* as struck at issue, before the *Risikozuschlag*, the *Ratenzahlungszuschlag* and the increases of the *Beitragsdynamik*; on a policy not in force `BU_DE_S`'s column, 0 or a premium that overrides the tariff's | struck on the first-order basis of that day, and guaranteed for the term |
| `freq_load_init` | the *Ratenzahlungszuschlag* multiplier of its payment frequency, 1.05 for 5 %; 0 on any other | part of the guaranteed premium: a surcharge changed since is new business's |
| `beitragsverrechnung_init` | the ratio of *Zahlbeitrag* to *Bruttobeitrag* the policy year under way is billed at; 0 on any other | declared when that year opened, and held to its end: today's, `beitragsverrechnung`, bills the years after it |
| `pols_actv_init` | the share of the point's policies in force that is *aktiv*; 0 on any other | what the claims of the years behind it have left |

The rest of the policies in force are in claim, or in the three months a claim is still paid
after it has ended (§ 174 VVG). Two companion files hold them, a row for each month of
either state in which the point holds any:

| File | Key, beside `point_id` | Share | Amount |
|---|---|---|---|
| `inforce_claims_sec.csv` | `z`, the policy months since the onset: 1 for a claim that began in the last one before month 0 | `pols_dis_init` | `rente_pay_pp_init` |
| `inforce_runoff_sec.csv` | `k`, the policy months since the claim ended: 1 for one that ended in the last one before month 0 | `pols_runoff_init` | `rente_pay_pp_init` |

`rente_pay_pp_init` is the monthly *BU-Rente* each is on in month 0, whether it is paid yet
or not. An anniversary of the onset raises it: one that falls on month 0 has done so
already, and one still ahead will, inside the *Karenzzeit* as after it. So a claim in its
ninth month, on 1,800 € a month under a *Karenzzeit* of twelve and a *Leistungsdynamik* of
2 %, is entered at 1,800 €, and its first payment, in month 4, is 1,836 €.

The shares of a point are of one count, its policies in force, so with `pols_actv_init` they
sum to 1, and `policy_count` alone scales them. A single policy whose state is known is a
share of 1: point 7 has an active share of 0 and one claim, in its ninth month, on 1,800 € a
month.

They replace `BU_DE_S`'s `status` and `claim_duration_init`, which put the whole of a point
in one state; `z` is `claim_duration_init` + 1. Its `pols_if_init` is `policy_count` here,
and its `duration_init_months` `duration_mth`. For a policy in force the columns carried
over mean what they mean there: `entry_age` is the age at **issue**, and `bu_rente_mth` the
*BU-Rente* agreed at issue, which `dyn_factor(t)` raises, with the premium, to the policy
year of a `dynamik` point.

**The opening claims are those in payment, or to be paid once a *Karenzzeit* is over.** The
projection pays what falls due from month 0 on, and nothing of the time before it. A claim
reported and not yet decided is owed that too once it is accepted: the *BU-Rente* since its
onset, and a refund of the premiums paid since. On point 7's claim these would be 14,400 €
and 1,318.56 €. They belong to the reserve for such claims, beside the projection. Enter the
claim itself by the share of it expected to be accepted, and leave the rest active. A claim
that has begun and is not yet reported is still *aktiv* in an extract: move the share
expected of those from `pols_actv_init` to `inforce_claims_sec.csv`. And a benefit in
payment under the *AU-Klausel* is no claim of this kind: it is paid for 24 to 36 months of a
contract's term at most, and the model has no state for it.

**A contract that has changed since issue** is given by what it is in month 0. By then
`dyn_factor` has raised `bu_rente_mth` and `gross_prem_ann` by
`(1 + beitragsdyn_rate) ^ (duration_mth // 12)`, one increase for each policy anniversary,
the one that opens month 0 among them. Where some were declined or came at another rate, or
cover or premium was changed since, divide the insured *BU-Rente* and the annual
*Bruttobeitrag* of month 0 by that factor. It is 1 on a `level` point, and on a `dynamik`
one whose right to further increases is over, given a `beitragsdyn_rate` of 0. The
*Risikozuschlag*, the payment frequency with its surcharge, the two end ages and the
*Karenzzeit* are those the contract has now. A contract made *beitragsfrei* is one neither
model projects: a premium of 0 is refused while an instalment is to come.

**A contract concluded before 2008** differs in two rules besides, for Art. 4 Abs. 3 EGVVG
keeps §§ 174 and 176 VVG from it `[unverified]`. Its claims run off as its own conditions
say, and not over § 174's three months; and as some later conditions give longer than the
law, the same holds for them. `runoff_months` is one Reference for the whole table, so run
such contracts in a table of their own, with `runoff_months` set to theirs, 1 to 11. And it
participates in the surplus as its conditions say, not by § 153, which reaches this product
through § 176: the two columns of the *Beitragsverrechnung* take its ratios as they take any
other. What the law of its day gave a contract's tariff, the *Rechnungszins*, the charge for
acquisition and, before 21 December 2012, a price by sex, is in its `gross_prem_ann`.

**Cover that ends before the benefits do** is something neither model has, though contracts
that insure to 60 and pay to 67 are common `[unverified]`. A `benefit_end_age` above
`cover_end_age` is refused; `BU_DE_S` takes it, and ends the benefits with the cover without
a word. The nearest entry is a row of the claims in payment alone, `pols_actv_init` 0, with
`cover_end_age` at the *Leistungsendalter*. It pays them as the contract does, and is wrong
about a life that recovers, which it covers and bills again to that age. The lives still
active have no such entry. With both ages at the end of cover their claims stop there, and
with both at the *Leistungsendalter* they are covered and billed until then.

`Data` checks each file as it is read, over the whole of it at once, and names every point,
or every line, at fault: a column missing, a number that is not one its column can hold, a
key given twice, an opening state on a policy that is not in force, and one that contradicts
itself. The shares of a policy in force must sum to 1, within 1e-10, and no claim is older
than its policy. `risk_factor` and `au_uplift` are multiples from 1 to 10, so that neither a
surcharge of 25 % given as 0.25 nor one given as 125 passes, and the ratios of the
*Beitragsverrechnung* are above 0 and at most 1. A monthly premium given as `gross_prem_ann`
passes: no bound can tell it from the annual one of a smaller cover.

What a claim is on is held to what its row's own terms give it: the *BU-Rente* insured when
it began, raised at each anniversary of its onset. From a sixth of that to six times it
passes, so an amount given per year against a `bu_rente_mth` per month is refused, and the
reverse. In between it is taken as given, for a true one need not be the row's own. A row
may stand for contracts of several sizes; a contract may count the anniversaries of its
*Leistungsdynamik* from the first payment, and not from the onset; and surplus may have
raised a claim besides, as a *Bonusrente* does. From the valuation date on it rises by the
*Leistungsdynamik* alone, on the anniversaries of its onset, for the product's surplus goes
into the premium. The row of a run-off does not say when its claim began. So its amount is
held to what the terms give one that began at issue and one that began just before it ended:
from a sixth of the smaller to six times the larger.

Some columns are not asked of a point none of whose cash flows reads them, and may be blank
on it: `gross_prem_ann`, `freq_load_init` and `risk_factor` once the last instalment is
behind the policy; `beitragsverrechnung_init` where none falls due before the next
anniversary, as on an anniversary itself or on an annual premium; `beitragsverrechnung` once
the last policy year is under way; `rente_pay_pp_init` past the *Leistungsendalter* on a
contract without a *Wiedereingliederungshilfe*; `beitragsdyn_rate` on a `level` premium; and
`au_uplift` without the *AU-Klausel*. An administration extract needs none of the three
columns the generator adds, `row_kind`, `source_policy_id` and `source_mth`, which no
formula reads.

## What a policy in force keeps, and what of today reaches it

**The *Bruttobeitrag* is the policy's.** `prem_gross_level_pp()` is `risk_factor()` times
`gross_prem_ann` on a policy in force, and `freq_load()` its `freq_load_init`. The
first-order run is struck on today's References, and the surcharge read from
*freq_loading_table.csv*, only where a policy is issued at the valuation date or after it;
no report and no check of a policy in force evaluates a cell of that run. So a new
*Rechnungszins*, a new first-order load or a new *Ratenzahlungszuschlag* reprices new
business and moves no premium already guaranteed.

**The *Zahlbeitrag* is today's, from the next anniversary.** What is billed is a share of
the *Bruttobeitrag*, `prem_zahl_ratio(t)`. § 153 VVG, through § 176, entitles a policyholder
to participate, not to a level, and the insurer may reduce the credit as far as the
*Bruttobeitrag* and no further. It declares the share for a policy year. So in the year
under way at the valuation date, where `is_opening_year(t)` holds, the share stays what that
year opened on, `beitragsverrechnung_init`; from the next anniversary it is today's,
`beitragsverrechnung`, for the rest of the projection. Take point 20's contract eighteen
months in, its second year opened at 0.70, and 0.60 declared since: it is billed 144.97 € a
month to month 5, and 124.26 € from month 6.

**A claim keeps the *BU-Rente* it is paid.** It came into payment on the amount insured when
it began, and rises by the *Leistungsdynamik* on each anniversary of its onset, so a group's
claims are on as many amounts as they have onsets. Point 14's 126 run from 1,434.11 € to
1,612.70 € a month. A claim that has ended is paid, for its three months, what it was on
then.

**Today's assumptions project everyone.** The rates and the costs are best estimates of what
is to come, on a policy in force as on a new one. Many do two jobs on new business: they
load the tariff, and are what is projected. In force only the second is left: a new
`admin_prem_rate` moves what a policy costs the insurer and not its premium, which holds the
charge its own tariff made. File by file and Reference by Reference:

| Of today's basis | In force it moves | On new business it moves |
|---|---|---|
| *inception_table.csv*, *claim_duration_table.csv*, *mortality_table.csv*, *occupation_table.csv*, `accept_factor`, `runoff_months` | what is projected | that, and the premium |
| *lapse_table.csv* | what is projected | that: the tariff takes no lapse |
| `admin_prem_rate`, `admin_flat_ann`, `claim_assess_cost`, `claim_maint_cost_mth` | the expenses | those, and the premium |
| *freq_loading_table.csv* | the months between two instalments | those, and the *Ratenzahlungszuschlag* |
| `rechnungszins`, `inc_load_first`, `recov_load_first`, `mort_dis_load_first`, `mort_actv_load_first` | nothing | the premium |
| `acq_rate` | nothing | the premium, and the acquisition charge |
| `beitragsverrechnung`, a point's own column | the *Zahlbeitrag*, from the next anniversary | the *Zahlbeitrag* |

`roll_fwd_tol`, `entry_age_min`, `cover_end_age_max` and `Data.future_horizon_mth` move no
number: they are the checks' tolerance and what the model takes.

## The claims, by onset and claim year

`BU_DE_S` lists a month's claims by claim duration and shifts the list each month. C has no
such lists, and a cache by month and claim duration would take 3.7 MB a point for the lives
alone. Here a group of claims is found by two numbers that do not change from month to
month: its `onset`, the policy month at whose end it began, and its claim year `cy`.

- `pols_dis_coh(onset, cy)` is its count as it enters the claim year: the month's inceptions
  in claim year 1, and in a later one the survivors of the year before. `dis_val_coh` is
  that count times the *BU-Rente* its claims are on, raised as it enters.
- `pols_dis_year(t, cy, part)` is a month's claims in one claim year, twelve onsets, each
  its count on entry times its survival since; `dis_val_year` the same times the *BU-Rente*.
  In any month the twelve face one reactivation rate and one mortality, so one running
  product serves them all.
- `part` is the *Karenzzeit*: `UNPAID` is the claims inside it, `PAID` those past it, `ALL`
  both.

The rates are select on the claim year, and the table's eleventh row is the ultimate. So
past the tenth claim year only the anniversary still tells two claims apart, and the claims
that enter their twelfth year, or a later one, are counted with those that enter their
eleventh in the same month. From there on both meet the same rates and the same increases:
the sum is exact, and `check_dis_roll_fwd()` and the comparison with `BU_DE_S`'s lists hold
it. It is why `claim_duration_table.csv` must have the claim years 1 to 11, and why a
*Karenzzeit* may not run past the tenth, 120 months.

## The model points

`model_point_table_sec.csv` and its two companions are generated by
`tools/gen_sec_points.py` from `BU_DE_S` and its table, and the tests regenerate them and
compare, so no row is typed by hand:

| Points | What they are |
|---|---|
| 1–13 | the twins of `BU_DE_S`'s thirteen points: eleven issued at the valuation date, point 6 active and fifteen years in force, and point 7 in claim |
| 14 | the *Beitragsdynamik* cell 126 months in, midway between two annual bills, in all three states |
| 15 | the *Karenzzeit* cell, six months, 100 months in, its claims on both sides of it |
| 16 | point 7's policy forty months on, its old claim beside new ones |
| 17 | the heavy-occupation cell in its last month |
| 18 | the cell whose *Leistungsdauer* ends before its cover, on reaching its *Leistungsendalter*: its claims are held and no longer paid |
| 19, 20 | the *AU-Klausel* cell one month in, and the *Risikozuschlag* cell at its first anniversary |
| 21 | the cell without *Leistungsdynamik* and *Wiedereingliederungshilfe*, 150 months in, with claims past their tenth year |
| 22 | the *Karenzzeit* cell of twelve months at month 13, its first claims just past it |
| 23, 24 | the anchor cell issued 3 months after the valuation date, and the *Karenzzeit* cell of six issued 7 months after it |

A restated point opens with what S carries into that month, its count among it, 0.751 of a
policy at month 126 of point 14, and from there on every cash flow is S's.

## Counts and timings

| Instant | `pols_if_at(t, …)` | |
|---|---|---|
| the month opens | `BEF_NB` | what month `t − 1` carried in; at `t = 0`, `pols_if_init()` |
| new business joins | `BEF_DECR` | plus `pols_new_biz(t)`: this is `pols_if(t)`, which weights the row, and `BU_DE_S`'s `BEG` |
| the month closes | `AFT_DECR` | after deaths, lapses and, in the last month, the expiry; `BU_DE_S`'s `END` in every other |

The count is built from its exits, death and lapse, and three ledgers say where the policies
are: `pols_actv(t)`, `pols_dis(t)` and `pols_runoff(t)`. `check_states()` holds the one to
the sum of the others in every month. In the first month on the books of a point in force
the ledgers are its shares of `policy_count`; new business is active, all of it. Premium,
surplus credit, *BU-Rente* and the administration charge fall at the start of a month, and
every transition at its end: a claim that begins in month `t` is paid from month `t + 1`,
where there is no *Karenzzeit*.

A point in force opens with its `policy_count` and has no new business. One issued at or
after the valuation date opens with none, and its `policy_count` arrives in its issue month
as `pols_new_biz(t)`, which alone bears the acquisition cost: on a policy in force it is
sunk. Before issue every count and every cash flow is an exact zero. The survivors of the
last covered month leave each ledger, by `pols_maturity_actv(t)`, `pols_maturity_dis(t)` and
`pols_maturity_runoff(t)`, and are paid nothing: a claim still open at the end of cover
simply stops.

## Departures from BU_DE_S

On a point issued at `t = 0` for one policy the model computes what `BU_DE_S` computes, in
every cell the two share, in every month of the frame and of the pricing run, and so it does
on points 6 and 7, whose first-order run it leaves out. In the month after the frame S's
ledgers still hold the survivors, and here they are 0. What differs besides, and where:

| Cell | Here | Why |
|---|---|---|
| `proj_len()` | refuses a point past its cover, one the contract does not issue, a run-off longer than `runoff_months`, and a Reference that is no number | S projected whatever it was given |
| `end_mth()` | S's `first_len()` | the policy month cover ends at, read by both runs |
| `pols_if_init()` | the count in force at the valuation date, 0 for new business | `BasicTerm_SE`'s meaning |
| `pols_actv(t)`, `pols_runoff_slot(t, k)`, `runoff_val(t, k)` | open on the shares of the policies in force | S opened a point all active, or all in one claim |
| `prem_gross_level_pp()`, `freq_load()` | the policy's own in force | above |
| `prem_zahl_pp(t)`, `surplus_credit_pp(t)` | at `prem_zahl_ratio(t)`: in the policy year under way what it opened on, then today's ratio | S has one ratio for every year |
| `prem_gross_level_pp()` | refuses a tariff whose loadings take the whole premium, naming the point | S struck a premium below 0, or divided by zero |
| `expenses(t)` | acquisition on `pols_new_biz(t)` | S charged it at `t = 0` of a point of duration 0 |
| `inc_rate(t)`, `mort_rate_dis_mth_year` and the first-order rates | capped at 1 | past 1 the monthly rate has no real value; no shipped point comes near |
| `mort_rate_dis_mth_year(x, cy)`, `mort_rate_dis_first_mth_year(x, cy)`, `recov_rate_mth_year(cy)`, `recov_rate_first_mth_year(cy)` | one rate, by attained age and claim year | S returned a month's eleven as a tuple |
| `claims(t, ALL)` | S's `claims(t)`, the three kinds together | a compiled cell takes no default of `None` |
| `check_states()`, `check_pols_roll_fwd()` | hold the month after the frame, and the exits of the whole frame to `policy_count` | the survivors leave as `pols_maturity(t)` |

S's lists have no counterpart, each being cells of one number here:

| S's cells | Here |
|---|---|
| `dis_cohorts`, `dis_cohorts_first` | `pols_dis_coh`, `dis_val_coh`, `pols_dis_year`, `dis_val_year` and the four with `_first` |
| `dis_exits`, `dis_exits_first` | `pols_death_dis`, `pols_recovery`, `runoff_value_in`; `pols_recovery_first`, `runoff_value_in_first` |
| `runoff_cohorts`, `runoff_cohorts_first` | `pols_runoff_slot`, `runoff_val`; `pols_runoff_slot_first`, `runoff_val_first` |
| `recov_rates`, `mort_dis_sel_factors` | `Data.recov_rate_array`, `Data.mort_dis_sel_array` |
| `max_claim_dur`, `cohort_len`, `cohort_len_first`, `seed_claim_dur` | none: they are the lists' lengths |

Nor have the views S gives of them by claim duration, which none of its cash flows reads:
`pols_dis_dur`, `pols_dis_dur_first`, `rente_pay_pp`, `leistungsdyn_factor`,
`mort_dis_sel_factor`, `mort_rate_dis`, `mort_rate_dis_mth`, `mort_rate_dis_first_mth`,
`recov_rate_mth`, `recov_rate_first` and `recov_rate_first_mth`. `recov_rate(z)` stays, for
`result_states()` publishes it. `status`, `claim_duration_init` and `duration_init_months`
are columns this table does not carry.

**Two of `BU_DE_S`'s conventions on the *Karenzzeit* are kept, though the conditions its
notes cite say otherwise.** A claim that ends inside it was never paid, and nothing falls
due on it; here it still brings the three months of the run-off and the
*Wiedereingliederungshilfe*. And a claim inside it is billed its premium, where the
*Beitragsbefreiung* starts in the month after the onset. Over the whole frame, undiscounted,
that comes to:

| | Point 5, *Karenzzeit* of 6 months | Point 13, of 12 months |
|---|---|---|
| *BU-Rente* paid in the run-off of claims never in payment | 195.92 € of 29,669.56 € | 236.99 € of 12,959.18 € |
| *Wiedereingliederungshilfe* paid to them | 388.65 € of 1,192.43 € | 469.14 € of 765.16 € |
| *Zahlbeitrag* billed inside the *Karenzzeit* | 247.08 € of 38,164.59 € | 157.96 € of 17,651.42 € |

The shipped numbers agree to about 1e-13 rather than to the last bit, because the claims are
summed in another order here, in plain loops, and `sum()` in S has been a compensated sum
since Python 3.12.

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
python build_sec_cy.py berufsunfaehigkeit                 # in place
python build_sec_cy.py berufsunfaehigkeit --out /tmp/bu   # elsewhere, with the CSVs
```

It exports the model to `BU_DE_SEC_nomx/`, which runs without modelx, then compiles that
into `BU_DE_SEC_nomx_cy/`, whose spaces are C extension types. It needs
`pip install modelx-cython` and a C compiler, and takes about a minute. The result imports
as a package from the directory that holds it, and reads the CSVs beside it:

```
>>> from BU_DE_SEC_nomx_cy import mx_model as model
>>> model.Projection[6].result_cf()               # point 7, compiled
```

**Compiled, no cache is ever cleared.** An ItemSpace takes the References when it is made
and keeps what it computes until it is deleted, so set every Reference on a model just
imported, before anything is computed, where modelx would recompute.

### What compiling changed, and why

- **Lists are cells.** The claims are held by onset and claim year, as above, and the
  run-off by its month.
- **Inputs are vectors.** No projection cell reads a DataFrame. `Data` hands each point's
  attributes over as int64 or float64 vectors read at `idx`, the opening state as one row a
  point by `z` or `k`, and each table as an array indexed by the integers that key it,
  padded from 0 so that the index is the attained age, the claim year or the policy year.
- **Text is decoded in `Data`.** The *Berufsgruppe*, the payment frequency and the premium
  form become the numbers they select, and a text that selects nothing is refused there,
  naming every point that carries it.
- **Timings, kinds and parts are int References** named as the strings they replace:
  `claims(t, BU_RENTE)`, `pols_if_at(t, BEF_DECR)`.
- **Sums are loops** and every branch of a cell returns one type, so every cell a projection
  runs is a C `double`, `long long` or `bint`. The two reports, `model_point()` and the four
  label accessors stay Python: only a reader calls them.

### The sample and the spec

`sample_sec.py` is the run mx2cy types each cell from. It calls every cell on four of the
committed points, short ones that between them meet every cell, because each call is traced
and the anchor point alone makes six hundred thousand. The labels are called once more on a
copy whose labels are blank, so that they compile to Python objects and return a blank as
modelx does.

`spec_sec.py` sizes each cell's C-array cache from the contract the model's own References
state, `entry_age_min` 15, `cover_end_age_max` 67 and `Data.future_horizon_mth` 120:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 746 | the month after the longest frame: 52 years of cover issued 120 months on |
| `t` with `timing`, `kind` or `k` | 746 by 12 | the codes of each, and the eleven months a run-off may last |
| `t`, `cy`, `part` | 746 by 12 by 4 | claim year 11, and the code of `ALL` |
| `s` | 626 | the month after the longest pricing run |
| `s` with `k`, or `onset` with `cy` | 626 by 12 | the last month a claim can begin in |
| `s`, `cy`, `part` | 626 by 12 by 4 | as beside `t` |
| `z` | 746 | the claim duration `recov_rate` is laid out to in the longest frame |
| `x`, and `x` with `cy` | 68, and 68 by 12 | attained age 66 |

`proj_len()` refuses a point outside those bounds in modelx as compiled, so no report runs
past a cache. The two ages are those of new business, and an older book may pass them. To
widen one, set the Reference, derive the sizes again and rebuild the model; and give the
tables the ages it adds, for an age below a table's first row, 18, or past its last, 66 in
*inception_table.csv* and 70 in *mortality_table.csv*, is read at that row.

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
by its label: every rule of the three files above; an assumption file with a missing column,
a rate that is no rate, an age or a claim year missing; a point past its cover,
`point_id 7: duration_mth 384 is at or past the end of cover, policy month 384`; one the
contract does not issue, `point_id 4: entry_age 14 is below entry_age_min, 15`; one with
policies in a month past `runoff_months`; a tariff no premium can be struck on, naming the
two loadings that take all of it; and a Reference that is no number, or lies outside its
domain, as a rate given in per cent does, `rechnungszins must be a number from 0 to 0.2, not
1.0`. An argument past a cache raises `IndexError` in the compiled model alone. An int
Reference given a fraction, `runoff_months` 2.5, is refused in modelx, and on the compiled
model is cut to 2 as it is set, before any formula sees it, and `Data.future_horizon_mth` in
the same way.

### Speed

`python tools/bench_sec_cy.py delib/berufsunfaehigkeit --modelx-copies 2` times one block
run on three engines: modelx, the export and the compiled model. Each runs the committed
table repeated, modelx twice, in a process of its own, projecting and releasing a point at a
time as `run_sec.py --block` does. `net_cf` is `net_cf(t)` summed over the frame, the
projection alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is
the report, which builds a DataFrame for each point.

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 2.87 ms | 3.62 ms | 136 MB |
| export | 600 | 71 ms | 71.7 ms | 101 MB |
| modelx | 48 | 1,350 ms | 1,410 ms | 305 MB |

On `net_cf` the compiled model runs 24.7 times its export and 472 times modelx. Each time is
the fastest of three runs, on 4 vCPUs of an Intel Xeon at 2.10 GHz with Python 3.13 and gcc
13.3 at a load of 1.0 to 1.1, taken 2026-12-27; the engines agreed on the block's `net_cf`
to 1e-9.

## Tests

`tests/test_berufsunfaehigkeit_de_sec.py` holds what this page says, and
`tests/test_model_conventions_de.py` and `tests/test_compiled_conventions_de.py` hold the
model to what every `_DE_SEC` model must do.

- **The twin identity**: on the eleven new-business twins every cell of `BU_DE_S`'s agrees
  at every argument its reports evaluate, so the worked example of
  [`technical-notes.md`](technical-notes.md) holds here with no number restated.
- **The splice**: S's points, and three variants of them, are restated in force at chosen
  months, first and last months and months about the end of a *Karenzzeit*, of the benefits
  and of the tenth claim year among them, and continue the S projection in every cell. And
  every eleventh month of every S point, or every month on the full grid, opens on S's.
- **Future new business**: issued `k` months on, a point is the S projection `k` months on,
  behind exact zeros.
- **The claims** of each claim year, on both sides of the *Karenzzeit*, against `BU_DE_S`'s
  lists by claim duration.
- **The opening state**, against numbers formed outside S: a mixed group is the sum of its
  parts; with nothing left to end them, a claim and a run-off open at the valuation date are
  paid what their contract says, month by month, a claim inside its *Karenzzeit* from its
  first payment; and so is a contract whose past increases were not the ones its columns
  name, on an anniversary and between two.
- **The count**: 2.5 times `policy_count` is 2.5 times every flow and moves nothing per
  policy; the checks close on no policy and on a million, and on a million each is false of
  the error it is there for.
- **What a policy keeps**: today's tariff, its surcharge table among it, moves no premium in
  force, and no cell of the pricing run is evaluated there. A ratio declared since the last
  anniversary is billed from the next one on. Every Reference and every table column, moved
  alone, reaches a policy in force where the table above says it does.
- **What is refused**, each by its whole message, in modelx and compiled; what is not asked
  for, because no cash flow of the point reads it, and is handed on as it is given; and
  claims whose *BU-Rente* is true and not their row's own, which are taken.
- **The compiled model** against modelx, bit for bit, as above; its stack, its caches and
  its runner.
- **The committed table and its companions** are what `BU_DE_S` generates, and every
  committed point computes what it computed when it was frozen.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #delib-std
<!-- END generated citation links -->
