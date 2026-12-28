# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The ten input CSVs are read here, **once per model**, and referenced from
:mod:`~.Pflege_DE_SEC.Projection` as ``data``. :mod:`~.Pflege_DE_SEC.Projection` is
parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized Space
reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/pflegerentenversicherung/``, rather than data stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values —
so a diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Pflege_DE_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Eight of the tables are Pflege_DE_S's.** The *Leistungsstaffeln*, the mortality,
incidence, in-care, lapse, surrender, expense and basis tables are the files
:mod:`~.Pflege_DE_S` reads, read here in place: one copy of each serves both models, so an
edit to one reaches both, and :mod:`~.Pflege_DE_S`'s ``Data`` says what each holds and what
a replacement must preserve. The model point table is this model's own,
``model_point_table_sec.csv``, with a companion, ``inforce_karenz_sec.csv``; they sit beside
``Pflege_DE_S``'s ``model_point_table.csv``, which this model never opens. Every file but
the model point table and its companion carries a per-row ``provenance`` column.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

========================  ============================  ==========================
Reference                 Cells                         File
========================  ============================  ==========================
model_point_file          model_point_table()           model_point_table_sec.csv
inforce_karenz_file       inforce_karenz()              inforce_karenz_sec.csv
benefit_scale_file        benefit_scale_table()         benefit_scale_table.csv
mort_table_file           mort_table()                  mort_table.csv
incidence_file            incidence_table()             incidence_table.csv
care_file                 care_table()                  care_table.csv
lapse_file                lapse_table()                 lapse_table.csv
surrender_file            surrender_table()             surrender_table.csv
expense_file              expense_table()               expense_table.csv
basis_file                basis_table()                 basis_table.csv
========================  ============================  ==========================

.. rubric:: The in-force interface

``policy_count`` and ``duration_mth`` are the two columns of ``basiclife.BasicTerm_SE``: the
policies the point stands for, and the policy months **begun before the valuation date**.
A policy issued on that date is 0; one issued two weeks before it is 1, its first premium
behind it; one whose tenth anniversary it is, or is two weeks ahead, 120, and one whose
tenth anniversary was two weeks before it, 121. A policy issued ``k`` months after it is
``-k``, ``k`` at most ``future_horizon_mth``, 120 as shipped. ``policy_count`` is the
policies still there at the valuation date, not those once concluded: the dead and the
surrendered have left it, and no column counts them. Thirteen more columns hold what a
policy in force brings with it:

====================  ================================================================
Column                What a policy in force carries into the valuation date
====================  ================================================================
premium_mth           The guaranteed *Beitrag* as it stands at the valuation date: a
                      month's, whatever the payment mode, or the whole
                      *Einmalbeitrag*.  On a policy not in force the column is
                      ``Pflege_DE_S``'s: 0, or a premium that overrides the tariff's
cum_prem_max_pp_init  The *Beiträge* paid before the valuation date, per policy, a
                      waived one counted as paid, on which the *Rückkaufswert* and
                      the *Beitragsrückgewähr* are struck: today's *Beitrag* need not
                      be the one they were paid at.  0 on any other
pols_act_init         The share of the point's policies in force that is active,
                      needing no care; 0 on any other
pols_pg1_init         And so to ``pols_pg5_init``: the share receiving the annuity at
                      each *Pflegegrad*, or past its *Karenzzeit* at a grade the
                      *Leistungsstaffel* pays nothing for; 0 on any other
esc_pg1_init          And so to ``esc_pg5_init``: the same lives, each counted as many
                      times over as the *Leistungsdynamik* has raised its annuity, the
                      share itself without one; 0 on any other
====================  ================================================================

The rest of its policies in force are inside the *Karenzzeit*, in care and not yet paid.
They are the rows of the companion, *inforce_karenz_sec.csv*, one for each *Pflegegrad* and
month of the *Karenzzeit* in which the point holds any: ``z``, 1 for a life that came into
care in the last month before the valuation date, and ``pols_karenz_init``, its share. The
shares of a point are of one count, its policies in force, so they sum to 1, and
``policy_count`` alone scales them and the escalated units.

.. rubric:: What is checked

Each reader checks the file it reads, over the whole of it at once, and the first rule that
fails raises ``ValueError``, naming the file and every point, line or key at fault: a
missing column, a repeated key, a value that is not a number or lies outside its range, a
table whose ages, years or grades leave a gap, an opening state that contradicts itself or
its own contract. ``Pflege_DE_S`` met most of these only when a projection reached them, and
read some without a word. The bounds of a rate and of a multiple are wide: they stop most of
those given in per cent. What no cash flow of a point reads is not asked of it: it may be
blank, and a number there is handed on as it is given. Such is a guaranteed premium with no
instalment left to fall due, a *Stornoabzug* where no lapse is left, a *Risikozuschlag*
where the premium is given. Whether a point is still in cover at the valuation date, and
whether the contract issues it, are rules of the product rather than of the table, and
``Projection.proj_len`` checks them.

.. rubric:: The vectors

The readers return what the files hold, and no :mod:`~.Pflege_DE_SEC.Projection` cell but
``model_point``, a reporting cell, reads them. The others read the arrays below instead, one
element at a time, a model point's attribute being the element at its position,
``data.age_at_entry()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or float64,
which compiles to a typed memoryview, never one of bools, objects or text.

Text the projection needs is decoded here, into the number it selects: the sex into the row
of the two biometric tables, the *Leistungsstaffel* into its row, the payment mode into the
months between two instalments. A table keyed by an age, a year or a grade becomes an array
indexed by it, padded from 0:

========================  =======  ==============  ====================================
Cells                     dtype    Shape           From
========================  =======  ==============  ====================================
point_id()                int64    [point]         the table's index
policy_count()            float64  [point]         ``policy_count``
duration_mth()            int64    [point]         ``duration_mth``
sex_code()                int64    [point]         ``sex``: M 0, F 1
age_at_entry()            int64    [point]         ``age_at_entry``
rente_mth()               float64  [point]         ``rente_mth``
staffel_no()              int64    [point]         ``staffel_id``, numbered
prem_end_age()            int64    [point]         ``prem_end_age``
prem_mode_months()        int64    [point]         ``prem_mode``, in months, 0 for
                                                   ``single``
premium_mth()             float64  [point]         ``premium_mth``
cum_prem_max_pp_init()    float64  [point]         ``cum_prem_max_pp_init``
rating_factor()           float64  [point]         ``rating_factor``
wartezeit_months()        int64    [point]         ``wartezeit_months``
karenz_months()           int64    [point]         ``karenz_months``
leistungsdynamik()        float64  [point]         ``leistungsdynamik``
beitragsrueckgewaehr()    int64    [point]         its column, 1 or 0
stornoabzug_rate()        float64  [point]         ``stornoabzug_rate``
pols_act_init()           float64  [point]         ``pols_act_init``
pols_pg_init()            float64  [point, grade]  ``pols_pg1_init`` .. ``pols_pg5_init``
esc_pg_init()             float64  [point, grade]  ``esc_pg1_init`` .. ``esc_pg5_init``
pols_karenz_init()        float64  [point, grade,  *inforce_karenz_sec.csv*
                                   z]
karenz_z_last()           int      scalar          *inforce_karenz_sec.csv*
benefit_pct_array()       float64  [Staffel,       *benefit_scale_table.csv*
                                   grade]
