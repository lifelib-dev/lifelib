# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The seven input CSVs are read here, **once per model**, and referenced from
:mod:`~.Basis_DE_SEC.Projection` as ``data``. :mod:`~.Basis_DE_SEC.Projection` is
parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized Space
reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/basisrente/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's IOSpec
machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Basis_DE_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

**Six of the tables are Basis_DE_S's.** The mortality, surplus, *Rentenfaktor*, charge,
behaviour and option tables are the files :mod:`~.Basis_DE_S` reads, read here in place: one
copy of each serves both models, so an edit to one reaches both, and :mod:`~.Basis_DE_S`'s
``Data`` says what each holds and what a replacement must preserve. The model point table is
this model's own, ``model_point_table_sec.csv``; it sits beside ``Basis_DE_S``'s
``model_point_table.csv``, which this model never opens. Every file but the model point
table carries a per-row ``provenance`` column.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

========================  ============================  ==========================
Reference                 Cells                         File
========================  ============================  ==========================
model_point_file          model_point_table()           model_point_table_sec.csv
mort_table_file           mort_table()                  mort_table.csv
surplus_file              surplus_table()               surplus_table.csv
rentenfaktor_file         rentenfaktor_table()          rentenfaktor_table.csv
charge_file               charge_table()                charge_table.csv
behaviour_file            behaviour_table()             behaviour_table.csv
option_file               option_table()                option_table.csv
========================  ============================  ==========================

``surplus_table.csv`` is keyed by ``t``, a year counted from the valuation date: row 0 is
today's declaration. A policy year is credited what is declared for the valuation year its
last month falls in (``Projection.decl_year``).

.. rubric:: The in-force interface

``policy_count`` and ``duration_mth`` are the two columns of ``basiclife.BasicTerm_SE``: the
policies the point stands for, those ended by a death since issue no part of them, and the
policy months **begun before the valuation date**. A policy issued on that date, or two
weeks after it, is 0; one issued two weeks before it is 1, its first premium behind it; one
whose tenth anniversary it is, 120, and so is one whose tenth anniversary is two weeks
ahead; and one whose tenth anniversary was two weeks before it, 121. A policy issued ``k``
whole months after it is ``-k``, ``k`` at most ``future_horizon_mth``, 120 as shipped. Eight
more hold what a policy in force brings with it, and are 0 on any other:

=======================  ==========================================================
Column                   What a policy in force carries into month 0
=======================  ==========================================================
pols_paidup_init         The share of the point's policies that is *beitragsfrei*,
                         from 0 to 1; 0 or 1 for a single policy, and 0 on an
                         *Einmalbeitrag* before *Rentenbeginn*
av_pp_init               The *Deckungskapital* of a premium-paying policy
av_pu_pp_init            The *Deckungskapital* of a paid-up policy, the average of
                         the block
ann_pp_init              Past *Rentenbeginn*, the annual annuity in payment to a
                         life, of the payout year month 0 falls in
pols_gtd_init            Past *Rentenbeginn*, the annuities of the point running on
                         to survivors in the *Rentengarantiezeit*: a count, on
                         the scale of ``policy_count``
beitragssumme_pp_init    The *Beitragssumme* its *Zillmerung* was struck on at
                         issue
prem_freq_load_init      The *Ratenzahlungszuschlag* multiplier the contract was
                         written with, 1.05 for 5 per cent
rf_option_factor_init    The part of the *Rentenfaktor* its options leave, 0.995 for
                         a reduction of half a per cent
=======================  ==========================================================

All of it is the state at the start of month 0, and ``duration_mth`` says which that is.
At a multiple of 12, month 0 opens a policy year: a *Deckungskapital* has the whole interest
of the year before and nothing yet of the new year's *Beitrag*, *Zuzahlung* and charges, the
share counts the policies that go *beitragsfrei* on the anniversary, and an annuity has its
uplift. Where the anniversary is up to a month ahead, these are still to be made on the
valuation date, and are in the columns all the same: no month of the projection makes them.
At any other, the valuation date is inside a policy year: a *Deckungskapital* is the balance
after the year's *Beitrag*, *Zuzahlung* and charges, with no interest credited since. The
year's *Beitrag* is in it whole, with the instalments a monthly payer has still to pay.
``Basis_DE_S``'s ``av_pp_init`` is the first of these, and its point is all paying or all
paid up; here a block may hold both, and has an account for each.

**A column is asked for where the projection turns on it.** Up to *Rentenbeginn* the share
is, the account of each kind of policy the point holds, and the option factor; the surcharge
while a *laufender Beitrag* is still to fall due; and the *Beitragssumme* while an
instalment of the *Zillmerung* is, by ``Projection.proj_len``, which knows how long it runs.
After it the annuity is, and the count of continuations while the guarantee runs. In any
other state a column may be blank, and reads as 0. The same holds of the contract's own
terms: a policy in payment needs no premium, no *Rechnungszins* and no guaranteed
*Rentenfaktor*, and one all of whose policies are paid up no premium. A number given where
none is asked for is handed on as given, and no cash flow reads it.

.. rubric:: What is checked

Each reader checks the file it reads, over the whole of it at once, and the first rule that
fails raises ``ValueError``, naming the file and every point, line or key at fault: a
missing column, a repeated key, a value that is not a number or lies outside its range, as a
rate given in per cent does, a schedule whose years leave a gap, an opening state that
contradicts itself, a guaranteed *Rentenfaktor* far from today's. ``Basis_DE_S`` met most of
these only when a projection reached them, and read some without a word.
Whether a point still has a month to project, whether the model can carry it, and whether
the *Beitragssumme* a *Zillmerung* still reads can be the contract's, are rules of the
contract rather than of the table, and ``Projection.proj_len`` checks them.

