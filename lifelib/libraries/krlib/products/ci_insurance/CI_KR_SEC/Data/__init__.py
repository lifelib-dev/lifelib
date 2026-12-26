# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The five input CSVs are read here, **once per model**, and referenced from
:mod:`~.CI_KR_SEC.Projection` as ``data``. :mod:`~.CI_KR_SEC.Projection` is parameterized
by ``idx``, the position of a model point in the table, so each ``Projection[i]`` is a
separate ItemSpace with its own cells cache; if the readers lived there, every model point
would re-read every file. Holding them in an unparameterized Space reads each file once no
matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/ci_insurance/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``CI_KR_SEC`` folder without its parent's CSVs produces a model that reads and then fails on
first evaluation.

**Three of the tables are CI_KR_S's.** The mortality table, the incidence table and the
lapse table are the files :mod:`~.CI_KR_S` reads, read here in place by
:mod:`~.CI_KR_S`'s own readers: one copy of each table serves both models, so an edit to one
reaches both. The model point table, ``model_point_table_sec.csv``, and the post-CI
cohorts, ``ci_cohort_sec.csv``, are this model's own; the first sits beside
:mod:`~.CI_KR_S`'s ``model_point_table.csv``, which this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        model_point_table()             model_point_table_sec.csv
ci_cohort_file          ci_cohorts()                    ci_cohort_sec.csv
mort_table_file         mort_table()                    mort_table.csv
ci_incidence_file       ci_incidence_table()            ci_incidence_table.csv
lapse_table_file        lapse_table()                   lapse_table.csv
======================  ==============================  ==========================

**The model point table is checked as it is read.** Its in-force interface is
``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``; the opening state
of a point in force, ``waived_frac_init`` and ``loan_pp_init``; and the basis fixed at
issue, ``prem_int_rate`` and ``i_loan``, where :mod:`~.CI_KR_S` holds one Reference of each
name for the whole block. :func:`model_point_table` refuses a table that lacks a column a
formula reads, repeats a ``point_id``, holds a count, a duration or a state no policy can
have, or a policy to be issued more than ``future_horizon_mth`` months after the valuation
date, 120 as shipped: future new business is written over a stated horizon, so that no
frame runs longer than cover from issue plus that horizon. Set to 0, the Reference refuses
future new business altogether. It refuses, too, what :mod:`~.CI_KR_S` projects without a
word or meets only when a projection reaches it: a code that names no sex, 감액 scope or
lapse basis; an age, a term or a year that is not a finite whole number below ``2**53`` in
size; a rate, a factor or an amount that is blank, text, infinite or outside its range; and
a 납입기간, a 선지급 비율 or a residual floor multiple the contract does not write. The
checks run in turn, and the first that fails raises, naming the missing column or every
point that fails it.

**The post-CI cohorts are checked as they are read.** :func:`ci_cohorts` refuses a row for
a point the table lacks, a cohort formed at or after the valuation date, a 감액 cohort past
the first policy year, a cohort twice, or a count or a nominal that is not a number above
0, and puts each point's cohorts in :mod:`~.CI_KR_S`'s order, the 감액 cohorts first, then
the full ones, each by its label. Whether a cohort was formed inside CI cover is a rule of
the product's References, which ``Projection.proj_len`` checks.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, that name a
code no model point holds, or that leave a gap the projection would read, naming the keys.
A value that is blank, text, infinite or outside its range is refused, naming the file,
the column and its lines, whether or not a point reads it: ``Projection.mort_rate`` caps
the annual rate with ``min``, which keeps its first argument unless a later one compares
smaller, and no comparison with NaN holds, so the cap is written with its bound second and
a NaN would stay NaN; but an infinity is a number, which the cap reads as 1, certain death.
The check of each table is in the cell a projection asks before it reads the table:
:func:`mort_age_first`, beside :func:`mort_age_last`, for the mortality table,
:func:`ci_age_first`, beside :func:`ci_age_last`, for the incidence table, and
:func:`lapse_last_year` for the lapse table. A read beyond a table's ages is refused by the
``Projection`` cell that reads it, naming the point, where :mod:`~.CI_KR_S`'s lookup raised
``KeyError``.

