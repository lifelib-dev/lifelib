# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The five input CSVs are read here, **once per model**, and referenced from
:mod:`~.Medical_JP_SEC.Projection` as ``data``. :mod:`~.Medical_JP_SEC.Projection` is
parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized
Space reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/medical/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so
a diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Medical_JP_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Four of the tables are Medical_JP_S's.** The mortality, lapse, incidence and
length-of-stay tables are the files :mod:`~.Medical_JP_S` reads, read here in place by
:mod:`~.Medical_JP_S`'s own readers: one copy of each table serves both models, so an
edit to one reaches both. The model point table, ``model_point_table_sec.csv``, is this
model's own; it sits beside :mod:`~.Medical_JP_S`'s ``model_point_table.csv``, which this
model never opens. No companion file is needed: every opening state is a scalar column.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

=====================  ===========================  ==========================
Reference              Cells                        File
=====================  ===========================  ==========================
model_point_file       model_point_table()          model_point_table_sec.csv
mort_table_file        mort_table()                 mort_table.csv
lapse_table_file       lapse_table()                lapse_table.csv
incidence_table_file   incidence_table()            incidence_table.csv
los_table_file         los_table()                  los_table.csv
=====================  ===========================  ==========================

**The model point table is checked as it is read.** Eleven of its columns are the
in-force interface: ``policy_count`` and ``duration_mth``, as in
``basiclife.BasicTerm_SE``, and the nine of a point's opening state, each documented in
``model-sec.md`` with the instant it is measured at. :func:`model_point_table` refuses a
table that lacks one, repeats a ``point_id``, holds a count, a duration or a state no
policy can have, or a policy to be issued more than ``future_horizon_mth`` months after
the valuation date, 120 as shipped: future new business is written over a stated horizon,
so that no frame runs longer than cover from issue plus that horizon. Set to 0, the
Reference refuses future new business altogether. It refuses, too, what
:mod:`~.Medical_JP_S` projects without a word: a flag that is not True or False, or 0 or
1, since ``bool`` of a blank is True and of any text True too; a code that names no
chassis, sex, premium period or premium mode; an issue age that is not a finite number
below ``2**53`` in size; a per-hospitalization limit or a daily amount off the contract's
menu (``product-spec.md``), held to its set as a code is; an aggregate limit, a premium
or a surgery multiple that is not a number in its range. The checks run in turn, and the
first that fails raises, naming the missing column or every point that fails it.
A frame longer than the contract's longest cover and the horizon projects in modelx, but
the compiled model's caches are sized for the shipped 120 months (``spec_sec.py``): a
longer horizon needs ``t`` there raised to 12 x 99 + the horizon + 2 and a rebuild, or a
frame longer than 1,308 months raises ``IndexError`` compiled, naming nothing, at the
first month past the caches.

Whether the contract issues a point's age, chassis and premium period, whether its
aggregate limit is one the contract writes, whether the riders' ledgers lie inside the
caps, and whether a point is still in cover at the valuation date, are rules of the
product, which ``Projection.proj_len`` checks against its own References: the aggregate
limit's menu among them, as a variant of the tests must move it.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat or leave a gap
the projection would read, naming the keys, each span a sex lacks found from the ages it
holds. A value that is blank, text, infinite or outside its range is refused, naming the
file, the column and its lines, whether or not a point reads it: ``Projection.mort_rate``
caps the annual rate with ``min``, which keeps its first argument unless a later one
compares smaller, and no comparison with NaN holds, so the cap is written with its bound
second and a NaN would stay NaN; but an infinity is a number, which the cap reads as 1,
certain death. The check of each table is in the cell a projection asks before it reads
the table: :func:`mort_age_first`, beside :func:`mort_age_last`, for the mortality table;
:func:`lapse_last_year` for the lapse table; :func:`inc_age_first` for the incidence
table; and :func:`los_age_first` for the length-of-stay table. A read below the first age
of the mortality, incidence or length-of-stay table is refused by the one ``Projection``
cell that reads it, naming the point, where :mod:`~.Medical_JP_S`'s lookup raised
``KeyError`` or an empty ``max``.

