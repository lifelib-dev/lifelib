# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The six input CSVs are read here, **once per model**, and referenced from
:mod:`~.FRV_DE_SEC.Projection` as ``data``. :mod:`~.FRV_DE_SEC.Projection` is parameterized
by ``idx``, the position of a model point in the table, so each ``Projection[i]`` is a
separate ItemSpace with its own cells cache; if the readers lived there, every model point
would re-read every file. Holding them in an unparameterized Space reads each file once no
matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/fondsgebundene_rentenversicherung/``, rather than data stored inside the model.
The model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no
embedded values — so a diff of the model shows logic changes only. This follows
``annuallife.TradLife_A``; contrast ``basiclife.BasicTerm_S``, which keeps its inputs
*inside* the model through modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``FRV_DE_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

**Five of the tables are FRV_DE_S's.** The mortality table, the lapse table, the charge
scales, the fund scenarios and the *Rentenfaktoren* are the files :mod:`~.FRV_DE_S` reads,
read here in place: one copy of each serves both models, so an edit to one reaches both, and
:mod:`~.FRV_DE_S`'s ``Data`` says what each holds, what the two shipped decrement proxies
stand in for and what a replacement must preserve. The model point table is this model's
own, ``model_point_table_sec.csv``; it sits beside ``FRV_DE_S``'s ``model_point_table.csv``,
which this model never opens. Every file but the model point table carries a per-row
``provenance`` column.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

========================  ============================  ==========================
Reference                 Cells                         File
========================  ============================  ==========================
model_point_file          model_point_table()           model_point_table_sec.csv
mort_file                 mort_table()                  mort_table.csv
lapse_file                lapse_table()                 lapse_table.csv
charge_file               charge_table()                charge_table.csv
fund_scenario_file        fund_scenario_table()         fund_scenario_table.csv
rentenfaktor_file         rentenfaktor_table()          rentenfaktor_table.csv
========================  ============================  ==========================

.. rubric:: The in-force interface

``policy_count`` and ``duration_mth`` are the two columns of ``basiclife.BasicTerm_SE``: the
policies the point stands for, and the policy months **begun before the valuation date**.
A policy issued on that date is 0; one issued two weeks before it is 1, its first premium
and its acquisition cost behind it; one whose tenth anniversary it is, 120, that
anniversary's premium still to come; and one whose tenth anniversary was two weeks before
it, 121. A policy issued ``k`` months after it is ``-k``, ``k`` at most
``future_horizon_mth``, 120 as shipped. Five more are what a policy in force brings with it,
per policy, before any event of month 0. The first three are ``FRV_DE_S``'s own; the other
two are terms of the contract that today's inputs cannot give back:

==================  ================================================================
Column              What a policy in force carries into month 0
==================  ================================================================
unit_price_init     The *Anteilspreis* month 0 opens at; on a policy not in force, the
                    price at its issue
units_init          The *Anteileinheiten* that open month 0; 0 once charges have used
                    up its fund
cum_prem_init       The gross premiums paid, any *Zuzahlung* among them: the base of
                    the *Beitragsrückgewähr*
charge_acq_pp_init  What each premium still inside the window of the acquisition charge
                    gives up to it, as struck at issue; 0 where its tariff takes none
lapse_tax_age_init  The year of life the tax law asks it to have completed: 62; 60 for a
                    contract of 2005 to 2011; 0, none, for an older one
==================  ================================================================

A policy valued inside a policy month brings its units net of the charges the end of that
month still takes. On a policy not in force ``units_init`` and ``cum_prem_init`` are 0,
``charge_acq_pp_init`` is 0 or blank, and ``lapse_tax_age_init`` is 62, today's law, for
which 0 or a blank stands too.

.. rubric:: What a point need not state

A column no cash flow of a point reads is not asked for there, and whatever it holds is not
refused. A cell that holds no number is NaN in the point's row and vectors, or 0 in a vector
of int64:

==================  ================================================================
Column              The points that read it
==================  ================================================================
prem_term_y         ``laufend``
pup_month           ``laufend``, until the paying term is over
prem_mode_months    ``laufend``, until the premiums stop
prem_pp             Those with an instalment, or the *Einmalbeitrag*, still to pay
dynamik_rate        ``laufend``, with an instalment still to pay
db_pct              ``pct_fund``
sum_assured         ``sum_assured``
topup_amount        Those whose *Zuzahlung* is still to come
wd_amount           Those whose *Teilentnahme* is still to come
cum_prem_init       ``prem_return``; where ``lapse_dyn_beta`` is on, every policy in
                    force, which ``Projection.proj_len`` checks
charge_acq_pp_init  ``laufend`` in force, with an instalment of the acquisition charge
                    still to pay
lapse_tax_age_init  In force, before its last month, with a policy year under way or to
                    come that can be the tax step's: the 13th, or a later one at an
                    attained age of 60 or 62
==================  ================================================================

