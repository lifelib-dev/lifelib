# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The six input CSVs are read here, **once per model**, and referenced from
:mod:`~.RLV_DE_SEC.Projection` as ``data``. :mod:`~.RLV_DE_SEC.Projection` is parameterized
by ``idx``, the position of a model point in the table, so each ``Projection[i]`` is a
separate ItemSpace with its own cells cache; if the readers lived there, every model point
would re-read every file. Holding them in an unparameterized Space reads each file once no
matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/risikolebensversicherung/``, rather than data stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values —
so a diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``RLV_DE_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

**Five of the tables are RLV_DE_S's.** The mortality table, the two schedules, the lapse
table and the *Ratenzahlungszuschlag* are the files :mod:`~.RLV_DE_S` reads, read here in
place: one copy of each serves both models, so an edit to one reaches both, and
:mod:`~.RLV_DE_S`'s ``Data`` says what each holds and what a replacement must preserve. The
model point table is this model's own, ``model_point_table_sec.csv``; it sits beside
``RLV_DE_S``'s ``model_point_table.csv``, which this model never opens. Every file but the
model point table carries a per-row ``provenance`` column.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

========================  ============================  ==========================
Reference                 Cells                         File
========================  ============================  ==========================
model_point_file          model_point_table()           model_point_table_sec.csv
mort_table_file           mort_table()                  mort_table.csv
benefit_schedule_file     benefit_schedule()            benefit_schedule.csv
nvg_schedule_file         nvg_schedule()                nvg_schedule.csv
lapse_file                lapse_table()                 lapse_table.csv
freq_loading_file         freq_loading_table()          freq_loading_table.csv
========================  ============================  ==========================

.. rubric:: The in-force interface

``policy_count`` and ``duration_mth`` are the two columns of ``basiclife.BasicTerm_SE``: the
policies the point stands for, and the policy months **begun before the valuation date**.
A policy issued on that date is 0; one issued two weeks before it is 1, its first premium
behind it; one whose tenth anniversary it is, 120, and one whose tenth anniversary was two
weeks before it, 121. A policy issued ``k`` months after it is ``-k``, ``k`` at most
``future_horizon_mth``, 120 as shipped. Five more hold what a policy in force brings with
it, per policy, and are 0 on any other:

============================  =====================================================
Column                        What a policy in force carries into the valuation date
============================  =====================================================
prem_gross_level_pp_init      The guaranteed level *Bruttobeitrag* a year, struck at
                              issue, before the *Ratenzahlungszuschlag*
prem_freq_load_init           The *Ratenzahlungszuschlag* multiplier it was written
                              with, 1.05 for 5 per cent
risk_margin_rate_init         The mortality margin of the tariff it was written on, as
                              a share of that *Bruttobeitrag*, which the declaration
                              returns a part of
prem_paid_pp_init             The annual *Zahlbeitrag*, surcharge included, of the
                              policy year under way; where ``duration_mth`` is a
                              multiple of 12, of the one month 0 closes behind it
lapse_cum_init                The share of the issued cohort lapses have taken, deaths
                              left out
============================  =====================================================

The premium columns are asked for while the paying term runs, and read by nothing once it is
over.

.. rubric:: What is checked

Each reader checks the file it reads, over the whole of it at once, and the first rule that
fails raises ``ValueError``, naming the file and every point, line or key at fault: a
missing column, a repeated key, a value that is not a number or lies outside its range, a
schedule whose policy years leave a gap, an opening state that contradicts itself.
``RLV_DE_S`` met most of these only when a projection reached them, and read some without a
word. The second life's columns are asked of a point of two lives alone, and may hold
anything on any other. Whether a point is still in cover at the valuation date, and whether
the contract issues it, are rules of the product rather than of the table, and
``Projection.proj_len`` checks them.

.. rubric:: The vectors

The readers return what the files hold, and no :mod:`~.RLV_DE_SEC.Projection` cell but
``model_point``, a reporting cell, reads them. The others read the arrays below instead, one
element at a time, a model point's attribute being the element at its position,
``data.issue_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or float64,
which compiles to a typed memoryview, never one of bools, objects or text.

