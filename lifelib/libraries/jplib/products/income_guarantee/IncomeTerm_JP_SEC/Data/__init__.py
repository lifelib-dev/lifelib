# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The six input CSVs are read here, **once per model**, and referenced from
:mod:`~.IncomeTerm_JP_SEC.Projection` as ``data``. :mod:`~.IncomeTerm_JP_SEC.Projection`
is parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized
Space reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/income_guarantee/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``IncomeTerm_JP_SEC`` folder without its parent's CSVs produces a model that reads and
then fails on first evaluation.

**Three of the tables are IncomeTerm_JP_S's.** The mortality table, the lapse table and
the rate class table are the files :mod:`~.IncomeTerm_JP_S` reads, read here in place by
:mod:`~.IncomeTerm_JP_S`'s own readers: one copy of each table serves both models, so an
edit to one reaches both. The model point table, ``model_point_table_sec.csv``, and its two
companions, the streams in payment past expiry, ``annuities_guar_sec.csv``, and the
復活 pipeline, ``reinst_pipeline_sec.csv``, are this model's own; the first sits beside
:mod:`~.IncomeTerm_JP_S`'s ``model_point_table.csv``, which this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

======================  ==========================  ==============================
Reference               Cells                       File
======================  ==========================  ==============================
model_point_file        model_point_table()         model_point_table_sec.csv
annuities_guar_file     annuities_guar()            annuities_guar_sec.csv
reinst_pipeline_file    reinst_pipeline()           reinst_pipeline_sec.csv
mort_table_file         mort_table()                mort_table.csv
lapse_table_file        lapse_table()               lapse_table.csv
rate_class_file         rate_class_table()          rate_class_table.csv
======================  ==========================  ==============================

**The model point table is checked as it is read.** Five of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and the
opening state of a point in force, ``annuities_expiry_init``, ``wop_waived_frac_init`` and
``cohort_frac_init``. :func:`model_point_table` refuses a table that lacks a column the
projection reads, repeats a ``point_id``, holds a count, a duration or a state no policy can
have, or a policy to be issued more than ``future_horizon_mth`` months after the valuation
date, 120 as shipped: future new business is written over a stated horizon, so that no
frame runs longer than cover from issue, its run-off and that horizon. Set to 0, the
Reference refuses future new business altogether. A longer horizon projects in modelx, but
the compiled model's caches are sized for the shipped 120 months (``spec_sec.py``): it
needs ``t`` there raised to 12 x 70 + 59 + the horizon + 2 and a rebuild, or a frame longer
than 1,019 months raises ``IndexError`` compiled, naming nothing, at the first month past
the caches. It refuses, too, what
:mod:`~.IncomeTerm_JP_S` projects without a word or meets only when a projection reaches
it: a module flag that is not 0 or 1, since ``bool`` of a blank is True; a code that names
no sex, premium mode or rate class; an issue age that is not a finite number below
``2**53`` in size; a 歳満了 expiry that is not a whole attained age, or not above the issue
age, which would project an empty term; a 最低支払保証期間 off the contract's menu, 24 or 60
months; a 年金月額 that is not a whole number of ¥10,000 steps from ¥50,000; and a premium
that is not a whole number of yen above 0 (``product-spec.md``). The checks run in turn, and
the first that fails raises, naming the missing column or every point that fails it.

**The streams in payment past expiry are checked as they are read.** :func:`annuities_guar`
refuses a companion row for a point the table lacks, a ``j`` outside the point's guarantee,
a stream whose claim fell before issue or not before the valuation date, one that ended
before it, a count that is not a number, zero or more, and a point that does not hold one
row for each stream it can be paying at the valuation date. Each rule needs only the
point's columns, its term, its guarantee and its months in force, so ``Data`` checks them
all.

**The 復活 pipeline is checked as it is read.** :func:`reinst_pipeline` refuses a row for a
point the table lacks, at a lag that predates issue, twice for one point and lag, on a point
without the 復活 module, with lives counted that are not a number, zero or more, with lives
per policy issued that are not a number from 0 to 1, a share of the issued cohort as
``cohort_frac_init`` is, or with the two not the same lives over one count issued for the
point, its ``policy_count`` over its ``cohort_frac_init`` where that share is above 0. How
many lags a point holds is a rule of the product, since the lag is
``Projection.reinst_lag_m``, so ``Projection.proj_len`` checks it, from
:func:`reinst_pipeline_count` and :func:`reinst_pipeline_last`. Whether a point is still
inside its frame, whether the contract issues its ages, and whether a policy is in cover
past expiry, are rules of the product too, which ``Projection.proj_len`` checks against its
own References, the contract the compiled model's caches are sized from as they are from the
horizon.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat or leave a gap
the projection would read, naming the keys. A value that is blank, text,
infinite or outside its range is refused, naming the file, the column and its lines,
whether or not a point reads it: ``Projection.mort_rate`` caps the annual rate with
``min``, which keeps its first argument unless a later one compares smaller, and no
comparison with NaN holds, so the cap is written with its bound second and a NaN would
stay NaN; but an infinity is a number, which the cap reads as 1, certain death. The check
of each table is in the cell a projection asks before it reads the table, and the one its
arrays and extents are sized from: :func:`mort_age_first`, beside :func:`mort_age_last`,
for the mortality table; :func:`lapse_last_year` for the lapse table; and
:func:`class_factors` for the rate class table. A read beyond the mortality table's ages is
refused by the one ``Projection`` cell that reads it, naming the point, where
:mod:`~.IncomeTerm_JP_S`'s lookup raised ``KeyError``.