**The vectors.** The readers return what the files hold, and no
:mod:`~.CI_KR_SEC.Projection` cell but ``model_point``, a reporting cell, reads them. The
others read the arrays below instead, one element at a time, a model point's attribute
being the element at its position, ``data.issue_age()[idx]``. That is what lets the model
compile to C, as ``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of
int64 or float64, which compiles to a typed memoryview, never one of bools, objects or
text, and each count or extent is an int.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.CI_KR_S` reads each value: the sex into the row of the mortality and the
incidence tables it selects, M 0 and F 1; the 감액's scope into a flag, 1 where ``all``;
and the lapse basis into a flag, 1 where ``log_linear``, the 원칙모형, whose rates are a
formula in ``Projection``. Every column :func:`model_point_table` holds is a number it has
checked, none blank, so no value needs a flag beside it. And each table keyed by more than
a number becomes an integer-indexed array: the mortality table, keyed by sex and age, is
tabled by sex and held from its first age, so that the index is the attained age less the
first; the terminal age of each sex, the least age whose rate is 1, which
:mod:`~.CI_KR_S` found in every call, is a vector by sex; the incidence table, keyed by
sex, age and cause, is tabled by sex, by the age less its first and by the cause, cancer
0, ami 1, stroke 2, other 3 and ltc 4, the order :mod:`~.CI_KR_S` sums the five in; the
lapse table, keyed by policy year, is a vector by the year less 1, its first; and the
post-CI cohorts, keyed by point and cohort, are tabled by point and ``j``, the point's
cohorts counted from 1 in :func:`ci_cohorts`'s order, as wide as the most cohorts a point
holds and one more, ``j`` 0 being no cohort:

=============================  =======  =================  ================================
Cells                          dtype    Shape              From
=============================  =======  =================  ================================
point_id()                     int64    [point]            the table's index
issue_age()                    int64    [point]            ``issue_age``
sex_code()                     int64    [point]            ``sex``: 0 for M, 1 for F
is_scope_all()                 int64    [point]            ``first_year_scope``, 1 where
                                                           ``all``
is_log_linear()                int64    [point]            ``lapse_basis``, 1 where
                                                           ``log_linear``
prem_term()                    int64    [point]            ``prem_term``
pol_loan_year()                int64    [point]            ``pol_loan_year``
duration_mth()                 int64    [point]            ``duration_mth``
sum_assured()                  float64  [point]            ``sum_assured``
premium_annual()               float64  [point]            ``premium_annual``
accel_rate()                   float64  [point]            ``accel_rate``
cv_floor_ratio()               float64  [point]            ``cv_floor_ratio``
resid_floor_mult()             float64  [point]            ``resid_floor_mult``
waiver_rate()                  float64  [point]            ``waiver_rate``
pol_loan_util()                float64  [point]            ``pol_loan_util``
mort_adj()                     float64  [point]            ``mort_adj``
ci_adj()                       float64  [point]            ``ci_adj``
mort_ci_factor()               float64  [point]            ``mort_ci_factor``
prem_int_rate()                float64  [point]            ``prem_int_rate``
i_loan()                       float64  [point]            ``i_loan``
policy_count()                 float64  [point]            ``policy_count``
waived_frac_init()             float64  [point]            ``waived_frac_init``
loan_pp_init()                 float64  [point]            ``loan_pp_init``
ci_cohort_count()              int64    [point]            *ci_cohort_sec.csv*: its rows
ci_cohort_reduced_count()      int64    [point]            *ci_cohort_sec.csv*: its rows
                                                           whose ``reduced`` is 1
ci_cohort_last()               int64    [point]            *ci_cohort_sec.csv*'s ``s``: the
                                                           largest
ci_cohort_s()                  int64    [point, j]         *ci_cohort_sec.csv*'s ``s``
ci_cohort_reduced()            int64    [point, j]         *ci_cohort_sec.csv*'s
                                                           ``reduced``
pols_if_ci_init()              float64  [point, j]         *ci_cohort_sec.csv*'s
                                                           ``pols_if_ci_init``
resid_nominal_pp_init()        float64  [point, j]         *ci_cohort_sec.csv*'s
                                                           ``resid_nominal_pp_init``
mort_age_first()               int      scalar             *mort_table.csv*, checked
mort_age_last()                int      scalar             *mort_table.csv*
mort_table_array()             float64  [sex, age]         *mort_table.csv*'s ``mort_rate``
omega_age()                    int64    [sex]              *mort_table.csv*: the least age
                                                           whose ``mort_rate`` is 1
ci_age_first()                 int      scalar             *ci_incidence_table.csv*,
                                                           checked
ci_age_last()                  int      scalar             *ci_incidence_table.csv*
ci_incidence_array()           float64  [sex, age, cause]  *ci_incidence_table.csv*'s
                                                           ``ci_rate``
lapse_last_year()              int      scalar             *lapse_table.csv*, checked
lapse_table_array()            float64  [year]             *lapse_table.csv*'s
                                                           ``lapse_rate``
=============================  =======  =================  ================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.CI_KR_SEC.Projection`. The compiler types an array cell as a memoryview only once
it has seen that every use of it, in either Space, is an element read: one ``len()``,
slice, loop over it or numpy call on it anywhere, and the cell compiles as a Python object.
So an array derived here reads the table's column, never another cell's array, and a width
comes from a table or a count.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53`` in
size, when :func:`point_id` is first read, as a refusal reads it; and an issue age, a
payment term, a loan year or a duration that is not a whole number below ``2**53`` in size,
by :func:`model_point_table` itself, which numpy would otherwise cast to the least int64
without a word, and whose fraction :mod:`~.CI_KR_S`'s ``int`` cuts off; and in the
companion, a point, a label or a flag that is not, by :func:`ci_cohorts`.

.. rubric:: Every decrement in this model is a construction, and the reason is Korean

Korea publishes neither of the two tables this product needs. **경험생명표** (*gyeongheom
saengmyeongpyo*, the industry experience life table) is produced by 보험개발원 and is **not
published in full**: only summary statistics — 평균수명 and 기대여명 — are released
[REG-R33] [REG-R34]. The 산출방법서 that would carry a carrier's own 적용위험률 is a
기초서류, filed and never published [REG-R2]. What does exist is a single 2011 상품요약서
that prints its 예정위험률 by sex at ages 20, 40 and 60 [S3]. Both decrement files are built
on it, as :mod:`~.CI_KR_S`'s ``Data`` docstring gives in full.

``mort_table.csv`` — sex, attained age 15 to ω = 110, ``mort_rate``, ``provenance``: a
Makeham form fitted **exactly** to [S3]'s three disclosed male anchors in the rate itself,
used to age 60 and log-linear in ``q`` from there to ``q(110) = 1``; the female rates
0.5294 times the male below ω **[std]**.

``ci_incidence_table.csv`` — sex, attained age 15 to 100, ``cause``, ``ci_rate``,
``provenance``, in long form so that each cause carries its own tag: ``cancer``, ``ami``
and ``stroke`` [S3] at ages 20, 40 and 60 and constructed elsewhere; ``other``, the
remaining triggers, as 10.5% of the three headline rates **[std]**, from [S4]'s published
office premium step of 5.30% from its three-disease to its widest cover menu; and ``ltc``,
장기요양상태, a placeholder **[std]** [REG-R42].  **These are 예정위험률, not best
estimate** [R1].

