# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The five input CSVs are read here, **once per model**, and referenced from
:mod:`~.Sofort_DE_SEC.Projection` as ``data``. :mod:`~.Sofort_DE_SEC.Projection` is
parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized Space
reads each file once no matter how many contracts are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/sofortrente/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's IOSpec
machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Sofort_DE_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Four of the tables are Sofort_DE_S's.** The mortality table, the improvement table, the
surplus scale and the *Höchstrechnungszins* history are the files :mod:`~.Sofort_DE_S`
reads, read here in place: one copy of each serves both models, so an edit to one reaches
both, and :mod:`~.Sofort_DE_S`'s ``Data`` says what each holds, what the decrement proxies
are anchored to and what a replacement must preserve. The model point table is this model's
own, ``model_point_table_sec.csv``; it sits beside ``Sofort_DE_S``'s
``model_point_table.csv``, which this model never opens. Every file but the model point
table carries a per-row ``provenance`` column.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

=========================  ============================  ==============================
Reference                  Cells                         File
=========================  ============================  ==============================
model_point_file           model_point_table()           model_point_table_sec.csv
mort_table_file            mort_table()                  mort_table.csv
improvement_file           improvement_table()           improvement_table.csv
surplus_scale_file         surplus_scale_table()         surplus_scale_table.csv
hoechstrechnungszins_file  hoechstrechnungszins_table()  hoechstrechnungszins_table.csv
=========================  ============================  ==============================

.. rubric:: The in-force interface

``policy_count`` and ``duration_mth`` are the two columns of ``basiclife.BasicTerm_SE``.
``policy_count`` is the contracts the point stands for; which of them a point in force
counts goes with the survival of their lives, below. ``duration_mth`` is the number of
**policy months begun before the valuation date**. What falls at the start of a policy month
begun by then is behind the contract, the *Einmalbeitrag* and the acquisition cost with the
first and an instalment with each month one is due in, and is not paid again; month 0 holds
the events of the next policy month. A contract concluded two weeks before the date is 1.
One whose tenth anniversary is the date is 120, and that anniversary's instalment is month
0's; one whose tenth anniversary was two weeks ago is 121, and its next annual instalment
falls at ``t = 11``. 0 is a contract issued on the date and ``-k`` one issued ``k`` months
after it, at most ``future_horizon_mth`` months, 120 as shipped.

Four more hold what a contract in force brings with it, per contract:

========================  ==========================================================
Column                    What a contract in force carries into the valuation date
========================  ==========================================================
annuity_pp_init           The *garantierte Rente* per instalment, as the contract
                          was written, never 0: the annuitant's in full, whoever is
                          alive. ``Sofort_DE_S``'s own column: on a contract not in
                          force, 0 has today's tariff strike the annuity, and a
                          value above 0 is a quoted one
annuity_surp_pp_init      The *Überschussrente* per instalment, the annuitant's in
                          full too, as it stands in the last policy month begun
                          before the valuation date: what was granted at
                          *Rentenbeginn* and the increases declared since, an
                          instalment paid of it or not. 0 where the *Rentenbezug*
                          had not begun by then
lives_if_init_1           The probability that the annuitant is alive at the
                          valuation date: 1 or 0 where an insurer's records say
                          which, a share of the contracts concluded where the point
                          stands for a cohort
lives_if_init_2           The same of the second life
========================  ==========================================================

The last three are 0 on a contract not in force.

The projection pays a survivor ``surv_pct`` of the two instalments. A record that holds the
reduced annuity a survivor is drawing is divided by ``surv_pct`` before it is entered, or it
is reduced twice.

**The deaths are in the shares or in the count, never in both.** With each life given as 1
or 0, ``policy_count`` is the contracts that still owe something. With shares it is the
contracts as concluded, those ended since among them. The two shares of a contract on two
lives are multiplied as independent, which they are not among the contracts still running:
such a group is entered as one row for each state of its lives, both alive, the annuitant
alone, the second life alone.