**The vectors.** The readers return what the files hold, and no
:mod:`~.Medical_JP_SEC.Projection` cell but ``model_point``, a reporting cell, reads them.
The others read the arrays below instead, one element at a time, a model point's attribute
being the element at its position, ``data.issue_age()[idx]``. That is what lets the model
compile to C, as ``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of
int64 or float64, which compiles to a typed memoryview, never one of bools, objects or
text, and each count, extent or bound is an int or a float.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.Medical_JP_S` reads each value: the sex into the row of the mortality
table and of the incidence's sex factors it selects, M 0 and F 1; the chassis and the
premium-paying period into a flag each; and each flag column, True or False or 0 or 1 as
read, into an int, ``bool`` of the value as :mod:`~.Medical_JP_S` reads it. The premium
mode stays text: no formula reads it (``Projection.prem_mode``). And each table keyed by
more than a number becomes an integer-indexed array: the mortality table, keyed by sex and
age, is tabled by sex and held from its first age, so that the index is the attained age
less the first, each sex's terminal age beside it; the lapse table is a vector by policy
year; the incidence table is held band by band, in its rows' order, each column a vector
and the sex factors a table by sex; and the length-of-stay table is held by band, in the
order the bands first appear, each band's stay lengths and their probabilities a row of a
table, in the file's order, beside the band's lower edge and its number of stays:

==============================  =======  ==================  ==============================
Cells                           dtype    Shape               From
==============================  =======  ==================  ==============================
point_id()                      int64    [point]             the table's index
issue_age()                     int64    [point]             ``issue_age``
sex_code()                      int64    [point]             ``sex``: 0 for M, 1 for F
is_teiki()                      int64    [point]             ``chassis``, 1 where ``teiki``
is_short_pay()                  int64    [point]             ``prem_period``, 1 where
                                                             ``to_65``
daily_amount()                  float64  [point]             ``daily_amount``
limit_per_hosp()                int64    [point]             ``limit_per_hosp``
limit_agg()                     float64  [point]             ``limit_agg``
premium()                       float64  [point]             ``premium``
surg_mult_ih()                  float64  [point]             ``surg_mult_ih``
surg_mult_op()                  float64  [point]             ``surg_mult_op``
min_days_5()                    int64    [point]             ``min_days_5``, 0/1
adv_rider()                     int64    [point]             ``adv_rider``, 0/1
lump_rider()                    int64    [point]             ``lump_rider``, 0/1
tokusoku_3dis()                 int64    [point]             ``tokusoku_3dis``, 0/1
waiver_3dis()                   int64    [point]             ``waiver_3dis``, 0/1
surg_after_limit()              int64    [point]             ``surg_after_limit``, 0/1
policy_count()                  float64  [point]             ``policy_count``
duration_mth()                  int64    [point]             ``duration_mth``
lapse_cum_init()                float64  [point]             ``lapse_cum_init``
cohort_frac_init()              float64  [point]             ``cohort_frac_init``
agg_days_dis_init()             float64  [point]             ``agg_days_dis_init``
agg_days_acc_init()             float64  [point]             ``agg_days_acc_init``
adv_paid_init()                 float64  [point]             ``adv_paid_init``
adv_exhausted_init()            int64    [point]             ``adv_exhausted_init``, 0/1
lump_count_init()               float64  [point]             ``lump_count_init``
lump_exhausted_init()           int64    [point]             ``lump_exhausted_init``, 0/1
waived_init()                   float64  [point]             ``waived_init``
mort_age_first()                int      scalar              *mort_table.csv*, checked
mort_age_last()                 int64    [sex]               *mort_table.csv*
mort_table_array()              float64  [sex, age]          *mort_table.csv*
lapse_last_year()               int      scalar              *lapse_table.csv*, checked
lapse_table_array()             float64  [policy year]       *lapse_table.csv*
inc_age_first()                 int      scalar              *incidence_table.csv*,
                                                             checked
inc_rate_max()                  float    scalar              *incidence_table.csv*
inc_band_count()                int      scalar              *incidence_table.csv*
inc_age_start()                 int64    [band]              ``age_start``
inc_juryoritsu_per_100k()       float64  [band]              ``juryoritsu_per_100k``
inc_alos_days()                 float64  [band]              ``alos_days``
inc_factor()                    float64  [sex, band]         ``inc_factor_m`` and
                                                             ``inc_factor_f``
los_age_first()                 int      scalar              *los_table.csv*, checked
los_band_count()                int      scalar              *los_table.csv*
los_band_start()                int64    [stay band]         ``band_start``
los_stay_count()                int64    [stay band]         *los_table.csv*
los_stay_max()                  int      scalar              *los_table.csv*
los_stay_days()                 int64    [stay band, stay]   ``stay_days``
los_prob()                      float64  [stay band, stay]   ``prob``
==============================  =======  ==================  ==============================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Medical_JP_SEC.Projection`. The compiler types an array cell as a memoryview only
once it has seen that every use of it, in either Space, is an element read: one ``len()``,
slice, loop over it or numpy call on it anywhere, and the cell compiles as a Python object.
So an array derived here reads the table's column, never another cell's array, and a width
comes from a table or a count cell.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53``
in size, when :func:`point_id` is first read, as a refusal reads it; and an issue age or a
duration that is not below ``2**53`` in size, by :func:`model_point_table` itself, which
numpy would otherwise cast to the least int64 without a word. A fraction of a year of an
issue age truncates, as :mod:`~.Medical_JP_S`'s ``int`` truncates it. Each padded array
pads what no file holds, NaN where it holds floats and 0 where it holds ints, and its
readers read inside what the file holds alone: the mortality rates below the table's first
age and past a sex's terminal age, the lapse rate of policy year 0, and a band's stays past
its number of them.

.. rubric:: The mortality table is a proxy, and deliberately so

``mort_table.csv`` is :mod:`~.Medical_JP_S`'s **[std]** construction, the library-wide
canonical proxy for 第三分野標準生命表2018, anchored on rates read from the published table
[REG-R18] and log-linear between them, because the publisher's terms prohibit reproducing
the table itself [REG-R21]; :mod:`~.Medical_JP_S`'s ``Data`` docstring gives the
construction. Its terminal ages, 116 male and 118 female, close each sex's frame. The
table is a **valuation** table whose margin runs the wrong way for a best estimate on a
morbidity product, which is why ``Projection.mort_be_factor`` scales it **up**.

.. rubric:: The morbidity tables are constructions on public statistics

