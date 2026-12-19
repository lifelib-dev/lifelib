# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The five input CSVs are read here, **once per model**, and referenced from
:mod:`~.FXWholeLife_JP_SEC.Projection` as ``data``. :mod:`~.FXWholeLife_JP_SEC.Projection`
is parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized
Space reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/fx_whole_life/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so
a diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``FXWholeLife_JP_SEC`` folder without its parent's CSVs produces a model that reads and
then fails on first evaluation.

**Three of the tables are FXWholeLife_JP_S's.** The mortality table, the lapse table and
the charge table are the files :mod:`~.FXWholeLife_JP_S` reads, read here in place by
:mod:`~.FXWholeLife_JP_S`'s own readers: one copy of each table serves both models, so an
edit to one reaches both. Two tables are this model's own, each beside the
:mod:`~.FXWholeLife_JP_S` file it replaces, which this model never opens: the model point
table, ``model_point_table_sec.csv``, beside ``model_point_table.csv``; and the FX paths,
``fx_path_sec.csv``, beside ``fx_path_table.csv``. :mod:`~.FXWholeLife_JP_S` keys its one
path by policy year, the clock of a policy issued at its ``t = 0``; this model reads each
point's path on the valuation clock, by month from the valuation date, so each point names
its own copy, re-based to its month (JPLIB-SEC-PLAN.md §6.5, D7, D8).

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

========================  ===============================  ==========================
Reference                 Cells                            File
========================  ===============================  ==========================
model_point_file          model_point_table()              model_point_table_sec.csv
mort_table_file           mort_table()                     mort_table.csv
lapse_table_file          lapse_table()                    lapse_table.csv
charge_table_file         charge_table()                   charge_table.csv
fx_path_file              fx_path_table()                  fx_path_sec.csv
========================  ===============================  ==========================

**The model point table is checked as it is read.** Nine of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``; the
opening state of a point in force, ``pols_if_apl_init``, ``loan_pp_init``,
``av_pp_init``, ``av0_pp_init``, ``idb_pp_init`` and ``premium_jpy0_init``; and
``fx_path_id``, the path a point on the FX path reads. :func:`model_point_table` refuses a
table that lacks one, repeats a ``point_id``, holds a count, a duration or a state no
policy can have, or a policy to be issued more than ``future_horizon_mth`` months after
the valuation date, 120 as shipped. It refuses, too, what :mod:`~.FXWholeLife_JP_S`
projects without a word or meets only when a projection reaches it (JPLIB-SEC-PLAN.md
§6.5, *S's own defects met*): a flag that is not True or False, since ``bool`` of a blank
is True, so that a blank ``low_cv`` moves the anchor cell's total ``net_cf`` by 19% with
every check True; a code that names no shape, sex, currency, basis or election the model
projects, an AUD point among them, which :mod:`~.FXWholeLife_JP_S` projects as if it
were USD; a fractional issue age, which it truncates; a sum assured, a premium or a
multiplier of no policy, a blank ``mort_adj`` among them, certain death in month 0 with
every check True; a declared rate below the guaranteed floor; and each election off the
shape that writes it. The checks run in turn, and the first that fails raises, naming the
missing column or every point that fails it.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat or leave a gap
the projection would read. A value that is blank, text, infinite or outside its range is
refused, naming the file, the column and its lines, whether or not a point reads it:
``Projection.mort_rate`` caps the annual rate with ``min``, its bound second, so a NaN
would stay NaN, but ``Projection.coi_rate`` reads the table uncapped, as the
cost-of-insurance basis must. The check of each table is in the cell a projection asks
before it reads the table, and the one its arrays are built after: :func:`mort_age_first`
for the mortality table, :func:`lapse_last_year` for the lapse table,
:func:`charge_item_count` for the charge table, and :func:`fx_path_table`, the reader
itself, for the paths, which :func:`model_point_table` asks before any point is read.
``Projection.proj_len`` refuses a point whose cover would read the mortality table outside
its ages, or past ``omega_age_max``, before any rate is read, and a read outside a table's
keys is refused by the one ``Projection`` cell that reads its array, naming the point, where
:mod:`~.FXWholeLife_JP_S`'s lookup raised.

**The vectors.** The readers return what the files hold, and no
:mod:`~.FXWholeLife_JP_SEC.Projection` cell but ``model_point``, a reporting cell, the label
accessors that read through it and ``charge_param``, an engine cell, reads them. The others
read the arrays below instead, one element at a time, a model point's attribute being the
element at its position, ``data.issue_age()[idx]``. That is what lets the model compile to
C, as ``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or
float64, which compiles to a typed memoryview, never one of bools, objects or text, and
each count, extent or width is an int.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.FXWholeLife_JP_S` reads each value: the shape into the row of the lapse
table and of the charge vectors it selects, LEVEL 0 and SINGLE 1; the sex into the row of
the mortality table, M 0 and F 1; the uplift's basis into a flag, 1 for ``prospective``;
the election on a target hit into two flags, one for ``convert`` and one for
``surrender``; the path a point names into its row of the paths; and each module flag into
an int. A column that may be blank where no formula reads it keeps its blank: the
``target_g`` of a point without the rider is NaN where the file leaves it blank, as
:mod:`~.FXWholeLife_JP_S` reads it. And each table keyed by more than a number becomes an
integer-indexed array: the mortality table, keyed by sex and age, is tabled by sex and
held from its first age, so that the index is the attained age less the first, each sex's
terminal age an element of :func:`mort_age_omega`; the lapse table is tabled by shape and
policy year; the charge table, keyed by shape and item, is a vector by shape for each item,
and its four 低解約返戻金 steps an array by shape and the remaining premium-paying years; and the
FX paths, keyed by id and month, are tabled by path and month to the last month any frame
reads, each level carried forward to it (below):

==============================  =======  ===============  ==================================
Cells                           dtype    Shape            From
==============================  =======  ===============  ==================================
point_id()                      int64    [point]          the table's index
shape_code()                    int64    [point]          ``shape``: 0 for LEVEL, 1 for
                                                          SINGLE
sex_code()                      int64    [point]          ``sex``: 0 for M, 1 for F
issue_age()                     int64    [point]          ``issue_age``
sum_assured()                   float64  [point]          ``sum_assured``
premium_mth()                   float64  [point]          ``premium_mth``
single_premium()                float64  [point]          ``single_premium``
prem_months()                   int64    [point]          ``prem_months``
credit_rate()                   float64  [point]          ``credit_rate``
guar_floor()                    float64  [point]          ``guar_floor``
rate_period_y()                 int64    [point]          ``rate_period_y``
mva_delta()                     float64  [point]          ``mva_delta``
low_cv()                        int64    [point]          ``low_cv``, 0/1
idb_ratchet()                   int64    [point]          ``idb_ratchet``, 0/1
is_prospective()                int64    [point]          ``idb_basis``: 1 for
                                                          ``prospective``, 0 for ``fund``
target_on()                     int64    [point]          ``target_on``, 0/1
target_g()                      float64  [point]          ``target_g``, NaN where blank
is_convert()                    int64    [point]          ``target_action``: 1 for
                                                          ``convert``, else 0
is_surrender()                  int64    [point]          ``target_action``: 1 for
                                                          ``surrender``, else 0
dyn_lapse()                     int64    [point]          ``dyn_lapse``, 0/1
apl_on()                        int64    [point]          ``apl_on``, 0/1
yen_in()                        int64    [point]          ``yen_in``, 0/1
yen_out()                       int64    [point]          ``yen_out``, 0/1
fx_ttm()                        float64  [point]          ``fx_ttm``
fx_spread()                     float64  [point]          ``fx_spread``
fx_path()                       int64    [point]          ``fx_path``, 0/1
fx_path_code()                  int64    [point]          ``fx_path_id``: its row of
                                                          fx_path_array(), -1 where it
                                                          names no path
mort_adj()                      float64  [point]          ``mort_adj``
policy_count()                  float64  [point]          ``policy_count``
duration_mth()                  int64    [point]          ``duration_mth``
pols_if_apl_init()              float64  [point]          ``pols_if_apl_init``
loan_pp_init()                  float64  [point]          ``loan_pp_init``
av_pp_init()                    float64  [point]          ``av_pp_init``
av0_pp_init()                   float64  [point]          ``av0_pp_init``
idb_pp_init()                   float64  [point]          ``idb_pp_init``
premium_jpy0_init()             float64  [point]          ``premium_jpy0_init``
mort_age_first()                int      scalar           *mort_table.csv*, checked
mort_age_omega()                int64    [sex]            *mort_table.csv*
mort_table_array()              float64  [sex, age]       *mort_table.csv*
lapse_last_year()               int      scalar           *lapse_table.csv*, checked
lapse_table_array()             float64  [shape, policy   *lapse_table.csv*
                                         year]
charge_item_count()             int      scalar           *charge_table.csv*, checked
prem_charge_early()             float64  [shape]          *charge_table.csv*
prem_charge_late()              float64  [shape]          *charge_table.csv*
prem_charge_early_months()      int64    [shape]          *charge_table.csv*
maint_rate()                    float64  [shape]          *charge_table.csv*
coi_charged()                   float64  [shape]          *charge_table.csv*
surr_charge_start()             float64  [shape]          *charge_table.csv*
surr_charge_step()              float64  [shape]          *charge_table.csv*
surr_charge_months()            int64    [shape]          *charge_table.csv*
low_cv_array()                  float64  [shape, years]   *charge_table.csv*
mva_spread()                    float64  [shape]          *charge_table.csv*
mva_base_rate()                 float64  [shape]          *charge_table.csv*
mva_damping()                   float64  [shape]          *charge_table.csv*
special_reserve_rate_10()       float64  [shape]          *charge_table.csv*
special_reserve_rate_20()       float64  [shape]          *charge_table.csv*
fx_path_first()                 int64    [path]           *fx_path_sec.csv*
fx_path_last()                  int      scalar           ``read_last_mth``, checked
fx_path_array()                 float64  [path, month]    *fx_path_sec.csv*, to
                                                          ``read_last_mth``
fx_path_beyond()                int64    [path]           *fx_path_sec.csv*, past
                                                          ``read_last_mth``
==============================  =======  ===============  ==================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.FXWholeLife_JP_SEC.Projection`. The compiler types an array cell as a memoryview only
once it has seen that every use of it, in either Space, is an element read: one ``len()``,
slice, loop over it or numpy call on it anywhere, and the cell compiles as a Python object.
So an array derived here reads the table's column, never another cell's array, and a width
comes from a table, a count cell or ``read_last_mth``.

**The paths are held to the last month a frame reads.**  ``read_last_mth``, 1,489, is the
last element of ``Projection``'s ``t`` cache, ``12 * (omega_age_max + 1 -
issue_age_min_single) + future_horizon_mth + 1``, derived in ``spec_sec.py``, since
``Data`` cannot read ``Projection``'s References; a test holds it to the spec, and a change
to one of the three needs it derived again.  :func:`fx_path_array` holds each path by
valuation month to it, filled by slices, the level in force there carried to the end, as
``FXWholeLife_JP_S``'s step function carries it, and a row past it, which
:func:`fx_path_table` checks as it checks every other, is held nowhere: so a month the file
gives far ahead, which no frame reaches, neither widens the array nor refuses a point.
``Projection.fx_rate`` reads every month past it at it, and ``Projection.proj_len``
refuses a frame that would read a path at a month past it where the path moves,
:func:`fx_path_beyond`, which no frame does as shipped.  The mortality and the lapse
tables, whose keys ``FXWholeLife_JP_S`` reads one by one, from the first, are held to
their last key, every key between held, which the checks above find from the keys the
table holds, never by a range over its extent.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53`` in
size, when :func:`point_id` is first read, as a refusal reads it; and an issue age, a
premium term, a 積立利率適用期間 or a duration that is not below ``2**53`` in size, by
:func:`model_point_table` itself, which numpy would otherwise cast to the least int64
without a word; and ``future_horizon_mth``, the one bound of the table, and
``read_last_mth``, the paths', where either is not a whole number of months, which the
compiled model's int would cut.

