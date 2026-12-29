# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The nine input CSVs are read here, **once per model**, and referenced from
:mod:`~.BU_DE_SEC.Projection` as ``data``. :mod:`~.BU_DE_SEC.Projection` is parameterized by
``idx``, the position of a model point in the table, so each ``Projection[i]`` is a separate
ItemSpace with its own cells cache; if the readers lived there, every model point would
re-read every file. Holding them in an unparameterized Space reads each file once no matter
how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/berufsunfaehigkeit/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's IOSpec
machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``BU_DE_SEC`` folder without its parent's CSVs produces a model that reads and then fails on
first evaluation.

**Six of the tables are BU_DE_S's.** The inception, claim duration, mortality, occupation
and lapse tables and the *Ratenzahlungszuschlag* are the files :mod:`~.BU_DE_S` reads, read
here in place: one copy of each serves both models, so an edit to one reaches both, and
:mod:`~.BU_DE_S`'s ``Data`` says what each holds, that none of them is a DAV table, and what
a replacement must preserve. The model point table is this model's own,
``model_point_table_sec.csv``, with two companions that hold the claims of the policies in
force; it sits beside ``BU_DE_S``'s ``model_point_table.csv``, which this model never opens.
Every other file carries a per-row ``provenance`` column.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

========================  ============================  ==========================
Reference                 Cells                         File
========================  ============================  ==========================
model_point_file          model_point_table()           model_point_table_sec.csv
inforce_claims_file       inforce_claims()              inforce_claims_sec.csv
inforce_runoff_file       inforce_runoff()              inforce_runoff_sec.csv
inception_file            inception_table()             inception_table.csv
claim_duration_file       claim_duration_table()        claim_duration_table.csv
mortality_file            mortality_table()             mortality_table.csv
occupation_file           occupation_table()            occupation_table.csv
lapse_file                lapse_table()                 lapse_table.csv
freq_loading_file         freq_loading_table()          freq_loading_table.csv
========================  ============================  ==========================

.. rubric:: The in-force interface

``policy_count`` and ``duration_mth`` are the two columns of ``basiclife.BasicTerm_SE``: the
policies the point stands for, on a point in force those still there at the valuation date
and not those once concluded, and the policy months **begun before the valuation date**.
A policy issued on that date is 0; one issued two weeks before it is 1, its first premium
behind it; one whose tenth anniversary it is, 120, and one whose tenth anniversary was two
weeks before it, 121. A policy issued ``k`` months after it is ``-k``, ``k`` at most
``future_horizon_mth``, 120 as shipped. Four more columns hold what a policy in force brings
with it:

========================  =========================================================
Column                    What a policy in force carries into the valuation date
========================  =========================================================
gross_prem_ann            The guaranteed annual *Bruttobeitrag*, struck at issue,
                          before the *Risikozuschlag*, the *Ratenzahlungszuschlag*
                          and the increases of the *Beitragsdynamik*.  On a policy
                          not in force the column is ``BU_DE_S``'s: 0, or a premium
                          that overrides the tariff's
freq_load_init            The *Ratenzahlungszuschlag* multiplier it was written
                          with, 1.05 for 5 per cent; 0 on any other
beitragsverrechnung_init  The *Zahlbeitrag* / *Bruttobeitrag* ratio the policy year
                          under way is billed at; 0 on any other.  The years from
                          the next anniversary on are billed at
                          ``beitragsverrechnung``, today's
pols_actv_init            The share of the point's policies in force that is
                          *aktiv*; 0 on any other
========================  =========================================================

The rest of its policies in force are in claim, or in the § 174 run-off of a claim that has
ended. They are the rows of the two companions, one for each month of either state in which
the point holds any:

==========================  ==============================  ======================
File                        Key, beside ``point_id``        Share
==========================  ==============================  ======================
*inforce_claims_sec.csv*    ``z``, policy months since the  ``pols_dis_init``
                            onset: 1 for a claim that
                            began in the last one before
                            month 0
*inforce_runoff_sec.csv*    ``k``, policy months since the  ``pols_runoff_init``
                            claim ended: 1 for one that
                            ended in that month
==========================  ==============================  ======================

Both carry ``rente_pay_pp_init``, the monthly *BU-Rente* each is on in month 0, paid already
or not. The shares of a point are of one count, its policies in force, so with
``pols_actv_init`` they sum to 1, and ``policy_count`` alone scales them.

The other columns are the contract's terms as they stand in month 0, which is the month of
the next anniversary where that is less than a month ahead. Two of the amounts are given
before the increases of the *Beitragsdynamik*, ``bu_rente_mth`` and ``gross_prem_ann``:
``Projection.dyn_factor`` raises both once for each policy anniversary since issue, month
0's among them. ``model-sec.md`` says how a contract is given whose increases did not all
come, or whose cover or premium was changed.

.. rubric:: What is checked

Each reader checks the file it reads, over the whole of it at once, and the first rule that
fails raises ``ValueError``, naming the file and every point, line or key at fault: a
missing column, a repeated key, a value that is not a number or lies outside its range, a
table whose ages or years leave a gap, an opening state that contradicts itself or its own
contract. A multiple is bounded, so that one given in per cent is refused. ``BU_DE_S`` met
most of these only when a projection reached them, and read some without a word.

Some columns are not asked of a point none of whose cash flows reads them, and may be blank
on it: the rate of a *Beitragsdynamik* on a ``level`` premium, the uplift of an *AU-Klausel*
not elected, the premium of a policy with no instalment left, the ratio of a policy year
with none left in it, a *BU-Rente* past the *Leistungsendalter*. Whether a point is still in
cover at the valuation date, and whether the contract issues it, are rules of the product
rather than of the table, and ``Projection.proj_len`` checks them.

