# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The eight input CSVs are read here, **once per model**, and referenced from
:mod:`~.RV_DE_SEC.Projection` as ``data``. :mod:`~.RV_DE_SEC.Projection` is parameterized by
``idx``, the position of a model point in the table, so each ``Projection[i]`` is a separate
ItemSpace with its own cells cache; if the readers lived there, every model point would
re-read every file. Holding them in an unparameterized Space reads each file once no matter
how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/klassische_rentenversicherung/``, rather than data stored inside the model. The
model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only. This follows
``annuallife.TradLife_A``; contrast ``basiclife.BasicTerm_S``, which keeps its inputs
*inside* the model through modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``RV_DE_SEC`` folder without its parent's CSVs produces a model that reads and then fails on
first evaluation.

**Seven of the tables are RV_DE_S's.** The generational mortality, the declared rates, the
*Rentenfaktoren*, the charge sets, the surrender rates, the *Ratenzahlungszuschlag* and the
scalar assumptions are the files :mod:`~.RV_DE_S` reads, read here in place: one copy of
each serves both models, so an edit to one reaches both, and :mod:`~.RV_DE_S`'s ``Data``
says what each holds, what anchors the proxies and what a replacement must preserve. The
model point table is this model's own, ``model_point_table_sec.csv``; it sits beside
``RV_DE_S``'s ``model_point_table.csv``, which this model never opens. Every file but the
model point table carries a per-row ``provenance`` column.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

========================  ============================  ==========================
Reference                 Cells                         File
========================  ============================  ==========================
model_point_file          model_point_table()           model_point_table_sec.csv
mort_file                 mort_table()                  mort_table.csv
decl_rate_file            decl_rate_table()             decl_rate_table.csv
rentenfaktor_file         rentenfaktor_table()          rentenfaktor_table.csv
charge_file               charge_table()                charge_table.csv
lapse_file                lapse_table()                 lapse_table.csv
freq_load_file            freq_load_table()             freq_load_table.csv
param_file                param_table()                 param_table.csv
========================  ============================  ==========================

.. rubric:: The in-force interface

``policy_count`` and ``duration_mth`` are the two columns of ``basiclife.BasicTerm_SE``. The
first is the policies the point stands for. The second is the policy months **begun before
the valuation date**: 1 for a policy issued two weeks before it, whose first premium and
acquisition cost are behind it; 120 for one whose tenth anniversary is the valuation date or
comes within a month after it, that anniversary's premium being month 0's; 121 for one whose
tenth anniversary was two weeks before, whose next annual premium falls at ``t = 11``; 0 for
a policy issued on the valuation date; and ``-k`` for one issued ``k`` months after it, at
most ``future_horizon_mth`` months, 120 as shipped. They replace ``RV_DE_S``'s
``pols_if_init`` and ``duration_init``, a number of whole policy years.

Eleven more columns hold what a policy in force, ``duration_mth`` above 0, brings with it.
Every one is measured at the valuation date, before anything that falls in month 0, and all
but the last are per policy:

=============================  ====================================================
Column                         What a policy in force carries into the valuation
                               date
=============================  ====================================================
av_pp_init                     The *Deckungskapital*, signed: a zillmered account
                               may stand below 0 in its first years
av_sur_pp_init                 The *Ansammlungsguthaben* of the declared surplus
prem_cum_pp_init               The premiums paid, which the *Beitragsrückgewähr*
                               returns
alpha_amort_pp_init            The part of the acquisition charge the premiums have
                               met
spread_diff_pp_init            The *Deckungskapital* of § 169 Abs. 3 VVG, its
                               acquisition charge spread over five years, less
                               ``av_pp_init``
alpha_total_pp_init            The whole acquisition charge, as struck when the
                               contract was written
freq_load_init                 The *Ratenzahlungszuschlag* multiplier its premium
                               was written with, 1.05 for 5 per cent
annuity_guar_mth_pp_init       The guaranteed annuity in payment, a month, struck at
                               the *Rentenbeginn*
annuity_sur_level_mth_pp_init  The level part of the *Überschussrente* beside it, a
                               month, as last paid
annuity_sur_dyn_mth_pp_init    The growing part of it, a month, as last paid
pols_annuity_init              The annuities a running *Rentengarantiezeit* pays, the
                               annuitant alive or not: a count of its own, like
                               ``policy_count``
=============================  ====================================================

The first four are ``RV_DE_S``'s columns. **The accounts are the policy year's**, and
``duration_mth`` says what they hold, not the date. Everything annual on this contract
happens when a policy year opens, but the interest and the surplus credit, which close it:

- where ``duration_mth`` is no multiple of 12, month 0 lies inside a policy year, and the
  first, third, fourth and fifth columns hold the balance after that year's premium and
  charges and before its interest;
- where it is a multiple of 12, month 0 opens a policy year, and they hold the balance it
  opens on: after the interest and the surplus credit of the year before, and before its own
  premium and charges, which are month 0's.

The second holds though the anniversary may still be days ahead. An extract whose balances
are from before that close gives one month fewer, and the projection closes the year itself;
so at the *Rentenbeginn*, where an annuity not struck yet is ``12 * aufschub_y - 1`` months
old.

A year's premium is taken whole as the year opens, whatever the *Zahlweise*. So the same
four columns count the premiums of the policy years begun, whole: the instalments still due
in the year under way are in them, in the accounts net of their charges, and in no month of
the projection.

**A column is asked for where a cash flow reads it.** Elsewhere on a policy in force it may
be left blank or hold what the administration system holds, short of what contradicts the
state the policy is in, which :func:`model_point_table` refuses:

- the premium, ``prem_gross_pp`` with ``dynamik_rate`` and ``freq_load_init``, while one is
  still to come; and ``prem_term_y``, but on a single premium, whose ``premium_single_pp``
  is not asked for either, and on a policy paid up since;
- ``alpha_total_pp_init``, on a charge set that has an acquisition charge, while a premium
  is still to come or a policy year whose § 169 spread is still to be charged; and
  ``alpha_amort_pp_init`` while a premium is;
- ``prem_cum_pp_init`` in the *Aufschubzeit* on the two death-benefit forms that return the
  premiums;
- the other accounts, and the terms of the contract that end with it, in the *Aufschubzeit*;
- the annuity's columns once it is in payment: the level part on a system that has one, and
  inside a policy year alone, since an anniversary declares it anew; and the growing part on
  a system that grows, from the second payout year on;
- ``pols_annuity_init`` in the *Rentengarantiezeit*.

On a policy not in force all eleven are 0 or blank.

**What an extract must hold.** ``prem_gross_pp`` is the premium of the *first* policy year,
before the *Ratenzahlungszuschlag*: the *Dynamik* raises it by ``dynamik_rate`` each year
from issue, so a policy whose holder declined a step, or whose premium was changed, needs
the first-year premium and the rate that give the premiums still to come. Its acquisition
charge is not struck on them again: that is ``alpha_total_pp_init``. ``charge_id`` is the
contract's own: its rows of *charge_table.csv* are the tariff it was written on, so a new
tariff takes a new ``charge_id`` and an existing one is never edited. The one
*mort_table.csv* is the first-order table of every policy, so a book written on two of them
runs as two. ``issue_year`` is the calendar year the policy was issued in, and policy year
``k`` reads the declared rate and the mortality trend of ``issue_year + k``.

