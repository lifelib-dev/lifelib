# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The four input CSVs are read here, **once per model**, and referenced from
:mod:`~.Endowment_JP_SEC.Projection` as ``data``. :mod:`~.Endowment_JP_SEC.Projection`
is parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized
Space reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/endowment/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so
a diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Endowment_JP_SEC`` folder without its parent's CSVs produces a model that reads and
then fails on first evaluation.

**Three of the tables are Endowment_JP_S's.** The mortality table, the lapse table and the
staged schedule are the files :mod:`~.Endowment_JP_S` reads, read here in place by
:mod:`~.Endowment_JP_S`'s own readers: one copy of each table serves both models, so an
edit to one reaches both. The model point table, ``model_point_table_sec.csv``, is this
model's own, and sits beside :mod:`~.Endowment_JP_S`'s ``model_point_table.csv``, which
this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

========================  ===============================  ==========================
Reference                 Cells                            File
========================  ===============================  ==========================
model_point_file          model_point_table()              model_point_table_sec.csv
mort_table_file           mort_table()                     mort_table.csv
lapse_table_file          lapse_table()                    lapse_table.csv
benefit_schedule_file     benefit_schedule_table()         benefit_schedule_table.csv
========================  ===============================  ==========================

**The model point table is checked as it is read.** Eight of its columns are the
in-force interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``;
the basis fixed at issue, ``i_cv``, ``alpha`` and ``i_std``, which
:mod:`~.Endowment_JP_S` holds as References; and the opening state of a point in force,
``pols_wv_init``, ``loan_pp_prev_anniv_init`` and ``loan_pp_init``.
:func:`model_point_table` refuses a table that lacks one, repeats a ``point_id``, holds a
count, a duration, a basis or a state no policy can have, or a policy to be issued more
than ``future_horizon_mth`` months after the valuation date, 120 as shipped. It refuses,
too, what :mod:`~.Endowment_JP_S` projects without a word or meets only when a projection
reaches it: a flag that is not True or False, since ``bool`` of a blank is True; a
``policy_id`` that is not text, which :mod:`~.Endowment_JP_S` reads with ``str``, so that a
blank would be the label ``nan``; a code that names no cell, sex or dividend basis the
model projects; a term the contract does not write; a schedule on the endowment cell, which
pays a staged benefit no contract of that cell pays, or a schedule the table lacks, which
projects with no staged benefit and every check True; and a multiplier or a share outside
its range, among them ``wv_frac`` 1.5, ``mort_adj`` -1, ``apl_default_mult`` -1 and
``pol_loan_util`` 3, each of which :mod:`~.Endowment_JP_S` projects with every check True
(JPLIB-SEC-PLAN.md §6.4). The checks run in turn, and the first that fails raises, naming
the missing column or every point that fails it.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat or leave a gap
the projection would read, each gap found from the keys held, so that a stray key far past
the others is named at once; and so is a staged payment at an anniversary past 22, the
latest maturity age the contract writes, which no point the contract issues reaches and
which would size the schedule's array. A value that is blank, text, infinite or outside
its range is refused, naming the file, the column and its lines, whether or not a point
reads it: ``Projection.mort_rate`` caps the annual rate with ``min``, its bound second, so
a NaN would stay NaN, but an infinity is a number, which the cap reads as 1, and the value
construction reads the table uncapped. The check of each table is in the cell a projection
asks before it reads the table, and the one its arrays and extents are sized from:
:func:`mort_age_first`, beside :func:`mort_age_last`, for the mortality table,
:func:`lapse_last_year` for the lapse table, and :func:`schedule_last`, beside
:func:`schedule_k_last`, for the staged schedule, which :func:`model_point_table` asks
before any point is read. A read beyond the mortality table's ages is refused by the one
``Projection`` cell that reads it, naming the point, where :mod:`~.Endowment_JP_S`'s
lookup raised ``KeyError``, and ``Projection.proj_len`` refuses a point whose cover
reaches one first.

