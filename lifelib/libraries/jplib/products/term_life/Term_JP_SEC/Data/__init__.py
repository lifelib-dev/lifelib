# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The five input CSVs are read here, **once per model**, and referenced from
:mod:`~.Term_JP_SEC.Projection` as ``data``. :mod:`~.Term_JP_SEC.Projection` is
parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized
Space reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/term_life/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Term_JP_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Three of the tables are Term_JP_S's.** The mortality table, the lapse table and the
premium table are the files :mod:`~.Term_JP_S` reads, read here in place by
:mod:`~.Term_JP_S`'s own readers: one copy of each table serves both models, so an edit to
one reaches both. The model point table, ``model_point_table_sec.csv``, and the 復活 pool,
``lapse_pool_sec.csv``, are this model's own; the first sits beside :mod:`~.Term_JP_S`'s
``model_point_table.csv``, which this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

======================  ==========================  ==============================
Reference               Cells                       File
======================  ==========================  ==============================
model_point_file        model_point_table()         model_point_table_sec.csv
lapse_pool_file         lapse_pool()                lapse_pool_sec.csv
mort_table_file         mort_table()                mort_table.csv
lapse_table_file        lapse_table()               lapse_table.csv
prem_rate_file          prem_rate_table()           prem_rate_table.csv
======================  ==========================  ==============================

:func:`prem_anchor_table` is derived from :func:`prem_rate_table` rather than read from a
sixth file, so it costs no extra read.

**The model point table is checked as it is read.** Five of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and
the opening state of a point in force, ``premium_mth_pp_init``, ``wop_waived_frac_init`` and
``cohort_frac_init``. :func:`model_point_table` refuses a table that lacks one, repeats a
``point_id``, holds a count, a duration or a state no policy can have, or a policy to be
issued more than ``future_horizon_mth`` months after the valuation date, 120 as shipped:
future new business is written over a stated horizon, so that no frame runs longer than
cover from issue plus that horizon. Set to 0, the Reference refuses future new business
altogether. A longer horizon projects in modelx, but the compiled model's caches are sized
for the shipped 120 months (``spec_sec.py``): it needs ``t`` there raised to
12 x 60 + the horizon + 2 and a rebuild, or a frame longer than 840 months raises
``IndexError`` compiled, naming nothing, at the first month past the caches. It refuses,
too, what :mod:`~.Term_JP_S` projects without a word or meets only when a projection
reaches it: a module flag that is not 0 or 1, since ``bool`` of a blank is True; a code
that names no sex, term shape, premium mode or contract boundary; an age or a term that is
not a finite number below ``2**53`` in size, or a sum assured that is not a number above 0;
a 歳満了 expiry the contract does not write, which ``product-spec.md`` gives as 60, 65, 70
or 80, held to that set as a code is to its own; a 歳満了 expiry or a 年満了 ceiling at or
below the issue age, which would project an empty frame; and a premium of the term under
way where it is not read, missing where it is, or 0, where every premium holds the ¥248
policy fee [S2]. The checks run in turn, and the first that fails raises, naming the
missing column or every point that fails it.

**The 復活 pool is checked as it is read.** :func:`lapse_pool` refuses a companion row for
a point the table lacks, at a lag that predates issue, twice for one point and lag, with
lives counted that are not a number, zero or more, with lives per policy issued that are
not a number from 0 to 1, a share of the issued cohort as ``cohort_frac_init`` is, or with
the two not the same lives over one count issued for the point, its ``policy_count`` over
its ``cohort_frac_init`` where that share is above 0.  How many lags a point holds is a
rule of the product, since the window is ``Projection.reinstate_window``, so
``Projection.proj_len`` checks it, from :func:`lapse_pool_count` and
:func:`lapse_pool_last`. Whether a point is still in cover at the valuation date, and
whether the contract issues its age, term and ceiling, are rules of the product too, which
``Projection.proj_len`` checks against its own References, the contract the compiled
model's caches are sized from as they are from the horizon.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat or leave a gap
the projection would read, naming the keys. A value that is blank, text, infinite or
outside its range is refused, naming the file, the column and its lines, whether or not a
point reads it: ``Projection.mort_rate`` caps the annual rate with ``min``, which keeps its
first argument unless a later one compares smaller, and no comparison with NaN holds, so
the cap is written with its bound second and a NaN would stay NaN; but an infinity is a
number, which the cap reads as 1, certain death. The check of each table is in the cell a
projection asks before it reads the table, and the one its arrays and extents are sized
from: :func:`mort_age_first`, beside :func:`mort_age_last`, for the mortality table;
:func:`lapse_last_year` for the lapse table; and :func:`prem_anchor_table` for the premium
table. A read beyond the mortality table's ages is refused by the one ``Projection`` cell
that reads it, naming the point, where :mod:`~.Term_JP_S`'s lookup raised ``KeyError``.

