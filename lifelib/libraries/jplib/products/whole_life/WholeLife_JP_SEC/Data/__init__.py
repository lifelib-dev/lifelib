# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The four input CSVs are read here, **once per model**, and referenced from
:mod:`~.WholeLife_JP_SEC.Projection` as ``data``. :mod:`~.WholeLife_JP_SEC.Projection`
is parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized
Space reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/whole_life/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so
a diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``WholeLife_JP_SEC`` folder without its parent's CSVs produces a model that reads and
then fails on first evaluation.

**Two of the tables are WholeLife_JP_S's.** The mortality table and the lapse table are
the files :mod:`~.WholeLife_JP_S` reads, read here in place by :mod:`~.WholeLife_JP_S`'s
own readers: one copy of each table serves both models, so an edit to one reaches both.
The model point table, ``model_point_table_sec.csv``, and the APL cohorts,
``apl_cohort_sec.csv``, are this model's own; the first sits beside
:mod:`~.WholeLife_JP_S`'s ``model_point_table.csv``, which this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

======================  ==========================  ==============================
Reference               Cells                       File
======================  ==========================  ==============================
model_point_file        model_point_table()         model_point_table_sec.csv
apl_cohort_file         apl_cohort()                apl_cohort_sec.csv
mort_table_file         mort_table()                mort_table.csv
lapse_table_file        lapse_table()               lapse_table.csv
======================  ==========================  ==============================

**The model point table is checked as it is read.** Eight of its columns are the
in-force interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``;
the basis fixed at issue, ``i_cv``, ``acq_dedn_rate`` and ``i_std``, which
:mod:`~.WholeLife_JP_S` holds as References; and the opening state of a point in force,
``loan_pp_prev_anniv_init``, ``loan_pp_init`` and ``pua_sum_assured_init``.
:func:`model_point_table` refuses a table that lacks one, repeats a ``point_id``, holds a
count, a duration, a basis or a state no policy can have, or a policy to be issued more
than ``future_horizon_mth`` months after the valuation date, 120 as shipped. It refuses,
too, what :mod:`~.WholeLife_JP_S` projects without a word or meets only when a projection
reaches it: a flag that is not True or False, since ``bool`` of a blank is True; a code
that names no sex or dividend basis; a premium term or a sum assured the contract does not
write (``product-spec.md``, [S5]); a rate outside its range, among them a blank or
negative ``mort_adj``, a blank or negative ``lapse_spike``, and a ``default_rate`` past 1;
and a 契約者貸付 drawn before a 払済保険 conversion, which :mod:`~.WholeLife_JP_S` nets
twice. The checks run in turn, and the first that fails raises, naming the missing column
or every point that fails it.

**The APL cohorts are checked as they are read.** :func:`apl_cohort` refuses a companion
row for a point the table lacks or that does not elect the APL, at an entry anniversary
the point had not reached before the valuation month, twice for one point and
anniversary, or with a count or a balance that is not a number, zero or more. Which
anniversaries a point holds is a rule of the product, since the last a premium is due is
``Projection.prem_end``, so ``Projection.proj_len`` checks it, from
:func:`apl_cohort_count` and :func:`apl_cohort_last`.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat or leave a gap
the projection would read, each gap found from the keys held, so that a stray key far past
the others is named at once. A value that is blank, text, infinite or outside its range is
refused, naming the file, the column and its lines, whether or not a point reads it:
``Projection.mort_rate`` caps the annual rate with ``min``, its bound second, so a NaN
would stay NaN, but an infinity is a number, which the cap reads as 1. The check of each
table is in the cell a projection asks before it reads the table, and the one its array
and its extents are sized from: :func:`mort_age_first`, beside :func:`mort_age_last`, for
the mortality table, and :func:`lapse_last_year` for the lapse table. A read beyond the
mortality table's ages is refused by the one ``Projection`` cell that reads it, naming the
point, where :mod:`~.WholeLife_JP_S`'s lookup raised ``KeyError``.