**The vectors.** The readers return what the files hold, and no
:mod:`~.Endowment_JP_SEC.Projection` cell but ``model_point``, a reporting cell, and the
label accessors that read through it, reads them. The others read the arrays below
instead, one element at a time, a model point's attribute being the element at its
position, ``data.issue_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or float64,
which compiles to a typed memoryview, never one of bools, objects or text, and each count,
extent or width is an int.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.Endowment_JP_S` reads each value: the cell into a flag, 1 for the
education cell; each life's sex into the row of the mortality table it selects, M 0 and F
1; the staged schedule into its row of the schedule's arrays, 0 for none; and each module
flag into an int. The second life's columns, blank on the endowment cell, which has no
契約者, hold -1 there, a value no table row has and no formula reads:
``Projection.ph_sex_code`` and ``Projection.ph_issue_age`` refuse the endowment cell first,
as :mod:`~.Endowment_JP_S`'s ``ph_sex`` and ``ph_issue_age`` do. And each table keyed by
more than a number becomes an integer-indexed array: the mortality table, keyed by sex and
age, is tabled by sex and held from its first age, so that the index is the attained age
less the first; the lapse table is two vectors by policy year; and the staged schedules,
keyed by ``schedule_id`` and ``k``, are tabled by schedule and anniversary, from ``k`` 0,
each payment and its running total ``G`` in an array of one shape, and each schedule's
anniversaries in the order of its rows, which the sums keep, with their count:

==============================  =======  =============  ====================================
Cells                           dtype    Shape          From
==============================  =======  =============  ====================================
point_id()                      int64    [point]        the table's index
is_education()                  int64    [point]        ``cell``: 1 for education, 0 for
                                                        endowment
sex_code()                      int64    [point]        ``sex``: 0 for M, 1 for F
ph_sex_code()                   int64    [point]        ``ph_sex``: 0 for M, 1 for F, -1 on
                                                        the endowment cell
issue_age()                     int64    [point]        ``issue_age``
ph_issue_age()                  int64    [point]        ``ph_issue_age``, -1 on the endowment
                                                        cell
sum_assured()                   float64  [point]        ``sum_assured``
policy_term()                   int64    [point]        ``policy_term``
prem_term()                     int64    [point]        ``prem_term``
premium_annual()                float64  [point]        ``premium_annual``
schedule_code()                 int64    [point]        ``schedule_id``: 0 for none, else
                                                        the schedule's row
waiver()                        int64    [point]        ``waiver``, 0/1
apl_elected()                   int64    [point]        ``apl_elected``, 0/1
apl_default_mult()              float64  [point]        ``apl_default_mult``
pol_loan_util()                 float64  [point]        ``pol_loan_util``
dyn_lapse()                     int64    [point]        ``dyn_lapse``, 0/1
mort_adj()                      float64  [point]        ``mort_adj``
wv_load()                       float64  [point]        ``wv_load``
wv_frac()                       float64  [point]        ``wv_frac``
wv_lapse_mult()                 float64  [point]        ``wv_lapse_mult``
policy_count()                  float64  [point]        ``policy_count``
duration_mth()                  int64    [point]        ``duration_mth``
i_cv()                          float64  [point]        ``i_cv``
alpha()                         float64  [point]        ``alpha``
i_std()                         float64  [point]        ``i_std``
pols_wv_init()                  float64  [point]        ``pols_wv_init``
loan_pp_prev_anniv_init()       float64  [point]        ``loan_pp_prev_anniv_init``
loan_pp_init()                  float64  [point]        ``loan_pp_init``
mort_age_first()                int      scalar         *mort_table.csv*, checked
mort_age_last()                 int      scalar         *mort_table.csv*
mort_table_array()              float64  [sex, age]     *mort_table.csv*
lapse_last_year()               int      scalar         *lapse_table.csv*, checked
lapse_rate_array()              float64  [policy year]  *lapse_table.csv*
default_rate_array()            float64  [policy year]  *lapse_table.csv*
schedule_k_last()               int      scalar         *benefit_schedule_table.csv*
benefit_pct_array()             float64  [schedule, k]  *benefit_schedule_table.csv*
benefit_pct_cum_array()         float64  [schedule, k]  *benefit_schedule_table.csv*
benefit_count()                 int64    [schedule]     *benefit_schedule_table.csv*
benefit_k_array()               int64    [schedule, j]  *benefit_schedule_table.csv*
==============================  =======  =============  ====================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Endowment_JP_SEC.Projection`. The compiler types an array cell as a memoryview only
once it has seen that every use of it, in either Space, is an element read: one ``len()``,
slice, loop over it or numpy call on it anywhere, and the cell compiles as a Python object.
So an array derived here reads the table's column, never another cell's array, and a width
comes from a table or an extent cell.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53`` in
size, when :func:`point_id` is first read, as a refusal reads it; and an issue age, a term,
a 契約者's issue age or a duration that is not below ``2**53`` in size, by
:func:`model_point_table` itself, which numpy would otherwise cast to the least int64
without a word. A fraction of an issue age or a term truncates, as
:mod:`~.Endowment_JP_S`'s ``int`` truncates it.

.. rubric:: The mortality table is a construction, and the reason is the licence

