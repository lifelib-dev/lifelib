# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-contract projection.

The four input CSVs are read here, **once per model**, and referenced from
:mod:`~.Immediate_KR_SEC.Projection` as ``data``. :mod:`~.Immediate_KR_SEC.Projection` is
parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized Space
reads each file once no matter how many contracts are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/immediate_annuity/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Immediate_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Three of the tables are Immediate_KR_S's.** The mortality table, the charge table and the
crediting table are the files :mod:`~.Immediate_KR_S` reads, read here in place by
:mod:`~.Immediate_KR_S`'s own readers: one copy of each table serves both models, so an
edit to one reaches both. The model point table, ``model_point_table_sec.csv``, is this
model's own; it sits beside :mod:`~.Immediate_KR_S`'s ``model_point_table.csv``, which this
model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

=========================  ==============================  ============================
Reference                  Cells                           File
=========================  ==============================  ============================
model_point_file           model_point_table()             model_point_table_sec.csv
mort_table_file            mort_lines(), mort_table()      mort_table.csv
charge_table_file          charge_table()                  charge_table.csv
crediting_table_file       crediting_table()               crediting_table.csv
=========================  ==============================  ============================

**The model point table is checked as it is read.** Six of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and the
opening state of a contract in payment, ``lives_if_init``, ``surr_if_init``,
``av_pp_init`` and ``annuity_pp_init``. :func:`model_point_table` refuses a table that
lacks one, repeats a ``point_id``, holds a count, a duration or a state no contract can
have, or a contract to be bought more than ``future_horizon_mth`` months after the
valuation date, 120 as shipped: future new business is written over a stated horizon, so
that no frame runs longer than the frame from inception plus that horizon. Set to 0, the
Reference refuses future new business altogether. It refuses, too, what
:mod:`~.Immediate_KR_S` projects without a word or meets only when a projection reaches it:
a code that names no payout shape, sex or retention basis; an age or a term that is not a
whole number below ``2**53`` in size, which :mod:`~.Immediate_KR_S` truncates with ``int``;
a single premium that is not a number above 0; a term the contract's menu does not write; a
surrender rate that is not a probability, or one on the life shape, which
:mod:`~.Immediate_KR_S` never reads; a contract in payment that owes nothing after the
valuation date; and an opening state that is not one :mod:`~.Immediate_KR_S` reaches. The
checks run in turn, and the first that fails raises, naming the missing column or every
point that fails it. Whether a point is still inside its frame at the valuation date, and
whether the contract issues its age and its premium, are rules of the product, which
``Projection.proj_len`` checks against its own References.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``60.0`` is age 60, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, that name a
code no model point holds, or that leave a gap the projection would read, naming the keys.
A value that is blank, text, infinite or outside its range is refused, naming the file, the
column and its lines, whether or not a point reads it. The check of each table is in the
cell a projection asks before it reads the table: :func:`mort_age_first`, beside
:func:`mort_age_last`, for the mortality table; :func:`charge_rates` for the charge table;
and :func:`crediting_rates` for the crediting table. A read beyond the mortality table's
ages, a crediting basis the table lacks and a policy year past a basis's last band are
refused by the ``Projection`` cell that reads them, naming the point, where
:mod:`~.Immediate_KR_S`'s lookups raised ``KeyError`` or named no point.