.. rubric:: The mortality table is a construction, and the reason is the licence

``mort_table.csv`` is :mod:`~.FXWholeLife_JP_S`'s **[std] construction**, the canonical
jplib proxy for 生保標準生命表2018（死亡保険用）, anchored on rates read from the published
table [REG-R18] and log-linear between them, because the publisher's terms prohibit
reproducing the table itself [REG-R21]; :mod:`~.FXWholeLife_JP_S`'s ``Data`` docstring
gives the construction. It holds attained ages 18 to each sex's terminal age, 109 male and
113 female, where the rate is 1, so a point issued below 18 is refused. To swap in a
company basis, replace ``mort_table.csv`` with a same-schema file, or point
``mort_table_file`` at a different name, and clear the cache; the change reaches
:mod:`~.FXWholeLife_JP_S` too, which reads the same file. A compiled model clears no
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

    Indexed by ``point_id``.  Nine columns are the in-force interface: ``policy_count``,
    the paying strand, and ``duration_mth``, the completed policy months at the valuation
    date, as in ``basiclife.BasicTerm_SE``; the six of a point's opening state, each
    measured at the valuation instant, the start of month 0, before any month-0 event: the
    自動振替貸付 cohort, ``pols_if_apl_init``, and its average advance, ``loan_pp_init``;
    the 積立金 before the month's premium and before any 特別積立金 due at the valuation
    date, ``av_pp_init``; its 予定利率 benchmark, ``av0_pp_init``; the 増加死亡保険金額 of
    the month before, ``idb_pp_init``; and the yen paid at issue, ``premium_jpy0_init``;
    and ``fx_path_id``, the path of ``fx_path_sec.csv`` a point with ``fx_path`` reads.
    The rest are :mod:`~.FXWholeLife_JP_S`'s, but ``pols_if_init``, which
    ``policy_count`` replaces, and ``row_kind``, ``source_policy_id`` and ``source_mth``,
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
       fraction (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).  And
       ``read_last_mth``, the last month the paths are held to, is refused by name where
       it is not a finite whole number of months, 0 or more, by :func:`fx_path_last`,
       which this asks, so that every point refuses it first;
    6. each of ``low_cv``, ``idb_ratchet``, ``target_on``, ``dyn_lapse``, ``apl_on``,
       ``yen_in``, ``yen_out`` and ``fx_path`` is True or False, 1 or 0.
       :mod:`~.FXWholeLife_JP_S` reads each with ``bool``, and ``bool`` of a blank, NaN, is
       True, and of any text, ``"False"`` among it, True too, so one bad cell would switch
       a module on without a word;
    7. ``shape`` is LEVEL or SINGLE, ``sex`` M or F, ``currency`` USD, ``idb_basis`` fund
       or prospective, and ``target_action`` convert, surrender or none.
       :mod:`~.FXWholeLife_JP_S` refuses the other codes only where a formula first reads
       them, and refuses no currency, its ``currency()`` having no caller, so that an AUD
       point projects as a USD one;
    8. ``issue_age``, ``prem_months`` and ``rate_period_y`` are whole numbers, 0 or more
       and below ``2**53``, which :mod:`~.FXWholeLife_JP_S` reads with ``int``, truncating
       a fraction;
    9. ``sum_assured`` is a number above 0; on the LEVEL shape ``premium_mth`` is a number
       above 0 and ``single_premium`` 0, and on the SINGLE shape ``single_premium`` a
       number above 0, the base of the yen premium a 目標額 and the dynamic surrender
       divide by, and ``premium_mth`` 0; ``prem_months`` is 1 on the SINGLE shape;
    10. the elections the shape writes: ``target_on`` and ``dyn_lapse`` on the SINGLE
        shape alone, and ``apl_on`` on the LEVEL shape alone; ``low_cv`` False on a 終身払
        point, ``prem_months`` 0, which has no 払込満了 to release the suppression at; and
        ``target_action`` convert or surrender where ``target_on`` is set.
        :mod:`~.FXWholeLife_JP_S` refuses each where a formula first reads the column;
    11. ``credit_rate`` and ``guar_floor`` are finite numbers, 0 or more, the declared
        rate at or above the floor, which it never breaches [S1] [S3];
        :mod:`~.FXWholeLife_JP_S` neither refuses nor floors one below.  ``mva_delta`` is
        a finite number; and ``rate_period_y`` is 0 on the LEVEL shape, which has no
        積立利率適用期間, and 1 or more on the SINGLE shape, ``Projection.proj_len``
        holding it to the menu of ``rate_period_y_min`` to ``rate_period_y_max``;
    12. ``target_g`` is a number above 0 where ``target_on`` is set; ``fx_ttm`` is a
        number above 0, and ``fx_spread`` a finite number, 0 or more; and ``mort_adj`` a
        finite number, 0 or more: :mod:`~.FXWholeLife_JP_S` reads a blank as certain
        death;
    13. ``fx_path_id`` names a path of :func:`fx_path_table` on a point with ``fx_path``,
        the only points that read it;
    14. the opening state: each of the six columns is a finite number, 0 or more, and each
        is 0 on a point not yet in force, ``duration_mth`` 0 or less, whose state opens at
        issue; ``pols_if_apl_init`` and ``loan_pp_init`` are 0 on a point without the
        APL, ``loan_pp_init`` 0 where the cohort is 0, an average over no policy being
        none; ``idb_pp_init`` is 0 on the SINGLE shape and on a point without the
        ratchet, neither of which reads it; and ``premium_jpy0_init`` is 0 on the LEVEL
        shape, whose yen premium at issue :mod:`~.FXWholeLife_JP_S` counts as 0, and above
        0 on a SINGLE point in force, the base the 目標額 and the dynamic surrender divide
        by.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    read = ("point_id", "policy_count", "duration_mth", "pols_if_apl_init", "loan_pp_init",
            "av_pp_init", "av0_pp_init", "idb_pp_init", "premium_jpy0_init", "fx_path_id",
            "shape", "sex", "issue_age", "currency", "sum_assured", "premium_mth",
            "single_premium", "prem_months", "credit_rate", "guar_floor", "rate_period_y",
            "mva_delta", "low_cv", "idb_ratchet", "idb_basis", "target_on", "target_g",
            "target_action", "dyn_lapse", "apl_on", "yen_in", "yen_out", "fx_ttm",
            "fx_spread", "fx_path", "mort_adj")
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
    fx_path_last()
    flags = {}
    for column in ("low_cv", "idb_ratchet", "target_on", "dyn_lapse", "apl_on", "yen_in",
                   "yen_out", "fx_path"):
        v = number(column)
        refuse(~((v == 0) | (v == 1)), f"{column} must be True or False, 1 or 0")
        flags[column] = v == 1
    refuse(~table["shape"].isin(("LEVEL", "SINGLE")), "shape must be LEVEL or SINGLE")
    refuse(~table["sex"].isin(("M", "F")), "sex must be M or F")
    refuse(~table["currency"].isin(("USD",)),
           "currency must be USD, the only currency the model projects")
    refuse(~table["idb_basis"].isin(("fund", "prospective")),
           "idb_basis must be fund or prospective")
    refuse(~table["target_action"].isin(("convert", "surrender", "none")),
           "target_action must be convert, surrender or none")
    ints = {}
    for column in ("issue_age", "prem_months", "rate_period_y"):
        v = number(column)
        refuse(~((v >= 0) & (v % 1 == 0) & (v < 2.0 ** 53)),
               f"{column} must be a whole number, 0 or more and below 2**53")
        ints[column] = v.astype("int64")
    single = table["shape"] == "SINGLE"
    v = number("sum_assured")
    refuse(~((v > 0) & (v < float("inf"))), "sum_assured must be a number above 0")
    premium, sp = number("premium_mth"), number("single_premium")
    refuse(~single & ~((premium > 0) & (premium < float("inf"))),
           "premium_mth must be a number above 0 on the LEVEL shape")
    refuse(~single & ~(sp == 0), "single_premium must be 0 on the LEVEL shape")
    refuse(single & ~((sp > 0) & (sp < float("inf"))),
           "single_premium must be a number above 0 on the SINGLE shape")
    refuse(single & ~(premium == 0), "premium_mth must be 0 on the SINGLE shape")
    refuse(single & ~(ints["prem_months"] == 1), "prem_months must be 1 on the SINGLE "
                                                 "shape, its one premium")
    refuse(~single & flags["target_on"],
           "target_on must be False on the LEVEL shape: the target-value rider is a "
           "SINGLE-shape option")
    refuse(~single & flags["dyn_lapse"],
           "dyn_lapse must be False on the LEVEL shape: the dynamic surrender is "
           "specified on the SINGLE shape only")
    refuse(single & flags["apl_on"],
           "apl_on must be False on the SINGLE shape, which has no premium to advance")
    refuse(flags["low_cv"] & (ints["prem_months"] == 0),
           "low_cv must be False on a 終身払 point, prem_months 0, which has no 払込満了 "
           "to release the suppression at")
    refuse(flags["target_on"] & ~table["target_action"].isin(("convert", "surrender")),
           "target_action must be convert or surrender where target_on is set")
    ic, i0 = number("credit_rate"), number("guar_floor")
    for column, v in (("credit_rate", ic), ("guar_floor", i0)):
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
    refuse(~(ic >= i0), "credit_rate must be guar_floor or more: the declared rate never "
                        "breaches the guaranteed floor")
    v = number("mva_delta")
    refuse(~((v > -float("inf")) & (v < float("inf"))), "mva_delta must be a finite number")
    refuse(~single & ~(ints["rate_period_y"] == 0),
           "rate_period_y must be 0 on the LEVEL shape, which has no 積立利率適用期間")
    refuse(single & ~(ints["rate_period_y"] >= 1),
           "rate_period_y must be 1 or more on the SINGLE shape")
    v = number("target_g")
    refuse(flags["target_on"] & ~((v > 0) & (v < float("inf"))),
           "target_g must be a number above 0 where target_on is set")
    v = number("fx_ttm")
    refuse(~((v > 0) & (v < float("inf"))), "fx_ttm must be a number above 0")
    v = number("fx_spread")
    refuse(~((v >= 0) & (v < float("inf"))), "fx_spread must be a finite number, 0 or more")
    v = number("mort_adj")
    refuse(~((v >= 0) & (v < float("inf"))), "mort_adj must be a finite number, 0 or more")
    paths = fx_path_table().index.get_level_values("fx_path_id")
    refuse(flags["fx_path"] & ~table["fx_path_id"].isin(paths),
           f"fx_path_id must name a path of {fx_path_file} on a point with "  # noqa: F821
           f"fx_path")
    state = {}
    for column in ("pols_if_apl_init", "loan_pp_init", "av_pp_init", "av0_pp_init",
                   "idb_pp_init", "premium_jpy0_init"):
        v = number(column)
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
        state[column] = v
    for column, v in state.items():
        refuse((months <= 0) & ~(v == 0),
               f"{column} must be 0 on a policy not yet in force, duration_mth 0 or less")
    cohort, loan = state["pols_if_apl_init"], state["loan_pp_init"]
    refuse(~flags["apl_on"] & ~((cohort == 0) & (loan == 0)),
           "pols_if_apl_init and loan_pp_init must be 0 on a point without the APL")
    refuse((cohort == 0) & ~(loan == 0),
           "loan_pp_init must be 0 where pols_if_apl_init is 0, an average over no policy")
    refuse((single | ~flags["idb_ratchet"]) & ~(state["idb_pp_init"] == 0),
           "idb_pp_init must be 0 on the SINGLE shape and on a point without the ratchet, "
           "neither of which reads it")
    jpy0 = state["premium_jpy0_init"]
    refuse(~single & ~(jpy0 == 0), "premium_jpy0_init must be 0 on the LEVEL shape")
    refuse(single & (months > 0) & ~(jpy0 > 0),
           "premium_jpy0_init must be above 0 on a SINGLE point in force")
    return table