``sex``, ``rentenfaktor_id`` and ``kapitalwahl`` are read by no cash flow of any point. What
the ``Projection`` cell that reads one cannot use, that cell refuses, for its own point.

.. rubric:: What is checked

Each reader checks the file it reads, over the whole of it at once, and the first rule that
fails raises ``ValueError``, naming the file and every point, line or key at fault: a
missing column, a repeated key, a value that is not a number or lies outside its range, a
scenario whose years leave a gap. ``FRV_DE_S`` met most of these only when a projection
reached them, and read some without a word. Whether a point is still before *Rentenbeginn*
at the valuation date, whether its ages are ones the contract admits, and whether its
*Beitrag* covers the charges taken from it, are rules of the product rather than of the
table, and ``Projection.proj_len`` checks them.

.. rubric:: The vectors

The readers return what the files hold, and no :mod:`~.FRV_DE_SEC.Projection` cell but
``model_point``, a reporting cell, reads them. The others read the arrays below instead, one
element at a time, a model point's attribute being the element at its position,
``data.entry_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or float64,
which compiles to a typed memoryview, never one of bools, objects or text.

Text the projection needs is decoded here, into the number it selects: the premium form into
1 or 0, the shape of the *Todesfallleistung* into its code, and the ids of a tariff, a
scenario and a *Rentenfaktor* into their place in their file. A table keyed by more than a
number becomes an array indexed by integers, padded from 0, so that the index **is** the
attained age or the 1-based year:

==========================  =======  ==================  ==============================
Cells                       dtype    Shape               From
==========================  =======  ==================  ==============================
point_id()                  int64    [point]             the table's index
policy_count()              float64  [point]             ``policy_count``
duration_mth()              int64    [point]             ``duration_mth``
entry_age()                 int64    [point]             ``entry_age``
annuity_age()               int64    [point]             ``annuity_age``
is_einmal()                 int64    [point]             ``prem_form``, 1 or 0
prem_pp()                   float64  [point]             ``prem_pp``
prem_mode_months()          int64    [point]             ``prem_mode_months``
prem_term_y()               int64    [point]             ``prem_term_y``
dynamik_rate()              float64  [point]             ``dynamik_rate``
pup_month()                 int64    [point]             ``pup_month``
db_form_code()              int64    [point]             ``db_form``: 0 to 3
db_pct()                    float64  [point]             ``db_pct``
sum_assured()               float64  [point]             ``sum_assured``
topup_month()               int64    [point]             ``topup_month``
topup_amount()              float64  [point]             ``topup_amount``
wd_month()                  int64    [point]             ``wd_month``
wd_amount()                 float64  [point]             ``wd_amount``
ablauf_flag()               int64    [point]             ``ablauf_flag``, 1 or 0
kapitalwahl()               int64    [point]             ``kapitalwahl``: 1, 0 or -1
unit_price_init()           float64  [point]             its column
units_init()                float64  [point]             its column
cum_prem_init()             float64  [point]             its column
charge_acq_pp_init()        float64  [point]             its column
lapse_tax_age_init()        int64    [point]             its column
charge_no()                 int64    [point]             ``charge_id``, numbered
alpha_rate()                float64  [tariff]            *charge_table.csv*
alpha_spread_months()       int64    [tariff]            *charge_table.csv*
beta_rate()                 float64  [tariff]            *charge_table.csv*
gamma_rate_ann()            float64  [tariff]            *charge_table.csv*
policy_fee_mth()            float64  [tariff]            *charge_table.csv*
zuzahlung_charge_rate()     float64  [tariff]            *charge_table.csv*
stornoabzug_rate()          float64  [tariff]            *charge_table.csv*
scenario_no()               int64    [point]             ``scenario_id``, numbered
gross_return_array()        float64  [scenario, year]    *fund_scenario_table.csv*
ter_array()                 float64  [scenario, year]    *fund_scenario_table.csv*
scenario_last_year()        int64    [scenario]          *fund_scenario_table.csv*
mort_rate_array()           float64  [age]               *mort_table.csv*
mort_age_first()            int      scalar              *mort_table.csv*
mort_age_last()             int      scalar              *mort_table.csv*
lapse_rate_array()          float64  [year]              *lapse_table.csv*
lapse_last_year()           int      scalar              *lapse_table.csv*
rentenfaktor_no()           int64    [point]             the id, numbered
rentenfaktor_guar_array()   float64  [factor, age]       *rentenfaktor_table.csv*
rentenfaktor_curr_array()   float64  [factor, age]       *rentenfaktor_table.csv*
rentenfaktor_age_first()    int      scalar              *rentenfaktor_table.csv*
rentenfaktor_age_last()     int      scalar              *rentenfaktor_table.csv*
==========================  =======  ==================  ==============================

