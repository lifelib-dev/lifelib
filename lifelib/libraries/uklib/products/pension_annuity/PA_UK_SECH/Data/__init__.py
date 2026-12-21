# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-contract projection.

The two input CSVs are read here, **once per model**, and referenced from
:mod:`~.PA_UK_SEC.Projection` as ``data``. :mod:`~.PA_UK_SEC.Projection` is parameterized
by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its own cells
cache; if the readers lived there, every model point would re-read every file. Holding
them in an unparameterized Space reads each file once no matter how many contracts are
projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/pension_annuity/``, rather than data stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only. This follows
``annuallife.TradLife_A``; contrast ``basiclife.BasicTerm_S``, which keeps its inputs
*inside* the model through modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``PA_UK_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

**The mortality table is PA_UK_S's.** It is the file :mod:`~.PA_UK_S` reads, read here in
place: one copy serves both models, so an edit to it reaches both. The model point table,
``model_point_table_sec.csv``, is this model's own, and sits beside :mod:`~.PA_UK_S`'s
``model_point_table.csv``, which this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so
the model works wherever the repository is checked out. Each table has a filename
Reference and a reader Cells:

======================  ==========================  ==============================
Reference               Cells                       File
======================  ==========================  ==============================
model_point_file        model_point_table()         model_point_table_sec.csv
mort_table_file         mort_table()                mort_table.csv
======================  ==========================  ==============================

**The model point table is checked as it is read.** Eight of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and the
six of a contract's opening state, each covered life's survival, the payments made to
date, and on RPI-linked escalation the income of the year under way, the ratchet's peak
and the annuitant's payments to date. :func:`model_point_table` refuses a table that lacks
one, repeats a ``point_id``, holds a count, a duration or a state no contract can have, or
an annuity to start more than ``future_horizon_mth`` months after the valuation date, 120
as shipped: future new business is written over a stated horizon, so that no frame runs
longer than the stop rule from the start date plus that horizon. Set to 0, the Reference
refuses future new business altogether. It refuses, too, what :mod:`~.PA_UK_S` projects
without a word: a flag a projection always reads, ``dependant_present`` or ``proportion``,
that is not True or False, read by its own value through :func:`flag_codes`, where
:mod:`~.PA_UK_S` reads it through ``bool`` so that a blank is True; an age, a guarantee, a
frequency or a month of death that is not a whole number, which :mod:`~.PA_UK_S`
truncates with ``int``; a month of death below 0, which :mod:`~.PA_UK_S` reads as a life
that never dies; and an amount, a percentage or a rate that is not a number in its range.
The checks run in turn, and the first that fails raises, naming the missing column or
every point that fails it. A column only some points' projections read, a sex, a rating,
the purchase price, the start year or the overlap flag, is refused by point instead, by
the ``Projection`` accessor of a point that reads it, from the numbers and the
``<column>_ok`` columns :func:`model_points` adds, so that a value no projection reads
refuses no other point. Whether a contract is short of its stop rule, issued at an age the
contract allows, and still owes a payment at the valuation date, are rules of the product,
and ``Projection.proj_len`` checks them, against its own References. A text column
:mod:`~.PA_UK_S` validates as it reads it, ``timing``, ``escalation_type``, ``vp_basis``
and ``mort_basis``, is refused by ``Projection``'s decode of it, with :mod:`~.PA_UK_S`'s
message, naming the point.

**The mortality table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``65.0`` is age 65, and a key that is not whole, text among
them, or is ``2**53`` or more in size, is refused; so are keys that repeat or leave a gap
the projection would read. A rate that is blank, text, infinite or outside 0 to 1 is
refused, whether or not a point reads it: ``Projection.mort_rate`` caps the annual rate
with ``min``, which keeps its first argument unless a later one compares smaller, and no
comparison with NaN holds, so the cap is written with its bound second and a NaN would
stay NaN; but an infinity is a number, which the cap reads as 1, certain death. The check
is in the cell the projection takes the table's extent from, which it asks before it reads
the table, :func:`mort_age_first`, and each refusal names the table's lines, the header
line 1: the check reads the file as it stands, where :mod:`~.PA_UK_S`'s reader,
:func:`mort_table`, sorts it, and with the order would lose the lines. The projection
reads :func:`mort_rates_by_number`, the table keyed by the sex's number, as
:func:`model_points` numbers each point's. A read beyond the table's ages is refused by
the one ``Projection`` cell that reads it, naming the point, where :mod:`~.PA_UK_S`'s
lookup raised ``KeyError``.

