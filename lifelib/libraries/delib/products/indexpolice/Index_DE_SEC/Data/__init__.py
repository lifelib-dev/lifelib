# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The eight input CSVs are read here, **once per model**, and referenced from
:mod:`~.Index_DE_SEC.Projection` as ``data``. :mod:`~.Index_DE_SEC.Projection` is
parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized Space
reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/indexpolice/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's IOSpec
machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Index_DE_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

**Seven of the tables are Index_DE_S's.** The index paths with their Caps and Quotes, the
declared surplus, the elections, the two decrement tables and the *Ratenzahlungszuschlag*
are the files :mod:`~.Index_DE_S` reads, read here in place: one copy of each serves both
models, so an edit to one reaches both, and :mod:`~.Index_DE_S`'s ``Data`` says what each
holds, that all of it is **[std]**, and what a replacement must preserve. The model point
table is this model's own, ``model_point_table_sec.csv``; it sits beside ``Index_DE_S``'s
``model_point_table.csv``, which this model never opens. Every file but the model point
table carries a per-row ``provenance`` column.

**Three of them are read on another clock.** The rows of *index_return_table.csv*,
*index_param_table.csv* and *surplus_rate_table.csv* are keyed by a 0-based year ``t``,
which :mod:`~.Index_DE_S` reads as the policy year. Here it is the year from the valuation
date: row 0 holds the twelve months after that date, for every policy whatever its age. The
years of *election_table.csv* and *lapse_table.csv* are policy years in both models.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

=====================  ==========================  ==============================
Reference              Cells                       File
=====================  ==========================  ==============================
model_point_file       model_point_table()         model_point_table_sec.csv
index_return_file      index_return_table()        index_return_table.csv
index_param_file       index_param_table()         index_param_table.csv
surplus_rate_file      surplus_rate_table()        surplus_rate_table.csv
election_file          election_table()            election_table.csv
mort_file              mort_table()                mort_table.csv
lapse_file             lapse_table()               lapse_table.csv
freq_load_file         freq_load_table()           freq_load_table.csv
=====================  ==========================  ==============================

.. rubric:: The in-force interface

``policy_count`` and ``duration_mth`` are the two columns of ``basiclife.BasicTerm_SE``. The
first is the policies the point stands for: those still in force at the valuation date, or
those issued on it or after. The second is the policy months **begun before the valuation
date**. A policy issued on that date, or less than a month after it, is 0; one issued two
weeks before it is 1, its first premium behind it; one whose tenth anniversary it is, or
falls two weeks after it, 120, and that anniversary's premium is month 0's; one whose tenth
anniversary was two weeks before it, 121, and its next premium falls at ``t = 11``. A policy
issued ``k`` months after it is ``-k``, ``k`` at most ``future_horizon_mth``, 120 as
shipped.

Thirteen more hold what a policy in force brings with it, per policy, and are 0 or blank on
any other. Six are the policy's in whatever month of its policy year it is:

======================  ===============================================================
Column                  What a policy in force carries into the valuation date
======================  ===============================================================
av_pp_init              The *Deckungskapital* as month 0 opens: on an anniversary the
                        balance before that year's premium; inside a policy year the
                        balance after its premium and charges, before its interest
av_min_pp_init          The same balance on the § 169 Abs. 3 VVG spread of the
                        acquisition cost, which floors the surrender value
guar_locked_init        The *Höchststandsicherung* ledger: every credit made so far
prem_paid_init          The annual-mode premiums of the policy years begun before the
                        valuation date, each of them whole
freq_load_init          The *Ratenzahlungszuschlag* multiplier the policy was written
                        with, 1.05 for 5 per cent
acq_charge_pp_init      The acquisition charge struck at issue, the whole of it, which the
                        first premiums bear in equal parts
======================  ===============================================================

Seven describe the *Indexjahr* a policy is part-way through, ``duration_mth`` no multiple of
12. What it runs on was elected and declared before it began and holds to its end, whatever
has been elected or declared since:

======================  ===============================================================
Column                  What the *Indexjahr* under way carries into the valuation date
======================  ===============================================================
index_base_pp_init      The capital it participates on, the balance it opened with
elect_index_init        The share of its surplus the policyholder left to the index, 0
                        to 1
surplus_rate_init       The *Überschussanteilsatz* declared for it, its option budget
index_cap_init          Its monthly Cap
index_quote_init        Its *Partizipationsquote*
index_sum_init          The sum of its months behind month 0, ``duration_mth % 12`` of
                        them, each capped at that Cap
index_return_year_init  The index's growth over the same months, compounded, uncapped
======================  ===============================================================

A month under way on the valuation date has begun, so it is one of those behind month 0: the
last two columns hold it with its return so far, or the return expected of it. Left out, it
is in no month at all, for month 0 is the next.

``av_pp_init``, ``guar_locked_init`` and ``prem_paid_init`` are :mod:`~.Index_DE_S`'s
columns, which it reads at an anniversary. ``duration_mth`` replaces its ``dur_init``, a
number of whole policy years.

**The balances are those month 0 opens on,** and ``duration_mth`` says which those are, not
the date. At a multiple of 12 month 0 opens on an anniversary, the valuation date or a day
in the month after it. The interest and the credits of the policy year that closes there are
in the accounts and the ledger, even where they are still to be made on the valuation date,
because no month of the projection makes them; the premium of the year that opens is not,
and the seven are not read. At any other number the year's premium and charges are in the
accounts, and its interest and credits are not: the model makes them as the year ends. An
extract that has the balances from before the close gives one month fewer, 119 for 120, and
the seven with eleven months behind; the model then closes the year in month 0. The two do
not mix: at a multiple of 12 ``index_base_pp_init`` must be 0 or blank, as a base there is
that of a year no month would close. A policy less than a month before its *Rentenbeginn* is
given in the second way alone.