``incidence_table.csv`` and ``los_table.csv`` are :mod:`~.Medical_JP_S`'s constructions on
患者調査, a 基幹統計 of 厚生労働省, whose ``Data`` docstring gives them: 入院受療率 per
100,000 converted to an incidence through the 平均在院日数, ``inc = (juryoritsu /
100,000) x 365 / alos``, an explicit **[std]** step, and a five-band length-of-stay
distribution per broad age band solved so that each band's mean is the sourced
平均在院日数. To swap in a company basis, replace the CSVs with same-schema files, or point
the ``*_file`` References at different names, and clear the cache; the change reaches
:mod:`~.Medical_JP_S` too, which reads the same files.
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

    Indexed by ``point_id``.  Eleven columns are the in-force interface:
    ``policy_count`` and ``duration_mth``, the completed policy months at the valuation
    date, as in ``basiclife.BasicTerm_SE``, and the nine of a point's opening state.  The
    rest are :mod:`~.Medical_JP_S`'s, but ``pols_if_init``, which ``policy_count``
    replaces, and ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs``,
    which record where the generator took each shipped row from and which no formula
    reads.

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
    6. each of ``min_days_5``, ``adv_rider``, ``lump_rider``, ``tokusoku_3dis``,
       ``waiver_3dis`` and ``surg_after_limit`` is True or False, or 0 or 1, as read.
       :mod:`~.Medical_JP_S` reads each with ``bool``, and ``bool`` of a blank, NaN, is
       True, and of any text, ``"False"`` and ``"0"`` among it, True too; and one text
       cell makes the whole column text as it is read, so every cell of such a column is
       named;
    7. ``chassis`` is shushin or teiki, ``sex`` M or F, ``prem_period`` whole_life or
       to_65 and ``prem_mode`` monthly, semiannual or annual;
    8. ``issue_age`` is a finite number below ``2**53`` in size, which
       :mod:`~.Medical_JP_S` reads with ``int``;
    9. ``limit_per_hosp`` is one the contract writes, 60 or 120 days, and
       ``daily_amount`` one of its menu, 3,000, 5,000, 8,000, 10,000, 12,000 or 15,000 yen
       (``product-spec.md``), as each code of rule 7 is one of its set;
    10. ``limit_agg`` is a number above 0, the days each limb's ledger may reach, which
        ``Projection.proj_len`` holds to the contract's menu; ``premium`` a number above
        0, the premium every policy pays or has paid; and ``surg_mult_ih`` and
        ``surg_mult_op`` numbers, zero or more;
    11. the opening state is a number in its range: ``lapse_cum_init``, the share of the
        issued cohort lapsed, ``cohort_frac_init``, its share in force, and
        ``waived_init``, a share of the policies in force, each from 0 to 1;
        ``agg_days_dis_init`` and ``agg_days_acc_init``, days per surviving policy, each
        from 0 to the point's ``limit_agg``; ``adv_paid_init`` and ``lump_count_init``,
        yen and payments per surviving policy, each zero or more, which
        ``Projection.proj_len`` holds to the caps; and ``adv_exhausted_init`` and
        ``lump_exhausted_init``, each 0 or 1;
    12. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue values: 0
        for every share, ledger and flag, but 1 for the cohort's share in force;
    13. a rider's ledger and its flag are 0 unless the rider is attached:
        ``adv_paid_init`` and ``adv_exhausted_init`` unless ``adv_rider``,
        ``lump_count_init`` and ``lump_exhausted_init`` unless ``lump_rider``.

    The waived share needs no 特則: the base contract's disability waiver can put a policy
    on waiver, though :mod:`~.Medical_JP_S` gives that waiver no incidence.  Both day
    ledgers at ``limit_agg`` is :mod:`~.Medical_JP_S`'s last month of cover, which
    ``Projection.term_rate`` ends at the close of month 0, and is read.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    state = ("lapse_cum_init", "cohort_frac_init", "agg_days_dis_init",
             "agg_days_acc_init", "adv_paid_init", "adv_exhausted_init",
             "lump_count_init", "lump_exhausted_init", "waived_init")
    read = ("point_id", "policy_count", "duration_mth", *state, "chassis", "issue_age",
            "sex", "daily_amount", "limit_per_hosp", "limit_agg", "prem_period", "premium",
            "prem_mode", "surg_mult_ih", "surg_mult_op", "min_days_5", "adv_rider",
            "lump_rider", "tokusoku_3dis", "waiver_3dis", "surg_after_limit")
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
    for column in ("min_days_5", "adv_rider", "lump_rider", "tokusoku_3dis",
                   "waiver_3dis", "surg_after_limit"):
        flag = table[column].map(
            lambda v: isinstance(v, (bool, np.bool_))                # noqa: F821
            or (isinstance(v, (int, float, np.integer, np.floating))  # noqa: F821
                and (v == 0 or v == 1)))
        bad = table.index[~flag.astype(bool)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be True or False, or 0 or 1; it is "
                             f"not at point_id {bad}")
    for column, codes in (("chassis", ("shushin", "teiki")), ("sex", ("M", "F")),
                          ("prem_period", ("whole_life", "to_65")),
                          ("prem_mode", ("monthly", "semiannual", "annual"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    age = pd.to_numeric(table["issue_age"], errors="coerce")         # noqa: F821
    bad = table.index[~((age > -float("inf")) & (age < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: issue_age must be a finite number; it is not at "
                         f"point_id {bad}")
    bad = table.index[~(age.abs() < 2.0 ** 53)].tolist()
    if bad:
        raise ValueError(f"{name}: issue_age must be below 2**53 in size; it is not at "
                         f"point_id {bad}")
    for column, menu, what in (
            ("limit_per_hosp", (60, 120), "60 or 120 days"),
            ("daily_amount", (3000, 5000, 8000, 10000, 12000, 15000),
             "3000, 5000, 8000, 10000, 12000 or 15000 yen")):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~v.isin(menu)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {what}; it is not at point_id "
                             f"{bad}")
    numbers = {}
    for column, above, what in (("limit_agg", True, "a number above 0"),
                                ("premium", True, "a number above 0"),
                                ("surg_mult_ih", False, "a number, zero or more"),
                                ("surg_mult_op", False, "a number, zero or more")):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        low = (v > 0) if above else (v >= 0)
        bad = table.index[~(low & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {what}; it is not at point_id "
                             f"{bad}")
        numbers[column] = v
    values = {}
    for column in ("lapse_cum_init", "cohort_frac_init", "waived_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
        values[column] = v
    for column in ("agg_days_dis_init", "agg_days_acc_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= numbers["limit_agg"]))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to the point's "
                             f"limit_agg; it is not at point_id {bad}")
        values[column] = v
    for column in ("adv_paid_init", "lump_count_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, zero or more; it is not "
                             f"at point_id {bad}")
        values[column] = v
    for column in ("adv_exhausted_init", "lump_exhausted_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v == 0) | (v == 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or 1; it is not at point_id "
                             f"{bad}")
        values[column] = v
    for column in state:
        issued = 1 if column == "cohort_frac_init" else 0
        bad = table.index[(months <= 0) & (values[column] != issued)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {issued} on a policy not yet in "
                             f"force, duration_mth 0 or less; it is not at point_id {bad}")
    for rider, columns in (("adv_rider", ("adv_paid_init", "adv_exhausted_init")),
                           ("lump_rider", ("lump_count_init", "lump_exhausted_init"))):
        attached = table[rider].map(bool).astype(bool)
        for column in columns:
            bad = table.index[~attached & (values[column] != 0)].tolist()
            if bad:
                raise ValueError(f"{name}: {column} must be 0 unless {rider} is attached; "
                                 f"it is not at point_id {bad}")
    return table


def mort_table():
    """The **[std]** mortality construction by sex and age, from *mort_table.csv*.

    :mod:`~.Medical_JP_S`'s reader, unchanged; :func:`mort_age_first` checks the table.
    Not a copy of 第三分野標準生命表2018, whose publisher's terms forbid redistribution:
    the library-wide canonical **[std]** construction, log-linear between the sourced
    anchors and exact at every one of them, including the table's terminal ages.  Read as
    the *valuation* rate; ``Projection.mort_be_factor`` turns it into a best estimate.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def lapse_table():
    """The **[std]** annual lapse rates by policy year, from *lapse_table.csv*.

    The key column ``policy_year`` is the **contractual, 1-based** label, read at
    ``Projection.policy_year(t)`` on the policy clock; the rate is the **annual** one the
    table is quoted in.  Policy years beyond the last row take that row.
    :mod:`~.Medical_JP_S`'s reader, unchanged; :func:`lapse_last_year` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="policy_year")     # noqa: F821


def incidence_table():
    """入院受療率 and 平均在院日数 by age band, from *incidence_table.csv*.

    Indexed by ``age_start``, the lower edge of the five-year band.  ``alos_days``
    repeats the broad-band 平均在院日数 that the five-year band falls in, and
    ``inc_factor_m`` and ``inc_factor_f`` are the **[std]** sex factors on incidence.
    :mod:`~.Medical_JP_S`'s reader, unchanged; :func:`inc_age_first` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / incidence_table_file, index_col="age_start")   # noqa: F821


def los_table():
    """The **[std]** length-of-stay distribution, from *los_table.csv*.

    Five ``stay_days`` bands per broad age band, keyed by ``band_start``, with ``prob``
    solved so the row mean equals the sourced 平均在院日数 for that band.
    :mod:`~.Medical_JP_S`'s reader, unchanged; :func:`los_age_first` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / los_table_file,                                # noqa: F821
        index_col=["band_start", "stay_days"])


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` asks it before it reads the table, and
    ``Projection.omega_age`` asks :func:`mort_age_last`, so a table it cannot read is
    refused before any value of it is.  The rules, each over the whole table, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53``
       in size, which an int64 key cannot hold whole beyond;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs from the table's first age to its own last, one row an age, none
       below 0: a projection reads a rate at each attained age from the issue age, which
       the table's first must reach for either sex, to the sex's terminal age, which
       closes its frame, 116 male and 118 female as shipped.  Every fault is named in one
       message: an age below 0 and an age a sex repeats each with its lines, and each span
       of ages a sex lacks, found from the ages the sex holds;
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
    first = int(kept.min())
    for s in ("M", "F"):
        group = ((tbl["sex"] == s) & (ages >= 0)).to_numpy()
        run = ages[group]
        for a in sorted(set(run[run.duplicated()])):
            faults.append(f"sex {s}, age {a} repeats on lines "
                          f"{lines[group & (ages == a).to_numpy()].tolist()}")
        held = sorted(set(run))
        if not held:
            faults.append(f"no line holds sex {s}")
            continue
        spans = [] if held[0] == first else [(first, held[0] - 1)]
        spans += [(a + 1, b - 1) for a, b in zip(held, held[1:]) if b > a + 1]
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
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, by sex: int64 [sex], M 0
    and F 1, read once :func:`mort_age_first` has checked the table.

    ``Projection.omega_age`` reads the element of the point's sex,
    :mod:`~.Medical_JP_S`'s ``index.max()`` of the point's sex: 116 male and 118 female as
    shipped, the terminal ages that close each sex's frame.  At stage ``E`` it was a
    Series by sex; it is a vector here, read at the sex's code, as every vector is.
    :func:`mort_age_first` has checked that each sex holds a row.
    """
    mort_age_first()
    tbl = mort_table().reset_index()
    ages = pd.to_numeric(tbl["age"], errors="coerce").astype("int64")  # noqa: F821
    last = ages.groupby(tbl["sex"]).max()
    out = np.zeros(2, dtype="int64")                                 # noqa: F821
    for s in range(2):
        out[s] = int(last.loc[("M", "F")[s]])
    return out


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate`` asks it before it reads the table, and reads every later
    policy year at it, :mod:`~.Medical_JP_S`'s ``tbl.index.max()``.  The rules, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1: each policy
    year is a whole number, read by its value, below ``2**53`` in size; the years run from
    1, one row a year, without a gap or a repeat, since each policy year from the first is
    read, every fault named in one message, a year below 1 and a repeated one each with
    its lines, and each span the table lacks, found from the years it holds; and each
    ``lapse_rate`` is a number from 0 to 1, a probability: past 1 the monthly rate has no
    real value, which :mod:`~.Medical_JP_S` meets as a complex count a month later.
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
    spans = [] if not held or held[0] == 1 else [(1, held[0] - 1)]
    spans += [(a + 1, b - 1) for a, b in zip(held, held[1:]) if b > a + 1]
    if not held:
        spans = [(1, 1)]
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


def inc_age_first():
    """The lowest band edge *incidence_table.csv* holds, the table checked first.

    ``Projection.inc_band`` asks it before it reads the table, and refuses an attained
    age below it, naming the point; above it every age falls in the band whose edge is the
    highest at or below it, :mod:`~.Medical_JP_S`'s ``max``, the last band running on to
    every older age.  The rules, the first that fails raising ``ValueError`` and naming
    the lines, the header line 1:

    1. each ``age_start`` is a whole number, read by its value, below ``2**53`` in size;
    2. no ``age_start`` appears twice;
    3. each ``juryoritsu_per_100k``, ``inc_factor_m`` and ``inc_factor_f`` is a number,
       zero or more, the prevalence and the sex factors the incidence multiplies;
    4. each ``alos_days`` is a number above 0, the mean stay the prevalence is divided by.
    """
    name = incidence_table_file                                      # noqa: F821
    tbl = incidence_table().reset_index()
    lines = tbl.index + 2
    edges = pd.to_numeric(tbl["age_start"], errors="coerce")         # noqa: F821
    bad = lines[(~(edges % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age_start must be a whole number; it is not on line "
                         f"{bad}")
    bad = lines[(~(edges.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age_start must be below 2**53 in size; it is not on "
                         f"line {bad}")
    keys = edges.astype("int64")
    faults = []
    for a in sorted(set(keys[keys.duplicated()])):
        faults.append(f"age_start {a} is on lines {lines[(keys == a).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each age_start must have one row; " + "; ".join(faults))
    for column in ("juryoritsu_per_100k", "inc_factor_m", "inc_factor_f"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, zero or more; it is not "
                             f"on line {bad}")
    v = pd.to_numeric(tbl["alos_days"], errors="coerce")             # noqa: F821
    bad = lines[(~((v > 0) & (v < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: alos_days must be a number above 0; it is not on line "
                         f"{bad}")
    return int(keys.min())


def inc_rate_max():
    """The largest annual incidence *incidence_table.csv* gives, over every band and both
    sexes, the table checked first (:func:`inc_age_first`).

    Each band's rate as ``Projection.inc_rate_base`` computes it, ``(juryoritsu / 100,000)
    x 365 / alos x f_sex``, in its order, so that no point's unloaded incidence passes it:
    the 90+ band's male rate, 0.6452 a year as shipped.
    ``Projection.proj_len`` reads it to refuse a loading under which a month's incidence
    on a limb could pass 1, where a day ledger would outrun its limit.
    """
    inc_age_first()
    tbl = incidence_table()
    factor = tbl[["inc_factor_m", "inc_factor_f"]].astype(float).max(axis=1)
    rate = (tbl["juryoritsu_per_100k"].astype(float) / 100000.0 * 365.0
            / tbl["alos_days"].astype(float) * factor)
    return float(rate.max())


def los_age_first():
    """The lowest band edge *los_table.csv* holds, the table checked first.

    ``Projection.los_band`` asks it before it reads the table, and refuses an attained age
    below it, naming the point; above it every age falls in the band whose edge is the
    highest at or below it, :mod:`~.Medical_JP_S`'s ``max``.  The rules, the first that
    fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``band_start`` and ``stay_days`` is a whole number, read by its value, below
       ``2**53`` in size;
    2. no ``band_start`` and ``stay_days`` appear together twice;
    3. each ``stay_days`` is above 0, a stay of whole days;
    4. each ``prob`` is a number from 0 to 1, a probability;
    5. each band's probabilities sum to 1, to ``los_prob_tol``, 1e-12, as
       :mod:`~.Medical_JP_S`'s notes say they do: every expected stay, and through it every
       hospital claim and every day a ledger counts, weights the stay lengths by them.
       ``los_prob_tol`` must itself be a finite number, refused by name before the sums are
       compared: at infinity no band could fail the rule, and at NaN or minus infinity
       every band would.
    """
    name = los_table_file                                            # noqa: F821
    tbl = los_table().reset_index()
    lines = tbl.index + 2
    keys = {}
    for column in ("band_start", "stay_days"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~(v % 1 == 0)).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not on line "
                             f"{bad}")
        bad = lines[(~(v.abs() < 2.0 ** 53)).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not on "
                             f"line {bad}")
        keys[column] = v.astype("int64")
    pairs = pd.MultiIndex.from_arrays([keys["band_start"], keys["stay_days"]])  # noqa: F821
    faults = []
    for b, g in sorted(set(pairs[pairs.duplicated()])):
        at = ((keys["band_start"] == b) & (keys["stay_days"] == g)).to_numpy()
        faults.append(f"band_start {b}, stay_days {g} is on lines {lines[at].tolist()}")
    if faults:
        raise ValueError(f"{name}: each band_start and stay_days must have one row; "
                         + "; ".join(faults))
    bad = lines[(~(keys["stay_days"] > 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: stay_days must be above 0; it is not on line {bad}")
    probs = pd.to_numeric(tbl["prob"], errors="coerce")              # noqa: F821
    bad = lines[(~((probs >= 0) & (probs <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: prob must be a number from 0 to 1; it is not on line "
                         f"{bad}")
    if not los_prob_tol - los_prob_tol == 0.0:                       # noqa: F821
        raise ValueError(f"los_prob_tol must be a finite number, not "
                         f"{float(los_prob_tol)}")                   # noqa: F821
    faults = []
    for b in sorted(set(keys["band_start"])):
        at = (keys["band_start"] == b).to_numpy()
        total = sum(float(p) for p in probs[at])
        if not abs(total - 1.0) <= los_prob_tol:                     # noqa: F821
            faults.append(f"band_start {b} sums to {total!r}")
    if faults:
        raise ValueError(f"{name}: each band's probabilities must sum to 1, within "
                         f"{los_prob_tol!r}; " + "; ".join(faults))  # noqa: F821
    return int(keys["band_start"].min())


def point_id():
    """The ``point_id`` of every model point, in table order: int64 [point].

    ``Projection`` is indexed by position, ``idx``, so this is how a projection names its
    point: ``Projection.point_id()`` is the element at ``idx``, and every refusal quotes
    it.  Read by value, so that a label written ``3.0`` is 3, and refused when it is first
    read, naming every label at fault, where one is not a whole number, text and a blank
    among them, or is ``2**53`` or more in size.  A projection that names no point reads no
    label, and runs.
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

    Read as :mod:`~.Medical_JP_S` reads it, ``int`` of the number, which truncates a
    fraction; :func:`model_point_table` has refused one that is not a finite number below
    ``2**53`` in size.
    """
    ages = pd.to_numeric(model_point_table()["issue_age"])           # noqa: F821
    return ages.to_numpy(dtype="int64")


def sex_code():
    """The row of the mortality table and of the incidence's sex factors each model point's
    sex selects: int64 [point], 0 for M and 1 for F.

    The key :mod:`~.Medical_JP_S` reads *mort_table.csv* and *incidence_table.csv*'s
    factor columns by, numbered as :func:`mort_table_array`, :func:`mort_age_last` and
    :func:`inc_factor` number the two sexes.  :func:`model_point_table` has refused any
    other sex, and :func:`mort_age_first` holds every sex to a whole run of ages.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def is_teiki():
    """1 where a model point's ``chassis`` is ``teiki``, the ten-year renewable 定期 flag,
    else 0: int64 [point].

    :mod:`~.Medical_JP_S`'s comparison, ``chassis() == "teiki"``, made element by element,
    exactly; :func:`model_point_table` has refused a chassis other than ``shushin`` and
    ``teiki``.
    """
    chassis = model_point_table()["chassis"].tolist()
    out = np.zeros(len(chassis), dtype="int64")                      # noqa: F821
    for i in range(len(chassis)):
        out[i] = 1 if chassis[i] == "teiki" else 0
    return out


def is_short_pay():
    """1 where a model point's ``prem_period`` is ``to_65``, the 65歳払済 variant, else 0:
    int64 [point].

    :mod:`~.Medical_JP_S`'s comparison, ``prem_period_type() == "to_65"``, made element by
    element, exactly; :func:`model_point_table` has refused a period other than
    ``whole_life`` and ``to_65``.
    """
    periods = model_point_table()["prem_period"].tolist()
    out = np.zeros(len(periods), dtype="int64")                      # noqa: F821
    for i in range(len(periods)):
        out[i] = 1 if periods[i] == "to_65" else 0
    return out


def daily_amount():
    """The 入院給付金日額 of every model point, JPY per day: float64 [point]."""
    return pd.to_numeric(model_point_table()["daily_amount"]).to_numpy(  # noqa: F821
        dtype="float64")


def limit_per_hosp():
    """The 1入院の支払限度日数 of every model point: int64 [point].

    Read as :mod:`~.Medical_JP_S` reads it, ``int`` of the number;
    :func:`model_point_table` has held it to the contract's 60 or 120 days, so it is a
    whole number.
    """
    limits = pd.to_numeric(model_point_table()["limit_per_hosp"])    # noqa: F821
    return limits.to_numpy(dtype="int64")


def limit_agg():
    """The 通算支払限度日数 of every model point, days per limb: float64 [point]."""
    return pd.to_numeric(model_point_table()["limit_agg"]).to_numpy(  # noqa: F821
        dtype="float64")


def premium():
    """The monthly office premium of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["premium"]).to_numpy(   # noqa: F821
        dtype="float64")


def surg_mult_ih():
    """The in-hospital 手術給付金 multiple of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["surg_mult_ih"]).to_numpy(  # noqa: F821
        dtype="float64")


def surg_mult_op():
    """The outpatient 手術給付金 multiple of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["surg_mult_op"]).to_numpy(  # noqa: F821
        dtype="float64")


def min_days_5():
    """Whether each model point has the five-day minimum: int64 [point], 1 or 0.

    The column :func:`model_point_table` has held to True or False, or 0 or 1, as an int:
    1 exactly where :mod:`~.Medical_JP_S`'s ``bool`` of the value is True.
    """
    flags = pd.to_numeric(model_point_table()["min_days_5"])                # noqa: F821
    return flags.to_numpy(dtype="int64")


def adv_rider():
    """Whether each model point has the 先進医療特約: int64 [point], 1 or 0.
    Read as :func:`min_days_5` is."""
    flags = pd.to_numeric(model_point_table()["adv_rider"])                # noqa: F821
    return flags.to_numpy(dtype="int64")


def lump_rider():
    """Whether each model point has the 入院一時金特約: int64 [point], 1 or 0.
    Read as :func:`min_days_5` is."""
    flags = pd.to_numeric(model_point_table()["lump_rider"])                # noqa: F821
    return flags.to_numpy(dtype="int64")


def tokusoku_3dis():
    """Whether each model point has the 三大疾病無制限 特則: int64 [point], 1 or 0.
    Read as :func:`min_days_5` is."""
    flags = pd.to_numeric(model_point_table()["tokusoku_3dis"])                # noqa: F821
    return flags.to_numpy(dtype="int64")


def waiver_3dis():
    """Whether each model point has the 特定三疾病保険料払込免除特則: int64 [point], 1 or 0.
    Read as :func:`min_days_5` is."""
    flags = pd.to_numeric(model_point_table()["waiver_3dis"])                # noqa: F821
    return flags.to_numpy(dtype="int64")


def surg_after_limit():
    """Whether each model point pays in-hospital surgery once ``L1`` is exhausted: int64
    [point], 1 or 0.  Read as :func:`min_days_5` is."""
    flags = pd.to_numeric(model_point_table()["surg_after_limit"])                # noqa: F821
    return flags.to_numpy(dtype="int64")


def policy_count():
    """The ``policy_count`` of every model point: float64 [point].

    :func:`model_point_table` has checked it: a number, zero or more.
    """
    return pd.to_numeric(model_point_table()["policy_count"]).to_numpy(  # noqa: F821
        dtype="float64")


def duration_mth():
    """The ``duration_mth`` of every model point, in whole months: int64 [point].

    :func:`model_point_table` has checked that each is whole and below ``2**53`` in size,
    so a duration written as ``60.0`` is the int 60.
    """
    months = pd.to_numeric(model_point_table()["duration_mth"])      # noqa: F821
    return months.to_numpy(dtype="int64")


def lapse_cum_init():
    """The issued cohort's lapsed share at the valuation date: float64 [point]."""
    return pd.to_numeric(model_point_table()["lapse_cum_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def cohort_frac_init():
    """The issued cohort's share in force at the valuation date: float64 [point]."""
    return pd.to_numeric(model_point_table()["cohort_frac_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def agg_days_dis_init():
    """The 疾病 limb's 通算 ledger at the valuation date, days per surviving
    policy: float64 [point]."""
    return pd.to_numeric(model_point_table()["agg_days_dis_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def agg_days_acc_init():
    """The 災害 limb's 通算 ledger at the valuation date, days per surviving
    policy: float64 [point]."""
    return pd.to_numeric(model_point_table()["agg_days_acc_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def adv_paid_init():
    """The 先進医療 reimbursements paid toward the cap at the valuation date, JPY
    per surviving policy: float64 [point]."""
    return pd.to_numeric(model_point_table()["adv_paid_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def adv_exhausted_init():
    """Whether each point's 先進医療特約 was exhausted before the valuation date,
    1 or 0, as :func:`model_point_table` holds the column: int64 [point]."""
    return pd.to_numeric(model_point_table()["adv_exhausted_init"]).to_numpy(  # noqa: F821
        dtype="int64")


def lump_count_init():
    """The 入院一時金 payments made toward the count at the valuation date, per
    surviving policy: float64 [point]."""
    return pd.to_numeric(model_point_table()["lump_count_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def lump_exhausted_init():
    """Whether each point's 入院一時金 count was used up before the valuation date,
    1 or 0, as :func:`model_point_table` holds the column: int64 [point]."""
    return pd.to_numeric(model_point_table()["lump_exhausted_init"]).to_numpy(  # noqa: F821
        dtype="int64")


def waived_init():
    """The share of the policies in force on 保険料払込免除 at the valuation date: float64 [point]."""
    return pd.to_numeric(model_point_table()["waived_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def mort_table_array():
    """The **[std]** mortality rates by sex and attained age, from *mort_table.csv*:
    float64 [sex, age].

    Row ``s`` is a sex, M 0 and F 1, as :func:`sex_code` numbers each point's, and column
    ``a - first`` the attained age ``a``, ``first`` being :func:`mort_age_first`, 20 as
    shipped: the table's ages alone, from the first to its last, 99 wide as shipped.
    ``basiclife.BasicTerm_SC``'s ``mort_table_array`` pads its table from age 0, so that
    the index is the age; padded so, a table moved whole to far ages, which every frame
    refuses by name, would be as wide as its last age when this cell is asked alone, 16 TiB
    at ``2**40`` (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).  The ages past a
    sex's own terminal age, 117 and 118 for M as shipped, hold NaN, which no formula reads:
    ``Projection.mort_rate_at_age`` reads it at the age less the first, refuses an age
    below the first, naming the point, and reads every age past the sex's terminal age at
    it, as :mod:`~.Medical_JP_S` does.  Asks :func:`mort_age_first` first, which checks the
    table: each sex runs from the first age to its own last, one row an age, so no cell
    between them is padding, and each rate is a number from 0 to 1.  The width is the
    table's own, read from its ages, not :func:`mort_age_last`'s vector, which a Data cell
    reads by element alone.
    """
    first = mort_age_first()
    tbl = mort_table().reset_index()
    ages = pd.to_numeric(tbl["age"]).to_numpy(dtype="int64")         # noqa: F821
    rates = pd.to_numeric(tbl["mort_rate"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.full((2, int(ages.max()) - first + 1), np.nan)          # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), ages[i] - first] = rates[i]
    return out


def lapse_table_array():
    """The annual lapse rate by policy year, from *lapse_table.csv*: float64 [policy
    year].

    Element ``y`` is the rate of policy year ``y``, from 1 to :func:`lapse_last_year`,
    which checks the table first: the years run from 1 without a gap.  Element 0, no
    policy year, holds NaN, which no formula reads: ``Projection.lapse_rate`` reads a
    policy year of cover, 1 or more, at most the last, which it reads every later year at,
    as :mod:`~.Medical_JP_S` does.
    """
    last = lapse_last_year()
    tbl = lapse_table().reset_index()
    years = pd.to_numeric(tbl["policy_year"]).to_numpy(dtype="int64")  # noqa: F821
    rates = pd.to_numeric(tbl["lapse_rate"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full(last + 1, np.nan)                                  # noqa: F821
    out[years] = rates
    return out


def inc_band_count():
    """The number of five-year bands *incidence_table.csv* holds, its rows: an int.

    The incidence table's count: it asks :func:`inc_age_first` first, which checks the
    table, so that ``Projection.inc_band_index``, which scans the bands from it, refuses a
    table it cannot read before it reads a band.  The bands are held row by row, each
    column a vector of this length, in the rows' order: a band's edge is a key the table
    gives, and an array indexed by it would be sized by the largest edge a row names,
    which no rule bounds.
    """
    inc_age_first()
    return int(len(incidence_table()))


def inc_age_start():
    """The lower edge of each band of *incidence_table.csv*, in its rows' order, read by
    value: int64 [band].

    :func:`inc_age_first` has checked that each is a whole number below ``2**53`` in size
    and that none repeats, so an edge written ``40.0`` is 40, as :mod:`~.Medical_JP_S`'s
    ``max`` over the index finds it.
    """
    inc_age_first()
    edges = pd.to_numeric(incidence_table().reset_index()["age_start"])  # noqa: F821
    return edges.to_numpy(dtype="int64")


def inc_juryoritsu_per_100k():
    """The 入院受療率 per 100,000 of each band, in the rows' order: float64 [band]."""
    inc_age_first()
    return pd.to_numeric(incidence_table()["juryoritsu_per_100k"]).to_numpy(  # noqa: F821
        dtype="float64")


def inc_alos_days():
    """The 平均在院日数 each band's prevalence is divided by, in the rows' order: float64
    [band]."""
    inc_age_first()
    return pd.to_numeric(incidence_table()["alos_days"]).to_numpy(   # noqa: F821
        dtype="float64")


def inc_factor():
    """The **[std]** sex factors on incidence, by sex and band: float64 [sex, band].

    Row 0 is ``inc_factor_m`` and row 1 ``inc_factor_f``, M 0 and F 1, as :func:`sex_code`
    numbers each point's sex, each band in the rows' order: :mod:`~.Medical_JP_S` reads the
    column of the point's sex at its band.
    """
    inc_age_first()
    tbl = incidence_table()
    out = np.zeros((2, len(tbl)), dtype="float64")                   # noqa: F821
    for s in range(2):
        column = ("inc_factor_m", "inc_factor_f")[s]
        out[s, :] = pd.to_numeric(tbl[column]).to_numpy(dtype="float64")  # noqa: F821
    return out


def los_band_count():
    """The number of bands *los_table.csv* holds: an int.

    The length-of-stay table's count: it asks :func:`los_age_first` first, which checks
    the table, so that ``Projection.los_band_index``, which scans the bands from it,
    refuses a table it cannot read before it reads a band.
    """
    los_age_first()
    starts = pd.to_numeric(los_table().reset_index()["band_start"])  # noqa: F821
    return int(starts.nunique())


def los_band_start():
    """The lower edge of each band of *los_table.csv*, in the order the bands first
    appear, read by value: int64 [stay band].

    :func:`los_age_first` has checked that each is a whole number below ``2**53`` in size.
    :mod:`~.Medical_JP_S` reads a band as ``los_table().loc[band]``, its rows wherever the
    file holds them, so a band is one edge however its rows lie.
    """
    los_age_first()
    starts = pd.to_numeric(los_table().reset_index()["band_start"])  # noqa: F821
    return pd.unique(starts.to_numpy(dtype="int64"))                 # noqa: F821


def los_stay_count():
    """The number of stay lengths each band of *los_table.csv* holds: int64 [stay band].

    Five in every band as shipped.  The projection's stay sums read a band's stays to its
    count alone, so that a band holding fewer than the widest reads none of the padding
    :func:`los_stay_days` and :func:`los_prob` hold past them.
    """
    los_age_first()
    starts = pd.to_numeric(los_table().reset_index()["band_start"])  # noqa: F821
    starts = starts.to_numpy(dtype="int64")
    order = pd.unique(starts)                                        # noqa: F821
    out = np.zeros(len(order), dtype="int64")                        # noqa: F821
    for b in range(len(order)):
        out[b] = int((starts == order[b]).sum())
    return out


def los_stay_max():
    """The most stay lengths any band of *los_table.csv* holds: an int, the width of
    :func:`los_stay_days` and :func:`los_prob`, 5 as shipped."""
    los_age_first()
    starts = pd.to_numeric(los_table().reset_index()["band_start"])  # noqa: F821
    return int(starts.value_counts().max())


def los_stay_days():
    """The stay lengths of each band of *los_table.csv*, in days: int64 [stay band, stay].

    Row ``b`` is the band :func:`los_band_start` holds at ``b``, and its first
    :func:`los_stay_count` columns its stay lengths in the file's order, ``int`` of
    ``stay_days`` as :mod:`~.Medical_JP_S`'s ``los_days`` reads them: (2, 8, 20, 45, 160)
    in every band as shipped.  :func:`los_stay_max` wide; a band holding fewer stays holds
    0 past them, which no formula reads: the stay sums read each band to its own count.
    """
    los_age_first()
    tbl = los_table().reset_index()
    starts = pd.to_numeric(tbl["band_start"]).to_numpy(dtype="int64")  # noqa: F821
    days = pd.to_numeric(tbl["stay_days"]).to_numpy(dtype="int64")  # noqa: F821
    order = pd.unique(starts)                                        # noqa: F821
    out = np.zeros((len(order), los_stay_max()), dtype="int64")      # noqa: F821
    for b in range(len(order)):
        held = days[starts == order[b]]
        out[b, :len(held)] = held
    return out


def los_prob():
    """The probabilities of each band's stay lengths: float64 [stay band, stay].

    Laid out as :func:`los_stay_days` is, each the ``prob`` of its row, as
    :mod:`~.Medical_JP_S`'s ``los_probs`` reads them; NaN past a band's own stays, which no
    formula reads.  :func:`los_age_first` holds each band's sum to 1.
    """
    los_age_first()
    tbl = los_table().reset_index()
    starts = pd.to_numeric(tbl["band_start"]).to_numpy(dtype="int64")  # noqa: F821
    probs = pd.to_numeric(tbl["prob"]).to_numpy(dtype="float64")     # noqa: F821
    order = pd.unique(starts)                                        # noqa: F821
    out = np.full((len(order), los_stay_max()), np.nan)              # noqa: F821
    for b in range(len(order)):
        held = probs[starts == order[b]]
        out[b, :len(held)] = held
    return out


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

incidence_table_file = "incidence_table.csv"

los_table_file = "los_table.csv"

future_horizon_mth = 120

los_prob_tol = 1e-12

pd = ("Module", "pandas")

np = ("Module", "numpy")