There are only two files because this product has almost nothing to parameterize: no
lapse table, no charge scale, no bonus rates, no surrender-value schedule. Everything
else is either a contractual rule in the formulas or a single Reference on
``Projection``.

Substituting a licensed basis means replacing ``mort_table.csv`` with a same-schema
file — the SAPS S3/S4 pensioner tables or the PMA16/PFA16 insured-annuitant family,
both restricted to CMI Authorised Users — and setting ``Projection.annuitant_adj`` to 1
so the population-proxy adjustment stops being applied on top of an annuitant table.
No formula changes. Replacing the file changes :mod:`~.PA_UK_S` too, which reads the same
one.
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

    Inputs are *external* files, not data stored inside the model, so the model
    folder is pure formulas.  The path is resolved at run time from where the model
    was read, following ``annuallife.TradLife_A``.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    The file as read, :func:`model_point_rows`, indexed by ``point_id``.  Eight columns are
    the in-force interface: ``policy_count``, the contracts the point stands for, and
    ``duration_mth``, the months elapsed from the annuity start date at the valuation date,
    as in ``basiclife.BasicTerm_SE``; then the opening state, per contract, as it stands at
    the start of month 0, before any month-0 event:

    * ``lives_if_init_1`` and ``lives_if_init_2``: each covered life's probability of
      being alive at the valuation date, 1 or 0 on a real record, where a joint contract
      may carry one life already dead, and 0 for the second life of a single-life
      contract;
    * ``cum_annuity_all_init``: the instalments paid before the valuation date on every
      stream, per contract;
    * ``annual_income_init``, read on RPI-linked escalation, ``lpi5`` or ``rpi_catchup``:
      the annualized income of the policy year under way, before any month-0 anniversary;
    * ``rpi_peak_init``, read on ``rpi_catchup``: the ratchet's running peak of the
      reference index over the latest index;
    * ``cum_annuity_pp_init``, read on RPI-linked escalation with value protection on the
      first death: the annuitant's as-if-alive instalments before the valuation date.

    The last three are blank on a point that does not read them.  The rest are
    :mod:`~.PA_UK_S`'s, ``pols_if_init`` renamed ``policy_count``, except ``row_kind``,
    ``source_policy_id``, ``source_mth`` and ``source_refs``, which record where the
    generator took each shipped row from, and under what References, and which no formula
    reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. the eight in-force columns are present;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size, which numpy
       would otherwise cast to the least int64 without a word: positive for a contract in
       payment, 0 for one starting at the valuation date, negative for one starting later;
    5. ``future_horizon_mth`` is a whole number of months, 0 or more, and no annuity starts
       more than that many months after the valuation date, so ``duration_mth`` is
       ``-future_horizon_mth`` or more.  At 0 the model takes no future new business, and
       the message says so;
    6. ``dependant_present`` and ``proportion`` are True or False, by their codes in
       :func:`flag_codes`, the rule each column's decode reads too.  pandas reads a column
       of them as booleans, but one blank or one other text leaves the whole column text
       or mixed, and :mod:`~.PA_UK_S`'s ``bool`` reads a blank, NaN, as True;
    7. ``annuitant_age`` is a whole number below ``2**53``, which :mod:`~.PA_UK_S` truncates
       with ``int``;
    8. the contract's: ``annual_income`` an amount, a finite number, 0 or more;
       ``frequency`` 12, 4, 2 or 1, read by its value, which :mod:`~.PA_UK_S` truncates
       with ``int`` before it checks it; ``guarantee_months`` a whole number of months, 0
       or more, below ``2**53``; and ``vp_pct`` a number from 0 to 1, a share of the
       purchase price;
    9. on a contract with a dependant, the dependant's: ``dependant_age`` a whole number
       below ``2**53``, and ``dependant_pct`` a number from 0 to 1, a share of the income.
       A single-life contract's are never read, and are left;
    10. on fixed escalation, ``escalation_rate`` a finite number, 0 or more: the notes'
        menu is non-decreasing, which the dependant's base relies on;
    11. on the scenario basis, each covered life's month of death, ``death_mth_1`` and
        ``death_mth_2``, is blank, the life surviving the projection, or a whole number of
        months, 0 or more, below ``2**53``, read by value, so that ``16.0`` is 16.  The
        table is returned with the two columns as the numbers they were checked as, which
        is what ``Projection.death_mth`` reads;
    12. ``lives_if_init_1`` and ``lives_if_init_2`` are probabilities, 0 to 1, and
        ``lives_if_init_2`` is 0 on a single-life contract, which covers no second life;
    13. ``cum_annuity_all_init`` is a finite number, 0 or more; on RPI-linked escalation
        ``annual_income_init`` too; on ``rpi_catchup`` ``rpi_peak_init`` is a finite
        number, 1 or more, the peak being at least the latest index; and on RPI-linked
        escalation with value protection on the first death ``cum_annuity_pp_init`` is a
        finite number, 0 or more;
    14. on RPI-linked escalation ``annual_income_init`` is ``annual_income`` or more, to
        half a cent: the LPI's floor and the ratchet never let the income fall below the
        first year's, so a lower one is no history the contract can have, as a negative
        fixed escalation is none.  Half a cent, since an extract may carry the opening
        income to the cent, which takes it up to half a cent from its exact value, while
        the first year's income is the contract's own (USLIB-SEC-PLAN.md D6): 5,399.995
        against 5,400 is read, and 5,399.99 refused;
    15. a contract not yet in payment, ``duration_mth`` 0 or less, holds its values at the
        start date: each covered life alive, nothing paid, the first year's income,
        ``annual_income``, and a peak of 1;
    16. a contract in its first policy year, ``duration_mth`` 1 to 12, has passed no
        anniversary before month 0: on RPI-linked escalation its income of the year under
        way is the first year's, and on ``rpi_catchup`` its peak is 1.  Beyond the first
        year the history is the contract's own, and no rule holds one column to another
        but 14;
    17. on the scenario basis, each covered life's opening status is its death month's:
        1 while the life survives to the valuation date, ``death_mth`` blank or
        ``duration_mth`` or later, and 0 once it has died.  So the scenario's step
        function, which ``lives_if`` follows after the valuation date, agrees with the
        opening value at it.

    The seven columns only some points' projections read, ``annuitant_sex``,
    ``rating_multiplier``, ``purchase_price``, ``start_year``, ``overlap``,
    ``dependant_sex`` and ``dependant_rating``, are not checked here: each is refused by
    point, by the ``Projection`` accessor of a point whose projection reads it, from the
    columns :func:`model_points` adds.
    """
    name = model_point_file                                          # noqa: F821
    table = model_point_rows()
    state = ("lives_if_init_1", "lives_if_init_2", "cum_annuity_all_init",
             "annual_income_init", "rpi_peak_init", "cum_annuity_pp_init")
    for column in ("policy_count", "duration_mth", *state):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    repeated = table.index[table.index.duplicated()].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    count = pd.to_numeric(table["policy_count"], errors="coerce")    # noqa: F821
    bad = table.index[~((count >= 0) & (count < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: policy_count must be a number, zero or more; it is "
                         f"not at point_id {bad}")
    months = pd.to_numeric(table["duration_mth"], errors="coerce")   # noqa: F821
    bad = table.index[~(months % 1 == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: duration_mth must be a whole number of months; it "
                         f"is not at point_id {bad}")
    bad = table.index[~(months.abs() < 2.0 ** 53)].tolist()
    if bad:
        raise ValueError(f"{name}: duration_mth must be below 2**53 months; it is not at "
                         f"point_id {bad}")
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < 2.0 ** 53 and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or "
                         f"more, not {float(horizon)}")
    bad = table.index[months < -horizon].tolist()
    if bad and horizon == 0:
        raise ValueError(f"{name}: duration_mth must be 0 or more: this model takes no "
                         f"future new business; it is not at point_id {bad}")
    if bad:
        raise ValueError(f"{name}: duration_mth must be -{int(horizon)} or more, an "
                         f"annuity starting at most {int(horizon)} months after the "
                         f"valuation date; it is not at point_id {bad}")
    codes = flag_codes()
    for column in ("dependant_present", "proportion"):
        bad = table.index[(codes[column] < 0).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be True or False; it is not at "
                             f"point_id {bad}")
    joint = pd.Series((codes["dependant_present"] == 1).to_numpy(),  # noqa: F821
                      index=table.index, dtype=bool)
    rules = {"whole": ("a whole number below 2**53",
                       lambda v: (v % 1 == 0) & (v.abs() < 2.0 ** 53)),
             "months": ("a whole number of months, 0 or more, below 2**53",
                        lambda v: (v >= 0) & (v % 1 == 0) & (v < 2.0 ** 53)),
             "amount": ("a finite number, 0 or more",
                        lambda v: (v >= 0) & (v < float("inf"))),
             "rating": ("a finite number, 1 or more",
                        lambda v: (v >= 1) & (v < float("inf"))),
             "share": ("a number from 0 to 1", lambda v: (v >= 0) & (v <= 1)),
             "frequency": ("12, 4, 2 or 1", lambda v: v.isin([12, 4, 2, 1]))}
    everyone = pd.Series(True, index=table.index)                    # noqa: F821
    escalation = table["escalation_type"]
    for column, kind, where, on in (
            ("annuitant_age", "whole", everyone, ""),
            ("annual_income", "amount", everyone, ""),
            ("frequency", "frequency", everyone, ""),
            ("guarantee_months", "months", everyone, ""),
            ("vp_pct", "share", everyone, ""),
            ("dependant_age", "whole", joint, " on a contract with a dependant"),
            ("dependant_pct", "share", joint, " on a contract with a dependant"),
            ("escalation_rate", "amount", escalation == "fixed",
             " on fixed escalation")):
        rule, test = rules[kind]
        holds = test(pd.to_numeric(table[column], errors="coerce"))  # noqa: F821
        bad = table.index[where & ~holds].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}{on}; it is not at "
                             f"point_id {bad}")
    scenario = table["mort_basis"] == "scenario"
    deaths = {}
    for life, covered in ((1, everyone), (2, joint)):
        column = f"death_mth_{life}"
        death = pd.to_numeric(table[column], errors="coerce")        # noqa: F821
        whole = (death >= 0) & (death % 1 == 0) & (death < 2.0 ** 53)
        bad = table.index[scenario & covered & ~(table[column].isna() | whole)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be blank or a whole number of "
                             f"months, 0 or more, a policy month, on the scenario basis; "
                             f"it is not at point_id {bad}")
        deaths[life] = death
    values = {c: pd.to_numeric(table[c], errors="coerce") for c in state}  # noqa: F821
    for column in ("lives_if_init_1", "lives_if_init_2"):
        v = values[column]
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a probability, 0 to 1; it is "
                             f"not at point_id {bad}")
    bad = table.index[~joint & (values["lives_if_init_2"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: lives_if_init_2 must be 0 on a single-life contract, "
                         f"which covers no second life; it is not at point_id {bad}")
    linked = escalation.isin(["lpi5", "rpi_catchup"])
    catchup = escalation == "rpi_catchup"
    first_death = (pd.to_numeric(table["vp_pct"], errors="coerce") > 0) & (  # noqa: F821
        table["vp_basis"] == "first_death")
    for column, kind, where, on in (
            ("cum_annuity_all_init", "amount", everyone, ""),
            ("annual_income_init", "amount", linked,
             " on RPI-linked escalation, lpi5 or rpi_catchup"),
            ("rpi_peak_init", "rating", catchup, " on rpi_catchup escalation"),
            ("cum_annuity_pp_init", "amount", linked & first_death,
             " on RPI-linked escalation with value protection on the first death")):
        rule, test = rules[kind]
        bad = table.index[where & ~test(values[column])].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {rule}{on}; it is not at "
                             f"point_id {bad}")
    # Amounts of money are compared to a cent, so that an extract may carry each to the
    # cent (USLIB-SEC-PLAN.md D6): an opening income so carried is within half a cent of
    # its exact value, and the first year's income, the contract's own, adds nothing.
    income = pd.to_numeric(table["annual_income"], errors="coerce")  # noqa: F821
    bad = table.index[linked & ~(values["annual_income_init"] >= income - 0.005)].tolist()
    if bad:
        raise ValueError(f"{name}: annual_income_init must be annual_income or more, to "
                         f"half a cent, on RPI-linked escalation, whose income never falls "
                         f"below the first year's; it is not at point_id {bad}")
    issued = months <= 0
    for column, want, where in (
            ("lives_if_init_1", 1.0, everyone),
            ("lives_if_init_2", joint.astype(float), everyone),
            ("cum_annuity_all_init", 0.0, everyone),
            ("annual_income_init", income, linked),
            ("rpi_peak_init", 1.0, catchup),
            ("cum_annuity_pp_init", 0.0, linked & first_death)):
        bad = table.index[issued & where & (values[column] != want)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must hold its value at the start date on "
                             f"a contract not yet in payment, duration_mth 0 or less: each "
                             f"covered life alive, nothing paid, the first year's income "
                             f"and a peak of 1; it does not at point_id {bad}")
    first_year = (months > 0) & (months <= 12)
    for column, want, where in (("annual_income_init", income, linked),
                                ("rpi_peak_init", 1.0, catchup)):
        bad = table.index[first_year & where & (values[column] != want)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must hold its first year's value on a "
                             f"contract in its first policy year, duration_mth 1 to 12, "
                             f"before which no anniversary has passed: the first year's "
                             f"income and a peak of 1; it does not at point_id {bad}")
    for life, covered in ((1, everyone), (2, joint)):
        death = deaths[life]
        alive = death.isna() | (death >= months)
        want = alive.astype(float).where(covered, 0.0)
        column = f"lives_if_init_{life}"
        bad = table.index[scenario & (values[column] != want)].tolist()
        if bad:
            raise ValueError(f"{name}: on the scenario basis {column} must be 1 while "
                             f"the life survives to the valuation date, death_mth_{life} "
                             f"blank or duration_mth or later, and 0 once it has died; "
                             f"it is not at point_id {bad}")
    return table.assign(**{"death_mth_1": deaths[1], "death_mth_2": deaths[2]})


def model_point_rows():
    """*model_point_table_sec.csv* as the file holds it, unchecked, indexed by ``point_id``.

    The one read of the file.  :func:`model_point_table` checks it and returns it, and
    :func:`flag_codes` reads the three flags from it, the one rule that the check of each
    flag column and the column's decode both read: read from the table the check returns,
    the rule could not serve the check.
    """
    return pd.read_csv(input_dir() / model_point_file,               # noqa: F821
                       index_col="point_id")


def flag_codes():
    """The three flag columns' codes by point: 1 where the value is True, 0 where it is
    False, -1 where it is neither.

    A frame indexed as :func:`model_point_rows`, one int column a flag,
    ``dependant_present``, ``overlap`` and ``proportion``.  Each value is read by its own
    value, whatever type pandas gives its column (USLIB-SEC-PLAN.md R6): ``str()`` of it,
    lowered, is ``true`` or ``false``, so the text ``False`` is False, where ``bool()``
    reads it as True.  Anything else is -1: a blank, other text, ``True`` with a space
    before or after it, and a number, 1 or 1.0, each of which :mod:`~.PA_UK_S`'s
    ``bool()`` reads as True.  This is each flag's one rule.  The check reads it,
    :func:`model_point_table` refusing the code -1 in ``dependant_present`` or
    ``proportion`` and ``Projection.overlap`` in a contract with a dependant's
    ``overlap``, and so does each decode, ``Projection.is_joint``, ``overlap`` and
    ``proportion``, reading 1 as True and nothing else, through the ``<flag>_code``
    columns of :func:`model_points`.
    """
    table = model_point_rows()
    out = {}
    for column in ("dependant_present", "overlap", "proportion"):
        out[column] = [1 if str(v).lower() == "true"
                       else 0 if str(v).lower() == "false" else -1
                       for v in table[column].tolist()]
    return pd.DataFrame(out, index=table.index)                      # noqa: F821


def model_points():
    """The model point table the projection reads, with each point's numbers as columns.

    :func:`model_point_table` with the columns ``Projection`` reads in place of the text or
    the unchecked values the table holds, each per point:

    * ``mort_schedule_1`` and ``mort_schedule_2``: the number of the annuitant's and the
      dependant's sex in :func:`mort_rates_by_number`, F 1 and M 2, and 0 for a code the
      table does not rate, which ``Projection.mort_schedule`` refuses where it is read;
    * ``dependant_present_code``, ``overlap_code`` and ``proportion_code``: each flag's
      code, :func:`flag_codes`;
    * ``<column>_ok``, 1 where the column's value can be read where a projection reads it,
      and 0 where it cannot, which the column's ``Projection`` accessor refuses, naming the
      point: ``purchase_price`` a number, and a finite one, 0 or more, where value
      protection is elected; ``rating_multiplier`` a number, and a finite one, 1 or more,
      on the table basis, and ``dependant_rating`` so on a contract with a dependant;
      ``start_year`` a number below ``2**53`` in size, and a whole one on the table basis;
      ``escalation_rate``, ``rpi_peak_init`` and ``cum_annuity_pp_init`` a number; and
      ``death_mth_1`` and ``death_mth_2`` blank or below ``2**53`` in size.

    It calls :func:`point_id` first, so that a point label that is not a whole number
    below ``2**53`` is refused when the table is loaded, and :func:`mort_age_first`, the
    mortality table's check, which the numbering reads.  ``Projection.model_point`` reads a
    point's row from it, by ``point_id``.
    """
    point_id()
    mort_age_first()
    table = model_point_table().copy()
    number = {}
    for key in sorted(mort_table_rows()["sex"].unique()):
        number[key] = len(number) + 1
    for life, column in ((1, "annuitant_sex"), (2, "dependant_sex")):
        table[f"mort_schedule_{life}"] = [number.get(v, 0) for v in table[column].tolist()]
    codes = flag_codes()
    for column in ("dependant_present", "overlap", "proportion"):
        table[f"{column}_code"] = codes[column].tolist()
    joint = codes["dependant_present"].tolist()
    basis = table["mort_basis"].tolist()
    shares = pd.to_numeric(table["vp_pct"], errors="coerce").tolist()  # noqa: F821
    for column in ("purchase_price", "rating_multiplier", "dependant_rating",
                   "start_year", "escalation_rate", "rpi_peak_init",
                   "cum_annuity_pp_init"):
        ok = []
        for i, v in enumerate(table[column].tolist()):
            try:
                v = float(v)
            except (TypeError, ValueError):
                ok.append(0)
                continue
            if column == "purchase_price":
                holds = not shares[i] > 0.0 or (v >= 0.0 and v < float("inf"))
            elif column == "rating_multiplier":
                holds = not basis[i] == "table" or (v >= 1.0 and v < float("inf"))
            elif column == "dependant_rating":
                holds = (not (basis[i] == "table" and joint[i] == 1)
                         or (v >= 1.0 and v < float("inf")))
            elif column == "start_year":
                holds = abs(v) < 2.0 ** 53 and (not basis[i] == "table" or v % 1 == 0)
            else:
                holds = True
            ok.append(1 if holds else 0)
        table[f"{column}_ok"] = ok
    for column in ("death_mth_1", "death_mth_2"):
        table[f"{column}_ok"] = [1 if not v == v or abs(v) < 2 ** 53 else 0
                                 for v in table[column].tolist()]
    return table


def point_id():
    """The point labels as int64, each checked to be a whole number below ``2**53``.

    :func:`model_points` calls it so that the check runs when the table is loaded; a
    label that is not a whole number, or is ``2**53`` or more in size, is refused, naming
    it.
    """
    table = model_point_table()
    labels = pd.to_numeric(pd.Series(table.index), errors="coerce")  # noqa: F821
    bad = table.index[~(labels % 1 == 0).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: point_id must be a whole "  # noqa: F821
                         f"number; {bad} is not")
    bad = table.index[~(labels.abs() < 2.0 ** 53).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: point_id must be below 2**53 "  # noqa: F821
                         f"in size; {bad} is not")
    return labels.to_numpy(dtype="int64")


def mort_table():
    """The base annual mortality rates by sex and age, from *mort_table.csv*.

    A **[std]** proxy shaped like the ONS UK national life tables, which are period
    tables of *population* mortality and the only freely redistributable UK source.  It
    is **not** an annuitant table: the proper bases are the SAPS S3/S4 pensioner tables
    and the PMA16/PFA16 insured-annuitant family, both restricted to CMI Authorised
    Users.  ``Projection.annuitant_adj`` carries the population-to-annuitant adjustment
    that stands in for the difference, and it is a shape-level placeholder rather than a
    calibration.  :mod:`~.PA_UK_S`'s reader, indexed and sorted as it is, from the one
    read of the file, :func:`mort_table_rows`; :func:`mort_age_first` checks the table,
    and :func:`mort_rates_by_number` is the table the projection reads.
    """
    return mort_table_rows().set_index(["sex", "age"]).sort_index()


def mort_rates_by_number():
    """:func:`mort_table` keyed by the sex's number and the age, once checked.

    The sexes are numbered in their sorted order, F 1 and M 2, as :func:`model_points`
    numbers each point's ``mort_schedule_1`` and ``mort_schedule_2``, and the ages are
    read by their value as int64, which :func:`mort_age_first` has checked they are.
    ``Projection.mort_rate_base_at`` reads it by the life's schedule and the attained
    age.
    """
    mort_age_first()
    rows = mort_table_rows()
    rows = rows.assign(age=pd.to_numeric(rows["age"]).astype("int64"),  # noqa: F821
                       mort_rate=pd.to_numeric(rows["mort_rate"]))   # noqa: F821
    table = rows.set_index(["sex", "age"]).sort_index()
    number = {}
    for key, _ in table.groupby(level="sex"):
        number[key] = len(number) + 1
    return table.rename(index=number, level="sex")


def mort_table_rows():
    """*mort_table.csv* as the file holds it: one row a line, in the file's order.

    The one read of the file.  :func:`mort_age_first` checks it here, so that each refusal
    names the lines at fault, the header line 1, which the sort of :func:`mort_table`, the
    reader the projection indexes into, would lose.
    """
    return pd.read_csv(input_dir() / mort_table_file)                # noqa: F821


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_base_at`` asks it, and :func:`mort_age_last`, before it reads
    the table, so a table it cannot read is refused before any value of it is; so does
    ``Projection.proj_len`` on the table basis, through :func:`mort_age_last`, and
    :func:`model_points`, whose numbering of the sexes reads the table.  The check reads
    the file as it stands, :func:`mort_table_rows`, not :func:`mort_table`, which sorts it,
    so that each refusal names the lines at fault, the header line 1.  The rules, each over
    the whole table, the first that fails raising ``ValueError``:

    1. each age is a whole number, read by its value, so ``65.0`` is 65, and below
       ``2**53`` in size, which int64 holds exactly, the check made before the ages are
       cast, where numpy would cast a larger float to the least int64 without a word;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age,
       none below 0: the projection reads a rate at each attained age a life reaches.
       Every fault is named in one message: an age below 0 and an age a sex repeats each
       with its lines, and each span of ages a sex lacks, found in one pass over the ages
       each sex holds, so that a key far from the rest costs no more than the rows;
    4. each ``mort_rate`` is a number from 0 to 1, a probability, read by the cap.

    So every sex's extents are the table's: the first age, 50 as shipped, and the last,
    115.
    """
    name = mort_table_file                                           # noqa: F821
    tbl = mort_table_rows()
    lines = tbl.index + 2
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~(ages % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number; it is not on line {bad}")
    bad = lines[(~(ages.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be below 2**53 in size; it is not on line "
                         f"{bad}")
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    ages = ages.astype("int64")
    faults = []
    for a in sorted(set(ages[ages < 0])):
        faults.append(f"age {a}, below 0, is on lines "
                      f"{lines[(ages == a).to_numpy()].tolist()}")
    kept = ages[ages >= 0]
    if kept.empty:
        raise ValueError(f"{name}: no line holds an age of 0 or more")
    first, last = int(kept.min()), int(kept.max())
    for s in ("M", "F"):
        group = ((tbl["sex"] == s) & (ages >= 0)).to_numpy()
        run = ages[group]
        for a in sorted(set(run[run.duplicated()])):
            faults.append(f"sex {s}, age {a} repeats on lines "
                          f"{lines[group & (ages == a).to_numpy()].tolist()}")
        spans, before = [], first - 1
        for a in [*(int(a) for a in sorted(set(run))), last + 1]:
            if a > before + 1:
                spans.append([before + 1, a - 1])
            before = a
        for low, high in spans:
            faults.append(f"no line holds sex {s}, "
                          + (f"ages {low} to {high}" if high > low else f"age {low}"))
    if faults:
        raise ValueError(f"{name}: the ages of each sex must run from {first} to {last}, "
                         f"the table's first and last, one row an age, none below 0; "
                         + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, read once
    :func:`mort_age_first` has checked the table."""
    mort_age_first()
    ages = pd.to_numeric(mort_table().reset_index()["age"], errors="coerce")  # noqa: F821
    return int(ages.max())


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")
