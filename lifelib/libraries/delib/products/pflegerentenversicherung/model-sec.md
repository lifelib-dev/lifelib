# In-Force Implementation Notes

**Status:** Draft, 2026-12-23. `Pflege_DE_SEC` is [`Pflege_DE_S`](model.md) taught to
project a group of policies from a valuation date. Besides policies issued at that date, it
takes policies already in force there, in every state the contract has, and policies to be
written in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what running
in force changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E`
for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Pflege_DE_S` opened on a group of policies, and it reads `Pflege_DE_S`'s assumption
> tables in place, every assumption unchanged: the contractual mechanics are sourced, and
> every biometric rate, charge, lapse rate and premium is a **[std]** standardization,
> because DAV 2008 P may not be redistributed and no German insurer publishes what this
> product costs. Replace them with company data before drawing any conclusion from the
> numbers.

## Run it

```bash
python products/pflegerentenversicherung/run_sec.py             # point 1, issued at t = 0
python products/pflegerentenversicherung/run_sec.py 12          # point 12, already in claim
python products/pflegerentenversicherung/run_sec.py --block     # every model point, summed
python products/pflegerentenversicherung/run_sec.py 12 --cython # on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves is committed, and `.gitignore`
covers it.

Three lines to the same thing for point 12, from this directory:

```python
import modelx as mx
model = mx.read_model("Pflege_DE_SEC")
model.Projection[11].result_cf()     # point 12, the table's twelfth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does: `Projection[11]` is point 12, and its `point_id()` says so. `result_cf()` has
`Pflege_DE_S`'s twelve columns with one row per month from the valuation date, `t = 0 …
proj_len() − 1`, and `result_states()` the ledgers, the flows between them and the rates
behind it.

## Two clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and `proj_len()` is the
  number of months from the valuation date to the end of cover, at attained age 110.
- **`duration_mth(t)`, the policy clock**, counts policy months from issue:
  `duration_mth_init() + t`, with `duration_mth_init()` read from the model point, the
  policy months begun before the valuation date. It is `Pflege_DE_S`'s `t`, and the contract
  runs on it, through `policy_year(t) = duration_mth(t) // 12 + 1` and
  `age(t) = age_at_entry() + duration_mth(t) // 12`.

Point 12 is 336 months in force: at `t = 0` it is in policy year 29, at attained age 83, and
its frame has 324 rows. `Pflege_DE_S` runs the same policy from its month 336 to its month
659, in rows labelled so. Point 24 is the anchor cell issued three months after the
valuation date: it is on the books from `t_entry() = 3`, rows 0 to 2 are zeros, and its
frame has 783.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| every biometric rate and the lapse rate, by attained age or policy year; the *Wartezeit*; the end of the premium term and of cover; and the instalment cycle of the *Zahlweise*, which starts at issue, and by which the premiums paid grow | expense inflation, `expense_infl_factor(t) = 1.015 ^ (t / 12)` |

The *Karenzzeit* has a clock of its own, the months since a life came into care.

Expense inflation alone runs on `t`, so the administration cost and the cost of handling an
annuity payment are in valuation-date euros for every point alike; `Pflege_DE_S` inflates
them from issue. Point 12's first payment costs 1.50 € to handle here and 2.28 € there. The
tariff knows the policy clock alone: it takes the two costs as the table has them for the
issue month, whichever that is, and inflates them from there, `tar_expense_infl_factor(s)`.
So point 1 issued 120 months after the valuation date costs 2.32 € to administer in its
first month, and its tariff has 2.00 €.

Because row `t` is the same month for every point, the frames of a block line up and sum row
by row, which is what `run_sec.py --block` prints for the whole table. In modelx a point
holds up to 320 MB until it is released, so release each as you go:

```python
import pandas as pd
frames = []
for i in (10, 11):                   # points 11 and 12
    frames.append(model.Projection[i].result_cf())
    del model.Projection[i]
block = pd.concat(frames).groupby(level="t").sum()
```

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Pflege_DE_S`'s columns but
three, and fourteen of its own. The first two are `basiclife/BasicTerm_SE`'s:

| Column | Measured at | Meaning |
|---|---|---|
| `policy_count` | the start of month 0 for a point in force, before any event of the month; the issue month for any other | the policies in force at the valuation date, or the policies issued; not necessarily whole. Those who died or surrendered before it have left the count, and no column asks for them |
| `duration_mth` | the valuation date | the policy months **begun before** it: positive in force, 0 for a policy issued on it, `−k` for one issued `k` months later, `k` at most `Data.future_horizon_mth`, 120 |

Month 0 is the policy's first month to begin on the valuation date or after it. A policy
whose tenth anniversary is the valuation date, or is two weeks ahead, is 120, and pays its
eleventh annual premium in month 0; one whose tenth anniversary was two weeks before it is
121, and has paid it; one issued two weeks before it is 1, its first premium and its
acquisition cost behind it.

The rest is what a policy in force brings with it. The first column is one `Pflege_DE_S` has
already, put to a second use:

| Column | What it is | Why today's basis cannot give it |
|---|---|---|
| `premium_mth` | the guaranteed *Beitrag* as it stands at the valuation date, *Risikozuschlag* included: a month's, whatever the *Zahlweise*, or the whole *Einmalbeitrag*; on a policy not in force `Pflege_DE_S`'s column, 0 or a premium that overrides the tariff's | struck on the first-order basis of its day |
| `cum_prem_max_pp_init` | the *Beiträge* paid before the valuation date, per policy, a waived one counted as paid, on which the *Rückkaufswert* and the *Beitragsrückgewähr* are struck; 0 on any other | the *Beitrag* may have been another when they were paid |
| `pols_act_init` | the share of the point's policies in force that is active, needing no care; 0 on any other | what the years behind them have left |
| `pols_pg1_init`, `pols_pg2_init`, `pols_pg3_init`, `pols_pg4_init`, `pols_pg5_init` | the share at each *Pflegegrad* whose *Karenzzeit* is served: it draws the annuity where the *Leistungsstaffel* pays one; 0 on any other | the same |
| `esc_pg1_init`, `esc_pg2_init`, `esc_pg3_init`, `esc_pg4_init`, `esc_pg5_init` | those lives again, each counted as many times over as the *Leistungsdynamik* has raised its annuity: the share itself without one; 0 on any other | each annuity rises from its own beginning |

The rest of the policies in force are in care and still inside the *Karenzzeit*. A companion
file holds them, `inforce_karenz_sec.csv`, a row for each *Pflegegrad* and month of the
*Karenzzeit* in which the point holds any:

| Column | What it is |
|---|---|
| `point_id`, `pflegegrad` | the point, and the grade |
| `z` | the months since the onset: 1 for a life that came into care in the last month before the valuation date |
| `pols_karenz_init` | the share of the point's policies in force that is there |

The shares of a point are of one count, its policies in force, so they sum to 1, and
`policy_count` alone scales them and the escalated units. A single policy whose state is
known is a share of 1: point 12 is `pols_pg3_init` 1, and 1 again in `esc_pg3_init`, for its
contract has no *Leistungsdynamik*. Had that raised its annuity to 1,104 € for every
1,000 €, `esc_pg3_init` would be 1.104.

**The units of a grade that pays nothing.** Both models raise the units of a life from the
end of its *Karenzzeit*, at a *Pflegegrad* its *Leistungsstaffel* pays nothing at as at one
it pays at. A life ten years at *Pflegegrad* 1, on a *Leistungsdynamik* of 2 %, is 1.219
units, which the generator writes, and the month it is worse it is paid 1.219 times what
that grade pays. Where the contract raises an annuity only from its first payment, that life
has had no rise: enter its share itself. The model raises it from month 0 on all the same,
so what it is paid once it is worse is too large by the rises from the valuation date until
then.

They replace `Pflege_DE_S`'s `status`, which put the whole of a point in one state, active
or paid at one *Pflegegrad*, and on an annuity that had never risen. Its `pols_if_init` is
`policy_count` here, and its `duration_mth_init` `duration_mth`. For a policy in force the
columns carried over mean what they mean there: `age_at_entry` is the age at **issue**, and
`rente_mth` the *Pflegerente* agreed, as it stands at the valuation date. `prem_end_age`
ends the *Beitrag*, and the lapses with it. An *Einmalbeitrag* has no *Beitrag* to end, and
there it ends the lapses alone: 110 where the contract may be surrendered for as long as it
runs, as on point 19, whose annuities come to 14,041.57 € and whose surrenders to
1,542.41 €. At 61, a year after its entry, they would be 17,093.21 € and nothing.

**The lives in care are those whose claim is accepted.** The projection pays what falls due
from month 0 on, and nothing of the time before it. A claim reported and not yet decided is
owed that too once it is accepted, for a *Pflegegrad* is often backdated: the annuities due
since, and the *Beiträge* paid beside them. They belong to the reserve for such claims,
beside the projection. Enter the life itself by the share of such claims expected to be
accepted, and leave the rest active. A life in care that has not claimed yet is active in an
extract: move the share expected of those from `pols_act_init` to the state they are in.

`Data` checks each file as it is read, over the whole of it at once, and names every point,
or every line, at fault: a column missing, a number that is not one its column can hold, a
key given twice, an opening state on a policy that is not in force, and one that contradicts
itself. The bounds of a rate and of a multiple are wide: they stop most of those given in
per cent. `rating_factor` is the whole multiple, 1.5 for a *Zuschlag* of 50 %, so neither
0.5 nor 150 is taken for it. A policy in force has a *Beitrag* above 0 where an instalment
is still to fall due, and has paid premiums above 0 where a *Rückkaufswert* or a refund is
struck on them. The shares of a policy in force must sum to 1, within 5e-11. No annuity is
in payment before the first *Karenzzeit* can have ended, and no *Karenzzeit* is longer than
the contract's or older than the policy; a *Wartezeit* still running is no contradiction,
for one is usually waived for an accident. The escalated units are no less than the lives,
and no more than the lives raised by the *Leistungsdynamik* once for each year begun since
the first annuity can have begun; so units given in euros are refused. They are compared to
1 %, so an extract may round them.

What is wrong but inside its range is taken as it stands. The model has no basis of the
contract's own to strike its premium on, and today's tariff is no measure of an old one, so
a quarter's *Beitrag* given for a month's passes. Where the *Beitrag* has never changed the
two columns check each other: `cum_prem_max_pp_init` is `premium_mth` times the months its
instalments have covered, on point 16, quarterly and 100 months in, 102 times.

What no cash flow of a point reads is not asked of it: it may be blank, and a number there
is handed on as it is given. Such are `premium_mth` where no instalment is left to fall due;
`prem_mode` and `stornoabzug_rate` once the premium term is over, for no instalment and no
lapse is left; `cum_prem_max_pp_init` then too, where no *Beitragsrückgewähr* pays the
premiums back; and `rating_factor` where the point gives its premium, which has the
*Risikozuschlag* in it. Every other column is asked of every point. `wartezeit_months` is
one, for nothing else says whether the *Wartezeit* is over: 0 will do where it is. An
administration extract needs none of the three columns the generator adds, `row_kind`,
`source_policy_id` and `source_mth`, which no formula reads.

### A contract that has changed, or is older

A contract that has changed since issue is stated as it stands, in one row: `rente_mth`,
`premium_mth`, `prem_mode` and `prem_end_age` are its terms at the valuation date, and
`cum_prem_max_pp_init` is the sum of its *Beiträge* as they were, before a
*Beitragsdynamik*, a cut of the *Pflegerente* or another *Zahlweise* changed them and after.
An increase goes in with the rest, and its *Rückkaufswert* is struck on the contract's
policy year; a row of its own would bear the costs of a second policy. A contract made
*beitragsfrei* has the *Pflegerente* it was left with, and its age at the valuation date as
its `prem_end_age`, which in its first policy year is its `age_at_entry`.

The escalated units hold the *Leistungsdynamik* alone. An annuity in payment that a *Bonus*
of the surplus has raised besides, or one of a contract of another size than the row's,
takes a row of its own: the lives in payment, their share again as their units, and the
`rente_mth` that gives what they draw. So does one whose *Leistungsdynamik* has ended, with
0 as its `leistungsdynamik`: the retrieved tariff raises an annuity for its first ten years
alone, and neither model knows such a limit.

The entry ages are bounded for what is issued. A policy in force that an older tariff wrote
on a younger or an older life runs like any other, once the life has reached 18. These are
the bounds on a contract, each a Reference, with what it takes to widen one. A rate is a row
of `mort_table.csv` and of `incidence_table.csv`, and a size is one of `spec_sec.py`'s,
which only the compiled model needs, rebuilt.

| Bound | Holds | To widen it |
|---|---|---|
| `age_at_entry_min`, 18 | the entry age of what is issued, and the age a policy in force has reached | rates for the younger ages, and the sizes by `t` |
| `age_at_entry_max`, 75 | the entry age of what is issued | nothing more |
| `omega_age_max`, 110 | `omega_age` in *basis_table.csv* | rates to the new age, and the sizes by `t`, `s`, `y` and `x` |
| `karenz_months_max`, 12 | the *Karenzzeit*, twice the longest found | the sizes by `z` |
| `Data.future_horizon_mth`, 120 | the months from the valuation date to an issue after it | the sizes by `t` |

A contract of before 2017 that still pays by the three *Pflegestufen* is neither model's.
They became the five *Pflegegrade* on 1 January 2017, and no *Pflegegrad* says which
*Pflegestufe* a life would have had, as [`product-spec.md`](product-spec.md) has it from the
courts. One whose insurer has moved it to the *Pflegegrade* is stated like any other.

## What a policy in force keeps, and what of today reaches it

**The *Beitrag* is the policy's.** `premium_mth_pp()` returns the column on a policy in
force. The first-order equivalence is struck on today's tables only where a policy is issued
at the valuation date or after it, and no report and no check of a policy in force evaluates
a cell of it. So a new *Rechnungszins*, a new margin or a new incidence table reprices new
business and moves no premium already struck.

**And so is what it has paid.** `cum_prem_max_pp(t)` opens on `cum_prem_max_pp_init` and
adds each instalment from the valuation date on, a waived one too, as `Pflege_DE_S` counts
it. The *Rückkaufswert* is a fraction of it and the *Beitragsrückgewähr* the whole.
`Pflege_DE_S` multiplies today's *Beitrag* by the instalments since issue, and so has no
contract whose *Beitrag* has changed.

**An annuity keeps the rises it has had.** It rises by the *Leistungsdynamik* from its own
beginning, so a group's annuities have risen by as many amounts as they have beginnings.
`Pflege_DE_S` carries them in one ledger, the escalated units, and `esc_pg1_init` to
`esc_pg5_init` open it. Point 21 is 480 months in: its lives at *Pflegegrad* 5 are 5.4 % of
the group and are paid as 6.3 %. Both models spread a year's rise over its twelve months,
where a contract makes it in one step. The units are those month 0 is paid on, so a step due
by then is in them.

**A life in the *Karenzzeit* keeps the months it has served.** One in month `z` of a
*Karenzzeit* of `K` at the valuation date is paid from month `K + 1 − z` on, and pays its
*Beitrag* until then.

**The *Rückkaufswert* scale is the same for every policy.** A German contract states its
*Rückkaufswerte*, so a policy in force has the scale of its own tariff generation. Neither
model can tell two scales apart: `surrender_table.csv` holds one, by policy year, and an
edit of it reaches the policies in force too. So a block of several generations is run a
generation at a time, each on its own scale.

**Today's assumptions project everyone.** What is to come is projected on today's best
estimates, on a policy in force as on a new one. These are all that reach it:

- `mort_table.csv`, `incidence_table.csv` and `care_table.csv`, whole, and `lapse_table.csv`
  while the premium term runs;
- of `basis_table.csv`, the terminal age, `omega_age`, and the damping of the recoveries by
  age, `rec_age_ref` and `rec_age_decay`;
- of `expense_table.csv`, `admin_mth_pp`, `admin_prem_pct`, `claim_expense_pp` and
  `expense_infl`;
- and two tables that hold contract terms, `surrender_table.csv`, as above, and
  `benefit_scale_table.csv`, in the schedule that the contract's own `staffel_id` names.

Most of them load the tariff besides; on a policy in force that use is behind it, so a new
`admin_prem_pct` moves its expenses and not its premium. The rest prices new business alone:
`acq_permille`, `rechnungszins`, `unisex_mix_male`, `inc_cap`, `beitragssumme_cap_age` and
the five first-order margins. `roll_fwd_tol` is the tolerance of the checks, and the
References of the two Spaces bound what is accepted, or name a file or a code; neither moves
a cash flow.

## The model points

`model_point_table_sec.csv` and `inforce_karenz_sec.csv` are generated by
`tools/gen_sec_points.py` from `Pflege_DE_S` and its table, and the tests regenerate them
and compare, so no row is typed by hand:

| Points | What they are |
|---|---|
| 1–14 | the twins of `Pflege_DE_S`'s fourteen points: twelve issued at the valuation date, point 11 active and twenty years in force, and point 12 in claim at *Pflegegrad* 3 |
| 15, 16 | the anchor cell at its tenth anniversary, and the quarterly cell 100 months in, between two instalments |
| 17 | the half-yearly cell whose *Beitrag* ends at 65, ten months after it has |
| 18 | the statutory `bahr` cell 150 months in, midway between two annual instalments |
| 19 | the *Einmalbeitrag* cell at its fifth anniversary |
| 20 | the *Wartezeit* and *Karenzzeit* cell 400 months in, with lives in each of the *Karenzzeit*'s six months |
| 21 | the *Leistungsdynamik* cell 480 months in |
| 22 | the *Beitragsrückgewähr* cell 290 months in, fifty after its last *Beitrag* |
| 23 | the *Risikozuschlag* cell at 94, in the last month of its thirtieth policy year |
| 24, 25 | the anchor cell issued 3 months after the valuation date, and the *Karenzzeit* cell issued 5 months after it |

A restated point opens with what S carries into that month, its count among it, 0.698 of a
policy at month 120 of the anchor cell, and from there on its premiums and claims are S's.
Its expenses are not: they inflate from the valuation date, S's from issue.

## Counts and timings

| Instant | `pols_if_at(t, …)` | |
|---|---|---|
| the month opens | `BEF_NB` | what month `t − 1` carried in; at `t = 0`, `pols_if_init()` |
| new business joins | `BEF_DECR` | plus `pols_new_biz(t)`: this is `pols_if(t)`, which weights the row, and `Pflege_DE_S`'s `BEG` |
| the month closes | `AFT_DECR` | after deaths and surrenders, `Pflege_DE_S`'s `END`; in the last month, the lives that reach 110 |

Three ledgers say where the policies are: `pols_act(t)`, active; `pols_karenz(t, g, z)`, in
care and inside the *Karenzzeit*; and `pols_pg(t, g)`, past it. `pols_if(t)` is their sum,
and `check_states()` holds them, with the deaths and the surrenders since the point entered
the books, to `policy_count` in every month. In the first month on the books of a point in
force the ledgers are its shares of `policy_count`; new business is active, all of it.
*Beitrag*, annuity and expenses fall at the start of a month, and every transition, the
*Rückkaufswert* and the *Beitragsrückgewähr* at its end: a life that comes into care in
month `t` is paid from month `t + 1`, where there is no *Karenzzeit*.

A point in force opens with its `policy_count` and has no new business. One issued at or
after the valuation date opens with none, and its `policy_count` arrives in its issue month
as `pols_new_biz(t)`, which alone bears the acquisition cost: on a policy in force it is
sunk. Before issue every count and every cash flow is an exact zero.

**The lives that reach 110.** Cover runs for life, and `Pflege_DE_S` closes it with a death
rate of 1 at age 109. A rate is a force there, held over the month, and one of 1 is capped
at `1 − 1e-12`, which a tenth of the lives outlive every month. Over the whole of age 109
that leaves `1e-12` of them. A group already in that year at the valuation date has fewer
months to go, and of one in its last month a tenth reaches 110. They are `pols_maturity(t)`:
the contract has no maturity and pays them nothing, but the exits of `check_pols_roll_fwd()`
make up `policy_count` only with them. `Pflege_DE_S` leaves them in its
`pols_if(proj_len())`, past its frame.

## Departures from Pflege_DE_S

On a point issued at `t = 0` for one policy the model computes what `Pflege_DE_S` computes,
in every cell the two share, in every month of the frame. In the month after the frame S's
ledgers still hold the lives above, and here they are 0. What differs besides, and where:

| Cell | Here | Why |
|---|---|---|
| `proj_len()` | months from the valuation date; refuses a point past its cover and one the contract does not issue | S counted from issue, and projected whatever it was given |
| `end_mth()` | S's `proj_len()` | the policy month cover ends at, which the pricing engine runs to |
| `pols_if_init()` | the count in force at the valuation date, 0 for new business | `BasicTerm_SE`'s meaning |
| `pols_act(t)`, `pols_karenz(t, g, z)`, `pols_pg(t, g)`, `esc_pg(t, g)` | open on the shares of the policies in force | S's `status_init()` opened a point in one state |
| `pols_prem(t)` | the sum of the policies that pay, which `check_waiver()` holds to the in-term less the waived | S took that difference, which is the rounding of the two where few pay, and which its check could not fail |
| `cum_prem_max_pp(t)` | in force, opens on what the policy has paid, `cum_prem_max_pp_init` | S took every instalment since issue at today's *Beitrag* |
| `premium_mth_pp()` | the policy's own in force, whether or not today's tariff could strike one; refuses a tariff whose loadings take the whole premium, and one that comes to 0, naming the point | S struck a premium below 0, or of 0. A *Beitragsrückgewähr* brings that about on an older life: point 9's contract, paid for twenty years, costs 622.92 € a month from 45 and 2,682.29 € from 55, and from 60 no premium covers it |
| `expense_infl_factor(t)` | on `t` | the valuation clock |
| `expenses(t)` | acquisition on `pols_new_biz(t)` | S charged it at `t = 0` |
| `mort_rate(t)`, `inc_rate(t)` | refuse an age their table lacks, naming the point | S raised a `KeyError` |
| `claims(t, ALL)` | S's `claims(t)`, the three kinds together | a compiled cell takes no default of `None` |
| `check_pols_roll_fwd()` | also holds the exits of the whole frame to `policy_count` | the lives that reach 110 leave as `pols_maturity(t)` |

The first-order pricing engine starts at issue and knows the policy clock alone. S keyed all
of it by `t`; here its ledgers take the policy month `s`, and its rates the completed policy
years `y`, for no rate moves inside a policy year:

| S's cells | Here |
|---|---|
| `tar_p_act(t)`, a tuple of three | `tar_p_act_stay(s)`, `tar_p_act_death(s)`, `tar_p_act_care(s)` |
| `tar_p_pg(t, g)`, a tuple of four | `tar_p_pg_stay(y, g)`, `tar_p_pg_death(y, g)`, `tar_p_pg_worse(y, g)`, `tar_p_pg_better(y, g)` |
| `tar_mort_rate(t)`, `tar_mort_rate_care(t, g)`, `tar_inc_rate(t)`, `tar_rec_rate(t, g)` | the same by `y`; the last refuses a rate that is not below 1, on which S stopped with the logarithm's domain error |
| `tar_det_rate(t, g)` | `tar_det_rate(g)` |
| `premium_due(t)`, `expense_infl_factor(t)` | `premium_due_at(s)`, `tar_expense_infl_factor(s)` |
| `tar_pols_act(t)` and the other ledgers, `disc_factor(t)`, `prem_units_at(t)`, `check_prem_equiv_resid(t)` | the same by `s` |

`status_init()`, `tar_p_act(t)` and `tar_p_pg(t, g)` are the cells of S that have no
counterpart of their name.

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
python build_sec_cy.py pflegerentenversicherung                     # in place
python build_sec_cy.py pflegerentenversicherung --out /tmp/pflege   # elsewhere
```