Text the projection needs is decoded here, into the number it selects: sex and smoker status
into the row of the mortality table, the *Zahlweise* into its instalments and its surcharge,
a schedule id into the number of its schedule. A table keyed by more than a number becomes
an array indexed by integers, padded from 0, so that the index **is** the attained age or
the contractual policy year:

==========================  =======  ==================  ==============================
Cells                       dtype    Shape               From
==========================  =======  ==================  ==============================
point_id()                  int64    [point]             the table's index
policy_count()              float64  [point]             ``policy_count``
duration_mth()              int64    [point]             ``duration_mth``
issue_age()                 int64    [point]             ``issue_age``
issue_age2()                int64    [point]             ``issue_age2``
sex_code()                  int64    [point]             ``sex``: M 0, F 1
smoker_code()               int64    [point]             ``smoker``: N 0, R 1
smoker2_code()              int64    [point]             ``smoker2``, the same
lives()                     int64    [point]             ``lives``
sum_assured()               float64  [point]             ``sum_assured``
policy_term()               int64    [point]             ``policy_term``
prem_term()                 int64    [point]             ``prem_term``
rating_factor()             float64  [point]             ``rating_factor``
has_surplus()               int64    [point]             ``surplus_form``, 1 or 0
instalments()               int64    [point]             ``prem_freq``, joined
prem_freq_load()            float64  [point]             ``prem_freq``, joined
prem_gross_level_pp_init()  float64  [point]             its column
prem_freq_load_init()       float64  [point]             its column
risk_margin_rate_init()     float64  [point]             its column
prem_paid_pp_init()         float64  [point]             its column
lapse_cum_init()            float64  [point]             its column
mort_table_no()             int64    [point]             ``mort_table_id``, numbered
mort_table_array()          float64  [4 table + 2 sex    *mort_table.csv*
                                     + smoker, age]
mort_age_first()            int      scalar              *mort_table.csv*
mort_age_last()             int      scalar              *mort_table.csv*
benefit_schedule_no()       int64    [point]             the id, numbered
benefit_schedule_array()    float64  [schedule, year]    *benefit_schedule.csv*
benefit_last_year()         int64    [schedule]          *benefit_schedule.csv*
nvg_schedule_no()           int64    [point]             the id, numbered
nvg_schedule_array()        float64  [schedule, year]    *nvg_schedule.csv*
nvg_last_year()             int64    [schedule]          *nvg_schedule.csv*
lapse_rate_array()          float64  [year]              *lapse_table.csv*
lapse_last_year()           int      scalar              *lapse_table.csv*
==========================  =======  ==================  ==============================