.. rubric:: What a row may leave blank

A number is asked for where the row's projection, or the tariff that strikes its annuity,
reads it. Elsewhere it is not checked, a blank passes, and the readers hold 0 for it. Two
are read wherever a row gives them, though no cash flow asks for them, and are 0 only where
they are blank. An ``entry_year`` must be a year, and the years of birth must agree with it.
A ``tariff_int_rate`` is handed on as it stands, and ``Projection.check_tariff_int_rate``
holds it to the cap of that year.

=================================  =================================================
Columns                            Asked for on
=================================  =================================================
surv_age, surv_birth_year,         a contract with a second life, ``surv_pct`` above
surv_sex, lives_if_init_2          0
single_prem                        a contract not in force, which pays it, and one
                                   with a refund, which is measured from it
tariff_int_rate, entry_year        a contract whose annuity today's tariff strikes:
                                   not in force, and not quoted one
=================================  =================================================

.. rubric:: What is checked

Each reader checks the file it reads, over the whole of it at once, and the first rule that
fails raises ``ValueError``, naming the file and every point, line or key at fault: a
missing column, a repeated key, a value that is not a number or lies outside its range, a
series of ages with a gap. ``Sofort_DE_S`` met most of these only when a projection reached
them, and read some without a word. Whether a point is still within its contract at the
valuation date, and whether the contract issues it, are rules of the product rather than of
the table, and ``Projection.proj_len`` checks them.

.. rubric:: The vectors

The readers return what the files hold, and no :mod:`~.Sofort_DE_SEC.Projection` cell but
``model_point``, a reporting cell, reads them. The others read the arrays below instead, one
element at a time, a model point's attribute being the element at its position,
``data.entry_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or float64,
which compiles to a typed memoryview, never one of bools, objects or text.

Text the projection needs is decoded here, into the number it selects: the two sexes into a
row of the mortality table, the refund form and the payment timing into 1 or 0, the
*Überschussverwendung* into its opening share and its growth. A table keyed by more than a
number becomes an array indexed by integers, padded from 0, so that the index **is** the
attained age:

========================  =======  ==============  =====================================
Cells                     dtype    Shape           From
========================  =======  ==============  =====================================
point_id()                int64    [point]         the table's index
policy_count()            float64  [point]         ``policy_count``
duration_mth()            int64    [point]         ``duration_mth``
single_prem()             float64  [point]         ``single_prem``
entry_age()               int64    [point]         ``entry_age``
entry_year()              int64    [point]         ``entry_year``
birth_year()              int64    [point]         ``birth_year``
sex_code()                int64    [point]         ``sex``: M 0, F 1
defer_years()             int64    [point]         ``defer_years``
guar_years()              int64    [point]         ``guar_years``
has_refund()              int64    [point]         ``refund_form``, 1 or 0
surv_pct()                float64  [point]         ``surv_pct``
surv_age()                int64    [point]         ``surv_age``
surv_birth_year()         int64    [point]         ``surv_birth_year``
surv_sex_code()           int64    [point]         ``surv_sex``, as ``sex``
payment_freq()            int64    [point]         ``payment_freq``
is_arrears()              int64    [point]         ``payment_timing``, 1 or 0
tariff_int_rate()         float64  [point]         ``tariff_int_rate``
surplus_init_pct()        float64  [point]         ``surplus_form``, joined
surplus_growth()          float64  [point]         ``surplus_form``, joined
max_tariff_int_rate()     float64  [point]         ``entry_year``, joined; infinity
                                                   where the annuity is given and no
                                                   band covers the year
annuity_pp_init()         float64  [point]         its column
annuity_surp_pp_init()    float64  [point]         its column
lives_if_init_1()         float64  [point]         its column
lives_if_init_2()         float64  [point]         its column
mort_rate_array()         float64  [2 basis + sex  *mort_table.csv*
                                   , age]
