# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The eight input CSVs are read here, **once per model**, and referenced from
:mod:`~.Riester_DE_SEC.Projection` as ``data``. :mod:`~.Riester_DE_SEC.Projection` is
parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized Space
reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/riester_rente/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's IOSpec
machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Riester_DE_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Seven of the tables are Riester_DE_S's.** The two mortality tables, the surrender and
transfer rates, the earnings, the *Zulage* drivers, the declared rate and the
*Ratenzuschlag* are the files :mod:`~.Riester_DE_S` reads, read here in place: one copy of
each serves both models, so an edit to one reaches both, and :mod:`~.Riester_DE_S`'s
``Data`` says what each holds and what a replacement must preserve. The model point table is
this model's own, ``model_point_table_sec.csv``; it sits beside ``Riester_DE_S``'s
``model_point_table.csv``, which this model never opens. Every file but the model point
table carries a per-row ``provenance`` column.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

========================  ============================  ==========================
Reference                 Cells                         File
========================  ============================  ==========================
model_point_file          model_point_table()           model_point_table_sec.csv
mort_accum_file           mort_table_accum()            mort_table_accum.csv
annuity_mort_file         annuity_mort_table()          annuity_mort_table.csv
lapse_file                lapse_table()                 lapse_table.csv
zulage_file               zulage_schedule()             zulage_schedule.csv
income_file               income_schedule()             income_schedule.csv
surplus_file              surplus_scenario()            surplus_scenario.csv
freq_loading_file         freq_loading()                freq_loading.csv
========================  ============================  ==========================

.. rubric:: The in-force interface

``policy_count`` and ``duration_mth`` are the two columns of ``basiclife.BasicTerm_SE``: the
policies the point stands for, and the policy months **begun before the valuation date**.
The first counts the policies in force at that date, none that has ended by then; past the
*Rentenbeginn* those are the policies whose annuitant is alive. By the second a policy
issued on that date is 0; one issued two weeks before it is 1, its first contribution behind
it; one whose tenth anniversary it is, 120, and so is one whose tenth anniversary is two
weeks after it, because month 0 is the first to begin on that date or after it; and one
whose tenth anniversary was two weeks before it, 121. A policy issued ``k`` months after it
is ``-k``, ``k`` at most ``future_horizon_mth``, 120 as shipped. It replaces
``Riester_DE_S``'s ``duration_init``, a number of whole years.

Eleven more columns hold what a policy brings into the projection. They are measured as
month 0 opens, before anything that falls in it, and all but the last are per policy:

=========================  ========================================================
Column                     What a policy in force carries into the valuation date
=========================  ========================================================
dk_pp_init                 The *Deckungskapital*
surplus_pp_init            The *Überschussguthaben* beside it
guar_pp_init               The *Beitragsgarantie*: the contributions and *Zulagen*
                           credited, less what a biometric rider carved out and
                           what an *Eigenheimbetrag* or a *Versorgungsausgleich*
                           has taken off it
zulage_init_pp             The *Zulage* in flight, credited at the first policy
                           anniversary at or after the valuation date
income_init                The earnings the first contribution to come is struck on
zulage_cum_pp_init         The *Zulagen* credited so far
pool_gefoerdert_pp_init    The subsidised contributions credited so far, the
                           *Zulagen* among them
pool_ungefoerdert_pp_init  The unsubsidised ones
prem_freq_load_init        The *Ratenzuschlag* multiplier the contract pays, by its
                           own tariff, 1.03 for 3 per cent
annuity_month_pp_init      The monthly annuity in payment
pols_conv_init             The policies a running *Rentengarantiezeit* pays, all that
                           reached the *Rentenbeginn*: those of ``policy_count`` and
                           those whose annuitant has died since, whom it leaves out.
                           A count of its own, like ``policy_count``
=========================  ========================================================

The first five are ``Riester_DE_S``'s columns. **What the accounts hold goes by**
``duration_mth`` **and not by the date.** A policy year opens with the contributions, the
*Zulage* and the charges, and closes with the interest:

- On a multiple of 12 month 0 opens a policy year, and ``dk_pp_init``, ``surplus_pp_init``
  and ``guar_pp_init`` are the balances that year opens on: the interest and the surplus of
  the year before are in them, and nothing that falls in month 0 is. So it is with a policy
  on its anniversary, and with one whose anniversary is less than a month ahead. On the
  valuation date the interest of the second is still to be made, and no month of the
  projection makes it: its balances are brought forward to the anniversary.
- On any other number a policy year is under way, and they are the balances after its
  contributions and charges and before its interest.

A policy less than a month before its anniversary can also be given one month fewer, with
the balances before the year's interest. Month 0 then credits it, and month 1 opens the next
year. The same holds at the *Rentenbeginn*: less than a month before it the annuity is not
struck, and its two columns are 0.

A year's contributions are taken whole as the year opens. So the columns of a policy with a
year under way hold them whole, however many of the year's instalments are paid: those still
due are in the account, and in no month.

The two accounts are given with their sign: in the first years of a contract whose charges
exceed its contributions the *Deckungskapital* stands below 0. ``zulage_init_pp`` is the
*Zulage* the last contribution year begun before month 0 has earned; and ``income_init``
the earnings of the year before the first contribution to come.

**A column is asked for where a cash flow reads it** (:func:`model_point_rows`), and
elsewhere it may be left blank or hold what the administration system holds:

- the contribution's terms, ``contrib_form`` with ``contrib_ratio`` or
  ``contrib_fixed_pp``, ``contrib_extra_pp``, the paths ``income_id`` and ``zulage_id``, and
  ``prem_freq_load_init`` in force, while the saver's contributions are still to come;
  ``bfs_year`` and ``rider_prem_pp`` while a contribution year is, paid up or not;
- ``income_init`` where the first of those contributions falls due within a year of the
  valuation date, on a policy not in force too;
- ``beitragssumme`` on a policy not in force, and on one in force until the last
  acquisition charge is taken, which ``Projection.proj_len`` asks;
- ``rechnungszins`` and ``scenario_id`` while interest is still to be credited;
- the accounts, the guarantee and the *Zulage* in flight, with ``teilkapital_share`` and
  ``rentenfaktor_guar``, until the *Rentenbeginn* is past;