``mort_table.csv`` is :mod:`~.Endowment_JP_S`'s **[std] construction**, the canonical
jplib proxy for 生保標準生命表2018（死亡保険用）, anchored on rates read from the published
table [REG-R18] and log-linear between them, because the publisher's terms prohibit
reproducing the table itself [REG-R21]; :mod:`~.Endowment_JP_S`'s ``Data`` docstring
gives the construction. It is restricted to attained ages 0 to 60, so a point whose cover
reads past them is refused. To swap in a company basis, replace ``mort_table.csv`` with a
same-schema file, or point ``mort_table_file`` at a different name, and clear the cache;
the change reaches :mod:`~.Endowment_JP_S` too, which reads the same file. A compiled model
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
    the paying strand, and ``duration_mth``, the completed policy months at the valuation
    date, as in ``basiclife.BasicTerm_SE``; ``i_cv``, ``alpha`` and ``i_std``, the basis
    fixed at issue; and the three of a point's opening state, the waived count and the
    balance at two instants.  The rest are :mod:`~.Endowment_JP_S`'s, but
    ``pols_if_init``, which ``policy_count`` replaces, and ``row_kind``,
    ``source_policy_id`` and ``source_mth``, which record where the generator took each
    shipped row from and which no formula reads.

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
    6. each of ``waiver``, ``apl_elected`` and ``dyn_lapse`` is True or False, 1 or 0.
       :mod:`~.Endowment_JP_S` reads each with ``bool``, and ``bool`` of a blank, NaN, is
       True, and of any text, ``"False"`` among it, True too, so one bad cell would switch
       a module on without a word;
    7. ``policy_id`` is text, which :mod:`~.Endowment_JP_S` reads with ``str``, so that a
       number would be its digits and a blank the label ``nan``; ``cell`` is endowment or
       education, ``sex`` M or F, and ``dividend_type`` none: ``five_year``, the
       ５年ごと利差配当 variant, needs a 配当基準 no retrieved source publishes, and
       :mod:`~.Endowment_JP_S` refuses it at its first cash flow;
    8. ``issue_age``, ``policy_term`` and ``prem_term`` are finite numbers below ``2**53``
       in size, which :mod:`~.Endowment_JP_S` reads with ``int``, and ``issue_age`` is 0
       or more;
    9. on the education cell, ``ph_sex`` is M or F, and ``ph_issue_age`` a finite number,
       0 or more and below ``2**53`` in size: the 契約者, the second life;
    10. ``waiver`` is False on the endowment cell, which has no 契約者 life to waive on;
    11. ``sum_assured`` and ``premium_annual`` are numbers above 0;
    12. ``policy_term`` is 1 or more, and ``prem_term`` from 1 to ``policy_term``;
    13. ``schedule_id`` is none on the endowment cell, which pays no staged benefit; and on
        the education cell a schedule of ``benefit_schedule_table.csv`` whose last payment
        falls at or before the maturity date, ``k`` at most ``policy_term``, on a term
        ending at a maturity age the contract writes, ``issue_age + policy_term`` 17, 18,
        20, 21 or 22 [S1] [S5] [S10] [S14] [S16];
    14. ``mort_adj``, ``wv_load``, ``wv_lapse_mult`` and ``apl_default_mult`` are finite
        numbers, 0 or more, and ``wv_frac`` and ``pol_loan_util`` numbers from 0 to 1:
        :mod:`~.Endowment_JP_S` reads a share past 1 as lives returning, a negative
        multiplier as a negative rate, and a blank as NaN;
    15. ``i_cv`` and ``i_std`` are finite numbers, 0 or more: no 算出方法書 of the
        product's took a negative rate; and ``alpha`` is a number from 0 to 1;
    16. ``pols_wv_init`` is a finite number, 0 or more, and 0 on the endowment cell, on a
        point without the waiver, and on a point not yet in force, ``duration_mth`` 0 or
        less, whose waived strand opens empty;
    17. ``loan_pp_prev_anniv_init`` and ``loan_pp_init`` are finite numbers, 0 or more, 0 on
        a point not yet in force, whose issue draw is month 0's event, and equal on a point
        valued on an anniversary, whose advance there is month 0's event; both 0 on a point
        that draws no 契約者貸付 at issue and can make no APL advance, ``pol_loan_util`` 0 and
        the APL not elected or ``apl_default_mult`` 0; equal where no advance can be made at
        the anniversary on or before the valuation date, on a point that can make none or
        at or past 払込満了, ``duration_mth`` ``12 prem_term`` or more; ``loan_pp_init`` at
        least ``loan_pp_prev_anniv_init``, an advance being 0 or more; and
        ``loan_pp_prev_anniv_init`` 0 in the first policy year on a point that draws no
        契約者貸付 at issue, the balance at issue being its draw.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    read = ("point_id", "policy_count", "duration_mth", "i_cv", "alpha", "i_std",
            "pols_wv_init", "loan_pp_prev_anniv_init", "loan_pp_init", "policy_id", "cell",
            "sex", "issue_age", "ph_sex", "ph_issue_age", "sum_assured", "policy_term",
            "prem_term", "premium_annual", "schedule_id", "waiver", "apl_elected",
            "apl_default_mult", "pol_loan_util", "dividend_type", "dyn_lapse", "mort_adj",
            "wv_load", "wv_frac", "wv_lapse_mult")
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
    for column in ("waiver", "apl_elected", "dyn_lapse"):
        v = number(column)
        refuse(~((v == 0) | (v == 1)), f"{column} must be True or False, 1 or 0")
    refuse(~table["policy_id"].map(lambda v: isinstance(v, str)).astype(bool),
           "policy_id must be text")
    refuse(~table["cell"].isin(("endowment", "education")),
           "cell must be endowment or education")
    refuse(~table["sex"].isin(("M", "F")), "sex must be M or F")
    refuse(~table["dividend_type"].isin(("none",)),
           "dividend_type must be none: five_year, the ５年ごと利差配当 variant, needs a "
           "配当基準 no retrieved source publishes")
    ints = {}
    for column in ("issue_age", "policy_term", "prem_term"):
        v = number(column)
        refuse(~((v > -float("inf")) & (v < float("inf"))),
               f"{column} must be a finite number")
        refuse(~(v.abs() < 2.0 ** 53), f"{column} must be below 2**53 in size")
        ints[column] = v.astype("int64")
    refuse(~(ints["issue_age"] >= 0), "issue_age must be 0 or more")
    education = table["cell"] == "education"
    refuse(education & ~table["ph_sex"].isin(("M", "F")),
           "ph_sex must be M or F on the education cell")
    ph_age = number("ph_issue_age")
    refuse(education & ~((ph_age >= 0) & (ph_age < 2.0 ** 53)),
           "ph_issue_age must be a finite number, 0 or more and below 2**53, on the "
           "education cell")
    waiver = number("waiver") == 1
    refuse(~education & waiver, "waiver must be False on the endowment cell")
    for column in ("sum_assured", "premium_annual"):
        v = number(column)
        refuse(~((v > 0) & (v < float("inf"))), f"{column} must be a number above 0")
    n, m = ints["policy_term"], ints["prem_term"]
    refuse(~(n >= 1), "policy_term must be 1 or more")
    refuse(~((m >= 1) & (m <= n)), "prem_term must be from 1 to policy_term")
    sid = table["schedule_id"]
    refuse(~education & ~(sid == "none"),
           "schedule_id must be none on the endowment cell, which pays no staged benefit")
    last = schedule_last()
    held = sid.isin(last.index)
    refuse(education & ~held,
           f"schedule_id must name a schedule of {benefit_schedule_file} on the "  # noqa: F821
           f"education cell")
    reach = sid.map(last).where(held, 0)
    refuse(education & ~(reach <= n),
           "the staged schedule's last payment must fall at or before the maturity date, "
           "k at most policy_term")
    refuse(education & ~(ints["issue_age"] + n).isin((17, 18, 20, 21, 22)),
           "issue_age + policy_term must be a maturity age the contract writes on the "
           "education cell, 17, 18, 20, 21 or 22")
    for column in ("mort_adj", "wv_load", "wv_lapse_mult", "apl_default_mult"):
        v = number(column)
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
    for column in ("wv_frac", "pol_loan_util"):
        v = number(column)
        refuse(~((v >= 0) & (v <= 1)), f"{column} must be a number from 0 to 1")
    for column in ("i_cv", "i_std"):
        v = number(column)
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
    v = number("alpha")
    refuse(~((v >= 0) & (v <= 1)), "alpha must be a number from 0 to 1")
    waived = number("pols_wv_init")
    refuse(~((waived >= 0) & (waived < float("inf"))),
           "pols_wv_init must be a finite number, 0 or more")
    refuse(~(education & waiver & (months > 0)) & ~(waived == 0),
           "pols_wv_init must be 0 on the endowment cell, without the waiver and on a "
           "policy not yet in force, duration_mth 0 or less")
    prev, init = number("loan_pp_prev_anniv_init"), number("loan_pp_init")
    for column, v in (("loan_pp_prev_anniv_init", prev), ("loan_pp_init", init)):
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
    refuse((months <= 0) & ~((prev == 0) & (init == 0)),
           "loan_pp_prev_anniv_init and loan_pp_init must be 0 on a policy not yet in "
           "force, duration_mth 0 or less")
    refuse((months > 0) & (months % 12 == 0) & ~(prev == init),
           "loan_pp_prev_anniv_init and loan_pp_init must be equal on a point valued on "
           "an anniversary, whose advance there is month 0's event")
    draws = number("pol_loan_util") > 0
    apl = (number("apl_elected") == 1) & (number("apl_default_mult") > 0)
    refuse(~draws & ~apl & ~((prev == 0) & (init == 0)),
           "loan_pp_prev_anniv_init and loan_pp_init must be 0 on a point that draws no "
           "契約者貸付 and can make no APL advance, pol_loan_util 0 and the APL not "
           "elected or apl_default_mult 0")
    refuse((~apl | (months >= 12 * m)) & ~(prev == init),
           "loan_pp_prev_anniv_init and loan_pp_init must be equal where no APL advance "
           "can be made at the anniversary on or before the valuation date, on a point "
           "that can make none or at or past 払込満了, duration_mth 12 prem_term or more")
    refuse(~(init >= prev), "loan_pp_init must be loan_pp_prev_anniv_init or more, an "
                            "APL advance being 0 or more")
    refuse(~draws & (months < 12) & ~(prev == 0),
           "loan_pp_prev_anniv_init must be 0 in the first policy year on a point that "
           "draws no 契約者貸付 at issue")
    return table