mort_age_first()          int      scalar          *mort_table.csv*
mort_age_last()           int      scalar          *mort_table.csv*
improve_rate_array()      float64  [basis, age]    *improvement_table.csv*
improve_age_first()       int      scalar          *improvement_table.csv*
improve_age_last()        int      scalar          *improvement_table.csv*
========================  =======  ==============  =====================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Sofort_DE_SEC.Projection`: the compiler types an array cell as a memoryview only
once it has seen that every use of it is an element read, so an array derived here from
another reads the table instead. The padding holds NaN, which no formula reads: the two
:mod:`~.Sofort_DE_SEC.Projection` cells that read a table take an age outside it at the
nearest age it gives, as ``Sofort_DE_S``'s do.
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

    Indexed by ``point_id``.  Six columns are the in-force interface (the Space docstring),
    of which ``annuity_pp_init`` is ``Sofort_DE_S``'s own; the rest are ``Sofort_DE_S``'s,
    but ``duration_mth_init``, which ``duration_mth`` replaces, and ``row_kind``,
    ``source_policy_id`` and ``source_mth``, which record where the generator took each
    shipped row from and which no formula reads.  A number the row need not give is 0 here
    where it is blank or is none its column can hold; an ``entry_year`` and a
    ``tariff_int_rate``, which a check reads wherever they are given, are 0 where they are
    blank alone.

    The checks run over the whole table at once, in this order, and the first that fails
    raises ``ValueError``, naming the column or every point it fails on:

    1. ``future_horizon_mth`` is a whole number of months, 0 or more;
    2. every column a formula reads is present;
    3. every number is one its column can hold, on every row that must give it: whole where
       it is a count of months, years or instalments, below ``2**53`` in size, and finite.
       A *Rechnungszins* is at most 0.2, above every one there has been and below each of
       them in per cent, so that ``1`` written for one per cent is refused.  An
       ``entry_year`` is a year on every row that gives one;
    4. no ``point_id`` appears twice;
    5. ``payment_freq`` is 1, 2, 4 or 12;
    6. a contract in force, ``duration_mth`` above 0, brings a guaranteed annuity above 0,
       and any other brings none of the three columns of an opening state;
    7. a contract whose *Rentenbezug* has not begun before the valuation date, and one
       whose ``surplus_form`` is ``none``, bring no surplus annuity;
    8. a contract in force whose *Rentenbezug* has not begun has a life alive, the
       annuitant or a second life: the death of the last one ended it, its refund paid;
    9. where the row gives an ``entry_year``, ``birth_year`` is it less ``entry_age``, to
       within a year, and ``surv_birth_year`` it less ``surv_age``: a life of another cohort
       reads another generation's mortality.
    """
    name = model_point_file                                          # noqa: F821
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < float("inf") and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or "
                         f"more, not {float(horizon)}")
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    above_0, big, inf = 5e-324, 2.0 ** 53 - 1, float("inf")
    state = ("annuity_surp_pp_init", "lives_if_init_1", "lives_if_init_2")
    paid = " on a policy not in force and on one with a refund"
    struck = " on a policy whose annuity the tariff strikes"
    stated = ", or blank where the annuity is given"
    joint = " on a policy with a second life"
    numbers = (
        ("point_id", -big, big, True, "a whole number", ""),
        ("policy_count", 0.0, inf, False, "a number, 0 or more", ""),
        ("duration_mth", -float(horizon), big, True,
         f"a whole number of months, {-int(horizon)} or more", ""),
        ("annuity_pp_init", 0.0, inf, False, "a number, 0 or more", ""),
        ("surv_pct", 0.0, 1.0, False, "a number from 0 to 1", ""),
        ("single_prem", above_0, inf, False, "a number above 0", paid),
        ("entry_age", 0.0, big, True, "a whole number of years, 0 or more", ""),
        ("entry_year", 1800.0, 2200.0, True, "a whole number from 1800 to 2200", stated),
        ("birth_year", 1800.0, 2200.0, True, "a whole number from 1800 to 2200", ""),
        ("defer_years", 0.0, big, True, "a whole number of years, 0 or more", ""),
        ("guar_years", 0.0, big, True, "a whole number of years, 0 or more", ""),
        ("surv_age", 0.0, big, True, "a whole number of years, 0 or more,", joint),
        ("surv_birth_year", 1800.0, 2200.0, True, "a whole number from 1800 to 2200",
         joint),
        ("payment_freq", 1.0, 12.0, True, "1, 2, 4 or 12", ""),
        ("tariff_int_rate", 0.0, 0.2, False, "a number from 0 to 0.2", struck),
        (state[0], 0.0, inf, False, "a number, 0 or more", ""),
        (state[1], 0.0, 1.0, False, "a number from 0 to 1", ""),
        (state[2], 0.0, 1.0, False, "a number from 0 to 1", joint),
    )
    labels = ("policy_id", "sex", "refund_form", "surv_sex", "payment_timing",
              "surplus_form")
    for column in [rule[0] for rule in numbers] + list(labels):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    values, read = {}, {"": pd.Series(True, index=table.index)}      # noqa: F821
    for column, least, most, whole, rule, where in numbers:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        ok = (v >= least) & (v <= most) & (v < inf)
        if whole:
            ok = ok & (v % 1 == 0)
        bad = table.loc[read[where] & ~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}{where}; it is not at "
                             f"point_id {bad}")
        given = table[column].notna() if column == "tariff_int_rate" else ok
        values[column] = v.where(given, 0).astype("int64" if whole else "float64")
        if column == "surv_pct":
            held = values["duration_mth"] > 0
            read[paid] = ~held | (table["refund_form"] == "full")
            read[struck] = ~held & (values["annuity_pp_init"] == 0)
            read[stated] = read[struck] | table["entry_year"].notna()
            read[joint] = values["surv_pct"] > 0
    repeated = table.loc[values["point_id"].duplicated(), "point_id"].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    rules = [(values["payment_freq"].isin((1, 2, 4, 12)),
              "payment_freq must be 1, 2, 4 or 12"),
             (~held | (values["annuity_pp_init"] > 0),
              "annuity_pp_init must be above 0 on a policy in force")]
    for column in state:
        ok = held | (values[column] == 0)
        if column == state[2]:
            ok = ok | ~read[joint]
        rules.append((ok, f"{column} must be 0 on a policy not in force, duration_mth 0 "
                          f"or less"))
    granted = values[state[0]] > 0
    begun = values["duration_mth"] > 12 * values["defer_years"]
    alive = (values[state[1]] > 0) | (read[joint] & (values[state[2]] > 0))
    rules += [(~granted | begun,
               f"{state[0]} must be 0 where the Rentenbezug has not begun before the "
               f"valuation date"),
              (~granted | (table["surplus_form"] != "none"),
               f"{state[0]} must be 0 where surplus_form is none"),
              (~held | begun | alive,
               f"{state[1]} must be above 0 where the Rentenbezug has not begun before "
               f"the valuation date and no second life is alive")]
    dated = values["entry_year"] > 0
    for years, born, there in (("entry_age", "birth_year", dated),
                               ("surv_age", "surv_birth_year", dated & read[joint])):
        off = values["entry_year"] - values[years] - values[born]
        rules.append((~there | (off.abs() <= 1),
                      f"{born} must be entry_year less {years}, to within a year"))
    for ok, rule in rules:
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not at point_id {bad}")
    return table.assign(**values).set_index("point_id")


def mort_table():
    """The annual death rates by basis, sex and age, read from *mort_table.csv* and checked.

    ``Sofort_DE_S``'s table, a **[std]** proxy standing in for DAV 2004 R, which is
    proprietary and is cited by name rather than shipped.  The unisex series the tariff is
    struck on is computed from the two sexes, and is no row.  Refused, naming the lines, the
    header line 1: a missing column, a basis other than FIRST or SECOND, a sex other than M
    or F, an age that is not a whole number from 0 to 150, a rate that is not a number from
    0 to 1; and, naming the series, one of the four whose ages do not run over the file's
    whole range without a gap or a repeat.
    """
    name = mort_table_file                                           # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("basis", "sex", "age", "mort_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["mort_rate"], errors="coerce")        # noqa: F821
    for ok, rule in (
            (table["basis"].isin(("FIRST", "SECOND")),
             "basis must be FIRST or SECOND; it is not"),
            (table["sex"].isin(("M", "F")), "sex must be M or F; it is not"),
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150; it is not"),
            ((rate >= 0) & (rate <= 1), "mort_rate must be a number from 0 to 1; it is "
                                        "not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    table = table.assign(age=age.astype("int64"), mort_rate=rate.astype("float64"))
    ages = list(range(int(age.min()), int(age.max()) + 1))
    for basis in ("FIRST", "SECOND"):
        for sex in ("M", "F"):
            rows = table[(table["basis"] == basis) & (table["sex"] == sex)]
            if sorted(rows["age"].tolist()) != ages:
                raise ValueError(f"{name}: the ages of {basis}, {sex} must run from "
                                 f"{ages[0]} to {ages[-1]} without a gap or a repeat")
    return table


def improvement_table():
    """The annual mortality improvement rates, from *improvement_table.csv*, checked.

    ``Sofort_DE_S``'s file, the **[std]** *Trendfunktion* of its generational surface, by
    basis and age.  Refused as :func:`mort_table` refuses: a missing column, a basis other
    than FIRST or SECOND, an age that is not a whole number from 0 to 150, a rate that is
    not a number from -0.5 to 0.5, and a basis whose ages leave a gap.  The bound keeps the
    power of ``1 - rate`` finite and above 0 at every year of birth the model point table
    can hold; the shipped rates lie between 0 and 0.01875.
    """
    name = improvement_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("basis", "age", "improve_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["improve_rate"], errors="coerce")     # noqa: F821
    for ok, rule in (
            (table["basis"].isin(("FIRST", "SECOND")),
             "basis must be FIRST or SECOND; it is not"),
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150; it is not"),
            ((rate >= -0.5) & (rate <= 0.5),
             "improve_rate must be a number from -0.5 to 0.5; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    table = table.assign(age=age.astype("int64"), improve_rate=rate.astype("float64"))
    ages = list(range(int(age.min()), int(age.max()) + 1))
    for basis in ("FIRST", "SECOND"):
        if sorted(table.loc[table["basis"] == basis, "age"].tolist()) != ages:
            raise ValueError(f"{name}: the ages of {basis} must run from {ages[0]} to "
                             f"{ages[-1]} without a gap or a repeat")
    return table


def surplus_scale_table():
    """The *Überschussverwendung* scale by form, from *surplus_scale_table.csv*, checked.

    ``Sofort_DE_S``'s file, entirely **[std]**, indexed by ``surplus_form``:
    ``surplus_init_pct``, the *Überschussrente* at *Rentenbeginn* as a share of the
    *garantierte Rente*, and ``surplus_growth``, its yearly increase.  Refused, naming the
    form: a missing column, a repeated form, a share that is not a number from 0 to 1, and
    a growth that is not a number from -0.2 to 0.2, bounds a scale in per cent breaks.
    """
    name = surplus_scale_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("surplus_form", "surplus_init_pct", "surplus_growth"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    share = pd.to_numeric(table["surplus_init_pct"], errors="coerce")  # noqa: F821
    growth = pd.to_numeric(table["surplus_growth"], errors="coerce")  # noqa: F821
    for ok, rule in (
            (~table["surplus_form"].duplicated(),
             "surplus_form must appear once; it does not"),
            ((share >= 0) & (share <= 1),
             "surplus_init_pct must be a number from 0 to 1; it is not"),
            ((growth >= -0.2) & (growth <= 0.2),
             "surplus_growth must be a number from -0.2 to 0.2; it is not")):
        bad = table.loc[~ok, "surplus_form"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule} at surplus_form {bad}")
    return table.assign(surplus_init_pct=share, surplus_growth=growth).set_index(
        "surplus_form")


def hoechstrechnungszins_table():
    """The *Höchstrechnungszins* by year of *Vertragsbeginn*, checked.

    ``Sofort_DE_S``'s *hoechstrechnungszins_table.csv*: bands of years, ``year_from`` to
    ``year_to``, with ``max_rate`` the cap in force.  A contract's cap is the one of its own
    vintage and stays with it, so a contract in force is checked against its year and not
    against today's.  Refused, naming the lines: a missing column, a year that is not a
    whole number, a rate that is not a number from 0 to 1, and a band that ends before it
    begins or does not begin in the year after the band before it ended.
    """
    name = hoechstrechnungszins_file                                 # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("year_from", "year_to", "max_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    first = pd.to_numeric(table["year_from"], errors="coerce")       # noqa: F821
    last = pd.to_numeric(table["year_to"], errors="coerce")          # noqa: F821
    rate = pd.to_numeric(table["max_rate"], errors="coerce")         # noqa: F821
    for ok, rule in (
            ((first >= 0) & (first <= 9999) & (first % 1 == 0),
             "year_from must be a whole number from 0 to 9999; it is not"),
            ((last >= first) & (last <= 9999) & (last % 1 == 0),
             "year_to must be a whole number from year_from to 9999; it is not"),
            ((rate >= 0) & (rate <= 1), "max_rate must be a number from 0 to 1; it is not"),
            ((first == last.shift(1) + 1) | (first.index == 0),
             "a band must begin in the year after the band before it; it does not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    return table.assign(year_from=first.astype("int64"), year_to=last.astype("int64"),
                        max_rate=rate.astype("float64"))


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
    """The ``duration_mth`` of every model point, in whole months: int64 [point]."""
    return model_point_table()["duration_mth"].to_numpy(dtype="int64")


def single_prem():
    """The *Einmalbeitrag* of every model point: float64 [point]; 0 on a contract in force
    without a refund that leaves it blank."""
    return model_point_table()["single_prem"].to_numpy(dtype="float64")


def entry_age():
    """The annuitant's *Eintrittsalter* on every model point: int64 [point]."""
    return model_point_table()["entry_age"].to_numpy(dtype="int64")


def entry_year():
    """The calendar year of *Vertragsbeginn* of every model point: int64 [point]; 0 where
    the annuity is given and the year left blank."""
    return model_point_table()["entry_year"].to_numpy(dtype="int64")


def birth_year():
    """The annuitant's year of birth, the cohort, on every model point: int64 [point]."""
    return model_point_table()["birth_year"].to_numpy(dtype="int64")


def sex_code():
    """Every annuitant's ``sex``, M 0 and F 1, the codes ``Projection`` names: int64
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


def defer_years():
    """The *Aufschubzeit* of every model point in years: int64 [point]."""
    return model_point_table()["defer_years"].to_numpy(dtype="int64")


def guar_years():
    """The *Rentengarantiezeit* of every model point in years: int64 [point]."""
    return model_point_table()["guar_years"].to_numpy(dtype="int64")


def has_refund():
    """Whether each model point carries the *Kapitalrückgewähr*: int64 [point], 1 for
    ``full`` and 0 for ``none``.

    Any other ``refund_form`` is refused, naming every point that carries it.  An int, not a
    bool: a numpy bool array compiles as a Python object, not a memoryview.
    """
    table = model_point_table()
    codes = {"full": 1, "none": 0}
    bad = table.index[~table["refund_form"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: refund_form must be none or full; it is not "
                         f"at point_id {bad}")
    return table["refund_form"].map(codes).to_numpy(dtype="int64")


def surv_pct():
    """The *Hinterbliebenenrente* of every model point as a share of the annuity, 0 where
    none was bought: float64 [point]."""
    return model_point_table()["surv_pct"].to_numpy(dtype="float64")


def surv_age():
    """The second life's *Eintrittsalter* on every model point: int64 [point].  Read where
    ``surv_pct`` is above 0, and 0 where a contract without a second life leaves it
    blank."""
    return model_point_table()["surv_age"].to_numpy(dtype="int64")


def surv_birth_year():
    """The second life's year of birth on every model point: int64 [point], read and left
    blank as :func:`surv_age` is."""
    return model_point_table()["surv_birth_year"].to_numpy(dtype="int64")


def surv_sex_code():
    """Every second life's ``surv_sex``, M 0 and F 1, and 0 where there is none: int64
    [point].

    Anything but M or F is refused where ``surv_pct`` is above 0, naming every point that
    carries it.  On any other point the column is not read.
    """
    table = model_point_table()
    codes = {"M": 0, "F": 1}
    bad = table.index[(table["surv_pct"] > 0)
                      & ~table["surv_sex"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: surv_sex must be M or F where surv_pct is "
                         f"above 0; it is not at point_id {bad}")
    return table["surv_sex"].map(codes).fillna(0).to_numpy(dtype="int64")


def payment_freq():
    """The instalments a year of every model point, 1, 2, 4 or 12: int64 [point]."""
    return model_point_table()["payment_freq"].to_numpy(dtype="int64")


def is_arrears():
    """Whether each model point's instalments fall in arrears: int64 [point], 1 for
    ``arrears``, *nachschüssig*, and 0 for ``advance``, *vorschüssig*.

    Any other ``payment_timing`` is refused, naming every point that carries it.
    """
    table = model_point_table()
    codes = {"arrears": 1, "advance": 0}
    bad = table.index[~table["payment_timing"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: payment_timing must be advance or arrears; "
                         f"it is not at point_id {bad}")
    return table["payment_timing"].map(codes).to_numpy(dtype="int64")


def tariff_int_rate():
    """The *Rechnungszins* of every model point's own tariff: float64 [point]; 0 where the
    annuity is given and the rate left blank, and otherwise as the table gives it."""
    return model_point_table()["tariff_int_rate"].to_numpy(dtype="float64")


def surplus_init_pct():
    """The *Überschussrente* at *Rentenbeginn*, as a share of the *garantierte Rente*:
    float64 [point].

    ``surplus_form`` joined to *surplus_scale_table.csv*; a form the table lacks is refused,
    naming every point that carries it.
    """
    table, scale = model_point_table(), surplus_scale_table()
    bad = table.index[~table["surplus_form"].isin(scale.index)].tolist()
    if bad:
        raise ValueError(f"{surplus_scale_file} has no row for the surplus_form of "
                         f"point_id {bad}")
    return table["surplus_form"].map(scale["surplus_init_pct"]).to_numpy(dtype="float64")


def surplus_growth():
    """The yearly increase of the *Überschussrente* of every model point's form: float64
    [point].

    Joined and refused as :func:`surplus_init_pct` is.
    """
    table, scale = model_point_table(), surplus_scale_table()
    bad = table.index[~table["surplus_form"].isin(scale.index)].tolist()
    if bad:
        raise ValueError(f"{surplus_scale_file} has no row for the surplus_form of "
                         f"point_id {bad}")
    return table["surplus_form"].map(scale["surplus_growth"]).to_numpy(dtype="float64")


def max_tariff_int_rate():
    """The *Höchstrechnungszins* of every model point's own vintage: float64 [point].

    ``entry_year`` joined to the band of *hoechstrechnungszins_table.csv* that covers it.
    Where today's tariff strikes the annuity, a year no band covers is refused, naming every
    point that carries it.  Where the annuity is given, as on every contract in force, such
    a year, or a blank, has no cap the file records, and the rate is held to none: infinity.
    A contract older than the file's first band must not fail the others' check.
    """
    table, bands = model_point_table(), hoechstrechnungszins_table()
    year = table["entry_year"].to_numpy(dtype="int64")
    place = np.searchsorted(                                         # noqa: F821
        bands["year_from"].to_numpy(dtype="int64"), year, side="right") - 1
    known = (place >= 0) & (year <= int(bands["year_to"].iloc[-1]))
    struck = ((table["duration_mth"] <= 0) & (table["annuity_pp_init"] == 0)).to_numpy()
    bad = table.index[struck & ~known].tolist()
    if bad:
        raise ValueError(f"{hoechstrechnungszins_file} has no band for the entry_year of "
                         f"point_id {bad}")
    return np.where(known, bands["max_rate"].to_numpy(dtype="float64")[place],  # noqa: F821
                    np.inf)                                          # noqa: F821


def annuity_pp_init():
    """The *garantierte Rente* per instalment a model point is given: float64 [point].

    What a contract in force was written at, the annuitant's instalment in full, whoever is
    alive.  On any other, 0 where today's tariff strikes it, and a quoted annuity otherwise.
    """
    return model_point_table()["annuity_pp_init"].to_numpy(dtype="float64")


def annuity_surp_pp_init():
    """The *Überschussrente* per instalment in the last policy month begun before the
    valuation date: float64 [point].

    The annuitant's in full, whoever is alive.  0 where the *Rentenbezug* had not begun by
    then, and on a contract not in force.
    """
    return model_point_table()["annuity_surp_pp_init"].to_numpy(dtype="float64")


def lives_if_init_1():
    """The probability that the annuitant is alive at the valuation date: float64 [point];
    0 on a contract not in force, whose lives are all alive when it is issued.

    1 or 0 of contracts that still owe something, or the share alive of contracts as they
    were concluded (the Space docstring).
    """
    return model_point_table()["lives_if_init_1"].to_numpy(dtype="float64")


def lives_if_init_2():
    """The probability that the second life is alive at the valuation date: float64 [point];
    0 on a contract not in force.  Read where ``surv_pct`` is above 0."""
    return model_point_table()["lives_if_init_2"].to_numpy(dtype="float64")


def mort_rate_array():
    """The death rates by basis, sex and age: float64 [row, age].

    Row ``2 basis + sex``, basis FIRST 0 and SECOND 1 and sex M 0 and F 1, the codes
    ``Projection`` names, and column the attained age, padded from 0 with NaN below
    :func:`mort_age_first`, which no formula reads.
    """
    table = mort_table()
    row = (2 * (table["basis"] == "SECOND") + (table["sex"] == "F")).to_numpy(
        dtype="int64")
    out = np.full((4, int(table["age"].max()) + 1), np.nan)          # noqa: F821
    out[row, table["age"].to_numpy(dtype="int64")] = table["mort_rate"].to_numpy(
        dtype="float64")
    return out


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].min())


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, the closing row: an int."""
    return int(mort_table()["age"].max())


def improve_rate_array():
    """The mortality improvement rates by basis and age: float64 [basis, age], padded as
    :func:`mort_rate_array` is."""
    table = improvement_table()
    row = (table["basis"] == "SECOND").to_numpy(dtype="int64")
    out = np.full((2, int(table["age"].max()) + 1), np.nan)          # noqa: F821
    out[row, table["age"].to_numpy(dtype="int64")] = table["improve_rate"].to_numpy(
        dtype="float64")
    return out


def improve_age_first():
    """The first attained age *improvement_table.csv* gives a rate for: an int."""
    return int(improvement_table()["age"].min())


def improve_age_last():
    """The last attained age *improvement_table.csv* gives a rate for: an int."""
    return int(improvement_table()["age"].max())


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

improvement_file = "improvement_table.csv"

surplus_scale_file = "surplus_scale_table.csv"

hoechstrechnungszins_file = "hoechstrechnungszins_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