**A year's premium is taken whole as the year opens,** whatever the *Zahlweise*, as in
:mod:`~.Index_DE_S`. The instalments of the year under way that are still to be paid are in
``prem_paid_init`` and in the accounts, and in no month of the projection.

**A column is asked for where a cash flow reads it.** The seven are read part-way through a
policy year after the first, whose base is 0: the base and the election always, the declared
rate where some of the surplus is left to the *sichere Verzinsung*, the Cap and the sum
where the Cap pays the rest, the Quote and the growth where the Quote does.
``av_min_pp_init`` is read until the final policy year, in which nobody surrenders;
``freq_load_init``, and ``prem_gross_pp`` itself, until the last premium has fallen due;
``acq_charge_pp_init`` until the fifth has, or the last of fewer; ``prem_paid_init`` where
the policy has a *Garantieniveau* or a floor under its death benefit; and the other two on
every policy in force. Elsewhere on a policy in force a column may be blank, or hold what
the administration system holds: no cash flow reads it, and it is handed on as given, a
blank as 0, to ``Projection.result_index``, which prints the amounts of both designs. The
one exception is the base at a multiple of 12, above.

**A contract may have changed since issue**, and is given as it stands. ``prem_gross_pp`` is
the premium still to fall due, and ``prem_paid_init`` what has been paid, at the premiums
there were, a *Zuzahlung* among them; the *Beitragssumme* is the two together
(``Projection.prem_sum``). ``prem_term_y`` is the number of premiums counted from issue, so
a policy made paid-up has as many as it has paid. The acquisition charge stays what it was
struck at; but the premiums that bear it bear equal parts of the column, so where the paying
term was cut to fewer than five years it is the instalment still charged times their number.
Where part was withdrawn, the accounts, the base, the ledger and ``prem_paid_init`` are what
that left.

**What is not the policy's own.** The charges on the premium and on the account, the number
of premiums the acquisition charge is spread over, the *Stornoabzug* and the *Rentenfaktor*
are References of ``Projection``, the one tariff of every point, as in
:mod:`~.Index_DE_S`. A book written on two tariffs runs as two.

.. rubric:: What is checked

Each reader checks the file it reads, over the whole of it at once, and the first rule that
fails raises ``ValueError``, naming the file and every point, line or key at fault: a
missing column, a repeated key, a value that is not a number or lies outside its range, as
2.5 for 2.5 per cent does, a path whose years leave a gap, an opening state that contradicts
itself. ``Index_DE_S`` met most of these only when a projection reached them, and read some
without a word. Whether a point is still before its *Rentenbeginn* at the valuation date,
whether the contract issues it, and whether a policy in force lacks an acquisition charge
its tariff has, are rules of the product rather than of the table, and
``Projection.proj_len`` checks them.

.. rubric:: The vectors

The readers return what the files hold, and no :mod:`~.Index_DE_SEC.Projection` cell but
``model_point``, a reporting cell, reads them. The others read the arrays below instead, one
element at a time, a model point's attribute being the element at its position,
``data.entry_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or float64,
which compiles to a typed memoryview, never one of bools, objects or text.

Text the projection needs is decoded here, into the number it selects: the sex into the row
of the mortality table, the *Zahlweise* into its surcharge, the payoff design and the
*Kapitalwahlrecht* into a 1 or a 0, an index and an election into the number of its path. A
table keyed by more than a number becomes an array indexed by integers from 0, so that the
index **is** the attained age, the 0-based year, or the month from the valuation date:

==========================  =======  ================  ================================
Cells                       dtype    Shape             From
==========================  =======  ================  ================================
point_id()                  int64    [point]           the table's index
policy_count()              float64  [point]           ``policy_count``
duration_mth()              int64    [point]           ``duration_mth``
entry_age()                 int64    [point]           ``entry_age``
ann_start_age()             int64    [point]           ``ann_start_age``
sex_code()                  int64    [point]           ``sex``: M 0, F 1
prem_gross_pp()             float64  [point]           ``prem_gross_pp``
prem_term_y()               int64    [point]           ``prem_term_y``
freq_load()                 float64  [point]           ``prem_freq``, joined
av_pp_init()                float64  [point]           its column
av_min_pp_init()            float64  [point]           its column
guar_locked_init()          float64  [point]           its column
prem_paid_init()            float64  [point]           its column
freq_load_init()            float64  [point]           its column
acq_charge_pp_init()        float64  [point]           its column
index_base_pp_init()        float64  [point]           its column
elect_index_init()          float64  [point]           its column
surplus_rate_init()         float64  [point]           its column
index_cap_init()            float64  [point]           its column
index_quote_init()          float64  [point]           its column
index_sum_init()            float64  [point]           its column
index_return_year_init()    float64  [point]           its column
guar_level()                float64  [point]           ``guar_level``
guar_rate()                 float64  [point]           ``guar_rate``
death_min_rate()            float64  [point]           ``death_min_rate``
surr_charge_on()            int64    [point]           ``surr_charge_on``
is_quote()                  int64    [point]           ``payoff_form``, 1 or 0
is_annuity()                int64    [point]           ``ann_option``, 1 or 0
index_no()                  int64    [point]           ``index_id``, numbered
index_return_array()        float64  [path, month]     *index_return_table.csv*
index_last_mth()            int64    [path]            *index_return_table.csv*
index_cap_array()           float64  [path, year]      *index_param_table.csv*
index_quote_array()         float64  [path, year]      *index_param_table.csv*
index_param_last_year()     int64    [path]            *index_param_table.csv*
surplus_rate_array()        float64  [year]            *surplus_rate_table.csv*
surplus_last_year()         int      scalar            *surplus_rate_table.csv*
elect_no()                  int64    [point]           ``elect_id``, numbered
election_array()            float64  [election, year]  *election_table.csv*
election_last_year()        int64    [election]        *election_table.csv*
mort_table_array()          float64  [sex, age]        *mort_table.csv*
mort_age_first()            int      scalar            *mort_table.csv*
mort_age_last()             int      scalar            *mort_table.csv*
lapse_rate_array()          float64  [year]            *lapse_table.csv*
lapse_last_year()           int      scalar            *lapse_table.csv*
==========================  =======  ================  ================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Index_DE_SEC.Projection`: the compiler types an array cell as a memoryview only once
it has seen that every use of it is an element read, so an array derived here from another
reads the table instead. The padding holds NaN, which no formula reads: the one
:mod:`~.Index_DE_SEC.Projection` cell that reads a table refuses an age, a year or a month
outside it, naming the point.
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

    Indexed by ``point_id``.  Fifteen columns are the in-force interface (the Space
    docstring); the rest are ``Index_DE_S``'s, but ``dur_init``, which ``duration_mth``
    replaces, and ``row_kind``, ``source_policy_id`` and ``source_mth``, which record where
    the generator took each shipped row from and which no formula reads.

    The checks run over the whole table at once, in this order, and the first that fails
    raises ``ValueError``, naming the column or every point it fails on:

    1. ``future_horizon_mth`` is a whole number of months, 0 or more;
    2. every column a formula reads is present;
    3. every number is one its column can hold, whole where it is a count of months or
       years, below ``2**53`` in size, and finite;
    4. no ``point_id`` appears twice;
    5. the premium, and each opening column, holds a number its rule admits on every policy
       whose cash flows read it, and a number or nothing on any other;
    6. a policy not in force brings no opening state, one in its first policy year no base
       and no credit, and one at a multiple of 12 months no base, unless it is past its
       *Rentenbeginn*, which ``Projection.proj_len`` refuses;
    7. ``prem_term_y`` is at most the years to *Rentenbeginn*;
    8. what a policy brings can be true together:

       * its account holds every credit of its ledger;
       * it holds the base of the *Indexjahr*, less that year's charges: 5 per cent at the
         most, and in the years that bear the acquisition charge a part of that, which a
         premium since cut may not cover;
       * the shadow account is at most half as much again as the account and the acquisition
         charge together, more than any spread of that charge makes, unless the charge is
         left out once no premium bears it;
       * that charge is no more than the first five premiums, those paid and those still to
         fall due, where the premiums paid are asked for;
       * capped months sum to no more than the Cap for each.

       A number within 1 per cent passes, as one rounded to the cent, or to a few decimals,
       must;
    9. no amount is far from what it must agree with, with room for what a contract may have
       been through, a raise or a withdrawal:

       * the account is at most half as much again as the premiums paid and the ledger
         together, with interest at ``guar_rate`` for the policy years closed: the first
         few instalments of a policy do not pass for its year's premium;
       * the premium to come is at most ten times a year's average of those paid: the
         premiums of a longer term do not pass for one year's;
       * an acquisition charge is 0, or a thousandth of that premium or more: a rate, 0.025,
         does not pass for the amount.

       The first two are asked where the premiums paid are.

    The premium, or an opening column, that no cash flow of its point reads is returned as
    given, and as 0 where it is blank.
    """
    name = model_point_file                                          # noqa: F821
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < float("inf") and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or "
                         f"more, not {float(horizon)}")
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    above_0, big, inf = 5e-324, 2.0 ** 53 - 1, float("inf")
    numbers = (
        ("point_id", -big, big, True, "a whole number"),
        ("policy_count", 0.0, inf, False, "a number, 0 or more"),
        ("duration_mth", -float(horizon), big, True,
         f"a whole number of months, {-int(horizon)} or more"),
        ("entry_age", 0.0, big, True, "a whole number of years, 0 or more"),
        ("ann_start_age", 0.0, big, True, "a whole number of years, 0 or more"),
        ("prem_term_y", 1.0, big, True, "a whole number of years, 1 or more"),
        ("guar_level", 0.0, 1.0, False, "a number from 0 to 1"),
        ("guar_rate", 0.0, 0.1, False, "a number from 0 to 0.1"),
        ("death_min_rate", 0.0, 2.0, False, "a number from 0 to 2"),
        ("surr_charge_on", 0.0, 1.0, True, "0 or 1"),
    )
    state = ("av_pp_init", "av_min_pp_init", "guar_locked_init", "prem_paid_init",
             "freq_load_init", "acq_charge_pp_init", "index_base_pp_init",
             "elect_index_init", "surplus_rate_init", "index_cap_init", "index_quote_init",
             "index_sum_init", "index_return_year_init")
    amounts = ("prem_gross_pp", *state)
    labels = ("policy_id", "sex", "prem_form", "prem_freq", "payoff_form", "index_id",
              "elect_id", "ann_option")
    for column in [rule[0] for rule in numbers] + list(amounts) + list(labels):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    values = {}
    for column, least, most, whole, rule in numbers:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        ok = (v >= least) & (v <= most) & (v < inf)
        if whole:
            ok = ok & (v % 1 == 0)
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not at point_id "
                             f"{bad}")
        values[column] = v
    repeated = table.loc[values["point_id"].duplicated(), "point_id"].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")

    mth, term = values["duration_mth"], values["prem_term_y"]
    years = values["ann_start_age"] - values["entry_age"]
    held, behind, fallen = mth > 0, mth % 12, -(-mth // 12)
    later = held & (mth > 12) & (behind > 0)
    due, bears = fallen < term, held & (fallen < term.clip(upper=5))
    bore_last = later & (mth // 12 < term.clip(upper=5)) & ~bears
    floored = held & (mth < 12 * (years - 1))
    promised = held & ((values["guar_level"] > 0) | (values["death_min_rate"] > 0))
    share = pd.to_numeric(table["elect_index_init"], errors="coerce")  # noqa: F821
    quote = table["payoff_form"] == "quote"
    by_cap, by_quote = later & ~quote & ~(share <= 0), later & quote & ~(share <= 0)
    opening = (
        (amounts[0], above_0, inf, due,
         "a number above 0 while a premium is still to fall due"),
        (state[0], above_0, inf, held, "a number above 0 on a policy in force"),
        (state[1], above_0, inf, floored,
         "a number above 0 on a policy in force before its final policy year"),
        (state[2], 0.0, inf, held, "a number, 0 or more, on a policy in force"),
        (state[3], above_0, inf, promised,
         "a number above 0 on a policy in force with a guar_level or a death_min_rate"),
        (state[4], 1.0, 2.0, held & due,
         "a number from 1 to 2 while a premium is still to fall due"),
        (state[5], 0.0, inf, bears,
         "a number, 0 or more, while one of the first five premiums is still to fall due"),
        (state[6], above_0, inf, later,
         "a number above 0 part-way through a policy year after the first"),
        (state[7], 0.0, 1.0, later,
         "a number from 0 to 1 part-way through a policy year after the first"),
        (state[8], 0.0, 0.2, later & ~(share >= 1),
         "a number from 0 to 0.2 part-way through a policy year with a sichere Verzinsung"),
        (state[9], above_0, 1.0, by_cap,
         "a number above 0 and at most 1 part-way through an Indexjahr its Cap pays"),
        (state[10], above_0, 10.0, by_quote,
         "a number above 0 and at most 10 part-way through an Indexjahr its Quote pays"),
        (state[11], -1.0, 1.0, by_cap,
         "a number from -1 to 1 part-way through an Indexjahr its Cap pays"),
        (state[12], -1.0, 1.0, by_quote,
         "a number from -1 to 1 part-way through an Indexjahr its Quote pays"),
    )
    nothing = {}
    for column, least, most, read, rule in opening:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        blank = table[column].isna()
        ok = (v >= least) & (v <= most) & (v < inf)
        for wrong, must in ((read & ~ok, rule),
                            (~(v.abs() < inf) & ~blank, "a number, or blank")):
            bad = table.loc[wrong, "point_id"].tolist()
            if bad:
                raise ValueError(f"{name}: {column} must be {must}; it is not at point_id "
                                 f"{bad}")
        nothing[column] = blank | (v == 0)
        values[column] = v.where(~blank, 0.0).astype("float64")
    rules = [(held | nothing[column],
              f"{column} must be 0 on a policy not in force, duration_mth 0 or less")
             for column in state]
    rules += [(~held | (mth >= 12) | nothing[column],
               f"{column} must be 0 in the first policy year")
              for column in ("guar_locked_init", "index_base_pp_init")]
    rules += [(~held | (behind > 0) | (mth >= 12 * years) | nothing["index_base_pp_init"],
               "index_base_pp_init must be 0 where duration_mth is a multiple of 12 (give "
               "the balances after the close of its Indexjahr, or those before it with "
               "duration_mth one month fewer)")]
    account, struck = 1.01 * values["av_pp_init"], values["acq_charge_pp_init"]
    charge, unsaid = struck.where(bears, 0.0), ~bears & nothing["acq_charge_pp_init"]
    paid, premium = values["prem_paid_init"], values["prem_gross_pp"]
    five = paid + (term.clip(upper=5) - fallen) * premium
    grown = (paid + values["guar_locked_init"]) * (1 + values["guar_rate"]) ** (mth // 12)
    rules += [
        (term <= years, "prem_term_y must be at most ann_start_age less entry_age"),
        (~held | (values["guar_locked_init"] <= account),
         "guar_locked_init must be at most av_pp_init, which holds every credit"),
        (~floored | unsaid
         | (values["av_min_pp_init"] <= 1.5 * (values["av_pp_init"] + struck)),
         "av_min_pp_init must be at most half as much again as av_pp_init and "
         "acq_charge_pp_init together"),
        (~(bears & promised) | (charge <= 1.01 * five),
         "acq_charge_pp_init must be at most the first five premiums, those paid and those "
         "still to fall due"),
        (~later | bore_last | (0.95 * values["index_base_pp_init"] <= account + charge),
         "index_base_pp_init must be at most av_pp_init, which holds it"),
        (~by_cap | (values["index_sum_init"]
                    <= 1.01 * behind * values["index_cap_init"]),
         "index_sum_init must be at most index_cap_init for each month of the Indexjahr "
         "behind month 0"),
        (~promised | (values["av_pp_init"] <= 1.5 * grown),
         "av_pp_init must be at most half as much again as prem_paid_init and "
         "guar_locked_init together, with interest at guar_rate"),
        (~(promised & due) | (premium * fallen <= 10 * paid),
         "prem_gross_pp must be at most ten times a year's average of prem_paid_init"),
        ((charge == 0) | (charge >= 0.001 * premium),
         "acq_charge_pp_init must be 0, or a thousandth of prem_gross_pp or more"),
    ]
    for ok, rule in rules:
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not at point_id {bad}")
    return table.assign(**{column: values[column] for column in amounts}).set_index(
        "point_id")


def index_return_table():
    """The twelve monthly index returns of each year, from *index_return_table.csv*,
    checked.

    ``Index_DE_S``'s file: a row per index and 0-based year ``t``, the value columns ``m01``
    to ``m12``, decimals.  **Its years count from the valuation date here**: row ``t = 0``
    holds the twelve months after it, whatever month of its *Indexjahr* a policy is in.
    All three shipped paths are **[std]**.

    Refused, naming the lines or the index: a missing column, a blank ``index_id``, a return
    that is not a number from -1 to 1, and an index whose years do not run from 0 without a
    gap or a repeat.
    """
    name = index_return_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    months = [f"m{m:02d}" for m in range(1, 13)]
    for column in ["index_id", "t"] + months:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    bad = (table.index[table["index_id"].isna()] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: index_id must not be blank; it is on line {bad}")
    returns = {}
    for column in months:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = (table.index[~((v >= -1) & (v <= 1))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from -1 to 1; it is not "
                             f"on line {bad}")
        returns[column] = v.astype("float64")
    table = table.assign(**returns)
    year = pd.to_numeric(table["t"], errors="coerce")                # noqa: F821
    place = table.assign(t=year).sort_values("t").groupby("index_id").cumcount()
    gaps = table.loc[place.reindex(table.index) != year, "index_id"].unique().tolist()
    if gaps:
        raise ValueError(f"{name}: the years t of index {gaps[0]} must run from 0 without "
                         f"a gap or a repeat")
    return table.assign(t=year.astype("int64"))


def index_param_table():
    """The monthly Cap and the *Partizipationsquote* by index and year, from
    *index_param_table.csv*, checked.

    ``Index_DE_S``'s file, both **[std]**: ``cap`` is the ceiling on each month's return and
    ``quote`` the fraction of the year's compounded movement.  **Its years count from the
    valuation date here**: the insurer declares them for a date, and every *Indexjahr* that
    begins in the twelve months after the valuation date runs on row ``t = 0``.

    Refused, naming the lines or the index: a missing column, a blank ``index_id``, a Cap
    that is not a number above 0 and at most 1, a Quote that is not one above 0 and at most
    10, and an index whose years do not run from 0 without a gap or a repeat.
    """
    name = index_param_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("index_id", "t", "cap", "quote"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    cap = pd.to_numeric(table["cap"], errors="coerce")               # noqa: F821
    quote = pd.to_numeric(table["quote"], errors="coerce")           # noqa: F821
    for ok, rule in (
            (table["index_id"].notna(), "index_id must not be blank; it is"),
            ((cap > 0) & (cap <= 1),
             "cap must be a number above 0 and at most 1; it is not"),
            ((quote > 0) & (quote <= 10),
             "quote must be a number above 0 and at most 10; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    year = pd.to_numeric(table["t"], errors="coerce")                # noqa: F821
    place = table.assign(t=year).sort_values("t").groupby("index_id").cumcount()
    gaps = table.loc[place.reindex(table.index) != year, "index_id"].unique().tolist()
    if gaps:
        raise ValueError(f"{name}: the years t of index {gaps[0]} must run from 0 without "
                         f"a gap or a repeat")
    return table.assign(t=year.astype("int64"), cap=cap.astype("float64"),
                        quote=quote.astype("float64"))


def surplus_rate_table():
    """The declared *Überschussanteilsatz* by year, from *surplus_rate_table.csv*, checked.

    ``Index_DE_S``'s file, **[std]**: the rate that is the option budget.  **Its years count
    from the valuation date here**, as the Caps' do: two policies whose *Indexjahre* begin
    in the same twelve months are granted one declaration, whatever their ages.  Refused,
    naming the lines: a missing column, a rate that is not a number from 0 to 0.2, such as
    2.5 for 2.5 per cent, and years that do not run from 0 without a gap or a repeat.
    """
    name = surplus_rate_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("t", "surplus_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    year = pd.to_numeric(table["t"], errors="coerce")                # noqa: F821
    rate = pd.to_numeric(table["surplus_rate"], errors="coerce")     # noqa: F821
    bad = (table.index[~((rate >= 0) & (rate <= 0.2))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: surplus_rate must be a number from 0 to 0.2; it is not "
                         f"on line {bad}")
    if sorted(year.tolist()) != list(range(len(table))):
        raise ValueError(f"{name}: the years t must run from 0 without a gap or a repeat")
    return table.assign(t=year.astype("int64"), surplus_rate=rate.astype("float64"))


def election_table():
    """The *Wahlrecht* paths by **0-based** policy year, from *election_table.csv*, checked.

    ``Index_DE_S``'s file: ``w`` is the fraction of the policy year's declared surplus
    elected to the *Indexbeteiligung*, the rest being credited as *sichere Verzinsung*.  The
    path is the policyholder's own, so its years are policy years here too.  The election
    for a year is made before it begins: a policy part-way through one brings it,
    ``elect_index_init``, and reads the path from the next on.

    Refused, naming the lines or the election: a missing column, a blank ``elect_id``, a
    share that is not a number from 0 to 1, and an election whose years do not run from 0
    without a gap or a repeat.
    """
    name = election_file                                             # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("elect_id", "t", "w"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    share = pd.to_numeric(table["w"], errors="coerce")               # noqa: F821
    for ok, rule in (
            (table["elect_id"].notna(), "elect_id must not be blank; it is"),
            ((share >= 0) & (share <= 1), "w must be a number from 0 to 1; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    year = pd.to_numeric(table["t"], errors="coerce")                # noqa: F821
    place = table.assign(t=year).sort_values("t").groupby("elect_id").cumcount()
    gaps = table.loc[place.reindex(table.index) != year, "elect_id"].unique().tolist()
    if gaps:
        raise ValueError(f"{name}: the policy years t of election {gaps[0]} must run from "
                         f"0 without a gap or a repeat")
    return table.assign(t=year.astype("int64"), w=share.astype("float64"))


def mort_table():
    """The annual death rates by sex and attained age, from *mort_table.csv*, checked.

    ``Index_DE_S``'s table, a **[std]** Gompertz proxy standing in for DAV 2008 T, which is
    proprietary and is cited by name rather than shipped.  Refused, naming the lines, the
    header line 1: a missing column, a sex other than M or F, an age that is not a whole
    number from 0 to 150, a rate that is not a number from 0 to 1; and, naming the sex, ages
    that do not run over the file's whole range without a gap or a repeat.
    """
    name = mort_file                                                 # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("sex", "age", "qx"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["qx"], errors="coerce")               # noqa: F821
    for ok, rule in (
            (table["sex"].isin(("M", "F")), "sex must be M or F; it is not"),
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150; it is not"),
            ((rate >= 0) & (rate <= 1), "qx must be a number from 0 to 1; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    table = table.assign(age=age.astype("int64"), qx=rate.astype("float64"))
    ages = list(range(int(age.min()), int(age.max()) + 1))
    for sex in ("M", "F"):
        if sorted(table.loc[table["sex"] == sex, "age"].tolist()) != ages:
            raise ValueError(f"{name}: the ages of sex {sex} must run from {ages[0]} to "
                             f"{ages[-1]} without a gap or a repeat")
    return table


def lapse_table():
    """The surrender rates by **0-based** policy year, from *lapse_table.csv*, checked.

    ``Index_DE_S``'s file, entirely **[std]**, with its step at ``t = 11``, the twelfth
    policy year, where the tax threshold of § 20 Abs. 1 Nr. 6 EStG falls.  Refused: a
    missing column, a rate that is not a number from 0 to 1, naming the lines, and policy
    years that do not run from 0 without a gap or a repeat.  The final policy year's zero is
    ``Projection.lapse_rate``'s, not the table's.
    """
    name = lapse_file                                                # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("t", "lapse_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    year = pd.to_numeric(table["t"], errors="coerce")                # noqa: F821
    rate = pd.to_numeric(table["lapse_rate"], errors="coerce")       # noqa: F821
    bad = (table.index[~((rate >= 0) & (rate <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    if sorted(year.tolist()) != list(range(len(table))):
        raise ValueError(f"{name}: the policy years t must run from 0 without a gap or a "
                         f"repeat")
    return table.assign(t=year.astype("int64"), lapse_rate=rate.astype("float64"))


def freq_load_table():
    """The *Ratenzahlungszuschlag* by *Zahlweise*, from *freq_load_table.csv*, checked.

    ``Index_DE_S``'s file, indexed by ``prem_freq``: today's tariff, a multiplier of the
    annual-mode premium, which prices the policies issued from the valuation date on.
    Refused, naming the *Zahlweise*: a missing column, a repeated one, and a multiplier that
    is not a number from 1 to 2, a surcharge of 0 to 100 %.
    """
    name = freq_load_file                                            # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("prem_freq", "freq_load"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    load = pd.to_numeric(table["freq_load"], errors="coerce")        # noqa: F821
    for ok, rule in (
            (~table["prem_freq"].duplicated(), "prem_freq must appear once; it does not"),
            ((load >= 1) & (load <= 2),
             "freq_load must be a number from 1 to 2; it is not")):
        bad = table.loc[~ok, "prem_freq"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule} at prem_freq {bad}")
    return table.assign(freq_load=load.astype("float64")).set_index("prem_freq")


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


def entry_age():
    """The *Eintrittsalter* of every model point: int64 [point]."""
    return model_point_table()["entry_age"].to_numpy(dtype="int64")


def ann_start_age():
    """The age at *Rentenbeginn* of every model point: int64 [point]."""
    return model_point_table()["ann_start_age"].to_numpy(dtype="int64")


def sex_code():
    """Every point's ``sex``, M 0 and F 1, the rows of :func:`mort_table_array`: int64
    [point].

    Any other is refused, naming every point that carries it.
    """
    table = model_point_table()
    codes = {"M": 0, "F": 1}
    bad = table.index[~table["sex"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: sex must be M or F; it is not at point_id "
                         f"{bad}")
    return table["sex"].map(codes).to_numpy(dtype="int64")


def prem_gross_pp():
    """The annual-mode premium of every model point, as it still falls due, or its single
    premium: float64 [point]."""
    return model_point_table()["prem_gross_pp"].to_numpy(dtype="float64")


def prem_term_y():
    """The *Beitragszahlungsdauer* of every model point in years: int64 [point].

    ``prem_form`` is checked with it: ``level``, or ``single``, whose paying term is the one
    year the *Einmalbeitrag* is paid in.  Any other form, and a ``single`` point with
    another paying term, is refused, naming every such point.
    """
    table = model_point_table()
    bad = table.index[~table["prem_form"].isin(("level", "single"))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: prem_form must be level or single; it is "
                         f"not at point_id {bad}")
    bad = table.index[(table["prem_form"] == "single")
                      & (table["prem_term_y"] != 1)].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: prem_term_y must be 1 on a single point; it "
                         f"is not at point_id {bad}")
    return table["prem_term_y"].to_numpy(dtype="int64")


def freq_load():
    """The *Ratenzahlungszuschlag* of today's tariff at every point's *Zahlweise*: float64
    [point].

    ``prem_freq`` joined to *freq_load_table.csv*.  One the table lacks is refused, naming
    every point that carries it, but on a policy in force, which pays the surcharge it was
    written at: its element is NaN there, which no formula reads.
    """
    table, freq = model_point_table(), freq_load_table()
    bad = table.index[(table["duration_mth"] <= 0)
                      & ~table["prem_freq"].isin(freq.index)].tolist()
    if bad:
        raise ValueError(f"{freq_load_file} has no row for the prem_freq of point_id "
                         f"{bad}")
    return table["prem_freq"].map(freq["freq_load"]).to_numpy(dtype="float64")


def av_pp_init():
    """The *Deckungskapital* of a policy in force: float64 [point]; 0 on any other.

    As month 0 opens: on an anniversary the balance before the year's premium, inside a
    policy year the balance after its premium and charges.
    """
    return model_point_table()["av_pp_init"].to_numpy(dtype="float64")


def av_min_pp_init():
    """The same balance on the five-year spread of the acquisition cost: float64 [point]; 0
    on a policy not in force."""
    return model_point_table()["av_min_pp_init"].to_numpy(dtype="float64")


def guar_locked_init():
    """The credits locked in before the valuation date: float64 [point]; 0 on a policy not
    in force."""
    return model_point_table()["guar_locked_init"].to_numpy(dtype="float64")


def prem_paid_init():
    """The annual-mode premiums of the policy years begun before the valuation date, each of
    them whole: float64 [point]; 0 on a policy not in force."""
    return model_point_table()["prem_paid_init"].to_numpy(dtype="float64")


def freq_load_init():
    """The *Ratenzahlungszuschlag* multiplier a policy in force was written with: float64
    [point]; 0 on any other."""
    return model_point_table()["freq_load_init"].to_numpy(dtype="float64")


def acq_charge_pp_init():
    """The acquisition charge a policy in force was written with, the whole of it: float64
    [point]; 0 on any other."""
    return model_point_table()["acq_charge_pp_init"].to_numpy(dtype="float64")


def index_base_pp_init():
    """The base of the *Indexjahr* under way: float64 [point]; 0 where none is, and in the
    first policy year."""
    return model_point_table()["index_base_pp_init"].to_numpy(dtype="float64")


def elect_index_init():
    """The share of its surplus elected to the index for the *Indexjahr* under way: float64
    [point]; 0 where none is."""
    return model_point_table()["elect_index_init"].to_numpy(dtype="float64")


def surplus_rate_init():
    """The *Überschussanteilsatz* declared for the *Indexjahr* under way: float64 [point];
    0 where none is."""
    return model_point_table()["surplus_rate_init"].to_numpy(dtype="float64")


def index_cap_init():
    """The monthly Cap of the *Indexjahr* under way: float64 [point]; 0 where none is."""
    return model_point_table()["index_cap_init"].to_numpy(dtype="float64")


def index_quote_init():
    """The *Partizipationsquote* of the *Indexjahr* under way: float64 [point]; 0 where none
    is."""
    return model_point_table()["index_quote_init"].to_numpy(dtype="float64")


def index_sum_init():
    """The capped returns of its months behind month 0, summed: float64 [point]; 0 where no
    *Indexjahr* is under way."""
    return model_point_table()["index_sum_init"].to_numpy(dtype="float64")


def index_return_year_init():
    """The index's growth over the same months, compounded: float64 [point]; 0 where no
    *Indexjahr* is under way."""
    return model_point_table()["index_return_year_init"].to_numpy(dtype="float64")


def guar_level():
    """The *Garantieniveau* of every model point: float64 [point]."""
    return model_point_table()["guar_level"].to_numpy(dtype="float64")


def guar_rate():
    """The *Rechnungszins* of every model point's own cohort: float64 [point]."""
    return model_point_table()["guar_rate"].to_numpy(dtype="float64")


def death_min_rate():
    """The *Mindesttodesfallschutz* of every model point, a fraction of its
    *Beitragssumme*: float64 [point]."""
    return model_point_table()["death_min_rate"].to_numpy(dtype="float64")


def surr_charge_on():
    """Whether each model point's contract carries a *Stornoabzug*, 1 or 0: int64
    [point]."""
    return model_point_table()["surr_charge_on"].to_numpy(dtype="int64")


def is_quote():
    """Whether each model point's payoff is the Quote design, 1, or the Cap design, 0: int64
    [point].

    Any other ``payoff_form`` than ``cap`` or ``quote`` is refused, naming every point that
    carries it.  An int, not a bool: a numpy bool array compiles as a Python object, not a
    memoryview.
    """
    table = model_point_table()
    codes = {"cap": 0, "quote": 1}
    bad = table.index[~table["payoff_form"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: payoff_form must be cap or quote; it is not "
                         f"at point_id {bad}")
    return table["payoff_form"].map(codes).to_numpy(dtype="int64")


def is_annuity():
    """Whether each model point's capital is reported as an annuity, 1, or taken in cash, 0:
    int64 [point].

    Any other ``ann_option`` than ``annuity`` or ``cash`` is refused, naming every point
    that carries it.
    """
    table = model_point_table()
    codes = {"cash": 0, "annuity": 1}
    bad = table.index[~table["ann_option"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: ann_option must be annuity or cash; it is "
                         f"not at point_id {bad}")
    return table["ann_option"].map(codes).to_numpy(dtype="int64")


def index_no():
    """The number of every point's index path, its place in *index_return_table.csv*: int64
    [point].

    An ``index_id`` that file lacks, or that *index_param_table.csv* does, is refused,
    naming the file and every point that carries it.
    """
    table, ids = model_point_table(), index_return_table()["index_id"].unique().tolist()
    bad = table.index[~table["index_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{index_return_file} has no path for the index_id of point_id "
                         f"{bad}")
    bad = table.index[~table["index_id"].isin(index_param_table()["index_id"])].tolist()
    if bad:
        raise ValueError(f"{index_param_file} has no Cap and Quote for the index_id of "
                         f"point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["index_id"].map(numbers).to_numpy(dtype="int64")


def index_return_array():
    """The monthly index returns by path and month from the valuation date: float64 [path,
    month].

    Month ``12 t + m - 1`` is the file's row ``t``, column ``m``; the months past a path's
    :func:`index_last_mth` hold NaN, which no formula reads.
    """
    table = index_return_table()
    ids = table["index_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    path = table["index_id"].map(numbers).to_numpy(dtype="int64")
    first = 12 * table["t"].to_numpy(dtype="int64")
    out = np.full((len(ids), 12 * (int(table["t"].max()) + 1)), np.nan)  # noqa: F821
    for m in range(1, 13):
        out[path, first + m - 1] = table[f"m{m:02d}"].to_numpy(dtype="float64")
    return out


def index_last_mth():
    """The last month from the valuation date each index path gives a return for: int64
    [path]."""
    table = index_return_table()
    last = table.groupby("index_id", sort=False)["t"].max()
    return (12 * last + 11).to_numpy(dtype="int64")


def index_cap_array():
    """The monthly Caps by path and year from the valuation date: float64 [path, year].

    The paths are numbered as :func:`index_no` numbers them.  A path without Caps, and the
    years past a path's :func:`index_param_last_year`, hold NaN, which no formula reads.
    """
    table, ids = index_param_table(), index_return_table()["index_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    out = np.full((len(ids), int(table["t"].max()) + 1), np.nan)     # noqa: F821
    table = table[table["index_id"].isin(ids)]
    out[table["index_id"].map(numbers).to_numpy(dtype="int64"),
        table["t"].to_numpy(dtype="int64")] = table["cap"].to_numpy(dtype="float64")
    return out


def index_quote_array():
    """The *Partizipationsquoten* by path and year from the valuation date: float64 [path,
    year], numbered and padded as :func:`index_cap_array` is."""
    table, ids = index_param_table(), index_return_table()["index_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    out = np.full((len(ids), int(table["t"].max()) + 1), np.nan)     # noqa: F821
    table = table[table["index_id"].isin(ids)]
    out[table["index_id"].map(numbers).to_numpy(dtype="int64"),
        table["t"].to_numpy(dtype="int64")] = table["quote"].to_numpy(dtype="float64")
    return out


def index_param_last_year():
    """The last year *index_param_table.csv* gives each path a Cap and a Quote for: int64
    [path]; -1 for a path it lacks, which :func:`index_no` refuses."""
    ids = index_return_table()["index_id"].unique().tolist()
    last = index_param_table().groupby("index_id")["t"].max()
    return last.reindex(ids).fillna(-1).to_numpy(dtype="int64")


def surplus_rate_array():
    """The declared *Überschussanteilsatz* by year from the valuation date: float64
    [year]."""
    table = surplus_rate_table()
    out = np.full(len(table), np.nan)                                # noqa: F821
    out[table["t"].to_numpy(dtype="int64")] = table["surplus_rate"].to_numpy(
        dtype="float64")
    return out


def surplus_last_year():
    """The last year *surplus_rate_table.csv* gives a rate for: an int."""
    return int(surplus_rate_table()["t"].max())


def elect_no():
    """The number of every point's election path, its place in *election_table.csv*: int64
    [point].

    An ``elect_id`` the file lacks is refused, naming every point that carries it.
    """
    table, ids = model_point_table(), election_table()["elect_id"].unique().tolist()
    bad = table.index[~table["elect_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{election_file} has no election for the elect_id of point_id "
                         f"{bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["elect_id"].map(numbers).to_numpy(dtype="int64")


def election_array():
    """The index share by election and 0-based policy year: float64 [election, year].

    The years past an election's :func:`election_last_year` hold NaN, which no formula
    reads.
    """
    table = election_table()
    ids = table["elect_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    out = np.full((len(ids), int(table["t"].max()) + 1), np.nan)     # noqa: F821
    out[table["elect_id"].map(numbers).to_numpy(dtype="int64"),
        table["t"].to_numpy(dtype="int64")] = table["w"].to_numpy(dtype="float64")
    return out


def election_last_year():
    """The last 0-based policy year of each election: int64 [election]."""
    table = election_table()
    return table.groupby("elect_id", sort=False)["t"].max().to_numpy(dtype="int64")


def mort_table_array():
    """The death rates by sex and attained age: float64 [sex, age].

    The row is :func:`sex_code`'s, and the column the attained age, padded from 0 with NaN
    below :func:`mort_age_first`, which no formula reads.
    """
    table = mort_table()
    out = np.full((2, int(table["age"].max()) + 1), np.nan)          # noqa: F821
    out[(table["sex"] == "F").to_numpy(dtype="int64"),
        table["age"].to_numpy(dtype="int64")] = table["qx"].to_numpy(dtype="float64")
    return out


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].min())


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].max())


def lapse_rate_array():
    """The annual surrender rates by 0-based policy year: float64 [year]."""
    table = lapse_table()
    out = np.full(len(table), np.nan)                                # noqa: F821
    out[table["t"].to_numpy(dtype="int64")] = table["lapse_rate"].to_numpy(dtype="float64")
    return out


def lapse_last_year():
    """The last 0-based policy year *lapse_table.csv* gives a rate for: an int."""
    return int(lapse_table()["t"].max())


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

index_return_file = "index_return_table.csv"

index_param_file = "index_param_table.csv"

surplus_rate_file = "surplus_rate_table.csv"

election_file = "election_table.csv"

mort_file = "mort_table.csv"

lapse_file = "lapse_table.csv"

freq_load_file = "freq_load_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