.. rubric:: The vectors

The readers return what the files hold, and no :mod:`~.BU_DE_SEC.Projection` cell but
``model_point``, a reporting cell, reads them. The others read the arrays below instead, one
element at a time, a model point's attribute being the element at its position,
``data.entry_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or float64,
which compiles to a typed memoryview, never one of bools, objects or text.

Text the projection needs is decoded here, into the number it selects: the *Berufsgruppe*
into its loading, the payment frequency into its months and its surcharge, the premium form
into the rate of its *Beitragsdynamik*. A table keyed by an age or a year becomes an array
indexed by it, padded from 0:

============================  =======  ============  ================================
Cells                         dtype    Shape         From
============================  =======  ============  ================================
point_id()                    int64    [point]       the table's index
policy_count()                float64  [point]       ``policy_count``
duration_mth()                int64    [point]       ``duration_mth``
entry_age()                   int64    [point]       ``entry_age``
occ_factor()                  float64  [point]       ``berufsgruppe``, joined
bu_rente_mth()                float64  [point]       ``bu_rente_mth``
cover_end_age()               int64    [point]       ``cover_end_age``
benefit_end_age()             int64    [point]       ``benefit_end_age``
karenz_months()               int64    [point]       ``karenz_months``
leistungsdyn_rate()           float64  [point]       ``leistungsdyn_rate``
beitragsdyn_rate()            float64  [point]       ``beitragsdyn_rate``, 0 on a
                                                     ``level`` ``premium_form``