.. rubric:: What is checked

Each reader checks the file it reads, over the whole of it at once, and the first rule that
fails raises ``ValueError``, naming the file and every point, line or key at fault: a
missing column, a repeated key, a value that is not a number or lies outside its range, a
rate given in per cent among them, a run of ages or years with a gap, opening columns that
contradict each other or the state of the policy. ``RV_DE_S`` met most of these only when a
projection reached them, and read some without a word. Whether a point is still short of the
terminal age at the valuation date, and whether the contract issues it, are rules of the
product rather than of the table, and ``Projection.proj_len`` checks them.

.. rubric:: The vectors

The readers return what the files hold, and no :mod:`~.RV_DE_SEC.Projection` cell but
``model_point``, a reporting cell, reads them. The others read the arrays below instead, one
element at a time, a model point's attribute being the element at its position,
``data.issue_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or float64,
which compiles to a typed memoryview, never one of bools, objects or text.

Text the projection needs is decoded here, into the number it selects: the sex into the row
of the mortality table, a form or a system into its code, a scenario or a charge set into
the number of its row. A table keyed by more than a number becomes an array indexed by
integers, padded from 0, so that the index **is** the attained age, the calendar year or the
contractual policy year:

===============================  =======  ===================  ======================
Cells                            dtype    Shape                From
===============================  =======  ===================  ======================
point_id()                       int64    [point]              the table's index
policy_count()                   float64  [point]              ``policy_count``
duration_mth()                   int64    [point]              ``duration_mth``
issue_age()                      int64    [point]              ``issue_age``
issue_year()                     int64    [point]              ``issue_year``
sex_code()                       int64    [point]              ``sex``: M 0, F 1
aufschub_y()                     int64    [point]              ``aufschub_y``
rgz_years()                      int64    [point]              ``rgz_years``
is_single()                      int64    [point]              ``premium_form``:
                                                               laufend 0, einmal 1
prem_term_y()                    int64    [point]              ``prem_term_y``
prem_gross_pp()                  float64  [point]              ``prem_gross_pp``
premium_single_pp()              float64  [point]              ``premium_single_pp``
dynamik_rate()                   float64  [point]              ``dynamik_rate``
freq_load()                      float64  [point]              ``prem_freq``, joined
int_rate_guar()                  float64  [point]              ``int_rate_guar``
annuity_rate_guar()              float64  [point]              ``annuity_rate_guar``
guar_capital_pp()                float64  [point]              ``guar_capital_pp``
db_form_code()                   int64    [point]              ``death_benefit_form``:
                                                               prem_refund 0,
                                                               deckungskapital 1,
                                                               max 2
db_incl_surplus()                int64    [point]              ``db_incl_surplus``
kapitalwahl_rate()               float64  [point]              ``kapitalwahl_rate``
pup_year()                       int64    [point]              ``pup_year``
payout_system_code()             int64    [point]              ``payout_system``:
                                                               konstant 0,
                                                               teildynamisch 1,
                                                               volldynamisch 2
av_pp_init()                     float64  [point]              its column
av_sur_pp_init()                 float64  [point]              its column
prem_cum_pp_init()               float64  [point]              its column
alpha_amort_pp_init()            float64  [point]              its column
spread_diff_pp_init()            float64  [point]              its column
alpha_total_pp_init()            float64  [point]              its column
freq_load_init()                 float64  [point]              its column
annuity_guar_mth_pp_init()       float64  [point]              its column
annuity_sur_level_mth_pp_init()  float64  [point]              its column
annuity_sur_dyn_mth_pp_init()    float64  [point]              its column
pols_annuity_init()              float64  [point]              its column
charge_no()                      int64    [point]              ``charge_id``, numbered
alpha_rate()                     float64  [charge set]         *charge_table.csv*
alpha_spread_years()             int64    [charge set]         *charge_table.csv*
beta_rate()                      float64  [charge set]         *charge_table.csv*
gamma_rate()                     float64  [charge set]         *charge_table.csv*
gamma_pup_rate()                 float64  [charge set]         *charge_table.csv*
stornoabzug_rate()               float64  [charge set]         *charge_table.csv*
min_annuity_mth()                float64  [charge set]         *charge_table.csv*
rentenfaktor_no()                int64    [point]              ``rf_scenario_id``,
                                                               numbered
rentenfaktor_array()             float64  [scenario, age]      *rentenfaktor_table.csv*
rentenfaktor_age_first()         int64    [scenario]           *rentenfaktor_table.csv*
rentenfaktor_age_last()          int64    [scenario]           *rentenfaktor_table.csv*
decl_scenario_no()               int64    [point]              ``decl_scenario_id``,
                                                               numbered
decl_rate_array()                float64  [scenario, year]     *decl_rate_table.csv*
decl_first_year()                int64    [scenario]           *decl_rate_table.csv*
decl_last_year()                 int64    [scenario]           *decl_rate_table.csv*
mort_rate_array()                float64  [sex, age]           *mort_table.csv*
improve_rate_array()             float64  [sex, age]           *mort_table.csv*
mort_age_first()                 int      scalar               *mort_table.csv*
mort_age_last()                  int      scalar               *mort_table.csv*
lapse_rate_array()               float64  [year]               *lapse_table.csv*
lapse_last_year()                int      scalar               *lapse_table.csv*
param_array()                    float64  [item]               *param_table.csv*
omega_age()                      int      scalar               *param_table.csv*
mort_base_year()                 int      scalar               *param_table.csv*
===============================  =======  ===================  ======================