**The vectors.** The readers return what the files hold, and no
:mod:`~.Immediate_KR_SEC.Projection` cell but ``model_point``, a reporting cell, reads them.
The others read the arrays below instead, one element at a time, a model point's
attribute being the element at its position, ``data.age_at_entry()[idx]``. That is what
lets the model compile to C, as ``basiclife.BasicTerm_SC`` does: each array is a numpy
vector or table of int64 or float64, which compiles to a typed memoryview, never one of
bools, objects or text, and each count or extent is an int.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.Immediate_KR_S` reads each value: the payout shape into the row of the
charge table it selects, life 0, inheritance 1 and certain 2, from which the projection's
flags of each shape are read; the sex into the row of the mortality table, M 0 and F 1;
the retention basis into a flag; and the crediting basis into its number in the crediting
table, the bases numbered in the sorted order of their ``basis_id``, -1 where the table
has none, which the projection refuses where it reads the basis, naming the point. The fund
carried and the 연금월액 struck at commencement, blank on a point not yet in payment,
become values, 0.0 where blank, and the strike a 0/1 flag beside it, so no NaN reaches a
formula. And each table keyed by more than a number becomes an integer-indexed array or
vector: the mortality table, keyed by sex and age, is tabled by sex and held from its first
age, so that the index is the attained age less the first; the charge table, keyed by
shape, is a vector of each rate by the shape's row; the crediting table's declared rate is
a vector by basis; and its 최저보증이율 bands are held line by line, each band's basis, ends
and floor a vector, which ``Projection.min_guar_rate_py`` scans as
:mod:`~.Immediate_KR_S`'s ``iterrows`` does:

=========================  =======  ===============  =====================================
Cells                      dtype    Shape            From
=========================  =======  ===============  =====================================
point_id()                 int64    [point]          the table's index
shape_code()               int64    [point]          ``shape``: 0 for life, 1 for
                                                     inheritance, 2 for certain
sex_code()                 int64    [point]          ``sex``: 0 for M, 1 for F
is_as_ordered()            int64    [point]          ``retention_basis``, 1 where
                                                     ``as_ordered``
basis_code()               int64    [point]          ``crediting_basis``: its number among
                                                     *crediting_table.csv*'s bases, -1
                                                     where it has none
age_at_entry()             int64    [point]          ``age_at_entry``
prem_pp()                  float64  [point]          ``prem_pp``
annuity_term()             int64    [point]          ``annuity_term``
lapse_rate()               float64  [point]          ``lapse_rate``
policy_count()             float64  [point]          ``policy_count``
duration_mth()             int64    [point]          ``duration_mth``
lives_if_init()            float64  [point]          ``lives_if_init``
surr_if_init()             float64  [point]          ``surr_if_init``
av_pp_init()               float64  [point]          ``av_pp_init``, 0.0 where blank
annuity_pp_init()          float64  [point]          ``annuity_pp_init``, 0.0 where blank
has_annuity_pp_init()      int64    [point]          1 where ``annuity_pp_init`` is given,
                                                     0 where blank
mort_age_first()           int      scalar           *mort_table.csv*, checked
mort_age_last()            int      scalar           *mort_table.csv*
mort_table_array()         float64  [sex, age]       *mort_table.csv*'s ``mort_rate``
acq_charge_rate()          float64  [shape]          *charge_table.csv*'s
                                                     ``acq_charge_rate``
admin_charge_rate()        float64  [shape]          *charge_table.csv*'s
                                                     ``admin_charge_rate``
risk_prem_rate()           float64  [shape]          *charge_table.csv*'s
                                                     ``risk_prem_rate``
comm_rate()                float64  [shape]          *charge_table.csv*'s ``comm_rate``
acq_expense_rate()         float64  [shape]          *charge_table.csv*'s
                                                     ``acq_expense_rate``
annuity_charge_rate()      float64  [shape]          *charge_table.csv*'s
                                                     ``annuity_charge_rate``
db_rate()                  float64  [shape]          *charge_table.csv*'s ``db_rate``
decl_rate()                float64  [basis]          *crediting_table.csv*'s ``decl_rate``,
                                                     a basis's first line's
band_count()               int      scalar           *crediting_table.csv*, checked
band_basis()               int64    [band]           ``basis_id``: the basis's number,
                                                     as a point's is numbered
band_from()                int64    [band]           ``dur_from``
band_to()                  int64    [band]           ``dur_to``
band_floor()               float64  [band]           ``min_guar_rate``
=========================  =======  ===============  =====================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Immediate_KR_SEC.Projection`. The compiler types an array cell as a memoryview
only once it has seen that every use of it, in either Space, is an element read: one
``len()``, slice, loop over it or numpy call on it anywhere, and the cell compiles as a
Python object. So an array derived here reads the table's column, never another cell's
array, and a width comes from a table or a count cell.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53``
in size, when :func:`point_id` is first read, as a refusal reads it; and an age, a term or
a duration that is not a whole number below ``2**53`` in size, by
:func:`model_point_table` itself, which numpy would otherwise cast to the least int64
without a word, and whose fraction :mod:`~.Immediate_KR_S`'s ``int`` cuts off.

.. rubric:: The mortality table is a construction, and there was no alternative

``mort_table.csv`` is :mod:`~.Immediate_KR_S`'s **[std]** construction of the
개인연금사망률: a Makeham law fitted exactly to the two published 개인연금사망률 anchors at
보험나이 60 and 70 and to the published 65세 기대여명, with ``qx = 1`` at the limiting age,
110. The 제10회 경험생명표 is produced by 보험개발원 and is **not published**, so it must
never be presented as it; :mod:`~.Immediate_KR_S`'s ``Data`` docstring gives the
construction.

.. rubric:: The charge and crediting tables