mort_rate_array()         float64  [sex, age]      *mort_table.csv*
mort_age_first()          int      scalar          *mort_table.csv*
mort_age_last()           int      scalar          *mort_table.csv*
inc_rate_array()          float64  [sex, age]      *incidence_table.csv*
inc_age_first()           int      scalar          *incidence_table.csv*
inc_age_last()            int      scalar          *incidence_table.csv*
entry_share_array()       float64  [grade]         *care_table.csv*
det_rate_array()          float64  [grade]         *care_table.csv*
rec_rate_array()          float64  [grade]         *care_table.csv*
mort_mult_array()         float64  [grade]         *care_table.csv*
lapse_rate_array()        float64  [year]          *lapse_table.csv*
rkw_prem_ratio_array()    float64  [year]          *surrender_table.csv*
expense_array()           float64  [item]          *expense_table.csv*
basis_array()             float64  [param]         *basis_table.csv*
omega_age()               int      scalar          *basis_table.csv*
beitragssumme_cap_age()   int      scalar          *basis_table.csv*
========================  =======  ==============  ====================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Pflege_DE_SEC.Projection`: the compiler types an array cell as a memoryview only
once it has seen that every use of it is an element read, so an array derived here from
another reads the table instead. The padding holds NaN, which no formula reads.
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
    docstring); the rest are ``Pflege_DE_S``'s, but ``duration_mth_init`` and ``status``,
    which ``duration_mth`` and the opening shares replace, and ``row_kind``,
    ``source_policy_id`` and ``source_mth``, which record where the generator took each
    shipped row from and which no formula reads.

    Four columns are not read on every point, and where one is not, a blank is returned as 0
    and a number as it is given, in the column's range or out of it: ``premium_mth`` on a
    policy in force with no instalment left to fall due, one with an *Einmalbeitrag* or in
    its last paying year among them; ``cum_prem_max_pp_init`` on one whose premium term is
    over, for no lapse is left, and which has no *Beitragsrückgewähr*; ``stornoabzug_rate``
    on any whose premium term is over; and ``rating_factor`` on a point whose premium is
    given.

    The checks run over the whole table at once, in this order, and the first that fails
    raises ``ValueError``, naming the column or every point it fails on:

    1. ``future_horizon_mth`` is a whole number of months, 0 or more;
    2. every column a formula reads is present;
    3. every number that is read is one its column can hold, whole where it is a count of
       months or years, below ``2**53`` in size, and finite;
    4. no ``point_id`` appears twice;
    5. ``prem_end_age`` is above ``age_at_entry``, or equal to it on a policy in force, one
       made *beitragsfrei* in its first policy year;
    6. a policy in force, ``duration_mth`` above 0, brings a premium above 0 where an
       instalment is still to fall due, and above 0 the premiums it has paid where its
       premium term runs or it has a *Beitragsrückgewähr*;
    7. a policy not in force brings none of the twelve columns of an opening state;
    8. a policy in force pays no annuity before its first *Karenzzeit* can have ended.  Its
       *Wartezeit* is not held against it, for one is usually waived for an accident;
    9. the escalated units of a grade are its share where there is no *Leistungsdynamik*,
       and no less than it on any point; and no more than that share raised once for each
       year begun since the first annuity can have begun, ``karenz_months + 1`` months
       after issue.  1 per cent more passes, as a rounded number must.
    """
    name = model_point_file                                          # noqa: F821
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < float("inf") and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or "
                         f"more, not {float(horizon)}")
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    above_0, big, inf = 5e-324, 2.0 ** 53 - 1, float("inf")
    grades = (1, 2, 3, 4, 5)
    months, years = "a whole number of months, 0 or more", "a whole number of years, "
    numbers = (
        ("point_id", -big, big, True, "a whole number"),
        ("policy_count", 0.0, inf, False, "a number, 0 or more"),
        ("duration_mth", -float(horizon), big, True,
         f"a whole number of months, {-int(horizon)} or more"),
        ("age_at_entry", 0.0, big, True, years + "0 or more"),
        ("rente_mth", above_0, inf, False, "a number above 0"),
        ("prem_end_age", 1.0, big, True, years + "1 or more"),
        ("premium_mth", 0.0, inf, False, "a number, 0 or more"),
        ("cum_prem_max_pp_init", 0.0, inf, False, "a number, 0 or more"),
        ("rating_factor", 1.0, 10.0, False, "a number from 1 to 10"),
        ("wartezeit_months", 0.0, big, True, months),
        ("karenz_months", 0.0, big, True, months),
        ("leistungsdynamik", 0.0, 0.2, False, "a number from 0 to 0.2"),
        ("stornoabzug_rate", 0.0, 1.0, False, "a number from 0 to 1"),
        ("pols_act_init", 0.0, 1.0, False, "a number from 0 to 1"),
    ) + tuple((f"pols_pg{g}_init", 0.0, 1.0, False, "a number from 0 to 1") for g in grades
    ) + tuple((f"esc_pg{g}_init", 0.0, inf, False, "a number, 0 or more") for g in grades)
    labels = ("policy_id", "sex", "staffel_id", "prem_mode", "beitragsrueckgewaehr")
    for column in [rule[0] for rule in numbers] + list(labels):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    values = {rule[0]: pd.to_numeric(table[rule[0]], errors="coerce")  # noqa: F821
              for rule in numbers}
    mth = values["duration_mth"]
    held, term = mth > 0, 12 * (values["prem_end_age"] - values["age_at_entry"])
    paid_up = held & (mth >= term)
    refunds = table["beitragsrueckgewaehr"].isin((True, "True"))
    every = table["prem_mode"].map({"monthly": 1.0, "quarterly": 3.0, "half_yearly": 6.0,
                                    "annual": 12.0})
    bills = held & (every * np.ceil(mth / every) < term)             # noqa: F821
    unread = {"premium_mth": held & ~bills,
              "cum_prem_max_pp_init": paid_up & ~refunds,
              "stornoabzug_rate": paid_up,
              "rating_factor": held | (values["premium_mth"] > 0)}
    for column, least, most, whole, rule in numbers:
        v = values[column]
        ok = (v >= least) & (v <= most) & (v < inf)
        if whole:
            ok = ok & (v % 1 == 0)
        if column in unread:
            v = values[column] = v.mask(unread[column] & table[column].isna(), 0.0)
            ok = ok | (unread[column] & (v.abs() < inf))
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not at point_id "
                             f"{bad}")
    repeated = table.loc[values["point_id"].duplicated(), "point_id"].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    wait, rise = values["karenz_months"], 1.0 + values["leistungsdynamik"]
    rules = [
        ((term > 0) | (held & (term == 0)),
         "prem_end_age must be above age_at_entry, or equal to it on a policy in force"),
        (~bills | (values["premium_mth"] > 0),
         "premium_mth must be above 0 on a policy in force with an instalment still to "
         "fall due"),
        (~held | (paid_up & ~refunds) | (values["cum_prem_max_pp_init"] > 0),
         "cum_prem_max_pp_init must be above 0 on a policy in force whose premium term "
         "runs or whose beitragsrueckgewaehr is True")]
    for column in ["cum_prem_max_pp_init", "pols_act_init"] + [
            f"{kind}{g}_init" for kind in ("pols_pg", "esc_pg") for g in grades]:
        rules.append((held | (values[column] == 0),
                      f"{column} must be 0 on a policy not in force, duration_mth 0 or "
                      f"less"))
    for g in grades:
        share, units = values[f"pols_pg{g}_init"], values[f"esc_pg{g}_init"]
        most = share * rise ** ((mth - wait - 1).clip(lower=0) // 12 + 1)
        rules += [
            ((share == 0) | (mth > wait),
             f"pols_pg{g}_init must be 0 on a policy that is not older than its "
             f"karenz_months"),
            ((units >= share - 1e-11) & ((rise > 1) | (units <= share + 1e-11)),
             f"esc_pg{g}_init must be pols_pg{g}_init where leistungsdynamik is 0 and no "
             f"less than it anywhere"),
            (units <= 1.01 * most + 1e-11,
             f"esc_pg{g}_init must be no more than pols_pg{g}_init raised by "
             f"leistungsdynamik once for each year begun since the first annuity can have "
             f"begun, karenz_months + 1 months after issue")]
    for ok, rule in rules:
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not at point_id {bad}")
    return table.assign(**{column: values[column] for column in unread}).set_index(
        "point_id")


def inforce_karenz():
    """The policies in force inside the *Karenzzeit*, *inforce_karenz_sec.csv*, checked.

    One row for each *Pflegegrad* and month of the *Karenzzeit* in which a point in force
    holds lives at the valuation date.  ``z`` counts the months since the onset, 1 for a
    life that came into care in the last month before that date, and ``pols_karenz_init`` is
    the share of the point's policies in force that is there.  They are paid nothing yet,
    pay their *Beitrag*, and begin to draw the annuity ``karenz_months + 1 - z`` months on.
    A month without a row holds nobody, and the file may hold no row at all.

    The checks run over the whole file at once, in this order, and the first that fails
    raises ``ValueError``, naming the column or the lines, the header line 1:

    1. every column is present;
    2. ``point_id``, ``pflegegrad`` and ``z`` are whole numbers, below ``2**53`` in size;
    3. each ``point_id`` is a model point, and one in force, ``duration_mth`` above 0;
    4. no point has two rows for one ``pflegegrad`` and ``z``;
    5. ``pflegegrad`` is from 1 to 5;
    6. ``z`` is from 1 to the point's ``karenz_months``, and at most its ``duration_mth``,
       no care the policy covers being older than the policy;
    7. ``pols_karenz_init`` is a number from 0 to 1.
    """
    name, points = inforce_karenz_file, model_point_table()          # noqa: F821
    known = model_point_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    columns = ("point_id", "pflegegrad", "z", "pols_karenz_init")
    for column in columns:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    point, g, z, share = (
        pd.to_numeric(table[column], errors="coerce")                # noqa: F821
        for column in columns)
    for column, v in (("point_id", point), ("pflegegrad", g), ("z", z)):
        bad = (table.index[~((v % 1 == 0) & (v.abs() < 2.0 ** 53))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not on line "
                             f"{bad}")
    at = points.reindex(point.to_numpy(dtype="int64")).set_index(table.index)
    mth, wait = at["duration_mth"], at["karenz_months"]
    for ok, rule in (
            (mth.notna(), f"point_id must be one of {known}; it is not"),
            (mth > 0, "point_id must be of a policy in force, duration_mth above 0; it is "
                      "not"),
            (~table[["point_id", "pflegegrad", "z"]].duplicated(),
             "a point must have one row for a pflegegrad and z; it has more"),
            ((g >= 1) & (g <= 5), "pflegegrad must be from 1 to 5; it is not"),
            ((z >= 1) & (z <= wait) & (z <= mth),
             "z must be from 1 to the point's karenz_months and at most its duration_mth; "
             "it is not"),
            ((share >= 0) & (share <= 1),
             "pols_karenz_init must be a number from 0 to 1; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    return table.assign(point_id=point.astype("int64"), pflegegrad=g.astype("int64"),
                        z=z.astype("int64"), pols_karenz_init=share.astype("float64"))


def benefit_scale_table():
    """The *Leistungsstaffeln*, read from *benefit_scale_table.csv* and checked.

    ``Pflege_DE_S``'s file: the percentage of the *vereinbarte Pflegerente* paid at each
    *Pflegegrad*, by schedule.  ``delib_std`` is a **[std]** choice within an observed range
    and ``bahr`` the statutory minimum grid of § 127 SGB XI.  Refused, naming the lines, the
    header line 1, or the schedule: a missing column, a blank ``staffel_id``, a percentage
    that is not a number from 0 to 1, and a schedule that does not give the grades 1 to 5
    once each.
    """
    name = benefit_scale_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("staffel_id", "pflegegrad", "benefit_pct"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    grade = pd.to_numeric(table["pflegegrad"], errors="coerce")      # noqa: F821
    pct = pd.to_numeric(table["benefit_pct"], errors="coerce")       # noqa: F821
    for ok, rule in (
            (table["staffel_id"].notna(), "staffel_id must not be blank; it is"),
            ((pct >= 0) & (pct <= 1), "benefit_pct must be a number from 0 to 1; it is "
                                      "not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    for staffel_id in table["staffel_id"].unique().tolist():
        if sorted(grade[table["staffel_id"] == staffel_id].tolist()) != [1, 2, 3, 4, 5]:
            raise ValueError(f"{name}: the schedule {staffel_id} must give the "
                             f"pflegegrad 1 to 5, each once")
    return table.assign(pflegegrad=grade.astype("int64"), benefit_pct=pct.astype("float64"))


def mort_table():
    """The annual **active-life** death rates, read from *mort_table.csv* and checked.

    ``Pflege_DE_S``'s file, a **[std]** Gompertz proxy by sex and attained age; the DAV
    tables are cited by name rather than shipped.  In-care mortality is not tabulated: it is
    this rate's force multiplied by *care_table.csv*'s ``mort_mult``.

    Refused, naming the lines, the header line 1: a missing column, a sex other than M or F,
    an age that is not a whole number from 0 to 150, a rate that is not a number from 1e-9
    to 1; and, naming the sex, ages that do not run over the file's whole range without a
    gap or a repeat, and a rate below 1 at ``omega_age - 1``, the last age of the cover:
    whoever outlived it would leave the projection without a decrement.

    A month's exits from a state are allotted by force, so every state must be left at some
    force.  The least rate here, with the least ``mort_mult`` of *care_table.csv* and the
    least mortality margins of *basis_table.csv*, 0.001 each, keeps every death rate, the
    tariff's too, above what ``1 - q`` can tell from 1.
    """
    name, last = mort_table_file, omega_age() - 1                    # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("sex", "age", "mort_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["mort_rate"], errors="coerce")        # noqa: F821
    for ok, rule in (
            (table["sex"].isin(("M", "F")), "sex must be M or F; it is not"),
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150; it is not"),
            ((rate >= 1e-9) & (rate <= 1),
             "mort_rate must be a number from 1e-9 to 1; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    ages = list(range(int(age.min()), int(age.max()) + 1))
    for sex in ("M", "F"):
        rows = table["sex"] == sex
        if sorted(age[rows].tolist()) != ages:
            raise ValueError(f"{name}: the ages of sex {sex} must run from {ages[0]} to "
                             f"{ages[-1]} without a gap or a repeat")
        if (rate[rows & (age == last)] < 1).any():
            raise ValueError(f"{name}: the mort_rate of sex {sex} must be 1 at age {last}, "
                             f"the last before omega_age")
    return table.assign(age=age.astype("int64"), mort_rate=rate.astype("float64"))


def incidence_table():
    """The annual incidence into **any** *Pflegegrad*, from *incidence_table.csv*, checked.

    ``Pflege_DE_S``'s file, a **[std]** exponential proxy by sex and attained age.  It is
    the rate of leaving the active state for care; the grade entered is drawn from
    *care_table.csv*'s ``entry_share``.  Refused as :func:`mort_table` refuses its own,
    without the rule of the last age and with a rate from 0 to 1.
    """
    name = incidence_file                                            # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("sex", "age", "inc_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["inc_rate"], errors="coerce")         # noqa: F821
    for ok, rule in (
            (table["sex"].isin(("M", "F")), "sex must be M or F; it is not"),
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150; it is not"),
            ((rate >= 0) & (rate <= 1), "inc_rate must be a number from 0 to 1; it is "
                                        "not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    ages = list(range(int(age.min()), int(age.max()) + 1))
    for sex in ("M", "F"):
        if sorted(age[table["sex"] == sex].tolist()) != ages:
            raise ValueError(f"{name}: the ages of sex {sex} must run from {ages[0]} to "
                             f"{ages[-1]} without a gap or a repeat")
    return table.assign(age=age.astype("int64"), inc_rate=rate.astype("float64"))


def care_table():
    """The whole in-care basis in five rows, from *care_table.csv*, checked.

    ``Pflege_DE_S``'s file, indexed by ``pflegegrad``: ``entry_share``, the grade first
    entered; ``det_rate``, the annual rate to the next grade up; ``rec_rate``, the annual
    rate to the grade below, out to the active state from grade 1, before the age damping;
    and ``mort_mult``, the multiple on the **force** of active mortality.  All **[std]**.

    Refused: a missing column; an ``entry_share``, ``det_rate`` or ``rec_rate`` that is not
    a number from 0 to 1 and a ``mort_mult`` that is not one from 0.001
    (:func:`mort_table`) to 50, naming the lines, the header line 1; grades other than 1 to
    5, each once; entry shares that do not sum to 1; and a ``det_rate`` above 0 at grade 5,
    which has no grade above it.  Either of the last two would lose lives between two
    states.
    """
    name = care_file                                                 # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("pflegegrad", "entry_share", "det_rate", "rec_rate", "mort_mult"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    grade, entry, worse, better, mult = (
        pd.to_numeric(table[column], errors="coerce")                # noqa: F821
        for column in ("pflegegrad", "entry_share", "det_rate", "rec_rate", "mort_mult"))
    for ok, rule in (
            ((entry >= 0) & (entry <= 1), "entry_share must be a number from 0 to 1"),
            ((worse >= 0) & (worse <= 1), "det_rate must be a number from 0 to 1"),
            ((better >= 0) & (better <= 1), "rec_rate must be a number from 0 to 1"),
            ((mult >= 0.001) & (mult <= 50),
             "mort_mult must be a number from 0.001 to 50")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    if sorted(grade.tolist()) != [1, 2, 3, 4, 5]:
        raise ValueError(f"{name}: the pflegegrad must run from 1 to 5, each once")
    if not abs(entry.sum() - 1.0) <= 1e-10:
        raise ValueError(f"{name}: the entry_share of the five grades must sum to 1, not "
                         f"{float(entry.sum())}")
    if worse[grade == 5].max() > 0:
        raise ValueError(f"{name}: det_rate must be 0 at pflegegrad 5, which has no grade "
                         f"above it")
    return table.assign(
        pflegegrad=grade.astype("int64"), entry_share=entry.astype("float64"),
        det_rate=worse.astype("float64"), rec_rate=better.astype("float64"),
        mort_mult=mult.astype("float64")).set_index("pflegegrad")


def lapse_table():
    """The annual lapse rates of the **active** state, from *lapse_table.csv*, checked.

    ``Pflege_DE_S``'s file, by **1-based** policy year, entirely **[std]**; year 40's rate
    is the ultimate, for every later year.  Refused: a missing column, a rate that is not a
    number from 0 to 1, naming the lines, the header line 1, and policy years other than 1
    to 40, each once.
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
    if sorted(year.tolist()) != list(range(1, 41)):
        raise ValueError(f"{name}: the policy years must run from 1 to 40, each once, the "
                         f"last the ultimate")
    return table.assign(policy_year=year.astype("int64"), lapse_rate=rate.astype("float64"))


def surrender_table():
    """The guaranteed *Rückkaufswert* as a fraction of the premiums paid to date, checked.

    ``Pflege_DE_S``'s *surrender_table.csv*, by **1-based** policy year, the current one and
    not the completed one; year 40's ratio is the ultimate, for every later year.  A
    **[std]** shape, scale-free as a German contract states it.  Refused as
    :func:`lapse_table` refuses its own, with a ratio from 0 to 5.
    """
    name = surrender_file                                            # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("policy_year", "rkw_prem_ratio"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    year = pd.to_numeric(table["policy_year"], errors="coerce")      # noqa: F821
    ratio = pd.to_numeric(table["rkw_prem_ratio"], errors="coerce")  # noqa: F821
    bad = (table.index[~((ratio >= 0) & (ratio <= 5))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: rkw_prem_ratio must be a number from 0 to 5; it is not "
                         f"on line {bad}")
    if sorted(year.tolist()) != list(range(1, 41)):
        raise ValueError(f"{name}: the policy years must run from 1 to 40, each once, the "
                         f"last the ultimate")
    return table.assign(policy_year=year.astype("int64"),
                        rkw_prem_ratio=ratio.astype("float64"))


def expense_table():
    """The five expense assumptions, from *expense_table.csv*, checked.

    ``Pflege_DE_S``'s file, indexed by ``item``, all five **[std]**: ``acq_permille``, the
    ‰ of the *Beitragssumme* charged once in the month of issue; ``admin_prem_pct``, the
    fraction of each *Beitrag* collected; ``admin_mth_pp``, EUR a month a policy in force;
    ``claim_expense_pp``, EUR an annuity payment; and ``expense_infl``, a year.  Refused,
    naming the item: a missing column, an item given other than once, and a value outside
    its range, from 0 to below 1,000 for ``acq_permille`` and to below 1 for
    ``admin_prem_pct``, neither of which can take the whole of what it is charged on, from
    -0.2 to 0.2 for ``expense_infl``, and 0 or more for the two in euros.
    """
    name = expense_file                                              # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("item", "value"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    value, inf = pd.to_numeric(table["value"], errors="coerce"), float("inf")  # noqa: F821
    for item, least, most, rule in (
            ("acq_permille", 0.0, 1000.0 - 2.0 ** -43, "a number from 0 to below 1000"),
            ("admin_prem_pct", 0.0, 1.0 - 2.0 ** -53, "a number from 0 to below 1"),
            ("admin_mth_pp", 0.0, inf, "a number, 0 or more"),
            ("claim_expense_pp", 0.0, inf, "a number, 0 or more"),
            ("expense_infl", -0.2, 0.2, "a number from -0.2 to 0.2")):
        rows = value[table["item"] == item].tolist()
        if len(rows) != 1:
            raise ValueError(f"{name}: {item} must be given once, not {len(rows)} times")
        if not (rows[0] >= least and rows[0] <= most and rows[0] < inf):
            raise ValueError(f"{name}: {item} must be {rule}, not {rows[0]}")
    return table.assign(value=value.astype("float64")).set_index("item")


def basis_table():
    """The scalar bases and conventions, from *basis_table.csv*, checked.

    ``Pflege_DE_S``'s file, indexed by ``param``: the *Rechnungszins*; the terminal age
    ``omega_age``; the unisex pricing mix; the ``rec_age_ref`` / ``rec_age_decay`` recovery
    damping; the ``inc_cap`` shape device; the ``beitragssumme_cap_age`` of the *Zillmerung*
    base; the ``roll_fwd_tol`` of every ``check_*`` identity; and the five first-order
    prudence margins.  Only the *Rechnungszins* is cited; the rest is **[std]**.

    Refused, naming the parameter: a missing column, a parameter given other than once, and
    a value outside its range.  The *Rechnungszins* runs from 0 to 0.1, and a margin from 0,
    or from 0.001 where it is one on mortality (:func:`mort_table`), to 10.
    """
    name = basis_file                                                # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("param", "value"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    value = pd.to_numeric(table["value"], errors="coerce")           # noqa: F821
    for param, least, most, whole, rule in (
            ("rechnungszins", 0.0, 0.1, False, "a number from 0 to 0.1"),
            ("omega_age", 1.0, 150.0, True, "a whole number of years from 1 to 150"),
            ("unisex_mix_male", 0.0, 1.0, False, "a number from 0 to 1"),
            ("rec_age_ref", 0.0, 150.0, False, "a number of years from 0 to 150"),
            ("rec_age_decay", 0.0, 1.0, False, "a number from 0 to 1"),
            ("inc_cap", 0.0, 1.0, False, "a number from 0 to 1"),
            ("beitragssumme_cap_age", 0.0, 150.0, True,
             "a whole number of years from 0 to 150"),
            ("roll_fwd_tol", 0.0, 1.0, False, "a number from 0 to 1"),
            ("inc_margin", 0.0, 10.0, False, "a number from 0 to 10"),
            ("det_margin", 0.0, 10.0, False, "a number from 0 to 10"),
            ("rec_margin", 0.0, 10.0, False, "a number from 0 to 10"),
            ("care_mort_margin", 0.001, 10.0, False, "a number from 0.001 to 10"),
            ("act_mort_margin", 0.001, 10.0, False, "a number from 0.001 to 10")):
        rows = value[table["param"] == param].tolist()
        if len(rows) != 1:
            raise ValueError(f"{name}: {param} must be given once, not {len(rows)} times")
        v = rows[0]
        if not (v >= least and v <= most and (v % 1 == 0 or not whole)):
            raise ValueError(f"{name}: {param} must be {rule}, not {v}")
    return table.assign(value=value.astype("float64")).set_index("param")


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


def age_at_entry():
    """The *Eintrittsalter* of every model point: int64 [point]."""
    return model_point_table()["age_at_entry"].to_numpy(dtype="int64")


def rente_mth():
    """The *vereinbarte Pflegerente* of every model point, a month: float64 [point]."""
    return model_point_table()["rente_mth"].to_numpy(dtype="float64")


def staffel_no():
    """The number of every point's *Leistungsstaffel*, its place in the file: int64 [point].

    A ``staffel_id`` *benefit_scale_table.csv* lacks is refused, naming every point that
    carries it.
    """
    table, ids = model_point_table(), benefit_scale_table()["staffel_id"].unique().tolist()
    bad = table.index[~table["staffel_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{benefit_scale_file} has no schedule for the staffel_id of "
                         f"point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["staffel_id"].map(numbers).to_numpy(dtype="int64")


def prem_end_age():
    """The attained age every point's premium term ends at: int64 [point]."""
    return model_point_table()["prem_end_age"].to_numpy(dtype="int64")


def prem_mode_months():
    """The months between two instalments of every point's ``prem_mode``: int64 [point].

    1 for ``monthly``, 3 for ``quarterly``, 6 for ``half_yearly``, 12 for ``annual``, and 0
    for ``single``, the *Einmalbeitrag* paid at issue and never again.  0 too where the
    column is blank on a policy in force whose premium term is over: no instalment is left
    to fall due, and no cash flow reads it.  Any other mode is refused, naming every point
    that carries it.
    """
    table = model_point_table()
    months = {"monthly": 1, "quarterly": 3, "half_yearly": 6, "annual": 12, "single": 0}
    mth, term = table["duration_mth"], 12 * (table["prem_end_age"] - table["age_at_entry"])
    mode = table["prem_mode"].mask(
        (mth > 0) & (mth >= term) & table["prem_mode"].isna(), "single")
    bad = table.index[~mode.isin(list(months))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: prem_mode must be monthly, quarterly, "
                         f"half_yearly, annual or single; it is not at point_id {bad}")
    return mode.map(months).to_numpy(dtype="int64")


def cum_prem_max_pp_init():
    """The ``cum_prem_max_pp_init`` of every model point, the premiums paid before the
    valuation date: float64 [point]."""
    return model_point_table()["cum_prem_max_pp_init"].to_numpy(dtype="float64")


def premium_mth():
    """The ``premium_mth`` of every model point: float64 [point].

    A policy in force's guaranteed *Beitrag*; on any other 0, for the tariff's, or a premium
    that overrides it.
    """
    return model_point_table()["premium_mth"].to_numpy(dtype="float64")


def rating_factor():
    """The *Risikozuschlag* multiplier of every model point: float64 [point]."""
    return model_point_table()["rating_factor"].to_numpy(dtype="float64")


def wartezeit_months():
    """The *Wartezeit* of every model point, in months from issue: int64 [point]."""
    return model_point_table()["wartezeit_months"].to_numpy(dtype="int64")


def karenz_months():
    """The *Karenzzeit* of every model point, in months from the onset: int64 [point]."""
    return model_point_table()["karenz_months"].to_numpy(dtype="int64")


def leistungsdynamik():
    """The annual rise of every point's annuity in payment: float64 [point]."""
    return model_point_table()["leistungsdynamik"].to_numpy(dtype="float64")


def beitragsrueckgewaehr():
    """Whether each point pays the premiums back on death: int64 [point], 1 or 0.

    Refused where the column is neither True nor False, naming every such point.  An int,
    not a bool: a numpy bool array compiles as a Python object, not a memoryview.
    """
    table = model_point_table()
    codes = {True: 1, False: 0, "True": 1, "False": 0}
    bad = table.index[~table["beitragsrueckgewaehr"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: beitragsrueckgewaehr must be True or False; "
                         f"it is not at point_id {bad}")
    return table["beitragsrueckgewaehr"].map(codes).to_numpy(dtype="int64")


def stornoabzug_rate():
    """The deduction from every point's *Rückkaufswert*, a fraction: float64 [point]."""
    return model_point_table()["stornoabzug_rate"].to_numpy(dtype="float64")


def pols_act_init():
    """The share of every point's policies in force that is active: float64 [point].

    0 on a policy not in force.  The shares of a policy in force are checked here, where the
    table and its companion meet: ``pols_act_init``, the five ``pols_pg1_init`` to
    ``pols_pg5_init`` and *inforce_karenz_sec.csv*'s ``pols_karenz_init`` must sum to 1, to
    5e-11, and every point where they do not is named.
    """
    table, karenz = model_point_table(), inforce_karenz()
    active = table["pols_act_init"].to_numpy(dtype="float64")
    total = active.copy()
    for g in (1, 2, 3, 4, 5):
        total += table[f"pols_pg{g}_init"].to_numpy(dtype="float64")
    np.add.at(total, table.index.get_indexer(karenz["point_id"]),    # noqa: F821
              karenz["pols_karenz_init"].to_numpy(dtype="float64"))
    bad = table.index[(table["duration_mth"] > 0) & ~(abs(total - 1.0) <= 5e-11)].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: pols_act_init, pols_pg1_init to "
                         f"pols_pg5_init and the shares of {inforce_karenz_file} "
                         f"must sum to 1 on a policy in force; they do not at point_id "
                         f"{bad}")
    return active


def pols_pg_init():
    """The share of every point's policies in force past the *Karenzzeit* at each
    *Pflegegrad*: float64 [point, grade], column 0, no grade, NaN."""
    table = model_point_table()
    out = np.full((len(table), 6), np.nan)                           # noqa: F821
    for g in (1, 2, 3, 4, 5):
        out[:, g] = table[f"pols_pg{g}_init"].to_numpy(dtype="float64")
    return out


def esc_pg_init():
    """Those lives, each counted as many times over as its annuity has risen: float64
    [point, grade], column 0 NaN."""
    table = model_point_table()
    out = np.full((len(table), 6), np.nan)                           # noqa: F821
    for g in (1, 2, 3, 4, 5):
        out[:, g] = table[f"esc_pg{g}_init"].to_numpy(dtype="float64")
    return out


def pols_karenz_init():
    """The share of every point's policies in force inside the *Karenzzeit*: float64 [point,
    grade, z], 0 where *inforce_karenz_sec.csv* has no row.

    ``z`` runs to :func:`karenz_z_last`, the longest the file holds; ``Projection`` reads
    none past it.
    """
    table, karenz = model_point_table(), inforce_karenz()
    out = np.zeros((len(table), 6, karenz_z_last() + 1))             # noqa: F821
    out[table.index.get_indexer(karenz["point_id"]),
        karenz["pflegegrad"].to_numpy(dtype="int64"),
        karenz["z"].to_numpy(dtype="int64")] = karenz["pols_karenz_init"].to_numpy(
        dtype="float64")
    return out


def karenz_z_last():
    """The last month of a *Karenzzeit* *inforce_karenz_sec.csv* holds lives in, 0 where it
    has no row: an int."""
    z = inforce_karenz()["z"]
    return int(z.max()) if len(z) else 0


def benefit_pct_array():
    """The *Leistungsstaffel* percentages by schedule and *Pflegegrad*: float64 [Staffel,
    grade], column 0 NaN."""
    table = benefit_scale_table()
    ids = table["staffel_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    out = np.full((len(ids), 6), np.nan)                             # noqa: F821
    out[table["staffel_id"].map(numbers).to_numpy(dtype="int64"),
        table["pflegegrad"].to_numpy(dtype="int64")] = table["benefit_pct"].to_numpy(
        dtype="float64")
    return out


def mort_rate_array():
    """The active-life death rates by sex and age: float64 [sex, age], row M 0 and F 1, NaN
    below :func:`mort_age_first`."""
    table = mort_table()
    out = np.full((2, int(table["age"].max()) + 1), np.nan)          # noqa: F821
    out[(table["sex"] == "F").to_numpy(dtype="int64"),
        table["age"].to_numpy(dtype="int64")] = table["mort_rate"].to_numpy(dtype="float64")
    return out


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].min())


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for: an int."""
    return int(mort_table()["age"].max())


def inc_rate_array():
    """The incidence rates by sex and age: float64 [sex, age], row M 0 and F 1, NaN below
    :func:`inc_age_first`."""
    table = incidence_table()
    out = np.full((2, int(table["age"].max()) + 1), np.nan)          # noqa: F821
    out[(table["sex"] == "F").to_numpy(dtype="int64"),
        table["age"].to_numpy(dtype="int64")] = table["inc_rate"].to_numpy(dtype="float64")
    return out


def inc_age_first():
    """The first attained age *incidence_table.csv* gives a rate for: an int."""
    return int(incidence_table()["age"].min())


def inc_age_last():
    """The last attained age *incidence_table.csv* gives a rate for: an int."""
    return int(incidence_table()["age"].max())


def entry_share_array():
    """The share of entrants into care by the *Pflegegrad* they enter: float64 [grade],
    element 0 NaN."""
    table, out = care_table(), np.full(6, np.nan)                    # noqa: F821
    out[table.index.to_numpy(dtype="int64")] = table["entry_share"].to_numpy(
        dtype="float64")
    return out


def det_rate_array():
    """The annual deterioration rate by *Pflegegrad*: float64 [grade], element 0 NaN."""
    table, out = care_table(), np.full(6, np.nan)                    # noqa: F821
    out[table.index.to_numpy(dtype="int64")] = table["det_rate"].to_numpy(dtype="float64")
    return out


def rec_rate_array():
    """The annual recovery rate by *Pflegegrad*, before the age damping: float64 [grade],
    element 0 NaN."""
    table, out = care_table(), np.full(6, np.nan)                    # noqa: F821
    out[table.index.to_numpy(dtype="int64")] = table["rec_rate"].to_numpy(dtype="float64")
    return out


def mort_mult_array():
    """The multiple on the force of active mortality by *Pflegegrad*: float64 [grade],
    element 0 NaN."""
    table, out = care_table(), np.full(6, np.nan)                    # noqa: F821
    out[table.index.to_numpy(dtype="int64")] = table["mort_mult"].to_numpy(dtype="float64")
    return out


def lapse_rate_array():
    """The annual lapse rates by policy year, 1 to 40: float64 [year], element 0 NaN."""
    table, out = lapse_table(), np.full(41, np.nan)                  # noqa: F821
    out[table["policy_year"].to_numpy(dtype="int64")] = table["lapse_rate"].to_numpy(
        dtype="float64")
    return out


def rkw_prem_ratio_array():
    """The *Rückkaufswert* as a fraction of the premiums paid, by policy year, 1 to 40:
    float64 [year], element 0 NaN."""
    table, out = surrender_table(), np.full(41, np.nan)              # noqa: F821
    out[table["policy_year"].to_numpy(dtype="int64")] = table["rkw_prem_ratio"].to_numpy(
        dtype="float64")
    return out


def expense_array():
    """The five expense assumptions: float64 [item], in this order: ``acq_permille``,
    ``admin_prem_pct``, ``admin_mth_pp``, ``claim_expense_pp``, ``expense_infl``."""
    table = expense_table()
    return np.array([table.at[item, "value"] for item in (           # noqa: F821
        "acq_permille", "admin_prem_pct", "admin_mth_pp", "claim_expense_pp",
        "expense_infl")], dtype="float64")


def basis_array():
    """The bases that are not ages: float64 [param], in this order: ``rechnungszins``,
    ``unisex_mix_male``, ``rec_age_ref``, ``rec_age_decay``, ``inc_cap``, ``roll_fwd_tol``,
    ``inc_margin``, ``det_margin``, ``rec_margin``, ``care_mort_margin``,
    ``act_mort_margin``."""
    table = basis_table()
    return np.array([table.at[param, "value"] for param in (         # noqa: F821
        "rechnungszins", "unisex_mix_male", "rec_age_ref", "rec_age_decay", "inc_cap",
        "roll_fwd_tol", "inc_margin", "det_margin", "rec_margin", "care_mort_margin",
        "act_mort_margin")], dtype="float64")


def omega_age():
    """The terminal age, *basis_table.csv*'s ``omega_age``: an int."""
    return int(basis_table().at["omega_age", "value"])


def beitragssumme_cap_age():
    """The age the *Beitragssumme* counts premiums to, at the most: an int."""
    return int(basis_table().at["beitragssumme_cap_age", "value"])


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

inforce_karenz_file = "inforce_karenz_sec.csv"

benefit_scale_file = "benefit_scale_table.csv"

mort_table_file = "mort_table.csv"

incidence_file = "incidence_table.csv"

care_file = "care_table.csv"

lapse_file = "lapse_table.csv"

surrender_file = "surrender_table.csv"

expense_file = "expense_table.csv"

basis_file = "basis_table.csv"

future_horizon_mth = 120

np = ("Module", "numpy")

pd = ("Module", "pandas")