**The vectors.** The readers return what the files hold, and no
:mod:`~.WholeLife_JP_SEC.Projection` cell but ``model_point``, a reporting cell, and the
label accessors that read through it, reads them. The others read the arrays below
instead, one element at a time, a model point's attribute being the element at its
position, ``data.issue_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or float64,
which compiles to a typed memoryview, never one of bools, objects or text, and each count,
extent or width is an int.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.WholeLife_JP_S` reads each value: the sex into the row of the mortality
table it selects, M 0 and F 1; the participation basis into a flag, 1 for ``five_year``;
and each module flag into an int. A column that may be blank is a value beside a 0/1 flag:
the 払済保険金額, 0.0 where blank, beside the flag ``Projection.pua_held`` reads. And each
table keyed by more than a number becomes an integer-indexed array: the mortality table,
keyed by sex and age, is tabled by sex and held from its first age, so that the index is
the attained age less the first, each sex's terminal age an element of
:func:`mort_age_last`; the lapse table is a vector by policy year; and the APL cohorts,
keyed by point and entry anniversary, are tabled by point and ``s``, each of their three
columns in an array of one shape:

==============================  =======  =============  ====================================
Cells                           dtype    Shape          From
==============================  =======  =============  ====================================
point_id()                      int64    [point]        the table's index
sex_code()                      int64    [point]        ``sex``: 0 for M, 1 for F
issue_age()                     int64    [point]        ``issue_age``
sum_assured()                   float64  [point]        ``sum_assured``
prem_term()                     int64    [point]        ``prem_term``
premium_annual()                float64  [point]        ``premium_annual``
low_cv()                        int64    [point]        ``low_cv``, 0/1
low_cv_rate()                   float64  [point]        ``low_cv_rate``
apl_elected()                   int64    [point]        ``apl_elected``, 0/1
default_rate()                  float64  [point]        ``default_rate``
pol_loan_util()                 float64  [point]        ``pol_loan_util``
pol_loan_year()                 int64    [point]        ``pol_loan_year``
is_five_year()                  int64    [point]        ``dividend_type``: 1 for
                                                        ``five_year``, 0 for ``none``
lapse_spike()                   float64  [point]        ``lapse_spike``
dyn_lapse()                     int64    [point]        ``dyn_lapse``, 0/1
mort_adj()                      float64  [point]        ``mort_adj``
pua_year()                      int64    [point]        ``pua_year``
policy_count()                  float64  [point]        ``policy_count``
duration_mth()                  int64    [point]        ``duration_mth``
i_cv()                          float64  [point]        ``i_cv``
acq_dedn_rate()                 float64  [point]        ``acq_dedn_rate``
i_std()                         float64  [point]        ``i_std``
loan_pp_prev_anniv_init()       float64  [point]        ``loan_pp_prev_anniv_init``
loan_pp_init()                  float64  [point]        ``loan_pp_init``
pua_sum_assured_init()          float64  [point]        ``pua_sum_assured_init``, 0.0 where
                                                        blank
has_pua_sum_assured_init()      int64    [point]        ``pua_sum_assured_init``: 1 where
                                                        given, 0 where blank
apl_cohort_count()              int64    [point]        *apl_cohort_sec.csv*
apl_cohort_last()               int64    [point]        *apl_cohort_sec.csv*
apl_cohort_max()                int      scalar         *apl_cohort_sec.csv*, checked
pols_apl_init()                 float64  [point, s]     *apl_cohort_sec.csv*
loan_apl_pp_prev_anniv_init()   float64  [point, s]     *apl_cohort_sec.csv*
loan_apl_pp_init()              float64  [point, s]     *apl_cohort_sec.csv*
mort_age_first()                int      scalar         *mort_table.csv*, checked
mort_age_last()                 int64    [sex]          *mort_table.csv*
mort_table_array()              float64  [sex, age]     *mort_table.csv*
lapse_last_year()               int      scalar         *lapse_table.csv*, checked
lapse_table_array()             float64  [policy year]  *lapse_table.csv*
==============================  =======  =============  ====================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.WholeLife_JP_SEC.Projection`. The compiler types an array cell as a memoryview only
once it has seen that every use of it, in either Space, is an element read: one ``len()``,
slice, loop over it or numpy call on it anywhere, and the cell compiles as a Python object.
So an array derived here reads the table's column, never another cell's array, and a width
comes from a table or a count cell.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53`` in
size, when :func:`point_id` is first read, as a refusal reads it; and an issue age, a
premium term, a conversion or loan year or a duration that is not below ``2**53`` in size,
by :func:`model_point_table` itself, which numpy would otherwise cast to the least int64
without a word. A fraction of an issue age, a premium term or a year truncates, as
:mod:`~.WholeLife_JP_S`'s ``int`` truncates it.

.. rubric:: The mortality table is a construction, and the reason is the licence