``charge_table.csv`` holds the one-off load, the 위험보험료, the commission and the
annuity-period charge by payout shape, one row each, and ``crediting_table.csv`` the
공시이율 and the duration-stepped 최저보증이율 by crediting basis, in half-open bands of
completed policy years, the declared rate uniform within a basis. Both are
:mod:`~.Immediate_KR_S`'s, sourced as its ``Data`` docstring says.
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

    Indexed by ``point_id``.  Six columns are the in-force interface: ``policy_count``,
    the contracts the point stands for, and ``duration_mth``, the completed policy months
    at the valuation date, as in ``basiclife.BasicTerm_SE``, and the four of a point's
    opening state.  The rest are :mod:`~.Immediate_KR_S`'s, but ``pols_if_init``, which
    ``policy_count`` replaces, and ``row_kind``, ``source_policy_id`` and ``source_mth``,
    which record where the generator took each shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` among them;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a contract in payment, 0 for one bought at the valuation date, negative for one
       bought later;
    5. no contract is bought more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a negative horizon is itself
       refused, and so is one that is not a finite number, at which no comparison would
       hold, or the message's ``int()`` raise, and one that is not a whole number of
       months (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the review of
       M12*);
    6. ``shape`` is life, inheritance or certain, ``sex`` M or F, and ``retention_basis``
       as_designed or as_ordered, on every point: :mod:`~.Immediate_KR_S` validates the
       retention basis only where it reads it, so text on a life point projected;
    7. ``age_at_entry`` and ``annuity_term`` are whole numbers, below ``2**53`` in size:
       :mod:`~.Immediate_KR_S` reads each with ``int``, which truncates 60.7 to 60;
    8. ``prem_pp`` is a number above 0, the premium every contract was bought with;
    9. ``annuity_term`` is one the contract writes (``product-spec.md``): a 연금지급기간 of
       5, 10, 15, 20 or 30 years on the certain shape, a 보험기간 of 10, 15, 20 or 30
       years on the inheritance shape, and a 보증지급기간 of 5 years or more on the life
       shape, a pure life annuity with no guarantee not being written;
    10. ``lapse_rate``, an annual surrender rate, is a number from 0 to 1: past 1 the
        monthly rate has no real value, which :mod:`~.Immediate_KR_S` projects as a
        complex number, and below 0 :mod:`~.Immediate_KR_S` reads it as 0;
    11. ``lapse_rate`` is 0 on the life shape, which cannot be surrendered and whose rate
        :mod:`~.Immediate_KR_S` never reads, so that a rate there projected unchanged
        (KRLIB-SEC-PLAN.md §6.10, *Decided* 8);
    12. ``lives_if_init`` and ``surr_if_init``, probabilities per contract, are numbers
        from 0 to 1;
    13. ``surr_if_init`` is 1 on the life shape, which :mod:`~.Immediate_KR_S` never
        decrements;
    14. a contract not yet in payment, ``duration_mth`` 0 or less, holds the state at
        inception: ``lives_if_init`` and ``surr_if_init`` 1;
    15. a contract in payment owes a payment after the valuation date: on the life shape
        its annuitant alive or its 보증지급기간 still running, ``duration_mth`` below
        ``12 annuity_term``; on the inheritance shape its annuitant alive and the contract
        not surrendered; on the certain shape the contract not surrendered.  Such a
        contract's last payment, or its death benefit, was paid before the valuation date;
    16. ``av_pp_init``, the fund at the valuation instant, is a finite number on a contract
        in payment;
    17. on the inheritance and certain shapes it is 0 or more, within a cent, a rounding
        below 0 at the end of the certain shape's term among the states
        :mod:`~.Immediate_KR_S` reaches; on the life shape the fund has no contractual
        role and runs negative by design, so any finite number is read;
    18. ``av_pp_init`` is blank on a contract not yet in payment, whose fund opens at the
        issue value, ``Projection.av_pp_issue``;
    19. ``annuity_pp_init``, the 연금월액 the 종신연금형 struck at commencement, is a
        number above 0 on a life contract in payment, and blank on every other point,
        whose strike, if any, is its inception's event at the valuation date's tables.
        It is read exactly where it is present (``Projection.annuity_pp``).
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    read = ("point_id", "policy_count", "duration_mth", "lives_if_init", "surr_if_init",
            "av_pp_init", "annuity_pp_init", "shape", "sex", "age_at_entry", "prem_pp",
            "annuity_term", "retention_basis", "crediting_basis", "lapse_rate")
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
                         f"contract bought at most {int(horizon)} months after the "
                         f"valuation date; it is not at point_id {bad}")
    for column, codes in (("shape", ("life", "inheritance", "certain")),
                          ("sex", ("M", "F")),
                          ("retention_basis", ("as_designed", "as_ordered"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    ints = {}
    for column in ("age_at_entry", "annuity_term"):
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
    premium = pd.to_numeric(table["prem_pp"], errors="coerce")       # noqa: F821
    bad = table.index[~((premium > 0) & (premium < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_pp must be a number above 0; it is not at "
                         f"point_id {bad}")
    term, shape = ints["annuity_term"], table["shape"]
    bad = table.index[(shape == "certain") & ~term.isin((5, 10, 15, 20, 30))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_term must be 5, 10, 15, 20 or 30 years on the "
                         f"certain shape; it is not at point_id {bad}")
    bad = table.index[(shape == "inheritance") & ~term.isin((10, 15, 20, 30))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_term must be 10, 15, 20 or 30 years on the "
                         f"inheritance shape; it is not at point_id {bad}")
    bad = table.index[(shape == "life") & ~(term >= 5)].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_term must be 5 years or more on the life "
                         f"shape; it is not at point_id {bad}")
    lapse = pd.to_numeric(table["lapse_rate"], errors="coerce")      # noqa: F821
    bad = table.index[~((lapse >= 0) & (lapse <= 1))].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not at "
                         f"point_id {bad}")
    bad = table.index[(shape == "life") & (lapse != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be 0 on the life shape, which cannot be "
                         f"surrendered; it is not at point_id {bad}")
    lives = pd.to_numeric(table["lives_if_init"], errors="coerce")   # noqa: F821
    kept = pd.to_numeric(table["surr_if_init"], errors="coerce")     # noqa: F821
    for column, v in (("lives_if_init", lives), ("surr_if_init", kept)):
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
    bad = table.index[(shape == "life") & (kept != 1)].tolist()
    if bad:
        raise ValueError(f"{name}: surr_if_init must be 1 on the life shape, which cannot "
                         f"be surrendered; it is not at point_id {bad}")
    bad = table.index[(months <= 0) & ((lives != 1) | (kept != 1))].tolist()
    if bad:
        raise ValueError(f"{name}: lives_if_init and surr_if_init must be 1 on a contract "
                         f"not yet in payment, duration_mth 0 or less, the state at "
                         f"inception; it is not at point_id {bad}")
    paying = months > 0
    owing = ((shape == "life") & ((lives > 0) | (months < 12 * term))
             | (shape == "inheritance") & (lives > 0) & (kept > 0)
             | (shape == "certain") & (kept > 0))
    bad = table.index[paying & ~owing].tolist()
    if bad:
        raise ValueError(f"{name}: a contract in payment must owe a payment after the "
                         f"valuation date: its annuitant alive, or on the life shape its "
                         f"guarantee running, and not surrendered; it is not at point_id "
                         f"{bad}")
    fund = pd.to_numeric(table["av_pp_init"], errors="coerce")       # noqa: F821
    bad = table.index[paying & ~((fund > -float("inf")) & (fund < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: av_pp_init must be a finite number on a contract in "
                         f"payment; it is not at point_id {bad}")
    bad = table.index[paying & (shape != "life") & ~(fund >= -0.01)].tolist()
    if bad:
        raise ValueError(f"{name}: av_pp_init must be 0 or more, within a cent, on the "
                         f"inheritance and certain shapes; it is not at point_id {bad}")
    bad = table.index[~paying & table["av_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: av_pp_init must be blank on a contract not yet in "
                         f"payment, whose fund opens at the issue value; it is not at "
                         f"point_id {bad}")
    struck = paying & (shape == "life")
    annuity = pd.to_numeric(table["annuity_pp_init"], errors="coerce")  # noqa: F821
    bad = table.index[struck & ~((annuity > 0) & (annuity < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_pp_init must be a number above 0 on a life "
                         f"contract in payment, the annuity struck at commencement; it is "
                         f"not at point_id {bad}")
    bad = table.index[~struck & table["annuity_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_pp_init must be blank but on a life contract "
                         f"in payment; it is not at point_id {bad}")
    return table


def mort_lines():
    """*mort_table.csv* as the file holds it, unsorted, on a default index.

    Row ``n`` is the file's line ``n + 2``, the header line 1, so that
    :func:`mort_age_first` names a fault by the file's own lines, which the sorted
    :func:`mort_table` no longer knows.  The file is read here, once.
    """
    return pd.read_csv(input_dir() / mort_table_file)                # noqa: F821


def mort_table():
    """The annuitant mortality rates by sex and 보험나이, from *mort_table.csv*.

    :mod:`~.Immediate_KR_S`'s table, indexed by ``sex`` and ``age`` and sorted as
    :mod:`~.Immediate_KR_S` sorts it, built from :func:`mort_lines`, which reads the file;
    :func:`mort_age_first` checks it.  The 개인연금사망률 proxy, a **[std]** construction
    and **not** the 경험생명표.
    """
    return mort_lines().set_index(["sex", "age"]).sort_index()


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` asks it, and :func:`mort_age_last`, before it reads
    the table, so a table it cannot read is refused before any value of it is.  The rules,
    each over the whole table as the file holds it, unsorted, the first that fails raising
    ``ValueError`` and naming the file's lines, the header line 1:

    1. each age is a whole number, read by its value, so ``60.0`` is 60, below ``2**53``
       in size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age, none
       below 0: the projection reads a rate at each attained age a contract reaches, and
       the pricing at each age of its frame from inception.  Every fault is named in one
       message: an age below 0 and an age a sex repeats each with its lines, and each span
       of ages a sex lacks, found from the ages it holds, so that a stray age far past the
       others is named at once;
    4. each ``mort_rate`` is a number from 0 to 1, a probability: past 1
       :mod:`~.Immediate_KR_S` reads it as certain death and below 0 it grows survival
       (KRLIB-SEC-PLAN.md §6.10, *S's own defects met*).
    """
    name = mort_table_file                                           # noqa: F821
    tbl = mort_lines()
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
    ages = pd.to_numeric(mort_lines()["age"], errors="coerce")       # noqa: F821
    return int(ages.max())


def charge_table():
    """The expense load, risk premium and commission by payout shape, from
    *charge_table.csv*.

    Indexed by ``shape``.  :mod:`~.Immediate_KR_S`'s reader, unchanged;
    :func:`charge_rates` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / charge_table_file, index_col="shape")          # noqa: F821