**An array is read by element, never whole,** in this Space as in
:mod:`~.FRV_DE_SEC.Projection`: the compiler types an array cell as a memoryview only once
it has seen that every use of it is an element read, so an array derived here from another
reads the table instead. The padding holds NaN, which no formula reads: each
:mod:`~.FRV_DE_SEC.Projection` cell that reads a table refuses an age or a year outside it,
naming the point.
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

    Indexed by ``point_id``.  Seven columns are the in-force interface (the Space
    docstring); the rest are ``FRV_DE_S``'s, but its ``duration_init_m`` and
    ``pols_if_init``, which ``duration_mth`` and ``policy_count`` replace, and ``row_kind``,
    ``source_policy_id`` and ``source_mth``, which record where the generator took each
    shipped row from and which no formula reads.  A cell a point need not state is NaN where
    it holds no number.  Whether a policy still owes an instalment of its acquisition charge
    turns on its tariff, which takes the charge or not and spreads it over some months, so
    :func:`charge_table` is read too.

    The checks run over the whole table at once, in this order, and the first that fails
    raises ``ValueError``, naming the column or every point it fails on:

    1. ``future_horizon_mth`` is a whole number of months, 0 or more;
    2. every column a formula reads is present;
    3. every number a point must state (the Space docstring) is one its column can hold,
       whole where it is a count of months or years, below ``2**53`` in size, and finite;
    4. no ``point_id`` appears twice;
    5. ``prem_term_y`` is at most the *Aufschubzeit*, ``annuity_age`` less ``entry_age``;
    6. a policy in force, ``duration_mth`` above 0, whose death benefit returns the premiums
       has paid some, ``cum_prem_init`` above 0;
    7. a policy in force with an instalment of its acquisition charge still to pay states
       one above 0, ``charge_acq_pp_init``, unless its tariff has an ``alpha_rate`` of 0;
    8. a policy not in force brings no units, no premiums paid and no instalment struck, and
       its ``lapse_tax_age_init`` is 62, or 0 as every other is.
    """
    name = model_point_file                                          # noqa: F821
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < float("inf") and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or "
                         f"more, not {float(horizon)}")
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    above_0, big, inf = 5e-324, 2.0 ** 53 - 1, float("inf")
    amount, years = "a number, 0 or more", "a whole number of years, 0 or more"
    months, above = "a whole number of months, 0 or more", "a number above 0"
    numbers = (
        ("point_id", -big, big, True, "a whole number"),
        ("policy_count", 0.0, inf, False, amount),
        ("duration_mth", -float(horizon), big, True,
         f"a whole number of months, {-int(horizon)} or more"),
        ("entry_age", 0.0, big, True, years),
        ("annuity_age", 0.0, big, True, years),
        ("prem_term_y", 1.0, big, True, "a whole number of years, 1 or more"),
        ("pup_month", 0.0, big, True, months),
        ("prem_mode_months", 1.0, 12.0, True, "1, 3, 6 or 12"),
        ("prem_pp", above_0, inf, False, above),
        ("dynamik_rate", 0.0, 1.0 - 2.0 ** -53, False, "a number from 0 to below 1"),
        ("db_pct", 1.0, 2.0, False, "a number from 1 to 2"),
        ("sum_assured", above_0, inf, False, above),
        ("topup_month", 0.0, big, True, months),
        ("topup_amount", 0.0, inf, False, amount),
        ("wd_month", 0.0, big, True, months),
        ("wd_amount", 0.0, inf, False, amount),
        ("unit_price_init", above_0, inf, False, above),
        ("units_init", 0.0, inf, False, amount),
        ("cum_prem_init", 0.0, inf, False, amount),
        ("charge_acq_pp_init", 0.0, inf, False, amount),
        ("lapse_tax_age_init", 0.0, 62.0, True, "62, 60 or 0"),
    )
    listed = {"prem_mode_months": (1, 3, 6, 12), "lapse_tax_age_init": (62, 60, 0)}
    labels = ("policy_id", "sex", "prem_form", "db_form", "charge_id", "scenario_id",
              "rentenfaktor_id", "ablauf_flag", "kapitalwahl")
    for column in [rule[0] for rule in numbers] + list(labels):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    v = {rule[0]: pd.to_numeric(table[rule[0]], errors="coerce")     # noqa: F821
         for rule in numbers}
    einmal, form, mth = table["prem_form"] == "einmal", table["db_form"], v["duration_mth"]
    end, term, pup = (12 * (v["annuity_age"] - v["entry_age"]), 12 * v["prem_term_y"],
                      v["pup_month"])
    stop = term.where(~((pup > 0) & (pup < term)), pup)     # the month the premiums stop in
    paying, held = ~einmal & (mth < stop), mth > 0
    first = mth.clip(lower=0)
    due = first + (-first) % v["prem_mode_months"]          # the month of the next bill
    bill = paying & (due < stop)
    charges = charge_table()
    spread, alpha = (
        table["charge_id"].map(dict(zip(charges["charge_id"], charges[column])))
        for column in ("alpha_spread_months", "alpha_rate"))
    steps = [(y >= 13) & (mth < 12 * y) & (12 * (y - 1) < end)
             for y in (13, 61 - v["entry_age"], 63 - v["entry_age"])]
    read = {
        "prem_term_y": ~einmal,
        "pup_month": ~einmal & (mth < term),
        "prem_mode_months": paying,
        "prem_pp": bill | (einmal & (mth <= 0)),
        "dynamik_rate": bill,
        "db_pct": form == "pct_fund",
        "sum_assured": form == "sum_assured",
        "cum_prem_init": ~held | (form == "prem_return"),
        "charge_acq_pp_init": held & bill & (due < spread),
        "lapse_tax_age_init": held & (mth < end - 1) & (steps[0] | steps[1] | steps[2]),
    }
    for event, sum_paid in (("topup_month", "topup_amount"), ("wd_month", "wd_amount")):
        read[sum_paid] = (v[event] > 0) & (v[event] >= mth) & (v[event] < end)
    for column, least, most, whole, rule in numbers:
        x = v[column]
        number = (x.abs() <= big) & (x % 1 == 0) if whole else x.abs() < inf
        ok = number & (x >= least) & (x <= most)
        if column in listed:
            ok = x.isin(listed[column])
        bad = table.loc[~ok & read.get(column, True), "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not at point_id "
                             f"{bad}")
        v[column] = x.where(number)
    repeated = table.loc[v["point_id"].duplicated(), "point_id"].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    rules = [(einmal | (term <= end), "prem_term_y must be at most annuity_age less "
                                      "entry_age"),
             (~held | (form != "prem_return") | (v["cum_prem_init"] > 0),
              "cum_prem_init must be above 0 on a policy in force whose db_form is "
              "prem_return"),
             (~(read["charge_acq_pp_init"] & (alpha > 0)) | (v["charge_acq_pp_init"] > 0),
              "charge_acq_pp_init must be above 0 on a policy in force with an instalment "
              "still to pay, where the alpha_rate of its charge_id is above 0")]
    for column, none in (("units_init", (0,)), ("cum_prem_init", (0,)),
                         ("charge_acq_pp_init", (0,)), ("lapse_tax_age_init", (62, 0))):
        rules.append((held | table[column].isna() | v[column].isin(none),
                      f"{column} must be {' or '.join(map(str, none))} on a policy not in "
                      f"force, duration_mth 0 or less"))
    for ok, rule in rules:
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not at point_id {bad}")
    return table.assign(**v).set_index("point_id")


def mort_table():
    """The first-order annual death rates by attained age, from *mort_table.csv*, checked.

    ``FRV_DE_S``'s file, a **[std]** proxy of DAV 2008 T, which is proprietary and is cited
    by name rather than shipped.  It is the basis of the *Risikobeitrag* the tariff charges,
    **not** of the projection's own decrement, which is this table scaled by
    ``mort_be_factor``, and **not** of the *Rentenfaktor*, which rests on an annuity table.
    Refused: a missing column, and, naming the lines, the header line 1, an age that is not
    a whole number from 0 to 150 and a rate that is not a number from 0 to 1; and ages that
    do not run without a gap or a repeat.
    """
    name = mort_file                                                 # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("age", "qx_tariff"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["qx_tariff"], errors="coerce")        # noqa: F821
    for ok, rule in (
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150; it is not"),
            ((rate >= 0) & (rate <= 1), "qx_tariff must be a number from 0 to 1; it is "
                                        "not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    ages = list(range(int(age.min()), int(age.max()) + 1))
    if sorted(age.tolist()) != ages:
        raise ValueError(f"{name}: the ages must run from {ages[0]} to {ages[-1]} without "
                         f"a gap or a repeat")
    return table.assign(age=age.astype("int64"), qx_tariff=rate.astype("float64"))


def lapse_table():
    """The annual lapse rates by **1-based** policy year, from *lapse_table.csv*, checked.

    ``FRV_DE_S``'s file, entirely **[std]**: no German unit-linked *Stornoquote* was
    established anywhere.  The tax step on the rate is ``Projection.lapse_tax_step``'s, not
    the table's, because it depends on the attained age as well as on the duration.
    Refused: a missing column, a rate that is not a number from 0 to 1, naming the lines,
    and policy years that do not run from 1 without a gap or a repeat.
    """
    name = lapse_file                                                # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("policy_year", "lapse_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    year = pd.to_numeric(table["policy_year"], errors="coerce")      # noqa: F821
    rate = pd.to_numeric(table["lapse_rate"], errors="coerce")       # noqa: F821
    bad = (table.index[~((rate >= 0) & (rate <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    if sorted(year.tolist()) != list(range(1, len(table) + 1)):
        raise ValueError(f"{name}: the policy years must run from 1 without a gap or a "
                         f"repeat")
    return table.assign(policy_year=year, lapse_rate=rate.astype("float64"))


def charge_table():
    """The charge scales by ``charge_id``, read from *charge_table.csv* and checked.

    ``FRV_DE_S``'s file, one row per tariff: the acquisition rate on the *Beitragssumme* and
    the months it is spread over, the premium-based and fund-based administration rates, the
    monthly *Stückkosten*, the *Zuzahlungskosten* rate and the *Stornoabzug* rate.  Refused,
    naming the lines or the tariff: a missing column, a blank id, a rate that is not a
    number from 0 to 1, a spread that is not a whole number of months, 1 or more, a
    *Stückkosten* amount that is not a number, 0 or more, and a tariff that appears twice.
    """
    name = charge_file                                               # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    rates = ("alpha_rate", "beta_rate", "gamma_rate_ann", "zuzahlung_charge_rate",
             "stornoabzug_rate")
    for column in ("charge_id", "alpha_spread_months", "policy_fee_mth") + rates:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    values = {column: pd.to_numeric(table[column], errors="coerce")  # noqa: F821
              for column in ("alpha_spread_months", "policy_fee_mth") + rates}
    spread, fee = values["alpha_spread_months"], values["policy_fee_mth"]
    rules = [(table["charge_id"].notna(), "charge_id must not be blank; it is"),
             ((spread >= 1) & (spread < 2.0 ** 53) & (spread % 1 == 0),
              "alpha_spread_months must be a whole number of months, 1 or more; it is not"),
             ((fee >= 0) & (fee < float("inf")),
              "policy_fee_mth must be a number, 0 or more; it is not")]
    for column in rates:
        rules.append(((values[column] >= 0) & (values[column] <= 1),
                      f"{column} must be a number from 0 to 1; it is not"))
    for ok, rule in rules:
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    repeated = table.loc[table["charge_id"].duplicated(), "charge_id"].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: charge_id {repeated} appears more than once")
    return table.assign(**values)


def fund_scenario_table():
    """The gross fund return and TER by scenario and year, from *fund_scenario_table.csv*,
    checked.

    ``FRV_DE_S``'s file, four **[std]** deterministic paths.  Its ``policy_year`` is a
    **1-based** year of the path.  ``FRV_DE_S`` reads it at the contract's own policy year;
    a path of returns is the market's, so this model reads it at the years after the
    valuation date, ``Projection.scenario_year``, the same for every point of a block.  The
    **TER is a return item, never a policy charge**: it is borne inside the *Anteilspreis*,
    and the projection nets it off the gross return.  Nothing here is a PRIIPs performance
    scenario and nothing here may be compared with one.

    Refused, naming the lines or the scenario: a missing column, a blank id, a return that
    is not a number above -1 and at most 1, as one given in per cent is not, a TER that is
    not a number from 0 to 1, and a scenario whose years do not run from 1 without a gap or
    a repeat.
    """
    name = fund_scenario_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("scenario_id", "policy_year", "gross_return_ann", "ter_ann"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    year = pd.to_numeric(table["policy_year"], errors="coerce")      # noqa: F821
    gross = pd.to_numeric(table["gross_return_ann"], errors="coerce")  # noqa: F821
    ter = pd.to_numeric(table["ter_ann"], errors="coerce")           # noqa: F821
    for ok, rule in (
            (table["scenario_id"].notna(), "scenario_id must not be blank; it is"),
            ((gross > -1) & (gross <= 1),
             "gross_return_ann must be a number above -1 and at most 1; it is not"),
            ((ter >= 0) & (ter <= 1), "ter_ann must be a number from 0 to 1; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    table = table.assign(policy_year=year, gross_return_ann=gross.astype("float64"),
                         ter_ann=ter.astype("float64"))
    for scenario_id in table["scenario_id"].unique().tolist():
        years = year[table["scenario_id"] == scenario_id].tolist()
        if sorted(years) != list(range(1, len(years) + 1)):
            raise ValueError(f"{name}: the policy years of scenario {scenario_id} must run "
                             f"from 1 without a gap or a repeat")
    return table


def rentenfaktor_table():
    """The guaranteed and current *Rentenfaktoren* by factor id and age at *Rentenbeginn*,
    from *rentenfaktor_table.csv*, checked.

    ``FRV_DE_S``'s file: euro of monthly annuity per 10 000 € of *Fondsguthaben*, **[std]**
    and derived rather than observed.  Indexed by the **age at Rentenbeginn**, not by the
    attained age in the last projected month, which is one lower.  Refused, naming the lines
    or the factor: a missing column, a blank id, an age that is not a whole number from 0 to
    150, a *Rentenfaktor* that is not a number, 0 or more, and a factor whose ages do not
    run over the file's whole range without a gap or a repeat.
    """
    name = rentenfaktor_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("factor_id", "annuity_age", "rentenfaktor_guar", "rentenfaktor_curr"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age = pd.to_numeric(table["annuity_age"], errors="coerce")       # noqa: F821
    guar = pd.to_numeric(table["rentenfaktor_guar"], errors="coerce")  # noqa: F821
    curr = pd.to_numeric(table["rentenfaktor_curr"], errors="coerce")  # noqa: F821
    for ok, rule in (
            (table["factor_id"].notna(), "factor_id must not be blank; it is"),
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "annuity_age must be a whole number from 0 to 150; it is not"),
            ((guar >= 0) & (guar < float("inf")),
             "rentenfaktor_guar must be a number, 0 or more; it is not"),
            ((curr >= 0) & (curr < float("inf")),
             "rentenfaktor_curr must be a number, 0 or more; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    ages = list(range(int(age.min()), int(age.max()) + 1))
    for factor_id in table["factor_id"].unique().tolist():
        if sorted(age[table["factor_id"] == factor_id].tolist()) != ages:
            raise ValueError(f"{name}: the ages of factor {factor_id} must run from "
                             f"{ages[0]} to {ages[-1]} without a gap or a repeat")
    return table.assign(annuity_age=age.astype("int64"),
                        rentenfaktor_guar=guar.astype("float64"),
                        rentenfaktor_curr=curr.astype("float64"))


# ----------------------------------------  the model point vectors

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
    """The policy months every model point has begun before the valuation date: int64
    [point]."""
    return model_point_table()["duration_mth"].to_numpy(dtype="int64")


def entry_age():
    """The age last birthday at inception of every model point: int64 [point]."""
    return model_point_table()["entry_age"].to_numpy(dtype="int64")


def annuity_age():
    """The age at *Rentenbeginn* of every model point: int64 [point]."""
    return model_point_table()["annuity_age"].to_numpy(dtype="int64")


def is_einmal():
    """Whether each model point pays an *Einmalbeitrag*: int64 [point], 1 for ``einmal`` and
    0 for ``laufend``.

    Any other ``prem_form`` is refused, naming every point that carries it.  An int, not a
    bool: a numpy bool array compiles as a Python object, not a memoryview.
    """
    table = model_point_table()
    codes = {"laufend": 0, "einmal": 1}
    bad = table.index[~table["prem_form"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: prem_form must be laufend or einmal; it is "
                         f"not at point_id {bad}")
    return table["prem_form"].map(codes).to_numpy(dtype="int64")


def prem_pp():
    """The *Beitrag* every policy states, per instalment, at the initial level: float64
    [point]."""
    return model_point_table()["prem_pp"].to_numpy(dtype="float64")


def prem_mode_months():
    """The months between two instalments of every model point, 1, 3, 6 or 12 while it
    pays: int64 [point]."""
    return model_point_table()["prem_mode_months"].fillna(0).to_numpy(dtype="int64")


def prem_term_y():
    """The premium-paying term of every model point in years: int64 [point].  An
    *Einmalbeitrag* has none, 0 in the shipped table."""
    return model_point_table()["prem_term_y"].fillna(0).to_numpy(dtype="int64")


def dynamik_rate():
    """The *Beitragsdynamik* of every model point, 0 where off: float64 [point]."""
    return model_point_table()["dynamik_rate"].to_numpy(dtype="float64")


def pup_month():
    """The policy month every contract goes *beitragsfrei* in, 0 for never: int64
    [point]."""
    return model_point_table()["pup_month"].fillna(0).to_numpy(dtype="int64")


def db_form_code():
    """The shape of every point's *Todesfallleistung*, the codes ``Projection`` names:
    int64 [point], ``fund`` 0, ``prem_return`` 1, ``pct_fund`` 2 and ``sum_assured`` 3.

    Any other is refused, naming every point that carries it.
    """
    table = model_point_table()
    codes = {"fund": 0, "prem_return": 1, "pct_fund": 2, "sum_assured": 3}
    bad = table.index[~table["db_form"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: db_form must be fund, prem_return, pct_fund "
                         f"or sum_assured; it is not at point_id {bad}")
    return table["db_form"].map(codes).to_numpy(dtype="int64")


def db_pct():
    """The multiple of the *Fondsguthaben* a ``pct_fund`` benefit guarantees, 1.1 for 110
    per cent: float64 [point]."""
    return model_point_table()["db_pct"].to_numpy(dtype="float64")


def sum_assured():
    """The *garantierte Mindesttodesfallleistung* of a ``sum_assured`` benefit: float64
    [point]."""
    return model_point_table()["sum_assured"].to_numpy(dtype="float64")


def topup_month():
    """The policy month of every point's *Zuzahlung*, 0 for none: int64 [point]."""
    return model_point_table()["topup_month"].to_numpy(dtype="int64")