**An array is read by element, never whole,** in this Space as in
:mod:`~.RLV_DE_SEC.Projection`: the compiler types an array cell as a memoryview only once
it has seen that every use of it is an element read, so an array derived here from another
reads the table instead. The padding holds NaN, which no formula reads: the one
:mod:`~.RLV_DE_SEC.Projection` cell that reads a table refuses an age or a year outside it,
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
    docstring); the rest are ``RLV_DE_S``'s, but ``duration_y`` and ``issue_date``, which
    ``duration_mth`` replaces, and ``row_kind``, ``source_policy_id`` and ``source_mth``,
    which record where the generator took each shipped row from and which no formula reads.

    The checks run over the whole table at once, in this order, and the first that fails
    raises ``ValueError``, naming the column or every point it fails on:

    1. ``future_horizon_mth`` is a whole number of months, 0 or more;
    2. every column a formula reads is present;
    3. every number is one its column can hold, whole where it is a count of months, years
       or lives, below ``2**53`` in size, and finite; ``issue_age2`` on a point of two lives
       alone;
    4. no ``point_id`` appears twice;
    5. ``prem_term`` is at most ``policy_term``;
    6. a policy in force, ``duration_mth`` above 0, whose paying term runs brings a premium
       and its surcharge, both above 0; a bill above 0 and no more than the two make, and no
       less where ``surplus_form`` is ``keine``; and, where a bill below them is to be
       declared anew at a later anniversary, a mortality margin above 0.  An amount within
       1 per cent passes, as one rounded to the cent must;
    7. a policy not in force brings none of the five columns of an opening state.
    """
    name = model_point_file                                          # noqa: F821
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < float("inf") and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or "
                         f"more, not {float(horizon)}")
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    above_0, big, inf = 5e-324, 2.0 ** 53 - 1, float("inf")
    state = ("prem_gross_level_pp_init", "prem_freq_load_init", "risk_margin_rate_init",
             "prem_paid_pp_init", "lapse_cum_init")
    numbers = (
        ("point_id", -big, big, True, "a whole number"),
        ("policy_count", 0.0, inf, False, "a number, 0 or more"),
        ("duration_mth", -float(horizon), big, True,
         f"a whole number of months, {-int(horizon)} or more"),
        ("issue_age", 0.0, big, True, "a whole number of years, 0 or more"),
        ("sum_assured", above_0, inf, False, "a number above 0"),
        ("policy_term", 1.0, big, True, "a whole number of years, 1 or more"),
        ("prem_term", 1.0, big, True, "a whole number of years, 1 or more"),
        ("lives", 1.0, 2.0, True, "1 or 2"),
        ("issue_age2", 0.0, big, True, "a whole number of years, 0 or more"),
        ("rating_factor", 1.0, 10.0, False, "a number from 1 to 10"),
        (state[0], 0.0, inf, False, "a number, 0 or more"),
        (state[1], 0.0, 2.0 - 2.0 ** -52, False, "a number from 0 to below 2"),
        (state[2], 0.0, 1.0 - 2.0 ** -53, False, "a number from 0 to below 1"),
        (state[3], 0.0, inf, False, "a number, 0 or more"),
        (state[4], 0.0, 1.0 - 2.0 ** -53, False, "a number from 0 to below 1"),
    )
    labels = ("policy_id", "sex", "smoker", "premium_form", "prem_freq",
              "benefit_schedule_id", "nvg_schedule_id", "surplus_form", "smoker2",
              "mort_table_id")
    for column in [rule[0] for rule in numbers] + list(labels):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    values = {}
    for column, least, most, whole, rule in numbers:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        ok = (v >= least) & (v <= most) & (v < inf)
        if whole:
            ok = ok & (v % 1 == 0)
        if column == "issue_age2":
            ok = ok | (values["lives"] == 1)
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not at point_id "
                             f"{bad}")
        values[column] = v
    repeated = table.loc[values["point_id"].duplicated(), "point_id"].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    mth, years = values["duration_mth"], values["prem_term"]
    level, load, margin, paid = (values[column] for column in state[:4])
    held, full = mth > 0, level * load
    paying, renews = held & (mth < 12 * years), held & (mth <= 12 * (years - 1))
    rules = [
        (years <= values["policy_term"], "prem_term must be policy_term or less"),
        (~paying | (level > 0),
         f"{state[0]} must be above 0 on a policy in force whose paying term runs"),
        (~paying | (load > 0),
         f"{state[1]} must be above 0 on a policy in force whose paying term runs"),
        (~paying | ((paid > 0) & (paid <= 1.01 * full)),
         f"{state[3]} must be above 0 and at most the guaranteed premium, {state[0]} "
         f"times {state[1]}, on a policy in force whose paying term runs"),
        (~paying | (table["surplus_form"] != "keine") | (paid >= 0.99 * full),
         f"{state[3]} must be the guaranteed premium, {state[0]} times {state[1]}, where "
         f"surplus_form is keine"),
        (~renews | (margin > 0) | (paid >= 0.99 * full),
         f"{state[2]} must be above 0 where {state[3]} is below the guaranteed premium and "
         f"the paying term runs past the next anniversary")]
    for column in state:
        rules.append((held | (values[column] == 0),
                      f"{column} must be 0 on a policy not in force, duration_mth 0 or "
                      f"less"))
    for ok, rule in rules:
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not at point_id {bad}")
    return table.set_index("point_id")


def mort_table():
    """The second-order annual death rates, read from *mort_table.csv* and checked.

    ``RLV_DE_S``'s table, a **[std]** Gompertz proxy standing in for DAV 2008 T, which is
    proprietary and is cited by name rather than shipped.  Refused, naming the lines, the
    header line 1: a missing column, a blank ``table_id``, a sex other than M or F, a smoker
    status other than N or R, an age that is not a whole number from 0 to 150, a rate that
    is not a number from 0 to 1; and, naming the key, a table whose ages do not run, for
    each sex and smoker status, over the file's whole range without a gap or a repeat.
    """
    name = mort_table_file                                           # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("table_id", "sex", "smoker", "age", "mort_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["mort_rate"], errors="coerce")        # noqa: F821
    for ok, rule in (
            (table["table_id"].notna(), "table_id must not be blank; it is"),
            (table["sex"].isin(("M", "F")), "sex must be M or F; it is not"),
            (table["smoker"].isin(("N", "R")), "smoker must be N or R; it is not"),
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150; it is not"),
            ((rate >= 0) & (rate <= 1), "mort_rate must be a number from 0 to 1; it is "
                                        "not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    table = table.assign(age=age.astype("int64"), mort_rate=rate.astype("float64"))
    ages = list(range(int(age.min()), int(age.max()) + 1))
    for table_id in table["table_id"].unique().tolist():
        for sex in ("M", "F"):
            for smoker in ("N", "R"):
                rows = table[(table["table_id"] == table_id) & (table["sex"] == sex)
                             & (table["smoker"] == smoker)]
                if sorted(rows["age"].tolist()) != ages:
                    raise ValueError(
                        f"{name}: the ages of table {table_id}, {sex}, {smoker} must run "
                        f"from {ages[0]} to {ages[-1]} without a gap or a repeat")
    return table


def benefit_schedule():
    """The *Versicherungssumme* factors, read from *benefit_schedule.csv* and checked.

    ``RLV_DE_S``'s file, keyed by schedule id and **1-based** policy year.  Refused, naming
    the lines or the schedule: a missing column, a blank id, a factor that is not a number,
    0 or more, and a schedule whose policy years do not run from 1 without a gap or a
    repeat.
    """
    name = benefit_schedule_file                                     # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("schedule_id", "policy_year", "benefit_factor"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    year = pd.to_numeric(table["policy_year"], errors="coerce")      # noqa: F821
    factor = pd.to_numeric(table["benefit_factor"], errors="coerce")  # noqa: F821
    for ok, rule in (
            (table["schedule_id"].notna(), "schedule_id must not be blank; it is"),
            ((factor >= 0) & (factor < float("inf")),
             "benefit_factor must be a number, 0 or more; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    table = table.assign(policy_year=year, benefit_factor=factor.astype("float64"))
    for schedule_id in table["schedule_id"].unique().tolist():
        years = year[table["schedule_id"] == schedule_id].tolist()
        if sorted(years) != list(range(1, len(years) + 1)):
            raise ValueError(f"{name}: the policy years of schedule {schedule_id} must run "
                             f"from 1 without a gap or a repeat")
    return table


def nvg_schedule():
    """The *Nachversicherungsgarantie* multipliers, from *nvg_schedule.csv*, checked.

    ``RLV_DE_S``'s file, keyed by schedule id and **1-based** policy year, each value the
    cumulative multiplier on the initial sum, checked as :func:`benefit_schedule` is.
    """
    name = nvg_schedule_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("nvg_id", "policy_year", "sum_uplift"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    year = pd.to_numeric(table["policy_year"], errors="coerce")      # noqa: F821
    uplift = pd.to_numeric(table["sum_uplift"], errors="coerce")     # noqa: F821
    for ok, rule in (
            (table["nvg_id"].notna(), "nvg_id must not be blank; it is"),
            ((uplift >= 0) & (uplift < float("inf")),
             "sum_uplift must be a number, 0 or more; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    table = table.assign(policy_year=year, sum_uplift=uplift.astype("float64"))
    for nvg_id in table["nvg_id"].unique().tolist():
        years = year[table["nvg_id"] == nvg_id].tolist()
        if sorted(years) != list(range(1, len(years) + 1)):
            raise ValueError(f"{name}: the policy years of schedule {nvg_id} must run from "
                             f"1 without a gap or a repeat")
    return table


def lapse_table():
    """The annual lapse rates by **1-based** policy year, from *lapse_table.csv*, checked.

    ``RLV_DE_S``'s file, entirely **[std]**.  Refused: a missing column, a rate that is not
    a number from 0 to 1, naming the lines, and policy years that do not run from 1 without
    a gap or a repeat.  The final policy year's zero is ``Projection.lapse_rate``'s, not the
    table's.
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