- ``annuity_month_pp_init`` once it is, and ``pols_conv_init`` in the
  *Rentengarantiezeit*;
- and the three running totals nowhere: they open diagnostics, and are 0 where blank.

On a policy not in force all of these but ``income_init`` are 0 or blank.

**What an extract must hold.** The contract as it stands at the valuation date, whatever it
was at issue: the contribution, the rider, the *Ratenzuschlag* and the *Rentenbeginn* are
read for what is to come. ``beitragssumme`` alone looks back, to the sum the acquisition
charge was struck on. ``rentenfaktor_guar`` is the contract's own, never 0: one that
guarantees none is given 1, and today's strikes its annuity. ``bfs_year`` is the 0-based
policy year contributions stop from, -1 for a contract that is never paid up: 4 stops them
on the fourth anniversary. ``Riester_DE_S`` counts it from the valuation date. 0 would be a
contract that never paid one, and is refused, because an extract may hold it for a contract
that is not paid up; and so is a year past the *Rentenbeginn*, which a year of the calendar
is.

An amount that is 0 in truth, where 0 is refused because it is what an extract holds that
leaves the amount out, is given as 0.01: the ``beitragssumme`` of a contract that bears no
acquisition charge, or the account of one whose capital has been withdrawn whole or used up
by its charges.

The *Rentenbeginn* is an anniversary, ``rentenbeginn_age - issue_age`` years after the
issue. In payment ``duration_mth`` counts from there: it is 12 times those years and the
months begun since the annuity did, whatever month of a policy year that was in, or the
*Rentengarantiezeit* ends too early.

The years ``t`` of *income_schedule.csv*, *zulage_schedule.csv* and *surplus_scenario.csv*
are the twelve months from each anniversary of the valuation date on, for every point: the
years of the calendar where that date is a 1 January. On another day a policy whose
contribution, or whose interest, falls due after the turn of the year is given paths of its
own, which begin with the later year. The charges, the *Stornoabzug* and the charge on a
transfer are References of ``Projection``, the one tariff of every point, as in
``Riester_DE_S``; a book written on two tariffs runs as two. A contract commuted as a
*Kleinbetragsrente* is no longer in force, and leaves the extract.

.. rubric:: What is checked

Each reader checks the file it reads, over the whole of it at once, and the first rule that
fails raises ``ValueError``, naming the file and every point, line or key at fault: a
missing column, a repeated key, a value that is not a number or lies outside its range, a
rate given in per cent among them, a run of ages or years with a gap, an opening state that
contradicts itself. ``Riester_DE_S`` met most of these only when a projection reached them,
and read some without a word. Whether a point is still short of the terminal age at the
valuation date, whether the contract issues it, whether one in force still bears an
acquisition charge, and whether the *Rentenfaktor* it guarantees is near today's are rules
of the product rather than of the table, and ``Projection.proj_len`` checks them.

.. rubric:: The vectors

The readers return what the files hold, and no :mod:`~.Riester_DE_SEC.Projection` cell but
``model_point``, a reporting cell, reads them. The others read the arrays below instead, one
element at a time, a model point's attribute being the element at its position,
``data.issue_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or float64,
which compiles to a typed memoryview, never one of bools, objects or text.

Text the projection needs is decoded here, into the number it selects: the contribution form
into a flag, the payment frequency into its *Ratenzuschlag*, an id into the number of its
path. A table keyed by more than a number becomes an array indexed by integers, padded from
0, so that the index **is** the attained age, the contract year or the year after the
valuation date:

===========================  =======  ================  ==============================
Cells                        dtype    Shape             From
===========================  =======  ================  ==============================
point_id()                   int64    [point]           the table's index
policy_count()               float64  [point]           ``policy_count``
duration_mth()               int64    [point]           ``duration_mth``
issue_age()                  int64    [point]           ``issue_age``
rentenbeginn_age()           int64    [point]           ``rentenbeginn_age``
rentengarantie_years()       int64    [point]           ``rentengarantie_years``
bfs_year()                   int64    [point]           ``bfs_year``
rechnungszins()              float64  [point]           ``rechnungszins``
beitragssumme()              float64  [point]           ``beitragssumme``
is_fixed()                   int64    [point]           ``contrib_form``: mindest 0,
                                                        fixed 1