def mort_table():
    """The mortality rates by sex and attained age, from *mort_table.csv*.

    :mod:`~.Endowment_JP_S`'s reader, unchanged; :func:`mort_age_first` checks the table.
    A **[std]** construction anchored on quoted rates of 生保標準生命表2018（死亡保険用）, not a
    copy of the published table.  Read at 満年齢 attained age for both lives — the insured
    and, on the education cell, the 契約者 whose death triggers the waiver.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def lapse_table():
    """Surrender and premium-default rates by policy year, from *lapse_table.csv*.

    The key column ``policy_year`` is the **contractual, 1-based** label, read at
    ``Projection.policy_year(t)`` on the policy clock; both rates are **annual**.
    :mod:`~.Endowment_JP_S`'s reader, unchanged; :func:`lapse_last_year` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="policy_year")     # noqa: F821


def benefit_schedule_table():
    """The staged 学資金 schedules, read from *benefit_schedule_table.csv*.

    Indexed by ``schedule_id``, one row per payment, each giving the **anniversary**
    ``k``, in years from issue, that the payment falls on, and the payment as a fraction of
    基準保険金額.  :mod:`~.Endowment_JP_S`'s reader, unchanged; :func:`schedule_last` checks
    the table.  The maturity benefit is not a row here.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / benefit_schedule_file,                         # noqa: F821
        index_col="schedule_id")


def schedule_last():
    """The last anniversary each staged schedule pays at, the table checked first: a
    Series by ``schedule_id``.

    :func:`model_point_table` asks it before any point is read, so a schedule table it
    cannot read is refused before any value of it is, and holds each education point's
    schedule to the table and to its term.  The rules, each over the whole table, the
    first that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``schedule_id`` is a name other than none, the endowment cell's code for no
       schedule;
    2. each ``k`` is a whole number from 1 to 22, read by its value: a staged 学資金 falls at
       an anniversary after issue, and at or before the maturity date, which the contract
       writes at an age of 22 at the latest, :func:`model_point_table`'s maturity ages,
       the child being 0 or more at issue; so no point the contract issues reaches a later
       anniversary, and the schedule's arrays, as wide as the last, stay small;
    3. no schedule names one ``k`` twice;
    4. each ``benefit_pct`` is a number from 0 to 1, one payment of at most 基準保険金額.

    The order of the rows is free, and it is kept: each array places a payment by its
    anniversary alone, and the sums keep the order the rows stand in, the order of
    :mod:`~.Endowment_JP_S`'s ``benefit_schedule`` dict, which its ``sum`` runs over:
    :func:`benefit_pct_cum_array` adds each schedule's payments in it, and
    :func:`benefit_k_array` holds each schedule's anniversaries in it.
    """
    name = benefit_schedule_file                                     # noqa: F821
    tbl = benefit_schedule_table().reset_index()
    lines = tbl.index + 2
    ids = tbl["schedule_id"]
    named = ids.map(lambda v: isinstance(v, str) and v != "none")
    bad = lines[(~named).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: schedule_id must be a name other than none; it is not "
                         f"on line {bad}")
    ks = pd.to_numeric(tbl["k"], errors="coerce")                    # noqa: F821
    bad = lines[(~((ks % 1 == 0) & (ks >= 1) & (ks <= 22))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: k must be a whole number from 1 to 22, the latest "
                         f"maturity age the contract writes; it is not on line {bad}")
    ks = ks.astype("int64")
    faults = []
    pairs = pd.MultiIndex.from_arrays([ids, ks])                     # noqa: F821
    for s, k in sorted(set(pairs[pairs.duplicated()])):
        faults.append(f"schedule {s}, k {k} is on lines "
                      f"{lines[((ids == s) & (ks == k)).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: a schedule must name each k once; " + "; ".join(faults))
    pct = pd.to_numeric(tbl["benefit_pct"], errors="coerce")         # noqa: F821
    bad = lines[(~((pct >= 0) & (pct <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: benefit_pct must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return ks.groupby(ids).max()


def schedule_k_last():
    """The last anniversary any staged schedule of *benefit_schedule_table.csv* pays at, 0
    where the table holds none: an int.

    Read once :func:`schedule_last` has checked the table, which holds each anniversary
    from 1 to 22: 20 as shipped, the staged grid's last payment.  :func:`benefit_pct_array`
    and :func:`benefit_pct_cum_array` are one wider; ``Projection.benefit_pct`` returns 0.0
    at an anniversary past it, as :mod:`~.Endowment_JP_S`'s lookup does, and
    ``Projection.benefit_pct_cum`` reads every later anniversary at it, where
    :mod:`~.Endowment_JP_S`'s sum takes every payment.
    """
    last = schedule_last()
    return int(last.max()) if len(last) else 0


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` and ``Projection.proj_len`` ask it, or
    :func:`mort_age_last`, which asks it, before they read the table, and
    :func:`mort_table_array` is sized from the two, so a table it cannot read is refused
    before any value of it is.  The rules, each over the whole table, the first that fails
    raising ``ValueError`` and naming the lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53``
       in size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs from the table's first age to its last, one row an age, none below 0:
       the projection reads a rate at each attained age a policy reaches, of either life,
       and the value construction at each age from the issue age to the end of the term.
       Every fault is named in one message: an age below 0 and an age a sex repeats each
       with its lines, and each span of ages a sex lacks, found from the ages it holds, so
       that a stray age far past the others is named at once, or a sex the table lacks;
    4. each ``mort_rate`` is a number from 0 to 1, a probability.  The cap reads the
       projection's rate, and the value construction reads the table's uncapped.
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
        if expected <= last:
            spans.append([expected, last])
        for low, high in spans:
            faults.append(f"no line holds sex {s}, "
                          + (f"ages {low} to {high}" if high > low else f"age {low}"))
    if faults:
        raise ValueError(f"{name}: the ages of each sex must run from {first}, the "
                         f"table's first, to {last}, its last, one row an age, none below "
                         f"0; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, every sex alike.

    Read once :func:`mort_age_first` has checked the table, which holds each sex to the
    same span, so it is the last age of either sex: 60 as shipped.  ``Projection.proj_len``
    refuses a point whose cover reads past it, and ``Projection.mort_rate_at_age`` a read
    past it; :func:`mort_table_array` holds the ages from :func:`mort_age_first` to it.
    """
    mort_age_first()
    ages = pd.to_numeric(mort_table().reset_index()["age"])          # noqa: F821
    return int(ages.max())


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate_base`` and ``Projection.default_rate_py`` ask it before they
    read the table, and read every later policy year at it, :mod:`~.Endowment_JP_S`'s
    ``tbl.index.max()``, and :func:`lapse_rate_array` and :func:`default_rate_array` are
    sized from it.  The rules, the first that fails raising ``ValueError`` and naming the
    lines, the header line 1: each policy year is a whole number, read by its value, below
    ``2**53`` in size; the years run from 1, one row a year, without a gap or a repeat,
    since each policy year from the first is read, every fault named in one message, a
    year below 1 and a repeated one each with its lines, and each span the table lacks,
    found from the years it holds; and each
    ``lapse_rate`` and ``default_rate`` is a number from 0 to 1, a probability: past 1 the
    monthly surrender rate has no real value, and a default rate past 1 advances more than
    the premium.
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
    for column in ("lapse_rate", "default_rate"):
        rates = pd.to_numeric(tbl[column], errors="coerce")          # noqa: F821
        bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"on line {bad}")
    return int(held[-1])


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