def topup_amount():
    """The *Zuzahlung* of every model point: float64 [point]."""
    return model_point_table()["topup_amount"].to_numpy(dtype="float64")


def wd_month():
    """The policy month of every point's *Teilentnahme*, 0 for none: int64 [point]."""
    return model_point_table()["wd_month"].to_numpy(dtype="int64")


def wd_amount():
    """The *Teilentnahme* of every model point: float64 [point]."""
    return model_point_table()["wd_amount"].to_numpy(dtype="float64")


def ablauf_flag():
    """Whether each model point's *Ablaufmanagement* is on: int64 [point], 1 for ``True``
    and 0 for ``False``.

    Any other value is refused, naming every point that carries it.
    """
    table = model_point_table()
    codes = {"True": 1, "False": 0}
    text = table["ablauf_flag"].astype(str)
    bad = table.index[~text.isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: ablauf_flag must be True or False; it is "
                         f"not at point_id {bad}")
    return text.map(codes).to_numpy(dtype="int64")


def kapitalwahl():
    """Whether each model point elects the *Kapitalwahlrecht*: int64 [point], 1 for
    ``True``, 0 for ``False`` and -1 for any other value.

    No cash flow reads it, so a value that is neither stops no projection:
    ``Projection.kapitalwahl`` refuses its own point's.
    """
    codes = {"True": 1, "False": 0}
    text = model_point_table()["kapitalwahl"].astype(str)
    return text.map(codes).fillna(-1).to_numpy(dtype="int64")