def mort_table():
    """The mortality rates by sex and attained age, from *mort_table.csv*.

    :mod:`~.FXWholeLife_JP_S`'s reader, unchanged; :func:`mort_age_first` checks the
    table.  A **[std]** construction anchored on quoted rates of 生保標準生命表2018（死亡保険用）,
    not a copy of the published table, read at the 満年齢 attained age, and read twice by
    the projection: as the decrement, times ``mort_adj``, and unadjusted as the
    cost-of-insurance basis.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file, index_col=["sex", "age"])     # noqa: F821


def lapse_table():
    """Surrender rates by shape and policy year, from *lapse_table.csv*.

    The key column ``policy_year`` is the **contractual, 1-based** label, read at
    ``Projection.policy_year(t)`` on the policy clock; the rate is **annual**.
    :mod:`~.FXWholeLife_JP_S`'s reader, unchanged; :func:`lapse_last_year` checks the
    table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file,                              # noqa: F821
        index_col=["shape", "policy_year"])


def charge_table():
    """The account-value charge and surrender parameters by shape, from *charge_table.csv*.

    One row per ``(shape, item)``: the 契約初期費用 rates and their breakpoint, the 維持費率,
    whether a 保障部分 charge is taken, the 解約控除 scale, the 低解約返戻金割合 ramp, the three
    constants of the 市場価格調整 reconstruction and the two 特別積立金 rates.
    :mod:`~.FXWholeLife_JP_S`'s reader, unchanged; :func:`charge_item_count` checks the
    table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / charge_table_file,                             # noqa: F821
        index_col=["shape", "item"])


def fx_path_table():
    """The FX paths on the valuation clock, read from *fx_path_sec.csv* and checked.

    This model's own reader of its own file (JPLIB-SEC-PLAN.md §6.5, D8).  Indexed by
    ``(fx_path_id, month)``, sorted, and read by ``Projection.fx_rate`` as a step
    function: the level in force at month ``t`` of the valuation clock is the path's row
    at the last ``month`` at or before ``t``, its last level carried forward.  Each id is
    one point's copy of :mod:`~.FXWholeLife_JP_S`'s path: the twins read the path itself,
    policy year ``y`` at month ``12 (y - 1)``; a point restated in force at month ``d`` a
    copy re-based by ``d``, ``-M{d}``; and one issued ``k`` months after the valuation date
    a copy re-based by ``-k``, ``-F{k}``, which holds no level before its issue month.

    The rules, the first that fails raising ``ValueError`` and naming the lines, the header
    line 1: the columns ``fx_path_id``, ``month`` and ``fx_ttm`` are present; each id is
    text; each month is a whole number, 0 or more, read by its value, and below ``2**53``,
    which an int64 month cannot hold whole; no id holds a month twice; and each ``fx_ttm``
    is a number above 0, yen per US$1.  Sorting places each level; no sum is taken over
    the rows, so their order in the file changes nothing.  A month past
    :func:`fx_path_last`, the last a frame reads, is checked as every other is, and held in
    no array: :func:`fx_path_array` holds each path to that month alone.
    """
    name = fx_path_file                                              # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    for column in ("fx_path_id", "month", "fx_ttm"):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    bad = lines[(~tbl["fx_path_id"].map(lambda v: isinstance(v, str))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: fx_path_id must be text; it is not on line {bad}")
    months = pd.to_numeric(tbl["month"], errors="coerce")            # noqa: F821
    bad = lines[(~((months >= 0) & (months % 1 == 0))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: month must be a whole number, 0 or more; it is not on "
                         f"line {bad}")
    bad = lines[(~(months < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: month must be below 2**53; it is not on line {bad}")
    tbl = tbl.assign(month=months.astype("int64"))
    twice = tbl.duplicated(["fx_path_id", "month"], keep=False).to_numpy()
    bad = lines[twice].tolist()
    if bad:
        raise ValueError(f"{name}: a path holds a month twice, on lines {bad}")
    rates = pd.to_numeric(tbl["fx_ttm"], errors="coerce")           # noqa: F821
    bad = lines[(~((rates > 0) & (rates < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: fx_ttm must be a number above 0; it is not on line "
                         f"{bad}")
    return tbl.assign(fx_ttm=rates).set_index(["fx_path_id", "month"]).sort_index()


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.proj_len`` and ``Projection.coi_rate`` ask it, and :func:`mort_age_omega`
    and :func:`mort_table_array` ask it before they read the table, so a table it cannot
    read is refused before any value of it is.  The rules, each over the whole table, the
    first that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53``
       in size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs from the table's first age to its own last, one row an age, none
       below 0: the projection reads a rate at each attained age from the issue age to the
       terminal age.  Every fault is named in one message: an age below 0 and an age a sex
       repeats each with its lines, and each span of ages a sex lacks, found from the ages
       it holds, never by a range over the table's extent, so that a stray age far past
       the others is named at once, or a sex the table lacks;
    4. each ``mort_rate`` is a number from 0 to 1, a probability: the decrement is capped,
       but the cost-of-insurance basis reads the table uncapped;
    5. each sex reaches a rate of 1, its terminal age, the first age it does,
       :func:`mort_age_omega`, where the frame ends with every policy dead.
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
                         f"table's first, to its last, one row an age, none below 0; "
                         + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    for s in ("M", "F"):
        if not (rates[(tbl["sex"] == s).to_numpy()] >= 1.0).any():
            raise ValueError(f"{name}: sex {s} has no terminal age, no rate of 1")
    return first


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate_base`` asks it before it reads the table, and reads every
    later policy year at it, :mod:`~.FXWholeLife_JP_S`'s ``tbl.index.max()``, and
    :func:`lapse_table_array` is sized from it.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1: each shape is LEVEL or SINGLE;
    each policy year is a whole number, read by its value, below ``2**53`` in size;
    each shape's years run from 1 to the table's last, one row a year, without a gap or a
    repeat, since each policy year from the first is read, every fault named in one
    message, a year below 1 and a repeated one each with its lines, and each span a shape
    lacks, found from the years it holds and the table's last, never by a range over the
    table's extent, so that a stray year far past the others is named at once; and each
    ``lapse_rate`` is a number from 0 to 1, a probability: past 1 the monthly surrender
    rate has no real value.
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["shape"].isin(["LEVEL", "SINGLE"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: shape must be LEVEL or SINGLE; it is not on line {bad}")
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
    last = max(int(keys.max()), 1)
    faults = []
    for y in sorted(set(keys[keys < 1])):
        faults.append(f"policy_year {y}, below 1, is on lines "
                      f"{lines[(keys == y).to_numpy()].tolist()}")
    for s in ("LEVEL", "SINGLE"):
        group = ((tbl["shape"] == s) & (keys >= 1)).to_numpy()
        run = keys[group]
        for y in sorted(set(run[run.duplicated()])):
            faults.append(f"shape {s}, policy_year {y} repeats on lines "
                          f"{lines[group & (keys == y).to_numpy()].tolist()}")
        spans, expected = [], 1
        for y in sorted(set(run.tolist())):
            if y > expected:
                spans.append([expected, y - 1])
            expected = y + 1
        if expected <= last:
            spans.append([expected, last])
        for low, high in spans:
            faults.append(f"no line holds shape {s}, "
                          + (f"policy years {low} to {high}" if high > low
                             else f"policy_year {low}"))
    if faults:
        raise ValueError(f"{name}: the policy years of each shape must run from 1 to "
                         f"{last}, the table's last, one row a year, without a gap or a "
                         f"repeat; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return last


def charge_item_count():
    """The number of items *charge_table.csv* gives each shape, the table checked first.

    Each vector of the table asks it before it reads the table, :func:`maint_rate` and
    :func:`low_cv_array` among them, and so does ``Projection.charge_param``, an engine
    cell, so a table it cannot read is refused before any value of it is.  The rules, the
    first that fails raising ``ValueError`` and naming the lines, the header line 1: each
    shape is LEVEL or SINGLE, and each item one the projection reads; each shape holds each
    item once, every fault named in one message, an item a shape repeats with its lines,
    and each item a shape lacks; and each value a number in the range the projection reads
    it in: a rate or a share, ``prem_charge_early``, ``prem_charge_late``, ``maint_rate``,
    ``surr_charge_start``, the four ``low_cv`` steps and the two ``special_reserve_rate``
    s, from 0 to 1; a number of months, ``prem_charge_early_months`` and
    ``surr_charge_months``, a whole number, 0 or more; ``coi_charged``, 0 or 1, as the
    projection reads anything above 0 as on; ``surr_charge_step`` and ``mva_damping``,
    finite numbers, 0 or more; ``mva_spread``, a finite number; and ``mva_base_rate``, a
    finite number above -1, which the 市場価格調整 divides by one plus.
    """
    name = charge_table_file                                         # noqa: F821
    tbl = charge_table().reset_index()
    lines = tbl.index + 2
    shares = ("prem_charge_early", "prem_charge_late", "maint_rate", "surr_charge_start",
              "low_cv_ge4", "low_cv_3", "low_cv_2", "low_cv_1", "special_reserve_rate_10",
              "special_reserve_rate_20")
    whole = ("prem_charge_early_months", "surr_charge_months")
    items = shares + whole + ("coi_charged", "surr_charge_step", "mva_damping",
                              "mva_spread", "mva_base_rate")
    bad = lines[(~tbl["shape"].isin(["LEVEL", "SINGLE"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: shape must be LEVEL or SINGLE; it is not on line {bad}")
    bad = lines[(~tbl["item"].isin(items)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: item must be one the projection reads; it is not on "
                         f"line {bad}")
    faults = []
    for s in ("LEVEL", "SINGLE"):
        group = (tbl["shape"] == s).to_numpy()
        held = tbl["item"][group]
        for item in sorted(set(held[held.duplicated()])):
            faults.append(f"shape {s}, item {item} repeats on lines "
                          f"{lines[group & (tbl['item'] == item).to_numpy()].tolist()}")
        for item in items:
            if item not in set(held):
                faults.append(f"no line holds shape {s}, item {item}")
    if faults:
        raise ValueError(f"{name}: each shape must hold each item once; "
                         + "; ".join(faults))
    v = pd.to_numeric(tbl["value"], errors="coerce")                 # noqa: F821
    item = tbl["item"]
    ok = ((item.isin(shares) & (v >= 0) & (v <= 1))
          | (item.isin(whole) & (v >= 0) & (v % 1 == 0) & (v < 2.0 ** 53))
          | ((item == "coi_charged") & ((v == 0) | (v == 1)))
          | (item.isin(("surr_charge_step", "mva_damping")) & (v >= 0)
             & (v < float("inf")))
          | ((item == "mva_spread") & (v > -float("inf")) & (v < float("inf")))
          | ((item == "mva_base_rate") & (v > -1) & (v < float("inf"))))
    bad = lines[(~ok).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be a number in its item's range; it is not "
                         f"on line {bad}")
    return len(items)


def point_id():
    """The ``point_id`` of every model point, in table order: int64 [point].

    ``Projection`` is indexed by position, ``idx``, so this is how a projection names its
    point: ``Projection.point_id()`` is the element at ``idx``, and every refusal quotes
    it.  Read by value, so that a label written ``3.0`` is 3, and refused when it is first
    read, naming every label at fault, where one is not a whole number, text and a blank
    among them, or is ``2**53`` or more in size.  A projection that names no point reads
    no label, and runs.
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