.. rubric:: The vectors

The readers return what the files hold, and no :mod:`~.Basis_DE_SEC.Projection` cell but
``model_point``, a reporting cell, reads them. The others read the arrays below instead, one
element at a time, a model point's attribute being the element at its position,
``data.entry_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or float64,
which compiles to a typed memoryview, never one of bools, objects or text.

Text the projection needs is decoded here, into the number it selects: a tariff, behaviour
or scenario id into its row, and the *Zahlweise* and the two options into the factors
``option_table.csv`` gives them, whose keys are the options as text, ``10`` and ``0.60``. A
table keyed by more than a number becomes an array indexed by integers, padded from 0, so
that the index **is** the attained age or the policy year:

=========================  =======  ================  ================================
Cells                      dtype    Shape             From
=========================  =======  ================  ================================
point_id()                 int64    [point]           the table's index
policy_count()             float64  [point]           ``policy_count``
duration_mth()             int64    [point]           ``duration_mth``
entry_age()                int64    [point]           ``entry_age``
conclusion_year()          int64    [point]           ``conclusion_year``
ret_age()                  int64    [point]           ``ret_age``
is_single()                int64    [point]           ``prem_form``, 1 or 0
prem_base_pp()             float64  [point]           ``prem_base_pp``
prem_dyn_rate()            float64  [point]           ``prem_dyn_rate``
zuzahlung_pp()             float64  [point]           ``zuzahlung_pp``
zuzahlung_end_dur()        int64    [point]           ``zuzahlung_end_dur``
gtd_rate()                 float64  [point]           ``gtd_rate``
rentenfaktor_gtd()         float64  [point]           ``rentenfaktor_gtd``
guarantee_period_y()       int64    [point]           ``guarantee_period_y``
surv_annuity_rate()        float64  [point]           ``surv_annuity_rate``
buz_prem_share()           float64  [point]           ``buz_prem_share``
pols_paidup_init()         float64  [point]           its column
av_pp_init()               float64  [point]           its column
av_pu_pp_init()            float64  [point]           its column
ann_pp_init()              float64  [point]           its column
pols_gtd_init()            float64  [point]           its column
beitragssumme_pp_init()    float64  [point]           its column
prem_freq_load_init()      float64  [point]           its column
rf_option_factor_init()    float64  [point]           its column
prem_freq_load()           float64  [point]           ``prem_mode``, joined
rf_option_factor()         float64  [point]           the two options, joined
rentenfaktor_curr()        float64  [point]           ``rf_scenario_id`` and
                                                      ``ret_age``, joined
tariff_no()                int64    [point]           ``tariff_id``, its row
zill_rate()                float64  [tariff]          *charge_table.csv*
alpha_zuz_rate()           float64  [tariff]          *charge_table.csv*
beta_prem()                float64  [tariff]          *charge_table.csv*
gamma_av()                 float64  [tariff]          *charge_table.csv*
unit_cost_pp()             float64  [tariff]          *charge_table.csv*
terminal_bonus_rate()      float64  [tariff]          *charge_table.csv*
acq_expense_pp()           float64  [tariff]          *charge_table.csv*
comm_init_rate()           float64  [tariff]          *charge_table.csv*
comm_renew_rate()          float64  [tariff]          *charge_table.csv*
maint_expense_pp()         float64  [tariff]          *charge_table.csv*
annuity_admin_pp()         float64  [tariff]          *charge_table.csv*
expense_infl()             float64  [tariff]          *charge_table.csv*
beh_no()                   int64    [point]           ``beh_table_id``, numbered
beh_last_year()            int64    [table]           *behaviour_table.csv*
bf_rate_array()            float64  [table, year]     *behaviour_table.csv*
zuz_take_up_array()        float64  [table, year]     *behaviour_table.csv*
surplus_no()               int64    [point]           ``surplus_scenario_id``,
                                                      numbered