**The vectors.** The readers return what the files hold, and no
:mod:`~.Term_JP_SEC.Projection` cell but ``model_point``, a reporting cell, reads them.
The others read the arrays below instead, one element at a time, a model point's
attribute being the element at its position, ``data.issue_age()[idx]``. That is what lets
the model compile to C, as ``basiclife.BasicTerm_SC`` does: each array is a numpy vector
or table of int64 or float64, which compiles to a typed memoryview, never one of bools,
objects or text, and each count, extent or width is an int.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.Term_JP_S` reads each value: the sex into the row of the mortality table
and of the premium scale it selects, M 0 and F 1; the term shape and the contract boundary
into a flag each; the premium mode into the months between payments; and each module flag
into an int. The premium of the term under way, blank where the term under way began at
the valuation date or later, becomes a value, 0.0 where blank, beside a 0/1 flag, so no
NaN reaches a formula. And each table keyed by more than a number becomes an
integer-indexed array: the mortality table, keyed by sex and age, is tabled by sex and
held from its first age, so that the index is the attained age less the first; the lapse
table is a vector by policy year; the pool, keyed by point and lag, is tabled by point and
lag; the published premium cells, keyed by sex, issue age and term, are held row by row,
each key and rate a vector; and each sex's anchor cell, from which the **[std]** extension
prices the cells no carrier publishes, is held by sex:

==============================  =======  ================  =================================
Cells                           dtype    Shape             From
==============================  =======  ================  =================================
point_id()                      int64    [point]           the table's index
issue_age()                     int64    [point]           ``issue_age``
sex_code()                      int64    [point]           ``sex``: 0 for M, 1 for F
is_nen()                        int64    [point]           ``term_type``, 1 where ``nen``
is_current_term()               int64    [point]           ``contract_boundary``, 1 where
                                                           ``current_term``
policy_term()                   int64    [point]           ``term_y`` on a 年満了 point,
                                                           ``expiry_age`` less the issue
                                                           age on a 歳満了 one
renew_ceiling()                 int64    [point]           ``renew_ceiling``
sum_assured()                   float64  [point]           ``sum_assured``
prem_mode_months()              int64    [point]           ``premium_mode``, decoded
living_needs()                  int64    [point]           ``living_needs``, 0/1
wop()                           int64    [point]           ``wop``, 0/1
reinstatement()                 int64    [point]           ``reinstatement``, 0/1
policy_count()                  float64  [point]           ``policy_count``
duration_mth()                  int64    [point]           ``duration_mth``
premium_mth_pp_init()           float64  [point]           ``premium_mth_pp_init``, 0.0
                                                           where blank
has_premium_mth_pp_init()       int64    [point]           1 where given, 0 where blank
wop_waived_frac_init()          float64  [point]           ``wop_waived_frac_init``
cohort_frac_init()              float64  [point]           ``cohort_frac_init``
lapse_pool_count()              int64    [point]           *lapse_pool_sec.csv*
lapse_pool_last()               int64    [point]           *lapse_pool_sec.csv*
lapse_pool_max()                int      scalar            *lapse_pool_sec.csv*, checked
lapse_pool_init()               float64  [point, lag]      *lapse_pool_sec.csv*
lapse_pool_frac_init()          float64  [point, lag]      *lapse_pool_sec.csv*
mort_age_first()                int      scalar            *mort_table.csv*, checked
mort_age_last()                 int      scalar            *mort_table.csv*
mort_table_array()              float64  [sex, age]        *mort_table.csv*
lapse_last_year()               int      scalar            *lapse_table.csv*, checked
lapse_table_array()             float64  [policy year]     *lapse_table.csv*
prem_cell_count()               int      scalar            *prem_rate_table.csv*, checked
prem_cell_sex()                 int64    [cell]            ``sex``: 0 for M, 1 for F
prem_cell_issue_age()           int64    [cell]            ``issue_age``
prem_cell_term_y()              int64    [cell]            ``term_y``
prem_cell_rate()                float64  [cell]            ``rate_per_5m``
prem_anchor_rate()              float64  [sex]             the anchor's ``rate_per_5m``
prem_anchor_issue_age()         int64    [sex]             the anchor's ``issue_age``
prem_anchor_term_y()            int64    [sex]             the anchor's ``term_y``
prem_anchor_fee()               float64  [sex]             the anchor's ``policy_fee_m``
==============================  =======  ================  =================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Term_JP_SEC.Projection`. The compiler types an array cell as a memoryview only once
it has seen that every use of it, in either Space, is an element read: one ``len()``,
slice, loop over it or numpy call on it anywhere, and the cell compiles as a Python object.
So an array derived here reads the table's column, never another cell's array, and a width
comes from a table or a count cell.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53`` in
size, when :func:`point_id` is first read, as a refusal reads it; and an issue age, a term's
column or a ceiling that is not below ``2**53`` in size, by :func:`model_point_table` itself,
which numpy would otherwise cast to the least int64 without a word. A fraction of a year
truncates, as :mod:`~.Term_JP_S`'s ``int`` truncates it.

.. rubric:: The mortality table is a proxy, and deliberately so