``mort_table.csv`` is :mod:`~.WholeLife_JP_S`'s **[std] construction**, the canonical
jplib proxy for 生保標準生命表2018（死亡保険用）, anchored on rates read from the published
table [REG-R18] and log-linear between them, because the publisher's terms prohibit
reproducing the table itself [REG-R21]; :mod:`~.WholeLife_JP_S`'s ``Data`` docstring
gives the construction. To swap in a company basis, replace ``mort_table.csv`` with a
same-schema file, or point ``mort_table_file`` at a different name, and clear the cache;
the change reaches :mod:`~.WholeLife_JP_S` too, which reads the same file. A compiled model
clears no cache, so there the name is set on a package just imported, before anything is
read.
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

    Indexed by ``point_id``.  Eight columns are the in-force interface: ``policy_count``,
    the paying cohort, and ``duration_mth``, the completed policy months at the valuation
    date, as in ``basiclife.BasicTerm_SE``; ``i_cv``, ``acq_dedn_rate`` and ``i_std``, the
    basis fixed at issue; and the three of a point's opening state.  The rest are
    :mod:`~.WholeLife_JP_S`'s, but ``pols_if_init``, which ``policy_count`` replaces, and
    ``row_kind``, ``source_policy_id`` and ``source_mth``, which record where the generator
    took each shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` among them;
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
    6. each of ``low_cv``, ``apl_elected`` and ``dyn_lapse`` is True or False, 1 or 0.
       :mod:`~.WholeLife_JP_S` reads each with ``bool``, and ``bool`` of a blank, NaN, is
       True, and of any text, ``"False"`` among it, True too, so one bad cell would switch
       a module on without a word;
    7. ``sex`` is M or F, and ``dividend_type`` none or five_year;
    8. ``issue_age``, ``prem_term``, ``pua_year`` and ``pol_loan_year`` are finite numbers
       below ``2**53`` in size, which :mod:`~.WholeLife_JP_S` reads with ``int``;
    9. ``pua_year`` and ``pol_loan_year`` are 0 or 2 or more, the anniversary opening the
       year being ``pua_year - 1`` and ``pol_loan_year - 1``, as
       :mod:`~.WholeLife_JP_S` holds them on first read;
    10. ``sum_assured`` is a number from ¥2,000,000 to ¥50,000,000 in ¥1,000,000 units, the
        contract's band [S5], and ``premium_annual`` a number above 0;
    11. ``prem_term`` is a premium term the contract writes [S5]: 0, 終身払; 5, 10, 15 or
        20, 年満了, the last at an issue age of 75 or less; or a 歳満了 term ending at
        attained age 50, 55, 60, 65, 70, 75 or 80 and ten years or more; a five-year term
        on a sum assured of ¥10,000,000 or more;
    12. ``low_cv_rate`` is a number above 0 and at most 1, and 1 where ``low_cv`` is
        False, as :mod:`~.WholeLife_JP_S` holds it on first read;
    13. ``default_rate``, ``pol_loan_util`` and ``lapse_spike`` are numbers from 0 to 1:
        :mod:`~.WholeLife_JP_S` reads a default rate past 1 as a negative paying count, a
        negative one as off, a negative surge as lives returning, and a blank as NaN;
        ``mort_adj`` is a finite number, 0 or more;
    14. ``i_cv`` and ``i_std`` are finite numbers, 0 or more: no 算出方法書 of the
        product's took a negative rate, and at one the value can pass the sum assured, so
        that the death benefit net of a loan within the value would be floored, a state
        no contract reaches; and ``acq_dedn_rate`` is a number from 0 to 1;
    15. ``loan_pp_prev_anniv_init`` and ``loan_pp_init`` are finite numbers, 0 or more;
    16. a point not yet in force, ``duration_mth`` 0 or less, holds no 契約者貸付, and a
        point valued on an anniversary holds its two balances equal, that anniversary's
        draw being month 0's event;
    17. the 契約者貸付 is 0 at both instants on a point that draws none and before its draw
        anniversary, ``pol_loan_year - 1``, its year-opening balance 0 in the policy year
        of the draw, and its two balances equal in every later year;
    18. ``pua_sum_assured_init``, the 払済保険金額, is a finite number, 0 or more, on a point
        whose conversion was made before the valuation month, ``duration_mth`` above ``12
        (pua_year - 1)``, and blank on every other point, whose conversion, if any, is
        month 0's event or later;
    19. no 契約者貸付 is drawn before a 払済保険 conversion, ``pol_loan_year`` below
        ``pua_year``: :mod:`~.WholeLife_JP_S` converts on the value net of the loan and
        keeps the loan, netting it twice (JPLIB-SEC-PLAN.md §6.3).
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    read = ("point_id", "policy_count", "duration_mth", "i_cv", "acq_dedn_rate", "i_std",
            "loan_pp_prev_anniv_init", "loan_pp_init", "pua_sum_assured_init", "sex",
            "issue_age", "sum_assured", "prem_term", "premium_annual", "low_cv",
            "low_cv_rate", "apl_elected", "default_rate", "pol_loan_util", "pol_loan_year",
            "dividend_type", "lapse_spike", "dyn_lapse", "mort_adj", "pua_year")
    for column in read:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    table = table.set_index("point_id")
    repeated = table.index[table.index.duplicated()].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")

    def number(column):
        return pd.to_numeric(table[column], errors="coerce")         # noqa: F821

    def refuse(bad, what):
        points = table.index[bad].tolist()
        if points:
            raise ValueError(f"{name}: {what}; it is not at point_id {points}")

    count = number("policy_count")
    refuse(~((count >= 0) & (count < float("inf"))),
           "policy_count must be a number, zero or more")
    months = number("duration_mth")
    refuse(~(months % 1 == 0), "duration_mth must be a whole number of months")
    refuse(~(months.abs() < 2.0 ** 53), "duration_mth must be below 2**53 months")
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
    if horizon == 0:
        refuse(months < 0, "duration_mth must be 0 or more: this model takes no future "
                           "new business")
    refuse(months < -horizon,
           f"duration_mth must be -{int(horizon)} or more, a policy issued at most "
           f"{int(horizon)} months after the valuation date")
    for column in ("low_cv", "apl_elected", "dyn_lapse"):
        v = number(column)
        refuse(~((v == 0) | (v == 1)), f"{column} must be True or False, 1 or 0")
    refuse(~table["sex"].isin(("M", "F")), "sex must be M or F")
    refuse(~table["dividend_type"].isin(("none", "five_year")),
           "dividend_type must be none or five_year")
    ints = {}
    for column in ("issue_age", "prem_term", "pua_year", "pol_loan_year"):
        v = number(column)
        refuse(~((v > -float("inf")) & (v < float("inf"))),
               f"{column} must be a finite number")
        refuse(~(v.abs() < 2.0 ** 53), f"{column} must be below 2**53 in size")
        ints[column] = v.astype("int64")
    for column in ("pua_year", "pol_loan_year"):
        refuse(~((ints[column] == 0) | (ints[column] >= 2)), f"{column} must be 0 or 2 "
                                                             f"or more")
    sa = number("sum_assured")
    refuse(~((sa >= 2.0e6) & (sa <= 5.0e7) & (sa % 1.0e6 == 0)),
           "sum_assured must be a number from 2,000,000 to 50,000,000 in units of "
           "1,000,000")
    premium = number("premium_annual")
    refuse(~((premium > 0) & (premium < float("inf"))),
           "premium_annual must be a number above 0")
    x, m = ints["issue_age"], ints["prem_term"]
    written = ((m == 0) | m.isin((5, 10, 15)) | ((m == 20) & (x <= 75))
               | ((x + m).isin((50, 55, 60, 65, 70, 75, 80)) & (m >= 10)))
    refuse(~written | ((m == 5) & ~(sa >= 1.0e7)),
           "prem_term must be a premium term the contract writes: 0, 5, 10, 15, 20 to "
           "an issue age of 75, or ten years or more to 50, 55, 60, 65, 70, 75 or 80, "
           "and 5 on a sum assured of 10,000,000 or more")
    low = number("low_cv") == 1
    k = number("low_cv_rate")
    refuse(~((k > 0) & (k <= 1)), "low_cv_rate must be a number above 0 and at most 1")
    refuse(~low & ~(k == 1), "low_cv_rate must be 1 where low_cv is False")
    for column in ("default_rate", "pol_loan_util", "lapse_spike"):
        v = number(column)
        refuse(~((v >= 0) & (v <= 1)), f"{column} must be a number from 0 to 1")
    v = number("mort_adj")
    refuse(~((v >= 0) & (v < float("inf"))), "mort_adj must be a finite number, 0 or more")
    for column in ("i_cv", "i_std"):
        v = number(column)
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
    v = number("acq_dedn_rate")
    refuse(~((v >= 0) & (v <= 1)), "acq_dedn_rate must be a number from 0 to 1")
    prev, init = number("loan_pp_prev_anniv_init"), number("loan_pp_init")
    for column, v in (("loan_pp_prev_anniv_init", prev), ("loan_pp_init", init)):
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
    refuse((months <= 0) & ~((prev == 0) & (init == 0)),
           "loan_pp_prev_anniv_init and loan_pp_init must be 0 on a policy not yet in "
           "force, duration_mth 0 or less")
    refuse((months > 0) & (months % 12 == 0) & ~(prev == init),
           "loan_pp_prev_anniv_init and loan_pp_init must be equal on a point valued on "
           "an anniversary, whose draw there is month 0's event")
    loan_year = ints["pol_loan_year"]
    draws = (number("pol_loan_util") > 0) & (loan_year > 0)
    drawn = 12 * (loan_year - 1)
    refuse((~draws | (months <= drawn)) & ~((prev == 0) & (init == 0)),
           "the 契約者貸付 must be 0 at both instants on a point that draws none and up "
           "to its draw anniversary, 12 (pol_loan_year - 1)")
    refuse(draws & (months > drawn) & (months < drawn + 12) & ~(prev == 0),
           "loan_pp_prev_anniv_init must be 0 in the policy year of the draw")
    refuse(draws & (months >= drawn + 12) & ~(prev == init),
           "loan_pp_prev_anniv_init and loan_pp_init must be equal after the policy "
           "year of the draw")
    pua = ints["pua_year"]
    held = (pua > 0) & (months > 12 * (pua - 1))
    paid_up = number("pua_sum_assured_init")
    refuse(held & ~((paid_up >= 0) & (paid_up < float("inf"))),
           "pua_sum_assured_init must be a finite number, 0 or more, where the conversion "
           "was made before the valuation month, duration_mth above 12 (pua_year - 1)")
    refuse(~held & table["pua_sum_assured_init"].notna(),
           "pua_sum_assured_init must be blank where no conversion was made before the "
           "valuation month")
    refuse(draws & (pua > 0) & (loan_year < pua),
           "a 契約者貸付 must not be drawn before a 払済保険 conversion, pol_loan_year "
           "below pua_year: the conversion buys on the value net of the loan, which then "
           "stays")
    return table


def apl_cohort():
    """The APL cohorts of each point in force, from *apl_cohort_sec.csv*, checked.

    Indexed by ``point_id`` and ``s``, both read by value as ints.  One row for each
    entry anniversary ``s`` a point in force had reached before the valuation month,
    ``12 s`` below its ``duration_mth``, on a point that can hold a cohort: ``s`` is the
    anniversary a premium default moved policies into the 自動振替貸付 at, and
    ``pols_apl_init`` the count of that cohort entering month 0, 0 once it has exhausted;
    ``loan_apl_pp_prev_anniv_init`` its balance at the anniversary on or before the
    valuation date, before that anniversary's advance, and ``loan_apl_pp_init`` its balance
    entering month 0, per policy.  ``point_id`` is the only key to a point, and nothing
    else in the file names one.  Which anniversaries a point holds is a rule of the
    product, which ``Projection.proj_len`` checks.

    The checks run over the whole file at once, by 7 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column or the lines, the header line 1:

    1. the five columns are present;
    2. each of ``point_id`` and ``s`` is a whole number, below ``2**53`` in size;
    3. each ``point_id`` is a point of :func:`model_point_table` that elects the APL;
    4. no ``point_id`` and ``s`` appear together twice;
    5. ``s`` is from 0 to the last anniversary its point reached before the valuation
       month, ``12 s`` below its ``duration_mth``: no cohort enters at or after the
       valuation month, where its default is the projection's, and a point not yet in
       force holds none;
    6. ``pols_apl_init``, ``loan_apl_pp_prev_anniv_init`` and ``loan_apl_pp_init`` are
       finite numbers, zero or more;
    7. on a point valued on an anniversary the two balances are equal, that anniversary's
       advance being month 0's event.
    """
    name = apl_cohort_file                                           # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    values = ("pols_apl_init", "loan_apl_pp_prev_anniv_init", "loan_apl_pp_init")
    for column in ("point_id", "s", *values):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    keys = {}
    for column in ("point_id", "s"):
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
    elected = pd.to_numeric(model_points["apl_elected"], errors="coerce") == 1  # noqa: F821
    known = keys["point_id"].isin(model_points.index[elected])
    bad = (table.index[~known] + 2).tolist()
    if bad:
        ids = sorted(set(keys["point_id"][~known].tolist()))
        raise ValueError(f"{name}: point_id {ids} on line {bad} is no point of {points} "
                         f"that elects the APL")
    pairs = pd.MultiIndex.from_arrays([keys["point_id"], keys["s"]])  # noqa: F821
    faults = []
    for p, s in sorted(set(pairs[pairs.duplicated()])):
        lines = (table.index[(keys["point_id"] == p) & (keys["s"] == s)] + 2).tolist()
        faults.append(f"point_id {p} s {s} is on line {lines}")
    if faults:
        raise ValueError(f"{name}: each point_id and s must have one row; "
                         + "; ".join(faults))
    months = pd.to_numeric(model_points["duration_mth"], errors="coerce")  # noqa: F821
    life = months.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[~((keys["s"] >= 0) & (12 * keys["s"] < life))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: s must be from 0 to the last anniversary its point "
                         f"reached before the valuation month, 12 s below its "
                         f"duration_mth; it is not on line {bad}")
    read = {}
    for column in values:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = (table.index[~((v >= 0) & (v < float("inf")))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a finite number, zero or more; it "
                             f"is not on line {bad}")
        read[column] = v
    on_anniv = (life > 0) & (life % 12 == 0)
    apart = on_anniv & (read["loan_apl_pp_prev_anniv_init"]
                        != read["loan_apl_pp_init"]).to_numpy()
    bad = (table.index[apart] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: loan_apl_pp_prev_anniv_init and loan_apl_pp_init must "
                         f"be equal on a point valued on an anniversary, whose advance "
                         f"there is month 0's event; they are not on line {bad}")
    out = table.assign(point_id=keys["point_id"], s=keys["s"], **read)
    return out.set_index(["point_id", "s"]).sort_index()


def apl_cohort_count():
    """The number of APL cohorts *apl_cohort_sec.csv* holds for each point: int64 [point].

    Element ``i`` is the count of the table's point at position ``i``, 0 where the file
    holds none, read from :func:`apl_cohort`, which checks the file first.
    ``Projection.proj_len`` asks it, with :func:`apl_cohort_last`, whether a point holds
    exactly the cohorts it reads.  At stage ``E`` it was a Series by ``point_id``; it is a
    vector here, read at the point's position, as every vector is.
    """
    held = apl_cohort().groupby(level="point_id").size()
    held = held.reindex(model_point_table().index, fill_value=0)
    return held.to_numpy(dtype="int64")


def apl_cohort_last():
    """The last entry anniversary *apl_cohort_sec.csv* holds for each point: int64
    [point], -1 where it holds none.

    Read from :func:`apl_cohort`, which refuses an anniversary below 0 or held twice, so
    a point whose last anniversary is its count less one holds anniversaries 0 to it, one
    each, which is what ``Projection.proj_len`` asks; and each cohort reader refuses an
    ``s`` past it.
    """
    last = apl_cohort().reset_index().groupby("point_id")["s"].max()
    last = last.reindex(model_point_table().index, fill_value=-1)
    return last.to_numpy(dtype="int64")


def apl_cohort_max():
    """The most cohorts any one point holds in *apl_cohort_sec.csv*, 0 if none: an int.

    Read from :func:`apl_cohort`, which checks the file first: the cohorts' check, which
    :func:`pols_apl_init`, :func:`loan_apl_pp_prev_anniv_init` and
    :func:`loan_apl_pp_init` ask first, and their width, so that an entry anniversary
    ``s``, from 0, is its own column.  It counts rows, not anniversaries: a point
    ``Projection.proj_len`` projects holds the anniversaries 0 to its count less one, so its
    every ``s`` is a column, and a row at an ``s`` past the widest count belongs to a point
    holding a gap, which ``proj_len`` refuses before any of its cohorts is read.  So the
    width is bounded by the file's length, not by the largest ``s`` a row may name.  14 on
    the shipped cohorts; at most 99, ``Projection.prem_end`` on the longest cover the
    contract writes.
    """
    held = apl_cohort().groupby(level="point_id").size()
    return int(held.max()) if len(held) else 0


def pols_apl_init():
    """The APL cohorts' counts at the valuation instant, by point and entry anniversary:
    float64 [point, s].

    Row ``i`` is the table's point at position ``i`` and column ``s`` its cohort of entry
    anniversary ``s`` of *apl_cohort_sec.csv*, the column ``pols_apl_init``, so that ``s``
    is the index: :func:`apl_cohort_max` wide, 14 on the shipped cohorts.  NaN wherever
    the point holds no row, a point without the APL among them, padding that
    ``Projection.pols_apl_init`` never reads: it asks ``Projection.proj_len`` first, which
    refuses a point whose cohorts are not 0 to its count less one, one each, and then
    refuses an ``s`` below 0 or past the point's last, :func:`apl_cohort_last`.  A row at an
    ``s`` past the width belongs to such a point and is left out.  Asks
    :func:`apl_cohort_max` first, which checks the file.
    :func:`loan_apl_pp_prev_anniv_init` and :func:`loan_apl_pp_init` are the cohorts'
    balances, in arrays of the same shape.
    """
    n = apl_cohort_max()
    table = model_point_table()
    cohorts = apl_cohort().reset_index()
    rows = table.index.get_indexer(cohorts["point_id"])
    ss = cohorts["s"].to_numpy(dtype="int64")
    held = ss < n
    out = np.full((len(table), n), np.nan)                           # noqa: F821
    out[rows[held], ss[held]] = cohorts["pols_apl_init"].to_numpy(dtype="float64")[held]
    return out


def loan_apl_pp_prev_anniv_init():
    """The APL cohorts' balances at the anniversary on or before the valuation date, by
    point and entry anniversary: float64 [point, s].

    :func:`pols_apl_init`'s array, of the column ``loan_apl_pp_prev_anniv_init``: each
    cohort's balance before that anniversary's advance, per policy.  The same shape and the
    same padding, NaN where the point holds no row, which no reader reads, the same checks
    before a read.  Asks :func:`apl_cohort_max` first, which checks the file.
    """
    n = apl_cohort_max()
    table = model_point_table()
    cohorts = apl_cohort().reset_index()
    rows = table.index.get_indexer(cohorts["point_id"])
    ss = cohorts["s"].to_numpy(dtype="int64")
    held = ss < n
    out = np.full((len(table), n), np.nan)                           # noqa: F821
    out[rows[held], ss[held]] = cohorts["loan_apl_pp_prev_anniv_init"].to_numpy(
        dtype="float64")[held]
    return out


def loan_apl_pp_init():
    """The APL cohorts' balances entering month 0, by point and entry anniversary: float64
    [point, s].

    :func:`pols_apl_init`'s array, of the column ``loan_apl_pp_init``: each cohort's
    balance entering month 0, per policy.  The same shape and the same padding, NaN where
    the point holds no row, which no reader reads, the same checks before a read.  Asks
    :func:`apl_cohort_max` first, which checks the file.
    """
    n = apl_cohort_max()
    table = model_point_table()
    cohorts = apl_cohort().reset_index()
    rows = table.index.get_indexer(cohorts["point_id"])
    ss = cohorts["s"].to_numpy(dtype="int64")
    held = ss < n
    out = np.full((len(table), n), np.nan)                           # noqa: F821
    out[rows[held], ss[held]] = cohorts["loan_apl_pp_init"].to_numpy(
        dtype="float64")[held]
    return out


def mort_table():
    """The mortality rates by sex and attained age, from *mort_table.csv*.

    :mod:`~.WholeLife_JP_S`'s reader, unchanged; :func:`mort_age_first` checks the table.
    A **[std]** construction anchored on quoted rates of 生保標準生命表2018（死亡保険用）, not a
    copy of the published table.  The rate includes 高度障害.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file, index_col=["sex", "age"])     # noqa: F821


def lapse_table():
    """The base voluntary surrender rates by policy year, from *lapse_table.csv*.

    The key column ``policy_year`` is the **contractual, 1-based** label, read at
    ``Projection.policy_year(t)`` on the policy clock; the rate is the **annual** one.
    :mod:`~.WholeLife_JP_S`'s reader, unchanged; :func:`lapse_last_year` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="policy_year")     # noqa: F821


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` and ``Projection.omega_age`` ask it, or
    :func:`mort_age_last`, which asks it, before they read the table, and
    :func:`mort_table_array` is sized from the two, so a table it cannot read is refused
    before any value of it is.  The rules, each over the whole table, the first that fails
    raising ``ValueError`` and naming the lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53``
       in size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs from the table's first age to its own last, one row an age, none
       below 0: the projection reads a rate at each attained age a policy reaches, and the
       value construction at each age from the issue age to the terminal age.  Every fault
       is named in one message: an age below 0 and an age a sex repeats each with its
       lines, and each span of ages a sex lacks, found from the ages it holds, so that a
       stray age far past the others is named at once, or a sex the table lacks;
    4. each ``mort_rate`` is a number from 0 to 1, a probability, read by the cap;
    5. each sex gives a rate of 1 at its last age and at no other, its terminal age,
       ``omega``, where the frame ends and every life still in force dies.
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
    first = int(kept.min())
    for s in ("M", "F"):
        group = ((tbl["sex"] == s) & (ages >= 0)).to_numpy()
        run = ages[group]
        if run.empty:
            faults.append(f"no line holds sex {s}")
            continue
        for a in sorted(set(run[run.duplicated()])):
            faults.append(f"sex {s}, age {a} repeats on lines "
                          f"{lines[group & (ages == a).to_numpy()].tolist()}")
        spans, expected = [], first
        for a in sorted(set(run.tolist())):
            if a > expected:
                spans.append([expected, a - 1])
            expected = a + 1
        for low, high in spans:
            faults.append(f"no line holds sex {s}, "
                          + (f"ages {low} to {high}" if high > low else f"age {low}"))
    if faults:
        raise ValueError(f"{name}: the ages of each sex must run from {first}, the "
                         f"table's first, to its own last, one row an age, none below 0; "
                         + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    faults = []
    for s in ("M", "F"):
        group = (tbl["sex"] == s).to_numpy()
        last = int(ages[group].max())
        ones = lines[group & (rates == 1).to_numpy()].tolist()
        end = lines[group & (ages == last).to_numpy()].tolist()
        if ones != end:
            faults.append(f"sex {s} gives a rate of 1 on lines {ones}, where its last age, "
                          f"{last}, is on line {end}")
    if faults:
        raise ValueError(f"{name}: each sex must give a rate of 1 at its last age, its "
                         f"terminal age, and at no other; " + "; ".join(faults))
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives each sex a rate for, its terminal age
    ``omega``: int64 [sex], M 0 and F 1, read once :func:`mort_age_first` has checked the
    table.

    Element ``s`` is the sex's last age, at which the table gives it a rate of 1 and at no
    other, which :func:`mort_age_first` holds: 109 for M and 113 for F as shipped, where
    :mod:`~.WholeLife_JP_S` found the first age at which the rate is 1 with pandas.
    ``Projection.omega_age`` reads the point's sex's, and :func:`mort_table_array` holds
    the ages from :func:`mort_age_first` to the largest.
    """
    mort_age_first()
    tbl = mort_table().reset_index()
    ages = pd.to_numeric(tbl["age"]).to_numpy(dtype="int64")         # noqa: F821
    sexes = tbl["sex"].to_numpy()
    out = np.zeros(2, dtype="int64")                                 # noqa: F821
    for i in range(2):
        out[i] = ages[sexes == ("M", "F")[i]].max()
    return out


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate_base`` asks it before it reads the table, and reads every later
    policy year at it, :mod:`~.WholeLife_JP_S`'s ``tbl.index.max()``, and
    :func:`lapse_table_array` is sized from it.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1: each policy year is a whole
    number, read by its value, below ``2**53`` in size; the years run from 1, one row a
    year, without a gap or a repeat, since each policy year from the first is read, every
    fault named in one message, a year below 1 and a repeated one each with its lines, and
    each span the table lacks, found from the years it holds; and each ``lapse_rate`` is a
    number from 0 to 1, a probability: past 1 the monthly rate has no real value.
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
    if not held:
        spans.append([1, 1])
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
    the cohorts' ``point_id`` names.  A projection that names no point reads no label, and
    runs.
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


def sex_code():
    """The row of the mortality table each model point's sex selects: int64 [point], 0
    for M and 1 for F.

    The key :mod:`~.WholeLife_JP_S` reads *mort_table.csv* by, numbered as
    :func:`mort_table_array` and :func:`mort_age_last` number the two sexes.
    :func:`model_point_table` has refused any other sex, so every point has one of the two,
    and each sex is a whole run of the mortality table's ages, which :func:`mort_age_first`
    checks.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def issue_age():
    """The 契約年齢 of every model point: int64 [point].

    Read as :mod:`~.WholeLife_JP_S` reads it, ``int`` of the number, which truncates a
    fraction; :func:`model_point_table` has refused one that is not a finite number below
    ``2**53`` in size.
    """
    ages = pd.to_numeric(model_point_table()["issue_age"])           # noqa: F821
    return ages.to_numpy(dtype="int64")


def sum_assured():
    """The 保険金額 of every model point, JPY: float64 [point].

    :func:`model_point_table` has held each to the contract's band, ¥2,000,000 to
    ¥50,000,000 in ¥1,000,000 units.
    """
    return pd.to_numeric(model_point_table()["sum_assured"]).to_numpy(  # noqa: F821
        dtype="float64")


def prem_term():
    """The 保険料払込期間 of every model point as entered, in years, 0 for 終身払: int64
    [point].

    Read as :mod:`~.WholeLife_JP_S` reads it, ``int`` of the number, which truncates a
    fraction; :func:`model_point_table` has refused one that is not a finite number below
    ``2**53`` in size, and one the contract does not write.
    """
    terms = pd.to_numeric(model_point_table()["prem_term"])          # noqa: F821
    return terms.to_numpy(dtype="int64")


def premium_annual():
    """The level annual premium of every model point, JPY: float64 [point].

    :func:`model_point_table` has held each to a number above 0.
    """
    return pd.to_numeric(model_point_table()["premium_annual"]).to_numpy(  # noqa: F821
        dtype="float64")


def low_cv():
    """Whether each model point elects the 低解約返戻金型 form: int64 [point], 1 or 0.

    The number :func:`model_point_table` has held to 0 or 1, as an int: ``bool`` of it is
    :mod:`~.WholeLife_JP_S`'s reading of the column.
    """
    return pd.to_numeric(model_point_table()["low_cv"]).to_numpy(    # noqa: F821
        dtype="int64")


def low_cv_rate():
    """The 解約払戻金支払割合 of every model point: float64 [point].

    :func:`model_point_table` has held each above 0 and at most 1, and to 1 where the
    suppressed form is not elected.
    """
    return pd.to_numeric(model_point_table()["low_cv_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def apl_elected():
    """Whether each model point elects the 自動振替貸付: int64 [point], 1 or 0, read as
    :func:`low_cv` is."""
    return pd.to_numeric(model_point_table()["apl_elected"]).to_numpy(  # noqa: F821
        dtype="int64")


def default_rate():
    """The premium-default rate of every model point, the annual rate at each premium due
    date: float64 [point].

    :func:`model_point_table` has held each from 0 to 1.
    """
    return pd.to_numeric(model_point_table()["default_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def pol_loan_util():
    """The share of the value each model point draws as a 契約者貸付: float64 [point].

    :func:`model_point_table` has held each from 0 to 1.
    """
    return pd.to_numeric(model_point_table()["pol_loan_util"]).to_numpy(  # noqa: F821
        dtype="float64")


def pol_loan_year():
    """The policy year each model point draws its 契約者貸付 in, or 0: int64 [point].

    Read as :mod:`~.WholeLife_JP_S` reads it, ``int`` of the number;
    :func:`model_point_table` has refused one that is not a finite number below ``2**53``
    in size, and 1.
    """
    years = pd.to_numeric(model_point_table()["pol_loan_year"])      # noqa: F821
    return years.to_numpy(dtype="int64")


def is_five_year():
    """1 where a model point's ``dividend_type`` is ``five_year``, the 5年ごと利差配当, else
    0: int64 [point].

    :mod:`~.WholeLife_JP_S`'s comparison, ``dividend_type() == "five_year"``, made element
    by element, exactly; :func:`model_point_table` has refused a basis other than ``none``
    and ``five_year``.
    """
    bases = model_point_table()["dividend_type"].tolist()
    out = np.zeros(len(bases), dtype="int64")                        # noqa: F821
    for i in range(len(bases)):
        out[i] = 1 if bases[i] == "five_year" else 0
    return out


def lapse_spike():
    """The extra surrender rate at 払込満了 of every model point: float64 [point].

    :func:`model_point_table` has held each from 0 to 1.
    """
    return pd.to_numeric(model_point_table()["lapse_spike"]).to_numpy(  # noqa: F821
        dtype="float64")


def dyn_lapse():
    """Whether each model point has the dynamic-surrender module on: int64 [point], 1 or
    0, read as :func:`low_cv` is."""
    return pd.to_numeric(model_point_table()["dyn_lapse"]).to_numpy(  # noqa: F821
        dtype="int64")


def mort_adj():
    """The multiplier on the table mortality rate of every model point: float64 [point].

    :func:`model_point_table` has held each to a finite number, 0 or more.
    """
    return pd.to_numeric(model_point_table()["mort_adj"]).to_numpy(  # noqa: F821
        dtype="float64")


def pua_year():
    """The policy year each model point converts to 払済保険 in, or 0: int64 [point].

    Read as :mod:`~.WholeLife_JP_S` reads it, ``int`` of the number;
    :func:`model_point_table` has refused one that is not a finite number below ``2**53``
    in size, and 1.
    """
    years = pd.to_numeric(model_point_table()["pua_year"])           # noqa: F821
    return years.to_numpy(dtype="int64")


def policy_count():
    """The ``policy_count`` of every model point, the paying cohort: float64 [point].

    :func:`model_point_table` has checked it: a number, zero or more.
    """
    return pd.to_numeric(model_point_table()["policy_count"]).to_numpy(  # noqa: F821
        dtype="float64")


def duration_mth():
    """The ``duration_mth`` of every model point, in whole months: int64 [point].

    :func:`model_point_table` has checked that each is whole and below ``2**53`` in size,
    so a duration written as ``168.0`` is the int 168.
    """
    months = pd.to_numeric(model_point_table()["duration_mth"])      # noqa: F821
    return months.to_numpy(dtype="int64")


def i_cv():
    """The cash-value basis rate fixed at each model point's issue: float64 [point].

    :func:`model_point_table` has held each to a finite number, 0 or more.
    """
    return pd.to_numeric(model_point_table()["i_cv"]).to_numpy(      # noqa: F821
        dtype="float64")


def acq_dedn_rate():
    """The acquisition-deduction rate fixed at each model point's issue: float64 [point].

    :func:`model_point_table` has held each from 0 to 1.
    """
    return pd.to_numeric(model_point_table()["acq_dedn_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def i_std():
    """The reference valuation rate fixed at each model point's issue: float64 [point].

    :func:`model_point_table` has held each to a finite number, 0 or more.
    """
    return pd.to_numeric(model_point_table()["i_std"]).to_numpy(     # noqa: F821
        dtype="float64")


def loan_pp_prev_anniv_init():
    """The 契約者貸付 of every model point at the anniversary on or before the valuation
    date, before that anniversary's draw, per policy: float64 [point].

    History, which :func:`model_point_table` holds to a finite number, 0 or more, and to
    the rules of the draw.
    """
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["loan_pp_prev_anniv_init"]).to_numpy(dtype="float64")


def loan_pp_init():
    """The 契約者貸付 of every model point entering month 0, per policy: float64 [point].

    History, which :func:`model_point_table` holds as it holds
    :func:`loan_pp_prev_anniv_init`.
    """
    return pd.to_numeric(model_point_table()["loan_pp_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def pua_sum_assured_init():
    """The 払済保険金額 each model point converted to before the valuation month, per
    policy: float64 [point], 0.0 where the column is blank.

    History, present exactly where the conversion was made before the valuation month,
    which :func:`model_point_table` holds; :func:`has_pua_sum_assured_init` is the flag
    beside it, which ``Projection.pua_held`` reads, so that no NaN reaches a formula and the
    0.0 of a blank is never read.
    """
    paid_up = pd.to_numeric(model_point_table()["pua_sum_assured_init"])  # noqa: F821
    return paid_up.fillna(0.0).to_numpy(dtype="float64")


def has_pua_sum_assured_init():
    """1 where a model point carries its 払済保険金額, 0 where the column is blank: int64
    [point].

    The flag of :func:`pua_sum_assured_init`, which :func:`model_point_table` holds present
    exactly on a point whose conversion was made before the valuation month,
    ``duration_mth`` above ``12 (pua_year - 1)``.
    """
    given = model_point_table()["pua_sum_assured_init"].notna()
    return given.to_numpy(dtype="int64")


def mort_table_array():
    """The table mortality rates by sex and attained age, from *mort_table.csv*: float64
    [sex, age].

    Row ``s`` is a sex, M 0 and F 1, as :func:`sex_code` numbers each point's, and column
    ``a - first`` the attained age ``a``, ``first`` being :func:`mort_age_first`, 15 as
    shipped: the table's ages alone, from the first to the largest of
    :func:`mort_age_last`, 99 wide as shipped.  ``basiclife.BasicTerm_SC``'s
    ``mort_table_array`` pads its table from age 0, so that the index is the age; padded
    so, a table moved whole to far ages, which every frame refuses by name, would be as
    wide as its last age when this cell is asked alone, 16 TiB at ``2**40``
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).  The ages past a sex's own last,
    110 to 113 for M as shipped, hold NaN, which no formula reads:
    ``Projection.mort_rate_at_age``, the one cell that reads the table, reads it at the age
    less the first, and refuses an age below the first or past the sex's terminal age,
    naming the point.  Asks :func:`mort_age_first` first, which checks the table: each sex
    runs over every age from the first to its last, one row an age, so no cell between them
    is padding, and each rate is a number from 0 to 1.
    """
    first = mort_age_first()
    width = int(max(mort_age_last()[0], mort_age_last()[1])) - first + 1
    tbl = mort_table().reset_index()
    ages = pd.to_numeric(tbl["age"]).to_numpy(dtype="int64")         # noqa: F821
    rates = pd.to_numeric(tbl["mort_rate"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.full((2, width), np.nan)                                # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), ages[i] - first] = rates[i]
    return out


def lapse_table_array():
    """The base annual surrender rate by policy year, from *lapse_table.csv*: float64
    [policy year].

    Element ``y`` is the rate of policy year ``y``, from 1 to :func:`lapse_last_year`,
    which checks the table first: the years run from 1 without a gap.  Element 0, no
    policy year, holds NaN, which no formula reads: ``Projection.lapse_rate_base`` reads a
    policy year of cover, 1 or more, at most the last, which it reads every later year at,
    as :mod:`~.WholeLife_JP_S` does.
    """
    last = lapse_last_year()
    tbl = lapse_table().reset_index()
    years = pd.to_numeric(tbl["policy_year"]).to_numpy(dtype="int64")  # noqa: F821
    rates = pd.to_numeric(tbl["lapse_rate"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full(last + 1, np.nan)                                  # noqa: F821
    out[years] = rates
    return out


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

apl_cohort_file = "apl_cohort_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