``lapse_table.csv`` — policy year, ``lapse_rate``, ``provenance``: the 표준형 comparison
curve **[std]**, no CI lapse experience of any kind having been retrieved [R1]; the
suppressed forms run the **로그-선형 원칙모형** of [REG-R27], a formula in ``Projection``.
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

    Indexed by ``point_id``.  Two columns are the in-force interface, ``policy_count`` and
    ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``; two are a point's opening state, and two the basis fixed at
    issue.  The rest are :mod:`~.CI_KR_S`'s, but ``pols_if_init``, which ``policy_count``
    replaces, and ``policy_id``, ``row_kind``, ``source_policy_id``, ``source_mth`` and
    ``source_refs``, which label the point and record where the generator took each shipped
    row from, and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` among them;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more: on a point in force the **pre-CI**
       policies, the post-CI ones being the companion's;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a policy in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no policy is issued more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a negative horizon is itself
       refused, and so is one that is not a finite number, at which no comparison would
       hold, or the message's ``int()`` raise, and one that is not a whole number of
       months (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the review of
       M12*);
    6. ``sex`` is M or F, ``first_year_scope`` breast or all, and ``lapse_basis`` log_linear
       or table;
    7. ``issue_age``, ``prem_term`` and ``pol_loan_year`` are whole numbers, below ``2**53``
       in size, each of which :mod:`~.CI_KR_S` reads with ``int``, which would cut a
       fraction without a word;
    8. ``sum_assured`` and ``premium_annual`` are numbers above 0, the cover every policy in
       force holds and the premium it pays;
    9. ``cv_floor_ratio`` and ``pol_loan_util`` are numbers from 0 to 1, and
       ``waiver_rate`` from 0 to below 1: each a share or a probability, past 1 the
       waiver's monthly rate having no real value and the loan's draw passing the room;
    10. ``mort_adj``, ``ci_adj`` and ``mort_ci_factor`` are numbers, 0 or more: below 0 each
        would pay negative claims with every check passing;
    11. ``prem_int_rate`` and ``i_loan`` are numbers, 0 or more: the basis fixed at issue,
        each a domain chosen;
    12. ``prem_term`` is one the contract writes (``product-spec.md``): 0, 전기납, the
        chassis's 종신납; 15, 20, 25 or 30 years; 5 or 10 years on the 기본환급형 alone,
        ``cv_floor_ratio`` 1; or a 세납 term running from issue to age 55, 60, 65, 70, 75
        or 80, ``issue_age + prem_term``;
    13. ``accel_rate`` is 0.5 or 0.8, the two 선지급 비율 every complete 약관 retrieved
        writes, and ``resid_floor_mult`` 1.05 or 1.1, the two floor multiples the sources
        write [S1] [S3];
    14. ``pol_loan_year`` is 0, no draw, or more;
    15. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue values of its
        opening state, 0 in ``waived_frac_init`` and ``loan_pp_init``;
    16. ``waived_frac_init`` is a number from 0 to 1, a share of the pre-CI count, and 0
        where ``waiver_rate`` is 0, no policy ever entering the waived subset;
    17. ``loan_pp_init`` is a number, zero or more, and 0 where :mod:`~.CI_KR_S` holds the
        balance 0 carried into the valuation month: without the loan module
        (``pol_loan_util`` or ``pol_loan_year`` 0); at or before the draw's month-end,
        ``duration_mth`` at most ``12 pol_loan_year``, where the draw is month 0's event or
        a later one; and on a 무해지 point, ``cv_floor_ratio`` 0, whose draw fell inside
        납입기간, or on a 전기납 one, there having been no value to lend against.
        ``Projection.proj_len()``, which alone computes the value the draw was made
        against, holds a balance carried past a draw that lent nothing, that value 0, to a
        won.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    read = ("point_id", "policy_count", "duration_mth", "sex", "issue_age", "sum_assured",
            "prem_term", "premium_annual", "accel_rate", "cv_floor_ratio",
            "first_year_scope", "resid_floor_mult", "lapse_basis", "waiver_rate",
            "pol_loan_util", "pol_loan_year", "mort_adj", "ci_adj", "mort_ci_factor",
            "prem_int_rate", "i_loan", "waived_frac_init", "loan_pp_init")
    for column in read:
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
    for column, codes in (("sex", ("M", "F")),
                          ("first_year_scope", ("breast", "all")),
                          ("lapse_basis", ("log_linear", "table"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    ints = {}
    for column in ("issue_age", "prem_term", "pol_loan_year"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~(v % 1 == 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not at "
                             f"point_id {bad}")
        bad = table.index[~(v.abs() < 2.0 ** 53)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not at "
                             f"point_id {bad}")
        ints[column] = v.astype("int64")
    for column in ("sum_assured", "premium_annual"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number above 0; it is not at "
                             f"point_id {bad}")
    rates = {}
    for column in ("cv_floor_ratio", "pol_loan_util"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
        rates[column] = v
    v = pd.to_numeric(table["waiver_rate"], errors="coerce")         # noqa: F821
    bad = table.index[~((v >= 0) & (v < 1))].tolist()
    if bad:
        raise ValueError(f"{name}: waiver_rate must be a number from 0 to below 1; it is "
                         f"not at point_id {bad}")
    rates["waiver_rate"] = v
    for column in ("mort_adj", "ci_adj", "mort_ci_factor", "prem_int_rate", "i_loan"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, 0 or more; it is not at "
                             f"point_id {bad}")
    term, age = ints["prem_term"], ints["issue_age"]
    to_age = (term > 0) & (age + term).isin((55, 60, 65, 70, 75, 80))
    years = term.isin((0, 15, 20, 25, 30)) | (term.isin((5, 10))
                                              & (rates["cv_floor_ratio"] == 1))
    bad = table.index[~(years | to_age)].tolist()
    if bad:
        raise ValueError(f"{name}: prem_term must be 0, 15, 20, 25 or 30, 5 or 10 on the "
                         f"기본환급형 alone, cv_floor_ratio 1, or run from issue to age 55, "
                         f"60, 65, 70, 75 or 80; it is not at point_id {bad}")
    accel = pd.to_numeric(table["accel_rate"], errors="coerce")      # noqa: F821
    bad = table.index[~accel.isin((0.5, 0.8))].tolist()
    if bad:
        raise ValueError(f"{name}: accel_rate must be 0.5 or 0.8; it is not at point_id "
                         f"{bad}")
    floor = pd.to_numeric(table["resid_floor_mult"], errors="coerce")  # noqa: F821
    bad = table.index[~floor.isin((1.05, 1.1))].tolist()
    if bad:
        raise ValueError(f"{name}: resid_floor_mult must be 1.05 or 1.1; it is not at "
                         f"point_id {bad}")
    bad = table.index[ints["pol_loan_year"] < 0].tolist()
    if bad:
        raise ValueError(f"{name}: pol_loan_year must be 0 or more; it is not at point_id "
                         f"{bad}")
    state = {}
    for column in ("waived_frac_init", "loan_pp_init"):
        state[column] = pd.to_numeric(table[column], errors="coerce")  # noqa: F821
    for column in ("waived_frac_init", "loan_pp_init"):
        bad = table.index[(months <= 0) & (state[column] != 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 on a policy not yet in force, "
                             f"duration_mth 0 or less; it is not at point_id {bad}")
    waived = state["waived_frac_init"]
    bad = table.index[~((waived >= 0) & (waived <= 1))].tolist()
    if bad:
        raise ValueError(f"{name}: waived_frac_init must be a number from 0 to 1; it is "
                         f"not at point_id {bad}")
    bad = table.index[(rates["waiver_rate"] == 0) & (waived != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: waived_frac_init must be 0 where waiver_rate is 0, no "
                         f"policy entering the waived subset; it is not at point_id {bad}")
    balance = state["loan_pp_init"]
    bad = table.index[~((balance >= 0) & (balance < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: loan_pp_init must be a number, zero or more; it is not "
                         f"at point_id {bad}")
    loan = (rates["pol_loan_util"] > 0) & (ints["pol_loan_year"] > 0)
    draw = 12 * ints["pol_loan_year"]
    suppressed = (rates["cv_floor_ratio"] == 0) & ((term == 0) | (draw < 12 * term))
    none = ~loan | (months <= draw) | suppressed
    bad = table.index[none & (balance != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: loan_pp_init must be 0 without the loan module, at or "
                         f"before the draw's month-end, and on a no-surrender-value point "
                         f"whose draw fell inside its premium term; it is not at point_id "
                         f"{bad}")
    return table


def ci_cohorts():
    """The post-CI cohorts of each point in force, from *ci_cohort_sec.csv*, checked.

    One row for each post-CI cohort holding lives at the valuation instant
    (KRLIB-SEC-PLAN.md §6.3, *Decided* 1): ``s`` the policy month-end its acceleration was
    paid at, ``reduced`` 1 for a first-year 감액 cohort and 0 for a full one,
    ``pols_if_ci_init`` its policies, counted as the policies are, beside ``policy_count``,
    and ``resid_nominal_pp_init`` the nominal residual its claim fixed, history.  Indexed by
    ``point_id`` and ``j``, the point's cohorts counted from 1 in :mod:`~.CI_KR_S`'s order,
    the 감액 cohorts first and then the full ones, each by its label: the rows are put in
    that order whatever order the file holds them in, so that the cohorts' sums, which
    round in the order they add, run in :mod:`~.CI_KR_S`'s.  ``point_id``, ``s`` and
    ``reduced`` key a cohort, and nothing else in the file names one.

    The checks run over the whole file at once, by 8 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column or the lines, the header line 1:

    1. the five columns are present;
    2. each of ``point_id``, ``s`` and ``reduced`` is a whole number, below ``2**53`` in
       size;
    3. each ``point_id`` is a point of :func:`model_point_table`;
    4. no ``point_id``, ``s`` and ``reduced`` appear together twice;
    5. ``reduced`` is 0 or 1;
    6. ``s`` is from 1 to its point's ``duration_mth``, a cohort formed before the
       valuation date, so that a point not yet in force holds none, and a 감액 cohort's ``s``
       is at most 12, the first policy year;
    7. ``pols_if_ci_init`` is a number above 0: a cohort that holds no lives is not carried;
    8. ``resid_nominal_pp_init`` is a number above 0, the residual of a 기본보험금.
    """
    name = ci_cohort_file                                            # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "s", "reduced", "pols_if_ci_init",
                   "resid_nominal_pp_init"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    keys = {}
    for column in ("point_id", "s", "reduced"):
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
    triples = pd.MultiIndex.from_arrays(                             # noqa: F821
        [keys["point_id"], keys["s"], keys["reduced"]])
    faults = []
    for p, s, r in sorted(set(triples[triples.duplicated()])):
        lines = (table.index[(keys["point_id"] == p) & (keys["s"] == s)
                             & (keys["reduced"] == r)] + 2).tolist()
        faults.append(f"point_id {p} s {s} reduced {r} is on line {lines}")
    if faults:
        raise ValueError(f"{name}: each point_id, s and reduced must have one row; "
                         + "; ".join(faults))
    bad = (table.index[~keys["reduced"].isin((0, 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: reduced must be 0 or 1; it is not on line {bad}")
    months = pd.to_numeric(model_points["duration_mth"], errors="coerce")  # noqa: F821
    life = months.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[~((keys["s"] >= 1) & (keys["s"] <= life))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: s must be from 1 to its point's duration_mth, a cohort "
                         f"formed before the valuation date; it is not on line {bad}")
    bad = (table.index[(keys["reduced"] == 1) & (keys["s"] > 12)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: a 감액 cohort, reduced 1, is formed in the first policy "
                         f"year, s at most 12; it is not on line {bad}")
    count = pd.to_numeric(table["pols_if_ci_init"], errors="coerce")  # noqa: F821
    bad = (table.index[~((count > 0) & (count < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: pols_if_ci_init must be a number above 0; it is not on "
                         f"line {bad}")
    nominal = pd.to_numeric(table["resid_nominal_pp_init"],          # noqa: F821
                            errors="coerce")
    bad = (table.index[~((nominal > 0) & (nominal < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: resid_nominal_pp_init must be a number above 0; it is "
                         f"not on line {bad}")
    out = pd.DataFrame({"point_id": keys["point_id"], "s": keys["s"],  # noqa: F821
                        "reduced": keys["reduced"], "pols_if_ci_init": count,
                        "resid_nominal_pp_init": nominal})
    out = out.sort_values(["point_id", "reduced", "s"], ascending=[True, False, True],
                          kind="stable")
    out["j"] = out.groupby("point_id").cumcount() + 1
    return out.set_index(["point_id", "j"])


def ci_cohort_count():
    """The number of cohorts *ci_cohort_sec.csv* holds for each point: int64 [point].

    Element ``i`` is the count of the table's point at position ``i``, 0 where the file
    holds none, read from :func:`ci_cohorts`, which checks the file first.  At stage ``E``
    it was a Series by ``point_id``; it is a vector here, read at the point's position, as
    every vector is.  ``Projection.ci_cohorts_held`` reads it.
    """
    held = ci_cohorts().groupby(level="point_id").size()
    held = held.reindex(model_point_table().index, fill_value=0)
    return held.to_numpy(dtype="int64")


def ci_cohort_reduced_count():
    """The number of 감액 cohorts *ci_cohort_sec.csv* holds for each point: int64 [point].

    Element ``i`` is the count of the table's point at position ``i``, 0 where the file
    holds none.  They are the first of each point's cohorts in :func:`ci_cohorts`'s order,
    ``j = 1 .. ci_cohort_reduced_count()[i]``.  ``Projection.ci_cohorts_reduced_held``
    reads it.
    """
    cohorts = ci_cohorts()
    held = cohorts[cohorts["reduced"] == 1].groupby(level="point_id").size()
    held = held.reindex(model_point_table().index, fill_value=0)
    return held.to_numpy(dtype="int64")


def ci_cohort_last():
    """The largest label *ci_cohort_sec.csv* holds for each point, the policy month-end
    of its latest claim: int64 [point], 0 where the file holds none.

    ``Projection.proj_len`` asks it whether every cohort was formed inside CI cover.
    """
    labels = ci_cohorts().groupby(level="point_id")["s"].max()
    labels = labels.reindex(model_point_table().index, fill_value=0)
    return labels.to_numpy(dtype="int64")


def ci_cohort_s():
    """The label of each point's carried cohorts, the policy month-end its acceleration was
    paid at, by point and cohort: int64 [point, j].

    Row ``i`` is the table's point at position ``i`` and column ``j`` its ``j``-th cohort
    in :func:`ci_cohorts`'s order, :mod:`~.CI_KR_S`'s, the 감액 cohorts first and then the
    full ones, each by its label, the column ``s``: as wide as the most cohorts a point
    holds, and one more, column 0 being no cohort.  0, no label, in column 0 and past each
    point's last, :func:`ci_cohort_count`, a point not yet in force among them: padding
    that ``Projection.ci_cohort_s_init``, the array's one reader, never reads, refusing a
    ``j`` below 1 or past the point's last before it reads, naming the point.  Asks
    :func:`ci_cohorts` first, which checks the file.
    """
    table = model_point_table()
    cohorts = ci_cohorts().reset_index()
    rows = table.index.get_indexer(cohorts["point_id"])
    js = cohorts["j"].to_numpy(dtype="int64")
    held = cohorts.groupby("point_id").size()
    width = (int(held.max()) if len(held) else 0) + 1
    out = np.full((len(table), width), 0, dtype="int64")      # noqa: F821
    out[rows, js] = cohorts["s"].to_numpy(dtype="int64")
    return out


def ci_cohort_reduced():
    """The 감액 flag of each point's carried cohorts, 1 for a first-year 감액 cohort and 0
    for a full one, by point and cohort: int64 [point, j].

    Laid out as :func:`ci_cohort_s` is, the column ``reduced``; -1, no flag, in column 0
    and past each point's last, padding that ``Projection.ci_cohort_reduced_init``, its one
    reader, never reads.
    """
    table = model_point_table()
    cohorts = ci_cohorts().reset_index()
    rows = table.index.get_indexer(cohorts["point_id"])
    js = cohorts["j"].to_numpy(dtype="int64")
    held = cohorts.groupby("point_id").size()
    width = (int(held.max()) if len(held) else 0) + 1
    out = np.full((len(table), width), -1, dtype="int64")      # noqa: F821
    out[rows, js] = cohorts["reduced"].to_numpy(dtype="int64")
    return out


def pols_if_ci_init():
    """The policies of each point's carried cohorts at the valuation instant, counted as the
    policies are, by point and cohort: float64 [point, j].

    Laid out as :func:`ci_cohort_s` is, the column ``pols_if_ci_init``; NaN in column 0 and
    past each point's last, padding that ``Projection.pols_if_ci_init``, its one reader,
    never reads.
    """
    table = model_point_table()
    cohorts = ci_cohorts().reset_index()
    rows = table.index.get_indexer(cohorts["point_id"])
    js = cohorts["j"].to_numpy(dtype="int64")
    held = cohorts.groupby("point_id").size()
    width = (int(held.max()) if len(held) else 0) + 1
    out = np.full((len(table), width), np.nan, dtype="float64")    # noqa: F821
    out[rows, js] = cohorts["pols_if_ci_init"].to_numpy(dtype="float64")
    return out


def resid_nominal_pp_init():
    """The nominal residual each point's carried cohorts' claims fixed, by point and
    cohort: float64 [point, j].

    Laid out as :func:`ci_cohort_s` is, the column ``resid_nominal_pp_init``; NaN in column
    0 and past each point's last, padding that ``Projection.resid_nominal_pp_init``, its
    one reader, never reads.
    """
    table = model_point_table()
    cohorts = ci_cohorts().reset_index()
    rows = table.index.get_indexer(cohorts["point_id"])
    js = cohorts["j"].to_numpy(dtype="int64")
    held = cohorts.groupby("point_id").size()
    width = (int(held.max()) if len(held) else 0) + 1
    out = np.full((len(table), width), np.nan, dtype="float64")    # noqa: F821
    out[rows, js] = cohorts["resid_nominal_pp_init"].to_numpy(dtype="float64")
    return out


def mort_table():
    """The mortality rates by sex and attained age, from *mort_table.csv*.

    :mod:`~.CI_KR_S`'s reader, unchanged; :func:`mort_age_first` checks the table.  A
    **[std]** construction anchored on the 예정 경험 사망률 disclosed at three ages by one
    Korean CI 상품요약서 [S3]; not the 경험생명표, which 보험개발원 does not publish in full
    [REG-R33].  ω is the first age at which the rate reaches 1.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file, index_col=["sex", "age"])     # noqa: F821


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` and ``Projection.omega_age`` ask it, and
    :func:`mort_age_last`, before they read the table, so a table it cannot read is
    refused before any value of it is.  The rules, each over the whole table, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53``
       in size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age,
       none below 0: the projection reads a rate at each attained age a policy reaches,
       and the pricing at each month to the end of cover.  Every fault is named in one
       message: an age below 0 and an age a sex repeats each with its lines, and each span
       of ages a sex lacks, found from the ages it holds, so that a stray age far past the
       others is named at once;
    4. each ``mort_rate`` is a number from 0 to 1, a probability, read by the cap;
    5. each sex has a rate of 1 at some age, its terminal age, ``Projection.omega_age``,
       where cover ends: without one a whole-life frame has no end.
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
    lacking = [s for s in ("M", "F")
               if not (rates[(tbl["sex"] == s).to_numpy()] == 1).any()]
    if lacking:
        raise ValueError(f"{name}: each sex must reach a mort_rate of 1, its terminal age; "
                         f"sex {' and '.join(lacking)} does not")
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, read once
    :func:`mort_age_first` has checked the table."""
    mort_age_first()
    ages = pd.to_numeric(mort_table().reset_index()["age"], errors="coerce")  # noqa: F821
    return int(ages.max())


def ci_incidence_table():
    """The CI incidence rates by sex, attained age and cause, from *ci_incidence_table.csv*.

    :mod:`~.CI_KR_S`'s reader, unchanged; :func:`ci_age_first` checks the table.  Long form
    — one row per ``(sex, age, cause)`` — so that each cause carries its own provenance
    tag.  **These are first-event rates across a competing-risk set, not marginal
    incidences** [R1].
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / ci_incidence_file,                             # noqa: F821
        index_col=["sex", "age", "cause"])