**An array is read by element, never whole,** in this Space as in
:mod:`~.RV_DE_SEC.Projection`: the compiler types an array cell as a memoryview only once it
has seen that every use of it is an element read, so an array derived here from another
reads the table instead. The padding holds NaN, which no formula reads: the
:mod:`~.RV_DE_SEC.Projection` cell that reads the mortality table or the *Rentenfaktoren*
refuses an age outside it, naming the point, and those that read a table by year read past
its ends the first or the last year it holds, as ``RV_DE_S`` does.
"""

from modelx.serialize.jsonvalues import *

_formula = None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

def input_dir():
    """The directory holding the input CSVs: the model folder's parent.

    Inputs are *external* files, not data stored inside the model, so the model folder is
    pure formulas.  The path is resolved at run time from where the model was read,
    following ``annuallife.TradLife_A``.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``.  Thirteen columns are the in-force interface (the Space
    docstring); the rest are ``RV_DE_S``'s, and ``row_kind``, ``source_policy_id`` and
    ``source_mth``, which record where the generator took each shipped row from and which no
    formula reads.

    The checks run over the whole table at once, in this order, and the first that fails
    raises ``ValueError``, naming the column or every point it fails on:

    1. ``future_horizon_mth`` is a whole number of months, 0 or more;
    2. every column a formula reads is present;
    3. every number a cash flow of its point reads is one its column can hold, whole where
       it is a count of months or years, below ``2**53`` in size, and finite;
    4. no ``point_id`` appears twice;
    5. a policy not in force brings none of the eleven columns of an opening state;
    6. ``pup_year`` is 0, or a policy year from the second to the last of the
       *Aufschubzeit*;
    7. a policy in force before its *Rentenbeginn* has a *Deckungskapital*, which is not 0,
       no *Ansammlungsguthaben* before its first anniversary, which is the first to credit
       any, and no annuity;
    8. the premiums of a policy in force have met no more than its acquisition charge, with
       1 % of leeway for amounts rounded to the cent, and on a charge set without one there
       is none;
    9. on a policy that still pays, the acquisition charge is a tenth or more of the one the
       premium as stated would be written with over the paying term, and at most ten times
       that one with the *Dynamik* in it.  The premiums of a whole term over ten years, for
       one year's, fail the first, and a monthly instalment the second; ten times and no
       closer, because the premium may have been raised since, or cut;
    10. on a policy that still pays, the premiums paid, where its death benefit returns
        them, are a tenth of a year's premium or more, and so is the part of the acquisition
        charge they have met, or a tenth of the whole charge where that is less.  An
        instalment for the premiums paid is not, nor is a rate for an amount;
    11. while a policy year of the § 169 spread of an acquisition charge is still to be
        charged, ``spread_diff_pp_init`` is not 0, but on a policy paid up since, whose two
        accounts became one then;
    12. a ``volldynamisch`` annuity has no level part, a ``konstant`` one no growing part,
        and none has grown in its first payout year;
    13. the annuities of a *Rentengarantiezeit* are no fewer than the policies in force, and
        as many at the *Rentenbeginn*; and where no guarantee runs there is no such count.

    Whether a premium is still to come, or a § 169 spread still to be charged, is read from
    the point's own terms and from :func:`charge_table`.  A cell no cash flow of its point
    reads is returned as it is given, in its column's range or out of it, and as 0 where it
    is blank or no number its column can hold: a text, an infinity, a fraction among whole
    numbers.  A rule that wants a 0 there reads the cell itself, and a blank alone passes
    for one.
    """
    name = model_point_file                                          # noqa: F821
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < float("inf") and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or "
                         f"more, not {float(horizon)}")
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    accounts = ("av_pp_init", "av_sur_pp_init", "spread_diff_pp_init", "prem_cum_pp_init",
                "alpha_amort_pp_init", "alpha_total_pp_init", "freq_load_init")
    annuity = ("annuity_guar_mth_pp_init", "annuity_sur_level_mth_pp_init",
               "annuity_sur_dyn_mth_pp_init", "pols_annuity_init")
    terms = ("point_id", "policy_count", "duration_mth", "issue_age", "issue_year",
             "aufschub_y", "rgz_years", "pup_year", "prem_term_y", "int_rate_guar",
             "annuity_rate_guar", "guar_capital_pp", "db_incl_surplus", "kapitalwahl_rate",
             "prem_gross_pp", "dynamik_rate", "premium_single_pp")
    labels = ("policy_id", "sex", "premium_form", "prem_freq", "charge_id",
              "death_benefit_form", "decl_scenario_id", "rf_scenario_id", "payout_system")
    for column in (*terms, *accounts, *annuity, *labels):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    given = {column: pd.to_numeric(table[column], errors="coerce")   # noqa: F821
             for column in (*terms, *accounts, *annuity)}
    charges = charge_table()
    alpha = table["charge_id"].map(charges["alpha_rate"])
    spread_years = table["charge_id"].map(charges["alpha_spread_years"])
    months, n, pup = given["duration_mth"], given["aufschub_y"], given["pup_year"]
    every = pd.Series(True, index=table.index)                       # noqa: F821
    held, waiting = months > 0, months < 12 * n
    in_payment = held & ~waiting
    guaranteed = in_payment & (months < 12 * (n + given["rgz_years"]))
    single = table["premium_form"] == "einmal"
    year = np.ceil(months.clip(lower=0) / 12)                        # noqa: F821
    last = given["prem_term_y"].where(~single, 1)
    last = last.where(last < n, n)
    last = last.where((pup <= 0) | (last < pup - 1), pup - 1)
    due = waiting & (year < last)
    spreads = waiting & (year < spread_years) & (year < n)
    met = held & due & (alpha > 0)
    charged = held & (due | spreads)
    settled = (pup > 0) & (year >= pup - 1)
    merged = (pup > 0) & (months >= 12 * (pup - 1))
    refund = table["death_benefit_form"] != "deckungskapital"
    level = in_payment & (table["payout_system"] != "volldynamisch") & (months % 12 > 0)
    grows = in_payment & (table["payout_system"] != "konstant") & (months > 12 * (n + 1))
    above_0, big, inf = 5e-324, 2.0 ** 53 - 1, float("inf")
    numbers = (
        ("point_id", -big, big, True, every, "a whole number"),
        ("policy_count", 0.0, inf, False, every, "a number, 0 or more"),
        ("duration_mth", -float(horizon), big, True, every,
         f"a whole number of months, {-int(horizon)} or more"),
        ("issue_age", 0.0, big, True, every, "a whole number of years, 0 or more"),
        ("issue_year", 1900.0, 2200.0, True, every, "a whole number from 1900 to 2200"),
        ("aufschub_y", 1.0, big, True, every, "a whole number of years, 1 or more"),
        ("rgz_years", 0.0, big, True, every, "a whole number of years, 0 or more"),
        ("pup_year", 0.0, big, True, waiting, "a whole number, 0 or more"),
        ("prem_term_y", 1.0, big, True, waiting & ~single & ~settled,
         "a whole number of years, 1 or more"),
        ("int_rate_guar", 0.0, 0.1, False, waiting, "a number from 0 to 0.1"),
        ("annuity_rate_guar", above_0, inf, False, waiting, "a number above 0"),
        ("guar_capital_pp", 0.0, inf, False, waiting, "a number, 0 or more"),
        ("db_incl_surplus", 0.0, 1.0, True, waiting, "0 or 1"),
        ("kapitalwahl_rate", 0.0, 1.0, False, waiting, "a number from 0 to 1"),
        ("prem_gross_pp", above_0, inf, False, due & ~single, "a number above 0"),
        ("dynamik_rate", 0.0, 0.2, False, due & ~single, "a number from 0 to 0.2"),
        ("premium_single_pp", above_0, inf, False, due & single, "a number above 0"),
        ("freq_load_init", 0.5, 1.5, False, held & due & ~single,
         "a number from 0.5 to 1.5"),
        ("av_pp_init", -inf, inf, False, held & waiting, "a number"),
        ("av_sur_pp_init", -inf, inf, False, held & waiting, "a number"),
        ("spread_diff_pp_init", -inf, inf, False, held & waiting, "a number"),
        ("prem_cum_pp_init", above_0, inf, False, held & waiting & refund,
         "a number above 0"),
        ("alpha_amort_pp_init", above_0, inf, False, met, "a number above 0"),
        ("alpha_total_pp_init", above_0, inf, False, charged & (alpha > 0),
         "a number above 0"),
        ("annuity_guar_mth_pp_init", above_0, inf, False, in_payment, "a number above 0"),
        ("annuity_sur_level_mth_pp_init", 0.0, inf, False, level, "a number, 0 or more"),
        ("annuity_sur_dyn_mth_pp_init", 0.0, inf, False, grows, "a number, 0 or more"),
        ("pols_annuity_init", 0.0, inf, False, guaranteed, "a number, 0 or more"),
    )
    values = {}
    for column, least, most, whole, read, rule in numbers:
        v = given[column]
        ok = (v >= least) & (v <= most) & (v.abs() < inf)
        if whole:
            ok = ok & (v % 1 == 0)
        bad = table.loc[read & ~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not at point_id "
                             f"{bad}")
        held_as = (v.abs() <= big) & (v % 1 == 0) if whole else v.abs() < inf
        values[column] = v.where(held_as, 0)
    repeated = table.loc[values["point_id"].duplicated(), "point_id"].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    values["prem_term_y"] = values["prem_term_y"].where(~single, 1)
    count, annuities = values["policy_count"], values["pols_annuity_init"]
    yearly = values["prem_gross_pp"] * values["freq_load_init"]
    met_first = yearly.where(yearly < values["alpha_total_pp_init"],
                             values["alpha_total_pp_init"])
    level_sum = values["prem_term_y"].where(values["prem_term_y"] < n, n)
    rate = values["dynamik_rate"].where(values["dynamik_rate"] > 0, 1.0)
    rising_sum = (((1.0 + rate) ** level_sum - 1.0) / rate).where(
        values["dynamik_rate"] > 0, level_sum)
    absent = {column: table[column].isna() | (given[column] == 0)
              for column in (*accounts, *annuity)}
    rules = [
        (held | absent[column],
         f"{column} must be 0 on a policy not in force, duration_mth 0 or less")
        for column in (*accounts, *annuity)]
    rules += [
        (~waiting | (pup == 0) | ((pup >= 2) & (pup <= n)),
         "pup_year must be 0, or a policy year from 2 to aufschub_y"),
        (~(held & waiting) | ~absent["av_pp_init"],
         "av_pp_init must be other than 0 on a policy in force before its Rentenbeginn"),
        (~(held & waiting) | (months >= 12) | absent["av_sur_pp_init"],
         "av_sur_pp_init must be 0 before the first anniversary, duration_mth 12"),
        (~met | (values["alpha_amort_pp_init"] <= 1.01 * values["alpha_total_pp_init"]),
         "alpha_amort_pp_init must be alpha_total_pp_init or less"),
        (~charged | (alpha != 0) | absent["alpha_total_pp_init"],
         "alpha_total_pp_init must be 0 where the charge set has no acquisition charge"),
        (~met | ((values["alpha_total_pp_init"] >= 0.1 * alpha * yearly * level_sum)
                 & (values["alpha_total_pp_init"] <= 10.0 * alpha * yearly * rising_sum)),
         "alpha_total_pp_init must be from a tenth to ten times the acquisition charge of "
         "prem_gross_pp, a year's premium"),
        (~(held & due & refund) | (values["prem_cum_pp_init"] >= 0.1 * yearly),
         "prem_cum_pp_init must be a tenth of a year's premium or more"),
        (~met | (values["alpha_amort_pp_init"] >= 0.1 * met_first),
         "alpha_amort_pp_init must be a tenth or more of a year's premium, or of "
         "alpha_total_pp_init where that is less"),
        (~(held & spreads & (alpha > 0)) | merged | ~absent["spread_diff_pp_init"],
         "spread_diff_pp_init must be other than 0 while the acquisition charge is spread, "
         "but on a policy paid up since")]
    rules += [
        (~waiting | absent[column],
         f"{column} must be 0 before the Rentenbeginn, duration_mth 12 * aufschub_y")
        for column in annuity[:3]]
    rules += [
        (~in_payment | (table["payout_system"] != "volldynamisch")
         | absent["annuity_sur_level_mth_pp_init"],
         "annuity_sur_level_mth_pp_init must be 0 where payout_system is volldynamisch"),
        (~in_payment | (table["payout_system"] != "konstant")
         | absent["annuity_sur_dyn_mth_pp_init"],
         "annuity_sur_dyn_mth_pp_init must be 0 where payout_system is konstant"),
        (~in_payment | (months > 12 * (n + 1)) | absent["annuity_sur_dyn_mth_pp_init"],
         "annuity_sur_dyn_mth_pp_init must be 0 through the first payout year, "
         "duration_mth 12 * (aufschub_y + 1) or less"),
        (~guaranteed | (annuities >= count * (1.0 - 1e-9)),
         "pols_annuity_init must be policy_count or more in the Rentengarantiezeit"),
        (~guaranteed | (months > 12 * n) | (annuities <= count * (1.0 + 1e-9)),
         "pols_annuity_init must be policy_count at the Rentenbeginn, duration_mth 12 * "
         "aufschub_y"),
        (guaranteed | absent["pols_annuity_init"],
         "pols_annuity_init must be 0 where no Rentengarantiezeit runs")]
    for ok, rule in rules:
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not at point_id {bad}")
    return table.assign(**values).set_index("point_id")


def mort_table():
    """The generational first-order mortality, read from *mort_table.csv* and checked.

    ``RV_DE_S``'s table, a **[std]** proxy standing in for DAV 2004 R, which is proprietary
    and is cited by name rather than shipped: ``q_base``, the annual death rate in the base
    year, and ``improve``, its annual improvement, by sex and attained age.  Refused, naming
    the lines, the header line 1: a missing column, a sex other than M or F, an age that is
    not a whole number from 0 to 150, a rate that is not a number from 0 to 1, an
    improvement that is not a number from -0.5 to 0.5; and, naming the sex, ages that do not
    run over the file's whole range without a gap or a repeat.
    """
    name = mort_file                                                 # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("sex", "age", "q_base", "improve"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["q_base"], errors="coerce")           # noqa: F821
    improve = pd.to_numeric(table["improve"], errors="coerce")       # noqa: F821
    for ok, rule in (
            (table["sex"].isin(("M", "F")), "sex must be M or F"),
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150"),
            ((rate >= 0) & (rate <= 1), "q_base must be a number from 0 to 1"),
            ((improve >= -0.5) & (improve <= 0.5),
             "improve must be a number from -0.5 to 0.5")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    table = table.assign(age=age.astype("int64"), q_base=rate.astype("float64"),
                         improve=improve.astype("float64"))
    ages = list(range(int(age.min()), int(age.max()) + 1))
    for sex in ("M", "F"):
        if sorted(table.loc[table["sex"] == sex, "age"].tolist()) != ages:
            raise ValueError(f"{name}: the ages of sex {sex} must run from {ages[0]} to "
                             f"{ages[-1]} without a gap or a repeat")
    return table


def decl_rate_table():
    """The declared *laufende Verzinsung* by scenario and calendar year, checked.

    ``RV_DE_S``'s *decl_rate_table.csv*, entirely **[std]**.  The declared rate **contains**
    the guarantee, which is what ``Projection.bonus_rate`` takes off it.  Refused, naming
    the lines or the scenario: a missing column, a blank id, a rate that is not a number
    from 0 to 0.2, and a scenario whose calendar years, whole numbers from 1900 to 2200,
    leave a gap or repeat.
    """
    name = decl_rate_file                                            # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("scenario_id", "calendar_year", "decl_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    year = pd.to_numeric(table["calendar_year"], errors="coerce")    # noqa: F821
    rate = pd.to_numeric(table["decl_rate"], errors="coerce")        # noqa: F821
    for ok, rule in (
            (table["scenario_id"].notna(), "scenario_id must be given"),
            ((year >= 1900) & (year <= 2200) & (year % 1 == 0),
             "calendar_year must be a whole number from 1900 to 2200"),
            ((rate >= 0) & (rate <= 0.2), "decl_rate must be a number from 0 to 0.2")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    table = table.assign(calendar_year=year.astype("int64"),
                         decl_rate=rate.astype("float64"))
    for scenario in table["scenario_id"].unique().tolist():
        years = sorted(table.loc[table["scenario_id"] == scenario, "calendar_year"])
        if years != list(range(years[0], years[0] + len(years))):
            raise ValueError(f"{name}: the calendar years of scenario {scenario} must run "
                             f"without a gap or a repeat")
    return table


def rentenfaktor_table():
    """The *aktuelle Rentenfaktoren* by scenario and age at the *Rentenbeginn*, checked.

    ``RV_DE_S``'s *rentenfaktor_table.csv*, entirely **[std]**: the monthly annuity per
    10 000 € of conversion capital on today's tariff.  Refused, naming the lines or the
    scenario: a missing column, a blank id, a factor that is not a number above 0, and a
    scenario whose ages, whole numbers from 0 to 150, leave a gap or repeat.
    """
    name = rentenfaktor_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("rf_scenario_id", "age", "annuity_rate_curr"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["annuity_rate_curr"], errors="coerce")  # noqa: F821
    for ok, rule in (
            (table["rf_scenario_id"].notna(), "rf_scenario_id must be given"),
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150"),
            ((rate > 0) & (rate < float("inf")),
             "annuity_rate_curr must be a number above 0")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    table = table.assign(age=age.astype("int64"), annuity_rate_curr=rate.astype("float64"))
    for scenario in table["rf_scenario_id"].unique().tolist():
        ages = sorted(table.loc[table["rf_scenario_id"] == scenario, "age"])
        if ages != list(range(ages[0], ages[0] + len(ages))):
            raise ValueError(f"{name}: the ages of scenario {scenario} must run without a "
                             f"gap or a repeat")
    return table


def charge_table():
    """The charge sets, one row each and one column an item, from *charge_table.csv*.

    ``RV_DE_S``'s file, a row an item of a set, turned so that ``charge_id`` is the index,
    in the file's order.  A **charge** moves money inside the contract and is no cash flow;
    the insurer's own expenses are in :func:`param_table`.  Refused, naming the lines or the
    charge set: a missing column, a blank id, an item given twice or left out, and a value
    outside its range: the shares of the premiums and the *Stornoabzug* from 0 to 1; the
    yearly shares of the *Deckungskapital* from 0 to 0.1, which one given in per cent is
    not; the years of the § 169 spread whole, 1 or more; the least paid-up annuity 0 or
    more.
    ``annuity_admin_rate``, which ships and is not applied, is not read.
    """
    name = charge_file                                               # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("charge_id", "item", "value"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    bad = (table.index[table["charge_id"].isna()] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: charge_id must be given; it is not on line {bad}")
    value = pd.to_numeric(table["value"], errors="coerce")           # noqa: F821
    ids = table["charge_id"].unique().tolist()
    items = (("alpha_rate", 0.0, 1.0, False, "a number from 0 to 1"),
             ("alpha_spread_years", 1.0, 2.0 ** 53 - 1, True,
              "a whole number of years, 1 or more"),
             ("beta_rate", 0.0, 1.0, False, "a number from 0 to 1"),
             ("gamma_rate", 0.0, 0.1, False, "a number from 0 to 0.1"),
             ("gamma_pup_rate", 0.0, 0.1, False, "a number from 0 to 0.1"),
             ("stornoabzug_rate", 0.0, 1.0, False, "a number from 0 to 1"),
             ("min_annuity_mth", 0.0, float("inf"), False, "a number, 0 or more"))
    out = {}
    for item, least, most, whole, rule in items:
        rows = table["item"] == item
        ok = (value >= least) & (value <= most) & (value < float("inf"))
        if whole:
            ok = ok & (value % 1 == 0)
        bad = (table.index[rows & ~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {item} must be {rule}; it is not on line {bad}")
        bad = [i for i in ids if (rows & (table["charge_id"] == i)).sum() != 1]
        if bad:
            raise ValueError(f"{name}: {item} must be given once; it is not for charge_id "
                             f"{bad}")
        out[item] = value[rows].set_axis(table.loc[rows, "charge_id"])
    return pd.DataFrame(out).loc[ids]                                # noqa: F821


def lapse_table():
    """The annual surrender rates by **1-based** policy year, from *lapse_table.csv*.

    ``RV_DE_S``'s file, entirely **[std]**.  Refused: a missing column, a rate that is not a
    number from 0 to 1, naming the lines, and durations that do not run from 1 without a gap
    or a repeat.  The zero from the *Rentenbeginn* on is ``Projection.lapse_rate_y``'s, not
    the table's.
    """
    name = lapse_file                                                # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("duration", "lapse_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    year = pd.to_numeric(table["duration"], errors="coerce")         # noqa: F821
    rate = pd.to_numeric(table["lapse_rate"], errors="coerce")       # noqa: F821
    bad = (table.index[~((rate >= 0) & (rate <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    if not len(table) or sorted(year.tolist()) != list(range(1, len(table) + 1)):
        raise ValueError(f"{name}: the durations must run from 1 without a gap or a repeat")
    return table.assign(duration=year, lapse_rate=rate.astype("float64"))


def freq_load_table():
    """The *Ratenzahlungszuschlag* by *Zahlweise*, from *freq_load_table.csv*, checked.

    ``RV_DE_S``'s file, indexed by ``prem_freq``: today's tariff, which prices new business
    alone, a policy in force keeping its own (``freq_load_init``).  Refused, naming the
    *Zahlweise*: a missing column, a repeated one, and a multiplier that is not a number
    from 0.5 to 1.5, which a surcharge given as a rate or in per cent is not.
    ``n_instalments`` is not read: the premium falls once a year.
    """
    name = freq_load_file                                            # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("prem_freq", "freq_load"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    load = pd.to_numeric(table["freq_load"], errors="coerce")        # noqa: F821
    for ok, rule in (
            (~table["prem_freq"].duplicated(), "prem_freq must appear once; it does not"),
            ((load >= 0.5) & (load <= 1.5),
             "freq_load must be a number from 0.5 to 1.5; it is not")):
        bad = table.loc[~ok, "prem_freq"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule} at prem_freq {bad}")
    return table.assign(freq_load=load.astype("float64")).set_index("prem_freq")


def param_table():
    """The scalar assumptions by ``item``, from *param_table.csv*, checked.

    ``RV_DE_S``'s file, entirely **[std]**: the four expenses and their inflation, the
    mortality loading and base year, the terminal age, the *Bewertungsreserven* rate, the
    three parameters of the *Überschussrente* and the tolerance of the checks.  Refused, by
    name: a missing column, an item given twice or left out, and a value outside its range,
    which a rate or the mortality loading given in per cent is.
    """
    name = param_file                                                # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("item", "value"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    value = pd.to_numeric(table["value"], errors="coerce")           # noqa: F821
    inf = float("inf")
    items = (("expense_acq_pp", 0.0, inf, False, "a number, 0 or more"),
             ("expense_maint_pp", 0.0, inf, False, "a number, 0 or more"),
             ("expense_annuity_pp", 0.0, inf, False, "a number, 0 or more"),
             ("expense_claim_pp", 0.0, inf, False, "a number, 0 or more"),
             ("expense_infl", -1.0, 1.0, False, "a number from -1 to 1"),
             ("mort_be_factor", 0.0, 10.0, False, "a number from 0 to 10"),
             ("mort_base_year", 1900.0, 2200.0, True, "a whole number from 1900 to 2200"),
             ("omega_age", 1.0, 2.0 ** 53 - 1, True, "a whole number, 1 or more"),
             ("val_reserve_rate", 0.0, 1.0, False, "a number from 0 to 1"),
             ("sur_ann_rate", 0.0, 1.0, False, "a number from 0 to 1"),
             ("sur_ann_growth", 0.0, 0.2, False, "a number from 0 to 0.2"),
             ("sur_ann_theta", 0.0, 1.0, False, "a number from 0 to 1"),
             ("roll_fwd_tol", 0.0, 1.0, False, "a number from 0 to 1"))
    for item, least, most, whole, rule in items:
        rows = value[table["item"] == item]
        if len(rows) != 1:
            raise ValueError(f"{name}: {item} must be given once, not {len(rows)} times")
        v = rows.iloc[0]
        if not (v >= least and v <= most and v < inf and (v % 1 == 0 or not whole)):
            raise ValueError(f"{name}: {item} must be {rule}, not "
                             f"{table.loc[rows.index[0], 'value']}")
    return table.assign(value=value.astype("float64")).set_index("item")


def point_id():
    """The ``point_id`` of every model point, in table order: int64 [point].

    ``Projection`` is indexed by position, ``idx``, so this is how a projection names its
    point: ``Projection.point_id()`` is the element at ``idx``, and every refusal quotes it.
    """
    return pd.Series(model_point_table().index).to_numpy(dtype="int64")  # noqa: F821


def policy_count():
    """The ``policy_count`` of every model point: float64 [point]."""
    return model_point_table()["policy_count"].to_numpy(dtype="float64")


def duration_mth():
    """The ``duration_mth`` of every model point, the policy months begun before the
    valuation date: int64 [point]."""
    return model_point_table()["duration_mth"].to_numpy(dtype="int64")


def issue_age():
    """The *Eintrittsalter* of every model point: int64 [point]."""
    return model_point_table()["issue_age"].to_numpy(dtype="int64")


def issue_year():
    """The calendar year every model point was or will be issued in: int64 [point]."""
    return model_point_table()["issue_year"].to_numpy(dtype="int64")


def sex_code():
    """Every point's ``sex``, M 0 and F 1, the row of *mort_table.csv*: int64 [point].

    Any other is refused, naming every point that carries it.
    """
    table = model_point_table()
    codes = {"M": 0, "F": 1}
    bad = table.index[~table["sex"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: sex must be M or F; it is not at point_id "
                         f"{bad}")
    return table["sex"].map(codes).to_numpy(dtype="int64")


def aufschub_y():
    """The years of every model point's *Aufschubzeit*: int64 [point]."""
    return model_point_table()["aufschub_y"].to_numpy(dtype="int64")