It exports the model to `Pflege_DE_SEC_nomx/`, which runs without modelx, then compiles that
into `Pflege_DE_SEC_nomx_cy/`, whose spaces are C extension types. It needs
`pip install modelx-cython` and a C compiler, and takes about a minute. The result imports
as a package from the directory that holds it, and reads the CSVs beside it, which `--out`
copies there:

```
>>> from Pflege_DE_SEC_nomx_cy import mx_model as model
>>> model.Projection[11].result_cf()              # point 12, compiled
```

**Compiled, no cache is ever cleared.** An ItemSpace takes the References when it is made
and keeps what it computes until it is deleted, so set every Reference on a model just
imported, before anything is computed, where modelx would recompute.

### What compiling changed, and why

- **Tuples are cells.** A month's first-order transitions, a tuple in S, are a cell for each
  number, as the projection's own have always been.
- **Inputs are vectors.** No projection cell reads a DataFrame. `Data` hands each point's
  attributes over as int64 or float64 vectors read at `idx`, the *Karenzzeit*'s lives as an
  array by point, grade and month, and each table as an array indexed by the integers that
  key it, padded from 0 so that the index is the attained age, the policy year or the
  *Pflegegrad*. A scalar of *basis_table.csv* or *expense_table.csv* has a cell of its name.