**The vectors.** The readers return what the files hold, and no
:mod:`~.IncomeTerm_JP_SEC.Projection` cell but ``model_point``, a reporting cell, and the
label accessors that read through it, reads them. The others read the arrays below
instead, one element at a time, a model point's attribute being the element at its
position, ``data.issue_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or
float64, which compiles to a typed memoryview, never one of bools, objects or text, and
each count, extent or width is an int, and the one residual a float.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.IncomeTerm_JP_S` reads each value: the sex into the row of the mortality
table it selects, M 0 and F 1; the rate class into the element of the class factors it
selects, the composite's four classes 0 to 3; the premium mode into the months between
payments, :mod:`~.IncomeTerm_JP_S`'s dict literal; and each module flag into an int. And
each table keyed by more than a number becomes an integer-indexed array: the mortality
table, keyed by sex and age, is tabled by sex and held from its first age, so that the
index is the attained age less the first; the lapse table is a vector by policy year; the
class factors, keyed by code, a vector by class; and the two companions, keyed by point and
``j`` or by point and lag, are tabled by point and key, the pipeline's two columns, counted
and per policy issued, in two arrays of one shape:

============================  =======  ================  ===================================
Cells                         dtype    Shape             From
============================  =======  ================  ===================================
point_id()                    int64    [point]           the table's index
issue_age()                   int64    [point]           ``issue_age``
expiry_age()                  int64    [point]           ``expiry_age``
sex_code()                    int64    [point]           ``sex``: 0 for M, 1 for F
rate_class_code()             int64    [point]           ``rate_class``: 0 for
                                                         ``nonsmoker_preferred``, 1
                                                         ``nonsmoker_standard``, 2
                                                         ``smoker_preferred``, 3
                                                         ``smoker_standard``
guar_m()                      int64    [point]           ``guar_m``
annuity_mth()                 float64  [point]           ``annuity_mth``
premium_monthly()             float64  [point]           ``premium_monthly``
prem_mode_months()            int64    [point]           ``premium_mode``, decoded
commutation()                 int64    [point]           ``commutation``, 0/1
living_needs()                int64    [point]           ``living_needs``, 0/1
wop()                         int64    [point]           ``wop``, 0/1
reinstatement()               int64    [point]           ``reinstatement``, 0/1
policy_count()                float64  [point]           ``policy_count``
duration_mth()                int64    [point]           ``duration_mth``
annuities_expiry_init()       float64  [point]           ``annuities_expiry_init``
wop_waived_frac_init()        float64  [point]           ``wop_waived_frac_init``
cohort_frac_init()            float64  [point]           ``cohort_frac_init``
annuities_guar_width()        int      scalar            *annuities_guar_sec.csv*, checked
annuities_guar_init()         float64  [point, j]        *annuities_guar_sec.csv*
reinst_pipeline_count()       int64    [point]           *reinst_pipeline_sec.csv*
reinst_pipeline_last()        int64    [point]           *reinst_pipeline_sec.csv*
reinst_pipeline_max()         int      scalar            *reinst_pipeline_sec.csv*, checked
reinst_pipeline_init()        float64  [point, lag]      *reinst_pipeline_sec.csv*
reinst_pipeline_frac_init()   float64  [point, lag]      *reinst_pipeline_sec.csv*
mort_age_first()              int      scalar            *mort_table.csv*, checked
mort_age_last()               int      scalar            *mort_table.csv*
mort_table_array()            float64  [sex, age]        *mort_table.csv*
lapse_last_year()             int      scalar            *lapse_table.csv*, checked
lapse_table_array()           float64  [policy year]     *lapse_table.csv*
class_factor_array()          float64  [class]           *rate_class_table.csv*
class_factor_norm_resid()     float    scalar            *rate_class_table.csv*
============================  =======  ================  ===================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.IncomeTerm_JP_SEC.Projection`. The compiler types an array cell as a memoryview
only once it has seen that every use of it, in either Space, is an element read: one
``len()``, slice, loop over it or numpy call on it anywhere, and the cell compiles as a
Python object. So an array derived here reads the table's column, never another cell's
array, and a width comes from a table or a count cell.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53`` in
size, when :func:`point_id` is first read, as a refusal reads it; and an issue age, an
expiry age or a duration that is not below ``2**53`` in size, by :func:`model_point_table`
itself, which numpy would otherwise cast to the least int64 without a word. A fraction of
an issue age truncates, as :mod:`~.IncomeTerm_JP_S`'s ``int`` truncates it.

.. rubric:: The mortality table is a construction, not a copy