def rgz_years():
    """The years of every model point's *Rentengarantiezeit*: int64 [point]."""
    return model_point_table()["rgz_years"].to_numpy(dtype="int64")


def is_single():
    """Whether each point pays an *Einmalbeitrag*: int64 [point], 1 for ``einmal`` and 0 for
    ``laufend``.

    Any other ``premium_form`` is refused, naming every point in its *Aufschubzeit* that
    carries it.  An int, not a bool: a numpy bool array compiles as a Python object, not a
    memoryview.
    """
    table = model_point_table()
    waiting = table["duration_mth"] < 12 * table["aufschub_y"]
    bad = table.index[waiting & ~table["premium_form"].isin(("laufend", "einmal"))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: premium_form must be laufend or einmal; it "
                         f"is not at point_id {bad}")
    return (table["premium_form"] == "einmal").to_numpy(dtype="int64")


def prem_term_y():
    """The *Beitragszahlungsdauer* of every model point in years: int64 [point].

    1 on an *Einmalbeitrag*, whose column may hold anything.
    """
    return model_point_table()["prem_term_y"].to_numpy(dtype="int64")


def prem_gross_pp():
    """The *Bruttobeitrag* of every point's first policy year, before the
    *Ratenzahlungszuschlag*: float64 [point]."""
    return model_point_table()["prem_gross_pp"].to_numpy(dtype="float64")