- **Text is decoded in `Data`.** Sex, *Leistungsstaffel*, *Zahlweise* and the
  *Beitragsrückgewähr* become the numbers they select, and a text that selects nothing is
  refused there, naming every point that carries it.
- **Timings and kinds are int References** named as the strings they replace:
  `claims(t, ANNUITY)`, `pols_if_at(t, BEF_DECR)`.
- **Sums are loops** and every branch of a cell returns one type, so every cell a projection
  runs is a C `double`, `long long` or `bint`. The two reports, `model_point()` and the four
  label accessors stay Python: only a reader calls them.

### The sample and the spec

`sample_sec.py` is the run mx2cy types each cell from. It calls every cell on two of the
committed points, which meet every cell between them, because each call is traced and all
twenty-five would make two million. The labels are called once more on a copy whose labels
are blank, so that they compile to Python objects and return a blank as modelx does.

`spec_sec.py` sizes each cell's C-array cache from the contract the model's own References
state, `age_at_entry_min` 18, `omega_age_max` 110, `karenz_months_max` 12 and
`Data.future_horizon_mth` 120:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 1226 | the month after the longest frame: 92 years of cover issued 120 months on |
| `t` with `g`, `timing` or `kind` | 1226 by 6 | *Pflegegrad* 5, and the codes of the other two |
| `t`, `g`, `z` | 1226 by 6 by 13 | month 12 of the *Karenzzeit* |
| `s`, and `s` with `g`, and with `g`, `z` | 1322, by 6, by 13 | the last policy month of a cover from birth, which a policy in force may have |
| `y`, and `y` with `g` | 112, by 6 | its 109 completed policy years |
| `x` with `g`, and `sex_code` with `x` | 111 by 6, and 2 by 111 | attained age 109 |
| `g`, and `g` with `z` | 6, by 13 | as beside `t` |