prem_mode_months()            int64    [point]       ``prem_mode``, joined
freq_load()                   float64  [point]       ``prem_mode``, joined
gross_prem_ann()              float64  [point]       ``gross_prem_ann``
beitragsverrechnung()         float64  [point]       ``beitragsverrechnung``
risk_factor()                 float64  [point]       ``risk_factor``
au_klausel()                  int64    [point]       ``au_klausel``, 1 or 0
au_uplift()                   float64  [point]       ``au_uplift``, 1 without the clause
wiedereingliederung_months()  int64    [point]       its column
freq_load_init()              float64  [point]       ``freq_load_init``
beitragsverrechnung_init()    float64  [point]       ``beitragsverrechnung_init``
pols_actv_init()              float64  [point]       ``pols_actv_init``
pols_dis_init()               float64  [point, z]    *inforce_claims_sec.csv*
dis_val_init()                float64  [point, z]    *inforce_claims_sec.csv*
pols_runoff_init()            float64  [point, k]    *inforce_runoff_sec.csv*
runoff_val_init()             float64  [point, k]    *inforce_runoff_sec.csv*
inc_rate_array()              float64  [age]         *inception_table.csv*
inc_age_first()               int      scalar        *inception_table.csv*
inc_age_last()                int      scalar        *inception_table.csv*
mort_rate_actv_array()        float64  [age]         *mortality_table.csv*
mort_rate_dis_array()         float64  [age]         *mortality_table.csv*
mort_age_first()              int      scalar        *mortality_table.csv*
mort_age_last()               int      scalar        *mortality_table.csv*
recov_rate_array()            float64  [claim year]  *claim_duration_table.csv*
mort_dis_sel_array()          float64  [claim year]  *claim_duration_table.csv*
lapse_rate_array()            float64  [year]        *lapse_table.csv*
lapse_last_year()             int      scalar        *lapse_table.csv*
============================  =======  ============  ================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.BU_DE_SEC.Projection`: the compiler types an array cell as a memoryview only once
it has seen that every use of it is an element read, so an array derived here from another
reads the table instead. The padding holds NaN, which no formula reads.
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

    Indexed by ``point_id``.  Six columns are the in-force interface (the Space docstring);
    the rest are ``BU_DE_S``'s, but ``status``, ``duration_init_months`` and
    ``claim_duration_init``, which ``duration_mth``, ``pols_actv_init`` and the companions
    replace, and ``row_kind``, ``source_policy_id`` and ``source_mth``, which record where
    the generator took each shipped row from and which no formula reads.

    Seven columns are read on some points alone, and on any other may hold anything, a blank
    included.  The ``beitragsdyn_rate`` of a premium that is not ``dynamik`` is returned as
    0 and the ``au_uplift`` of a point without the *AU-Klausel* as 1, the numbers that
    change nothing.  The five of the premium are returned as they are given where a policy
    in force has no instalment left that reads them, and as 0 where they are blank or no
    finite number: ``gross_prem_ann``, ``freq_load_init`` and ``risk_factor`` once its last
    is behind it, ``beitragsverrechnung_init`` where none falls due before the next
    anniversary, and ``beitragsverrechnung`` where none does from that anniversary on.

    The checks run over the whole table at once, in this order, and the first that fails
    raises ``ValueError``, naming the column or every point it fails on:

    1. ``future_horizon_mth`` is a whole number of months, 0 or more;
    2. every column a formula reads is present;
    3. every number that is read is one its column can hold, whole where it is a count of
       months, years or lives, below ``2**53`` in size, and finite; the two multiples,
       ``risk_factor`` and ``au_uplift``, are from 1 to 10, 1.25 for 25 per cent more, and
       ``beitragsverrechnung`` is above 0 and up to 1, for no *Zahlbeitrag* is nothing and
       none is more than the *Bruttobeitrag*;
    4. no ``point_id`` appears twice;
    5. ``benefit_end_age`` lies above ``entry_age`` and no higher than ``cover_end_age``:
       the projection ends with the cover, and would cut a longer benefit without a word;
    6. a policy in force, ``duration_mth`` above 0, with an instalment still to come brings
       a guaranteed *Bruttobeitrag* above 0 and its surcharge, a multiplier of 1 or more,
       and with one to come before its next anniversary a ``beitragsverrechnung_init`` above
       0;
    7. a policy not in force brings no surcharge, no ratio of a policy year under way and no
       share of an opening state.
    """
    name = model_point_file                                          # noqa: F821
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < float("inf") and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or "
                         f"more, not {float(horizon)}")
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    above_0, big, inf = 5e-324, 2.0 ** 53 - 1, float("inf")
    below_1 = 1.0 - 2.0 ** -53
    numbers = (
        ("point_id", -big, big, True, "a whole number"),
        ("policy_count", 0.0, inf, False, "a number, 0 or more"),
        ("duration_mth", -float(horizon), big, True,
         f"a whole number of months, {-int(horizon)} or more"),
        ("entry_age", 0.0, big, True, "a whole number of years, 0 or more"),
        ("bu_rente_mth", above_0, inf, False, "a number above 0"),
        ("cover_end_age", 1.0, big, True, "a whole number of years, 1 or more"),
        ("benefit_end_age", 1.0, big, True, "a whole number of years, 1 or more"),
        ("karenz_months", 0.0, 120.0, True, "a whole number of months from 0 to 120"),
        ("leistungsdyn_rate", 0.0, below_1, False, "a number from 0 to below 1"),
        ("beitragsdyn_rate", 0.0, below_1, False, "a number from 0 to below 1"),
        ("gross_prem_ann", 0.0, inf, False, "a number, 0 or more"),
        ("beitragsverrechnung", above_0, 1.0, False, "a number above 0 and up to 1"),
        ("risk_factor", 1.0, 10.0, False, "a number from 1 to 10"),
        ("au_uplift", 1.0, 10.0, False, "a number from 1 to 10"),
        ("wiedereingliederung_months", 0.0, 120.0, True,
         "a whole number of months from 0 to 120"),
        ("freq_load_init", 0.0, 2.0 - 2.0 ** -52, False, "a number from 0 to below 2"),
        ("beitragsverrechnung_init", 0.0, 1.0, False, "a number from 0 to 1"),
        ("pols_actv_init", 0.0, 1.0, False, "a number from 0 to 1"),
    )
    labels = ("policy_id", "sex", "berufsgruppe", "premium_form", "prem_mode", "au_klausel")
    for column in [rule[0] for rule in numbers] + list(labels):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    values = {rule[0]: pd.to_numeric(table[rule[0]], errors="coerce")  # noqa: F821
              for rule in numbers}
    mth, end = values["duration_mth"], 12 * (values["cover_end_age"] - values["entry_age"])
    months = table["prem_mode"].map(freq_loading_table()["prem_mode_months"])
    next_due, next_year = months * -(-mth // months), 12 * -(-mth // 12)
    held = mth > 0
    billed = held & ~(next_due < end)
    year_billed = billed | (held & ~(next_due < next_year))
    premium = {"gross_prem_ann": billed, "freq_load_init": billed, "risk_factor": billed,
               "beitragsverrechnung_init": year_billed,
               "beitragsverrechnung": held & ~(next_year < end)}
    for column, unread, neutral in (
            ("beitragsdyn_rate", table["premium_form"] != "dynamik", 0.0),
            ("au_uplift", ~table["au_klausel"].isin((True, "True")), 1.0)):
        values[column] = values[column].mask(unread, neutral)
    table = table.assign(
        beitragsdyn_rate=values["beitragsdyn_rate"], au_uplift=values["au_uplift"],
        **{column: values[column].where(values[column].abs() < inf, 0.0)
           for column in premium})
    for column, least, most, whole, rule in numbers:
        v = values[column]
        ok = (v >= least) & (v <= most) & (v < inf)
        if whole:
            ok = ok & (v % 1 == 0)
        if column in premium:
            ok = ok | premium[column]
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}; it is not at point_id "
                             f"{bad}")
    repeated = table.loc[values["point_id"].duplicated(), "point_id"].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    to_come = "on a policy in force with an instalment still to come"
    rules = [
        (values["benefit_end_age"] > values["entry_age"],
         "benefit_end_age must be above entry_age"),
        (values["benefit_end_age"] <= values["cover_end_age"],
         "benefit_end_age must be cover_end_age or less"),
        (~held | billed | (values["gross_prem_ann"] > 0),
         f"gross_prem_ann must be above 0 {to_come}"),
        (~held | billed | (values["freq_load_init"] >= 1),
         f"freq_load_init must be 1 or more {to_come}"),
        (~held | year_billed | (values["beitragsverrechnung_init"] > 0),
         f"beitragsverrechnung_init must be above 0 {to_come} in the policy year under "
         f"way")]
    for column in ("freq_load_init", "beitragsverrechnung_init", "pols_actv_init"):
        rules.append((held | (values[column] == 0),
                      f"{column} must be 0 on a policy not in force, duration_mth 0 or "
                      f"less"))
    for ok, rule in rules:
        bad = table.loc[~ok, "point_id"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not at point_id {bad}")
    return table.set_index("point_id")


def inforce_claims():
    """The claims of the policies in force, read from *inforce_claims_sec.csv* and checked.

    One row for each claim duration at which a point in force holds claims at the valuation
    date.  ``z`` counts the policy months since the onset, 1 for a claim that began in the
    last one before month 0; ``pols_dis_init`` is the share of the point's policies in force
    that is in claim there; and ``rente_pay_pp_init`` is the monthly *BU-Rente* each is on
    in month 0, paid already or still inside its *Karenzzeit*.  An anniversary of the onset
    that falls on month 0 has raised it; a later one will, inside the *Karenzzeit* too.  A
    claim duration without a row holds no claim, and the file may hold none at all.

    The checks run over the whole file at once, in this order, and the first that fails
    raises ``ValueError``, naming the column or the lines, the header line 1:

    1. every column is present;
    2. ``point_id`` and ``z`` are whole numbers, below ``2**53`` in size;
    3. each ``point_id`` is a model point, and one in force, ``duration_mth`` above 0;
    4. no point has two rows for one ``z``;
    5. ``z`` is from 1 to the point's ``duration_mth``, no claim being older than its
       policy;
    6. ``pols_dis_init`` is a number from 0 to 1;
    7. where the row holds claims, ``rente_pay_pp_init`` is from a sixth of to six times
       what the point's own terms give a claim of that ``z``: the *BU-Rente* insured when it
       began, raised by ``leistungsdyn_rate`` at each anniversary of the onset.  A true
       amount may differ from that, where a row stands for contracts of several sizes or
       surplus has raised the claim; one given per year is twelve times too large.

    Past the *Leistungsendalter*, on a point without a *Wiedereingliederungshilfe*, no
    payment reads ``rente_pay_pp_init`` any more: it may hold anything there, and is
    returned as it is given, or as 0 where it is blank or no finite number.
    """
    name, points = inforce_claims_file, model_point_table()          # noqa: F821
    known = model_point_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    columns = ("point_id", "z", "pols_dis_init", "rente_pay_pp_init")
    for column in columns:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    point, z, share, rente = (
        pd.to_numeric(table[column], errors="coerce")                # noqa: F821
        for column in columns)
    for column, v in (("point_id", point), ("z", z)):
        bad = (table.index[~((v % 1 == 0) & (v.abs() < 2.0 ** 53))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not on line "
                             f"{bad}")
    at = points.reindex(point.to_numpy(dtype="int64")).set_index(table.index)
    mth = at["duration_mth"]
    own = (at["bu_rente_mth"] * (1.0 + at["beitragsdyn_rate"]) ** ((mth - z) // 12)
           * (1.0 + at["leistungsdyn_rate"]) ** ((z - 1) // 12))
    read = (share > 0) & ((at["entry_age"] + mth // 12 < at["benefit_end_age"])
                          | (at["wiedereingliederung_months"] > 0))
    for ok, rule in (
            (mth.notna(), f"point_id must be one of {known}; it is not"),
            (mth > 0, "point_id must be of a policy in force, duration_mth above 0; it is "
                      "not"),
            (~table[["point_id", "z"]].duplicated(),
             "a point must have one row for a z; it has more"),
            ((z >= 1) & (z <= mth), "z must be from 1 to the point's duration_mth; it is "
                                    "not"),
            ((share >= 0) & (share <= 1), "pols_dis_init must be a number from 0 to 1; it "
                                          "is not"),
            (~read | ((rente >= own / 6.0) & (rente <= 6.0 * own)),
             "rente_pay_pp_init must be from a sixth of to six times the monthly BU-Rente "
             "the point's terms give a claim of that z; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    return table.assign(point_id=point.astype("int64"), z=z.astype("int64"),
                        pols_dis_init=share.astype("float64"),
                        rente_pay_pp_init=rente.where(
                            rente.abs() < float("inf"), 0.0).astype("float64"))


def inforce_runoff():
    """The § 174 run-off of the policies in force, from *inforce_runoff_sec.csv*, checked.

    One row for each month of the run-off in which a point in force holds policies at the
    valuation date.  ``k`` counts the policy months since the claim ended, 1 for one that
    ended in the last one before month 0; ``pols_runoff_init`` is the share of the point's
    policies in force that is there; and ``rente_pay_pp_init`` is the monthly *BU-Rente*
    each is still paid, the one it was on when its claim ended.  The file may hold no row at
    all.

    Checked as :func:`inforce_claims` is, with two rules of its own.  ``k`` is from 1 to 11
    and below the point's ``duration_mth``, no run-off being older than the shortest claim;
    ``Projection.proj_len`` refuses one past ``runoff_months``.  And as the file does not
    say when the claim began, ``rente_pay_pp_init`` is held to both ends of what it can have
    been on by the point's own terms: from a sixth of to six times what they give a claim
    that began at issue, or one that began just before it ended.
    """
    name, points = inforce_runoff_file, model_point_table()          # noqa: F821
    known = model_point_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    columns = ("point_id", "k", "pols_runoff_init", "rente_pay_pp_init")
    for column in columns:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    point, k, share, rente = (
        pd.to_numeric(table[column], errors="coerce")                # noqa: F821
        for column in columns)
    for column, v in (("point_id", point), ("k", k)):
        bad = (table.index[~((v % 1 == 0) & (v.abs() < 2.0 ** 53))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not on line "
                             f"{bad}")
    at = points.reindex(point.to_numpy(dtype="int64")).set_index(table.index)
    mth, years = at["duration_mth"], (at["duration_mth"] - k - 1) // 12
    first = at["bu_rente_mth"] * (1.0 + at["leistungsdyn_rate"]) ** years
    last = at["bu_rente_mth"] * (1.0 + at["beitragsdyn_rate"]) ** years
    read = (share > 0) & ((at["entry_age"] + mth // 12 < at["benefit_end_age"])
                          | (at["wiedereingliederung_months"] > 0))
    for ok, rule in (
            (mth.notna(), f"point_id must be one of {known}; it is not"),
            (mth > 0, "point_id must be of a policy in force, duration_mth above 0; it is "
                      "not"),
            (~table[["point_id", "k"]].duplicated(),
             "a point must have one row for a k; it has more"),
            ((k >= 1) & (k <= 11) & (k < mth),
             "k must be from 1 to 11 and below the point's duration_mth; it is not"),
            ((share >= 0) & (share <= 1), "pols_runoff_init must be a number from 0 to 1; "
                                          "it is not"),
            (~read | (((rente >= first / 6.0) | (rente >= last / 6.0))
                      & ((rente <= 6.0 * first) | (rente <= 6.0 * last))),
             "rente_pay_pp_init must be from a sixth of to six times the monthly BU-Rente "
             "the point's terms can give a claim that ended at that k; it is not")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule} on line {bad}")
    return table.assign(point_id=point.astype("int64"), k=k.astype("int64"),
                        pols_runoff_init=share.astype("float64"),
                        rente_pay_pp_init=rente.where(
                            rente.abs() < float("inf"), 0.0).astype("float64"))


def inception_table():
    """The annual *Invalidisierungswahrscheinlichkeit* by attained age, checked.

    ``BU_DE_S``'s *inception_table.csv*, a **[std]** two-slope Gompertz proxy for the
    reference occupational class BG1, unisex and **gross of declinature**; DAV 1997 I is DAV
    property and is not shipped.  Refused: a missing column, an empty table, a rate that is
    not a number from 0 to 1, naming the lines, the header line 1, and ages that are not
    whole numbers from 0 to 150 or do not run without a gap or a repeat.
    """
    name = inception_file                                            # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("age", "inc_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    rate = pd.to_numeric(table["inc_rate"], errors="coerce")         # noqa: F821
    for ok, rule in (
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150"),
            ((rate >= 0) & (rate <= 1), "inc_rate must be a number from 0 to 1")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    if sorted(age.tolist()) != list(range(int(age.min()), int(age.max()) + 1)):
        raise ValueError(f"{name}: the ages must run without a gap or a repeat")
    return table.assign(age=age.astype("int64"), inc_rate=rate.astype("float64"))


def claim_duration_table():
    """The two claim-duration columns by claim year, from *claim_duration_table.csv*,
    checked.

    ``BU_DE_S``'s file: ``recov_rate``, the annual *Reaktivierungswahrscheinlichkeit*, and
    ``mort_dis_sel_factor``, the multiplier on disabled-lives mortality, both select on the
    duration of the claim.  Rows 1 to 10 are claim years 1 to 10 and **row 11 is the
    ultimate**, applied to claim year 11 and beyond.  Both columns are **[std]**; DAV 1997
    RI and DAV 1997 TI are not shipped.  Refused: a missing column, a reactivation rate that
    is not a number from 0 to 1 and a factor that is not one from 0 to 50, as one given in
    per cent is not, naming the lines, and claim years other than 1 to 11, each once: the
    projection holds the claims by these eleven.
    """
    name = claim_duration_file                                       # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("dur_year", "recov_rate", "mort_dis_sel_factor"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    year = pd.to_numeric(table["dur_year"], errors="coerce")         # noqa: F821
    rate = pd.to_numeric(table["recov_rate"], errors="coerce")       # noqa: F821
    factor = pd.to_numeric(table["mort_dis_sel_factor"], errors="coerce")  # noqa: F821
    for ok, rule in (
            ((rate >= 0) & (rate <= 1), "recov_rate must be a number from 0 to 1"),
            ((factor >= 0) & (factor <= 50),
             "mort_dis_sel_factor must be a number from 0 to 50")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    if sorted(year.tolist()) != list(range(1, 12)):
        raise ValueError(f"{name}: the claim years must run from 1 to 11, each once, the "
                         f"last the ultimate")
    return table.assign(dur_year=year.astype("int64"), recov_rate=rate.astype("float64"),
                        mort_dis_sel_factor=factor.astype("float64"))


def mortality_table():
    """The two annual mortality rates by attained age, from *mortality_table.csv*, checked.

    ``BU_DE_S``'s file: ``mort_rate_actv`` for lives in the *aktiv* and run-off ledgers and
    ``mort_rate_dis`` for lives in claim, before the claim-duration select factor.  Both are
    **[std]** Gompertz proxies; DAV 2008 T and DAV 1997 TI are not shipped.  **Using one
    rate for both states is a numbered pitfall**, which is why the file carries two columns
    rather than one.  Checked as :func:`inception_table` is.
    """
    name = mortality_file                                            # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("age", "mort_rate_actv", "mort_rate_dis"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    age = pd.to_numeric(table["age"], errors="coerce")               # noqa: F821
    actv = pd.to_numeric(table["mort_rate_actv"], errors="coerce")   # noqa: F821
    dis = pd.to_numeric(table["mort_rate_dis"], errors="coerce")     # noqa: F821
    for ok, rule in (
            ((age >= 0) & (age <= 150) & (age % 1 == 0),
             "age must be a whole number from 0 to 150"),
            ((actv >= 0) & (actv <= 1), "mort_rate_actv must be a number from 0 to 1"),
            ((dis >= 0) & (dis <= 1), "mort_rate_dis must be a number from 0 to 1")):
        bad = (table.index[~ok] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {rule}; it is not on line {bad}")
    if sorted(age.tolist()) != list(range(int(age.min()), int(age.max()) + 1)):
        raise ValueError(f"{name}: the ages must run without a gap or a repeat")
    return table.assign(age=age.astype("int64"), mort_rate_actv=actv.astype("float64"),
                        mort_rate_dis=dis.astype("float64"))


def occupation_table():
    """The occupational loading by *Berufsgruppe*, from *occupation_table.csv*, checked.

    ``BU_DE_S``'s file, indexed by ``berufsgruppe``.  ``occ_factor`` multiplies the
    **inception rate** and reaches the premium only through the equivalence — it is not the
    *Risikozuschlag*, which loads the premium alone.  Entirely **[std]**.  Refused, naming
    the *Berufsgruppe*: a missing column, a repeated class, and a loading that is not a
    number above 0 and up to 50, as one given in per cent is not.
    """
    name = occupation_file                                           # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("berufsgruppe", "occ_factor"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    factor = pd.to_numeric(table["occ_factor"], errors="coerce")     # noqa: F821
    for ok, rule in (
            (~table["berufsgruppe"].duplicated(),
             "berufsgruppe must appear once; it does not"),
            ((factor > 0) & (factor <= 50),
             "occ_factor must be a number above 0 and up to 50; it is not")):
        bad = table.loc[~ok, "berufsgruppe"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule} at berufsgruppe {bad}")
    return table.assign(occ_factor=factor.astype("float64")).set_index("berufsgruppe")


def lapse_table():
    """The annual *Stornoquote* by **1-based** policy year, from *lapse_table.csv*, checked.

    ``BU_DE_S``'s file, whose last row is the ultimate, applied to every later policy year.
    **[std]** and low by the standards of every other delib product, which is a real product
    fact: once health has changed the cover cannot be replaced.  Refused: a missing column,
    an empty table, a rate that is not a number from 0 to 1, naming the lines, and policy
    years that do not run from 1 without a gap or a repeat.
    """
    name = lapse_file                                                # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("policy_year", "lapse_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if not len(table):
        raise ValueError(f"{name} has no rows")
    year = pd.to_numeric(table["policy_year"], errors="coerce")      # noqa: F821
    rate = pd.to_numeric(table["lapse_rate"], errors="coerce")       # noqa: F821
    bad = (table.index[~((rate >= 0) & (rate <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    if sorted(year.tolist()) != list(range(1, len(table) + 1)):
        raise ValueError(f"{name}: the policy years must run from 1 without a gap or a "
                         f"repeat")
    return table.assign(policy_year=year.astype("int64"), lapse_rate=rate.astype("float64"))


def freq_loading_table():
    """The months between instalments and the *Ratenzahlungszuschlag* by payment frequency,
    from *freq_loading_table.csv*, checked.

    ``BU_DE_S``'s file, indexed by ``prem_mode``, a **[std]** ladder.  Refused, naming the
    ``prem_mode``: a missing column, a repeated one, months that do not divide the 12 of a
    year, and a surcharge that is not a multiplier, a number from 1 to below 2.
    """
    name = freq_loading_file                                         # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("prem_mode", "prem_mode_months", "freq_load"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    months = pd.to_numeric(table["prem_mode_months"], errors="coerce")  # noqa: F821
    load = pd.to_numeric(table["freq_load"], errors="coerce")        # noqa: F821
    for ok, rule in (
            (~table["prem_mode"].duplicated(), "prem_mode must appear once; it does not"),
            (months.isin((1, 2, 3, 4, 6, 12)),
             "prem_mode_months must divide the 12 months of a year; it does not"),
            ((load >= 1) & (load < 2),
             "freq_load must be a number from 1 to below 2; it is not")):
        bad = table.loc[~ok, "prem_mode"].tolist()
        if bad:
            raise ValueError(f"{name}: {rule} at prem_mode {bad}")
    return table.assign(prem_mode_months=months, freq_load=load).set_index("prem_mode")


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


def occ_factor():
    """The occupational loading of every model point's *Berufsgruppe*: float64 [point].

    ``berufsgruppe`` joined to *occupation_table.csv*; one the table lacks is refused,
    naming every point that carries it.
    """
    table, occupation = model_point_table(), occupation_table()
    bad = table.index[~table["berufsgruppe"].isin(occupation.index)].tolist()
    if bad:
        raise ValueError(f"{occupation_file} has no row for the berufsgruppe of point_id "
                         f"{bad}")
    return table["berufsgruppe"].map(occupation["occ_factor"]).to_numpy(dtype="float64")


def bu_rente_mth():
    """The agreed monthly *BU-Rente* of every model point at issue: float64 [point]."""
    return model_point_table()["bu_rente_mth"].to_numpy(dtype="float64")


def cover_end_age():
    """The attained age every point's *Versicherungsdauer* ends at: int64 [point]."""
    return model_point_table()["cover_end_age"].to_numpy(dtype="int64")


def benefit_end_age():
    """The attained age every point's *Leistungsdauer* ends at: int64 [point]."""
    return model_point_table()["benefit_end_age"].to_numpy(dtype="int64")


def karenz_months():
    """The *Karenzzeit* of every model point in months: int64 [point]."""
    return model_point_table()["karenz_months"].to_numpy(dtype="int64")


def leistungsdyn_rate():
    """The *Leistungsdynamik* of every model point, a rate a year: float64 [point]."""
    return model_point_table()["leistungsdyn_rate"].to_numpy(dtype="float64")


def beitragsdyn_rate():
    """The effective *Beitragsdynamik* of every model point: float64 [point].

    0 on a ``level`` premium, whatever its column holds.  A ``premium_form`` that is neither
    ``level`` nor ``dynamik`` is refused, naming every point that carries it.
    """
    table = model_point_table()
    bad = table.index[~table["premium_form"].isin(("level", "dynamik"))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: premium_form must be level or dynamik; it "
                         f"is not at point_id {bad}")
    return table["beitragsdyn_rate"].to_numpy(dtype="float64")


def prem_mode_months():
    """The months between the instalments of every model point: int64 [point].

    ``prem_mode`` joined to *freq_loading_table.csv*; one the table lacks is refused, naming
    every point that carries it.
    """
    table, freq = model_point_table(), freq_loading_table()
    bad = table.index[~table["prem_mode"].isin(freq.index)].tolist()
    if bad:
        raise ValueError(f"{freq_loading_file} has no row for the prem_mode of point_id "
                         f"{bad}")
    return table["prem_mode"].map(freq["prem_mode_months"]).to_numpy(dtype="int64")


def freq_load():
    """The *Ratenzahlungszuschlag* multiplier today's table gives every point's payment
    frequency: float64 [point].

    Joined and refused as :func:`prem_mode_months` is.
    """
    table, freq = model_point_table(), freq_loading_table()
    bad = table.index[~table["prem_mode"].isin(freq.index)].tolist()
    if bad:
        raise ValueError(f"{freq_loading_file} has no row for the prem_mode of point_id "
                         f"{bad}")
    return table["prem_mode"].map(freq["freq_load"]).to_numpy(dtype="float64")


def gross_prem_ann():
    """The annual *Bruttobeitrag* given for every model point: float64 [point].

    The one it is guaranteed on a policy in force; on any other an override of the tariff's,
    or 0 to derive it.
    """
    return model_point_table()["gross_prem_ann"].to_numpy(dtype="float64")


def beitragsverrechnung():
    """The *Zahlbeitrag* / *Bruttobeitrag* ratio declared today, of every model point:
    float64 [point].

    On a policy in force the ratio of the policy years from its next anniversary on.
    """
    return model_point_table()["beitragsverrechnung"].to_numpy(dtype="float64")


def risk_factor():
    """The *Risikozuschlag* multiplier of every model point: float64 [point]."""
    return model_point_table()["risk_factor"].to_numpy(dtype="float64")


def au_klausel():
    """Whether each model point elects the *AU-Klausel*: int64 [point], 1 for ``True`` and 0
    for ``False``.

    Anything else is refused, naming every point that carries it.  An int, not a bool: a
    numpy bool array compiles as a Python object, not a memoryview.
    """
    table = model_point_table()
    codes = {True: 1, False: 0, "True": 1, "False": 0}
    code = table["au_klausel"].map(codes)
    bad = table.index[code.isna()].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: au_klausel must be True or False; it is not "
                         f"at point_id {bad}")
    return code.to_numpy(dtype="int64")


def au_uplift():
    """The inception uplift of every point's *AU-Klausel*, 1 without one: float64 [point].
    """
    return model_point_table()["au_uplift"].to_numpy(dtype="float64")


def wiedereingliederung_months():
    """The *Wiedereingliederungshilfe* of every model point in monthly *Renten*, 0 for none:
    int64 [point]."""
    return model_point_table()["wiedereingliederung_months"].to_numpy(dtype="int64")


def freq_load_init():
    """The *Ratenzahlungszuschlag* multiplier of a policy in force: float64 [point].

    The one its premium was guaranteed with, whatever today's table charges; 0 on any other.
    """
    return model_point_table()["freq_load_init"].to_numpy(dtype="float64")


def beitragsverrechnung_init():
    """The *Zahlbeitrag* / *Bruttobeitrag* ratio the policy year under way is billed at:
    float64 [point]; 0 on a policy not in force."""
    return model_point_table()["beitragsverrechnung_init"].to_numpy(dtype="float64")


def pols_actv_init():
    """The share of every point's policies in force that is *aktiv*: float64 [point]; 0 on
    a policy not in force.

    With the shares in claim and in the run-off it makes up the whole count.  A policy in
    force whose three do not sum to 1, within 1e-10, is refused, naming every such point.
    """
    table, claims, runoff = model_point_table(), inforce_claims(), inforce_runoff()
    total = table["pols_actv_init"].to_numpy(dtype="float64", copy=True)
    np.add.at(total, table.index.get_indexer(claims["point_id"]),    # noqa: F821
              claims["pols_dis_init"].to_numpy(dtype="float64"))
    np.add.at(total, table.index.get_indexer(runoff["point_id"]),    # noqa: F821
              runoff["pols_runoff_init"].to_numpy(dtype="float64"))
    bad = table.index[(table["duration_mth"] > 0) & ~(abs(total - 1.0) <= 1e-10)].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: pols_actv_init and the shares of "
                         f"{inforce_claims_file} and {inforce_runoff_file} must sum to 1 "
                         f"on a policy in force; they do not at point_id {bad}")
    return table["pols_actv_init"].to_numpy(dtype="float64")


def pols_dis_init():
    """The share of every point's policies in force that is in claim, by claim duration:
    float64 [point, z].

    ``z`` runs from 1 to 132, the end of the eleventh claim year.  A claim past it is added
    to those of the ultimate year that are as many months from their next anniversary, ``z``
    from 121 to 132: from there on both meet the same rates and the same increases.
    """
    table, claims = model_point_table(), inforce_claims()
    z = claims["z"].to_numpy(dtype="int64")
    out = np.zeros((len(table), 133))                                # noqa: F821
    np.add.at(out, (table.index.get_indexer(claims["point_id"]),     # noqa: F821
                    np.where(z > 132, 121 + (z - 121) % 12, z)),     # noqa: F821
              claims["pols_dis_init"].to_numpy(dtype="float64"))
    return out


def dis_val_init():
    """Those shares times the monthly *BU-Rente* each is paid: float64 [point, z], held as
    :func:`pols_dis_init` holds them."""
    table, claims = model_point_table(), inforce_claims()
    z = claims["z"].to_numpy(dtype="int64")
    out = np.zeros((len(table), 133))                                # noqa: F821
    np.add.at(out, (table.index.get_indexer(claims["point_id"]),     # noqa: F821
                    np.where(z > 132, 121 + (z - 121) % 12, z)),     # noqa: F821
              (claims["pols_dis_init"] * claims["rente_pay_pp_init"]).to_numpy(
                  dtype="float64"))
    return out


def pols_runoff_init():
    """The share of every point's policies in force that is in the § 174 run-off, by its
    month: float64 [point, k], ``k`` from 1 to 11."""
    table, runoff = model_point_table(), inforce_runoff()
    out = np.zeros((len(table), 12))                                 # noqa: F821
    out[table.index.get_indexer(runoff["point_id"]), runoff["k"].to_numpy(
        dtype="int64")] = runoff["pols_runoff_init"].to_numpy(dtype="float64")
    return out


def runoff_val_init():
    """Those shares times the monthly *BU-Rente* each is still paid: float64 [point, k]."""
    table, runoff = model_point_table(), inforce_runoff()
    out = np.zeros((len(table), 12))                                 # noqa: F821
    out[table.index.get_indexer(runoff["point_id"]), runoff["k"].to_numpy(
        dtype="int64")] = (runoff["pols_runoff_init"]
                           * runoff["rente_pay_pp_init"]).to_numpy(dtype="float64")
    return out


def inc_rate_array():
    """The annual inception rates by attained age: float64 [age], NaN below
    :func:`inc_age_first`."""
    table = inception_table()
    out = np.full(int(table["age"].max()) + 1, np.nan)               # noqa: F821
    out[table["age"].to_numpy(dtype="int64")] = table["inc_rate"].to_numpy(dtype="float64")
    return out


def inc_age_first():
    """The first attained age *inception_table.csv* gives a rate for: an int."""
    return int(inception_table()["age"].min())


def inc_age_last():
    """The last attained age *inception_table.csv* gives a rate for: an int."""
    return int(inception_table()["age"].max())


def mort_rate_actv_array():
    """The annual active-lives death rates by attained age: float64 [age], NaN below
    :func:`mort_age_first`."""
    table = mortality_table()
    out = np.full(int(table["age"].max()) + 1, np.nan)               # noqa: F821
    out[table["age"].to_numpy(dtype="int64")] = table["mort_rate_actv"].to_numpy(
        dtype="float64")
    return out


def mort_rate_dis_array():
    """The annual disabled-lives death rates by attained age, before the select factor:
    float64 [age], NaN below :func:`mort_age_first`."""
    table = mortality_table()
    out = np.full(int(table["age"].max()) + 1, np.nan)               # noqa: F821
    out[table["age"].to_numpy(dtype="int64")] = table["mort_rate_dis"].to_numpy(
        dtype="float64")
    return out


def mort_age_first():
    """The first attained age *mortality_table.csv* gives rates for: an int."""
    return int(mortality_table()["age"].min())


def mort_age_last():
    """The last attained age *mortality_table.csv* gives rates for: an int."""
    return int(mortality_table()["age"].max())


def recov_rate_array():
    """The annual reactivation rates by claim year: float64 [claim year], 0 NaN and 11 the
    ultimate."""
    table = claim_duration_table()
    out = np.full(12, np.nan)                                        # noqa: F821
    out[table["dur_year"].to_numpy(dtype="int64")] = table["recov_rate"].to_numpy(
        dtype="float64")
    return out


def mort_dis_sel_array():
    """The disabled-mortality select factors by claim year: float64 [claim year], 0 NaN and
    11 the ultimate."""
    table = claim_duration_table()
    out = np.full(12, np.nan)                                        # noqa: F821
    out[table["dur_year"].to_numpy(dtype="int64")] = table["mort_dis_sel_factor"].to_numpy(
        dtype="float64")
    return out


def lapse_rate_array():
    """The annual lapse rates by policy year: float64 [year], column 0 NaN."""
    table = lapse_table()
    out = np.full(len(table) + 1, np.nan)                            # noqa: F821
    out[table["policy_year"].to_numpy(dtype="int64")] = table["lapse_rate"].to_numpy(
        dtype="float64")
    return out


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the ultimate: an int."""
    return int(lapse_table()["policy_year"].max())


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

inforce_claims_file = "inforce_claims_sec.csv"

inforce_runoff_file = "inforce_runoff_sec.csv"

inception_file = "inception_table.csv"

claim_duration_file = "claim_duration_table.csv"

mortality_file = "mortality_table.csv"

occupation_file = "occupation_table.csv"

lapse_file = "lapse_table.csv"

freq_loading_file = "freq_loading_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