def premium_single_pp():
    """The *Einmalbeitrag* of every model point: float64 [point]."""
    return model_point_table()["premium_single_pp"].to_numpy(dtype="float64")


def dynamik_rate():
    """The yearly rise of every point's premium: float64 [point]."""
    return model_point_table()["dynamik_rate"].to_numpy(dtype="float64")


def freq_load():
    """The *Ratenzahlungszuschlag* multiplier of every point's *Zahlweise* on today's
    tariff: float64 [point].

    ``prem_freq`` joined to *freq_load_table.csv*.  One the table lacks is refused, naming
    every point still to be issued on ongoing premiums that carries it.  No other point
    reads the table, and its element is 1 where the table has no row for it.
    """
    table, load = model_point_table(), freq_load_table()["freq_load"]
    read = (table["duration_mth"] <= 0) & (table["premium_form"] != "einmal")
    bad = table.index[read & ~table["prem_freq"].isin(load.index)].tolist()
    if bad:
        raise ValueError(f"{freq_load_file} has no row for the prem_freq of point_id {bad}")
    return table["prem_freq"].map(load).fillna(1.0).to_numpy(dtype="float64")


def int_rate_guar():
    """The *Rechnungszins* every model point was written on: float64 [point]."""
    return model_point_table()["int_rate_guar"].to_numpy(dtype="float64")