`proj_len()` refuses a point outside those bounds in modelx as compiled, so no report runs
past a cache. Widen one of the four, and the sizes must be derived again and the model
rebuilt.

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
by its label: every rule of the two files above; an assumption file with a missing column, a
rate that is no rate, or an age, a policy year or a *Pflegegrad* left out; an age a table
does not give, `point_id 1: mort_table.csv has no rate at age 45`; a point past its cover,
`point_id 12: duration_mth 660 is at or past the end of cover, policy month 660`; one the
contract does not issue, `point_id 14: age_at_entry 17 is below age_at_entry_min, 18`; and a
tariff no premium can be struck on, `point_id 1: degenerate premium equivalence: the
loadings exceed the premium`. An argument past a cache raises `IndexError` in the compiled
model alone. An int Reference given a fraction is cut to a whole number on the compiled
model as it is set, before any formula sees it: `Data.future_horizon_mth` 2.5, which modelx
refuses, is 2 there.

### Speed

`python tools/bench_sec_cy.py delib/pflegerentenversicherung --modelx-copies 2` times one
block run on three engines: modelx, the export and the compiled model. Each runs the
committed table repeated, modelx twice, in a process of its own, projecting and releasing a
point at a time as `run_sec.py --block` does. `net_cf` is `net_cf(t)` summed over the frame,
the projection alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf`
is the report, which builds a DataFrame for each point.

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,000 | 3.9 ms | 4.96 ms | 89 MB |
| export | 600 | 76.8 ms | 92 ms | 89 MB |
| modelx | 50 | 1,840 ms | 1,750 ms | 369 MB |

On `net_cf` the compiled model runs 19.7 times its export and 470 times modelx. Each time is
the fastest of three runs, on 4 vCPUs of an Intel Xeon at 2.10 GHz with Python 3.13 and gcc
13.3 at a load of 1.0 to 1.1, taken 2026-12-27; the engines agreed on the block's `net_cf`
to 1e-9.

## Tests

`tests/test_pflegerentenversicherung_de_sec.py` holds what this page says, and
`tests/test_model_conventions_de.py` and `tests/test_compiled_conventions_de.py` hold the
model to what every `_DE_SEC` model must do.

- **The twin identity**: on the twelve new-business twins every cell of `Pflege_DE_S`'s
  agrees at every argument its reports evaluate, so the worked example of
  [`technical-notes.md`](technical-notes.md) holds here with no number restated.
- **The splice**: S's points, and two variants of them that put a *Karenzzeit* under a
  *Leistungsdynamik* and a refund, and after a *Wartezeit* of five years, are restated in
  force at chosen months, first and last months, the ends of the *Wartezeit* and of the
  premium terms among them, and continue the S projection in every cell, with expense
  inflation off, whose clocks part. And every eleventh month of every S point, or
  every month on the full grid, opens on S's.
- **Future new business**: issued `k` months on, a point is the S projection `k` months on,
  behind exact zeros, and is charged the premium of one issued today.
- **The opening state**, against numbers formed outside S: a mixed group is the sum of its
  states, each is paid, and pays, what its contract says in month 0, and a life inside the
  *Karenzzeit* is paid once it has served the rest of it.
- **The count**: 2.5 times `policy_count` is 2.5 times every flow and moves nothing per
  policy; the checks close on no policy and on a million.
- **What a policy keeps**: today's tariff moves no premium in force, and no cell of the
  pricing engine is evaluated there; and the premiums it has paid are its own, whatever its
  *Beitrag* is now.
- **The checks**: with one formula a millionth out, the check that guards it is False, for
  one policy and for a million, on new business and in force.
- **The end of cover**: the lives that reach 110, and a terminal age of 90.
- **The caps**, on tables where every one binds, against `Pflege_DE_S` on the same tables.
- **What is refused**, each by its whole message, in modelx and compiled; and what is not
  asked for, because no cash flow of the point reads it.
- **The compiled model** against modelx, bit for bit, as above; its stack, its caches and
  its runner.
- **The committed table and its companion** are what `Pflege_DE_S` generates, and every
  committed point computes what it computed when it was frozen.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #delib-std
<!-- END generated citation links -->
