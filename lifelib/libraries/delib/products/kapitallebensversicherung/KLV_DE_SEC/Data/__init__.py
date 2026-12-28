# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The seven input CSVs are read here, **once per model**, and referenced from
:mod:`~.KLV_DE_SEC.Projection` as ``data``. :mod:`~.KLV_DE_SEC.Projection` is parameterized
by ``idx``, the position of a model point in the table, so each ``Projection[i]`` is a
separate ItemSpace with its own cells cache; if the readers lived there, every model point
would re-read every file. Holding them in an unparameterized Space reads each file once no
matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/kapitallebensversicherung/``, rather than data stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values —
so a diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``KLV_DE_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

**Six of the tables are KLV_DE_S's.** The first-order mortality, the surrender rates and the
*Stornoabzug*, the declared surplus rates, the tariff loadings and expenses, the
*Ratenzahlungszuschlag* and the two DeckRV ceilings are the files :mod:`~.KLV_DE_S` reads,
read here in place: one copy of each serves both models, so an edit to one reaches both, and
:mod:`~.KLV_DE_S`'s ``Data`` says what each holds, what anchors the mortality proxy and what
a replacement must preserve. The model point table is this model's own,
``model_point_table_sec.csv``; it sits beside ``KLV_DE_S``'s ``model_point_table.csv``,
which this model never opens. Every file but the model point table carries a per-row
``provenance`` column.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

========================  ============================  ==========================
Reference                 Cells                         File
========================  ============================  ==========================
model_point_file          model_point_table()           model_point_table_sec.csv
mort_table_file           mort_table()                  mort_table.csv
lapse_file                lapse_table()                 lapse_table.csv
surplus_rate_file         surplus_rate_table()          surplus_rate_table.csv
cost_file                 cost_table()                  cost_table.csv
freq_loading_file         freq_loading_table()          freq_loading_table.csv
deckrv_file               deckrv_table()                deckrv_table.csv
========================  ============================  ==========================

.. rubric:: The in-force interface

``policy_count`` and ``duration_mth`` are the two columns of ``basiclife.BasicTerm_SE``. The
first is the policies the point stands for: on a policy in force those still in force at the
valuation date, not those once concluded. The second is the policy months **begun before
the valuation date**: 1 for a policy issued two weeks before it, whose first premium and
acquisition cost are behind it; 120 for one whose tenth anniversary is the valuation date,
or two weeks after it, that anniversary's premium being month 0's; 121 for one whose tenth
anniversary was two weeks before, whose next annual premium falls at ``t = 11``; 0 for a
policy issued on the valuation date; and ``-k`` for one issued ``k`` months after it, at
most ``future_horizon_mth`` months, 120 as shipped. It replaces ``KLV_DE_S``'s
``duration_init``, a number of whole policy years.

Eight more columns hold what a policy in force, ``duration_mth`` above 0, brings with it,
per policy. The balances among them are those of its **opening anniversary**, number
``duration_mth // 12``, the one on which the policy year under way in month 0 opens:

==========================  =======================================================
Column                      What a policy in force carries into the valuation date
==========================  =======================================================
prem_gross_pp_init          The guaranteed annual *Bruttobeitrag*, struck at issue,
                            before the *Ratenzahlungszuschlag*
prem_freq_load_init         The *Ratenzahlungszuschlag* multiplier agreed with it,
                            1.05 for 5 per cent; 1 where nothing is paid in
                            instalments, one premium a year or an ``echt`` form
unisex_share_1st_init       The male weight of the first-order death rates its
                            tariff was struck on: 0.5 as shipped, and 1 or 0 on a
                            contract of the sex-distinct tariffs written before
                            21 December 2012
av_sur_pp_init              The *Überschussguthaben* of the *verzinsliche
                            Ansammlung*, after the interest and the credit of the
                            opening anniversary
bonus_si_init               The *beitragsfreie Bonussumme* bought up to that
                            anniversary and at it
term_bonus_pp_init          The *Schlussüberschussanteil* credited up to that
                            anniversary and at it
surplus_credit_pp_init      The surplus credited at that anniversary, the whole of
                            it, which under *Beitragsverrechnung* the bills of the
                            policy year under way are net of
bfz_si_pp_init              The *beitragsfreie Versicherungssumme* of a contract
                            paid up at that anniversary or before
==========================  =======================================================

``av_sur_pp_init`` and ``bonus_si_init`` are ``KLV_DE_S``'s columns.

**What the balances hold goes by the months begun, not by the date.** Inside a policy year
the opening anniversary is the policy's last one. For a multiple of 12 months it is the one
month 0 opens on, which is the valuation date or lies less than a month ahead; the year that
closes with it is no month of the projection, so its interest and its credit are in the
columns, though the insurer may still have to make them. ``model-sec.md`` says what an
extract gives that has the balances before that close, and how a contract is given whose
*Ablauf* is less than a month ahead.