def charge_rates():
    """The charge table, indexed by ``shape``, the table checked first.

    Each charge vector, :func:`acq_charge_rate` and the rest, reads it by the shape's row,
    so a table it cannot read is refused before any value of it is.  The rules, each over
    the whole table, the first that fails raising ``ValueError`` and naming the lines, the
    header line 1:

    1. each ``shape`` is life, inheritance or certain, and each of the three is on exactly
       one line, every fault named in one message: a point may hold any shape, and reads
       its own row;
    2. each of ``acq_charge_rate``, ``admin_charge_rate``, ``risk_prem_rate``,
       ``comm_rate``, ``acq_expense_rate`` and ``annuity_charge_rate`` is a number from 0
       to 1, a share of an amount;
    3. each ``db_rate``, the 사망보험금 as a share of the single premium, is a number, zero
       or more;
    4. on each line the load and the 위험보험료 leave a fund at inception above 0, ``1 -
       (acq_charge_rate + admin_charge_rate) - risk_prem_rate > 0``, in
       ``Projection.av_pp_issue``'s own order.
    """
    name = charge_table_file                                         # noqa: F821
    tbl = charge_table().reset_index()
    lines = tbl.index + 2
    shapes = ("life", "inheritance", "certain")
    faults = []
    bad = lines[(~tbl["shape"].isin(shapes)).to_numpy()].tolist()
    if bad:
        faults.append(f"lines {bad} name no shape")
    for s in shapes:
        at = (tbl["shape"] == s).to_numpy()
        if at.sum() != 1:
            faults.append(f"shape {s} is on {int(at.sum())} lines"
                          + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: the shapes must be life, inheritance and certain, one "
                         f"line each; " + "; ".join(faults))
    shares = {}
    for column in ("acq_charge_rate", "admin_charge_rate", "risk_prem_rate", "comm_rate",
                   "acq_expense_rate", "annuity_charge_rate"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v <= 1))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not on "
                             f"line {bad}")
        shares[column] = v
    v = pd.to_numeric(tbl["db_rate"], errors="coerce")               # noqa: F821
    bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: db_rate must be a number, zero or more; it is not on "
                         f"line {bad}")
    left = (1.0 - (shares["acq_charge_rate"] + shares["admin_charge_rate"])
            - shares["risk_prem_rate"])
    bad = lines[(~(left > 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: acq_charge_rate, admin_charge_rate and risk_prem_rate "
                         f"must leave a fund at inception above 0, their sum below 1; "
                         f"they do not on line {bad}")
    return charge_table()


def crediting_table():
    """The 공시이율 and the duration-stepped 최저보증이율, from *crediting_table.csv*.

    Read **without** an index, as :mod:`~.Immediate_KR_S` reads it: each row gives a
    half-open band ``[dur_from, dur_to)`` in completed policy years and the 최저보증이율
    that applies in it, beside the declared rate, uniform across the bands of a basis.
    :mod:`~.Immediate_KR_S`'s reader, unchanged; :func:`crediting_rates` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / crediting_table_file)                          # noqa: F821


def crediting_rates():
    """The crediting table, on a default index, the table checked first.

    ``Projection.decl_rate`` and ``Projection.min_guar_rate_py`` read it, so a table they
    cannot read is refused before any rate of it is, where :mod:`~.Immediate_KR_S` checked
    only the declared rate's uniformity, on every read, and met a gap in a basis's bands
    only in the month a projection reached it.  The rules, each over the whole table, the
    first that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``basis_id`` is text, a key a model point names;
    2. each of ``dur_from`` and ``dur_to`` is a whole number, read by its value, below
       ``2**53`` in size;
    3. each band is ``dur_from`` 0 or more and ``dur_to`` above it;
    4. each basis's bands, in ``dur_from``'s order, run from 0 without a gap or an
       overlap, each from the one before's ``dur_to``, every fault named in one message,
       so that a policy year falls in one band or none, whatever the lines' order;
    5. each ``decl_rate`` and ``min_guar_rate`` is a number above -1, a domain chosen:
       at -1 or below the monthly rate ``(1 + i)^(1/12) - 1`` has no real value, or the
       discount divides by zero;
    6. each basis's ``decl_rate`` is the same on every band, to 12 decimal places,
       :mod:`~.Immediate_KR_S`'s own test of it.
    """
    name = crediting_table_file                                      # noqa: F821
    tbl = crediting_table()
    lines = tbl.index + 2
    bad = lines[(~tbl["basis_id"].map(lambda v: isinstance(v, str))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: basis_id must be text; it is not on line {bad}")
    keys = {}
    for column in ("dur_from", "dur_to"):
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
    low, high = keys["dur_from"], keys["dur_to"]
    bad = lines[(~((low >= 0) & (high > low))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: each band must run from a dur_from of 0 or more to a "
                         f"dur_to above it; it does not on line {bad}")
    faults = []
    for basis in sorted(set(tbl["basis_id"])):
        at = (tbl["basis_id"] == basis).to_numpy()
        expected = 0
        for i in sorted(range(len(tbl)), key=lambda i: (int(low.iloc[i]), i)):
            if not at[i]:
                continue
            start, end = int(low.iloc[i]), int(high.iloc[i])
            if start > expected:
                faults.append(f"basis {basis} has no band from {expected} to {start}")
            elif start < expected:
                faults.append(f"basis {basis}'s band on line {int(lines[i])} overlaps the "
                              f"band before it, to {expected}")
            expected = max(expected, end)
    if faults:
        raise ValueError(f"{name}: each basis's bands must run from 0 without a gap or an "
                         f"overlap; " + "; ".join(faults))
    for column in ("decl_rate", "min_guar_rate"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v > -1) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number above -1; it is not on "
                             f"line {bad}")
    for basis in sorted(set(tbl["basis_id"])):
        rows = tbl[tbl["basis_id"] == basis]
        values = set(round(float(v), 12) for v in rows["decl_rate"])
        if len(values) != 1:
            raise ValueError(f"{name}: decl_rate must be the same on every band of a "
                             f"basis; it is not on basis {basis}, lines "
                             f"{(rows.index + 2).tolist()}")
    return tbl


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
    """The payout shape each model point's ``shape`` names: int64 [point], 0 for life, 1
    for inheritance and 2 for certain.

    :mod:`~.Immediate_KR_S`'s comparisons of ``shape()`` with each of the three, made
    element by element, exactly, and the row of each charge vector, :func:`acq_charge_rate`
    and the rest, which number the shapes alike; :func:`model_point_table` has refused any
    other shape.
    """
    shapes = model_point_table()["shape"].tolist()
    out = np.zeros(len(shapes), dtype="int64")                       # noqa: F821
    for i in range(len(shapes)):
        out[i] = ("life", "inheritance", "certain").index(shapes[i])
    return out


def sex_code():
    """The row of the mortality table each model point's sex selects: int64 [point], 0 for
    M and 1 for F.

    The key :mod:`~.Immediate_KR_S` reads *mort_table.csv* by, numbered as
    :func:`mort_table_array` numbers the two sexes.  :func:`model_point_table` has refused
    any other sex, and :func:`mort_age_first` holds each sex to a whole run of the table's
    ages.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def is_as_ordered():
    """1 where a model point's ``retention_basis`` is ``as_ordered``, else 0: int64 [point].

    :mod:`~.Immediate_KR_S`'s comparison, ``retention_basis() == "as_ordered"``, made
    element by element, exactly; :func:`model_point_table` has refused a basis other than
    ``as_designed`` and ``as_ordered``.
    """
    bases = model_point_table()["retention_basis"].tolist()
    out = np.zeros(len(bases), dtype="int64")                        # noqa: F821
    for i in range(len(bases)):
        out[i] = 1 if bases[i] == "as_ordered" else 0
    return out


def basis_code():
    """The number of each model point's crediting basis in *crediting_table.csv*: int64
    [point], -1 where the table has no ``basis_id`` of the point's ``crediting_basis``.

    :mod:`~.Immediate_KR_S`'s match, ``str`` of the point's ``crediting_basis`` against each
    ``basis_id``, made element by element, exactly.  The bases are numbered in the sorted
    order of their ``basis_id``, as :func:`decl_rate` and :func:`band_basis` number them,
    the order :func:`crediting_rates` checks them in.  It asks :func:`crediting_rates`
    first, which checks the table.  A point on a basis the table lacks, -1, is refused by
    ``Projection.decl_rate`` and ``Projection.min_guar_rate_py``, naming the point, as
    :mod:`~.Immediate_KR_S` refused it where read, so that one point's basis refuses no
    other point.
    """
    tbl = crediting_rates()
    bases = sorted(set(tbl["basis_id"]))
    names = model_point_table()["crediting_basis"].tolist()
    out = np.zeros(len(names), dtype="int64")                        # noqa: F821
    for i in range(len(names)):
        name = str(names[i])
        out[i] = bases.index(name) if name in bases else -1
    return out


def age_at_entry():
    """The 가입나이 of every model point, in 보험나이: int64 [point].

    Read as :mod:`~.Immediate_KR_S` reads it, ``int`` of the number;
    :func:`model_point_table` has refused one that is not a whole number below ``2**53``
    in size, so none is cut.
    """
    ages = pd.to_numeric(model_point_table()["age_at_entry"])        # noqa: F821
    return ages.to_numpy(dtype="int64")


def prem_pp():
    """The 일시납보험료 of every model point: float64 [point].

    :func:`model_point_table` has checked it: a number above 0.
    """
    return pd.to_numeric(model_point_table()["prem_pp"]).to_numpy(   # noqa: F821
        dtype="float64")


def annuity_term():
    """The ``annuity_term`` of every model point, in whole years: int64 [point].

    Read as :mod:`~.Immediate_KR_S` reads it, ``int`` of the number;
    :func:`model_point_table` has refused one that is not a whole number below ``2**53``
    in size, or one off the shape's menu.
    """
    terms = pd.to_numeric(model_point_table()["annuity_term"])       # noqa: F821
    return terms.to_numpy(dtype="int64")


def lapse_rate():
    """The annual surrender rate of every model point: float64 [point].

    :func:`model_point_table` has checked it: a number from 0 to 1, and 0 on the life
    shape.
    """
    return pd.to_numeric(model_point_table()["lapse_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def policy_count():
    """The ``policy_count`` of every model point: float64 [point].

    :func:`model_point_table` has checked it: a number, zero or more.
    """
    return pd.to_numeric(model_point_table()["policy_count"]).to_numpy(  # noqa: F821
        dtype="float64")


def duration_mth():
    """The ``duration_mth`` of every model point, in whole months: int64 [point].

    :func:`model_point_table` has checked that each is whole and below ``2**53`` in size,
    so a duration written as ``14.0`` is the int 14.
    """
    months = pd.to_numeric(model_point_table()["duration_mth"])      # noqa: F821
    return months.to_numpy(dtype="int64")


def lives_if_init():
    """The annuitant's survival at the valuation instant, per contract: float64 [point].

    :func:`model_point_table` has checked it: a number from 0 to 1, and 1 on a point not
    yet in payment.
    """
    return pd.to_numeric(model_point_table()["lives_if_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def surr_if_init():
    """The persistency at the valuation instant, per contract: float64 [point].

    :func:`model_point_table` has checked it: a number from 0 to 1, and 1 on the life
    shape and on a point not yet in payment.
    """
    return pd.to_numeric(model_point_table()["surr_if_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def av_pp_init():
    """The 계약자적립액 at the valuation instant: float64 [point], 0.0 where the column is
    blank.

    :func:`model_point_table` holds the column present, a finite number, exactly where the
    point is in payment, ``duration_mth`` above 0, and blank elsewhere, where the fund
    opens at the issue value; ``Projection.av_pp_init`` reads the vector only where the
    point is in payment, so that no NaN reaches a formula and the 0.0 of a blank is never
    read.
    """
    fund = pd.to_numeric(model_point_table()["av_pp_init"])          # noqa: F821
    return fund.fillna(0.0).to_numpy(dtype="float64")


def annuity_pp_init():
    """The 연금월액 the 종신연금형 struck at commencement: float64 [point], 0.0 where the
    column is blank.

    History, present exactly on a life contract in payment, which
    :func:`model_point_table` holds; :func:`has_annuity_pp_init` is the flag beside it,
    which ``Projection.annuity_pp`` asks first, so that no NaN reaches a formula and the
    0.0 of a blank is never read.
    """
    struck = pd.to_numeric(model_point_table()["annuity_pp_init"])   # noqa: F821
    return struck.fillna(0.0).to_numpy(dtype="float64")


def has_annuity_pp_init():
    """1 where a model point carries the 연금월액 struck at commencement, 0 where the
    column is blank: int64 [point].

    The flag of :func:`annuity_pp_init`, which :func:`model_point_table` holds present
    exactly on a life contract in payment.
    """
    given = model_point_table()["annuity_pp_init"].notna()
    return given.to_numpy(dtype="int64")


def mort_table_array():
    """The 개인연금사망률 proxy by sex and attained 보험나이, from *mort_table.csv*:
    float64 [sex, age].

    Row ``s`` is a sex, M 0 and F 1, as :func:`sex_code` numbers each point's, and column
    ``a - first`` the attained age ``a``, ``first`` being :func:`mort_age_first`, 40 as
    shipped: the table's ages alone, from the first to :func:`mort_age_last`, 71 wide as
    shipped.  ``basiclife.BasicTerm_SC``'s ``mort_table_array`` pads its table from age 0,
    so that the index is the age; padded so, a table moved whole to far ages, which every
    frame refuses by name, would be as wide as its last age when this cell is asked alone,
    16 TiB at ``2**40`` (KRLIB-SEC-PLAN.md §4, *Decided at M2*, after JPLIB-SEC-PLAN.md
    §4, *Decided at the review of M8*).  ``Projection.mort_rate_at_age`` reads it at the
    age less the first, refusing an age outside the table before it reads, naming the
    point.  Asks :func:`mort_age_first` first, which checks the table: each sex runs over
    every age from the first to the last, one row an age, so no cell is padding, and each
    rate is a number from 0 to 1.
    """
    first = mort_age_first()
    last = mort_age_last()
    tbl = mort_lines()
    ages = pd.to_numeric(tbl["age"]).to_numpy(dtype="int64")         # noqa: F821
    rates = pd.to_numeric(tbl["mort_rate"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.full((2, last - first + 1), np.nan)                     # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), ages[i] - first] = rates[i]
    return out


def acq_charge_rate():
    """The 계약체결비용 of each payout shape, from *charge_table.csv*: float64 [shape].

    Element ``s`` is the shape :func:`shape_code` numbers ``s``, life 0, inheritance 1 and
    certain 2, so that ``Projection.acq_charge_rate`` reads its point's at
    ``Projection.shape_code``, where :mod:`~.Immediate_KR_S` read the shape's row of the
    table as a Series.  Each is ``float`` of the table's own value, as
    :mod:`~.Immediate_KR_S` reads it; :func:`charge_rates`, which this asks first, has
    checked the table: each shape on one line, and each rate a number from 0 to 1.
    """
    tbl = charge_rates()
    out = np.zeros(3, dtype="float64")                               # noqa: F821
    for s, shape in enumerate(("life", "inheritance", "certain")):
        out[s] = float(tbl.loc[shape, "acq_charge_rate"])
    return out


def admin_charge_rate():
    """The 계약관리비용 of each payout shape, from *charge_table.csv*: float64 [shape].

    Read as :func:`acq_charge_rate` reads its column, element ``s`` the shape
    :func:`shape_code` numbers ``s``; :func:`charge_rates` has checked the table:
    each shape on one line, and each rate a number from 0 to 1.
    """
    tbl = charge_rates()
    out = np.zeros(3, dtype="float64")                               # noqa: F821
    for s, shape in enumerate(("life", "inheritance", "certain")):
        out[s] = float(tbl.loc[shape, "admin_charge_rate"])
    return out


def risk_prem_rate():
    """The 위험보험료 of each payout shape, from *charge_table.csv*: float64 [shape].

    Read as :func:`acq_charge_rate` reads its column, element ``s`` the shape
    :func:`shape_code` numbers ``s``; :func:`charge_rates` has checked the table:
    each shape on one line, and each rate a number from 0 to 1.
    """
    tbl = charge_rates()
    out = np.zeros(3, dtype="float64")                               # noqa: F821
    for s, shape in enumerate(("life", "inheritance", "certain")):
        out[s] = float(tbl.loc[shape, "risk_prem_rate"])
    return out


def comm_rate():
    """The 모집수수료율 of each payout shape, from *charge_table.csv*: float64 [shape].

    Read as :func:`acq_charge_rate` reads its column, element ``s`` the shape
    :func:`shape_code` numbers ``s``; :func:`charge_rates` has checked the table:
    each shape on one line, and each rate a number from 0 to 1.
    """
    tbl = charge_rates()
    out = np.zeros(3, dtype="float64")                               # noqa: F821
    for s, shape in enumerate(("life", "inheritance", "certain")):
        out[s] = float(tbl.loc[shape, "comm_rate"])
    return out


def acq_expense_rate():
    """The insurer's acquisition expense, the load less the commission, of each payout
    shape, from *charge_table.csv*: float64 [shape].

    Read as :func:`acq_charge_rate` reads its column, element ``s`` the shape
    :func:`shape_code` numbers ``s``; :func:`charge_rates` has checked the table:
    each shape on one line, and each rate a number from 0 to 1.
    """
    tbl = charge_rates()
    out = np.zeros(3, dtype="float64")                               # noqa: F821
    for s, shape in enumerate(("life", "inheritance", "certain")):
        out[s] = float(tbl.loc[shape, "acq_expense_rate"])
    return out


def annuity_charge_rate():
    """The 연금수령기간 중 비용 of each payout shape, from *charge_table.csv*: float64 [shape].

    Read as :func:`acq_charge_rate` reads its column, element ``s`` the shape
    :func:`shape_code` numbers ``s``; :func:`charge_rates` has checked the table:
    each shape on one line, and each rate a number from 0 to 1.
    """
    tbl = charge_rates()
    out = np.zeros(3, dtype="float64")                               # noqa: F821
    for s, shape in enumerate(("life", "inheritance", "certain")):
        out[s] = float(tbl.loc[shape, "annuity_charge_rate"])
    return out


def db_rate():
    """The 사망보험금's share of the single premium of each payout shape, from
    *charge_table.csv*: float64 [shape].

    Read as :func:`acq_charge_rate` reads its column, element ``s`` the shape
    :func:`shape_code` numbers ``s``; :func:`charge_rates` has checked the table:
    each shape on one line, and the share a number, zero or more.
    """
    tbl = charge_rates()
    out = np.zeros(3, dtype="float64")                               # noqa: F821
    for s, shape in enumerate(("life", "inheritance", "certain")):
        out[s] = float(tbl.loc[shape, "db_rate"])
    return out


def decl_rate():
    """The 공시이율 of each crediting basis, from *crediting_table.csv*: float64 [basis].

    Element ``b`` is the basis :func:`basis_code` numbers ``b``, the bases in the sorted
    order of their ``basis_id``, and its rate is ``float`` of the basis's first line's
    ``decl_rate``, in the file's order, as :mod:`~.Immediate_KR_S`'s ``decl_rate`` reads
    it, ``.iloc[0]`` of the basis's lines.  :func:`crediting_rates`, which this asks first,
    has checked the table, the rate the same on every line of a basis to 12 decimal places
    and a number above -1.
    """
    tbl = crediting_rates()
    bases = sorted(set(tbl["basis_id"]))
    out = np.zeros(len(bases), dtype="float64")                      # noqa: F821
    for b in range(len(bases)):
        rows = tbl[tbl["basis_id"] == bases[b]]
        out[b] = float(rows["decl_rate"].iloc[0])
    return out


def band_count():
    """The number of the crediting table's bands, its lines: an int.

    The scan's check: it asks :func:`crediting_rates` first, which checks the table, so
    that ``Projection.min_guar_rate_py``, which loops over the bands from it, refuses a
    table it cannot read before it reads a band.  The bands are held line by line, each
    one's basis, ``dur_from``, ``dur_to`` and floor a vector of this length, in the file's
    order, which :mod:`~.Immediate_KR_S`'s ``iterrows`` scan takes them in: a band's keys
    are policy years, and the last band's ``dur_to`` is a sentinel, 999 as shipped, so an
    array by basis and policy year would be sized by a key the file gives, which no rule
    bounds (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the review of
    M8*).
    """
    crediting_rates()
    return int(len(crediting_table()))


def band_basis():
    """The crediting basis of each band, numbered as :func:`basis_code` numbers a point's:
    int64 [band]."""
    tbl = crediting_rates()
    bases = sorted(set(tbl["basis_id"]))
    names = tbl["basis_id"].tolist()
    out = np.zeros(len(names), dtype="int64")                        # noqa: F821
    for i in range(len(names)):
        out[i] = bases.index(names[i])
    return out


def band_from():
    """The first completed policy year of each band, ``dur_from``, read by its value:
    int64 [band].

    :func:`crediting_rates` has checked that each is a whole number below ``2**53`` in
    size, so a key written ``5.0`` is 5, as :mod:`~.Immediate_KR_S`'s ``int`` reads it.
    """
    years = pd.to_numeric(crediting_rates()["dur_from"])             # noqa: F821
    return years.to_numpy(dtype="int64")


def band_to():
    """The completed policy year each band ends before, ``dur_to``, read by its value:
    int64 [band], checked as :func:`band_from` is."""
    years = pd.to_numeric(crediting_rates()["dur_to"])               # noqa: F821
    return years.to_numpy(dtype="int64")


def band_floor():
    """The 최저보증이율 of each band, ``min_guar_rate``: float64 [band].

    ``float`` of the line's value, as :mod:`~.Immediate_KR_S` reads it;
    :func:`crediting_rates` has checked each a number above -1.
    """
    rates = pd.to_numeric(crediting_rates()["min_guar_rate"])        # noqa: F821
    return rates.to_numpy(dtype="float64")


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

charge_table_file = "charge_table.csv"

crediting_table_file = "crediting_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