contrib_fixed_pp()           float64  [point]           ``contrib_fixed_pp``
contrib_ratio()              float64  [point]           ``contrib_ratio``
contrib_extra_pp()           float64  [point]           ``contrib_extra_pp``
rider_prem_pp()              float64  [point]           ``rider_prem_pp``
teilkapital_share()          float64  [point]           ``teilkapital_share``
rentenfaktor_guar()          float64  [point]           ``rentenfaktor_guar``
prem_freq_load()             float64  [point]           ``prem_freq``, joined
dk_pp_init()                 float64  [point]           its column
surplus_pp_init()            float64  [point]           its column
guar_pp_init()               float64  [point]           its column
zulage_init_pp()             float64  [point]           its column
income_init()                float64  [point]           its column
zulage_cum_pp_init()         float64  [point]           its column
pool_gefoerdert_pp_init()    float64  [point]           its column
pool_ungefoerdert_pp_init()  float64  [point]           its column
prem_freq_load_init()        float64  [point]           its column
annuity_month_pp_init()      float64  [point]           its column
pols_conv_init()             float64  [point]           its column
income_no()                  int64    [point]           ``income_id``, numbered
income_array()               float64  [path, year]      *income_schedule.csv*
income_last_year()           int64    [path]            *income_schedule.csv*
zulage_no()                  int64    [point]           ``zulage_id``, numbered
zulage_unmittelbar_array()   float64  [path, year]      *zulage_schedule.csv*
kinder_pre2008_array()       float64  [path, year]      *zulage_schedule.csv*
kinder_post2008_array()      float64  [path, year]      *zulage_schedule.csv*
zulage_bonus_array()         float64  [path, year]      *zulage_schedule.csv*
zulage_last_year()           int64    [path]            *zulage_schedule.csv*
scenario_no()                int64    [point]           ``scenario_id``, numbered
decl_rate_array()            float64  [scenario, year]  *surplus_scenario.csv*
decl_last_year()             int64    [scenario]        *surplus_scenario.csv*
mort_accum_array()           float64  [age]             *mort_table_accum.csv*
mort_accum_age_first()       int      scalar            *mort_table_accum.csv*
mort_accum_age_last()        int      scalar            *mort_table_accum.csv*
annuity_qx_array()           float64  [age]             *annuity_mort_table.csv*
annuity_improve_array()      float64  [age]             *annuity_mort_table.csv*
annuity_age_first()          int      scalar            *annuity_mort_table.csv*
annuity_age_last()           int      scalar            *annuity_mort_table.csv*
lapse_rate_array()           float64  [year]            *lapse_table.csv*
transfer_rate_array()        float64  [year]            *lapse_table.csv*
lapse_last_year()            int      scalar            *lapse_table.csv*
===========================  =======  ================  ==============================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Riester_DE_SEC.Projection`: the compiler types an array cell as a memoryview only
once it has seen that every use of it is an element read, so an array derived here from
another reads the table instead. The padding holds NaN, which no formula reads: the
:mod:`~.Riester_DE_SEC.Projection` cell that reads a table refuses an age or a year outside
it, naming the point.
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


def model_point_rows():
    """The rows of *model_point_table_sec.csv* as the file holds them, and beside them what
    each point still has ahead of it at the valuation date.

    Read here once.  A missing column is refused by its name; what the rows hold is for
    :func:`model_point_table` to check.  ``row_kind``, ``source_policy_id`` and
    ``source_mth``, which record where the generator took each shipped row from, are read
    by no formula, so a table of your own needs none of them.

    Five columns of bools are added, for five things a point may have ahead:

    ``conversion_ahead``
        the *Rentenbeginn*, which may fall on the valuation date itself;

    ``interest_ahead``
        a credit of interest, which every policy year before the *Rentenbeginn* closes with;

    ``contrib_year_ahead``
        the first day of a policy year before the *Rentenbeginn*;

    ``contribution_ahead``
        a contribution of the saver on such a day, which a paid-up contract no longer has;

    ``guaranteed_ahead``
        an instalment of the annuity inside the *Rentengarantiezeit*, the *Rentenbeginn*
        being past.

    These decide which columns a point is asked for: :func:`model_point_table` checks a
    number, and the cells that decode a text its text, on the points whose cash flows read
    it and on no other.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "policy_id", "sex", "policy_count", "duration_mth",
                   "issue_age", "rentenbeginn_age", "rentengarantie_years",
                   "rechnungszins", "beitragssumme", "contrib_form", "contrib_fixed_pp",
                   "contrib_ratio", "contrib_extra_pp", "rider_prem_pp", "bfs_year",
                   "prem_freq", "income_id", "zulage_id", "scenario_id",
                   "teilkapital_share", "rentenfaktor_guar", "dk_pp_init",
                   "surplus_pp_init", "guar_pp_init", "zulage_init_pp", "income_init",
                   "zulage_cum_pp_init", "pool_gefoerdert_pp_init",
                   "pool_ungefoerdert_pp_init", "prem_freq_load_init",
                   "annuity_month_pp_init", "pols_conv_init"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    mth, age, start, stop, years = (
        pd.to_numeric(table[column], errors="coerce")                # noqa: F821
        for column in ("duration_mth", "issue_age", "rentenbeginn_age", "bfs_year",
                       "rentengarantie_years"))
    saving = start - age
    first = -(-mth.clip(lower=0) // 12)
    ages, opens = saving > 0, (saving > 0) & (first < saving)
    return table.assign(
        conversion_ahead=ages & (mth <= 12 * saving),
        interest_ahead=ages & (mth < 12 * saving),
        contrib_year_ahead=opens,
        contribution_ahead=opens & ((stop < 0) | (first < stop)),
        guaranteed_ahead=ages & (mth > 12 * saving) & (mth < 12 * (saving + years)))


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``.  Thirteen columns are the in-force interface (the Space
    docstring); the rest are ``Riester_DE_S``'s, but ``duration_init``, which
    ``duration_mth`` replaces, and the three no formula reads (:func:`model_point_rows`).

    The checks run over the whole table at once, in this order, and the first that fails
    raises ``ValueError``, naming the column or every point it fails on:

    1. ``future_horizon_mth`` is a whole number of months, 0 or more;
    2. every column a formula reads is present;
    3. every number a cash flow of its point reads (:func:`model_point_rows`) is one its
       column can hold, whole where it is a count of months or years, below ``2**53`` in
       size, and finite;
    4. no ``point_id`` appears twice;
    5. ``rentenbeginn_age`` is above ``issue_age``; ``bfs_year`` is neither 0 nor past the
       *Rentenbeginn* while a contribution year is still to come; and a policy with a
       contribution still to come has one above 0;
    6. a policy not in force brings none of the opening columns but ``income_init``;
    7. a policy in force up to its *Rentenbeginn* brings no annuity and no count of those
       paid one; a *Deckungskapital* other than 0, because 0 is what an extract holds that
       leaves the account out; and no *Überschussguthaben* before its first anniversary,
       which is the first to credit any;
    8. the policies a running *Rentengarantiezeit* pays are no fewer than those in force.  A
       count within 1 per cent passes, as one rounded in the extract must.

    ``beitragssumme`` is asked for here on a policy not in force.  The years one in force
    bears its charge for are a Reference of ``Projection``, whose ``proj_len`` asks for it.
    A number no cash flow of its point reads is returned as given, in its column's range or
    not; a blank, a text or an infinity as 0, and ``bfs_year`` as -1.
    """
    name = model_point_file                                          # noqa: F821
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < float("inf") and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or "
                         f"more, not {float(horizon)}")
    rows = model_point_rows()
    table = rows.drop(columns=[c for c in rows.columns if c.endswith("_ahead")])
    accounts = ("dk_pp_init", "surplus_pp_init", "guar_pp_init", "zulage_init_pp",
                "prem_freq_load_init")
    totals = ("zulage_cum_pp_init", "pool_gefoerdert_pp_init", "pool_ungefoerdert_pp_init")
    annuity = ("annuity_month_pp_init", "pols_conv_init")
    terms = ("point_id", "policy_count", "duration_mth", "issue_age", "rentenbeginn_age",
             "rentengarantie_years", "bfs_year", "rechnungszins", "beitragssumme",
             "contrib_fixed_pp", "contrib_ratio", "contrib_extra_pp", "rider_prem_pp",
             "teilkapital_share", "rentenfaktor_guar", "income_init")
    given = {column: pd.to_numeric(table[column], errors="coerce")   # noqa: F821
             for column in (*terms, *accounts, *totals, *annuity)}
    every = pd.Series(True, index=table.index)                       # noqa: F821
    mth, fixed = given["duration_mth"], table["contrib_form"] == "fixed"
    held, due, converts = mth > 0, rows["contribution_ahead"], rows["conversion_ahead"]
    kept, guaranteed = held & converts, rows["guaranteed_ahead"]
    paid = held & ~converts & (
        (given["policy_count"] > 0) | (guaranteed & (given["pols_conv_init"] > 0)))
    above_0, big, inf = 5e-324, 2.0 ** 53 - 1, float("inf")
    amount, years = "a number, 0 or more", "a whole number of years, 0 or more"
    numbers = (
        ("point_id", -big, big, True, every, "a whole number"),
        ("policy_count", 0.0, inf, False, every, amount),
        ("duration_mth", -float(horizon), big, True, every,
         f"a whole number of months, {-int(horizon)} or more"),
        ("issue_age", 0.0, big, True, every, years),
        ("rentenbeginn_age", 0.0, big, True, every, years),
        ("rentengarantie_years", 0.0, big, True, every, years),
        ("bfs_year", -1.0, big, True, rows["contrib_year_ahead"],
         "a whole number, -1 or more"),
        ("rechnungszins", 0.0, 0.1, False, rows["interest_ahead"],
         "a number from 0 to 0.1"),
        ("beitragssumme", above_0, inf, False, mth <= 0, "a number above 0"),
        ("contrib_fixed_pp", 0.0, inf, False, due & fixed, amount),
        ("contrib_ratio", 0.0, 10.0, False, due & ~fixed, "a number from 0 to 10"),
        ("contrib_extra_pp", 0.0, inf, False, due, amount),
        ("rider_prem_pp", 0.0, inf, False, rows["contrib_year_ahead"], amount),
        ("teilkapital_share", 0.0, 1.0, False, converts, "a number from 0 to 1"),
        ("rentenfaktor_guar", 1.0, inf, False, converts,
         "a number, 1 or more, in euros a month for 10 000 euros of capital"),
        ("income_init", 0.0, inf, False, due & (mth > -12), amount),
        ("dk_pp_init", -inf, inf, False, kept, "a number"),
        ("surplus_pp_init", -inf, inf, False, kept, "a number"),
        ("guar_pp_init", above_0, inf, False, kept, "a number above 0"),
        ("zulage_init_pp", 0.0, inf, False, kept, amount),
        ("prem_freq_load_init", 0.5, 1.5, False, held & due, "a number from 0.5 to 1.5"),
        *((column, 0.0, inf, False, held & table[column].notna(), amount)
          for column in totals),
        ("annuity_month_pp_init", above_0, inf, False, paid, "a number above 0"),
        ("pols_conv_init", 0.0, inf, False, guaranteed, amount))
    values = {}
    for column, least, most, whole, read, rule in numbers:
        v = given[column]
        ok = (v >= least) & (v <= most) & (v.abs() < inf)
        number = v.abs() < inf
        if whole:
            ok, number = ok & (v % 1 == 0), (v.abs() <= big) & (v % 1 == 0)
        bad = table.loc[read & ~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not at point_id "
                             f"{bad}")
        values[column] = v.where(number, -1 if column == "bfs_year" else 0)
    repeated = table.loc[values["point_id"].duplicated(), "point_id"].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    own = values["contrib_ratio"].where(~fixed, values["contrib_fixed_pp"])
    stop, saving = values["bfs_year"], values["rentenbeginn_age"] - values["issue_age"]
    rules = [(saving > 0, "rentenbeginn_age must be above issue_age"),
             (~rows["contrib_year_ahead"] | ((stop != 0) & (stop <= saving)),
              "bfs_year must be -1 for never, or the first policy year without a "
              "contribution, from 1 to rentenbeginn_age - issue_age"),
             (~due | (own > 0) | (values["contrib_extra_pp"] > 0),
              "contrib_ratio, or contrib_fixed_pp on the fixed form, must be above 0 on a "
              "policy with contributions still to come and a contrib_extra_pp of 0")]
    rules += [
        (held | table[column].isna() | (given[column] == 0),
         f"{column} must be 0 on a policy not in force, duration_mth 0 or less")
        for column in (*accounts, *totals, *annuity)]
    rules += [
        (~kept | table[column].isna() | (given[column] == 0),
         f"{column} must be 0 on a policy whose Rentenbeginn is not past, duration_mth "
         f"12 * (rentenbeginn_age - issue_age) or less")
        for column in annuity]
    rules += [
        (~kept | (values["dk_pp_init"] != 0),
         "dk_pp_init must be other than 0 on a policy in force up to its Rentenbeginn"),
        (~kept | (mth >= 12) | (values["surplus_pp_init"] == 0),
         "surplus_pp_init must be 0 before the first anniversary, duration_mth 12"),
        (~guaranteed | (values["pols_conv_init"] >= 0.99 * values["policy_count"]),
         "pols_conv_init must be policy_count or more in the Rentengarantiezeit")]
    for ok, rule in rules:
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not at point_id {bad}")
    return table.assign(**values).set_index("point_id")


def mort_table_accum():
    """Accumulation-phase death rates by attained age, from *mort_table_accum.csv*.

    ``Riester_DE_S``'s file, a **[std]** proxy for **DAV 2008 T**, which is proprietary and
    is not redistributed here.  Ages 16 to 110, no improvement dimension: a first-order
    death basis does not anticipate mortality improvement, because on a death cover
    improvement favours the insurer.  Refused, naming the lines, the header line 1: a
    missing column, an age that is not a whole number from 0 to 150, a rate that is not a
    number from 0 to 1, and ages that leave a gap or repeat.
    """
    name = mort_accum_file                                           # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("age", "qx"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["qx"], errors="coerce")               # noqa: F821
    for ok, rule in (
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150"),
            ((rate >= 0) & (rate <= 1), "qx must be a number from 0 to 1")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    ages = sorted(age.tolist())
    if not ages or ages != list(range(int(ages[0]), int(ages[0]) + len(ages))):
        raise ValueError(f"{name}: the ages must run without a gap or a repeat")
    return table.assign(age=age.astype("int64"),
                        qx=rate.astype("float64")).set_index("age")


def annuity_mort_table():
    """Annuitant base rates and improvement scale by attained age.

    Read from *annuity_mort_table.csv*, ``Riester_DE_S``'s file, ages 55 to 110.  A
    **[std]** *generational* proxy for **DAV 2004 R**: ``qx_base`` is the rate in the base
    calendar year and ``improvement`` the annual rate of decline, so the applied rate
    depends on **both** attained age and calendar year.  That two-dimensional structure is
    the property a replacement may not drop.  Refused, naming the lines: a missing column,
    an age that is not a whole number from 0 to 150, a rate that is not a number from 0 to
    1, an improvement that is not a number from -0.5 to 0.5, and ages that leave a gap or
    repeat.
    """
    name = annuity_mort_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("age", "qx_base", "improvement"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["qx_base"], errors="coerce")          # noqa: F821
    improve = pd.to_numeric(table["improvement"], errors="coerce")   # noqa: F821
    for ok, rule in (
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150"),
            ((rate >= 0) & (rate <= 1), "qx_base must be a number from 0 to 1"),
            ((improve >= -0.5) & (improve <= 0.5),
             "improvement must be a number from -0.5 to 0.5")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    ages = sorted(age.tolist())
    if not ages or ages != list(range(int(ages[0]), int(ages[0]) + len(ages))):
        raise ValueError(f"{name}: the ages must run without a gap or a repeat")
    return table.assign(
        age=age.astype("int64"), qx_base=rate.astype("float64"),
        improvement=improve.astype("float64")).set_index("age")


def lapse_table():
    """Surrender and transfer-out rates by contract duration, from *lapse_table.csv*.

    ``Riester_DE_S``'s file.  The ``duration`` key is the **contract year**, 1-based and
    contractual: row ``n`` is contract year ``n``, and the projection reaches it through
    ``contract_year(t)``, one more than the completed contract years ``duration(t)``.

    Two rates, not one.  ``lapse_rate`` is a *Kündigung*, which repays every Zulage and
    every § 10a relief and taxes the accumulated growth; ``transfer_rate`` is an
    *Anbieterwechsel* under the statutory *Wechselrecht*, which carries none of those
    consequences.  The second is set **above** the first at every duration for that
    reason, and a model of this book carrying only a lapse rate has mis-specified it.

    Refused, naming the lines: a missing column, a rate that is not a number from 0 to 1,
    and durations that do not run from 1 without a gap or a repeat.
    """
    name = lapse_file                                                # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("duration", "lapse_rate", "transfer_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    year = pd.to_numeric(table["duration"], errors="coerce")         # noqa: F821
    rates = {}
    for column in ("lapse_rate", "transfer_rate"):
        rate = pd.to_numeric(table[column], errors="coerce")         # noqa: F821
        bad = (table.index[~((rate >= 0) & (rate <= 1))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"on line {bad}")
        rates[column] = rate.astype("float64")
    if not len(table) or sorted(year.tolist()) != list(range(1, len(table) + 1)):
        raise ValueError(f"{name}: the durations must run from 1 without a gap or a repeat")
    return table.assign(duration=year.astype("int64"), **rates).set_index("duration")


def zulage_schedule():
    """The Zulage entitlement drivers by schedule id and year after the valuation date.

    Read from *zulage_schedule.csv*, ``Riester_DE_S``'s file.  The ``t`` key counts years
    **from the valuation date**, 0-based, running ``0 ... 59``, and is read at the year a
    contribution year starts in.  Four drivers per row: ``unmittelbar``, the indicator that
    the *Grundzulage* is drawn at all; ``n_kinder_pre2008`` and ``n_kinder_post2008``, the
    counts of children for whom *Kindergeld* is drawn at the 185 € and the 300 € rate — a
    permanent **birth-cohort** split, not a transition, so a contract can carry both at
    once; and ``bonus``, the once-in-a-lifetime *Berufseinsteiger-Bonus*.  The schedule is
    exogenous because *Kindergeld* is a household fact the insurance contract does not
    observe, which is the most awkward feature of this product for a per-policy projection.

    Refused, naming the lines or the schedule: a missing column, a blank id, a driver that
    is not a number, 0 or more, and a schedule whose years do not run from 0 without a gap
    or a repeat.
    """
    name = zulage_file                                               # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    drivers = ("unmittelbar", "n_kinder_pre2008", "n_kinder_post2008", "bonus")
    for column in ("zulage_id", "t", *drivers):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    bad = (table.index[table["zulage_id"].isna()] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: zulage_id must be given; it is not on line {bad}")
    values = {}
    for column in drivers:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = (table.index[~((v >= 0) & (v < float("inf")))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, 0 or more; it is not on "
                             f"line {bad}")
        values[column] = v.astype("float64")
    year = pd.to_numeric(table["t"], errors="coerce")                # noqa: F821
    for key in table["zulage_id"].unique().tolist():
        years = sorted(year[table["zulage_id"] == key].tolist())
        if years != list(range(len(years))):
            raise ValueError(f"{name}: the years of {key} must run from 0 without a gap or "
                             f"a repeat")
    return table.assign(t=year.astype("int64"), **values).set_index(["zulage_id", "t"])


def income_schedule():
    """Contribution-liable earnings by schedule id and year after the valuation date.

    Read from *income_schedule.csv*, ``Riester_DE_S``'s file.  The ``t`` key counts years
    **from the valuation date**, 0-based, running ``0 ... 59``, and row ``t`` holds the
    earnings of that year.  The § 86 *Mindesteigenbeitrag* is struck on the **previous**
    calendar year, so a contribution year that starts in year ``t`` reads row ``t - 1``, and
    one that starts in year 0 the model point's ``income_init``.  The ``zero`` path encodes
    a *mittelbar zulageberechtigt* spouse, who has no contribution-liable earnings of their
    own and whose *Mindesteigenbeitrag* is therefore the 60 € *Sockelbeitrag*.

    Refused, naming the lines or the schedule: a missing column, a blank id, an income that
    is not a number, 0 or more, and a schedule whose years do not run from 0 without a gap
    or a repeat.
    """
    name = income_file                                               # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("income_id", "t", "income"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    income = pd.to_numeric(table["income"], errors="coerce")         # noqa: F821
    for ok, rule in (
            (table["income_id"].notna(), "income_id must be given"),
            ((income >= 0) & (income < float("inf")),
             "income must be a number, 0 or more")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    year = pd.to_numeric(table["t"], errors="coerce")                # noqa: F821
    for key in table["income_id"].unique().tolist():
        years = sorted(year[table["income_id"] == key].tolist())
        if years != list(range(len(years))):
            raise ValueError(f"{name}: the years of {key} must run from 0 without a gap or "
                             f"a repeat")
    return table.assign(t=year.astype("int64"),
                        income=income.astype("float64")).set_index(["income_id", "t"])


def surplus_scenario():
    """The declared *laufende Verzinsung* by scenario id and year after the valuation date.

    Read from *surplus_scenario.csv*, ``Riester_DE_S``'s file.  The ``t`` key counts years
    **from the valuation date**, 0-based, running ``0 ... 89``, and is read at the year of
    the credit.  Two paths ship: ``base`` at 2,30 % level and ``low`` at 0,50 % level.  The
    declared rate **includes** the *Rechnungszins* — adding the two is the German arithmetic
    error this model is built to make visible — so ``decl_rate - rechnungszins`` is the
    *laufende Zinsüberschussbeteiligung* and is what accrues in the *Überschussguthaben*.
    It is the largest single lever in the model and the least supported: no declared rate at
    any carrier was established.

    Refused, naming the lines or the scenario: a missing column, a blank id, a rate that is
    not a number from 0 to 0.2, and a scenario whose years do not run from 0 without a gap
    or a repeat.
    """
    name = surplus_file                                              # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("scenario_id", "t", "decl_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    rate = pd.to_numeric(table["decl_rate"], errors="coerce")        # noqa: F821
    for ok, rule in (
            (table["scenario_id"].notna(), "scenario_id must be given"),
            ((rate >= 0) & (rate <= 0.2), "decl_rate must be a number from 0 to 0.2")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    year = pd.to_numeric(table["t"], errors="coerce")                # noqa: F821
    for key in table["scenario_id"].unique().tolist():
        years = sorted(year[table["scenario_id"] == key].tolist())
        if years != list(range(len(years))):
            raise ValueError(f"{name}: the years of {key} must run from 0 without a gap or "
                             f"a repeat")
    return table.assign(t=year.astype("int64"),
                        decl_rate=rate.astype("float64")).set_index(["scenario_id", "t"])


def freq_loading():
    """The *Ratenzuschlag* multiplier by payment frequency, from *freq_loading.csv*.

    ``Riester_DE_S``'s file: today's tariff, which prices new business alone, a policy in
    force keeping its own (``prem_freq_load_init``).  A **charge** and never a credit: the
    saver pays ``eigenbeitrag_pp x load`` while only ``eigenbeitrag_pp`` reaches the
    *Sparbeitrag* base and the *Beitragsgarantie*, so the loading enlarges the premium
    income and nothing else.  Crediting it to the account is a listed modeling pitfall.
    Refused, naming the frequency: a missing column, a repeated one, and a multiplier that
    is not a number from 0.5 to 1.5, which a surcharge given as a rate or in per cent is
    not.
    """
    name = freq_loading_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("prem_freq", "load"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    load = pd.to_numeric(table["load"], errors="coerce")             # noqa: F821
    for ok, rule in (
            (~table["prem_freq"].duplicated(), "prem_freq must appear once; it does not"),
            ((load >= 0.5) & (load <= 1.5),
             "load must be a number from 0.5 to 1.5; it is not")):
        bad = table.loc[~ok, "prem_freq"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule} at prem_freq {bad}")
    return table.assign(load=load.astype("float64")).set_index("prem_freq")


# ==========================================================================
# The model points as vectors, in table order

def point_id():
    """The ``point_id`` of every model point, in table order: int64 [point].

    ``Projection[i]`` projects ``point_id()[i]``, and the names ``Projection`` returns are
    looked up in the readers under the same label.
    """
    return model_point_table().index.to_numpy(dtype="int64")


def policy_count():
    """The policies every model point stands for: float64 [point]."""
    return model_point_table()["policy_count"].to_numpy(dtype="float64")


def duration_mth():
    """The policy months of every point begun before the valuation date: int64 [point]."""
    return model_point_table()["duration_mth"].to_numpy(dtype="int64")


def issue_age():
    """The contractual age at issue of every model point: int64 [point]."""
    return model_point_table()["issue_age"].to_numpy(dtype="int64")


def rentenbeginn_age():
    """The age every contract's *Rentenbeginn* falls at: int64 [point]."""
    return model_point_table()["rentenbeginn_age"].to_numpy(dtype="int64")


def rentengarantie_years():
    """The years of every contract's *Rentengarantiezeit*: int64 [point]."""
    return model_point_table()["rentengarantie_years"].to_numpy(dtype="int64")


def bfs_year():
    """The 0-based policy year every contract is paid up from, -1 for never: int64
    [point]."""
    return model_point_table()["bfs_year"].to_numpy(dtype="int64")


def rechnungszins():
    """The *Rechnungszins* of every model point's cohort: float64 [point]."""
    return model_point_table()["rechnungszins"].to_numpy(dtype="float64")


def beitragssumme():
    """The agreed *Beitragssumme* of every model point: float64 [point]."""
    return model_point_table()["beitragssumme"].to_numpy(dtype="float64")


def is_fixed():
    """Whether every model point pays a stated amount: int64 [point].

    ``contrib_form`` ``mindest`` is 0, the statutory minimum, and ``fixed`` 1.  Another form
    is refused, naming every point that carries it and has contributions still to come, the
    only points whose cash flows read it; on the others it is 0.
    """
    name = model_point_file                                          # noqa: F821
    table = model_point_table()
    read = model_point_rows()["contribution_ahead"].to_numpy()
    bad = table.index[read & ~table["contrib_form"].isin(("mindest", "fixed"))].tolist()
    if bad:
        raise ValueError(f"{name}: contrib_form must be mindest or fixed; it is not at "
                         f"point_id {bad}")
    return (table["contrib_form"] == "fixed").to_numpy(dtype="int64")


def contrib_fixed_pp():
    """The stated annual own contribution of every model point: float64 [point]."""
    return model_point_table()["contrib_fixed_pp"].to_numpy(dtype="float64")


def contrib_ratio():
    """The share of the minimum contribution every model point pays: float64 [point]."""
    return model_point_table()["contrib_ratio"].to_numpy(dtype="float64")


def contrib_extra_pp():
    """The unsubsidised annual contribution of every model point: float64 [point]."""
    return model_point_table()["contrib_extra_pp"].to_numpy(dtype="float64")


def rider_prem_pp():
    """The annual premium of every model point's biometric rider: float64 [point]."""
    return model_point_table()["rider_prem_pp"].to_numpy(dtype="float64")


def teilkapital_share():
    """The share every contract pays out at the *Rentenbeginn*: float64 [point]."""
    return model_point_table()["teilkapital_share"].to_numpy(dtype="float64")


def rentenfaktor_guar():
    """The guaranteed *Rentenfaktor* of every model point, € a month per 10 000 €: float64
    [point]."""
    return model_point_table()["rentenfaktor_guar"].to_numpy(dtype="float64")


def prem_freq_load():
    """The *Ratenzuschlag* multiplier of every point's payment frequency on today's tariff:
    float64 [point].

    ``prem_freq`` joined to *freq_loading.csv*.  A frequency the table lacks is refused,
    naming every point still to be issued that carries it.  No other point reads the table,
    and its element is 1 where the table has no row for it.
    """
    name = freq_loading_file                                         # noqa: F821
    table, load = model_point_table(), freq_loading()["load"]
    read = (model_point_rows()["contribution_ahead"].to_numpy()
            & (table["duration_mth"] <= 0))
    bad = table.index[read & ~table["prem_freq"].isin(load.index)].tolist()
    if bad:
        raise ValueError(f"{name} has no row for the prem_freq of point_id {bad}")
    return table["prem_freq"].map(load).fillna(1.0).to_numpy(dtype="float64")


def dk_pp_init():
    """The *Deckungskapital* every policy in force brings: float64 [point]."""
    return model_point_table()["dk_pp_init"].to_numpy(dtype="float64")


def surplus_pp_init():
    """The *Überschussguthaben* every policy in force brings: float64 [point]."""
    return model_point_table()["surplus_pp_init"].to_numpy(dtype="float64")


def guar_pp_init():
    """The *Beitragsgarantie* every policy in force brings: float64 [point]."""
    return model_point_table()["guar_pp_init"].to_numpy(dtype="float64")


def zulage_init_pp():
    """The *Zulage* in flight on every policy in force: float64 [point]."""
    return model_point_table()["zulage_init_pp"].to_numpy(dtype="float64")


def income_init():
    """The earnings every point's first contribution to come is struck on: float64
    [point]."""
    return model_point_table()["income_init"].to_numpy(dtype="float64")


def zulage_cum_pp_init():
    """The *Zulagen* every policy in force has been credited: float64 [point]."""
    return model_point_table()["zulage_cum_pp_init"].to_numpy(dtype="float64")


def pool_gefoerdert_pp_init():
    """The subsidised contributions of every policy in force so far: float64 [point]."""
    return model_point_table()["pool_gefoerdert_pp_init"].to_numpy(dtype="float64")


def pool_ungefoerdert_pp_init():
    """The unsubsidised contributions of every policy in force so far: float64 [point]."""
    return model_point_table()["pool_ungefoerdert_pp_init"].to_numpy(dtype="float64")


def prem_freq_load_init():
    """The *Ratenzuschlag* multiplier every policy in force pays: float64 [point]."""
    return model_point_table()["prem_freq_load_init"].to_numpy(dtype="float64")


def annuity_month_pp_init():
    """The monthly annuity every policy past its *Rentenbeginn* is paid: float64 [point]."""
    return model_point_table()["annuity_month_pp_init"].to_numpy(dtype="float64")


def pols_conv_init():
    """The policies of every point that reached the *Rentenbeginn*: float64 [point]."""
    return model_point_table()["pols_conv_init"].to_numpy(dtype="float64")


# ==========================================================================
# The assumption tables as arrays

def income_no():
    """The number of every point's earnings path, its place in *income_schedule.csv*: int64
    [point].

    An ``income_id`` the file lacks is refused, naming every point with contributions still
    to come that carries it; on the others, whose cash flows read no earnings, it is -1.
    """
    name = income_file                                               # noqa: F821
    table = model_point_table()
    read = model_point_rows()["contribution_ahead"].to_numpy()
    ids = income_schedule().index.get_level_values("income_id").unique().tolist()
    bad = table.index[read & ~table["income_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{name} has no path for the income_id of point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["income_id"].map(numbers).fillna(-1).to_numpy(dtype="int64")


def income_array():
    """The earnings by path and year after the valuation date: float64 [path, year].

    The years past a path's :func:`income_last_year` hold NaN, which no formula reads.
    """
    path = income_schedule()["income"]
    ids = path.index.get_level_values("income_id").unique()
    return path.unstack("t").reindex(ids).to_numpy(dtype="float64")


def income_last_year():
    """The last year every path of *income_schedule.csv* holds: int64 [path]."""
    table = income_schedule().reset_index()
    return table.groupby("income_id", sort=False)["t"].max().to_numpy(dtype="int64")


def zulage_no():
    """The number of every point's *Zulage* path, its place in *zulage_schedule.csv*: int64
    [point].

    A ``zulage_id`` the file lacks is refused, naming every point with contributions still
    to come that carries it; on the others, whose cash flows read no entitlement, it is -1.
    """
    name = zulage_file                                               # noqa: F821
    table = model_point_table()
    read = model_point_rows()["contribution_ahead"].to_numpy()
    ids = zulage_schedule().index.get_level_values("zulage_id").unique().tolist()
    bad = table.index[read & ~table["zulage_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{name} has no path for the zulage_id of point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["zulage_id"].map(numbers).fillna(-1).to_numpy(dtype="int64")


def zulage_unmittelbar_array():
    """Whether the *Grundzulage* is drawn, by path and year after the valuation date:
    float64 [path, year].

    The years past a path's :func:`zulage_last_year` hold NaN, which no formula reads, here
    as in the next three arrays.
    """
    path = zulage_schedule()["unmittelbar"]
    ids = path.index.get_level_values("zulage_id").unique()
    return path.unstack("t").reindex(ids).to_numpy(dtype="float64")


def kinder_pre2008_array():
    """The children at the 185 € *Kinderzulage*, by path and year: float64 [path, year]."""
    path = zulage_schedule()["n_kinder_pre2008"]
    ids = path.index.get_level_values("zulage_id").unique()
    return path.unstack("t").reindex(ids).to_numpy(dtype="float64")


def kinder_post2008_array():
    """The children at the 300 € *Kinderzulage*, by path and year: float64 [path, year]."""
    path = zulage_schedule()["n_kinder_post2008"]
    ids = path.index.get_level_values("zulage_id").unique()
    return path.unstack("t").reindex(ids).to_numpy(dtype="float64")


def zulage_bonus_array():
    """Whether the *Berufseinsteiger-Bonus* is drawn, by path and year: float64 [path,
    year]."""
    path = zulage_schedule()["bonus"]
    ids = path.index.get_level_values("zulage_id").unique()
    return path.unstack("t").reindex(ids).to_numpy(dtype="float64")


def zulage_last_year():
    """The last year every path of *zulage_schedule.csv* holds: int64 [path]."""
    table = zulage_schedule().reset_index()
    return table.groupby("zulage_id", sort=False)["t"].max().to_numpy(dtype="int64")


def scenario_no():
    """The number of every point's declared-rate path, its place in
    *surplus_scenario.csv*: int64 [point].

    A ``scenario_id`` the file lacks is refused, naming every point with interest still to
    be credited that carries it; on the others, whose cash flows read no declared rate, it
    is -1.
    """
    name = surplus_file                                              # noqa: F821
    table, read = model_point_table(), model_point_rows()["interest_ahead"].to_numpy()
    ids = surplus_scenario().index.get_level_values("scenario_id").unique().tolist()
    bad = table.index[read & ~table["scenario_id"].isin(ids)].tolist()
    if bad:
        raise ValueError(f"{name} has no path for the scenario_id of point_id {bad}")
    numbers = {ids[i]: i for i in range(len(ids))}
    return table["scenario_id"].map(numbers).fillna(-1).to_numpy(dtype="int64")


def decl_rate_array():
    """The declared rate by path and year after the valuation date: float64 [path, year].

    The years past a path's :func:`decl_last_year` hold NaN, which no formula reads.
    """
    path = surplus_scenario()["decl_rate"]
    ids = path.index.get_level_values("scenario_id").unique()
    return path.unstack("t").reindex(ids).to_numpy(dtype="float64")


def decl_last_year():
    """The last year every path of *surplus_scenario.csv* holds: int64 [path]."""
    table = surplus_scenario().reset_index()
    return table.groupby("scenario_id", sort=False)["t"].max().to_numpy(dtype="int64")


def mort_accum_array():
    """The first-order death rates before the *Rentenbeginn* by attained age: float64 [age].

    Padded from age 0 with NaN below :func:`mort_accum_age_first`, which no formula reads.
    """
    table = mort_table_accum()
    out = np.full(int(table.index.max()) + 1, np.nan)                # noqa: F821
    out[table.index.to_numpy(dtype="int64")] = table["qx"].to_numpy(dtype="float64")
    return out


def mort_accum_age_first():
    """The youngest age *mort_table_accum.csv* holds, the first of :func:`mort_accum_array`
    a formula may read."""
    return int(mort_table_accum().index.min())


def mort_accum_age_last():
    """The oldest age *mort_table_accum.csv* holds."""
    return int(mort_table_accum().index.max())


def annuity_qx_array():
    """The annuitants' first-order death rates in the base year by attained age: float64
    [age].

    Padded from age 0 with NaN below :func:`annuity_age_first`, which no formula reads, as
    is :func:`annuity_improve_array`.
    """
    table = annuity_mort_table()
    out = np.full(int(table.index.max()) + 1, np.nan)                # noqa: F821
    out[table.index.to_numpy(dtype="int64")] = table["qx_base"].to_numpy(dtype="float64")
    return out


def annuity_improve_array():
    """The annual improvement of the annuitants' death rates by attained age: float64
    [age]."""
    table = annuity_mort_table()
    out = np.full(int(table.index.max()) + 1, np.nan)                # noqa: F821
    out[table.index.to_numpy(dtype="int64")] = table["improvement"].to_numpy(
        dtype="float64")
    return out


def annuity_age_first():
    """The youngest age *annuity_mort_table.csv* holds."""
    return int(annuity_mort_table().index.min())


def annuity_age_last():
    """The oldest age *annuity_mort_table.csv* holds."""
    return int(annuity_mort_table().index.max())


def lapse_rate_array():
    """The annual surrender rate by 1-based contract year: float64 [year].

    Element 0 is NaN, which no formula reads, here as in :func:`transfer_rate_array`.
    """
    rates = lapse_table()["lapse_rate"].sort_index()
    return np.append(np.nan, rates.to_numpy(dtype="float64"))        # noqa: F821


def transfer_rate_array():
    """The annual rate of transfers out by 1-based contract year: float64 [year]."""
    rates = lapse_table()["transfer_rate"].sort_index()
    return np.append(np.nan, rates.to_numpy(dtype="float64"))        # noqa: F821


def lapse_last_year():
    """The last 1-based contract year *lapse_table.csv* holds."""
    return int(lapse_table().index.max())


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

future_horizon_mth = 120

mort_accum_file = "mort_table_accum.csv"

annuity_mort_file = "annuity_mort_table.csv"

lapse_file = "lapse_table.csv"

zulage_file = "zulage_schedule.csv"

income_file = "income_schedule.csv"

surplus_file = "surplus_scenario.csv"

freq_loading_file = "freq_loading.csv"

pd = ("Module", "pandas")

np = ("Module", "numpy")