**A column is asked for where a cash flow reads it**: the first two while the premiums run,
to the end of the *Beitragszahlungsdauer* or of ``bfz_year``; ``surplus_credit_pp_init``
where *Beitragsverrechnung* takes it off a bill still to come in the policy year under way;
``bfz_si_pp_init`` from the anniversary ``bfz_year`` on; and the other four on every policy
in force. Elsewhere on a policy in force a column may be blank, or hold what the
administration system holds: no cash flow reads it, and it is handed on as the table gives
it, 0 for a blank. Two are held to a rule even there: a premium is a number, 0 or more, and
a paid-up sum is 0 before ``bfz_year`` and at most the sum insured. On a policy not in force
all eight are 0 or blank.

**What an extract must hold.** The reserves of a policy in force run on the contract's own
basis, and the point carries it: ``rechnungszins``, ``zillmer_on``, ``rating_factor``, the
premium and the share above, its ``issue_year``, which decides the floor under the surrender
value, and, through ``cost_id``, the *Zillmersatz* of its tariff. So a new tariff takes a
new ``cost_id`` in *cost_table.csv*, and the loadings of an existing row are never edited: a
row's ``alpha_rate`` belongs to every policy written on it, while its expenses and
commission are today's assumptions. The one *mort_table.csv* is the first-order table of
every policy, the one *Stornoabzug* scale the deduction agreed with every policy, and
``Projection``'s ``bfz_min_si`` the *Mindestversicherungsleistung* agreed for every election
still ahead, so a book written on two of any of them runs as two. And the sum, the premium
and the terms are read as those agreed at issue: a contract that has changed one is stated
as its parts, as ``model-sec.md`` says.

.. rubric:: What is checked

Each reader checks the file it reads, over the whole of it at once, and the first rule that
fails raises ``ValueError``, naming the file and every point, line or key at fault: a
missing column, a repeated key, a value that is not a number or lies outside its range, a
path whose policy years leave a gap, opening columns that cannot be true together or of
that contract. ``KLV_DE_S`` met most of the first only when a projection reached them, and
read some without a word. Whether a point is still in cover at the valuation date, whether
the contract issues it, and whether the premium of a policy in force is a year's are rules
of the product rather than of the table, and ``Projection.proj_len`` checks them.

.. rubric:: The vectors

The readers return what the files hold, and no :mod:`~.KLV_DE_SEC.Projection` cell but
``model_point``, a reporting cell, reads them. The others read the arrays below instead, one
element at a time, a model point's attribute being the element at its position,
``data.issue_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or float64,
which compiles to a typed memoryview, never one of bools, objects or text.

Text the projection needs is decoded here, into the number it selects: the sex into the row
of the mortality table, the *Zahlweise* and its legal form into the instalments and today's
surcharge, the *Überschussverwendung* into its code, a scenario and a tariff into the number
of their row. A table keyed by more than a number becomes an array indexed by integers,
padded from 0, so that the index **is** the attained age or the 1-based year of the file:

=========================  =======  ================  ===============================
Cells                      dtype    Shape             From
=========================  =======  ================  ===============================
point_id()                 int64    [point]           the table's index
policy_count()             float64  [point]           ``policy_count``
duration_mth()             int64    [point]           ``duration_mth``
issue_year()               int64    [point]           ``issue_year``
issue_age()                int64    [point]           ``issue_age``
sex_code()                 int64    [point]           ``sex``: M 0, F 1
policy_term()              int64    [point]           ``policy_term``
prem_term()                int64    [point]           ``prem_term``
sum_assured()              float64  [point]           ``sum_assured``
death_ratio()              float64  [point]           ``death_ratio``
instalments()              int64    [point]           ``prem_freq``, joined
prem_freq_load()           float64  [point]           ``prem_freq``, joined, and
                                                      ``unterjaehrig_form``
rechnungszins()            float64  [point]           ``rechnungszins``
zillmer_on()               int64    [point]           ``zillmer_on``, 1 or 0
surplus_use_code()         int64    [point]           ``surplus_use``: ansammlung 0,
                                                      bonus 1, beitragsverrechnung 2
rating_factor()            float64  [point]           ``rating_factor``
bfz_year()                 int64    [point]           ``bfz_year``
prem_gross_pp_init()       float64  [point]           its column
prem_freq_load_init()      float64  [point]           its column
unisex_share_1st_init()    float64  [point]           its column
av_sur_pp_init()           float64  [point]           its column
bonus_si_init()            float64  [point]           its column
term_bonus_pp_init()       float64  [point]           its column
surplus_credit_pp_init()   float64  [point]           its column
bfz_si_pp_init()           float64  [point]           its column
hrz_max()                  float64  [point]           ``issue_year``, joined
zillmer_max()              float64  [point]           ``issue_year``, joined
cost_no()                  int64    [point]           ``cost_id``, numbered
alpha_rate()               float64  [cost]            *cost_table.csv*
beta_rate()                float64  [cost]            *cost_table.csv*
gamma_rate()               float64  [cost]            *cost_table.csv*
acq_expense()              float64  [cost]            *cost_table.csv*
maint_expense()            float64  [cost]            *cost_table.csv*
expense_infl()             float64  [cost]            *cost_table.csv*
claim_expense()            float64  [cost]            *cost_table.csv*
comm_init_rate()           float64  [cost]            *cost_table.csv*
comm_renew_rate()          float64  [cost]            *cost_table.csv*
mort_table_array()         float64  [sex, age]        *mort_table.csv*
mort_age_first()           int      scalar            *mort_table.csv*
mort_age_last()            int      scalar            *mort_table.csv*
lapse_rate_array()         float64  [year]            *lapse_table.csv*
storno_rate_array()        float64  [year]            *lapse_table.csv*
lapse_last_year()          int      scalar            *lapse_table.csv*
scenario_no()              int64    [point]           ``scenario_id``, numbered
decl_rate_array()          float64  [scenario, year]  *surplus_rate_table.csv*
term_rate_array()          float64  [scenario, year]  *surplus_rate_table.csv*
ans_rate_array()           float64  [scenario, year]  *surplus_rate_table.csv*
surplus_last_year()        int64    [scenario]        *surplus_rate_table.csv*
=========================  =======  ================  ===============================