def unit_price_init():
    """The *Anteilspreis* every point opens at: float64 [point].

    That of month 0 on a policy in force, that of its issue on any other.
    """
    return model_point_table()["unit_price_init"].to_numpy(dtype="float64")


def units_init():
    """The *Anteileinheiten* that open month 0: float64 [point]; 0 on a policy not in
    force."""
    return model_point_table()["units_init"].to_numpy(dtype="float64")


def cum_prem_init():
    """The gross premiums paid before the valuation date: float64 [point]; 0 on a policy
    not in force."""
    return model_point_table()["cum_prem_init"].to_numpy(dtype="float64")


def charge_acq_pp_init():
    """The instalment of the acquisition charge struck at issue, which each premium inside
    its window gives up: float64 [point].

    Read on a policy in force with an instalment still to pay, and NaN where its cell is
    blank.
    """
    return model_point_table()["charge_acq_pp_init"].to_numpy(dtype="float64")


def lapse_tax_age_init():
    """The year of life the tax law asks every policy in force to have completed, 62, 60 or
    0 for none: int64 [point].

    Read on a policy in force where a policy year can still be the tax step's; 0 where its
    cell is blank.
    """
    return model_point_table()["lapse_tax_age_init"].fillna(0).to_numpy(dtype="int64")


# ----------------------------------------  the charge scales