def shape_code():
    """The row of the lapse table and of the charge vectors each model point's shape
    selects: int64 [point], 0 for LEVEL and 1 for SINGLE.

    The key :mod:`~.FXWholeLife_JP_S` reads *lapse_table.csv* and *charge_table.csv* by,
    numbered as :func:`lapse_table_array` and each charge vector number the two shapes.
    :func:`model_point_table` has refused any other shape.
    """
    shapes = model_point_table()["shape"].tolist()
    out = np.zeros(len(shapes), dtype="int64")                       # noqa: F821
    for i in range(len(shapes)):
        out[i] = ("LEVEL", "SINGLE").index(shapes[i])
    return out


def sex_code():
    """The row of the mortality table each model point's sex selects: int64 [point], 0
    for M and 1 for F.

    The key :mod:`~.FXWholeLife_JP_S` reads *mort_table.csv* by, numbered as
    :func:`mort_table_array` and :func:`mort_age_omega` number the two sexes.
    :func:`model_point_table` has refused any other sex.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def issue_age():
    """The 契約年齢 of every model point: int64 [point].

    Read as :mod:`~.FXWholeLife_JP_S` reads it, ``int`` of the number;
    :func:`model_point_table` has refused one that is not a whole number below ``2**53``.
    """
    return pd.to_numeric(model_point_table()["issue_age"]).to_numpy(  # noqa: F821
        dtype="int64")


def sum_assured():
    """The 基本保険金額 of every model point, US$: float64 [point]."""
    return pd.to_numeric(model_point_table()["sum_assured"]).to_numpy(  # noqa: F821
        dtype="float64")


def premium_mth():
    """The level monthly premium of every model point, US$, 0 on the SINGLE shape:
    float64 [point]."""
    return pd.to_numeric(model_point_table()["premium_mth"]).to_numpy(  # noqa: F821
        dtype="float64")


def single_premium():
    """The 一時払保険料 of every model point, US$, 0 on the LEVEL shape: float64 [point]."""
    return pd.to_numeric(model_point_table()["single_premium"]).to_numpy(  # noqa: F821
        dtype="float64")


def prem_months():
    """The 保険料払込期間 of every model point as entered, in months, 0 for 終身払: int64
    [point], read as :func:`issue_age` is."""
    return pd.to_numeric(model_point_table()["prem_months"]).to_numpy(  # noqa: F821
        dtype="int64")


def credit_rate():
    """The declared 積立利率 of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["credit_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def guar_floor():
    """The 最低保証積立利率 of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["guar_floor"]).to_numpy(  # noqa: F821
        dtype="float64")


def rate_period_y():
    """The 積立利率適用期間 of every model point, in years, 0 on the LEVEL shape: int64
    [point], read as :func:`issue_age` is."""
    return pd.to_numeric(model_point_table()["rate_period_y"]).to_numpy(  # noqa: F821
        dtype="int64")


def mva_delta():
    """The move in the 基準利率 since each model point's rate was set: float64 [point]."""
    return pd.to_numeric(model_point_table()["mva_delta"]).to_numpy(  # noqa: F821
        dtype="float64")


def low_cv():
    """Whether each model point elects the 低解約返戻金特則: int64 [point], 1 or 0.

    The number :func:`model_point_table` has held to 0 or 1, as an int: ``bool`` of it is
    :mod:`~.FXWholeLife_JP_S`'s reading of the column.  So are the seven flags below.
    """
    return pd.to_numeric(model_point_table()["low_cv"]).to_numpy(    # noqa: F821
        dtype="int64")


def idb_ratchet():
    """Whether each model point holds its 増加死亡保険金額 at its running maximum: int64
    [point], 1 or 0."""
    return pd.to_numeric(model_point_table()["idb_ratchet"]).to_numpy(  # noqa: F821
        dtype="int64")


def is_prospective():
    """1 where a model point's ``idb_basis`` is ``prospective``, else 0: int64 [point].

    :mod:`~.FXWholeLife_JP_S`'s comparison, ``idb_basis() == "prospective"``, made element
    by element, exactly; :func:`model_point_table` has refused a basis other than
    ``fund`` and ``prospective``.
    """
    bases = model_point_table()["idb_basis"].tolist()
    out = np.zeros(len(bases), dtype="int64")                        # noqa: F821
    for i in range(len(bases)):
        out[i] = 1 if bases[i] == "prospective" else 0
    return out


def target_on():
    """Whether each model point elects the target-value rider: int64 [point], 1 or 0."""
    return pd.to_numeric(model_point_table()["target_on"]).to_numpy(  # noqa: F821
        dtype="int64")


def target_g():
    """The 目標値 of every model point, a multiple of the yen paid at issue: float64
    [point], NaN where the column is blank or not a number.

    :func:`model_point_table` holds it to a number above 0 where ``target_on`` is set, the
    only points that read it; elsewhere it is the column as :mod:`~.FXWholeLife_JP_S`
    would read it, which no formula does.
    """
    return pd.to_numeric(model_point_table()["target_g"],            # noqa: F821
                         errors="coerce").to_numpy(dtype="float64")


def is_convert():
    """1 where a model point's ``target_action`` is ``convert``, else 0: int64 [point].

    :mod:`~.FXWholeLife_JP_S`'s comparison, ``target_action() != "convert"``, negated,
    element by element; :func:`model_point_table` has refused any other election than
    ``convert``, ``surrender`` and ``none``.
    """
    actions = model_point_table()["target_action"].tolist()
    out = np.zeros(len(actions), dtype="int64")                      # noqa: F821
    for i in range(len(actions)):
        out[i] = 1 if actions[i] == "convert" else 0
    return out


def is_surrender():
    """1 where a model point's ``target_action`` is ``surrender``, else 0: int64 [point].

    :mod:`~.FXWholeLife_JP_S`'s comparison, ``target_action() == "surrender"``, element by
    element, read as :func:`is_convert` is.
    """
    actions = model_point_table()["target_action"].tolist()
    out = np.zeros(len(actions), dtype="int64")                      # noqa: F821
    for i in range(len(actions)):
        out[i] = 1 if actions[i] == "surrender" else 0
    return out


def dyn_lapse():
    """Whether each model point has the FX-driven dynamic surrender on: int64 [point], 1
    or 0."""
    return pd.to_numeric(model_point_table()["dyn_lapse"]).to_numpy(  # noqa: F821
        dtype="int64")


def apl_on():
    """Whether each model point has the 自動振替貸付 on: int64 [point], 1 or 0."""
    return pd.to_numeric(model_point_table()["apl_on"]).to_numpy(    # noqa: F821
        dtype="int64")


def yen_in():
    """Whether each model point has the 円入金特約: int64 [point], 1 or 0."""
    return pd.to_numeric(model_point_table()["yen_in"]).to_numpy(    # noqa: F821
        dtype="int64")


def yen_out():
    """Whether each model point has the 円支払特約: int64 [point], 1 or 0."""
    return pd.to_numeric(model_point_table()["yen_out"]).to_numpy(   # noqa: F821
        dtype="int64")


def fx_ttm():
    """The reference TTM of every model point, yen per US$1: float64 [point]."""
    return pd.to_numeric(model_point_table()["fx_ttm"]).to_numpy(    # noqa: F821
        dtype="float64")


def fx_spread():
    """The 為替手数料 spread of every model point, yen per US$1: float64 [point]."""
    return pd.to_numeric(model_point_table()["fx_spread"]).to_numpy(  # noqa: F821
        dtype="float64")


def fx_path():
    """Whether each model point reads its FX path: int64 [point], 1 or 0."""
    return pd.to_numeric(model_point_table()["fx_path"]).to_numpy(   # noqa: F821
        dtype="int64")


def fx_path_code():
    """The row of :func:`fx_path_array` each model point's ``fx_path_id`` names: int64
    [point], -1 where it names no path of *fx_path_sec.csv*.

    The paths are numbered in the order of their ids, as :func:`fx_path_table` sorts them
    and as :func:`fx_path_array` and :func:`fx_path_first` number them.
    :func:`model_point_table` holds every point with ``fx_path`` to a path of the table, so
    -1, a blank or another id, is on a point that reads no path, which no formula reads
    at: ``Projection.fx_rate`` reads the path only where ``fx_path`` is set.
    """
    names = sorted(set(fx_path_table().index.get_level_values("fx_path_id")))
    ids = model_point_table()["fx_path_id"].tolist()
    out = np.zeros(len(ids), dtype="int64")                          # noqa: F821
    for i in range(len(ids)):
        out[i] = names.index(ids[i]) if ids[i] in names else -1
    return out


def mort_adj():
    """The multiplier on the table mortality decrement of every model point: float64
    [point]."""
    return pd.to_numeric(model_point_table()["mort_adj"]).to_numpy(  # noqa: F821
        dtype="float64")


def policy_count():
    """The ``policy_count`` of every model point, the paying strand: float64 [point]."""
    return pd.to_numeric(model_point_table()["policy_count"]).to_numpy(  # noqa: F821
        dtype="float64")


def duration_mth():
    """The ``duration_mth`` of every model point, in whole months: int64 [point].

    :func:`model_point_table` has checked that each is whole and below ``2**53`` in size,
    so a duration written as ``125.0`` is the int 125.
    """
    return pd.to_numeric(model_point_table()["duration_mth"]).to_numpy(  # noqa: F821
        dtype="int64")


def pols_if_apl_init():
    """The 自動振替貸付 cohort of every model point at the valuation date: float64 [point]."""
    return pd.to_numeric(model_point_table()["pols_if_apl_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def loan_pp_init():
    """The average 自動振替貸付 advance of every model point's cohort at the valuation date,
    per policy: float64 [point]."""
    return pd.to_numeric(model_point_table()["loan_pp_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def av_pp_init():
    """The 積立金 per policy of every model point entering month 0, before any 特別積立金
    due then: float64 [point]."""
    return pd.to_numeric(model_point_table()["av_pp_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def av0_pp_init():
    """The 予定利率 benchmark fund per policy of every model point at the valuation date:
    float64 [point]."""
    return pd.to_numeric(model_point_table()["av0_pp_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def idb_pp_init():
    """The 増加死亡保険金額 of the month before the valuation date of every model point:
    float64 [point]."""
    return pd.to_numeric(model_point_table()["idb_pp_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def premium_jpy0_init():
    """The yen paid at issue of every model point in force on the SINGLE shape, 0
    elsewhere: float64 [point]."""
    return pd.to_numeric(model_point_table()["premium_jpy0_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def mort_age_omega():
    """The terminal age of each sex, ``omega``, the first age at which *mort_table.csv*
    gives it a rate of 1: int64 [sex], M 0 and F 1, read once :func:`mort_age_first` has
    checked the table.

    109 for M and 113 for F as shipped, where :mod:`~.FXWholeLife_JP_S` found the first
    age at which the rate is 1 with pandas, ``tbl.index[tbl["mort_rate"] >= 1.0].min()``:
    a table may give a rate of 1 at later ages too, which no frame reads, the frame ending
    in the terminal age's last month.  ``Projection.omega_age`` reads the point's sex's.
    """
    mort_age_first()
    tbl = mort_table().reset_index()
    ages = pd.to_numeric(tbl["age"]).to_numpy(dtype="int64")         # noqa: F821
    rates = pd.to_numeric(tbl["mort_rate"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].to_numpy()
    out = np.zeros(2, dtype="int64")                                 # noqa: F821
    for i in range(2):
        out[i] = ages[(sexes == ("M", "F")[i]) & (rates >= 1.0)].min()
    return out


def mort_table_array():
    """The table mortality rates by sex and attained age, from *mort_table.csv*: float64
    [sex, age].

    Row ``s`` is a sex, M 0 and F 1, as :func:`sex_code` numbers each point's, and column
    ``a - first`` the attained age ``a``, ``first`` being :func:`mort_age_first`, 18 as
    shipped: the table's ages alone, from the first to its last, 96 wide as shipped.
    ``basiclife.BasicTerm_SC``'s ``mort_table_array`` pads its table from age 0, so that
    the index is the age; padded so, a table moved whole to far ages, which every frame
    refuses by name, would be as wide as its last age when this cell is asked alone, 16 TiB
    at ``2**40`` (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).  The ages past a
    sex's own last, 110 to 113 for M as shipped, hold NaN, which no formula reads:
    ``Projection.coi_rate``, the one cell that reads the table, reads it at the age less
    the first, refuses an age below the first, naming the point, and reads none past the
    sex's terminal age, where cover ends.  Asks :func:`mort_age_first` first, which checks
    the table: each sex runs over every age from the first to its last, one row an age, so
    no cell between them is padding, and each rate is a number from 0 to 1.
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
    """The base annual surrender rate by shape and policy year, from *lapse_table.csv*:
    float64 [shape, policy year].

    Row ``s`` is a shape, LEVEL 0 and SINGLE 1, as :func:`shape_code` numbers each
    point's, and column ``y`` the rate of policy year ``y``, from 1 to
    :func:`lapse_last_year`, which checks the table first: each shape's years run from 1
    without a gap.  Column 0, no policy year, holds NaN, which no formula reads:
    ``Projection.lapse_rate_base`` reads a policy year of cover, 1 or more, at most the
    last, which it reads every later year at, as :mod:`~.FXWholeLife_JP_S` does.
    """
    last = lapse_last_year()
    tbl = lapse_table().reset_index()
    years = pd.to_numeric(tbl["policy_year"]).to_numpy(dtype="int64")  # noqa: F821
    rates = pd.to_numeric(tbl["lapse_rate"]).to_numpy(dtype="float64")  # noqa: F821
    shapes = tbl["shape"].tolist()
    out = np.full((2, last + 1), np.nan)                             # noqa: F821
    for i in range(len(shapes)):
        out[("LEVEL", "SINGLE").index(shapes[i]), years[i]] = rates[i]
    return out


def prem_charge_early():
    """The 契約初期費用 rate of each shape's early months: float64 [shape], LEVEL 0 and
    SINGLE 1, as :func:`shape_code` numbers each point's.

    Each item of *charge_table.csv* is a vector by shape, read as
    :mod:`~.FXWholeLife_JP_S`'s ``charge_param`` reads it, ``float`` of the row's
    ``value``, once :func:`charge_item_count` has checked the table: each shape holds each
    item once, each value a number in its item's range.  So are the vectors below.
    """
    charge_item_count()
    tbl = charge_table()
    return np.array([float(tbl.loc[(s, "prem_charge_early"), "value"])  # noqa: F821
                     for s in ("LEVEL", "SINGLE")])


def prem_charge_late():
    """The 契約初期費用 rate after each shape's early months: float64 [shape]."""
    charge_item_count()
    tbl = charge_table()
    return np.array([float(tbl.loc[(s, "prem_charge_late"), "value"])  # noqa: F821
                     for s in ("LEVEL", "SINGLE")])


def prem_charge_early_months():
    """The policy months each shape charges its early 契約初期費用 rate over: int64
    [shape].

    Read as :mod:`~.FXWholeLife_JP_S` reads it, ``int`` of the value, which
    :func:`charge_item_count` holds whole, 0 or more and below ``2**53``.
    """
    charge_item_count()
    tbl = charge_table()
    return np.array([int(float(tbl.loc[(s, "prem_charge_early_months"),  # noqa: F821
                                       "value"]))
                     for s in ("LEVEL", "SINGLE")], dtype="int64")


def maint_rate():
    """The 維持費率 per annum of the 積立金 of each shape: float64 [shape]."""
    charge_item_count()
    tbl = charge_table()
    return np.array([float(tbl.loc[(s, "maint_rate"), "value"])      # noqa: F821
                     for s in ("LEVEL", "SINGLE")])


def coi_charged():
    """Whether each shape takes a 保障部分 charge from the fund, 1 or 0: float64 [shape],
    read as :mod:`~.FXWholeLife_JP_S` reads it, on where above 0."""
    charge_item_count()
    tbl = charge_table()
    return np.array([float(tbl.loc[(s, "coi_charged"), "value"])     # noqa: F821
                     for s in ("LEVEL", "SINGLE")])


def surr_charge_start():
    """The 解約控除率 of each shape in policy year 1: float64 [shape]."""
    charge_item_count()
    tbl = charge_table()
    return np.array([float(tbl.loc[(s, "surr_charge_start"), "value"])  # noqa: F821
                     for s in ("LEVEL", "SINGLE")])


def surr_charge_step():
    """The fall in each shape's 解約控除率 per completed policy year: float64 [shape]."""
    charge_item_count()
    tbl = charge_table()
    return np.array([float(tbl.loc[(s, "surr_charge_step"), "value"])  # noqa: F821
                     for s in ("LEVEL", "SINGLE")])


def surr_charge_months():
    """The policy month each shape's 解約控除 ends at: int64 [shape], read as
    :func:`prem_charge_early_months` is."""
    charge_item_count()
    tbl = charge_table()
    return np.array([int(float(tbl.loc[(s, "surr_charge_months"),   # noqa: F821
                                       "value"]))
                     for s in ("LEVEL", "SINGLE")], dtype="int64")


def low_cv_array():
    """The 低解約返戻金割合 by shape and the premium-paying years remaining: float64
    [shape, years].

    Column ``k`` from 1 to 3 is the item ``low_cv_k``, the step with ``k`` years left,
    and column 4 the item ``low_cv_ge4``, which :mod:`~.FXWholeLife_JP_S` reads at four
    years or more: ``Projection.low_cv_rate``, the one cell that reads the array, reads
    column ``min(years, 4)``.  Column 0, no year left, holds NaN, which no formula reads:
    from 払込満了 on the rate is 1, read before the array.
    """
    charge_item_count()
    tbl = charge_table()
    out = np.full((2, 5), np.nan)                                    # noqa: F821
    for i in range(2):
        shape = ("LEVEL", "SINGLE")[i]
        for k in range(1, 4):
            out[i, k] = float(tbl.loc[(shape, "low_cv_%d" % k), "value"])
        out[i, 4] = float(tbl.loc[(shape, "low_cv_ge4"), "value"])
    return out


def mva_spread():
    """The spread of each shape's 市場価格調整 reconstruction: float64 [shape]."""
    charge_item_count()
    tbl = charge_table()
    return np.array([float(tbl.loc[(s, "mva_spread"), "value"])      # noqa: F821
                     for s in ("LEVEL", "SINGLE")])


def mva_base_rate():
    """The base rate of each shape's 市場価格調整 reconstruction: float64 [shape]."""
    charge_item_count()
    tbl = charge_table()
    return np.array([float(tbl.loc[(s, "mva_base_rate"), "value"])   # noqa: F821
                     for s in ("LEVEL", "SINGLE")])


def mva_damping():
    """The damping of each shape's 市場価格調整 reconstruction: float64 [shape]."""
    charge_item_count()
    tbl = charge_table()
    return np.array([float(tbl.loc[(s, "mva_damping"), "value"])     # noqa: F821
                     for s in ("LEVEL", "SINGLE")])


def special_reserve_rate_10():
    """The share of the excess each shape's ten-year 特別積立金 adds: float64 [shape]."""
    charge_item_count()
    tbl = charge_table()
    return np.array([float(tbl.loc[(s, "special_reserve_rate_10"),   # noqa: F821
                                   "value"])
                     for s in ("LEVEL", "SINGLE")])


def special_reserve_rate_20():
    """The share of the excess each shape's twenty-year 特別積立金 adds: float64 [shape]."""
    charge_item_count()
    tbl = charge_table()
    return np.array([float(tbl.loc[(s, "special_reserve_rate_20"),   # noqa: F821
                                   "value"])
                     for s in ("LEVEL", "SINGLE")])


def fx_path_first():
    """The first month of each path of *fx_path_sec.csv*: int64 [path], the paths
    numbered as :func:`fx_path_code` numbers them.

    ``Projection.proj_len`` refuses a point whose path starts after its first month on the
    books, and ``Projection.fx_rate`` a month before it, where
    :mod:`~.FXWholeLife_JP_S`'s step function finds no level.
    """
    tbl = fx_path_table()
    names = sorted(set(tbl.index.get_level_values("fx_path_id")))
    months = tbl.reset_index()
    out = np.zeros(len(names), dtype="int64")                        # noqa: F821
    for i in range(len(names)):
        out[i] = months["month"][months["fx_path_id"] == names[i]].min()
    return out


def fx_path_last():
    """The last month of the valuation clock the paths are held to, ``read_last_mth``, an
    int.

    The last month any frame reads, whatever the file's months: 1,489, the last element of
    ``Projection``'s ``t`` cache, ``12 * (omega_age_max + 1 - issue_age_min_single) +
    future_horizon_mth + 1``, derived in ``spec_sec.py``, since ``Data`` reads no
    Reference of ``Projection``'s; a test holds it to the spec.  :func:`fx_path_array` is
    that month plus one wide, the level in force there carried to it, so
    ``Projection.fx_rate`` reads every later month at it, as
    :mod:`~.FXWholeLife_JP_S`'s step function carries the last level forward; a row past
    it, which :func:`fx_path_table` checks as it checks every other, is held nowhere, and
    ``Projection.proj_len`` refuses a frame that reads a path where it moves past it
    (:func:`fx_path_beyond`).  A change to ``omega_age_max``, ``issue_age_min_single`` or
    ``future_horizon_mth`` needs it derived again with the spec.

    :func:`model_point_table` asks it, so that every point refuses, first, by name, a
    ``read_last_mth`` that is not a finite number, at which no array has a width, or not a
    whole number of months, which the compiled model's int would cut where modelx reads
    the fraction, or below 0 (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).
    """
    last = read_last_mth                                             # noqa: F821
    if not last - last == 0.0:
        raise ValueError(f"read_last_mth must be a finite number of months, not "
                         f"{float(last)}")
    if not last % 1 == 0:
        raise ValueError(f"read_last_mth must be a whole number of months, not "
                         f"{float(last)}")
    if last < 0:
        raise ValueError(f"read_last_mth must be 0 months or more, not {int(last)}")
    return int(last)


def fx_path_array():
    """The FX paths on the valuation clock, yen per US$1: float64 [path, month].

    Row ``p`` is a path, numbered as :func:`fx_path_code` numbers them, and column ``m``
    the month of the valuation clock, from 0 to :func:`fx_path_last`, the last month any
    frame reads: the level in force at month ``m``, the path's row at the last month at or
    before ``m``, :mod:`~.FXWholeLife_JP_S`'s step function, filled by slices, each level
    from its month to the next row's, the last before :func:`fx_path_last` carried to it.
    A row past that month is held nowhere, so a month the file gives far ahead neither
    widens the array nor refuses a point.  The months before a path's first,
    :func:`fx_path_first`, hold NaN, which no formula reads: ``Projection.fx_rate``, the
    one cell that reads the array, refuses a month before the path's first, naming the
    point, and ``Projection.proj_len`` a path starting after the point's first month on
    the books.
    """
    last = fx_path_last()
    tbl = fx_path_table()
    names = sorted(set(tbl.index.get_level_values("fx_path_id")))
    rows = tbl.reset_index()
    out = np.full((len(names), last + 1), np.nan)                    # noqa: F821
    for i in range(len(names)):
        path = rows[rows["fx_path_id"] == names[i]]
        months = path["month"].tolist()
        levels = path["fx_ttm"].tolist()
        for j in range(len(months)):
            start = months[j]
            end = months[j + 1] if j + 1 < len(months) else last + 1
            if start <= last:
                out[i, start:min(end, last + 1)] = levels[j]
    return out


def fx_path_beyond():
    """The first month past :func:`fx_path_last` at which each path's level is not the
    one held there: int64 [path], the paths numbered as :func:`fx_path_code` numbers them,
    -1 where the path keeps that level to its end.

    :func:`fx_path_array` holds no month past :func:`fx_path_last`, and
    ``Projection.fx_rate`` reads every later month at it.  A frame that read a path at or
    past the month it moves at would read the level held in place of the path's own, the
    level :mod:`~.FXWholeLife_JP_S`'s step function reads there, so
    ``Projection.proj_len`` refuses such a frame, naming the point, the path and the
    month.  As shipped no path holds a month past :func:`fx_path_last` and no frame reads
    one; a smaller ``read_last_mth``, or a longer horizon without it, would make such a
    frame.  On a path whose first month is past :func:`fx_path_last` no level is held, so
    its first row moves it.
    """
    last = fx_path_last()
    tbl = fx_path_table()
    names = sorted(set(tbl.index.get_level_values("fx_path_id")))
    rows = tbl.reset_index()
    out = np.full(len(names), -1, dtype="int64")                     # noqa: F821
    for i in range(len(names)):
        path = rows[rows["fx_path_id"] == names[i]]
        months = path["month"].tolist()
        levels = path["fx_ttm"].tolist()
        held = float("nan")
        for j in range(len(months)):
            if months[j] <= last:
                held = levels[j]
            elif not levels[j] == held:
                out[i] = months[j]
                break
    return out


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

charge_table_file = "charge_table.csv"

fx_path_file = "fx_path_sec.csv"

future_horizon_mth = 120

read_last_mth = 1489

pd = ("Module", "pandas")

np = ("Module", "numpy")