def ci_age_first():
    """The first attained age *ci_incidence_table.csv* gives a rate for, the table checked
    first.

    ``Projection.ci_rate_at_age`` asks it, and :func:`ci_age_last`, before it reads the
    table, so a table it cannot read is refused before any value of it is.  The rules, each
    over the whole table, the first that fails raising ``ValueError`` and naming the lines,
    the header line 1:

    1. each age is a whole number, read by its value, below ``2**53`` in size;
    2. each sex is M or F, the codes the model point table holds;
    3. each cause is one of the five the projection reads, cancer, ami, stroke, other and
       ltc;
    4. each sex and cause runs over the table's ages from the first to the last, one row
       an age, none below 0: the projection reads every cause at each attained age inside
       CI cover.  Every fault is named in one message, as :func:`mort_age_first` names its;
    5. each ``ci_rate`` is a number from 0 to 1, a probability, read by the cap.
    """
    name = ci_incidence_file                                         # noqa: F821
    tbl = ci_incidence_table().reset_index()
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
    causes = ["cancer", "ami", "stroke", "other", "ltc"]
    bad = lines[(~tbl["cause"].isin(causes)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: cause must be cancer, ami, stroke, other or ltc; it is "
                         f"not on line {bad}")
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
        for c in causes:
            group = ((tbl["sex"] == s) & (tbl["cause"] == c) & (ages >= 0)).to_numpy()
            run = ages[group]
            for a in sorted(set(run[run.duplicated()])):
                faults.append(f"sex {s}, cause {c}, age {a} repeats on lines "
                              f"{lines[group & (ages == a).to_numpy()].tolist()}")
            spans, expected = [], first
            for a in sorted(set(run.tolist())):
                if a > expected:
                    spans.append([expected, a - 1])
                expected = a + 1
            if expected <= last:
                spans.append([expected, last])
            for low, high in spans:
                faults.append(f"no line holds sex {s}, cause {c}, "
                              + (f"ages {low} to {high}" if high > low
                                 else f"age {low}"))
    if faults:
        raise ValueError(f"{name}: the ages of each sex and cause must run from {first} "
                         f"to {last}, the table's first and last, one row an age, none "
                         f"below 0; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["ci_rate"], errors="coerce")           # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: ci_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return first


def ci_age_last():
    """The last attained age *ci_incidence_table.csv* gives a rate for, read once
    :func:`ci_age_first` has checked the table."""
    ci_age_first()
    ages = pd.to_numeric(ci_incidence_table().reset_index()["age"],  # noqa: F821
                         errors="coerce")
    return int(ages.max())


def lapse_table():
    """The 표준형 voluntary surrender rates by policy year, from *lapse_table.csv*.

    :mod:`~.CI_KR_S`'s reader, unchanged; :func:`lapse_last_year` checks the table.  The
    ``policy_year`` key is the **contractual, 1-based label**; six duration rows and a level
    tail read for every later year.  Used only where the model point sets ``lapse_basis``
    to ``table``, and for the post-CI surrender on such a point.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="policy_year")     # noqa: F821


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate_base`` asks it before it reads the table, the last year being
    the level tail every later year reads.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``policy_year`` is a whole number, read by its value, below ``2**53`` in size;
    2. the years run from 1 to the table's last, one row a year: a year below 1, a year
       repeated and each span of years the table lacks are named in one message;
    3. each ``lapse_rate`` is a number from 0 to 1, a probability: past 1 the monthly rate
       has no real value.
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
    years = years.astype("int64")
    faults = []
    for y in sorted(set(years[years < 1])):
        faults.append(f"year {y}, below 1, is on lines "
                      f"{lines[(years == y).to_numpy()].tolist()}")
    kept = years[years >= 1]
    if kept.empty:
        raise ValueError(f"{name}: no line holds a policy_year of 1 or more")
    last = int(kept.max())
    for y in sorted(set(kept[kept.duplicated()])):
        faults.append(f"year {y} repeats on lines "
                      f"{lines[(years == y).to_numpy()].tolist()}")
    expected = 1
    for y in sorted(set(kept.tolist())):
        if y > expected:
            faults.append(f"no line holds "
                          + (f"years {expected} to {y - 1}" if y - 1 > expected
                             else f"year {expected}"))
        expected = y + 1
    if faults:
        raise ValueError(f"{name}: the policy years must run from 1 to {last}, the "
                         f"table's last, one row a year; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return last


def mort_table_array():
    """The mortality rates by sex and attained 보험나이, from *mort_table.csv*: float64
    [sex, age].

    Row ``s`` is a sex, M 0 and F 1, as :func:`sex_code` numbers each point's, and column
    ``a - first`` the attained age ``a``, ``first`` being :func:`mort_age_first`, 15 as
    shipped: the table's ages alone, from the first to :func:`mort_age_last`, 96 wide as
    shipped.  ``basiclife.BasicTerm_SC``'s ``mort_table_array`` pads its table from age 0,
    so that the index is the age; padded so, a table moved whole to far ages, which every
    frame refuses by name, would be as wide as its last age when this cell is asked alone,
    16 TiB at ``2**40`` (KRLIB-SEC-PLAN.md §4, *Decided at M2*, after JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M8*).  ``Projection.mort_rate_at_age``, its one reader, reads
    it at the age less the first, refusing an age outside the table before it reads, naming
    the point.  Asks :func:`mort_age_first` first, which checks the table: each sex runs
    over every age from the first to the last, one row an age, so no cell is padding, and
    each rate is a number from 0 to 1.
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


def omega_age():
    """The terminal age of the mortality table for each sex, the least age whose rate is 1:
    int64 [sex], M 0 and F 1.

    ``Projection.omega_age`` reads the point's sex's, where :mod:`~.CI_KR_S` found it in
    every call with pandas; 110 for both sexes as shipped.  The least age of rate 1,
    whatever the order of the file's rows, which this reads in any order, as
    ``CI_KR_SEC`` has read it since its E step (KRLIB-SEC-PLAN.md §6.3, *Record — M5*,
    *Departures* 18).  Asks :func:`mort_age_first` first, which checks the table and holds
    each sex to a rate of 1 at some age, so each sex has one.
    """
    mort_age_first()
    tbl = mort_table().reset_index()
    ages = pd.to_numeric(tbl["age"]).to_numpy(dtype="int64")         # noqa: F821
    rates = pd.to_numeric(tbl["mort_rate"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.zeros(2, dtype="int64")                                 # noqa: F821
    for s, sex in enumerate(("M", "F")):
        least = -1
        for i in range(len(sexes)):
            if sexes[i] == sex and rates[i] >= 1.0 and (least < 0 or ages[i] < least):
                least = int(ages[i])
        out[s] = least
    return out


def ci_incidence_array():
    """The incidence rates by sex, attained 보험나이 and cause, from
    *ci_incidence_table.csv*: float64 [sex, age, cause].

    Row ``s`` is a sex, M 0 and F 1, as :func:`sex_code` numbers each point's; the second
    index ``a - first`` the attained age ``a``, ``first`` being :func:`ci_age_first`, 15 as
    shipped, the table's ages alone, to :func:`ci_age_last`, 86 wide as shipped; and the
    third the cause, cancer 0, ami 1, stroke 2, other 3 and ltc 4, the order
    :mod:`~.CI_KR_S` sums the five in, which ``Projection``'s cause codes, ``CANCER`` to
    ``LTC``, number them by.  ``Projection.ci_rate_at_age``, its one reader, reads it at the
    point's sex, the age less the first and the cause, refusing a cause outside the five
    and an age outside the table before it reads, naming the point.  Asks
    :func:`ci_age_first` first, which checks the table: each sex and cause runs over every
    age from the first to the last, one row an age, so no cell is padding, and each rate is
    a number from 0 to 1.  The age-100 rows are held and never read, CI cover ending at
    the 100세 계약해당일.
    """
    first = ci_age_first()
    last = ci_age_last()
    tbl = ci_incidence_table().reset_index()
    ages = pd.to_numeric(tbl["age"]).to_numpy(dtype="int64")         # noqa: F821
    rates = pd.to_numeric(tbl["ci_rate"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    causes = tbl["cause"].tolist()
    out = np.full((2, last - first + 1, 5), np.nan)                  # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), ages[i] - first,
            ("cancer", "ami", "stroke", "other", "ltc").index(causes[i])] = rates[i]
    return out


def lapse_table_array():
    """The 표준형 surrender rates by policy year, from *lapse_table.csv*: float64 [year].

    Element ``y - 1`` is the policy year ``y``'s ``lapse_rate``, the table's years from its
    first, 1, to :func:`lapse_last_year`, 7 wide as shipped, the last the level tail every
    later year reads.  No element is padding: :func:`lapse_last_year`, which it asks first,
    holds the years to 1 and every year up to the last, one row a year, and each rate to a
    number from 0 to 1.  ``Projection.lapse_rate_base``, its one reader, reads it at the
    year less 1 after :mod:`~.CI_KR_S`'s clamp to the table's years, where
    :mod:`~.CI_KR_S` read the table by ``.loc`` in every call.
    """
    last = lapse_last_year()
    tbl = lapse_table().reset_index()
    years = pd.to_numeric(tbl["policy_year"]).to_numpy(dtype="int64")  # noqa: F821
    rates = pd.to_numeric(tbl["lapse_rate"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full(last, np.nan)                                      # noqa: F821
    for i in range(len(years)):
        out[years[i] - 1] = rates[i]
    return out


def point_id():
    """The ``point_id`` of every model point, in table order: int64 [point].

    ``Projection`` is indexed by position, ``idx``, so this is how a projection names its
    point: ``Projection.point_id()`` is the element at ``idx``, and every refusal quotes
    it.  Read by value, so that a label written ``3.0`` is 3, and refused when it is first
    read, naming every label at fault, where one is not a whole number, text and a blank
    among them, or is ``2**53`` or more in size: the labels are the table's keys, which
    the companion's ``point_id`` names.  A projection that names no point reads no label,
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


def sex_code():
    """The row of the mortality and the incidence tables each model point's sex selects:
    int64 [point], 0 for M and 1 for F.

    The key :mod:`~.CI_KR_S` reads *mort_table.csv* and *ci_incidence_table.csv* by,
    numbered as :func:`mort_table_array`, :func:`omega_age` and
    :func:`ci_incidence_array` number the two sexes, and as :mod:`~.CI_KR_S`'s
    ``breast_share`` compares it, ``sex() == "F"``, 1.  :func:`model_point_table` has
    refused any other sex, so every point has one of the two.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def is_scope_all():
    """1 where a model point's ``first_year_scope`` is ``all``, every first-year claim a 감액,
    else 0: int64 [point].

    :mod:`~.CI_KR_S`'s comparison, ``first_year_scope() == "all"``, made element by
    element, exactly; :func:`model_point_table` has refused a scope other than ``breast``
    and ``all``.
    """
    scopes = model_point_table()["first_year_scope"].tolist()
    out = np.zeros(len(scopes), dtype="int64")                       # noqa: F821
    for i in range(len(scopes)):
        out[i] = 1 if scopes[i] == "all" else 0
    return out


def is_log_linear():
    """1 where a model point's ``lapse_basis`` is ``log_linear``, the 원칙모형, else 0: int64
    [point].

    :mod:`~.CI_KR_S`'s comparison, ``lapse_basis() == "log_linear"``, made element by
    element, exactly; :func:`model_point_table` has refused a basis other than
    ``log_linear`` and ``table``.
    """
    bases = model_point_table()["lapse_basis"].tolist()
    out = np.zeros(len(bases), dtype="int64")                        # noqa: F821
    for i in range(len(bases)):
        out[i] = 1 if bases[i] == "log_linear" else 0
    return out


def issue_age():
    """The 가입나이 of every model point, in 보험나이: int64 [point].

    Read as :mod:`~.CI_KR_S` reads it, ``int`` of the number; :func:`model_point_table` has
    refused one that is not a whole number below ``2**53`` in size, so none is cut.
    """
    return pd.to_numeric(model_point_table()["issue_age"]).to_numpy(  # noqa: F821
        dtype="int64")


def prem_term():
    """The 보험료 납입기간 of every model point in years, 0 for 전기납: int64 [point], read as
    :func:`issue_age` is."""
    return pd.to_numeric(model_point_table()["prem_term"]).to_numpy(  # noqa: F821
        dtype="int64")


def pol_loan_year():
    """The policy year at whose anniversary each model point's 보험계약대출 is drawn, 0 for
    none: int64 [point], read as :func:`issue_age` is."""
    return pd.to_numeric(model_point_table()["pol_loan_year"]).to_numpy(  # noqa: F821
        dtype="int64")


def duration_mth():
    """The ``duration_mth`` of every model point, in whole months: int64 [point].

    :func:`model_point_table` has checked that each is whole and below ``2**53`` in size,
    so a duration written as ``300.0`` is the int 300.
    """
    return pd.to_numeric(model_point_table()["duration_mth"]).to_numpy(  # noqa: F821
        dtype="int64")


def sum_assured():
    """The 보험가입금액 of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["sum_assured"]).to_numpy(  # noqa: F821
        dtype="float64")


def premium_annual():
    """The annual 영업보험료 of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["premium_annual"]).to_numpy(  # noqa: F821
        dtype="float64")


def accel_rate():
    """The 선지급 비율 of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["accel_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def cv_floor_ratio():
    """The 저해지 suppression factor ``k`` of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["cv_floor_ratio"]).to_numpy(  # noqa: F821
        dtype="float64")


def resid_floor_mult():
    """The 계약자적립금 floor multiple of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["resid_floor_mult"]).to_numpy(  # noqa: F821
        dtype="float64")


def waiver_rate():
    """The 장해 50%+ 납입면제 incidence of every model point, annual: float64 [point]."""
    return pd.to_numeric(model_point_table()["waiver_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def pol_loan_util():
    """The share of the 보험계약대출 room each model point draws: float64 [point]."""
    return pd.to_numeric(model_point_table()["pol_loan_util"]).to_numpy(  # noqa: F821
        dtype="float64")


def mort_adj():
    """The multiplier on the table mortality rate of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["mort_adj"]).to_numpy(  # noqa: F821
        dtype="float64")


def ci_adj():
    """The multiplier on the monthly CI decrement of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["ci_adj"]).to_numpy(  # noqa: F821
        dtype="float64")


def mort_ci_factor():
    """The post-CI mortality multiple of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["mort_ci_factor"]).to_numpy(  # noqa: F821
        dtype="float64")


def prem_int_rate():
    """The 예정이율 each model point was issued at: float64 [point]."""
    return pd.to_numeric(model_point_table()["prem_int_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def i_loan():
    """The 보험계약대출이율 of each model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["i_loan"]).to_numpy(  # noqa: F821
        dtype="float64")


def policy_count():
    """The ``policy_count`` of every model point: float64 [point].

    :func:`model_point_table` has checked it: a number, zero or more.
    """
    return pd.to_numeric(model_point_table()["policy_count"]).to_numpy(  # noqa: F821
        dtype="float64")


def waived_frac_init():
    """The 장해 50%+ waived share of the pre-CI count each model point carries at the
    valuation instant: float64 [point]."""
    return pd.to_numeric(model_point_table()["waived_frac_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def loan_pp_init():
    """The 보험계약대출 balance each model point carries at the valuation instant: float64
    [point]."""
    return pd.to_numeric(model_point_table()["loan_pp_init"]).to_numpy(  # noqa: F821
        dtype="float64")


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

ci_cohort_file = "ci_cohort_sec.csv"

mort_table_file = "mort_table.csv"

ci_incidence_file = "ci_incidence_table.csv"

lapse_table_file = "lapse_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