**An array is read by element, never whole,** in this Space as in
:mod:`~.KLV_DE_SEC.Projection`: the compiler types an array cell as a memoryview only once
it has seen that every use of it is an element read, so an array derived here from another
reads the table instead. The padding holds NaN, which no formula reads: the
:mod:`~.KLV_DE_SEC.Projection` cell that reads the mortality table refuses an age outside
it, naming the point, and those that read a table by year read past its end the last year
it holds, as ``KLV_DE_S`` does.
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
    the rest are ``KLV_DE_S``'s, but ``duration_init``, which ``duration_mth`` replaces, and
    ``row_kind``, ``source_policy_id`` and ``source_mth``, which record where the generator
    took each shipped row from and which no formula reads.

    The checks run over the whole table at once, in this order, and the first that fails
    raises ``ValueError``, naming the column or every point it fails on:

    1. ``future_horizon_mth`` is a whole number of months, 0 or more;
    2. every column a formula reads is present;
    3. every number is one its column can hold, whole where it is a count of months or
       years, below ``2**53`` in size, and finite; a *Rechnungszins* above 0.1, or a
       ``death_ratio`` or a ``rating_factor`` above 10, is one given in per cent;
    4. no ``point_id`` appears twice;
    5. an opening column holds such a number on every policy in force whose cash flows read
       it, and nothing on a policy not in force;
    6. ``prem_term`` and ``bfz_year`` are at most ``policy_term``;
    7. a policy in force whose premiums are over brings no premium below 0, which its
       reserves would read; and a *Ratenzahlungszuschlag* is 1 where nothing is paid in
       instalments;
    8. it weighs the male rates above 0 in its tariff, unless it is a woman's written before
       2013, when a tariff could still price on sex;
    9. it brings no *Überschussguthaben*, *Bonussumme* or *Schlussüberschussanteil* before
       its first anniversary, which is the first to credit any;
    10. it brings a paid-up sum only past its ``bfz_year``, and none above the sum that one
        replaces.

    A paid-up sum within 1 per cent of that bound passes, as one rounded to the cent must.
    An opening column no cash flow of its point reads is returned as the table gives it, 0
    where it is blank and NaN where it is a text, so that a check which reads it sees what
    is there.  Whether a premium that runs is a year's is ``Projection``'s to say, which has
    the contract's net premium to hold it to: its ``proj_len`` refuses one that is not.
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
        ("issue_year", -big, big, True, "a whole number"),
        ("issue_age", 0.0, big, True, "a whole number of years, 0 or more"),
        ("policy_term", 1.0, big, True, "a whole number of years, 1 or more"),
        ("prem_term", 1.0, big, True, "a whole number of years, 1 or more"),
        ("sum_assured", above_0, inf, False, "a number above 0"),
        ("death_ratio", above_0, 10.0, False, "a number above 0, at most 10"),
        ("rechnungszins", 0.0, 0.1, False, "a number from 0 to 0.1"),
        ("zillmer_on", 0.0, 1.0, True, "0 or 1"),
        ("rating_factor", 1.0, 10.0, False, "a number from 1 to 10"),
        ("bfz_year", 0.0, big, True, "a whole number of years, 0 or more"),
    )
    state = ("prem_gross_pp_init", "prem_freq_load_init", "unisex_share_1st_init",
             "av_sur_pp_init", "bonus_si_init", "term_bonus_pp_init",
             "surplus_credit_pp_init", "bfz_si_pp_init")
    labels = ("policy_id", "sex", "smoker", "prem_freq", "unterjaehrig_form", "cost_id",
              "surplus_use", "scenario_id")
    for column in [rule[0] for rule in numbers] + list(state) + list(labels):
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
    months, years, bfz = values["duration_mth"], values["prem_term"], values["bfz_year"]
    count = table["prem_freq"].map(freq_loading_table()["instalments"])
    held = months > 0
    elected = (bfz > 0) & (months >= 12 * bfz)
    paying = held & ~elected & (months < 12 * years)
    next_bill = -(-months // (12 / count)) * (12 / count)
    offset = (paying & (table["surplus_use"] == "beitragsverrechnung") & (months >= 12)
              & (next_bill < 12 * (months // 12 + 1)))
    paid_up = elected & (values["policy_count"] > 0)
    in_force = "on a policy in force"
    while_paying = f"{in_force} whose premiums run"
    opening = (
        (state[0], above_0, inf, paying, f"a number above 0 {while_paying}"),
        (state[1], 1.0, 2.0 - 2.0 ** -52, paying,
         f"a number from 1 to below 2 {while_paying}"),
        (state[2], 0.0, 1.0, held, f"a number from 0 to 1 {in_force}"),
        (state[3], 0.0, inf, held, f"a number, 0 or more, {in_force}"),
        (state[4], 0.0, inf, held, f"a number, 0 or more, {in_force}"),
        (state[5], 0.0, inf, held, f"a number, 0 or more, {in_force}"),
        (state[6], 0.0, inf, offset, "a number, 0 or more, where beitragsverrechnung takes "
                                     "it off a bill to come"),
        (state[7], above_0, inf, paid_up, f"a number above 0 {in_force} past its bfz_year"),
    )
    for column, least, most, read, rule in opening:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        ok = (v >= least) & (v <= most) & (v < inf)
        bad = table.loc[read & ~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not at point_id "
                             f"{bad}")
        bad = table.loc[~held & ~(table[column].isna() | (v == 0)), "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 on a policy not in force, "
                             f"duration_mth 0 or less; it is not at point_id {bad}")
        values[column] = v.where(table[column].notna(), 0.0).astype("float64")
    level, load, share = (values[column] for column in state[:3])
    total, term = values["sum_assured"], values["policy_term"]
    no_instalments = (table["unterjaehrig_form"] == "echt") | (count == 1)
    rules = [
        (years <= term, "prem_term must be policy_term or less"),
        (bfz <= term, "bfz_year must be policy_term or less"),
        (~held | ((level >= 0) & (level < inf)),
         f"{state[0]} must be a number, 0 or more, {in_force}"),
        (~paying | ~no_instalments | (load == 1),
         f"{state[1]} must be 1 where prem_freq is one premium a year or unterjaehrig_form "
         f"is echt"),
        (~held | (share > 0) | ((table["sex"] == "F") & (values["issue_year"] < 2013)),
         f"{state[2]} must be above 0 on a policy in force, but a woman's of an issue_year "
         f"before 2013")]
    for column in state[3:6]:
        rules.append((~held | (months >= 12) | (values[column] == 0),
                      f"{column} must be 0 before the first anniversary, duration_mth 12"))
    rules += [
        (elected | (values[state[7]] == 0),
         f"{state[7]} must be 0 on a policy whose bfz_year is 0 or lies ahead"),
        (~(values[state[7]] > 1.01 * total), f"{state[7]} must be sum_assured or less")]
    for ok, rule in rules:
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not at point_id {bad}")
    return table.assign(**{column: values[column] for column in state}).set_index(
        "point_id")


def mort_table():
    """The first-order annual death rates by sex and attained age, from *mort_table.csv*,
    checked.

    ``KLV_DE_S``'s table, a **[std]** Makeham-form proxy standing in for DAV 2008 T, which
    is not public and is cited by name rather than shipped.  Refused, naming the lines, the
    header line 1: a missing column, a sex other than M or F, an age that is not a whole
    number from 0 to 150, a rate that is not a number from 0 to 1; and, naming the sex, ages
    that do not run over the file's whole range without a gap or a repeat.
    """
    name = mort_table_file                                           # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("sex", "age", "mort_rate_1st"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["mort_rate_1st"], errors="coerce")    # noqa: F821
    for ok, rule in (
            (table["sex"].isin(("M", "F")), "sex must be M or F; it is not"),
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150; it is not"),
            ((rate >= 0) & (rate <= 1),
             "mort_rate_1st must be a number from 0 to 1; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    table = table.assign(age=age.astype("int64"), mort_rate_1st=rate.astype("float64"))
    ages = list(range(int(age.min()), int(age.max()) + 1))
    for sex in ("M", "F"):
        if sorted(table.loc[table["sex"] == sex, "age"].tolist()) != ages:
            raise ValueError(f"{name}: the ages of sex {sex} must run from {ages[0]} to "
                             f"{ages[-1]} without a gap or a repeat")
    return table


def lapse_table():
    """The surrender rates and the *Stornoabzug* by **1-based** policy year, from
    *lapse_table.csv*, checked.

    ``KLV_DE_S``'s file, both columns **[std]**: ``lapse_rate`` is the decrement and
    ``storno_rate`` the deduction the surrender value suffers.  Refused: a missing column, a
    rate that is not a number from 0 to 1, naming the lines, and policy years that do not
    run from 1 without a gap or a repeat.  The final policy year's zero is
    ``Projection.lapse_rate``'s, not the table's.
    """
    name = lapse_file                                                # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    rates = ("lapse_rate", "storno_rate")
    for column in ("policy_year",) + rates:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    values = {}
    year = pd.to_numeric(table["policy_year"], errors="coerce")      # noqa: F821
    for column in rates:
        rate = pd.to_numeric(table[column], errors="coerce")         # noqa: F821
        bad = (table.index[~((rate >= 0) & (rate <= 1))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not on "
                             f"line {bad}")
        values[column] = rate.astype("float64")
    if sorted(year.tolist()) != list(range(1, len(table) + 1)):
        raise ValueError(f"{name}: the policy years must run from 1 without a gap or a "
                         f"repeat")
    return table.assign(policy_year=year.astype("int64"), **values)


def surplus_rate_table():
    """The declared surplus rates by scenario and year, from *surplus_rate_table.csv*,
    checked.

    ``KLV_DE_S``'s file: ``decl_rate`` is the *laufende Verzinsung*, a total from which the
    interest surplus is derived by subtracting the guarantee, ``term_rate`` the
    *Schlussüberschussanteilsatz* and ``ans_rate`` the *Ansammlungszinssatz*.  **Its
    policy_year is read here as the year from the valuation date**, 1-based: a declaration
    is made for a calendar year, so year 1 is the declaration credited in the twelve months
    after the valuation date to every policy, whatever its own policy year.  The two are one
    for a policy issued at the valuation date, which is every point of ``KLV_DE_S`` but one.

    Refused, naming the lines or the scenario: a missing column, a blank ``scenario_id``, a
    rate that is not a number from 0 to 0.2, a bound one given in per cent breaks, and a
    scenario whose years do not run from 1 without a gap or a repeat.
    """
    name = surplus_rate_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    rates = ("decl_rate", "term_rate", "ans_rate")
    for column in ("scenario_id", "policy_year") + rates:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    bad = (table.index[table["scenario_id"].isna()] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: scenario_id must not be blank; it is on line {bad}")
    values = {}
    year = pd.to_numeric(table["policy_year"], errors="coerce")      # noqa: F821
    for column in rates:
        rate = pd.to_numeric(table[column], errors="coerce")         # noqa: F821
        bad = (table.index[~((rate >= 0) & (rate <= 0.2))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 0.2; it is not "
                             f"on line {bad}")
        values[column] = rate.astype("float64")
    for scenario in table["scenario_id"].unique().tolist():
        years = year[table["scenario_id"] == scenario].tolist()
        if sorted(years) != list(range(1, len(years) + 1)):
            raise ValueError(f"{name}: the years of scenario {scenario} must run from 1 "
                             f"without a gap or a repeat")
    return table.assign(policy_year=year.astype("int64"), **values)


def cost_table():
    """The tariff loadings and the expense basis by ``cost_id``, from *cost_table.csv*,
    checked.

    ``KLV_DE_S``'s file, first order and second order on one row: ``alpha_rate``,
    ``beta_rate`` and ``gamma_rate`` are what the tariff charges, and the other six what the
    insurer expects to spend, the difference being the *Kostenüberschuss*.  The two halves
    are dated apart.  The loadings are the contract's: a policy keeps the ``alpha_rate`` it
    was written at in its *gezillmerte* reserve, so a new tariff takes a new ``cost_id``.
    The expenses and the commission are today's assumptions, in valuation-date euros.

    Refused, naming the ``cost_id``: a missing column, one that is blank or repeated, a
    loading or a commission rate that is not a number from 0 to 1, an expense that is not a
    number, 0 or more, and an ``expense_infl`` that is not a number from -0.2 to 0.2, as one
    in per cent is not.
    """
    name = cost_file                                                 # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    share, amount = (0.0, 1.0, "a number from 0 to 1"), (0.0, float("inf"),
                                                         "a number, 0 or more")
    columns = {"alpha_rate": share, "beta_rate": share, "gamma_rate": share,
               "acq_expense": amount, "maint_expense": amount,
               "expense_infl": (-0.2, 0.2, "a number from -0.2 to 0.2"),
               "claim_expense": amount, "comm_init_rate": share,
               "comm_renew_rate": share}
    for column in ["cost_id"] + list(columns):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    bad = (table.index[table["cost_id"].isna()] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: cost_id must not be blank; it is on line {bad}")
    bad = table.loc[table["cost_id"].duplicated(), "cost_id"].unique().tolist()
    if bad:
        raise ValueError(f"{name}: cost_id must appear once; it does not at cost_id {bad}")
    values = {}
    for column, (least, most, rule) in columns.items():
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.loc[~((v >= least) & (v <= most) & (v < float("inf"))),
                        "cost_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not at cost_id {bad}")
        values[column] = v.astype("float64")
    return table.assign(**values)


def freq_loading_table():
    """The *Ratenzahlungszuschlag* and instalments by *Zahlweise*, checked.

    ``KLV_DE_S``'s *freq_loading_table.csv*, indexed by ``prem_freq``.  Refused, naming the
    *Zahlweise*: a missing column, a repeated one, a number of instalments that does not
    divide the 12 months of a year, and a multiplier that is not a number from 1 to below 2,
    as one given without its 1, or in per cent, is not.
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
            ((load >= 1) & (load < 2),
             "prem_freq_load must be a number from 1 to below 2; it is not")):
        bad = table.loc[~ok, "prem_freq"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule} at prem_freq {bad}")
    return table.assign(instalments=count, prem_freq_load=load).set_index("prem_freq")


def deckrv_table():
    """The two DeckRV cohort ceilings by issue year, from *deckrv_table.csv*, checked.

    ``KLV_DE_S``'s file: ``hoechstrechnungszins`` is § 2's maximum technical interest rate
    for new business and ``hoechstzillmersatz`` § 4's maximum *Zillmersatz* as a share of
    the *Beitragssumme*.  Both are fixed at conclusion and stay with the contract for its
    whole term, so they are read at the policy's ``issue_year``, on neither clock.

    Refused: a missing column, a ceiling that is not a number from 0 to 1, naming the lines,
    and issue years that do not run without a gap or a repeat.
    """
    name = deckrv_file                                               # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    ceilings = ("hoechstrechnungszins", "hoechstzillmersatz")
    for column in ("issue_year",) + ceilings:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    values = {}
    year = pd.to_numeric(table["issue_year"], errors="coerce")       # noqa: F821
    for column in ceilings:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = (table.index[~((v >= 0) & (v <= 1))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not on "
                             f"line {bad}")
        values[column] = v.astype("float64")
    first = year.min()
    if sorted(year.tolist()) != [first + i for i in range(len(table))] or first % 1 != 0:
        raise ValueError(f"{name}: the issue years must be whole numbers that run without "
                         f"a gap or a repeat")
    return table.assign(issue_year=year.astype("int64"), **values).set_index("issue_year")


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


def issue_year():
    """The calendar year every model point was or will be concluded in: int64 [point]."""
    return model_point_table()["issue_year"].to_numpy(dtype="int64")


def issue_age():
    """The *Eintrittsalter* of every model point: int64 [point]."""
    return model_point_table()["issue_age"].to_numpy(dtype="int64")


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


def policy_term():
    """The *Versicherungsdauer* of every model point in years: int64 [point]."""
    return model_point_table()["policy_term"].to_numpy(dtype="int64")


def prem_term():
    """The *Beitragszahlungsdauer* of every model point in years: int64 [point]."""
    return model_point_table()["prem_term"].to_numpy(dtype="int64")


def sum_assured():
    """The guaranteed *Versicherungssumme* of every model point: float64 [point]."""
    return model_point_table()["sum_assured"].to_numpy(dtype="float64")


def death_ratio():
    """The *Todesfallleistung* of every point over its *Erlebensfallleistung*: float64
    [point]."""
    return model_point_table()["death_ratio"].to_numpy(dtype="float64")


def instalments():
    """The premium instalments a year of every point's *Zahlweise*: int64 [point].

    ``prem_freq`` joined to *freq_loading_table.csv*; one the table lacks is refused, naming
    every point that carries it.  A policy in force whose premiums are over, its paying term
    or its ``bfz_year`` behind it, needs none, and reads 1 where the table has no row.
    """
    table, freq = model_point_table(), freq_loading_table()
    count = table["prem_freq"].map(freq["instalments"])
    over = ((table["duration_mth"] >= 12 * table["prem_term"])
            | ((table["bfz_year"] > 0)
               & (table["duration_mth"] >= 12 * table["bfz_year"])))
    bad = table.index[count.isna() & ~over].tolist()
    if bad:
        raise ValueError(f"{freq_loading_file} has no row for the prem_freq of point_id "
                         f"{bad}")
    return count.fillna(1).to_numpy(dtype="int64")


def prem_freq_load():
    """Today's *Ratenzahlungszuschlag* multiplier of every point's *Zahlweise*: float64
    [point].

    ``prem_freq`` joined to *freq_loading_table.csv*, but 1 where ``unterjaehrig_form`` is
    ``echt``: there the sub-annual period is itself the *Versicherungsperiode*, nothing is
    paid in instalments, and the surcharge has no legal basis.  It is the surcharge of a
    policy issued at the valuation date or after it, and only there is a ``prem_freq`` the
    table lacks, or a form that is neither ``echt`` nor ``unecht``, refused, naming every
    point that carries it.  A policy in force pays its own, ``prem_freq_load_init``.
    """
    table, freq = model_point_table(), freq_loading_table()
    new, form = table["duration_mth"] <= 0, table["unterjaehrig_form"]
    load = table["prem_freq"].map(freq["prem_freq_load"])
    bad = table.index[new & load.isna()].tolist()
    if bad:
        raise ValueError(f"{freq_loading_file} has no row for the prem_freq of point_id "
                         f"{bad}")
    bad = table.index[new & ~form.isin(("echt", "unecht"))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: unterjaehrig_form must be echt or unecht; "
                         f"it is not at point_id {bad}")
    return load.where(form != "echt", 1.0).fillna(1.0).to_numpy(dtype="float64")


def rechnungszins():
    """The guaranteed technical rate of every point's own cohort: float64 [point]."""
    return model_point_table()["rechnungszins"].to_numpy(dtype="float64")


def zillmer_on():
    """Whether every model point is *gezillmert*, 1 or 0: int64 [point]."""
    return model_point_table()["zillmer_on"].to_numpy(dtype="int64")


def surplus_use_code():
    """Every point's *Überschussverwendung*: int64 [point], ``ansammlung`` 0, ``bonus`` 1
    and ``beitragsverrechnung`` 2, the codes ``Projection`` names.

    Any other is refused, naming every point that carries it.
    """
    table = model_point_table()
    codes = {"ansammlung": 0, "bonus": 1, "beitragsverrechnung": 2}
    bad = table.index[~table["surplus_use"].isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: surplus_use must be ansammlung, bonus or "
                         f"beitragsverrechnung; it is not at point_id {bad}")
    return table["surplus_use"].map(codes).to_numpy(dtype="int64")


def rating_factor():
    """The *Risikozuschlag* multiplier of every model point: float64 [point]."""
    return model_point_table()["rating_factor"].to_numpy(dtype="float64")


def bfz_year():
    """The policy year at whose end every point elects the *Beitragsfreistellung*, 0 for
    never: int64 [point]."""
    return model_point_table()["bfz_year"].to_numpy(dtype="int64")


def prem_gross_pp_init():
    """The guaranteed annual *Bruttobeitrag* of a policy in force: float64 [point].

    What the policy was written at, before the *Ratenzahlungszuschlag*; 0 on any other, and
    where the extract gives none because the premiums are over.
    """
    return model_point_table()["prem_gross_pp_init"].to_numpy(dtype="float64")


def prem_freq_load_init():
    """The *Ratenzahlungszuschlag* multiplier agreed with a policy in force: float64
    [point]; 0 on any other, and where the extract gives none because the premiums are
    over."""
    return model_point_table()["prem_freq_load_init"].to_numpy(dtype="float64")


def unisex_share_1st_init():
    """The male weight of the first-order rates a policy in force was written on: float64
    [point]; 0 on any other."""
    return model_point_table()["unisex_share_1st_init"].to_numpy(dtype="float64")


def av_sur_pp_init():
    """The *Überschussguthaben* a policy in force has accumulated: float64 [point]; 0 on any
    other."""
    return model_point_table()["av_sur_pp_init"].to_numpy(dtype="float64")


def bonus_si_init():
    """The *beitragsfreie Bonussumme* a policy in force has been credited: float64 [point];
    0 on any other."""
    return model_point_table()["bonus_si_init"].to_numpy(dtype="float64")


def term_bonus_pp_init():
    """The *Schlussüberschussanteil* a policy in force has been credited: float64 [point]; 0
    on any other."""
    return model_point_table()["term_bonus_pp_init"].to_numpy(dtype="float64")


def surplus_credit_pp_init():
    """The surplus credited to a policy in force at its opening anniversary: float64
    [point]; 0 on any other.

    What the bills of the policy year under way are net of under *Beitragsverrechnung*, the
    one *Überschussverwendung* that reads it.
    """
    return model_point_table()["surplus_credit_pp_init"].to_numpy(dtype="float64")


def bfz_si_pp_init():
    """The *beitragsfreie Versicherungssumme* of a policy already paid up: float64 [point];
    0 on any other."""
    return model_point_table()["bfz_si_pp_init"].to_numpy(dtype="float64")


def hrz_max():
    """§ 2 DeckRV's *Höchstrechnungszins* of every point's ``issue_year``: float64 [point].

    A year outside *deckrv_table.csv* reads the file's nearest one, as ``KLV_DE_S`` does.
    """
    table, years = deckrv_table(), model_point_table()["issue_year"]
    held = years.clip(int(table.index.min()), int(table.index.max()))
    return held.map(table["hoechstrechnungszins"]).to_numpy(dtype="float64")


def zillmer_max():
    """§ 4 DeckRV's *Höchstzillmersatz* of every point's ``issue_year``: float64 [point].

    Read as :func:`hrz_max` is.
    """
    table, years = deckrv_table(), model_point_table()["issue_year"]
    held = years.clip(int(table.index.min()), int(table.index.max()))
    return held.map(table["hoechstzillmersatz"]).to_numpy(dtype="float64")


def cost_no():
    """The number of every point's ``cost_id``, its place in *cost_table.csv*: int64
    [point].

    One the file lacks is refused, naming every point that carries it.
    """
    table, ids = model_point_table(), cost_table()["cost_id"].tolist()
    bad = table.index[~table["cost_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{cost_file} has no row for the cost_id of point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["cost_id"].map(numbers).to_numpy(dtype="int64")


def alpha_rate():
    """The *Zillmersatz* of each tariff, a share of the *Beitragssumme*: float64 [cost]."""
    return cost_table()["alpha_rate"].to_numpy(dtype="float64")


def beta_rate():
    """The *β-Kosten* of each tariff, a share of the *Bruttobeitrag*: float64 [cost]."""
    return cost_table()["beta_rate"].to_numpy(dtype="float64")


def gamma_rate():
    """The *γ-Kosten* of each tariff, a share of the *Versicherungssumme*: float64
    [cost]."""
    return cost_table()["gamma_rate"].to_numpy(dtype="float64")


def acq_expense():
    """The acquisition expense a policy costs when it is issued: float64 [cost]."""
    return cost_table()["acq_expense"].to_numpy(dtype="float64")


def maint_expense():
    """The maintenance expense a policy costs a year, at the valuation date: float64
    [cost]."""
    return cost_table()["maint_expense"].to_numpy(dtype="float64")


def expense_infl():
    """The annual inflation of the maintenance expense: float64 [cost]."""
    return cost_table()["expense_infl"].to_numpy(dtype="float64")


def claim_expense():
    """The settlement expense a death, a surrender or a maturity costs: float64 [cost]."""
    return cost_table()["claim_expense"].to_numpy(dtype="float64")


def comm_init_rate():
    """The initial commission, a share of the *Beitragssumme*: float64 [cost]."""
    return cost_table()["comm_init_rate"].to_numpy(dtype="float64")


def comm_renew_rate():
    """The renewal commission, a share of the *Beitrag* charged: float64 [cost]."""
    return cost_table()["comm_renew_rate"].to_numpy(dtype="float64")


def mort_table_array():
    """The first-order death rates by sex and age: float64 [sex, age].

    Row the sex on :func:`sex_code`'s codes, column the attained age, padded from 0 with NaN
    below :func:`mort_age_first`, which no formula reads.
    """
    table = mort_table()
    row = (table["sex"] == "F").to_numpy(dtype="int64")
    out = np.full((2, int(table["age"].max()) + 1), np.nan)          # noqa: F821
    out[row, table["age"].to_numpy(dtype="int64")] = table["mort_rate_1st"].to_numpy(
        dtype="float64")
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
    out[table["policy_year"].to_numpy(dtype="int64")] = table["lapse_rate"].to_numpy(
        dtype="float64")
    return out


def storno_rate_array():
    """The *Stornoabzug* by policy year: float64 [year], column 0 NaN."""
    table = lapse_table()
    out = np.full(len(table) + 1, np.nan)                            # noqa: F821
    out[table["policy_year"].to_numpy(dtype="int64")] = table["storno_rate"].to_numpy(
        dtype="float64")
    return out


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives its rates for: an int."""
    return int(lapse_table()["policy_year"].max())


def scenario_no():
    """The number of every point's ``scenario_id``, its place in *surplus_rate_table.csv*:
    int64 [point].

    One the file lacks is refused, naming every point that carries it.
    """
    table = model_point_table()
    ids = surplus_rate_table()["scenario_id"].unique().tolist()
    bad = table.index[~table["scenario_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{surplus_rate_file} has no scenario for the scenario_id of "
                         f"point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["scenario_id"].map(numbers).to_numpy(dtype="int64")


def decl_rate_array():
    """The *laufende Verzinsung* by scenario and year from the valuation date: float64
    [scenario, year].

    Column 0, no year, and the years past a scenario's :func:`surplus_last_year` hold NaN,
    which no formula reads.
    """
    table = surplus_rate_table()
    ids = table["scenario_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    years = table["policy_year"].to_numpy(dtype="int64")
    out = np.full((len(ids), int(table["policy_year"].max()) + 1), np.nan)  # noqa: F821
    out[table["scenario_id"].map(numbers).to_numpy(dtype="int64"), years] = table[
        "decl_rate"].to_numpy(dtype="float64")
    return out


def term_rate_array():
    """The *Schlussüberschussanteilsatz* by scenario and year from the valuation date:
    float64 [scenario, year], padded as :func:`decl_rate_array` is."""
    table = surplus_rate_table()
    ids = table["scenario_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    years = table["policy_year"].to_numpy(dtype="int64")
    out = np.full((len(ids), int(table["policy_year"].max()) + 1), np.nan)  # noqa: F821
    out[table["scenario_id"].map(numbers).to_numpy(dtype="int64"), years] = table[
        "term_rate"].to_numpy(dtype="float64")
    return out


def ans_rate_array():
    """The *Ansammlungszinssatz* by scenario and year from the valuation date: float64
    [scenario, year], padded as :func:`decl_rate_array` is."""
    table = surplus_rate_table()
    ids = table["scenario_id"].unique().tolist()
    numbers = {ids[i]: i for i in range(len(ids))}
    years = table["policy_year"].to_numpy(dtype="int64")
    out = np.full((len(ids), int(table["policy_year"].max()) + 1), np.nan)  # noqa: F821
    out[table["scenario_id"].map(numbers).to_numpy(dtype="int64"), years] = table[
        "ans_rate"].to_numpy(dtype="float64")
    return out


def surplus_last_year():
    """The last year each scenario declares its rates for: int64 [scenario]."""
    table = surplus_rate_table()
    return table.groupby("scenario_id", sort=False)["policy_year"].max().to_numpy(
        dtype="int64")


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

lapse_file = "lapse_table.csv"

surplus_rate_file = "surplus_rate_table.csv"

cost_file = "cost_table.csv"

freq_loading_file = "freq_loading_table.csv"

deckrv_file = "deckrv_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