surplus_last_year()        int64    [scenario]        *surplus_table.csv*
decl_rate_array()          float64  [scenario, t]     *surplus_table.csv*
ann_bonus_rate_array()     float64  [scenario, t]     *surplus_table.csv*
mort_age_first()           int      scalar            *mort_table.csv*
mort_age_last()            int      scalar            *mort_table.csv*
mort_qx_array()            float64  [age]             *mort_table.csv*
mort_trend_array()         float64  [age]             *mort_table.csv*
=========================  =======  ================  ================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Basis_DE_SEC.Projection`: the compiler types an array cell as a memoryview only once
it has seen that every use of it is an element read, so an array derived here from another
reads the table instead. The padding holds NaN, which no formula reads: a year past a
table's last reads the last, and an age below the mortality table's first is refused, naming
the point.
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

    Indexed by ``point_id``.  Ten columns are the in-force interface (the Space docstring);
    the rest are ``Basis_DE_S``'s, but ``duration_init`` and ``paidup_at_init``, which
    ``duration_mth`` and ``pols_paidup_init`` replace, and ``row_kind``,
    ``source_policy_id`` and ``source_mth``, which record where the generator took each
    shipped row from and which no formula reads.

    The checks run over the whole table at once, in this order, and the first that fails
    raises ``ValueError``, naming the column or every point it fails on:

    1. ``future_horizon_mth`` is a whole number of months, 0 or more;
    2. every column a formula reads is present;
    3. every number a formula reads on its point is one its column can hold, whole where
       it is a count of years or months, below ``2**53`` in size, and finite; ``ret_age`` is
       above ``entry_age``; and a policy in force brings, up to *Rentenbeginn*, an account
       other than 0 for each kind of policy its point holds, and past it an annuity above 0;
    4. no ``point_id`` appears twice;
    5. a policy not in force brings none of the eight columns of an opening state;
    6. no *Einmalbeitrag* is given as *beitragsfrei* before *Rentenbeginn*, for its policy
       still bears what is left of its *Zillmerung*, and a *beitragsfreie* one bears none;
       no policy has an annuity in payment up to *Rentenbeginn*; and none has continuations
       where no *Rentengarantiezeit* runs.

    A column its point is not asked for may be blank, and is returned as 0.  Anything else
    it holds is returned as given, so that a report that shows it shows what the file says;
    a text is NaN.  Two columns are exceptions: a ``pols_paidup_init`` past *Rentenbeginn*,
    which ``pols_paying`` reads, must be a share where one is given; and a
    ``zuzahlung_end_dur`` that no int can hold is 0.
    """
    name = model_point_file                                          # noqa: F821
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < float("inf") and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or "
                         f"more, not {float(horizon)}")
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    state = ("pols_paidup_init", "av_pp_init", "av_pu_pp_init", "ann_pp_init",
             "pols_gtd_init", "beitragssumme_pp_init", "prem_freq_load_init",
             "rf_option_factor_init")
    terms = ("point_id", "policy_count", "duration_mth", "entry_age", "ret_age",
             "guarantee_period_y", "conclusion_year", "prem_base_pp", "prem_dyn_rate",
             "zuzahlung_end_dur", "zuzahlung_pp", "buz_prem_share", "gtd_rate",
             "surv_annuity_rate", "rentenfaktor_gtd")
    labels = ("policy_id", "sex", "prem_form", "prem_mode", "tariff_id", "beh_table_id",
              "surplus_scenario_id", "rf_scenario_id")
    for column in (*terms, *state, *labels):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    given = {column: pd.to_numeric(table[column], errors="coerce")   # noqa: F821
             for column in (*terms, *state)}
    mth, years = given["duration_mth"], given["ret_age"] - given["entry_age"]
    guaranteed = mth < 12 * (years + given["guarantee_period_y"])
    every = pd.Series(True, index=table.index)                       # noqa: F821
    held, saving, waiting = mth > 0, mth < 12 * years, mth <= 12 * years
    share = given["pols_paidup_init"].where(held, 0.0)
    begun = np.ceil(mth.clip(lower=0) / 12)                          # noqa: F821
    due = waiting & ~(share >= 1) & (begun < years)
    regular = table["prem_form"] != "single"
    tops_up = due & (begun < given["zuzahlung_end_dur"])
    billed = due & (regular | ~held)
    above_0, big, inf = 5e-324, 2.0 ** 53 - 1, float("inf")
    numbers = (
        ("point_id", -big, big, True, every, "a whole number"),
        ("policy_count", 0.0, inf, False, every, "a number, 0 or more"),
        ("duration_mth", -float(horizon), big, True, every,
         f"a whole number of months, {-int(horizon)} or more"),
        ("entry_age", 0.0, big, True, every, "a whole number of years, 0 or more"),
        ("ret_age", given["entry_age"] + 1, big, True, every,
         "a whole number of years above entry_age"),
        ("guarantee_period_y", 0.0, big, True, every, "a whole number of years, 0 or more"),
        ("conclusion_year", 1900.0, 2200.0, True, every,
         "a whole number from 1900 to 2200"),
        ("pols_paidup_init", 0.0, 1.0, False,
         held & (waiting | table["pols_paidup_init"].notna()), "a number from 0 to 1"),
        ("av_pp_init", -inf, inf, False, held & waiting & (share < 1),
         "a number other than 0"),
        ("av_pu_pp_init", -inf, inf, False, held & waiting & (share > 0),
         "a number other than 0"),
        ("ann_pp_init", above_0, inf, False, held & ~waiting, "a number above 0"),
        ("pols_gtd_init", 0.0, inf, False, held & ~waiting & guaranteed,
         "a number, 0 or more"),
        # Projection.proj_len asks for it, which knows how many years a Zillmerung runs.
        ("beitragssumme_pp_init", above_0, inf, False, ~every, "a number above 0"),
        ("prem_freq_load_init", 0.5, 1.5, False, held & billed, "a number from 0.5 to 1.5"),
        ("rf_option_factor_init", 0.5, 1.0, False, held & waiting,
         "a number from 0.5 to 1"),
        ("prem_base_pp", above_0, inf, False, billed, "a number above 0"),
        ("prem_dyn_rate", 0.0, 0.2, False, billed & regular, "a number from 0 to 0.2"),
        ("zuzahlung_end_dur", 0.0, big, True, due, "a whole number of years, 0 or more"),
        ("zuzahlung_pp", 0.0, inf, False, tops_up, "a number, 0 or more"),
        ("buz_prem_share", 0.0, 1.0 - 2.0 ** -53, False, billed | tops_up,
         "a number from 0 to below 1"),
        ("gtd_rate", 0.0, 0.1, False, saving, "a number from 0 to 0.1"),
        ("surv_annuity_rate", 0.0, 1.0, False, saving, "a number from 0 to 1"),
        ("rentenfaktor_gtd", above_0, inf, False, waiting, "a number above 0"),
    )
    values = {}
    for column, least, most, whole, read, rule in numbers:
        v, fits = given[column], table[column].notna()
        if whole:
            fits = (v % 1 == 0) & (v.abs() <= big)
        ok = fits & (v >= least) & (v <= most) & (v.abs() < inf)
        if column in ("av_pp_init", "av_pu_pp_init"):
            ok = ok & (v != 0)
        bad = table.loc[read & ~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not at point_id "
                             f"{bad}")
        values[column] = v.where(fits, 0)
    repeated = table.loc[values["point_id"].duplicated(), "point_id"].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    nothing = {column: table[column].isna() | (given[column] == 0) for column in state}
    rules = [(held | nothing[column],
              f"{column} must be 0 on a policy not in force, duration_mth 0 or less")
             for column in state]
    rules += [
        (~saving | regular | nothing["pols_paidup_init"],
         "pols_paidup_init must be 0 before Rentenbeginn where prem_form is single"),
        (~held | ~waiting | nothing["ann_pp_init"],
         "ann_pp_init must be 0 up to Rentenbeginn, duration_mth 12 * (ret_age - "
         "entry_age)"),
        (~held | (~waiting & guaranteed) | nothing["pols_gtd_init"],
         "pols_gtd_init must be 0 where no Rentengarantiezeit runs")]
    for ok, rule in rules:
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not at point_id {bad}")
    return table.assign(**values).set_index("point_id")


def mort_table():
    """The first-order annual death rates and improvement trends by age, checked.

    ``Basis_DE_S``'s *mort_table.csv*, a **[std]** proxy for DAV 2004 R, which is
    proprietary and is cited by name rather than shipped: ``qx`` is the rate at the base
    calendar year ``mort_base_year``, ``trend`` the annual improvement that makes the basis
    generational.  Refused, naming the lines, the header line 1: a missing column, an age
    that is not a whole number from 0 to 150, a rate that is not a number from 0 to 1 and an
    improvement that is not one from -0.5 to 0.5; and ages that leave a gap or repeat.
    """
    name = mort_table_file                                           # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("age", "qx", "trend"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age, rate, trend = (pd.to_numeric(table[column], errors="coerce")  # noqa: F821
                        for column in ("age", "qx", "trend"))
    for ok, rule in (
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150"),
            ((rate >= 0) & (rate <= 1), "qx must be a number from 0 to 1"),
            ((trend >= -0.5) & (trend <= 0.5), "trend must be a number from -0.5 to 0.5")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    if sorted(age.tolist()) != list(range(int(age.min()), int(age.max()) + 1)):
        raise ValueError(f"{name}: the ages must run without a gap or a repeat")
    return table.assign(age=age.astype("int64"), qx=rate.astype("float64"),
                        trend=trend.astype("float64"))


def surplus_table():
    """The declared surplus path by scenario and valuation year, checked.

    ``Basis_DE_S``'s *surplus_table.csv*, a scenario and no forecast, keyed by
    ``scenario_id`` and ``t``, a year counted from the valuation date and 0 in the first:
    ``decl_rate`` is the declared *laufende Verzinsung*, the **total** credited rate
    including the *Rechnungszins*, and ``ann_bonus_rate`` the *Überschussrente* uplift.
    Refused, naming the lines or the scenario: a missing column, a blank id, a rate that is
    not a number from 0 to 0.2, and years that do not run from 0 without a gap or a repeat.
    """
    name = surplus_file                                              # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("scenario_id", "t", "decl_rate", "ann_bonus_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    year, rate, bonus = (pd.to_numeric(table[column], errors="coerce")  # noqa: F821
                         for column in ("t", "decl_rate", "ann_bonus_rate"))
    for ok, rule in (
            (table["scenario_id"].notna(), "scenario_id must be given"),
            ((rate >= 0) & (rate <= 0.2), "decl_rate must be a number from 0 to 0.2"),
            ((bonus >= 0) & (bonus <= 0.2),
             "ann_bonus_rate must be a number from 0 to 0.2")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    for scenario in table["scenario_id"].unique().tolist():
        years = year[table["scenario_id"] == scenario].tolist()
        if sorted(years) != list(range(len(years))):
            raise ValueError(f"{name}: the years t of scenario {scenario} must run from 0 "
                             f"without a gap or a repeat")
    return table.assign(t=year.astype("int64"), decl_rate=rate.astype("float64"),
                        ann_bonus_rate=bonus.astype("float64"))


def rentenfaktor_table():
    """The *aktueller Rentenfaktor* by scenario and conversion age, checked.

    ``Basis_DE_S``'s *rentenfaktor_table.csv*: ``rf_curr`` is euro of monthly annuity per
    10 000 € of capital at *Rentenbeginn*, entirely **[std]**.  Refused, naming the lines: a
    missing column, a blank ``rf_scenario_id``, an age that is not a whole number from 0 to
    150, a factor that is not a number above 0, and a scenario and age given twice.
    """
    name = rentenfaktor_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("rf_scenario_id", "age", "rf_curr"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["rf_curr"], errors="coerce")          # noqa: F821
    for ok, rule in (
            (table["rf_scenario_id"].notna(), "rf_scenario_id must be given"),
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150"),
            ((rate > 0) & (rate < float("inf")), "rf_curr must be a number above 0"),
            (~table.duplicated(["rf_scenario_id", "age"]),
             "age must be new to its scenario")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    return table.assign(age=age.astype("int64"), rf_curr=rate.astype("float64"))


def charge_table():
    """The charge, expense and commission scale by tariff, checked, in file order.

    ``Basis_DE_S``'s *charge_table.csv*, indexed by ``tariff_id``.  The first four numbers
    are deductions from the policyholder's *Deckungskapital* and so insurer **income**; from
    ``acq_expense_pp`` on they are the insurer's own **outgo**.  Refused, naming the lines:
    a missing column, a blank or repeated ``tariff_id``, a rate that is not a number from 0
    to 1, a ``gamma_av``, the one rate a year among them, that is not from 0 to 0.1, an
    ``alpha_zuz_rate`` that takes with ``beta_prem`` more than a *Zuzahlung* brings, an
    amount that is not a number, 0 or more, and an ``expense_infl`` that is not a number
    from -0.2 to 0.2.
    """
    name = charge_file                                               # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    rates = ("zill_rate", "alpha_zuz_rate", "beta_prem", "terminal_bonus_rate",
             "comm_init_rate", "comm_renew_rate")
    amounts = ("unit_cost_pp", "acq_expense_pp", "maint_expense_pp", "annuity_admin_pp")
    for column in ("tariff_id", *rates, *amounts, "gamma_av", "expense_infl"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    given = {column: pd.to_numeric(table[column], errors="coerce")   # noqa: F821
             for column in (*rates, *amounts, "gamma_av", "expense_infl")}
    rules = [(table["tariff_id"].notna(), "tariff_id must be given"),
             (~table["tariff_id"].duplicated(), "tariff_id must be new to the file")]
    rules += [((given[column] >= 0) & (given[column] <= 1),
               f"{column} must be a number from 0 to 1") for column in rates]
    rules += [((given[column] >= 0) & (given[column] < float("inf")),
               f"{column} must be a number, 0 or more") for column in amounts]
    rules += [((given["gamma_av"] >= 0) & (given["gamma_av"] <= 0.1),
               "gamma_av must be a number from 0 to 0.1"),
              ((given["expense_infl"] >= -0.2) & (given["expense_infl"] <= 0.2),
               "expense_infl must be a number from -0.2 to 0.2"),
              (given["beta_prem"] + given["alpha_zuz_rate"] <= 1,
               "alpha_zuz_rate must be at most what beta_prem leaves of a Zuzahlung")]
    for ok, rule in rules:
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    return table.assign(**{column: v.astype("float64")
                           for column, v in given.items()}).set_index("tariff_id")


def behaviour_table():
    """The two behavioural assumptions by table and **1-based** policy year, checked.

    ``Basis_DE_S``'s *behaviour_table.csv*, entirely **[std]**: ``bf_rate`` is the
    *Beitragsfreistellung* rate, the product's only behavioural exit and no lapse, and
    ``zuz_take_up`` the utilisation rate of the *Zuzahlung*; ``dur`` is the policy year.
    Refused, naming the lines or the table: a missing column, a blank id, a rate that is not
    a number from 0 to 1, and policy years that do not run from 1 without a gap or a repeat.
    """
    name = behaviour_file                                            # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("beh_table_id", "dur", "bf_rate", "zuz_take_up"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    year, rate, taken = (pd.to_numeric(table[column], errors="coerce")  # noqa: F821
                         for column in ("dur", "bf_rate", "zuz_take_up"))
    for ok, rule in (
            (table["beh_table_id"].notna(), "beh_table_id must be given"),
            ((rate >= 0) & (rate <= 1), "bf_rate must be a number from 0 to 1"),
            ((taken >= 0) & (taken <= 1), "zuz_take_up must be a number from 0 to 1")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    for table_id in table["beh_table_id"].unique().tolist():
        years = year[table["beh_table_id"] == table_id].tolist()
        if sorted(years) != list(range(1, len(years) + 1)):
            raise ValueError(f"{name}: the policy years dur of table {table_id} must run "
                             f"from 1 without a gap or a repeat")
    return table.assign(dur=year.astype("int64"), bf_rate=rate.astype("float64"),
                        zuz_take_up=taken.astype("float64"))


def option_table():
    """One multiplicative factor per contractual option, checked, by option and key.

    ``Basis_DE_S``'s *option_table.csv*: under ``prem_mode`` the *Ratenzahlungszuschlag* of
    each *Zahlweise*, which multiplies the *laufender Beitrag* and nothing else; under
    ``guarantee_period`` and ``survivor`` what a *Rentengarantiezeit* of so many years, and
    a survivor's annuity of such a share, leave of the *Rentenfaktor*.  The keys are read as
    the text the file spells, ``0``, ``10``, ``0.60``.  Refused, naming the lines: a missing
    column, a blank or repeated key, and a factor that is not a number from 0.5 to 1.5, as
    a surcharge or a reduction given as a rate or in per cent is not.
    """
    name = option_file                                               # noqa: F821
    table = pd.read_csv(input_dir() / name, dtype={"option_key": str})  # noqa: F821
    for column in ("option_id", "option_key", "factor"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    factor = pd.to_numeric(table["factor"], errors="coerce")         # noqa: F821
    for ok, rule in (
            (table["option_id"].notna(), "option_id must be given"),
            (table["option_key"].notna(), "option_key must be given"),
            (~table.duplicated(["option_id", "option_key"]),
             "option_key must be new to its option"),
            ((factor >= 0.5) & (factor <= 1.5),
             "factor must be a number from 0.5 to 1.5")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    return table.assign(factor=factor.astype("float64")).set_index(
        ["option_id", "option_key"])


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


def conclusion_year():
    """The calendar year every model point was concluded in: int64 [point]."""
    return model_point_table()["conclusion_year"].to_numpy(dtype="int64")


def ret_age():
    """The attained age of every model point at *Rentenbeginn*: int64 [point]."""
    return model_point_table()["ret_age"].to_numpy(dtype="int64")


def is_single():
    """Whether each model point is an *Einmalbeitrag*: int64 [point], 1 for ``single`` and 0
    for ``regular``.

    Any other ``prem_form`` is refused, naming every point that carries it, where a policy
    of the point still pays before *Rentenbeginn*; it is 0 where nothing reads it.  An int,
    not a bool: a numpy bool array compiles as a Python object, not a memoryview.
    """
    table = model_point_table()
    codes = {"regular": 0, "single": 1}
    read = ((table["duration_mth"] < 12 * (table["ret_age"] - table["entry_age"]))
            & (table["pols_paidup_init"] < 1))
    bad = table.index[read & ~table["prem_form"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: prem_form must be regular or single; it is "
                         f"not at point_id {bad}")
    return table["prem_form"].map(codes).fillna(0).to_numpy(dtype="int64")


def prem_base_pp():
    """The ``prem_base_pp`` of every model point, the annual *Beitrag* at inception or the
    *Einmalbeitrag*: float64 [point]."""
    return model_point_table()["prem_base_pp"].to_numpy(dtype="float64")


def prem_dyn_rate():
    """The *Beitragsdynamik* of every model point: float64 [point]."""
    return model_point_table()["prem_dyn_rate"].to_numpy(dtype="float64")


def zuzahlung_pp():
    """The planned annual *Zuzahlung* of every model point: float64 [point]."""
    return model_point_table()["zuzahlung_pp"].to_numpy(dtype="float64")


def zuzahlung_end_dur():
    """The policy years with a *Zuzahlung* of every model point: int64 [point]."""
    return model_point_table()["zuzahlung_end_dur"].to_numpy(dtype="int64")


def gtd_rate():
    """The *Rechnungszins* of every model point, fixed at conclusion: float64 [point]."""
    return model_point_table()["gtd_rate"].to_numpy(dtype="float64")


def rentenfaktor_gtd():
    """The guaranteed *Rentenfaktor* of every model point: float64 [point]."""
    return model_point_table()["rentenfaktor_gtd"].to_numpy(dtype="float64")


def guarantee_period_y():
    """The *Rentengarantiezeit* of every model point in years: int64 [point]."""
    return model_point_table()["guarantee_period_y"].to_numpy(dtype="int64")


def surv_annuity_rate():
    """The survivor's annuity of every model point, a share of the main one: float64
    [point]."""
    return model_point_table()["surv_annuity_rate"].to_numpy(dtype="float64")


def buz_prem_share():
    """The BUZ's share of every model point's total contribution: float64 [point]."""
    return model_point_table()["buz_prem_share"].to_numpy(dtype="float64")


def pols_paidup_init():
    """The share of each block that is *beitragsfrei* at the start of month 0: float64
    [point]; 0 on a policy not in force."""
    return model_point_table()["pols_paidup_init"].to_numpy(dtype="float64")


def av_pp_init():
    """The *Deckungskapital* of a premium-paying policy at the start of month 0: float64
    [point].

    With the interest of the year before and none of the new year's *Beitrag* where month 0
    opens a policy year, after the year's *Beitrag* inside one; 0 on a policy not in force,
    and in no cash flow past *Rentenbeginn*.
    """
    return model_point_table()["av_pp_init"].to_numpy(dtype="float64")


def av_pu_pp_init():
    """The *Deckungskapital* of a paid-up policy at the start of month 0, the average of the
    block, struck as :func:`av_pp_init` is: float64 [point]."""
    return model_point_table()["av_pu_pp_init"].to_numpy(dtype="float64")


def ann_pp_init():
    """The annual annuity in payment to a life past *Rentenbeginn*: float64 [point].

    Of the payout year month 0 falls in, its uplift made where that year opens there; 0 up
    to *Rentenbeginn* and on a policy not in force.
    """
    return model_point_table()["ann_pp_init"].to_numpy(dtype="float64")


def pols_gtd_init():
    """The annuities running on to survivors in the *Rentengarantiezeit*: float64 [point].

    A count on the scale of ``policy_count``: the lives they follow are no longer in it.
    """
    return model_point_table()["pols_gtd_init"].to_numpy(dtype="float64")


def beitragssumme_pp_init():
    """The *Beitragssumme* the *Zillmerung* of a policy in force was struck on: float64
    [point].

    The sum of its contributions as they were agreed at issue, whatever it has declined or
    cut since; 0 on any other.
    """
    return model_point_table()["beitragssumme_pp_init"].to_numpy(dtype="float64")


def prem_freq_load_init():
    """The *Ratenzahlungszuschlag* multiplier of a policy in force: float64 [point].

    The one its *Beitrag* was agreed with, whatever today's table charges; 0 on any other.
    """
    return model_point_table()["prem_freq_load_init"].to_numpy(dtype="float64")


def rf_option_factor_init():
    """What the options of a policy in force leave of its *Rentenfaktor*: float64 [point].

    The factor its conversion was agreed with, whatever today's table charges; 0 on any
    other.
    """
    return model_point_table()["rf_option_factor_init"].to_numpy(dtype="float64")


def prem_freq_load():
    """The *Ratenzahlungszuschlag* multiplier of every point's *Zahlweise*: float64 [point].

    ``prem_mode`` joined to *option_table.csv*, on a *laufender Beitrag* not yet written:
    one the table lacks is refused, naming every such point that carries it.  0 on a point
    that reads its own column instead, or pays an *Einmalbeitrag*.
    """
    table = model_point_table()
    keys, factors = table["prem_mode"], option_table()["factor"].to_dict()
    load = pd.Series(                                                # noqa: F821
        [factors.get(("prem_mode", key), np.nan) for key in keys],   # noqa: F821
        index=table.index, dtype="float64")
    read = (table["duration_mth"] <= 0) & (table["prem_form"] != "single")
    bad = table.index[read & load.isna()].tolist()
    if bad:
        raise ValueError(f"{option_file} has no factor for the prem_mode of "
                         f"point_id {bad}")
    return load.where(read, 0.0).to_numpy(dtype="float64")


def rf_option_factor():
    """What the two options of every point leave of its *Rentenfaktor*: float64 [point].

    The factor of its ``guarantee_period_y`` times that of its ``surv_annuity_rate``, each
    joined to *option_table.csv* by the text ``Basis_DE_S`` writes it as, a whole number of
    years and a share to two decimals.  Read on a policy not in force alone: an option the
    table does not price is refused, naming every such point, and it is 0 on any other.
    """
    table = model_point_table()
    factors, read = option_table()["factor"].to_dict(), table["duration_mth"] <= 0
    out = pd.Series(1.0, index=table.index)                          # noqa: F821
    for column, option, spelling in (("guarantee_period_y", "guarantee_period", "%d"),
                                     ("surv_annuity_rate", "survivor", "%.2f")):
        factor = pd.Series(                                          # noqa: F821
            [factors.get((option, spelling % value), np.nan)         # noqa: F821
             for value in table[column]], index=table.index, dtype="float64")
        bad = table.index[read & factor.isna()].tolist()
        if bad:
            raise ValueError(f"{option_file} has no factor for the {column} of "
                             f"point_id {bad}")
        out = out * factor
    return out.where(read, 0.0).to_numpy(dtype="float64")


def rentenfaktor_curr():
    """The *aktueller Rentenfaktor* every point converts at: float64 [point].

    ``rf_scenario_id`` and ``ret_age`` joined to *rentenfaktor_table.csv*; a pair the table
    lacks is refused, naming every point up to *Rentenbeginn* that carries it.  0 past it,
    where nothing converts.

    It is also what the model has to hold a ``rentenfaktor_gtd`` against, for the same age
    and on the same capital.  One below a third of it, or above three times it, is quoted on
    another capital or is a year's annuity for a month's, and is refused, naming the points.
    """
    table, rates = model_point_table(), rentenfaktor_table()
    factors = dict(zip(zip(rates["rf_scenario_id"], rates["age"]), rates["rf_curr"]))
    factor = pd.Series(                                              # noqa: F821
        [factors.get(key, np.nan)                                    # noqa: F821
         for key in zip(table["rf_scenario_id"], table["ret_age"])],
        index=table.index, dtype="float64")
    read = table["duration_mth"] <= 12 * (table["ret_age"] - table["entry_age"])
    bad = table.index[read & factor.isna()].tolist()
    if bad:
        raise ValueError(f"{rentenfaktor_file} has no factor for the "
                         f"rf_scenario_id and ret_age of point_id {bad}")
    guaranteed = table["rentenfaktor_gtd"]
    far = (3.0 * guaranteed < factor) | (guaranteed > 3.0 * factor)
    bad = table.index[read & far].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: rentenfaktor_gtd must be from a third of "
                         f"the rf_curr of its ret_age to three times it; it is not at "
                         f"point_id {bad}")
    return factor.where(read, 0.0).to_numpy(dtype="float64")


def tariff_no():
    """The number of every point's tariff, its place in *charge_table.csv*: int64 [point].

    A ``tariff_id`` the file lacks is refused, naming every point that carries it.
    """
    table, ids = model_point_table(), charge_table().index.tolist()
    bad = table.index[~table["tariff_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{charge_file} has no tariff for the tariff_id of "
                         f"point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["tariff_id"].map(numbers).to_numpy(dtype="int64")


def zill_rate():
    """The *Zillmerung* rate on the *Beitragssumme*, by tariff: float64 [tariff]."""
    return charge_table()["zill_rate"].to_numpy(dtype="float64")


def alpha_zuz_rate():
    """The acquisition charge on a *Zuzahlung*, by tariff: float64 [tariff]."""
    return charge_table()["alpha_zuz_rate"].to_numpy(dtype="float64")


def beta_prem():
    """The charge on every premium paid, by tariff: float64 [tariff]."""
    return charge_table()["beta_prem"].to_numpy(dtype="float64")


def gamma_av():
    """The annual charge on the *Deckungskapital*, by tariff: float64 [tariff]."""
    return charge_table()["gamma_av"].to_numpy(dtype="float64")


def unit_cost_pp():
    """The annual *Stückkosten* a policy, before inflation, by tariff: float64 [tariff]."""
    return charge_table()["unit_cost_pp"].to_numpy(dtype="float64")


def terminal_bonus_rate():
    """The *Schlussüberschussanteil* at *Rentenbeginn*, by tariff: float64 [tariff]."""
    return charge_table()["terminal_bonus_rate"].to_numpy(dtype="float64")


def acq_expense_pp():
    """The insurer's acquisition expense a policy issued, by tariff: float64 [tariff]."""
    return charge_table()["acq_expense_pp"].to_numpy(dtype="float64")


def comm_init_rate():
    """The *Abschlussprovision* on the *Beitragssumme*, by tariff: float64 [tariff]."""
    return charge_table()["comm_init_rate"].to_numpy(dtype="float64")


def comm_renew_rate():
    """The *Bestandsprovision* on the premiums paid, by tariff: float64 [tariff]."""
    return charge_table()["comm_renew_rate"].to_numpy(dtype="float64")


def maint_expense_pp():
    """The annual maintenance expense a policy before *Rentenbeginn*, before inflation, by
    tariff: float64 [tariff]."""
    return charge_table()["maint_expense_pp"].to_numpy(dtype="float64")


def annuity_admin_pp():
    """The annual administration of an annuity in payment, before inflation, by tariff:
    float64 [tariff]."""
    return charge_table()["annuity_admin_pp"].to_numpy(dtype="float64")


def expense_infl():
    """The annual inflation of the unit costs, by tariff: float64 [tariff]."""
    return charge_table()["expense_infl"].to_numpy(dtype="float64")


def beh_no():
    """The number of every point's behaviour table, its place in the file: int64 [point].

    Read where a policy of the point still pays before *Rentenbeginn*, by a
    *Beitragsfreistellung* or a *Zuzahlung* to come: a ``beh_table_id`` the file lacks is
    refused there, naming every such point.  -1 where the file lacks it and nothing reads
    it.
    """
    table = model_point_table()
    ids = behaviour_table()["beh_table_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    begun = np.ceil(table["duration_mth"].clip(lower=0) / 12)        # noqa: F821
    years = table["ret_age"] - table["entry_age"]
    read = ((table["duration_mth"] < 12 * years) & (table["pols_paidup_init"] < 1)
            & ((table["prem_form"] != "single")
               | ((begun < table["zuzahlung_end_dur"]) & (begun < years))))
    bad = table.index[read & ~table["beh_table_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{behaviour_file} has no table for the "
                         f"beh_table_id of point_id {bad}")
    return table["beh_table_id"].map(numbers).fillna(-1).to_numpy(dtype="int64")


def beh_last_year():
    """The last policy year of each behaviour table, which every later one reads: int64
    [table]."""
    table = behaviour_table()
    return table.groupby("beh_table_id", sort=False)["dur"].max().to_numpy(dtype="int64")


def bf_rate_array():
    """The *Beitragsfreistellung* rates by table and policy year: float64 [table, year].

    Column 0, no policy year, and the years past a table's :func:`beh_last_year` hold NaN,
    which no formula reads.
    """
    table = behaviour_table()
    ids = table["beh_table_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    out = np.full((len(ids), int(table["dur"].max()) + 1), np.nan)   # noqa: F821
    out[table["beh_table_id"].map(numbers).to_numpy(dtype="int64"),
        table["dur"].to_numpy(dtype="int64")] = table["bf_rate"].to_numpy(dtype="float64")
    return out


def zuz_take_up_array():
    """The *Zuzahlung* take-up by table and policy year: float64 [table, year], padded as
    :func:`bf_rate_array` is."""
    table = behaviour_table()
    ids = table["beh_table_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    out = np.full((len(ids), int(table["dur"].max()) + 1), np.nan)   # noqa: F821
    out[table["beh_table_id"].map(numbers).to_numpy(dtype="int64"),
        table["dur"].to_numpy(dtype="int64")] = table["zuz_take_up"].to_numpy(
            dtype="float64")
    return out


def surplus_no():
    """The number of every point's surplus scenario, its place in the file: int64 [point].

    A ``surplus_scenario_id`` the file lacks is refused, naming every point that carries it.
    """
    table, ids = model_point_table(), surplus_table()["scenario_id"].unique().tolist()
    bad = table.index[~table["surplus_scenario_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{surplus_file} has no scenario for the "
                         f"surplus_scenario_id of point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["surplus_scenario_id"].map(numbers).to_numpy(dtype="int64")


def surplus_last_year():
    """The last valuation year of each surplus scenario, which every later one reads: int64
    [scenario]."""
    table = surplus_table()
    return table.groupby("scenario_id", sort=False)["t"].max().to_numpy(dtype="int64")


def decl_rate_array():
    """The declared rates by scenario and valuation year: float64 [scenario, t], NaN past a
    scenario's :func:`surplus_last_year`, which no formula reads."""
    table = surplus_table()
    ids = table["scenario_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    out = np.full((len(ids), int(table["t"].max()) + 1), np.nan)     # noqa: F821
    out[table["scenario_id"].map(numbers).to_numpy(dtype="int64"),
        table["t"].to_numpy(dtype="int64")] = table["decl_rate"].to_numpy(dtype="float64")
    return out


def ann_bonus_rate_array():
    """The *Überschussrente* uplifts by scenario and valuation year: float64 [scenario, t],
    padded as :func:`decl_rate_array` is."""
    table = surplus_table()
    ids = table["scenario_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    out = np.full((len(ids), int(table["t"].max()) + 1), np.nan)     # noqa: F821
    out[table["scenario_id"].map(numbers).to_numpy(dtype="int64"),
        table["t"].to_numpy(dtype="int64")] = table["ann_bonus_rate"].to_numpy(
            dtype="float64")
    return out


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].min())


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].max())


def mort_qx_array():
    """The first-order death rates of the base calendar year by attained age: float64 [age].

    Padded from 0 with NaN below :func:`mort_age_first`, which no formula reads.
    """
    table = mort_table()
    out = np.full(int(table["age"].max()) + 1, np.nan)               # noqa: F821
    out[table["age"].to_numpy(dtype="int64")] = table["qx"].to_numpy(dtype="float64")
    return out


def mort_trend_array():
    """The annual improvement of those rates by attained age: float64 [age], padded as
    :func:`mort_qx_array` is."""
    table = mort_table()
    out = np.full(int(table["age"].max()) + 1, np.nan)               # noqa: F821
    out[table["age"].to_numpy(dtype="int64")] = table["trend"].to_numpy(dtype="float64")
    return out


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

surplus_file = "surplus_table.csv"

rentenfaktor_file = "rentenfaktor_table.csv"

charge_file = "charge_table.csv"

behaviour_file = "behaviour_table.csv"

option_file = "option_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