def annuity_rate_guar():
    """The *garantierter Rentenfaktor* of every model point, a month per 10 000 €: float64
    [point]."""
    return model_point_table()["annuity_rate_guar"].to_numpy(dtype="float64")


def guar_capital_pp():
    """The least conversion capital every contract guarantees: float64 [point]."""
    return model_point_table()["guar_capital_pp"].to_numpy(dtype="float64")


def db_form_code():
    """Every point's ``death_benefit_form``: int64 [point].

    ``prem_refund`` 0, ``deckungskapital`` 1 and ``max`` 2, the codes ``Projection`` names.
    Any other is refused, naming every point in its *Aufschubzeit* that carries it; no death
    benefit follows it.
    """
    table = model_point_table()
    codes = {"prem_refund": 0, "deckungskapital": 1, "max": 2}
    waiting = table["duration_mth"] < 12 * table["aufschub_y"]
    bad = table.index[waiting & ~table["death_benefit_form"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: death_benefit_form must be prem_refund, "
                         f"deckungskapital or max; it is not at point_id {bad}")
    return table["death_benefit_form"].map(codes).fillna(0).to_numpy(dtype="int64")


def db_incl_surplus():
    """Whether each point's death benefit adds the *Ansammlungsguthaben*, 1 or 0: int64
    [point]."""
    return model_point_table()["db_incl_surplus"].to_numpy(dtype="int64")


def kapitalwahl_rate():
    """The share of each point that takes the *Kapitalabfindung*: float64 [point]."""
    return model_point_table()["kapitalwahl_rate"].to_numpy(dtype="float64")


def pup_year():
    """The policy year every point is *beitragsfrei* from, 1-based, 0 for never: int64
    [point]."""
    return model_point_table()["pup_year"].to_numpy(dtype="int64")


def payout_system_code():
    """Every point's ``payout_system``: int64 [point].

    ``konstant`` 0, ``teildynamisch`` 1 and ``volldynamisch`` 2, the codes ``Projection``
    names.  Any other is refused, naming every point that carries it.
    """
    table = model_point_table()
    codes = {"konstant": 0, "teildynamisch": 1, "volldynamisch": 2}
    bad = table.index[~table["payout_system"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: payout_system must be konstant, "
                         f"teildynamisch or volldynamisch; it is not at point_id {bad}")
    return table["payout_system"].map(codes).to_numpy(dtype="int64")


def av_pp_init():
    """The *Deckungskapital* of a policy in force, signed: float64 [point].

    After the premium and the charges of the policy year under way; before those of an
    anniversary that is the valuation date.  0 on a policy not in force.
    """
    return model_point_table()["av_pp_init"].to_numpy(dtype="float64")


def av_sur_pp_init():
    """The *Ansammlungsguthaben* of a policy in force: float64 [point]; 0 on any other."""
    return model_point_table()["av_sur_pp_init"].to_numpy(dtype="float64")


def prem_cum_pp_init():
    """The premiums paid on a policy in force: float64 [point]; 0 on any other.

    The premium of the policy year under way is among them; an anniversary's that falls on
    the valuation date is not.
    """
    return model_point_table()["prem_cum_pp_init"].to_numpy(dtype="float64")


def alpha_amort_pp_init():
    """The acquisition charge the premiums of a policy in force have met: float64 [point].

    Measured as :func:`prem_cum_pp_init` is; 0 on any other.
    """
    return model_point_table()["alpha_amort_pp_init"].to_numpy(dtype="float64")


def spread_diff_pp_init():
    """The § 169 Abs. 3 account of a policy in force less its *Deckungskapital*: float64
    [point].

    Measured as :func:`av_pp_init` is; 0 on any other.
    """
    return model_point_table()["spread_diff_pp_init"].to_numpy(dtype="float64")


def alpha_total_pp_init():
    """The whole acquisition charge a policy in force was written with: float64 [point].

    Struck on the *Beitragssumme* as the contract then stood, whatever has become of its
    premium since; 0 on any other.
    """
    return model_point_table()["alpha_total_pp_init"].to_numpy(dtype="float64")


def freq_load_init():
    """The *Ratenzahlungszuschlag* multiplier of a policy in force: float64 [point].

    The one its premium was written with, whatever today's table charges; 0 on any other.
    """
    return model_point_table()["freq_load_init"].to_numpy(dtype="float64")


def annuity_guar_mth_pp_init():
    """The guaranteed monthly annuity of a policy whose annuity is in payment: float64
    [point]; 0 on any other."""
    return model_point_table()["annuity_guar_mth_pp_init"].to_numpy(dtype="float64")


def annuity_sur_level_mth_pp_init():
    """The level part of the *Überschussrente* last paid, a month: float64 [point].

    0 where none was paid before the valuation date.
    """
    return model_point_table()["annuity_sur_level_mth_pp_init"].to_numpy(dtype="float64")


def annuity_sur_dyn_mth_pp_init():
    """The growing part of the *Überschussrente* last paid, a month: float64 [point].

    0 where none was paid before the valuation date.
    """
    return model_point_table()["annuity_sur_dyn_mth_pp_init"].to_numpy(dtype="float64")


def pols_annuity_init():
    """The annuities a running *Rentengarantiezeit* pays: float64 [point].

    A count of its own, never below ``policy_count``: an instalment of the window is due
    whether the annuitant is alive or not.  0 where no guarantee runs.
    """
    return model_point_table()["pols_annuity_init"].to_numpy(dtype="float64")


def charge_no():
    """The number of every point's charge set, its place in the file: int64 [point].

    A ``charge_id`` *charge_table.csv* lacks is refused, naming every point in its
    *Aufschubzeit* that carries it; no charge follows it.
    """
    table, ids = model_point_table(), charge_table().index.tolist()
    waiting = table["duration_mth"] < 12 * table["aufschub_y"]
    bad = table.index[waiting & ~table["charge_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{charge_file} has no charge set for the charge_id of point_id "
                         f"{bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["charge_id"].map(numbers).fillna(0).to_numpy(dtype="int64")


def alpha_rate():
    """The acquisition charge of each charge set, a share of the *Beitragssumme*: float64
    [charge set]."""
    return charge_table()["alpha_rate"].to_numpy(dtype="float64")


def alpha_spread_years():
    """The policy years § 169 Abs. 3 VVG spreads that charge over: int64 [charge set]."""
    return charge_table()["alpha_spread_years"].to_numpy(dtype="int64")


def beta_rate():
    """The premium charge of each charge set, a share of the premium: float64 [charge
    set]."""
    return charge_table()["beta_rate"].to_numpy(dtype="float64")


def gamma_rate():
    """The yearly charge on the *Deckungskapital* while premiums are paid: float64 [charge
    set]."""
    return charge_table()["gamma_rate"].to_numpy(dtype="float64")


def gamma_pup_rate():
    """The yearly charge on the *Deckungskapital* of a *beitragsfrei* contract: float64
    [charge set]."""
    return charge_table()["gamma_pup_rate"].to_numpy(dtype="float64")


def stornoabzug_rate():
    """The *Stornoabzug* of each charge set, a share of both accounts: float64 [charge
    set]."""
    return charge_table()["stornoabzug_rate"].to_numpy(dtype="float64")


def min_annuity_mth():
    """The *Mindestversicherungsleistung* of each charge set, a monthly annuity: float64
    [charge set]."""
    return charge_table()["min_annuity_mth"].to_numpy(dtype="float64")


def rentenfaktor_no():
    """The number of every point's *Rentenfaktor* scenario, its place in the file: int64
    [point].

    An ``rf_scenario_id`` *rentenfaktor_table.csv* lacks is refused, naming every point in
    its *Aufschubzeit* that carries it; an annuity in payment has been struck.
    """
    table, ids = (model_point_table(),
                  rentenfaktor_table()["rf_scenario_id"].unique().tolist())
    waiting = table["duration_mth"] < 12 * table["aufschub_y"]
    bad = table.index[waiting & ~table["rf_scenario_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{rentenfaktor_file} has no scenario for the rf_scenario_id of "
                         f"point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["rf_scenario_id"].map(numbers).fillna(0).to_numpy(dtype="int64")


def rentenfaktor_array():
    """The *aktuelle Rentenfaktoren* by scenario and age: float64 [scenario, age].

    Padded with NaN outside a scenario's ages, which no formula reads.
    """
    table = rentenfaktor_table()
    ids = table["rf_scenario_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    out = np.full((len(ids), int(table["age"].max()) + 1), np.nan)   # noqa: F821
    out[table["rf_scenario_id"].map(numbers).to_numpy(dtype="int64"),
        table["age"].to_numpy(dtype="int64")] = table["annuity_rate_curr"].to_numpy(
            dtype="float64")
    return out


def rentenfaktor_age_first():
    """The first age each *Rentenfaktor* scenario gives a factor for: int64 [scenario]."""
    table = rentenfaktor_table()
    return table.groupby("rf_scenario_id", sort=False)["age"].min().to_numpy(dtype="int64")


def rentenfaktor_age_last():
    """The last age each *Rentenfaktor* scenario gives a factor for: int64 [scenario]."""
    table = rentenfaktor_table()
    return table.groupby("rf_scenario_id", sort=False)["age"].max().to_numpy(dtype="int64")


def decl_scenario_no():
    """The number of every point's declaration scenario, its place in the file: int64
    [point].

    A ``decl_scenario_id`` *decl_rate_table.csv* lacks is refused, naming every point in its
    *Aufschubzeit* that carries it; the two accounts are gone after it.
    """
    table, ids = model_point_table(), decl_rate_table()["scenario_id"].unique().tolist()
    waiting = table["duration_mth"] < 12 * table["aufschub_y"]
    bad = table.index[waiting & ~table["decl_scenario_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{decl_rate_file} has no scenario for the decl_scenario_id of "
                         f"point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["decl_scenario_id"].map(numbers).fillna(0).to_numpy(dtype="int64")


def decl_rate_array():
    """The declared rates by scenario and calendar year: float64 [scenario, year].

    The column is the calendar year itself, padded with NaN outside a scenario's years,
    which no formula reads.
    """
    table = decl_rate_table()
    ids = table["scenario_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    out = np.full((len(ids), int(table["calendar_year"].max()) + 1), np.nan)  # noqa: F821
    out[table["scenario_id"].map(numbers).to_numpy(dtype="int64"),
        table["calendar_year"].to_numpy(dtype="int64")] = table["decl_rate"].to_numpy(
            dtype="float64")
    return out


def decl_first_year():
    """The first calendar year each declaration scenario gives: int64 [scenario]."""
    table = decl_rate_table()
    return table.groupby("scenario_id", sort=False)["calendar_year"].min().to_numpy(
        dtype="int64")


def decl_last_year():
    """The last calendar year each declaration scenario gives: int64 [scenario]."""
    table = decl_rate_table()
    return table.groupby("scenario_id", sort=False)["calendar_year"].max().to_numpy(
        dtype="int64")


def mort_rate_array():
    """The first-order death rates of the base year: float64 [sex, age].

    Row the :func:`sex_code`, column the attained age, padded from 0 with NaN below
    :func:`mort_age_first`, which no formula reads.
    """
    table = mort_table()
    out = np.full((2, int(table["age"].max()) + 1), np.nan)          # noqa: F821
    out[(table["sex"] == "F").to_numpy(dtype="int64"),
        table["age"].to_numpy(dtype="int64")] = table["q_base"].to_numpy(dtype="float64")
    return out


def improve_rate_array():
    """The annual mortality improvement: float64 [sex, age], as :func:`mort_rate_array`."""
    table = mort_table()
    out = np.full((2, int(table["age"].max()) + 1), np.nan)          # noqa: F821
    out[(table["sex"] == "F").to_numpy(dtype="int64"),
        table["age"].to_numpy(dtype="int64")] = table["improve"].to_numpy(dtype="float64")
    return out


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].min())


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].max())


def lapse_rate_array():
    """The annual surrender rates by policy year: float64 [year], column 0 NaN."""
    table = lapse_table()
    out = np.full(len(table) + 1, np.nan)                            # noqa: F821
    out[table["duration"].to_numpy(dtype="int64")] = table["lapse_rate"].to_numpy(
        dtype="float64")
    return out


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for: an int."""
    return int(lapse_table()["duration"].max())


def param_array():
    """The scalar assumptions ``Projection`` reads by code: float64 [item].

    In this order, the codes of ``Projection``'s References: the acquisition, maintenance,
    annuity and claim expense, the expense inflation, the best-estimate loading of the
    mortality, the *Bewertungsreserven* rate, the rate, the growth and the split of the
    *Überschussrente*, and the tolerance of the checks.
    """
    table = param_table()
    items = ["expense_acq_pp", "expense_maint_pp", "expense_annuity_pp", "expense_claim_pp",
             "expense_infl", "mort_be_factor", "val_reserve_rate", "sur_ann_rate",
             "sur_ann_growth", "sur_ann_theta", "roll_fwd_tol"]
    return table.loc[items, "value"].to_numpy(dtype="float64")


def omega_age():
    """The terminal age: an int."""
    return int(param_table().at["omega_age", "value"])


def mort_base_year():
    """The calendar year *mort_table.csv*'s rates are of, before improvement: an int."""
    return int(param_table().at["mort_base_year", "value"])


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_file = "mort_table.csv"

decl_rate_file = "decl_rate_table.csv"

rentenfaktor_file = "rentenfaktor_table.csv"

charge_file = "charge_table.csv"

lapse_file = "lapse_table.csv"

freq_load_file = "freq_load_table.csv"

param_file = "param_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