def is_education():
    """1 where a model point's ``cell`` is the education cell, 学資保険, else 0: int64
    [point].

    :mod:`~.Endowment_JP_S`'s comparisons, ``cell() == "education"`` and its converse,
    made element by element, exactly; :func:`model_point_table` has refused a cell other
    than ``endowment`` and ``education``.
    """
    cells = model_point_table()["cell"].tolist()
    out = np.zeros(len(cells), dtype="int64")                        # noqa: F821
    for i in range(len(cells)):
        out[i] = 1 if cells[i] == "education" else 0
    return out


def sex_code():
    """The row of the mortality table each model point's insured selects: int64 [point],
    0 for M and 1 for F.

    The key :mod:`~.Endowment_JP_S` reads *mort_table.csv* by, numbered as
    :func:`mort_table_array` numbers the two sexes.  :func:`model_point_table` has refused
    any other sex, and each sex is a whole run of the mortality table's ages, which
    :func:`mort_age_first` checks.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def ph_sex_code():
    """The row of the mortality table each model point's 契約者 selects: int64 [point], 0
    for M and 1 for F on the education cell, and -1 on the endowment cell.

    The second life's sex, numbered as :func:`sex_code` numbers the insured's;
    :func:`model_point_table` has refused any other on the education cell.  The endowment
    cell has no 契約者, and its column is blank: -1 is no row of the table, and no formula
    reads it, ``Projection.ph_sex_code`` refusing the endowment cell first, as
    :mod:`~.Endowment_JP_S`'s ``ph_sex`` does.
    """
    table = model_point_table()
    cells = table["cell"].tolist()
    sexes = table["ph_sex"].tolist()
    out = np.full(len(cells), -1, dtype="int64")                     # noqa: F821
    for i in range(len(cells)):
        if cells[i] == "education":
            out[i] = ("M", "F").index(sexes[i])
    return out


def issue_age():
    """The 被保険者's 契約年齢 of every model point: int64 [point].

    Read as :mod:`~.Endowment_JP_S` reads it, ``int`` of the number, which truncates a
    fraction; :func:`model_point_table` has refused one that is not a finite number below
    ``2**53`` in size, or is below 0.
    """
    ages = pd.to_numeric(model_point_table()["issue_age"])           # noqa: F821
    return ages.to_numpy(dtype="int64")


def ph_issue_age():
    """The 契約者's 契約年齢 of every model point: int64 [point], -1 on the endowment cell.

    Read on the education cell as :mod:`~.Endowment_JP_S` reads it, ``int`` of the number,
    which truncates a fraction; :func:`model_point_table` has refused one there that is
    not a finite number, 0 or more and below ``2**53`` in size.  The endowment cell has no
    契約者, and its column is blank: -1 there, which no formula reads,
    ``Projection.ph_issue_age`` refusing the endowment cell first.
    """
    table = model_point_table()
    ages = pd.to_numeric(table["ph_issue_age"], errors="coerce")     # noqa: F821
    return ages.where(table["cell"] == "education", -1).to_numpy(dtype="int64")


def sum_assured():
    """S, the 基準保険金額 of every model point, JPY: float64 [point].

    :func:`model_point_table` has held each to a number above 0.
    """
    return pd.to_numeric(model_point_table()["sum_assured"]).to_numpy(  # noqa: F821
        dtype="float64")


def policy_term():
    """n, the 保険期間 of every model point in years: int64 [point].

    Read as :mod:`~.Endowment_JP_S` reads it, ``int`` of the number, which truncates a
    fraction; :func:`model_point_table` has refused one that is not a finite number below
    ``2**53`` in size, or below 1, and an education term off the maturity ages the
    contract writes.
    """
    terms = pd.to_numeric(model_point_table()["policy_term"])        # noqa: F821
    return terms.to_numpy(dtype="int64")


def prem_term():
    """m, the 保険料払込期間 of every model point in years: int64 [point].

    Read as :mod:`~.Endowment_JP_S` reads it, ``int`` of the number, which truncates a
    fraction; :func:`model_point_table` has refused one that is not a finite number below
    ``2**53`` in size, and one outside 1 to ``policy_term``.
    """
    terms = pd.to_numeric(model_point_table()["prem_term"])          # noqa: F821
    return terms.to_numpy(dtype="int64")


def premium_annual():
    """P, the level annual gross premium of every model point, JPY: float64 [point].

    :func:`model_point_table` has held each to a number above 0.
    """
    return pd.to_numeric(model_point_table()["premium_annual"]).to_numpy(  # noqa: F821
        dtype="float64")


def schedule_code():
    """The row of the schedule's arrays each model point's ``schedule_id`` selects: int64
    [point], 0 for none.

    Row 0 of :func:`benefit_pct_array` and :func:`benefit_pct_cum_array` is no schedule,
    all zero, the endowment cell's ``none``; row ``r`` from 1 is the ``r``-th schedule of
    *benefit_schedule_table.csv* in the order of :func:`schedule_last`'s ids, sorted.
    :mod:`~.Endowment_JP_S`'s ``benefit_schedule`` looks the id up in the table and finds
    nothing for ``none``; :func:`model_point_table` has held the id to ``none`` on the
    endowment cell and to a schedule of the table on the education cell.
    """
    held = schedule_last().index.tolist()
    ids = model_point_table()["schedule_id"].tolist()
    out = np.zeros(len(ids), dtype="int64")                          # noqa: F821
    for i in range(len(ids)):
        out[i] = held.index(ids[i]) + 1 if ids[i] in held else 0
    return out


def waiver():
    """Whether each model point carries the 保険料払込免除: int64 [point], 1 or 0.

    The number :func:`model_point_table` has held to 0 or 1, and to 0 on the endowment
    cell, as an int: ``bool`` of it is :mod:`~.Endowment_JP_S`'s reading of the column.
    """
    return pd.to_numeric(model_point_table()["waiver"]).to_numpy(    # noqa: F821
        dtype="int64")


def apl_elected():
    """Whether each model point elects the 自動振替貸付: int64 [point], 1 or 0, read as
    :func:`waiver` is."""
    return pd.to_numeric(model_point_table()["apl_elected"]).to_numpy(  # noqa: F821
        dtype="int64")


def apl_default_mult():
    """The multiplier on the table premium-default rate of every model point: float64
    [point].

    :func:`model_point_table` has held each to a finite number, 0 or more.
    """
    return pd.to_numeric(model_point_table()["apl_default_mult"]).to_numpy(  # noqa: F821
        dtype="float64")


def pol_loan_util():
    """The share of the first anniversary's value each model point draws as a 契約者貸付
    at issue: float64 [point].

    :func:`model_point_table` has held each from 0 to 1.
    """
    return pd.to_numeric(model_point_table()["pol_loan_util"]).to_numpy(  # noqa: F821
        dtype="float64")


def dyn_lapse():
    """Whether each model point has the dynamic-surrender module on: int64 [point], 1 or
    0, read as :func:`waiver` is."""
    return pd.to_numeric(model_point_table()["dyn_lapse"]).to_numpy(  # noqa: F821
        dtype="int64")


def mort_adj():
    """The multiplier on the 被保険者's table rate of every model point: float64 [point].

    :func:`model_point_table` has held each to a finite number, 0 or more.
    """
    return pd.to_numeric(model_point_table()["mort_adj"]).to_numpy(  # noqa: F821
        dtype="float64")


def wv_load():
    """The multiplier on the 契約者's table rate of every model point: float64 [point].

    :func:`model_point_table` has held each to a finite number, 0 or more.
    """
    return pd.to_numeric(model_point_table()["wv_load"]).to_numpy(   # noqa: F821
        dtype="float64")


def wv_frac():
    """The share of 契約者 decrements the waiver takes on every model point: float64
    [point].

    :func:`model_point_table` has held each from 0 to 1.
    """
    return pd.to_numeric(model_point_table()["wv_frac"]).to_numpy(   # noqa: F821
        dtype="float64")


def wv_lapse_mult():
    """The surrender multiplier on the waived strand of every model point: float64
    [point].

    :func:`model_point_table` has held each to a finite number, 0 or more.
    """
    return pd.to_numeric(model_point_table()["wv_lapse_mult"]).to_numpy(  # noqa: F821
        dtype="float64")


def policy_count():
    """The ``policy_count`` of every model point, the paying strand: float64 [point].

    :func:`model_point_table` has checked it: a number, zero or more.
    """
    return pd.to_numeric(model_point_table()["policy_count"]).to_numpy(  # noqa: F821
        dtype="float64")


def duration_mth():
    """The ``duration_mth`` of every model point, in whole months: int64 [point].

    :func:`model_point_table` has checked that each is whole and below ``2**53`` in size,
    so a duration written as ``125.0`` is the int 125.
    """
    months = pd.to_numeric(model_point_table()["duration_mth"])      # noqa: F821
    return months.to_numpy(dtype="int64")


def i_cv():
    """The cash-value basis rate fixed at each model point's issue: float64 [point].

    :func:`model_point_table` has held each to a finite number, 0 or more.
    """
    return pd.to_numeric(model_point_table()["i_cv"]).to_numpy(      # noqa: F821
        dtype="float64")


def alpha():
    """The acquisition-deduction rate fixed at each model point's issue: float64 [point].

    :func:`model_point_table` has held each from 0 to 1.
    """
    return pd.to_numeric(model_point_table()["alpha"]).to_numpy(     # noqa: F821
        dtype="float64")


def i_std():
    """The reference valuation rate fixed at each model point's issue: float64 [point].

    :func:`model_point_table` has held each to a finite number, 0 or more.
    """
    return pd.to_numeric(model_point_table()["i_std"]).to_numpy(     # noqa: F821
        dtype="float64")


def pols_wv_init():
    """The waived policies of every model point in force at the valuation date: float64
    [point].

    :func:`model_point_table` has held each to a finite number, 0 or more, and to 0 where
    no policy can be waived.
    """
    return pd.to_numeric(model_point_table()["pols_wv_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def loan_pp_prev_anniv_init():
    """The 契約者貸付 and APL balance of every model point at the anniversary on or before
    the valuation date, before that anniversary's advance, per policy: float64 [point].

    History, which :func:`model_point_table` holds to a finite number, 0 or more, and to
    the rules of the draw and the advance.
    """
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["loan_pp_prev_anniv_init"]).to_numpy(dtype="float64")


def loan_pp_init():
    """The 契約者貸付 and APL balance of every model point entering month 0, per policy:
    float64 [point].

    History, which :func:`model_point_table` holds as it holds
    :func:`loan_pp_prev_anniv_init`.
    """
    return pd.to_numeric(model_point_table()["loan_pp_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def mort_table_array():
    """The table mortality rates by sex and attained age, from *mort_table.csv*: float64
    [sex, age].

    Row ``s`` is a sex, M 0 and F 1, as :func:`sex_code` and :func:`ph_sex_code` number
    each life's, and column ``a - first`` the attained age ``a``, ``first`` being
    :func:`mort_age_first`, 0 as shipped: the table's ages alone, from the first to
    :func:`mort_age_last`, 61 wide as shipped.  ``basiclife.BasicTerm_SC``'s
    ``mort_table_array`` pads its table from age 0, so that the index is the age; padded
    so, a table moved whole to far ages, which every frame refuses by name, would be as
    wide as its last age when this cell is asked alone, 16 TiB at ``2**40``
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
    ``Projection.mort_rate_at_age``, the one cell that reads the table, reads it at the age
    less the first, and refuses an age below the first or past the last, naming the point.
    Asks :func:`mort_age_first` first, which checks the table: each sex runs over every age
    from the first to the last, one row an age, so no cell is padding, and each rate is a
    number from 0 to 1.
    """
    first = mort_age_first()
    width = mort_age_last() - first + 1
    tbl = mort_table().reset_index()
    ages = pd.to_numeric(tbl["age"]).to_numpy(dtype="int64")         # noqa: F821
    rates = pd.to_numeric(tbl["mort_rate"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.full((2, width), np.nan)                                # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), ages[i] - first] = rates[i]
    return out


def lapse_rate_array():
    """The base annual surrender rate by policy year, from *lapse_table.csv*: float64
    [policy year].

    Element ``y`` is the ``lapse_rate`` of policy year ``y``, from 1 to
    :func:`lapse_last_year`, which checks the table first: the years run from 1 without a
    gap.  Element 0, no policy year, holds NaN, which no formula reads:
    ``Projection.lapse_rate_base`` reads a policy year of cover, 1 or more, at most the
    last, which it reads every later year at, as :mod:`~.Endowment_JP_S` does.
    """
    last = lapse_last_year()
    tbl = lapse_table().reset_index()
    years = pd.to_numeric(tbl["policy_year"]).to_numpy(dtype="int64")  # noqa: F821
    rates = pd.to_numeric(tbl["lapse_rate"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full(last + 1, np.nan)                                  # noqa: F821
    out[years] = rates
    return out


def default_rate_array():
    """The annual premium-default rate by policy year, from *lapse_table.csv*: float64
    [policy year].

    Element ``y`` is the ``default_rate`` of policy year ``y``, tabled as
    :func:`lapse_rate_array` tables the surrender rate, element 0 NaN, which no formula
    reads: ``Projection.default_rate_py`` reads the policy year a premium falls due in, 1
    or more, at most the last, which it reads every later year at.
    """
    last = lapse_last_year()
    tbl = lapse_table().reset_index()
    years = pd.to_numeric(tbl["policy_year"]).to_numpy(dtype="int64")  # noqa: F821
    rates = pd.to_numeric(tbl["default_rate"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full(last + 1, np.nan)                                  # noqa: F821
    out[years] = rates
    return out


def benefit_pct_array():
    """The staged 学資金 by schedule and anniversary, from *benefit_schedule_table.csv*:
    float64 [schedule, k].

    Row ``r`` is the schedule :func:`schedule_code` numbers ``r``, row 0 none, and column
    ``k`` the anniversary ``k``, from 0, :func:`schedule_k_last` plus one wide, 21 as
    shipped: element ``[r, k]`` is the fraction of S the schedule pays at ``k``, and 0.0
    at every anniversary it names no payment at, as :mod:`~.Endowment_JP_S`'s
    ``benefit_schedule().get(k, 0.0)`` returns, row 0 throughout.  No cell is padding:
    ``Projection.benefit_pct``, which reads it, returns 0.0 itself at an anniversary past
    the last, as :mod:`~.Endowment_JP_S` does, and :func:`schedule_last` has checked the
    table first.
    """
    held = schedule_last().index.tolist()
    width = schedule_k_last() + 1
    tbl = benefit_schedule_table().reset_index()
    ids = tbl["schedule_id"].tolist()
    ks = pd.to_numeric(tbl["k"]).astype("int64").tolist()           # noqa: F821
    pcts = pd.to_numeric(tbl["benefit_pct"]).tolist()                # noqa: F821
    out = np.zeros((len(held) + 1, width))                           # noqa: F821
    for i in range(len(ids)):
        out[held.index(ids[i]) + 1, ks[i]] = pcts[i]
    return out


def benefit_pct_cum_array():
    """G, the staged fraction paid to and including each anniversary, by schedule and
    anniversary, from *benefit_schedule_table.csv*: float64 [schedule, k].

    Shaped as :func:`benefit_pct_array`: element ``[r, k]`` is the sum of schedule ``r``'s
    payments at anniversaries up to and including ``k``, 0.0 before its first and row 0
    throughout, and the last column the schedule's whole, which ``Projection.henreiritsu``
    reads.  Each is :mod:`~.Endowment_JP_S`'s ``benefit_pct_cum(k)``, ``sum`` over the
    schedule's payments in the order their rows stand in the table, the order of
    :mod:`~.Endowment_JP_S`'s ``benefit_schedule`` dict, each payment taken or left by its
    anniversary alone and none moved: the same floats added by the same ``sum`` in the
    same order on any Python, so that ``Projection.benefit_pct_cum``, which reads it,
    returns :mod:`~.Endowment_JP_S`'s number to the last bit, where a total formed again
    in a compiled cell would be another sum.  The order is no detail: a compensated sum
    parts with it on payments of 1, 2**-53 and twice 2**-106 (JPLIB-SEC-PLAN.md §4), and
    so does a plain one, Python 3.11's, on the shipped payments.
    """
    held = schedule_last().index.tolist()
    width = schedule_k_last() + 1
    tbl = benefit_schedule_table().reset_index()
    ids = tbl["schedule_id"].tolist()
    ks = pd.to_numeric(tbl["k"]).astype("int64").tolist()           # noqa: F821
    pcts = pd.to_numeric(tbl["benefit_pct"]).tolist()                # noqa: F821
    out = np.zeros((len(held) + 1, width))                           # noqa: F821
    for r in range(len(held)):
        rows = [(ks[i], pcts[i]) for i in range(len(ids)) if ids[i] == held[r]]
        for k in range(width):
            out[r + 1, k] = sum([g for s, g in rows if s <= k])
    return out


def benefit_count():
    """The number of payments each staged schedule of *benefit_schedule_table.csv* names:
    int64 [schedule].

    Row ``r`` is the schedule :func:`schedule_code` numbers ``r``, row 0 none, which names
    none: 1 and 6 as shipped.  ``Projection.edu_epv`` reads each schedule's
    :func:`benefit_k_array` to its own count.
    """
    held = schedule_last().index.tolist()
    ids = benefit_schedule_table().reset_index()["schedule_id"].tolist()
    out = np.zeros(len(held) + 1, dtype="int64")                     # noqa: F821
    for r in range(len(held)):
        out[r + 1] = ids.count(held[r])
    return out


def benefit_k_array():
    """The anniversaries of each staged schedule's payments, in the order their rows stand
    in *benefit_schedule_table.csv*: int64 [schedule, j].

    Row ``r`` is the schedule :func:`schedule_code` numbers ``r``, row 0 none, and its
    first :func:`benefit_count` columns, ``j`` from 0, the anniversary ``k`` of each of its
    payments in the order of its rows, the order of :mod:`~.Endowment_JP_S`'s
    ``benefit_schedule`` dict, which its ``sum`` runs over: 3, 6, 12, 15, 18 and 20 as
    shipped.  As wide as the schedule naming the most payments, 6 as shipped; a schedule
    naming fewer holds 0 past them, an anniversary no payment falls at, which no formula
    reads: ``Projection.edu_epv``, which adds the payments after an anniversary in this
    order, reads each schedule to its own count.
    """
    held = schedule_last().index.tolist()
    tbl = benefit_schedule_table().reset_index()
    ids = tbl["schedule_id"].tolist()
    ks = pd.to_numeric(tbl["k"]).astype("int64").tolist()           # noqa: F821
    rows = [[ks[i] for i in range(len(ids)) if ids[i] == s] for s in held]
    out = np.zeros((len(held) + 1, max([len(r) for r in rows] + [0])),  # noqa: F821
                   dtype="int64")
    for r in range(len(held)):
        out[r + 1, :len(rows[r])] = rows[r]
    return out


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

benefit_schedule_file = "benefit_schedule_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