def freq_loading_table():
    """The *Ratenzahlungszuschlag* and instalments by *Zahlweise*, checked.

    ``RLV_DE_S``'s *freq_loading_table.csv*, indexed by ``prem_freq``.  Refused, naming the
    *Zahlweise*: a missing column, a repeated one, a number of instalments that does not
    divide the 12 months of a year, and a multiplier that is not a number above 0.
    """
    name = freq_loading_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("prem_freq", "instalments", "prem_freq_load"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    count = pd.to_numeric(table["instalments"], errors="coerce")     # noqa: F821
    load = pd.to_numeric(table["prem_freq_load"], errors="coerce")   # noqa: F821
    for ok, rule in (
            (~table["prem_freq"].duplicated(), "prem_freq must appear once; it does not"),
            (count.isin((1, 2, 3, 4, 6, 12)),
             "instalments must divide the 12 months of a year; it does not"),
            ((load > 0) & (load < float("inf")),
             "prem_freq_load must be a number above 0; it is not")):
        bad = table.loc[~ok, "prem_freq"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule} at prem_freq {bad}")
    return table.assign(instalments=count, prem_freq_load=load).set_index("prem_freq")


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
    """The *Eintrittsalter* of every point's first life: int64 [point]."""
    return model_point_table()["issue_age"].to_numpy(dtype="int64")


def issue_age2():
    """The *Eintrittsalter* of every point's second life, 0 for a single life, whose column
    may hold anything: int64 [point]."""
    table = model_point_table()
    age = pd.to_numeric(table["issue_age2"], errors="coerce")        # noqa: F821
    return age.where(table["lives"] == 2, 0).to_numpy(dtype="int64")


def sex_code():
    """Every point's ``sex``, M 0 and F 1, the codes ``Projection`` names: int64 [point].

    Any other is refused, naming every point that carries it.
    """
    table = model_point_table()
    codes = {"M": 0, "F": 1}
    bad = table.index[~table["sex"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: sex must be M or F; it is not at point_id "
                         f"{bad}")
    return table["sex"].map(codes).to_numpy(dtype="int64")


def smoker_code():
    """Every point's ``smoker``, N 0 and R 1, the codes ``Projection`` names: int64 [point].

    Any other is refused, naming every point that carries it.
    """
    table = model_point_table()
    codes = {"N": 0, "R": 1}
    bad = table.index[~table["smoker"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: smoker must be N or R; it is not at "
                         f"point_id {bad}")
    return table["smoker"].map(codes).to_numpy(dtype="int64")


def smoker2_code():
    """Every point's ``smoker2``, N 0 and R 1, and 0 for a single life: int64 [point].

    A point of two lives that carries any other is refused by name; a single life's may
    hold anything, ``-`` in the shipped table.
    """
    table = model_point_table()
    codes, two = {"N": 0, "R": 1}, table["lives"] == 2
    bad = table.index[two & ~table["smoker2"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: smoker2 must be N or R on a point of two "
                         f"lives; it is not at point_id {bad}")
    return table["smoker2"].map(codes).where(two, 0).to_numpy(dtype="int64")


def lives():
    """The number of lives of every model point, 1 or 2: int64 [point]."""
    return model_point_table()["lives"].to_numpy(dtype="int64")


def sum_assured():
    """The initial *Versicherungssumme* of every model point: float64 [point]."""
    return model_point_table()["sum_assured"].to_numpy(dtype="float64")


def policy_term():
    """The *Versicherungsdauer* of every model point in years: int64 [point]."""
    return model_point_table()["policy_term"].to_numpy(dtype="int64")


def prem_term():
    """The *Beitragszahlungsdauer* of every model point in years: int64 [point].

    ``premium_form`` is checked with it: ``laufend``, or ``einmal``, whose paying term is
    the one year the single premium is paid in.  Any other form, and an ``einmal`` point
    with another paying term, is refused, naming every such point.
    """
    table = model_point_table()
    bad = table.index[~table["premium_form"].isin(("laufend", "einmal"))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: premium_form must be laufend or einmal; it "
                         f"is not at point_id {bad}")
    bad = table.index[(table["premium_form"] == "einmal")
                      & (table["prem_term"] != 1)].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: prem_term must be 1 on an einmal point; it "
                         f"is not at point_id {bad}")
    return table["prem_term"].to_numpy(dtype="int64")


def rating_factor():
    """The *Risikozuschlag* multiplier of every model point: float64 [point]."""
    return model_point_table()["rating_factor"].to_numpy(dtype="float64")


def has_surplus():
    """Whether each model point participates: int64 [point], 1 for ``beitragsverrechnung``
    and 0 for ``keine``.

    Any other ``surplus_form`` is refused, naming every point that carries it.  An int, not
    a bool: a numpy bool array compiles as a Python object, not a memoryview.
    """
    table = model_point_table()
    codes = {"beitragsverrechnung": 1, "keine": 0}
    bad = table.index[~table["surplus_form"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: surplus_form must be beitragsverrechnung or "
                         f"keine; it is not at point_id {bad}")
    return table["surplus_form"].map(codes).to_numpy(dtype="int64")


def instalments():
    """The premium instalments a year of every point's *Zahlweise*: int64 [point].

    ``prem_freq`` joined to *freq_loading_table.csv*; one the table lacks is refused, naming
    every point that carries it.
    """
    table, freq = model_point_table(), freq_loading_table()
    bad = table.index[~table["prem_freq"].isin(freq.index)].tolist()
    if bad:
        raise ValueError(f"{freq_loading_file} has no row for the prem_freq of point_id "
                         f"{bad}")
    return table["prem_freq"].map(freq["instalments"]).to_numpy(dtype="int64")


def prem_freq_load():
    """The *Ratenzahlungszuschlag* multiplier of every point's *Zahlweise*: float64 [point].

    Joined and refused as :func:`instalments` is.
    """
    table, freq = model_point_table(), freq_loading_table()
    bad = table.index[~table["prem_freq"].isin(freq.index)].tolist()
    if bad:
        raise ValueError(f"{freq_loading_file} has no row for the prem_freq of point_id "
                         f"{bad}")
    return table["prem_freq"].map(freq["prem_freq_load"]).to_numpy(dtype="float64")


def prem_gross_level_pp_init():
    """The guaranteed level *Bruttobeitrag* a year, of a policy in force: float64 [point].

    What the policy was written at, before the *Ratenzahlungszuschlag*; 0 on any other.
    """
    return model_point_table()["prem_gross_level_pp_init"].to_numpy(dtype="float64")


def prem_freq_load_init():
    """The *Ratenzahlungszuschlag* multiplier of a policy in force: float64 [point].

    The one its premium was guaranteed with, whatever today's table charges; 0 on any other.
    """
    return model_point_table()["prem_freq_load_init"].to_numpy(dtype="float64")


def risk_margin_rate_init():
    """The tariff's mortality margin as a share of that premium, in force: float64 [point].

    ``(m/(1+m)) A / (G ae)`` on the tariff the policy was written on; 0 on any other.
    """
    return model_point_table()["risk_margin_rate_init"].to_numpy(dtype="float64")


def prem_paid_pp_init():
    """The annual *Zahlbeitrag* of the policy year under way: float64 [point].

    Of the one just ended where the valuation date is an anniversary; surcharge included,
    and 0 on a policy not in force.
    """
    return model_point_table()["prem_paid_pp_init"].to_numpy(dtype="float64")


def lapse_cum_init():
    """The share of the issued cohort lapses have taken by the valuation date, deaths left
    out: float64 [point]; 0 on a policy not in force."""
    return model_point_table()["lapse_cum_init"].to_numpy(dtype="float64")


def mort_table_no():
    """The number of every point's mortality table, its place in the file: int64 [point].

    A ``mort_table_id`` *mort_table.csv* lacks is refused, naming every point that carries
    it.
    """
    table, ids = model_point_table(), mort_table()["table_id"].unique().tolist()
    bad = table.index[~table["mort_table_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{mort_table_file} has no table for the mort_table_id of "
                         f"point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["mort_table_id"].map(numbers).to_numpy(dtype="int64")


def mort_table_array():
    """The death rates by table, sex, smoker status and age: float64 [row, age].

    Row ``4 table + 2 sex + smoker``, on the codes of :func:`mort_table_no`,
    :func:`sex_code` and :func:`smoker_code`, and column the attained age, padded from 0
    with NaN below :func:`mort_age_first`, which no formula reads.
    """
    table = mort_table()
    ids = table["table_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    row = (4 * table["table_id"].map(numbers) + 2 * (table["sex"] == "F")
           + (table["smoker"] == "R")).to_numpy(dtype="int64")
    out = np.full((4 * len(ids), int(table["age"].max()) + 1), np.nan)  # noqa: F821
    out[row, table["age"].to_numpy(dtype="int64")] = table["mort_rate"].to_numpy(
        dtype="float64")
    return out


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].min())


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].max())


def benefit_schedule_no():
    """The number of every point's *Versicherungssumme* schedule, its place in the file:
    int64 [point].

    A ``benefit_schedule_id`` the file lacks is refused, naming every point that carries it.
    """
    table, ids = model_point_table(), benefit_schedule()["schedule_id"].unique().tolist()
    bad = table.index[~table["benefit_schedule_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{benefit_schedule_file} has no schedule for the "
                         f"benefit_schedule_id of point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["benefit_schedule_id"].map(numbers).to_numpy(dtype="int64")


def benefit_schedule_array():
    """The *Versicherungssumme* factors by schedule and policy year: float64 [schedule,
    year].

    Column 0, no policy year, and the years past a schedule's :func:`benefit_last_year` hold
    NaN, which no formula reads.
    """
    table = benefit_schedule()
    ids = table["schedule_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    years = table["policy_year"].to_numpy(dtype="int64")
    out = np.full((len(ids), int(table["policy_year"].max()) + 1), np.nan)  # noqa: F821
    out[table["schedule_id"].map(numbers).to_numpy(dtype="int64"), years] = table[
        "benefit_factor"].to_numpy(dtype="float64")
    return out


def benefit_last_year():
    """The last policy year of each *Versicherungssumme* schedule: int64 [schedule]."""
    table = benefit_schedule()
    return table.groupby("schedule_id", sort=False)["policy_year"].max().to_numpy(
        dtype="int64")


def nvg_schedule_no():
    """The number of every point's *Nachversicherungsgarantie* schedule, its place in the
    file: int64 [point].

    An ``nvg_schedule_id`` the file lacks is refused, naming every point that carries it.
    """
    table, ids = model_point_table(), nvg_schedule()["nvg_id"].unique().tolist()
    bad = table.index[~table["nvg_schedule_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{nvg_schedule_file} has no schedule for the nvg_schedule_id of "
                         f"point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["nvg_schedule_id"].map(numbers).to_numpy(dtype="int64")


def nvg_schedule_array():
    """The *Nachversicherungsgarantie* multipliers by schedule and policy year: float64
    [schedule, year], padded as :func:`benefit_schedule_array` is."""
    table = nvg_schedule()
    ids = table["nvg_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    years = table["policy_year"].to_numpy(dtype="int64")
    out = np.full((len(ids), int(table["policy_year"].max()) + 1), np.nan)  # noqa: F821
    out[table["nvg_id"].map(numbers).to_numpy(dtype="int64"), years] = table[
        "sum_uplift"].to_numpy(dtype="float64")
    return out


def nvg_last_year():
    """The last policy year of each *Nachversicherungsgarantie* schedule: int64
    [schedule]."""
    table = nvg_schedule()
    return table.groupby("nvg_id", sort=False)["policy_year"].max().to_numpy(dtype="int64")


def lapse_rate_array():
    """The annual lapse rates by policy year: float64 [year], column 0 NaN."""
    table = lapse_table()
    out = np.full(len(table) + 1, np.nan)                            # noqa: F821
    out[table["policy_year"].to_numpy(dtype="int64")] = table["lapse_rate"].to_numpy(
        dtype="float64")
    return out


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for: an int."""
    return int(lapse_table()["policy_year"].max())


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

benefit_schedule_file = "benefit_schedule.csv"

nvg_schedule_file = "nvg_schedule.csv"

lapse_file = "lapse_table.csv"

freq_loading_file = "freq_loading_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