def charge_no():
    """The number of every point's tariff, its place in *charge_table.csv*: int64 [point].

    A ``charge_id`` the file lacks is refused, naming every point that carries it.
    """
    table, ids = model_point_table(), charge_table()["charge_id"].tolist()
    bad = table.index[~table["charge_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{charge_file} has no row for the charge_id of point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["charge_id"].map(numbers).to_numpy(dtype="int64")


def alpha_rate():
    """The *Abschluss- und Vertriebskosten* rate on the *Beitragssumme*, by tariff: float64
    [tariff]."""
    return charge_table()["alpha_rate"].to_numpy(dtype="float64")


def alpha_spread_months():
    """The months the acquisition charge is spread over, by tariff: int64 [tariff]."""
    return charge_table()["alpha_spread_months"].to_numpy(dtype="int64")


def beta_rate():
    """The *beitragsbezogene* administration rate, by tariff: float64 [tariff]."""
    return charge_table()["beta_rate"].to_numpy(dtype="float64")


def gamma_rate_ann():
    """The *kapitalbezogene* administration rate a year, by tariff: float64 [tariff]."""
    return charge_table()["gamma_rate_ann"].to_numpy(dtype="float64")


def policy_fee_mth():
    """The monthly *Stückkosten*, by tariff: float64 [tariff]."""
    return charge_table()["policy_fee_mth"].to_numpy(dtype="float64")


def zuzahlung_charge_rate():
    """The *Zuzahlungskosten* rate, by tariff: float64 [tariff]."""
    return charge_table()["zuzahlung_charge_rate"].to_numpy(dtype="float64")


def stornoabzug_rate():
    """The *Stornoabzug* rate, by tariff: float64 [tariff]."""
    return charge_table()["stornoabzug_rate"].to_numpy(dtype="float64")


# ----------------------------------------  the fund scenarios

def scenario_no():
    """The number of every point's return path, its place in *fund_scenario_table.csv*:
    int64 [point].

    A ``scenario_id`` the file lacks is refused, naming every point that carries it.
    """
    table = model_point_table()
    ids = fund_scenario_table()["scenario_id"].unique().tolist()
    bad = table.index[~table["scenario_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{fund_scenario_file} has no scenario for the scenario_id of "
                         f"point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["scenario_id"].map(numbers).to_numpy(dtype="int64")


def gross_return_array():
    """The gross annual fund returns by scenario and year: float64 [scenario, year].

    Column 0, no year, and the years past a scenario's :func:`scenario_last_year` hold NaN,
    which no formula reads.
    """
    table = fund_scenario_table()
    ids = table["scenario_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    years = table["policy_year"].to_numpy(dtype="int64")
    out = np.full((len(ids), int(years.max()) + 1), np.nan)          # noqa: F821
    out[table["scenario_id"].map(numbers).to_numpy(dtype="int64"), years] = table[
        "gross_return_ann"].to_numpy(dtype="float64")
    return out


def ter_array():
    """The fund's TER by scenario and year: float64 [scenario, year], padded as
    :func:`gross_return_array` is."""
    table = fund_scenario_table()
    ids = table["scenario_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    years = table["policy_year"].to_numpy(dtype="int64")
    out = np.full((len(ids), int(years.max()) + 1), np.nan)          # noqa: F821
    out[table["scenario_id"].map(numbers).to_numpy(dtype="int64"), years] = table[
        "ter_ann"].to_numpy(dtype="float64")
    return out


def scenario_last_year():
    """The last year each scenario gives a return for: int64 [scenario]."""
    table = fund_scenario_table()
    last = table.groupby("scenario_id", sort=False)["policy_year"].max()
    return last.to_numpy(dtype="int64")


# ----------------------------------------  mortality, lapse and the Rentenfaktoren

def mort_rate_array():
    """The first-order annual death rates by attained age: float64 [age].

    Padded from 0 with NaN below :func:`mort_age_first`, which no formula reads.
    """
    table = mort_table()
    ages = table["age"].to_numpy(dtype="int64")
    out = np.full(int(ages.max()) + 1, np.nan)                       # noqa: F821
    out[ages] = table["qx_tariff"].to_numpy(dtype="float64")
    return out


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].min())


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].max())


def lapse_rate_array():
    """The annual lapse rates by policy year: float64 [year].

    Element 0, no policy year, holds NaN, which no formula reads.
    """
    table = lapse_table()
    years = table["policy_year"].to_numpy(dtype="int64")
    out = np.full(len(years) + 1, np.nan)                            # noqa: F821
    out[years] = table["lapse_rate"].to_numpy(dtype="float64")
    return out


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for: an int."""
    return len(lapse_table())


def rentenfaktor_no():
    """The number of every point's *Rentenfaktor*, its place in *rentenfaktor_table.csv*:
    int64 [point]; -1 for a ``rentenfaktor_id`` the file lacks.

    No cash flow reads it, so an id the file lacks stops no projection:
    ``Projection.rentenfaktor_guar`` and ``rentenfaktor_curr`` refuse their own point's.
    """
    ids = rentenfaktor_table()["factor_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    place = model_point_table()["rentenfaktor_id"].map(numbers)
    return place.fillna(-1).to_numpy(dtype="int64")


def rentenfaktor_guar_array():
    """The guaranteed *Rentenfaktoren* by factor and age at *Rentenbeginn*: float64
    [factor, age].

    Padded from 0 with NaN below :func:`rentenfaktor_age_first`, which no formula reads.
    """
    table = rentenfaktor_table()
    ids = table["factor_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    ages = table["annuity_age"].to_numpy(dtype="int64")
    out = np.full((len(ids), int(ages.max()) + 1), np.nan)           # noqa: F821
    out[table["factor_id"].map(numbers).to_numpy(dtype="int64"), ages] = table[
        "rentenfaktor_guar"].to_numpy(dtype="float64")
    return out


def rentenfaktor_curr_array():
    """The current *Rentenfaktoren* by factor and age at *Rentenbeginn*: float64
    [factor, age], padded as :func:`rentenfaktor_guar_array` is."""
    table = rentenfaktor_table()
    ids = table["factor_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    ages = table["annuity_age"].to_numpy(dtype="int64")
    out = np.full((len(ids), int(ages.max()) + 1), np.nan)           # noqa: F821
    out[table["factor_id"].map(numbers).to_numpy(dtype="int64"), ages] = table[
        "rentenfaktor_curr"].to_numpy(dtype="float64")
    return out


def rentenfaktor_age_first():
    """The first age at *Rentenbeginn* *rentenfaktor_table.csv* gives a factor for: an
    int."""
    return int(rentenfaktor_table()["annuity_age"].min())


def rentenfaktor_age_last():
    """The last age at *Rentenbeginn* *rentenfaktor_table.csv* gives a factor for: an
    int."""
    return int(rentenfaktor_table()["annuity_age"].max())


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_file = "mort_table.csv"

lapse_file = "lapse_table.csv"

charge_file = "charge_table.csv"

fund_scenario_file = "fund_scenario_table.csv"

rentenfaktor_file = "rentenfaktor_table.csv"

future_horizon_mth = 120

np = ("Module", "numpy")

pd = ("Module", "pandas")