``mort_table.csv`` is :mod:`~.IncomeTerm_JP_S`'s **[std]** construction, the canonical
jplib proxy for 生保標準生命表2018（死亡保険用）, anchored on rates read from the published
table [REG-R18] and log-linear between them, because the publisher's terms prohibit
reproducing the table itself [REG-R21]; :mod:`~.IncomeTerm_JP_S`'s ``Data`` docstring gives
the construction. To swap in a company basis, replace ``mort_table.csv`` with a same-schema
file, or point ``mort_table_file`` at a different name, and clear the cache; the change
reaches :mod:`~.IncomeTerm_JP_S` too, which reads the same file. A compiled model clears no
cache, so there the name is set on a package just imported, before anything is read.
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

    Inputs are *external* files, not data stored inside the model, so the model folder
    is pure formulas.  The path is resolved at run time from where the model was read,
    following ``annuallife.TradLife_A``.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``.  Five columns are the in-force interface: ``policy_count``
    and ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``, and the three of a point's opening state.  The rest are
    :mod:`~.IncomeTerm_JP_S`'s, but ``pols_if_init``, which ``policy_count`` replaces, and
    ``row_kind``, ``source_policy_id`` and ``source_mth``, which record where the generator
    took each shipped row from and which no formula reads.  Each module flag is returned
    as the int 0 or 1 it was read as, so that a cell reading it with ``bool`` reads that.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column the projection reads is present: ``point_id``, the five of the
       in-force interface, then ``sex``, ``issue_age``, ``expiry_age``, ``guar_m``,
       ``annuity_mth``, ``rate_class``, ``premium_monthly``, ``premium_mode`` and the four
       module flags;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a policy in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no policy is issued more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a negative horizon is itself
       refused, and so is one that is not a finite number, at which no comparison would
       hold, or the message's ``int()`` raise, and one that is not a whole number of
       months, which the compiled model's int would cut where modelx compares the
       fraction (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*);
    6. each of ``commutation``, ``living_needs``, ``wop`` and ``reinstatement`` is 0 or 1,
       written as a number or as True or False.  :mod:`~.IncomeTerm_JP_S` reads each with
       ``bool``, and ``bool`` of a blank, NaN, is True, and of any text, ``"0"`` among it,
       True too, so one bad cell would switch a module on without a word: a blank
       ``commutation`` commutes every claim;
    7. ``sex`` is M or F, ``premium_mode`` monthly, semiannual or annual, and
       ``rate_class`` one of the composite's four classes, nonsmoker_preferred,
       nonsmoker_standard, smoker_preferred or smoker_standard;
    8. ``issue_age`` is a finite number below ``2**53`` in size, read with its fraction
       discarded as :mod:`~.IncomeTerm_JP_S` reads it, the 契約年齢's own rule; and
       ``expiry_age``, the attained age a 歳満了 term runs to, is a whole number below
       ``2**53`` in size;
    9. ``guar_m``, the 最低支払保証期間 in months, is one the contract writes, 24 or 60, as
       each code of rule 7 is one of its set;
    10. ``annuity_mth``, the 年金月額, is a whole number of ¥10,000 steps from ¥50,000,
        which :mod:`~.IncomeTerm_JP_S` checks after rounding, so that ¥150,000.4 passed;
    11. ``premium_monthly`` is a whole number of yen above 0, the premium every policy in
        cover pays;
    12. ``expiry_age`` is above the whole part of ``issue_age``, without which the term
        from issue would be empty;
    13. the opening state is a number in its range: ``wop_waived_frac_init``, a share of
        the policies in force, and ``cohort_frac_init``, a share of the policies issued,
        each from 0 to 1, and ``annuities_expiry_init``, a count of streams in payment, a
        number, zero or more, rounding below 0 refused as any other value is (the rounding
        :mod:`~.IncomeTerm_JP_S`'s ledger runs on with both settlement modules on reaches
        -3.7e-20);
    14. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue values: 0
        for the waived share, 1 for the cohort's share and 0 for the streams;
    15. the waived share is 0 unless the waiver module is on;
    16. ``annuities_expiry_init``, the streams of claims that end at the expiry date, is 0
        where none can be paying: from expiry on, ``duration_mth`` at or past the term,
        ``N = 12 (expiry_age - issue_age)`` months, where each has made its last
        instalment, and where the guarantee outlasts the term, ``guar_m`` above ``N``,
        where every claim's stream runs past expiry.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "policy_count", "duration_mth", "annuities_expiry_init",
                   "wop_waived_frac_init", "cohort_frac_init", "sex", "issue_age",
                   "expiry_age", "guar_m", "annuity_mth", "rate_class", "premium_monthly",
                   "premium_mode", "commutation", "living_needs", "wop", "reinstatement"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    table = table.set_index("point_id")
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
    if not horizon - horizon == 0.0:
        raise ValueError(f"future_horizon_mth must be a finite number of months, not "
                         f"{float(horizon)}")
    if not horizon % 1 == 0:
        raise ValueError(f"future_horizon_mth must be a whole number of months, not "
                         f"{float(horizon)}")
    if horizon < 0:
        raise ValueError(f"future_horizon_mth must be 0 months or more, not "
                         f"{int(horizon)}")
    bad = table.index[months < -horizon].tolist()
    if bad and horizon == 0:
        raise ValueError(f"{name}: duration_mth must be 0 or more: this model takes no "
                         f"future new business; it is not at point_id {bad}")
    if bad:
        raise ValueError(f"{name}: duration_mth must be -{int(horizon)} or more, a "
                         f"policy issued at most {int(horizon)} months after the valuation "
                         f"date; it is not at point_id {bad}")
    flags = {}
    for column in ("commutation", "living_needs", "wop", "reinstatement"):
        raw = table[column]
        words = raw.astype(str).str.strip().str.lower().map({"true": 1.0, "false": 0.0})
        v = words.fillna(pd.to_numeric(raw, errors="coerce").astype(float))  # noqa: F821
        bad = table.index[~((v == 0) | (v == 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or 1; it is not at point_id "
                             f"{bad}")
        flags[column] = v.astype("int64")
    for column, codes in (("sex", ("M", "F")),
                          ("premium_mode", ("monthly", "semiannual", "annual")),
                          ("rate_class", ("nonsmoker_preferred", "nonsmoker_standard",
                                          "smoker_preferred", "smoker_standard"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    issue = pd.to_numeric(table["issue_age"], errors="coerce")       # noqa: F821
    bad = table.index[~((issue > -float("inf")) & (issue < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: issue_age must be a finite number; it is not at "
                         f"point_id {bad}")
    bad = table.index[~(issue.abs() < 2.0 ** 53)].tolist()
    if bad:
        raise ValueError(f"{name}: issue_age must be below 2**53 in size; it is not at "
                         f"point_id {bad}")
    expiry = pd.to_numeric(table["expiry_age"], errors="coerce")     # noqa: F821
    bad = table.index[~(expiry % 1 == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: expiry_age must be a whole number, the attained age the "
                         f"term runs to; it is not at point_id {bad}")
    bad = table.index[~(expiry.abs() < 2.0 ** 53)].tolist()
    if bad:
        raise ValueError(f"{name}: expiry_age must be below 2**53 in size; it is not at "
                         f"point_id {bad}")
    guar = pd.to_numeric(table["guar_m"], errors="coerce")           # noqa: F821
    bad = table.index[~guar.isin((24, 60))].tolist()
    if bad:
        raise ValueError(f"{name}: guar_m must be 24 or 60, the contract's minimum payment "
                         f"guarantee in months; it is not at point_id {bad}")
    amount = pd.to_numeric(table["annuity_mth"], errors="coerce")    # noqa: F821
    bad = table.index[~((amount >= 50000) & (amount % 10000 == 0))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_mth must be a whole number of 10,000 yen steps "
                         f"from 50,000; it is not at point_id {bad}")
    premium = pd.to_numeric(table["premium_monthly"], errors="coerce")  # noqa: F821
    bad = table.index[~((premium > 0) & (premium < float("inf"))
                        & (premium % 1 == 0))].tolist()
    if bad:
        raise ValueError(f"{name}: premium_monthly must be a whole number of yen above 0; "
                         f"it is not at point_id {bad}")
    ages = issue.astype("int64")
    bad = table.index[~(expiry.astype("int64") > ages)].tolist()
    if bad:
        raise ValueError(f"{name}: expiry_age must be above issue_age; it is not at "
                         f"point_id {bad}")
    state = {}
    for column in ("wop_waived_frac_init", "cohort_frac_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
        state[column] = v
    v = pd.to_numeric(table["annuities_expiry_init"], errors="coerce")  # noqa: F821
    bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: annuities_expiry_init must be a number, zero or more; "
                         f"it is not at point_id {bad}")
    state["annuities_expiry_init"] = v
    for column, value in (("wop_waived_frac_init", 0), ("cohort_frac_init", 1),
                          ("annuities_expiry_init", 0)):
        bad = table.index[(months <= 0) & (state[column] != value)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {value} on a policy not yet in "
                             f"force, duration_mth 0 or less; it is not at point_id {bad}")
    bad = table.index[(flags["wop"] == 0) & (state["wop_waived_frac_init"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: wop_waived_frac_init must be 0 unless the waiver module "
                         f"is on; it is not at point_id {bad}")
    term = 12 * (expiry.astype("int64") - ages)
    ended = (months >= term) | (guar > term)
    bad = table.index[ended & (state["annuities_expiry_init"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: annuities_expiry_init must be 0 where no stream can be "
                         f"paying to the expiry date, from expiry on or where guar_m "
                         f"outlasts the term; it is not at point_id {bad}")
    return table.assign(**flags)


def annuities_guar():
    """The streams in payment past expiry of each point in force, from
    *annuities_guar_sec.csv*, checked.

    Indexed by ``point_id`` and ``j``, both read by value as ints.  A claim in the last
    ``G - 1`` months of cover, policy month ``N - G + j`` for ``j`` from 1 to ``G - 1``,
    ``N`` the term in months and ``G`` the 最低支払保証期間, opens a stream that the guarantee
    carries ``j`` months past the expiry date, its last instalment falling at policy month
    ``N + j - 1``; ``annuities_guar_init`` is the count of such streams still paying at
    the valuation instant, the start of month 0.  The stream keeps its ``j`` at every
    valuation date, where a lag would move with it.  ``point_id`` is the only key to a
    point, and nothing else in the file names one.  The streams of claims that end at the
    expiry date itself are one column of the model point table, ``annuities_expiry_init``.

    The checks run over the whole file at once, by 9 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column or the lines, the header line 1,
    or the points:

    1. the three columns are present;
    2. each of ``point_id`` and ``j`` is a whole number, below ``2**53`` in size;
    3. each ``point_id`` is a point of :func:`model_point_table`;
    4. no ``point_id`` and ``j`` appear together twice;
    5. ``j`` is from 1 to its point's ``guar_m - 1``;
    6. the stream's claim, policy month ``N - G + j``, fell on or after issue and before the
       valuation date, so its count is history: a claim from the valuation date on is the
       projection's;
    7. the stream had not ended before the valuation date: its last instalment, policy
       month ``N + j - 1``, is at ``duration_mth`` or later;
    8. ``annuities_guar_init`` is a number, zero or more: streams, counted as the policies
       are, rounding below 0 refused as in the table's column;
    9. each point holds one row for each stream rules 5 to 7 admit, every ``j`` from
       ``max(1, G - N, d - N + 1)`` to ``min(G - 1, d - 1 - N + G)``, ``d`` its months in
       force, a stream of no claims among them, so that a point read without a stream it
       is paying is refused, where it would read as none.
    """
    name = annuities_guar_file                                       # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "j", "annuities_guar_init"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    keys = {}
    for column in ("point_id", "j"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = (table.index[~(v % 1 == 0)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not on "
                             f"line {bad}")
        bad = (table.index[~(v.abs() < 2.0 ** 53)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not "
                             f"on line {bad}")
        keys[column] = v.astype("int64")
    model_points = model_point_table()
    known = keys["point_id"].isin(model_points.index)
    bad = (table.index[~known] + 2).tolist()
    if bad:
        ids = sorted(set(keys["point_id"][~known].tolist()))
        raise ValueError(f"{name}: point_id {ids} on line {bad} is no point of {points}")
    pairs = pd.MultiIndex.from_arrays([keys["point_id"], keys["j"]])  # noqa: F821
    faults = []
    for p, j in sorted(set(pairs[pairs.duplicated()])):
        lines = (table.index[(keys["point_id"] == p) & (keys["j"] == j)] + 2).tolist()
        faults.append(f"point_id {p} j {j} is on line {lines}")
    if faults:
        raise ValueError(f"{name}: each point_id and j must have one row; "
                         + "; ".join(faults))
    at = keys["point_id"].to_numpy()
    issue = pd.to_numeric(model_points["issue_age"]).astype("int64")  # noqa: F821
    term = 12 * (pd.to_numeric(model_points["expiry_age"]).astype("int64")  # noqa: F821
                 - issue)
    guar = pd.to_numeric(model_points["guar_m"]).astype("int64")     # noqa: F821
    months = pd.to_numeric(model_points["duration_mth"]).astype("int64")  # noqa: F821
    n, g, d = (term.reindex(at).to_numpy(), guar.reindex(at).to_numpy(),
               months.reindex(at).to_numpy())
    j = keys["j"].to_numpy()
    bad = (table.index[~((j >= 1) & (j <= g - 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: j must be from 1 to its point's guar_m - 1, the months "
                         f"the guarantee runs past expiry; it is not on line {bad}")
    claim = n - g + j
    bad = (table.index[~((claim >= 0) & (claim <= d - 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: a stream's claim, policy month N - G + j, must fall on "
                         f"or after issue and before the valuation date; it does not on "
                         f"line {bad}")
    bad = (table.index[~(n + j - 1 >= d)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: a stream must still be paying at the valuation date, "
                         f"its last instalment, policy month N + j - 1, at duration_mth or "
                         f"later; it is not on line {bad}")
    v = pd.to_numeric(table["annuities_guar_init"], errors="coerce")  # noqa: F821
    bad = (table.index[~((v >= 0) & (v < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: annuities_guar_init must be a number, zero or more; it "
                         f"is not on line {bad}")
    first = pd.concat([pd.Series(1, index=months.index), guar - term,  # noqa: F821
                       months - term + 1], axis=1).max(axis=1)
    last = pd.concat([guar - 1, months - 1 - term + guar], axis=1).min(axis=1)  # noqa: F821
    live = (last - first + 1).clip(lower=0)
    held = keys["point_id"].value_counts().reindex(model_points.index, fill_value=0)
    faults = [f"point_id {p} holds {int(held[p])}, where it pays one for each j from "
              f"{int(first[p])} to {int(last[p])}"
              for p in model_points.index if held[p] != live[p]]
    if faults:
        raise ValueError(f"{name}: each point must hold one row for each stream it is "
                         f"paying past expiry at the valuation date; " + "; ".join(faults))
    out = table.assign(point_id=keys["point_id"], j=keys["j"], annuities_guar_init=v)
    return out.set_index(["point_id", "j"]).sort_index()


def reinst_pipeline():
    """The 復活 pipeline of each reinstatement point in force, from
    *reinst_pipeline_sec.csv*, checked.

    Indexed by ``point_id`` and ``lag``, both read by value as ints.  A lapse returns to
    force ``Projection.reinst_lag_m`` months after it, on a reinstatement point, at the
    share ``Projection.reinst_rate`` of it, so the lapses of the last ``reinst_lag_m``
    months before the valuation date are yet to return.  ``lag`` ``k`` is the policy month
    ``k`` months before the valuation date; ``reinst_pipeline_init`` is that month's
    lapses, counted as ``policy_count`` counts the policies, and
    ``reinst_pipeline_frac_init`` the same lapses per policy issued, as
    ``cohort_frac_init`` measures the policies in cover.  Neither is a ratio to the count
    in force, so a point counting no policy in cover at the valuation instant carries both.
    Each is measured at the valuation instant: nothing decrements them, and the rate
    applies when they return, at ``t = reinst_lag_m - k``.  ``point_id`` is the only key to
    a point, and nothing else in the file names one.  A point without the module, or not
    yet in force, holds no row; a reinstatement point in force holds one for each of its
    last ``min(reinst_lag_m, duration_mth)`` months, which ``Projection.proj_len`` checks,
    since the lag is ``Projection``'s.

    The checks run over the whole file at once, by 9 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column or the lines, the header line 1:

    1. the four columns are present;
    2. each of ``point_id`` and ``lag`` is a whole number, below ``2**53`` in size;
    3. each ``point_id`` is a point of :func:`model_point_table`;
    4. no ``point_id`` and ``lag`` appear together twice;
    5. ``lag`` is from 1 to its point's ``duration_mth``: no lapse predates issue, and a
       point not yet in force holds none;
    6. its point has the 復活 module on: :mod:`~.IncomeTerm_JP_S` reinstates nothing on
       any other point and tracks no pipeline there;
    7. ``reinst_pipeline_init`` is a number, zero or more: lives, counted as the policies
       are;
    8. ``reinst_pipeline_frac_init`` is a number from 0 to 1: the same lives per policy
       issued, a share of the issued cohort, held to 1 as :func:`model_point_table` holds
       ``cohort_frac_init``, the share in cover: a month's lapses are some of the policies
       in cover then, which are some of those issued;
    9. the two columns count the same lives, over one count issued for each point: on
       every lag of a point ``reinst_pipeline_init`` is ``N`` times
       ``reinst_pipeline_frac_init``, ``N`` the point's ``policy_count`` over its
       ``cohort_frac_init`` where that share is above 0, and otherwise the ratio at the lag
       of its largest lives per policy issued, each lag within ``1e-12`` of the larger of
       the two, many times the rounding a file written in full carries.  A point that
       counts no policy in cover still has a count issued, which its pipeline states.
    """
    name = reinst_pipeline_file                                      # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "lag", "reinst_pipeline_init", "reinst_pipeline_frac_init"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    keys = {}
    for column in ("point_id", "lag"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = (table.index[~(v % 1 == 0)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not on "
                             f"line {bad}")
        bad = (table.index[~(v.abs() < 2.0 ** 53)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not "
                             f"on line {bad}")
        keys[column] = v.astype("int64")
    model_points = model_point_table()
    known = keys["point_id"].isin(model_points.index)
    bad = (table.index[~known] + 2).tolist()
    if bad:
        ids = sorted(set(keys["point_id"][~known].tolist()))
        raise ValueError(f"{name}: point_id {ids} on line {bad} is no point of {points}")
    pairs = pd.MultiIndex.from_arrays([keys["point_id"], keys["lag"]])  # noqa: F821
    faults = []
    for p, k in sorted(set(pairs[pairs.duplicated()])):
        lines = (table.index[(keys["point_id"] == p) & (keys["lag"] == k)] + 2).tolist()
        faults.append(f"point_id {p} lag {k} is on line {lines}")
    if faults:
        raise ValueError(f"{name}: each point_id and lag must have one row; "
                         + "; ".join(faults))
    at = keys["point_id"].to_numpy()
    months = pd.to_numeric(model_points["duration_mth"]).reindex(at).to_numpy()  # noqa: F821
    bad = (table.index[~((keys["lag"] >= 1) & (keys["lag"] <= months))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lag must be from 1 to its point's duration_mth, the "
                         f"months since issue at the valuation date; it is not on line "
                         f"{bad}")
    module = model_points["reinstatement"].reindex(at).to_numpy()
    bad = (table.index[~(module == 1)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: a pipeline row's point must have the reinstatement "
                         f"module on; it does not on line {bad}")
    counted = pd.to_numeric(table["reinst_pipeline_init"], errors="coerce")  # noqa: F821
    bad = (table.index[~((counted >= 0) & (counted < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: reinst_pipeline_init must be a number, zero or more; it "
                         f"is not on line {bad}")
    issued = pd.to_numeric(table["reinst_pipeline_frac_init"],       # noqa: F821
                           errors="coerce")
    bad = (table.index[~((issued >= 0) & (issued <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: reinst_pipeline_frac_init must be a number from 0 to 1; "
                         f"it is not on line {bad}")
    count = pd.to_numeric(model_points["policy_count"], errors="coerce")  # noqa: F821
    share = pd.to_numeric(model_points["cohort_frac_init"], errors="coerce")  # noqa: F821
    stated = (count / share).where(share > 0)
    lives = pd.DataFrame({"point": keys["point_id"], "counted": counted,  # noqa: F821
                          "issued": issued})
    largest = lives.loc[lives.groupby("point")["issued"].idxmax()].set_index("point")
    own = (largest["counted"] / largest["issued"]).where(largest["issued"] > 0, 0.0)
    n = stated.reindex(lives["point"]).to_numpy()
    n = np.where(np.isnan(n), own.reindex(lives["point"]).to_numpy(), n)  # noqa: F821
    want = n * lives["issued"].to_numpy()
    got = lives["counted"].to_numpy()
    close = np.abs(got - want) <= 1e-12 * np.maximum(got, want)     # noqa: F821
    bad = (table.index[~close] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: reinst_pipeline_init must be reinst_pipeline_frac_init "
                         f"times one count issued for each point, policy_count over "
                         f"cohort_frac_init where that share is above 0, to 1e-12; it is "
                         f"not on line {bad}")
    out = table.assign(point_id=keys["point_id"], lag=keys["lag"],
                       reinst_pipeline_init=counted, reinst_pipeline_frac_init=issued)
    return out.set_index(["point_id", "lag"]).sort_index()


def reinst_pipeline_count():
    """The number of lags *reinst_pipeline_sec.csv* holds for each point: int64 [point].

    Element ``i`` is the count of the table's point at position ``i``, 0 where the file
    holds none, read from :func:`reinst_pipeline`, which checks the file first.
    ``Projection.proj_len`` asks it, with :func:`reinst_pipeline_last`, whether a
    reinstatement point in force holds exactly the lags it reads.  At stage ``E`` it was a
    Series by ``point_id``; it is a vector here, read at the point's position, as every
    vector is.
    """
    held = reinst_pipeline().groupby(level="point_id").size()
    held = held.reindex(model_point_table().index, fill_value=0)
    return held.to_numpy(dtype="int64")


def reinst_pipeline_last():
    """The last lag *reinst_pipeline_sec.csv* holds for each point: int64 [point].

    Element ``i`` is the last lag of the table's point at position ``i``, 0 where the file
    holds none, read from :func:`reinst_pipeline`, which checks the file first and refuses
    a lag below 1 or held twice.  So a point whose last lag equals its count holds lags 1
    to that count, one each, which is what ``Projection.proj_len`` asks.
    """
    lags = reinst_pipeline().reset_index().groupby("point_id")["lag"].max()
    lags = lags.reindex(model_point_table().index, fill_value=0)
    return lags.to_numpy(dtype="int64")


def reinst_pipeline_max():
    """The most lags any one point holds in *reinst_pipeline_sec.csv*, 0 if none: an int.

    Read from :func:`reinst_pipeline`, which checks the file first: the pipeline's check,
    which :func:`reinst_pipeline_init` and :func:`reinst_pipeline_frac_init` ask first,
    and one less than their width, so that a lag is its own column.  It counts rows, not
    lags: a point ``Projection.proj_len`` projects holds lags 1 to its count, so its every
    lag is a column, and a row at a lag past the widest count belongs to a point holding a
    gap, which ``proj_len`` refuses before any of its lags is read.  So the width is
    bounded by the file's length, not by the largest lag a row may name.  6 on the shipped
    pipeline, ``Projection.reinst_lag_m``, which ``Data`` cannot read; at most
    ``Projection.reinst_window_m``, 36, the most a lag of a point ``proj_len`` projects
    can be.
    """
    held = reinst_pipeline().groupby(level="point_id").size()
    return int(held.max()) if len(held) else 0


def reinst_pipeline_init():
    """The 復活 pipeline at the valuation instant, counted, by point and lag: float64
    [point, lag].

    Row ``i`` is the table's point at position ``i`` and column ``k`` its lag ``k`` of
    *reinst_pipeline_sec.csv*, the column ``reinst_pipeline_init``, the lapses counted as
    the policies are, so that the lag is the index: :func:`reinst_pipeline_max` plus one
    wide, 7 on the shipped pipeline.  NaN in column 0, which is no lag, and wherever the
    point holds no row, a point without the module among them, padding that
    ``Projection.reinst_pipeline_init`` never reads: it asks ``Projection.proj_len``
    first, which refuses a reinstatement point whose lags are not 1 to its count, one
    each, and then refuses a lag below 1 or past the point's last.  A row at a lag past the
    width belongs to such a point and is left out.  The width is the file's, not
    ``Projection.reinst_lag_m``, which ``Data`` cannot read, so a model run at another lag
    reads a pipeline written for it.  Asks :func:`reinst_pipeline_max` first, which checks
    the file.  :func:`reinst_pipeline_frac_init` is the same lives per policy issued, in an
    array of the same shape.
    """
    n = reinst_pipeline_max()
    table = model_point_table()
    pipeline = reinst_pipeline().reset_index()
    rows = table.index.get_indexer(pipeline["point_id"])
    lags = pipeline["lag"].to_numpy(dtype="int64")
    held = lags <= n
    out = np.full((len(table), n + 1), np.nan)                       # noqa: F821
    out[rows[held], lags[held]] = pipeline["reinst_pipeline_init"].to_numpy(
        dtype="float64")[held]
    return out


def reinst_pipeline_frac_init():
    """The 復活 pipeline at the valuation instant per policy issued, by point and lag:
    float64 [point, lag].

    :func:`reinst_pipeline_init`'s array, of the column ``reinst_pipeline_frac_init``: the
    same lapses as a share of the issued cohort, which ``Projection.cohort_reinst_frac``
    reads through ``Projection.reinst_pipeline_frac_init``.  The same shape and the same
    padding, NaN at lag 0 and where the point holds no row, which no reader reads, the
    same checks before a read.  Asks :func:`reinst_pipeline_max` first, which checks the
    file.
    """
    n = reinst_pipeline_max()
    table = model_point_table()
    pipeline = reinst_pipeline().reset_index()
    rows = table.index.get_indexer(pipeline["point_id"])
    lags = pipeline["lag"].to_numpy(dtype="int64")
    held = lags <= n
    out = np.full((len(table), n + 1), np.nan)                       # noqa: F821
    out[rows[held], lags[held]] = pipeline["reinst_pipeline_frac_init"].to_numpy(
        dtype="float64")[held]
    return out


def mort_table():
    """The 死亡保険用 table rates by sex and attained age, from *mort_table.csv*.

    :mod:`~.IncomeTerm_JP_S`'s reader, unchanged; :func:`mort_age_first` checks the table.
    A **[std]** construction anchored on the individual 生保標準生命表2018（死亡保険用）rates the
    technical notes quote, read as the *table* rate: the best-estimate factor and the rate
    class factor are applied in ``Projection.mort_rate``.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def lapse_table():
    """The annual ordinary lapse rates by policy year, from *lapse_table.csv*.

    The key column ``policy_year`` is the **contractual, 1-based** label, read at
    ``Projection.policy_year(t)`` on the policy clock; the rate is the **annual** one the
    table is quoted in.  :mod:`~.IncomeTerm_JP_S`'s reader, unchanged;
    :func:`lapse_last_year` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="policy_year")     # noqa: F821


def rate_class_table():
    """The rate class mortality factors and mix weights, from *rate_class_table.csv*.

    Indexed by the ASCII ``rate_class`` code.  :mod:`~.IncomeTerm_JP_S`'s reader,
    unchanged; :func:`class_factors` checks the table.  Four classes, 非喫煙者優良体,
    非喫煙者標準体, 喫煙者優良体 and 喫煙者標準体, every factor **[std]**, with the illustrative
    mix that normalizes them to a mean of 1.000.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / rate_class_file, index_col="rate_class")       # noqa: F821


def class_factors():
    """The mortality factor of each rate class, a Series by code, the table checked first.

    The rate class table's check: :func:`class_factor_array`, which
    ``Projection.class_factor`` reads the point's class from, and
    :func:`class_factor_norm_resid`, which ``Projection.check_class_factor_norm_resid``
    returns, ask it before they read the table, so a table it cannot read is refused before
    any value of it is; the label accessor ``Projection.rate_class`` reads its codes.  The
    rules, each over the whole table, the first that fails raising ``ValueError`` and
    naming the lines, the header line 1, or the codes:

    1. each ``rate_class`` is one of the composite's four codes, the codes the model point
       table holds;
    2. each of the four appears exactly once, the factor a point of its class reads;
    3. each ``class_factor`` is a number, zero or more, a multiplier of the table rate;
    4. each ``mix_weight`` is a number, zero or more, and they sum to more than 0, the
       divisor of the normalization ``check_class_factor_norm`` asserts.
    """
    name = rate_class_file                                           # noqa: F821
    tbl = rate_class_table().reset_index()
    lines = tbl.index + 2
    codes = ("nonsmoker_preferred", "nonsmoker_standard", "smoker_preferred",
             "smoker_standard")
    bad = lines[(~tbl["rate_class"].isin(codes)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: rate_class must be {' or '.join(codes)}; it is not on "
                         f"line {bad}")
    faults = []
    for code in codes:
        at = (tbl["rate_class"] == code).to_numpy()
        if at.sum() != 1:
            faults.append(f"{code} on {int(at.sum())}"
                          + (f", lines {lines[at].tolist()}" if at.sum() else " lines"))
    if faults:
        raise ValueError(f"{name}: each rate_class must have exactly one row; "
                         + "; ".join(faults))
    values = {}
    for column in ("class_factor", "mix_weight"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, zero or more; it is not "
                             f"on line {bad}")
        values[column] = v
    if not values["mix_weight"].sum() > 0:
        raise ValueError(f"{name}: the mix weights must sum to more than 0, the divisor of "
                         f"the normalization; they sum to "
                         f"{float(values['mix_weight'].sum())}")
    return pd.Series(values["class_factor"].to_numpy(),               # noqa: F821
                     index=tbl["rate_class"].to_numpy())


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_base`` asks it, and :func:`mort_age_last`, before it reads the
    table, and :func:`mort_table_array` is sized from the two, so a table it cannot read is
    refused before any value of it is.  The rules, each over the whole table, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53``
       in size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age,
       none below 0: the projection reads a rate at each attained age a policy reaches in
       cover.  Every fault is named in one message: an age below 0 and an age a sex repeats
       each with its lines, and each span of ages a sex lacks, found from the ages it
       holds, so that a stray age far past the others is named at once;
    4. each ``mort_rate`` is a number from 0 to 1, a probability, read by the cap.
    """
    name = mort_table_file                                           # noqa: F821
    tbl = mort_table().reset_index()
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
        spans, expected = [], first
        for a in sorted(set(run.tolist())):
            if a > expected:
                spans.append([expected, a - 1])
            expected = a + 1
        if expected <= last:
            spans.append([expected, last])
        for low, high in spans:
            faults.append(f"no line holds sex {s}, "
                          + (f"ages {low} to {high}" if high > low else f"age {low}"))
    if faults:
        raise ValueError(f"{name}: the ages of each sex must run from {first} to {last}, "
                         f"the table's first and last, one row an age, none below 0; "
                         + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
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


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate`` asks it before it reads the table, and reads every later
    policy year at it, :mod:`~.IncomeTerm_JP_S`'s ``tbl.index.max()``, and
    :func:`lapse_table_array` is sized from it.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1: each policy year is a whole
    number, read by its value, below ``2**53`` in size; the years run from 1, one row a
    year, without a gap or a repeat, since each policy year from the first is read, every
    fault named in one message, a year below 1 and a repeated one each with its lines, and
    each span the table lacks, found from the years it holds; and each ``lapse_rate`` is a
    number from 0 to 1, a probability: past 1 the monthly rate has no real value, which
    :mod:`~.IncomeTerm_JP_S` meets as a complex count a month later.
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table().reset_index()
    lines = tbl.index + 2
    years = pd.to_numeric(tbl["policy_year"], errors="coerce")       # noqa: F821
    bad = lines[(~(years % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: policy_year must be a whole number; it is not on line "
                         f"{bad}")
    bad = lines[(~(years.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: policy_year must be below 2**53 in size; it is not on "
                         f"line {bad}")
    keys = years.astype("int64")
    faults = []
    for y in sorted(set(keys[keys < 1])):
        faults.append(f"policy_year {y}, below 1, is on lines "
                      f"{lines[(keys == y).to_numpy()].tolist()}")
    for y in sorted(set(keys[keys.duplicated() & (keys >= 1)])):
        faults.append(f"policy_year {y} repeats on lines "
                      f"{lines[(keys == y).to_numpy()].tolist()}")
    held = sorted(set(keys[keys >= 1]))
    spans, expected = [], 1
    for y in held:
        if y > expected:
            spans.append([expected, y - 1])
        expected = y + 1
    for low, high in spans:
        faults.append("no line holds " + (f"policy years {low} to {high}" if high > low
                                          else f"policy_year {low}"))
    if faults:
        raise ValueError(f"{name}: the policy years must run from 1, one row a year, "
                         f"without a gap or a repeat; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return int(held[-1])


def point_id():
    """The ``point_id`` of every model point, in table order: int64 [point].

    ``Projection`` is indexed by position, ``idx``, so this is how a projection names its
    point: ``Projection.point_id()`` is the element at ``idx``, and every refusal quotes
    it.  Read by value, so that a label written ``3.0`` is 3, and refused when it is first
    read, naming every label at fault, where one is not a whole number, text and a blank
    among them, or is ``2**53`` or more in size: the labels are the table's keys, which
    the companions' ``point_id`` names.  A projection that names no point reads no label,
    and runs.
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


def issue_age():
    """The 契約年齢 of every model point: int64 [point].

    Read as :mod:`~.IncomeTerm_JP_S` reads it, ``int`` of the number, which truncates a
    fraction; :func:`model_point_table` has refused one that is not a finite number below
    ``2**53`` in size.
    """
    ages = pd.to_numeric(model_point_table()["issue_age"])           # noqa: F821
    return ages.to_numpy(dtype="int64")


def expiry_age():
    """The attained age each model point's cover ends at: int64 [point].

    :func:`model_point_table` has refused one that is not a whole number below ``2**53``
    in size, so an age written ``65.0`` is the int 65.
    """
    ages = pd.to_numeric(model_point_table()["expiry_age"])          # noqa: F821
    return ages.to_numpy(dtype="int64")


def sex_code():
    """The row of the mortality table each model point's sex selects: int64 [point], 0
    for M and 1 for F.

    The key :mod:`~.IncomeTerm_JP_S` reads *mort_table.csv* by, numbered as
    :func:`mort_table_array` numbers the two sexes.  :func:`model_point_table` has refused
    any other sex, so every point has one of the two, and each sex is a whole run of the
    mortality table's ages, which :func:`mort_age_first` checks.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def rate_class_code():
    """The element of the class factors each model point's rate class selects: int64
    [point], 0 to 3.

    The key :mod:`~.IncomeTerm_JP_S` reads *rate_class_table.csv* by, numbered as
    :func:`class_factor_array` numbers the classes, in the composite's order:
    ``nonsmoker_preferred`` 0, ``nonsmoker_standard`` 1, ``smoker_preferred`` 2 and
    ``smoker_standard`` 3.  :func:`model_point_table` has refused any other class, and
    :func:`class_factors` holds the table to one row of each.
    """
    classes = model_point_table()["rate_class"].tolist()
    codes = ("nonsmoker_preferred", "nonsmoker_standard", "smoker_preferred",
             "smoker_standard")
    out = np.zeros(len(classes), dtype="int64")                      # noqa: F821
    for i in range(len(classes)):
        out[i] = codes.index(classes[i])
    return out


def guar_m():
    """The 最低支払保証期間 of every model point, in months: int64 [point].

    :func:`model_point_table` has held each to the contract's menu, 24 or 60.
    """
    months = pd.to_numeric(model_point_table()["guar_m"])            # noqa: F821
    return months.to_numpy(dtype="int64")


def annuity_mth():
    """The 年金月額 of every model point, JPY a month: float64 [point].

    :func:`model_point_table` has held each to a whole number of ¥10,000 steps from
    ¥50,000.
    """
    amounts = pd.to_numeric(model_point_table()["annuity_mth"])      # noqa: F821
    return amounts.to_numpy(dtype="float64")


def premium_monthly():
    """The level monthly office premium of every model point, JPY: float64 [point].

    :func:`model_point_table` has held each to a whole number of yen above 0.
    """
    premiums = pd.to_numeric(model_point_table()["premium_monthly"])  # noqa: F821
    return premiums.to_numpy(dtype="float64")


def prem_mode_months():
    """Months in one premium payment period, decoded from ``premium_mode``: int64 [point].

    ``monthly`` 1, ``semiannual`` 6 and ``annual`` 12, by :mod:`~.IncomeTerm_JP_S`'s dict
    literal; :func:`model_point_table` has refused any other mode, naming the point.
    """
    modes = model_point_table()["premium_mode"].tolist()
    out = np.zeros(len(modes), dtype="int64")                        # noqa: F821
    for i in range(len(modes)):
        out[i] = {"monthly": 1, "semiannual": 6, "annual": 12}[modes[i]]
    return out


def commutation():
    """Whether each model point settles its claims by a 一括受取 lump sum: int64 [point],
    1 or 0.

    The number :func:`model_point_table` has held to 0 or 1, as an int: ``bool`` of it is
    :mod:`~.IncomeTerm_JP_S`'s reading of the column.
    """
    return model_point_table()["commutation"].to_numpy(dtype="int64")


def living_needs():
    """Whether each model point has the リビング・ニーズ特約 module on: int64 [point], 1 or
    0, read as :func:`commutation` is."""
    return model_point_table()["living_needs"].to_numpy(dtype="int64")


def wop():
    """Whether each model point has the 保険料払込免除 module on: int64 [point], 1 or 0,
    read as :func:`commutation` is."""
    return model_point_table()["wop"].to_numpy(dtype="int64")


def reinstatement():
    """Whether each model point has the 復活 module on: int64 [point], 1 or 0, read as
    :func:`commutation` is."""
    return model_point_table()["reinstatement"].to_numpy(dtype="int64")


def policy_count():
    """The ``policy_count`` of every model point: float64 [point].

    :func:`model_point_table` has checked it: a number, zero or more.
    """
    return pd.to_numeric(model_point_table()["policy_count"]).to_numpy(  # noqa: F821
        dtype="float64")


def duration_mth():
    """The ``duration_mth`` of every model point, in whole months: int64 [point].

    :func:`model_point_table` has checked that each is whole and below ``2**53`` in size,
    so a duration written as ``130.0`` is the int 130.
    """
    months = pd.to_numeric(model_point_table()["duration_mth"])      # noqa: F821
    return months.to_numpy(dtype="int64")


def annuities_expiry_init():
    """The streams in payment at the valuation date that end at the expiry date: float64
    [point].

    History, a count of streams, which :func:`model_point_table` holds to a number, zero
    or more, and to 0 where none can be paying to the expiry date.
    """
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["annuities_expiry_init"]).to_numpy(dtype="float64")


def wop_waived_frac_init():
    """The share of the policies in force whose premium is waived at the valuation date:
    float64 [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["wop_waived_frac_init"]).to_numpy(dtype="float64")


def cohort_frac_init():
    """The share of the issued cohort in cover at the valuation date: float64 [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["cohort_frac_init"]).to_numpy(dtype="float64")


def annuities_guar_width():
    """One more than the largest ``j`` *annuities_guar_sec.csv* holds, 1 if none: an int.

    Read from :func:`annuities_guar`, which checks the file first: the streams' check,
    which :func:`annuities_guar_init` asks first, and its width, so that a ``j`` is its
    own column.  Every ``j`` a point reads, from ``Projection.annuities_guar_first`` to
    ``Projection.annuities_guar_last``, is a row of the file, which :func:`annuities_guar`
    holds whole by point (its rule 9), and every row's ``j`` is below its point's
    guarantee, ``guar_m``, 24 or 60 months: so the width holds every ``j`` read, and is at
    most 60.  60 on the shipped streams, the reinstatement point past expiry holding ``j``
    2 to 59.
    """
    js = annuities_guar().index.get_level_values("j")
    return int(js.max()) + 1 if len(js) else 1


def annuities_guar_init():
    """The streams in payment past expiry at the valuation instant, by point and ``j``:
    float64 [point, j].

    Row ``i`` is the table's point at position ``i`` and column ``j`` its stream ``j`` of
    *annuities_guar_sec.csv*, the column ``annuities_guar_init``, so that ``j`` is the
    index: :func:`annuities_guar_width` wide, 60 on the shipped streams.  NaN in column 0,
    which is no stream, and wherever the point holds no row, padding that
    ``Projection.annuities_guar_init`` never reads: it refuses a ``j`` outside
    ``Projection.annuities_guar_first`` to ``Projection.annuities_guar_last``, each of
    which is a row.  Asks :func:`annuities_guar_width` first, which checks the file.
    """
    n = annuities_guar_width()
    table = model_point_table()
    streams = annuities_guar().reset_index()
    rows = table.index.get_indexer(streams["point_id"])
    js = streams["j"].to_numpy(dtype="int64")
    out = np.full((len(table), n), np.nan)                           # noqa: F821
    out[rows, js] = streams["annuities_guar_init"].to_numpy(dtype="float64")
    return out


def mort_table_array():
    """The table mortality rates by sex and attained age, from *mort_table.csv*: float64
    [sex, age].

    Row ``s`` is a sex, M 0 and F 1, as :func:`sex_code` numbers each point's, and column
    ``a - first`` the attained age ``a``, ``first`` being :func:`mort_age_first`, 20 as
    shipped: the table's ages alone, from the first to :func:`mort_age_last`, 70 wide as
    shipped.  ``basiclife.BasicTerm_SC``'s ``mort_table_array`` pads its table from age 0,
    so that the index is the age; padded so, a table moved whole to far ages, which every
    frame refuses by name, would be as wide as its last age when this cell is asked alone,
    16 TiB at ``2**40`` (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
    ``Projection.mort_rate_base`` reads it at the age less the first, refusing an age
    outside the table before it reads, naming the point.  Asks :func:`mort_age_first`
    first, which checks the table: each sex runs over every age from the first to the last,
    one row an age, so no cell is padding, and each rate is a number from 0 to 1.
    """
    first = mort_age_first()
    last = mort_age_last()
    tbl = mort_table().reset_index()
    ages = pd.to_numeric(tbl["age"]).to_numpy(dtype="int64")         # noqa: F821
    rates = pd.to_numeric(tbl["mort_rate"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.full((2, last - first + 1), np.nan)                     # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), ages[i] - first] = rates[i]
    return out


def lapse_table_array():
    """The annual lapse rate by policy year, from *lapse_table.csv*: float64 [policy
    year].

    Element ``y`` is the rate of policy year ``y``, from 1 to :func:`lapse_last_year`,
    which checks the table first: the years run from 1 without a gap.  Element 0, no
    policy year, holds NaN, which no formula reads: ``Projection.lapse_rate`` reads a policy
    year of cover, 1 or more, at most the last, which it reads every later year at, as
    :mod:`~.IncomeTerm_JP_S` does.
    """
    last = lapse_last_year()
    tbl = lapse_table().reset_index()
    years = pd.to_numeric(tbl["policy_year"]).to_numpy(dtype="int64")  # noqa: F821
    rates = pd.to_numeric(tbl["lapse_rate"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full(last + 1, np.nan)                                  # noqa: F821
    out[years] = rates
    return out


def class_factor_array():
    """The mortality factor of each rate class, by its code: float64 [class].

    Element ``c`` is the factor of class ``c``, numbered as :func:`rate_class_code`
    numbers a point's, ``nonsmoker_preferred`` 0 to ``smoker_standard`` 3, read from
    :func:`class_factors`, which checks the table first: each of the four classes has one
    row, so no element is padding, and each factor is a number, zero or more.
    ``Projection.class_factor`` reads the point's class from it.
    """
    factors = class_factors()
    codes = ("nonsmoker_preferred", "nonsmoker_standard", "smoker_preferred",
             "smoker_standard")
    out = np.zeros(len(codes), dtype="float64")                      # noqa: F821
    for i in range(len(codes)):
        out[i] = factors[codes[i]]
    return out


def class_factor_norm_resid():
    """The rate-class normalization residual: the mix-weighted mean of the four class
    factors, less 1, a float.

    :mod:`~.IncomeTerm_JP_S`'s ``check_class_factor_norm_resid``, the same pandas sums of
    the same columns in the same order, so it is the same float: computed here, once, where
    ``Projection.check_class_factor_norm_resid`` returns it, since a compiled projection
    cell runs no pandas.  Asks :func:`class_factors` first, which checks the table, so that
    the weights sum to more than 0, the divisor.
    """
    class_factors()
    tbl = rate_class_table()
    return float((tbl["class_factor"] * tbl["mix_weight"]).sum()
                 / tbl["mix_weight"].sum() - 1.0)


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

annuities_guar_file = "annuities_guar_sec.csv"

reinst_pipeline_file = "reinst_pipeline_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

rate_class_file = "rate_class_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