``mort_table.csv`` is :mod:`~.Term_JP_S`'s **[std]** construction, the canonical jplib
proxy for 生保標準生命表2018（死亡保険用）, anchored on rates read from the published
table [REG-R18] and log-linear between them, because the publisher's terms prohibit
reproducing the table itself [REG-R21]; :mod:`~.Term_JP_S`'s ``Data`` docstring gives the
construction. To swap in a company basis, replace ``mort_table.csv`` with a same-schema
file, or point ``mort_table_file`` at a different name, and clear the cache; the change
reaches :mod:`~.Term_JP_S` too, which reads the same file. A compiled model clears no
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
    :mod:`~.Term_JP_S`'s, but ``pols_if_init``, which ``policy_count`` replaces, and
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
    6. each of ``living_needs``, ``wop`` and ``reinstatement`` is 0 or 1.
       :mod:`~.Term_JP_S` reads each with ``bool``, and ``bool`` of a blank, NaN, is True,
       and of any text, ``"0"`` among it, True too, so one bad cell would switch a module
       on without a word;
    7. ``sex`` is M or F, ``term_type`` nen or sai, ``premium_mode`` monthly, semiannual or
       annual and ``contract_boundary`` ceiling or current_term;
    8. ``issue_age`` and ``renew_ceiling`` are finite numbers below ``2**53`` in size, and
       so are ``term_y`` on a 年満了 point and ``expiry_age`` on a 歳満了 one, the column
       each reads its term from, which :mod:`~.Term_JP_S` reads with ``int``; and
       ``sum_assured`` is a number above 0, the cover every policy in force holds;
    9. a 歳満了 point's ``expiry_age`` is one the contract writes, 60, 65, 70 or 80
       (``product-spec.md``), as each code of rule 7 is one of its set;
    10. a 歳満了 point's ``expiry_age`` and a 年満了 point's ``renew_ceiling`` are above
        its ``issue_age``, without which its frame from issue would be empty;
    11. the opening state is a number in its range: ``wop_waived_frac_init``, a share of
        the policies in force, and ``cohort_frac_init``, a share of the policies issued,
        each from 0 to 1;
    12. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue values: 0
        for the waived share and 1 for the cohort's share;
    13. the waived share is 0 unless the waiver module is on;
    14. ``premium_mth_pp_init``, the premium of the 保険期間 under way, is a whole number of
        yen above 0, since every premium holds the ¥248 policy fee [S2], on a point in force
        whose term under way began before the valuation month, ``duration_mth`` above 0 and
        not a whole number of terms, ``12 n``, ``n`` the term in years; and it is blank on
        every other point, whose term under way, if any, starts at the valuation date or
        later and is priced at today's scale.  It is read exactly where it is present
        (``Projection.premium_held``, through :func:`has_premium_mth_pp_init`), and the
        decline at the end of its term divides by it.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    read = ("point_id", "policy_count", "duration_mth", "premium_mth_pp_init",
            "wop_waived_frac_init", "cohort_frac_init", "sex", "issue_age", "term_type",
            "term_y", "expiry_age", "renew_ceiling", "sum_assured", "premium_mode",
            "living_needs", "wop", "reinstatement", "contract_boundary")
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
    for column in ("living_needs", "wop", "reinstatement"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v == 0) | (v == 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or 1; it is not at point_id "
                             f"{bad}")
    for column, codes in (("sex", ("M", "F")), ("term_type", ("nen", "sai")),
                          ("premium_mode", ("monthly", "semiannual", "annual")),
                          ("contract_boundary", ("ceiling", "current_term"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    nen = table["term_type"] == "nen"
    ints = {}
    for column, where, what in (("issue_age", None, ""), ("renew_ceiling", None, ""),
                                ("term_y", nen, " on a nen point"),
                                ("expiry_age", ~nen, " on a sai point")):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        read = pd.Series(True, index=table.index) if where is None else where  # noqa: F821
        bad = table.index[read & ~((v > -float("inf")) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a finite number{what}; it is not "
                             f"at point_id {bad}")
        bad = table.index[read & ~(v.abs() < 2.0 ** 53)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size{what}; it is "
                             f"not at point_id {bad}")
        ints[column] = v.where(read, 0.0).astype("int64")
    v = pd.to_numeric(table["sum_assured"], errors="coerce")         # noqa: F821
    bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: sum_assured must be a number above 0; it is not at "
                         f"point_id {bad}")
    expiry = pd.to_numeric(table["expiry_age"], errors="coerce")     # noqa: F821
    bad = table.index[~nen & ~expiry.isin((60, 65, 70, 80))].tolist()
    if bad:
        raise ValueError(f"{name}: expiry_age must be 60, 65, 70 or 80 on a sai point; it "
                         f"is not at point_id {bad}")
    bad = table.index[~nen & ~(ints["expiry_age"] > ints["issue_age"])].tolist()
    if bad:
        raise ValueError(f"{name}: expiry_age must be above issue_age on a sai point; it "
                         f"is not at point_id {bad}")
    bad = table.index[nen & ~(ints["renew_ceiling"] > ints["issue_age"])].tolist()
    if bad:
        raise ValueError(f"{name}: renew_ceiling must be above issue_age on a nen point; "
                         f"it is not at point_id {bad}")
    state = {}
    for column in ("wop_waived_frac_init", "cohort_frac_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
        state[column] = v
    for column, value in (("wop_waived_frac_init", 0), ("cohort_frac_init", 1)):
        bad = table.index[(months <= 0) & (state[column] != value)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {value} on a policy not yet in "
                             f"force, duration_mth 0 or less; it is not at point_id {bad}")
    waiver = pd.to_numeric(table["wop"], errors="coerce") == 1       # noqa: F821
    bad = table.index[~waiver & (state["wop_waived_frac_init"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: wop_waived_frac_init must be 0 unless the waiver module "
                         f"is on; it is not at point_id {bad}")
    term = ints["term_y"].where(nen, ints["expiry_age"] - ints["issue_age"])
    started = (months > 0) & (term > 0)
    held = started & (months % (12 * term.where(term > 0, 1)) != 0)
    premium = pd.to_numeric(table["premium_mth_pp_init"], errors="coerce")  # noqa: F821
    bad = table.index[held & ~((premium > 0) & (premium < float("inf"))
                               & (premium % 1 == 0))].tolist()
    if bad:
        raise ValueError(f"{name}: premium_mth_pp_init must be a whole number of yen, "
                         f"above 0, on a point in force whose term under way began "
                         f"before the valuation month; it is not at point_id {bad}")
    bad = table.index[~held & table["premium_mth_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: premium_mth_pp_init must be blank where no term under "
                         f"way began before the valuation month, whose premium is today's "
                         f"scale; it is not at point_id {bad}")
    return table


def lapse_pool():
    """The 復活 pool of each point in force, from *lapse_pool_sec.csv*, checked.

    Indexed by ``point_id`` and ``lag``, both read by value as ints.  One row per vintage
    of lapses still inside the 復活 window at the valuation instant, for each point in
    force, with the module on or off, as :mod:`~.Term_JP_S` tracks its pool either way:
    ``lag`` ``k`` is the policy month ``k`` months before the valuation date,
    ``lapse_pool_init`` the lives of that month's lapses still in the pool at the start of
    month 0, after the reinstatements of the ``k - 1`` months since, counted as the policies
    are, as ``policy_count`` counts them, and ``lapse_pool_frac_init`` the same lives per
    policy issued, as ``cohort_frac_init`` measures the policies in force.  Neither is a
    ratio to the count in force, so a point that counts no policy in force at the valuation
    instant still carries the lapses it may yet take back.  ``point_id`` is the only key to
    a point, and nothing else in the file names one.  A
    point not yet in force holds no row; a point in force holds one for each of its last
    ``min(reinstate_window_m(), duration_mth)`` months, which ``Projection.proj_len``
    checks, since the window is ``Projection.reinstate_window``.

    The checks run over the whole file at once, by 8 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column or the lines, the header line 1:

    1. the four columns are present;
    2. each of ``point_id`` and ``lag`` is a whole number, below ``2**53`` in size;
    3. each ``point_id`` is a point of :func:`model_point_table`;
    4. no ``point_id`` and ``lag`` appear together twice;
    5. ``lag`` is from 1 to its point's ``duration_mth``: no lapse predates issue, and a
       point not yet in force holds none;
    6. ``lapse_pool_init`` is a number, zero or more: lives counted as the policies are;
    7. ``lapse_pool_frac_init`` is a number from 0 to 1: a month's lapses per policy issued
       are a share of the issued cohort, held to 1 as ``cohort_frac_init`` is;
    8. the two columns count the same lives, over one count issued for each point: on
       every lag of a point ``lapse_pool_init`` is ``N`` times ``lapse_pool_frac_init``,
       ``N`` the point's ``policy_count`` over its ``cohort_frac_init`` where that share is
       above 0, and otherwise the ratio at the lag of its largest lives per policy issued,
       each lag within ``1e-12`` of the larger of the two, many times the rounding a file
       written in full carries.  A point that counts no policy in force still has a count
       issued, which its pool states.
    """
    name = lapse_pool_file                                           # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "lag", "lapse_pool_init", "lapse_pool_frac_init"):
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
    months = pd.to_numeric(model_points["duration_mth"], errors="coerce")  # noqa: F821
    life = months.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[~((keys["lag"] >= 1) & (keys["lag"] <= life))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lag must be from 1 to its point's duration_mth, the "
                         f"months since issue at the valuation date; it is not on line "
                         f"{bad}")
    v = pd.to_numeric(table["lapse_pool_init"], errors="coerce")     # noqa: F821
    bad = (table.index[~((v >= 0) & (v < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_pool_init must be a number, zero or more; it is "
                         f"not on line {bad}")
    issued = pd.to_numeric(table["lapse_pool_frac_init"], errors="coerce")  # noqa: F821
    bad = (table.index[~((issued >= 0) & (issued <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_pool_frac_init must be a number from 0 to 1; it "
                         f"is not on line {bad}")
    count = pd.to_numeric(model_points["policy_count"], errors="coerce")  # noqa: F821
    share = pd.to_numeric(model_points["cohort_frac_init"], errors="coerce")  # noqa: F821
    stated = (count / share).where(share > 0)
    lives = pd.DataFrame({"point": keys["point_id"], "counted": v,   # noqa: F821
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
        raise ValueError(f"{name}: lapse_pool_init must be lapse_pool_frac_init times one "
                         f"count issued for each point, policy_count over cohort_frac_init "
                         f"where that share is above 0, to 1e-12; it is not on line {bad}")
    out = table.assign(point_id=keys["point_id"], lag=keys["lag"], lapse_pool_init=v,
                       lapse_pool_frac_init=issued)
    return out.set_index(["point_id", "lag"]).sort_index()


def lapse_pool_count():
    """The number of lags *lapse_pool_sec.csv* holds for each point: int64 [point].

    Element ``i`` is the count of the table's point at position ``i``, 0 where the file
    holds none, read from :func:`lapse_pool`, which checks the file first.
    ``Projection.proj_len`` asks it, with :func:`lapse_pool_last`, whether a point in force
    holds exactly the lags it reads.  At stage ``E`` it was a Series by ``point_id``; it is
    a vector here, read at the point's position, as every vector is.
    """
    held = lapse_pool().groupby(level="point_id").size()
    held = held.reindex(model_point_table().index, fill_value=0)
    return held.to_numpy(dtype="int64")


def lapse_pool_last():
    """The last lag *lapse_pool_sec.csv* holds for each point: int64 [point].

    Element ``i`` is the last lag of the table's point at position ``i``, 0 where the file
    holds none, read from :func:`lapse_pool`, which checks the file first and refuses a lag
    below 1 or held twice.  So a point whose last lag equals its count holds lags 1 to that
    count, one each, which is what ``Projection.proj_len`` asks.
    """
    lags = lapse_pool().reset_index().groupby("point_id")["lag"].max()
    lags = lags.reindex(model_point_table().index, fill_value=0)
    return lags.to_numpy(dtype="int64")


def lapse_pool_max():
    """The most lags any one point holds in *lapse_pool_sec.csv*, 0 if none: an int.

    Read from :func:`lapse_pool`, which checks the file first: the pool's check, which
    :func:`lapse_pool_init` asks first, and one less than its width, so that a lag is its
    own column.  It counts rows, not lags: a point ``Projection.proj_len`` projects holds
    lags 1 to its count, so its every lag is a column, and a row at a lag past the widest
    count belongs to a point holding a gap, which ``proj_len`` refuses before any of its
    lags is read.  So the width is bounded by the file's length, not by the largest lag a
    row may name.  36 on the shipped pool, ``Projection.reinstate_window_m()``, which
    ``Data`` cannot read.
    """
    held = lapse_pool().groupby(level="point_id").size()
    return int(held.max()) if len(held) else 0


def lapse_pool_init():
    """The 復活 pool at the valuation instant, counted as the policies are, by point and
    lag: float64 [point, lag].

    Row ``i`` is the table's point at position ``i`` and column ``k`` its lag ``k`` of
    *lapse_pool_sec.csv*, the column ``lapse_pool_init``, so that the lag is the index:
    :func:`lapse_pool_max` plus one wide, 37 on the shipped pool.  NaN in column 0, which
    is no lag, and wherever the point holds no row, padding that
    ``Projection.lapse_pool_init`` never reads: it asks ``Projection.proj_len`` first,
    which refuses a point whose lags are not 1 to its count, one each, and then refuses a
    lag below 1 or past the point's last.  A row at a lag past the width belongs to such a
    point and is left out.  The width is the file's, not ``Projection.reinstate_window``,
    which ``Data`` cannot read, so a model run at another window reads a pool written for
    it.  Asks :func:`lapse_pool_max` first, which checks the file.
    """
    n = lapse_pool_max()
    table = model_point_table()
    pool = lapse_pool().reset_index()
    rows = table.index.get_indexer(pool["point_id"])
    lags = pool["lag"].to_numpy(dtype="int64")
    held = lags <= n
    out = np.full((len(table), n + 1), np.nan)                       # noqa: F821
    out[rows[held], lags[held]] = pool["lapse_pool_init"].to_numpy(
        dtype="float64")[held]
    return out


def lapse_pool_frac_init():
    """The 復活 pool at the valuation instant per policy issued, by point and lag: float64
    [point, lag].

    :func:`lapse_pool_init`'s array, of the column ``lapse_pool_frac_init``: the same lives
    as a share of the issued cohort, which ``Projection.cohort_pool_frac`` reads through
    ``Projection.lapse_pool_frac_init``.  The same shape and the same padding, NaN at lag 0
    and where the point holds no row, which no reader reads, the same checks before a read.
    Asks :func:`lapse_pool_max` first, which checks the file.
    """
    n = lapse_pool_max()
    table = model_point_table()
    pool = lapse_pool().reset_index()
    rows = table.index.get_indexer(pool["point_id"])
    lags = pool["lag"].to_numpy(dtype="int64")
    held = lags <= n
    out = np.full((len(table), n + 1), np.nan)                       # noqa: F821
    out[rows[held], lags[held]] = pool["lapse_pool_frac_init"].to_numpy(
        dtype="float64")[held]
    return out


def mort_table():
    """The **table** mortality rates by sex and age, from *mort_table.csv*.

    :mod:`~.Term_JP_S`'s reader, unchanged; :func:`mort_age_first` checks the table.  A
    **[std]** proxy for 生保標準生命表2018（死亡保険用）, with 高度障害 included [REG-R20] and
    the table's own valuation margin, which ``Projection.mort_be_factor`` removes.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def lapse_table():
    """The ordinary lapse rates by policy year, read from *lapse_table.csv*.

    The key column ``policy_year`` is the **contractual, 1-based** label, read at
    ``Projection.policy_year(t)`` on the policy clock; the rate is the **annual** one the
    table is quoted in.  :mod:`~.Term_JP_S`'s reader, unchanged; :func:`lapse_last_year`
    checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="policy_year")     # noqa: F821


def prem_rate_table():
    """The published premium rate cells, read from *prem_rate_table.csv*.

    Indexed by ``(sex, issue_age, term_y)``.  ``rate_per_5m`` is the marginal monthly rate
    per ¥5,000,000 of cover and ``policy_fee_m`` the flat monthly element, both decomposed
    out of published rate cards [S2].  :mod:`~.Term_JP_S`'s reader, unchanged;
    :func:`prem_anchor_table` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / prem_rate_file,                                # noqa: F821
        index_col=["sex", "issue_age", "term_y"])


def prem_anchor_table():
    """The one ``is_anchor`` row per sex of :func:`prem_rate_table`, indexed by sex, the
    table checked first.

    Every cell of the premium scale asks it, through :func:`prem_cell_count` and the
    anchor's vectors, before ``Projection`` reads the table, so a table it cannot read is
    refused before any cell of it is.  The rules, each over the whole table, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``sex`` is M or F, and each ``issue_age`` and ``term_y`` a whole number, read
       by its value, below ``2**53`` in size, which an int64 key cannot hold whole;
    2. no sex, issue age and term appear together twice;
    3. each ``rate_per_5m`` and ``policy_fee_m`` is a number, zero or more, an amount of
       premium;
    4. each ``is_anchor`` is 0 or 1, and each sex has exactly one anchor row, from which
       the **[std]** extension prices the ages no carrier publishes.
    """
    name = prem_rate_file                                            # noqa: F821
    tbl = prem_rate_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    keys = {}
    for column in ("issue_age", "term_y"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~(v % 1 == 0)).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not on "
                             f"line {bad}")
        bad = lines[(~(v.abs() < 2.0 ** 53)).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not "
                             f"on line {bad}")
        keys[column] = v.astype("int64")
    cells = pd.MultiIndex.from_arrays(                               # noqa: F821
        [tbl["sex"], keys["issue_age"], keys["term_y"]])
    faults = []
    for s, x, m in sorted(set(cells[cells.duplicated()])):
        at = ((tbl["sex"] == s) & (keys["issue_age"] == x)
              & (keys["term_y"] == m)).to_numpy()
        faults.append(f"sex {s}, issue_age {x}, term_y {m} is on lines "
                      f"{lines[at].tolist()}")
    if faults:
        raise ValueError(f"{name}: each sex, issue_age and term_y must have one row; "
                         + "; ".join(faults))
    for column in ("rate_per_5m", "policy_fee_m"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, zero or more; it is not "
                             f"on line {bad}")
    anchor = pd.to_numeric(tbl["is_anchor"], errors="coerce")        # noqa: F821
    bad = lines[(~((anchor == 0) | (anchor == 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: is_anchor must be 0 or 1; it is not on line {bad}")
    faults = []
    for s in ("M", "F"):
        at = ((tbl["sex"] == s) & (anchor == 1)).to_numpy()
        if at.sum() != 1:
            faults.append(f"sex {s} has {int(at.sum())}"
                          + (f", on lines {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: each sex must have exactly one is_anchor row; "
                         + "; ".join(faults))
    tbl = tbl.assign(issue_age=keys["issue_age"], term_y=keys["term_y"])
    return tbl[anchor == 1].set_index("sex")


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` asks it, and :func:`mort_age_last`, before it reads the
    table, and :func:`mort_table_array` is sized from the two, so a table it cannot read is
    refused before any value of it is.  The rules, each over the whole table, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53``
       in size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age,
       none below 0: the projection reads a rate at each attained age a policy reaches,
       and the premium extension at each age of a term.  Every fault is named in one
       message: an age below 0 and an age a sex repeats each with its lines, and each span
       of ages a sex lacks, found from the ages it holds, so that a stray age far past the
       others is named at once;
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
    policy year at it, :mod:`~.Term_JP_S`'s ``tbl.index.max()``, and
    :func:`lapse_table_array` is sized from it.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1: each policy year is a whole
    number, read by its value, below ``2**53`` in size; the years run from 1, one row a
    year, without a gap or a repeat, since each policy year from the first is read, every
    fault named in one message, a year below 1 and a repeated one each with its lines, and
    each span the table lacks, found from the years it holds; and each ``lapse_rate`` is a
    number from 0 to 1, a probability: past 1 the monthly rate has no real value, which
    :mod:`~.Term_JP_S` meets as a complex count a month later.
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
    the pool's ``point_id`` names.  A projection that names no point reads no label, and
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


def issue_age():
    """The 契約年齢 of every model point: int64 [point].

    Read as :mod:`~.Term_JP_S` reads it, ``int`` of the number, which truncates a
    fraction; :func:`model_point_table` has refused one that is not a finite number below
    ``2**53`` in size.
    """
    ages = pd.to_numeric(model_point_table()["issue_age"])           # noqa: F821
    return ages.to_numpy(dtype="int64")


def sex_code():
    """The row of the mortality table and of the premium scale each model point's sex
    selects: int64 [point], 0 for M and 1 for F.

    The key :mod:`~.Term_JP_S` reads *mort_table.csv* and *prem_rate_table.csv* by,
    numbered as :func:`mort_table_array` and the premium scale's vectors number the two
    sexes.  :func:`model_point_table` has refused any other sex, so every point has one of
    the two, and each sex is a whole run of the mortality table's ages, which
    :func:`mort_age_first` checks, and has one anchor, which :func:`prem_anchor_table`
    checks.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def is_nen():
    """1 where a model point's ``term_type`` is ``nen``, the renewable 年満了 shape, else 0:
    int64 [point].

    :mod:`~.Term_JP_S`'s comparison, ``term_type() == "nen"``, made element by element,
    exactly; :func:`model_point_table` has refused a shape other than ``nen`` and ``sai``.
    """
    shapes = model_point_table()["term_type"].tolist()
    out = np.zeros(len(shapes), dtype="int64")                       # noqa: F821
    for i in range(len(shapes)):
        out[i] = 1 if shapes[i] == "nen" else 0
    return out


def is_current_term():
    """1 where a model point's ``contract_boundary`` is ``current_term``, else 0: int64
    [point].

    :mod:`~.Term_JP_S`'s comparison, made element by element, exactly;
    :func:`model_point_table` has refused a boundary other than ``ceiling`` and
    ``current_term``.
    """
    bounds = model_point_table()["contract_boundary"].tolist()
    out = np.zeros(len(bounds), dtype="int64")                       # noqa: F821
    for i in range(len(bounds)):
        out[i] = 1 if bounds[i] == "current_term" else 0
    return out


def policy_term():
    """The 保険期間 in years of every model point: int64 [point].

    ``int`` of ``term_y`` on a 年満了 point, and ``int`` of ``expiry_age`` less ``int`` of
    ``issue_age`` on a 歳満了 one, as :mod:`~.Term_JP_S` reads each, a fraction truncated;
    :func:`model_point_table` has refused a column a shape reads that is not a finite
    number below ``2**53`` in size, and leaves the other as it is, a text or a blank, which
    no element here reads.  ``Projection.proj_len`` refuses a 年満了 term other than the
    contract's.
    """
    table = model_point_table()
    shapes = table["term_type"].tolist()
    terms = pd.to_numeric(table["term_y"], errors="coerce").tolist()  # noqa: F821
    expiry = pd.to_numeric(table["expiry_age"], errors="coerce").tolist()  # noqa: F821
    ages = pd.to_numeric(table["issue_age"]).tolist()                # noqa: F821
    out = np.zeros(len(shapes), dtype="int64")                       # noqa: F821
    for i in range(len(shapes)):
        if shapes[i] == "nen":
            out[i] = int(terms[i])
        else:
            out[i] = int(expiry[i]) - int(ages[i])
    return out


def renew_ceiling():
    """The attained age each model point's renewals stop at: int64 [point].

    Read as :mod:`~.Term_JP_S` reads it, ``int`` of the number; :func:`model_point_table`
    has refused one that is not a finite number below ``2**53`` in size.
    """
    ceilings = pd.to_numeric(model_point_table()["renew_ceiling"])   # noqa: F821
    return ceilings.to_numpy(dtype="int64")


def sum_assured():
    """The 保険金額 of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["sum_assured"]).to_numpy(  # noqa: F821
        dtype="float64")


def prem_mode_months():
    """Months between premium payments, decoded from ``premium_mode``: int64 [point].

    ``monthly`` 1, ``semiannual`` 6 and ``annual`` 12, as :mod:`~.Term_JP_S`'s
    ``prem_mode_months`` reads the text; :func:`model_point_table` has refused any other
    mode, naming the point.
    """
    modes = model_point_table()["premium_mode"].tolist()
    out = np.zeros(len(modes), dtype="int64")                        # noqa: F821
    for i in range(len(modes)):
        out[i] = {"monthly": 1, "semiannual": 6, "annual": 12}[modes[i]]
    return out


def living_needs():
    """Whether each model point has the リビング・ニーズ特約 module on: int64 [point], 1 or
    0.

    The number :func:`model_point_table` has held to 0 or 1, as an int: ``bool`` of it is
    :mod:`~.Term_JP_S`'s reading of the column.
    """
    flags = pd.to_numeric(model_point_table()["living_needs"])       # noqa: F821
    return flags.to_numpy(dtype="int64")


def wop():
    """Whether each model point has the 保険料の払込の免除 module on: int64 [point], 1 or
    0, read as :func:`living_needs` is."""
    flags = pd.to_numeric(model_point_table()["wop"])                # noqa: F821
    return flags.to_numpy(dtype="int64")


def reinstatement():
    """Whether each model point has the 復活 module on: int64 [point], 1 or 0, read as
    :func:`living_needs` is."""
    flags = pd.to_numeric(model_point_table()["reinstatement"])      # noqa: F821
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
    so a duration written as ``130.0`` is the int 130.
    """
    months = pd.to_numeric(model_point_table()["duration_mth"])      # noqa: F821
    return months.to_numpy(dtype="int64")


def premium_mth_pp_init():
    """The premium of the 保険期間 under way at the valuation date, in whole yen: float64
    [point], 0.0 where the column is blank.

    History, present exactly where the term under way began before the valuation month,
    which :func:`model_point_table` holds; :func:`has_premium_mth_pp_init` is the flag
    beside it, which ``Projection.premium_held`` asks first, so that no NaN reaches a
    formula and the 0.0 of a blank is never read.
    """
    premium = pd.to_numeric(model_point_table()["premium_mth_pp_init"])  # noqa: F821
    return premium.fillna(0.0).to_numpy(dtype="float64")


def has_premium_mth_pp_init():
    """1 where a model point carries the premium of the term under way, 0 where the column
    is blank: int64 [point].

    The flag of :func:`premium_mth_pp_init`, which :func:`model_point_table` holds present
    exactly on a point in force whose term under way began before the valuation month.
    """
    given = model_point_table()["premium_mth_pp_init"].notna()
    return given.to_numpy(dtype="int64")


def wop_waived_frac_init():
    """The share of the policies in force whose premium is waived at the valuation date:
    float64 [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["wop_waived_frac_init"]).to_numpy(dtype="float64")


def cohort_frac_init():
    """The share of the issued cohort in force at the valuation date: float64 [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["cohort_frac_init"]).to_numpy(dtype="float64")


def mort_table_array():
    """The table mortality rates by sex and attained age, from *mort_table.csv*: float64
    [sex, age].

    Row ``s`` is a sex, M 0 and F 1, as :func:`sex_code` numbers each point's, and column
    ``a - first`` the attained age ``a``, ``first`` being :func:`mort_age_first`, 20 as
    shipped: the table's ages alone, from the first to :func:`mort_age_last`, 61 wide as
    shipped.  ``basiclife.BasicTerm_SC``'s ``mort_table_array`` pads its table from age 0,
    so that the index is the age; padded so, a table moved whole to far ages, which every
    frame refuses by name, would be as wide as its last age when this cell is asked alone,
    16 TiB at ``2**40`` (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
    ``Projection.mort_rate_at_age`` and ``Projection.mort_table_mean_anchor`` read it at
    the age less the first, each refusing an age outside the table before it reads, naming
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


def lapse_table_array():
    """The annual lapse rate by policy year, from *lapse_table.csv*: float64 [policy
    year].

    Element ``y`` is the rate of policy year ``y``, from 1 to :func:`lapse_last_year`,
    which checks the table first: the years run from 1 without a gap.  Element 0, no
    policy year, holds NaN, which no formula reads: ``Projection.lapse_rate`` reads a policy
    year of cover, 1 or more, at most the last, which it reads every later year at, as
    :mod:`~.Term_JP_S` does.
    """
    last = lapse_last_year()
    tbl = lapse_table().reset_index()
    years = pd.to_numeric(tbl["policy_year"]).to_numpy(dtype="int64")  # noqa: F821
    rates = pd.to_numeric(tbl["lapse_rate"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full(last + 1, np.nan)                                  # noqa: F821
    out[years] = rates
    return out


def prem_cell_count():
    """The number of published premium cells, the rows of *prem_rate_table.csv*: an int.

    The premium scale's check: it asks :func:`prem_anchor_table` first, which checks the
    table, so that ``Projection.prem_rate_m_k``, which loops over the cells from it,
    refuses a table it cannot read before it reads a cell.  The cells are held row by row,
    each key and rate a vector of this length: the published keys are few and far apart,
    a sex, an issue age and a term, so an array indexed by the three would be sized by the
    largest key a row names, which no rule bounds.
    """
    prem_anchor_table()
    return int(len(prem_rate_table()))


def prem_cell_sex():
    """The sex of each published premium cell, numbered as :func:`sex_code` numbers a
    point's, 0 for M and 1 for F: int64 [cell]."""
    prem_anchor_table()
    sexes = prem_rate_table().reset_index()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def prem_cell_issue_age():
    """The issue age of each published premium cell, read by its value: int64 [cell].

    :func:`prem_anchor_table` has checked that each is a whole number below ``2**53`` in
    size, so an age written ``30.0`` is 30, as :mod:`~.Term_JP_S`'s lookup matches it.
    """
    prem_anchor_table()
    ages = pd.to_numeric(prem_rate_table().reset_index()["issue_age"])  # noqa: F821
    return ages.to_numpy(dtype="int64")


def prem_cell_term_y():
    """The term in years of each published premium cell, read by its value: int64 [cell],
    checked as :func:`prem_cell_issue_age` is."""
    prem_anchor_table()
    terms = pd.to_numeric(prem_rate_table().reset_index()["term_y"])  # noqa: F821
    return terms.to_numpy(dtype="int64")


def prem_cell_rate():
    """The marginal monthly rate per ¥5,000,000 of each published premium cell: float64
    [cell]."""
    prem_anchor_table()
    rates = pd.to_numeric(prem_rate_table().reset_index()["rate_per_5m"])  # noqa: F821
    return rates.to_numpy(dtype="float64")


def prem_anchor_rate():
    """The anchor cell's ``rate_per_5m``, by sex, M 0 and F 1: float64 [sex]."""
    anchor = prem_anchor_table()
    return pd.to_numeric(anchor.loc[["M", "F"], "rate_per_5m"]).to_numpy(  # noqa: F821
        dtype="float64")


def prem_anchor_issue_age():
    """The anchor cell's issue age, by sex, M 0 and F 1: int64 [sex]."""
    anchor = prem_anchor_table()
    return pd.to_numeric(anchor.loc[["M", "F"], "issue_age"]).to_numpy(  # noqa: F821
        dtype="int64")


def prem_anchor_term_y():
    """The anchor cell's term in years, by sex, M 0 and F 1: int64 [sex]."""
    anchor = prem_anchor_table()
    return pd.to_numeric(anchor.loc[["M", "F"], "term_y"]).to_numpy(  # noqa: F821
        dtype="int64")


def prem_anchor_fee():
    """The anchor cell's ``policy_fee_m``, the flat monthly element, by sex, M 0 and F 1:
    float64 [sex]."""
    anchor = prem_anchor_table()
    return pd.to_numeric(anchor.loc[["M", "F"], "policy_fee_m"]).to_numpy(  # noqa: F821
        dtype="float64")


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

lapse_pool_file = "lapse_pool_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

prem_rate_file = "prem_rate_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
