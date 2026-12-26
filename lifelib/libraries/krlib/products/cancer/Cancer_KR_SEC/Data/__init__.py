# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The nine input CSVs are read here, **once per model**, and referenced from
:mod:`~.Cancer_KR_SEC.Projection` as ``data``. :mod:`~.Cancer_KR_SEC.Projection` is
parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file.
Holding them in an unparameterized Space reads each file once no matter how many policies
are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/cancer/``, rather than data stored inside the model. The model folder therefore
holds nothing but formulas -- no ``_data/``, no IOSpec, no embedded values -- so a diff of
the model shows logic changes only. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's
IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Cancer_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Seven of the tables are Cancer_KR_S's.** The mortality, incidence, tier share, tier,
survival, care and lapse tables are the files :mod:`~.Cancer_KR_S` reads, read here in
place by :mod:`~.Cancer_KR_S`'s own readers: one copy of each table serves both models, so
an edit to one reaches both. The model point table, ``model_point_table_sec.csv``, is this
model's own, and sits beside :mod:`~.Cancer_KR_S`'s ``model_point_table.csv``, which this
model never opens; so is the companion ``diag_cohorts_sec.csv``, the diagnosed cohorts of
each point in force by the months since their diagnosis.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

=======================  ================================  ==========================
Reference                Cells                             File
=======================  ================================  ==========================
model_point_file         model_point_table()               model_point_table_sec.csv
diag_cohorts_file        diag_cohorts()                    diag_cohorts_sec.csv
mort_table_file          mort_table()                      mort_table.csv
incidence_table_file     incidence_table()                 incidence_table.csv
tier_share_file          tier_share_table()                tier_share_table.csv
tier_table_file          tier_table()                      tier_table.csv
survival_table_file      survival_table()                  survival_table.csv
care_table_file          care_table()                      care_table.csv
lapse_table_file         lapse_table()                     lapse_table.csv
=======================  ================================  ==========================

**The model point table and the cohorts are checked as they are read.** Ten of the
table's columns are the in-force interface: ``policy_count`` and ``duration_mth``, as in
``basiclife.BasicTerm_SE``, and the six scalars of a point's opening state; the cohorts
are the rest of it. :func:`model_point_table` refuses a table that lacks a column a formula
or a check reads, repeats a ``point_id``, holds a count, a duration or a state no policy can
have, or a policy to be issued more than ``future_horizon_mth`` months after the valuation
date, 120 as shipped: future new business is written over a stated horizon, so that no
frame runs longer than cover from issue plus that horizon. Set to 0, the Reference refuses
future new business altogether. It refuses, too, what :mod:`~.Cancer_KR_S` projects
without a word or meets only when a projection reaches it: a module flag that is not 0 or
1, which :mod:`~.Cancer_KR_S`'s ``int`` raises on unnamed at a blank, reads as off at 0.5
and doubles every diagnosis claim at 2; a code it does not know; an age, a term, a wait or a
감액기간 that is not a whole number, which ``int`` truncates, or that is off the contract's
menus, the 100세 계약해당일, 전기납, 10, 20 or 30년납, a 면책기간 of 0 or 3 months and a
감액기간 of 0, 12 or 24 months; a sum assured or a premium of 0 or less; and a 유사암 ratio
outside 0 to 1 (KRLIB-SEC-PLAN.md §6.5, *Decided* 7). :func:`diag_cohorts` refuses a lag a
point cannot hold and a state whose shares do not sum to 1. The checks run in turn, and the
first that fails raises, naming the missing column, the lines or every point that fails it.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, that name a
code no formula reads, or that leave a gap the projection would read, naming the keys. A
value that is blank, text, infinite or outside its range is refused, naming the file, the
column and its lines, whether or not a point reads it. :mod:`~.Cancer_KR_S` reads a blank
rate as NaN, which every flow would carry, and a lapse rate past 1 as a complex count, and
projects a negative excess hazard, which grows the diagnosed lives, with every check
passing (KRLIB-SEC-PLAN.md §6.5, *S's own defects met*). The check of each table is in the
cell a projection asks before it reads the table: :func:`mort_age_first`, beside
:func:`mort_age_last`, for the mortality table; :func:`incidence_grid` for the incidence
table; :func:`tier_share_grid` for the tier shares; :func:`tier_ladder` for the benefit
ladder; :func:`excess_hazards` for the survival table; :func:`care_rows` for the care
table; and :func:`lapse_rate_first` for the lapse table. The bounds ``Projection.proj_len``
states on the References read four of them: :func:`care_longest_stay`,
:func:`lapse_rate_max`, the incidence and the 유사암 ratio at every age of each grid,
:func:`inc_rate_by_age` and :func:`tier_share_by_age`, and the mortality table's ages.

**The vectors.** The readers and the checks return what the files hold, and no
:mod:`~.Cancer_KR_SEC.Projection` cell but ``model_point``, a reporting cell, reads them,
but the two checks that return a number, :func:`mort_age_first` and
:func:`lapse_rate_first`, which the table below lists with the vectors.
The others read the arrays below instead, one element at a time, a model point's attribute
being the element at its position, ``data.issue_age()[idx]``. That is what lets the model
compile to C, as ``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of
int64 or float64, which compiles to a typed memoryview, never one of bools, objects or
text, and each count or extent is an int or a float.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.Cancer_KR_S` reads each value: the sex into the row of the mortality,
incidence, tier share and survival arrays it selects, M 0 and F 1; and the chassis, the
waiver trigger and the surrender-value form into the one flag each of
:mod:`~.Cancer_KR_S`'s formulas branches on, ``is_gaengsin``, ``is_diag_waiver`` and
``is_pyojun``, 1 for gaengsin, cancer_diag and pyojun. The four module flags are ints, as
:mod:`~.Cancer_KR_S` reads them with ``int``. No column of the table may be blank, so no
vector holds a value beside a 0/1 flag. The diagnosed cohorts are two arrays by point and
lag, a column a state, 61 wide: lags 1 to 60, five select years of twelve months, fixed by
:mod:`~.Cancer_KR_S`'s formulas, at the lag's own index, NaN at lag 0 and past each point's
last lag, which ``Projection.proj_len`` holds the point to before a lag is read. And each
table keyed by more than a number becomes an integer-indexed array: the mortality table,
keyed by sex and age, is tabled by sex and held from its first age, so that the index is
the attained age less the first; the incidence grid and the tier shares, keyed by sex and
an age the grid gives, are the annual incidence and the three shares at every whole age
from each table's own first age to its last, each formed as :mod:`~.Cancer_KR_S` forms it
at that age, the incidence's log-linear interpolation with ``math`` before the loading,
and the shares' linear one, so that the index is the age less the table's first, the
reader holding the attained age to the table's own first and last, as
:mod:`~.Cancer_KR_S`'s clamp does; the survival table, keyed by
sex, tier and select year, is two arrays by sex, tier code (``Projection``'s ``HIGH`` to
``SIMILAR``) and select year 1 to 6, the excess hazard and the month's excess survival
``exp(-mu / 12)``, formed here with ``math``, NaN where the table holds no row, at the
high and similar tiers and at year 0; the care table, keyed by select year, is five
vectors by the year, 1 to 6, NaN at 0, beside the treatment benefit still unused in each
bucket, formed here with ``math``; and the tier table, keyed by tier, is two vectors by the
tier code:

==============================  =======  ==================  ===============================
Cells                           dtype    Shape               From
==============================  =======  ==================  ===============================
point_id()                      int64    [point]             the table's index
sex_code()                      int64    [point]             ``sex``: 0 for M, 1 for F
issue_age()                     int64    [point]             ``issue_age``
expiry_age()                    int64    [point]             ``expiry_age``
pay_term_y()                    int64    [point]             ``pay_term_y``
sum_assured()                   float64  [point]             ``sum_assured``
premium()                       float64  [point]             ``premium``
is_gaengsin()                   int64    [point]             ``chassis``: 1 for gaengsin, 0
                                                             for bi_gaengsin
wait_months()                   int64    [point]             ``wait_months``
reduction_months()              int64    [point]             ``reduction_months``
similar_ratio()                 float64  [point]             ``similar_ratio``
hosp_module()                   int64    [point]             ``hosp_module``
surg_module()                   int64    [point]             ``surg_module``
treat_module()                  int64    [point]             ``treat_module``
diag_module()                   int64    [point]             ``diag_module``
is_diag_waiver()                int64    [point]             ``waiver_trigger``: 1 for
                                                             cancer_diag, 0 for none
is_pyojun()                     int64    [point]             ``cv_form``: 1 for pyojun, 0 for
                                                             mijigeup
policy_count()                  float64  [point]             ``policy_count``
duration_mth()                  int64    [point]             ``duration_mth``
pols_healthy_init()             float64  [point]             ``pols_healthy_init``
pols_waived_ult_init()          float64  [point]             ``pols_waived_ult_init``
pols_minor_ult_init()           float64  [point]             ``pols_minor_ult_init``
similar_avail_init()            float64  [point]             ``similar_avail_init``
av_pp_init()                    float64  [point]             ``av_pp_init``
premium_factor_init()           float64  [point]             ``premium_factor_init``
diag_cohorts_count()            int64    [point]             *diag_cohorts_sec.csv*, its
                                                             lags a point
pols_waived_init()              float64  [point, lag]        *diag_cohorts_sec.csv*'s
                                                             ``pols_waived_init``, NaN where
                                                             no row
pols_minor_init()               float64  [point, lag]        *diag_cohorts_sec.csv*'s
                                                             ``pols_minor_init``, NaN where
                                                             no row
mort_age_first()                int      scalar              *mort_table.csv*, checked
mort_age_last()                 int      scalar              *mort_table.csv*
mort_table_array()              float64  [sex, age]          *mort_table.csv*'s
                                                             ``mort_rate``
inc_age_first()                 int      scalar              *incidence_table.csv*, checked
inc_age_last()                  int      scalar              *incidence_table.csv*, checked
inc_rate_by_age()               float64  [sex, grid age]     *incidence_table.csv*'s
                                                             ``inc_rate``, interpolated
share_age_first()               int      scalar              *tier_share_table.csv*, checked
share_age_last()                int      scalar              *tier_share_table.csv*, checked
tier_share_by_age()             float64  [share, sex, share  *tier_share_table.csv*'s
                                         age]                ``minor_share``,
                                                             ``high_share`` and
                                                             ``similar_share``, interpolated
tier_benefit_ratio()            float64  [tier]              *tier_table.csv*'s
                                                             ``benefit_ratio``
tier_wait()                     int64    [tier]              *tier_table.csv*'s
                                                             ``wait_months``
excess_hazard_array()           float64  [sex, tier, k]      *survival_table.csv*'s
                                                             ``excess_hazard``, NaN where no
                                                             row
excess_surv_array()             float64  [sex, tier, k]      *survival_table.csv*'s
                                                             ``excess_hazard``, as exp(-mu /
                                                             12), NaN where no row
hosp_adm_yr()                   float64  [k]                 *care_table.csv*'s
                                                             ``hosp_adm_yr``, NaN at 0
hosp_days_adm()                 float64  [k]                 *care_table.csv*'s
                                                             ``hosp_days_adm``, NaN at 0
surg_open_yr()                  float64  [k]                 *care_table.csv*'s
                                                             ``surg_open_yr``, NaN at 0
surg_closed_yr()                float64  [k]                 *care_table.csv*'s
                                                             ``surg_closed_yr``, NaN at 0
treat_hazard_yr()               float64  [k]                 *care_table.csv*'s
                                                             ``treat_hazard_yr``, NaN at 0
treat_avail()                   float64  [k]                 *care_table.csv*'s
                                                             ``treat_hazard_yr``, as the
                                                             benefit unused, NaN at 0
care_longest_stay()             float    scalar              *care_table.csv*'s
                                                             ``hosp_days_adm``
lapse_rate_first()              float    scalar              *lapse_table.csv*, checked
lapse_rate_completion()         float    scalar              *lapse_table.csv*
lapse_rate_post()               float    scalar              *lapse_table.csv*
lapse_rate_max()                float    scalar              *lapse_table.csv*
==============================  =======  ==================  ===============================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Cancer_KR_SEC.Projection`. The compiler types an array cell as a memoryview only
once it has seen that every use of it, in either Space, is an element read: one ``len()``,
slice, loop over it or numpy call on it anywhere, and the cell compiles as a Python object.
So an array derived here reads the table's column, never another cell's array, and a width
comes from a table or a count cell.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53``
in size, when :func:`point_id` is first read, as a refusal reads it; and a duration, an
age, a term, a wait, a 감액기간 or a module flag that is not a whole number below ``2**53``
in size, by :func:`model_point_table` itself, which numpy would otherwise cast to the least
int64 without a word, and whose fraction :mod:`~.Cancer_KR_S`'s ``int`` cuts off. The
padded arrays, the cohorts', the survival table's and the care table's, pad what no file
holds with NaN, and their readers read inside each point's or each table's own keys alone.
The incidence and the tier share arrays each run over every age from its own table's first
to its last, each age's value the one its cell takes there, and nothing in them is
padding; each reader holds the attained age to its table's own first and last, as
:mod:`~.Cancer_KR_S`'s clamp does. A key far past the others would widen an array past any
memory, in both engines alike, so each table's check refuses two consecutive ages of a sex
more than 20 years apart, before any array is made (JPLIB-SEC-PLAN.md §4, *Decided at the
review of M8*; M12's review, finding 2): each array is sized by its own file's rows, and a
table moved whole to far ages is read as it stands, as :mod:`~.Cancer_KR_S` reads it.

.. rubric:: The incidence basis is sourced, and the mortality basis is not

As in :mod:`~.Cancer_KR_S`: ``incidence_table.csv`` is **published data reproduced
verbatim**, 보험개발원's 「기타피부암 및 갑상선암 이외의 암 발생률」 grid by age and sex [R5]
[REG-R61], and ``mort_table.csv`` is a **[std] construction**, a Makeham reproducing the
국가데이터처 생명표's 2024 기대여명 at 40 and 65 [REG-R38], since the 제10회 경험생명표 is not
published in full [REG-R33] [REG-R34]. The four other files carry the standardizations, and
each says which in its ``provenance``: the tier decomposition, the post-diagnosis excess
hazard, the care intensities, which no Korean source publishes [R5], and the lapse level of
the FSS's prescribed 로그-선형 shape [REG-R27]. **This model is a mechanics demonstration,
not a pricing or reserving result.** To swap in a company basis, replace the CSVs with
same-schema files, or point the ``*_file`` References at different names, and clear the
cache; the change reaches :mod:`~.Cancer_KR_S` too, which reads the same files.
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
    following ``annuallife.TradLife_A``, so the model works from any checkout location.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``.  Ten columns are the in-force interface: ``policy_count`` and
    ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``, and the six scalars of a point's opening state, each
    :mod:`~.Cancer_KR_S`'s state entering the valuation month, a share of the policies in
    force or a value per policy in force: ``pols_healthy_init``, the share never diagnosed
    with an invasive cancer; ``pols_waived_ult_init`` and ``pols_minor_ult_init``, the two
    diagnosed states' ultimate buckets; ``similar_avail_init``, the 유사암 tier unused;
    ``av_pp_init``, the 계약자적립액; and ``premium_factor_init``, the 갱신 repricing so
    far.  The diagnosed cohorts of the first five select years are the companion,
    :func:`diag_cohorts`.  The rest are :mod:`~.Cancer_KR_S`'s, but ``pols_if_init``, which
    ``policy_count`` replaces, and ``row_kind``, ``source_policy_id``, ``source_mth`` and
    ``source_refs``, which record where the generator took each shipped row from and which
    no formula reads; ``note`` is a label no formula reads either.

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
       months, which a compiled model would truncate as it is set (KRLIB-SEC-PLAN.md §4,
       after JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*);
    6. each of ``hosp_module``, ``surg_module``, ``treat_module`` and ``diag_module`` is 0
       or 1.  :mod:`~.Cancer_KR_S` reads each with ``int``, which raises an unnamed
       ``ValueError`` at a blank, reads 0.5 as off and takes 2 as doubling the benefit;
    7. ``policy_id`` is text, which :mod:`~.Cancer_KR_S` reads with ``str``, so that a
       number would be its digits and a blank the label ``nan``; ``sex`` is M or F,
       ``chassis`` bi_gaengsin or gaengsin, ``waiver_trigger`` cancer_diag or none and
       ``cv_form`` mijigeup or pyojun;
    8. ``issue_age``, ``expiry_age``, ``pay_term_y``, ``wait_months`` and
       ``reduction_months`` are whole numbers, below ``2**53`` in size, which
       :mod:`~.Cancer_KR_S` reads with ``int``, so that 40.5 would be 40;
    9. each is on the contract's menu (``product-spec.md``): ``expiry_age`` 100, the 100세
       계약해당일; ``pay_term_y`` 0 (전기납), 10, 20 or 30; ``wait_months`` 0 or 3, the
       90-day 면책기간 or none on a 갱신계약; and ``reduction_months`` 0, 12 or 24, where
       :mod:`~.Cancer_KR_S` projects 110, -5, 1 or 90 without a word.  The issue age is
       held to its bounds by ``Projection.proj_len``, through References a variant can
       move;
    10. ``sum_assured`` and ``premium`` are numbers above 0, and ``similar_ratio`` a number
        from 0 to 1, a share of the 보험가입금액;
    11. the opening state is a number in its range: ``pols_healthy_init``,
        ``pols_waived_ult_init``, ``pols_minor_ult_init`` and ``similar_avail_init``, each
        from 0 to 1; ``av_pp_init``, won per policy, a number, zero or more, the account
        being floored at 0; and ``premium_factor_init`` above 0;
    12. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue values: 1
        for the never-diagnosed share, the 유사암 tier and the repricing factor, 0 for the
        two ultimates and the account;
    13. ``premium_factor_init`` is 1 unless the chassis is gaengsin, the one chassis that
        reprices, and ``similar_avail_init`` is 1 where ``diag_module`` is 0: the 유사암
        benefit is a diagnosis benefit, never paid without the module, so
        :mod:`~.Cancer_KR_S` never uses the tier on such a point;
    14. the two ultimates are 0 before ``duration_mth`` reaches ``W + 61``, ``W`` the
        point's 면책기간, the shorter of its ``wait_months`` and the 일반암 tier's
        (:func:`tier_ladder`): no cohort can have left its fifth select year sooner.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    state = ("pols_healthy_init", "pols_waived_ult_init", "pols_minor_ult_init",
             "similar_avail_init", "av_pp_init", "premium_factor_init")
    read = ("point_id", "policy_count", "duration_mth", *state, "policy_id", "sex",
            "issue_age", "expiry_age", "pay_term_y", "sum_assured", "premium", "chassis",
            "wait_months", "reduction_months", "similar_ratio", "hosp_module",
            "surg_module", "treat_module", "diag_module", "waiver_trigger", "cv_form")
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
    for column in ("hosp_module", "surg_module", "treat_module", "diag_module"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v == 0) | (v == 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or 1; it is not at point_id "
                             f"{bad}")
    text = table["policy_id"].map(lambda v: isinstance(v, str))
    bad = table.index[~text.astype(bool)].tolist()
    if bad:
        raise ValueError(f"{name}: policy_id must be text; it is not at point_id {bad}")
    for column, codes in (("sex", ("M", "F")), ("chassis", ("bi_gaengsin", "gaengsin")),
                          ("waiver_trigger", ("cancer_diag", "none")),
                          ("cv_form", ("mijigeup", "pyojun"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    whole = {}
    for column in ("issue_age", "expiry_age", "pay_term_y", "wait_months",
                   "reduction_months"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~(v % 1 == 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not at "
                             f"point_id {bad}")
        bad = table.index[~(v.abs() < 2.0 ** 53)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not "
                             f"at point_id {bad}")
        whole[column] = v
    for column, menu, what in (
            ("expiry_age", (100,), "100, the 100세 계약해당일"),
            ("pay_term_y", (0, 10, 20, 30), "0 (전기납), 10, 20 or 30 years"),
            ("wait_months", (0, 3), "0 or 3 months"),
            ("reduction_months", (0, 12, 24), "0, 12 or 24 months")):
        bad = table.index[~whole[column].isin(menu)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {what}, the contract's menu; it "
                             f"is not at point_id {bad}")
    for column in ("sum_assured", "premium"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number above 0; it is not at "
                             f"point_id {bad}")
    v = pd.to_numeric(table["similar_ratio"], errors="coerce")       # noqa: F821
    bad = table.index[~((v >= 0) & (v <= 1))].tolist()
    if bad:
        raise ValueError(f"{name}: similar_ratio must be a number from 0 to 1; it is not "
                         f"at point_id {bad}")
    values = {}
    for column in ("pols_healthy_init", "pols_waived_ult_init", "pols_minor_ult_init",
                   "similar_avail_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
        values[column] = v
    v = pd.to_numeric(table["av_pp_init"], errors="coerce")          # noqa: F821
    bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: av_pp_init must be a number, zero or more; it is not "
                         f"at point_id {bad}")
    values["av_pp_init"] = v
    v = pd.to_numeric(table["premium_factor_init"], errors="coerce")  # noqa: F821
    bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: premium_factor_init must be a number above 0; it is "
                         f"not at point_id {bad}")
    values["premium_factor_init"] = v
    issued = {"pols_healthy_init": 1, "similar_avail_init": 1, "premium_factor_init": 1}
    for column in state:
        value = issued.get(column, 0)
        bad = table.index[(months <= 0) & (values[column] != value)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {value} on a policy not yet in "
                             f"force, duration_mth 0 or less; it is not at point_id {bad}")
    bad = table.index[(table["chassis"] != "gaengsin")
                      & (values["premium_factor_init"] != 1)].tolist()
    if bad:
        raise ValueError(f"{name}: premium_factor_init must be 1 unless the chassis is "
                         f"gaengsin; it is not at point_id {bad}")
    diag = pd.to_numeric(table["diag_module"], errors="coerce")      # noqa: F821
    bad = table.index[(diag == 0) & (values["similar_avail_init"] != 1)].tolist()
    if bad:
        raise ValueError(f"{name}: similar_avail_init must be 1 where diag_module is 0, "
                         f"the 유사암 benefit never paid without the module; it is not at "
                         f"point_id {bad}")
    general = int(tier_ladder().loc["general", "wait_months"])
    waits = whole["wait_months"].clip(upper=general)
    early = months < waits + 61
    for column in ("pols_waived_ult_init", "pols_minor_ult_init"):
        bad = table.index[early & (values[column] != 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 before duration_mth reaches "
                             f"the 면책기간 plus 61 months, when the first cohort leaves "
                             f"its fifth select year; it is not at point_id {bad}")
    return table


def diag_cohorts():
    """The diagnosed cohorts of each point in force, from *diag_cohorts_sec.csv*, checked.

    Indexed by ``point_id`` and ``lag``, both read by value as ints.  One row per month of
    diagnosis within the five select years before the valuation instant: ``lag`` ``l`` is
    the policy month ``l`` months before the valuation date in which a cohort was
    diagnosed, and ``pols_waived_init`` and ``pols_minor_init`` its 일반암 / 고액암 and its
    특정소액암 lives at the start of month 0, each carried there on its own buckets'
    survival, as shares of the policies in force, as ``pols_healthy_init`` is.  The cohort
    at ``lag`` is in select bucket ``ceil(lag / 12)``.  ``point_id`` is the only key to a
    point, and nothing else in the file names one.  A point holds a row for each lag from 1
    to ``min(60, duration_mth - W)``, every one, 0 or not, ``W`` its 면책기간, and a point
    not yet in force none, which ``Projection.proj_len`` checks.  The length, 60, is five
    select years of twelve months, fixed by :mod:`~.Cancer_KR_S`'s formulas; a cohort
    older than that is in the ultimate bucket, a scalar column of the point.

    The checks run over the whole file at once, by 7 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column, the lines, the header line 1,
    or the points:

    1. the four columns are present;
    2. each of ``point_id`` and ``lag`` is a whole number, below ``2**53`` in size;
    3. each ``point_id`` is a point of :func:`model_point_table`;
    4. no ``point_id`` and ``lag`` appear together twice;
    5. ``lag`` is from 1 to its point's ``min(60, duration_mth - W)``: no diagnosis falls in
       the 면책기간 or before issue, and a cohort older than 60 months is in the ultimate;
    6. ``pols_waived_init`` and ``pols_minor_init`` are each a number from 0 to 1, a share
       of the policies in force;
    7. on every point, ``pols_healthy_init``, its lags' two shares and the two ultimates
       sum to 1 within ``state_sum_tol``, 1e-10 as shipped, since the three states are
       every policy in force; or, on a point counting 0, to 0, every share 0: where
       :mod:`~.Cancer_KR_S` holds no life at the month a row is restated at, every life
       having died or lapsed, it holds none in any state, and its values per policy, the
       risk premium charged to the account and the 유사암 tier used, read that, where a
       split as at issue would charge a healthy policy's.  The tolerance must be a finite
       number, at which no sum could fail the rule, or every sum would.
    """
    name = diag_cohorts_file                                         # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "lag", "pols_waived_init", "pols_minor_init"):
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
    general = int(tier_ladder().loc["general", "wait_months"])
    waits = pd.to_numeric(model_points["wait_months"],              # noqa: F821
                          errors="coerce").clip(upper=general)
    room = (months - waits).clip(upper=60)
    most = room.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[~((keys["lag"] >= 1) & (keys["lag"] <= most))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lag must be from 1 to its point's min(60, duration_mth "
                         f"- W), W the 면책기간; it is not on line {bad}")
    shares = {}
    for column in ("pols_waived_init", "pols_minor_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = (table.index[~((v >= 0) & (v <= 1))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"on line {bad}")
        shares[column] = v
    tol = state_sum_tol                                              # noqa: F821
    if not tol - tol == 0.0:
        raise ValueError(f"state_sum_tol must be a finite number, not {float(tol)}")
    held = ((shares["pols_waived_init"] + shares["pols_minor_init"])
            .groupby(keys["point_id"]).sum()
            .reindex(model_points.index, fill_value=0.0))
    total = (pd.to_numeric(model_points["pols_healthy_init"], errors="coerce")  # noqa: F821
             + held
             + pd.to_numeric(model_points["pols_waived_ult_init"],  # noqa: F821
                             errors="coerce")
             + pd.to_numeric(model_points["pols_minor_ult_init"],   # noqa: F821
                             errors="coerce"))
    count = pd.to_numeric(model_points["policy_count"], errors="coerce")  # noqa: F821
    bad = model_points.index[~(((total - 1.0).abs() <= tol)
                               | ((count == 0.0) & (total == 0.0)))].tolist()
    if bad:
        raise ValueError(f"{name}: pols_healthy_init, the point's pols_waived_init and "
                         f"pols_minor_init and the two ultimates must sum to 1 within "
                         f"{float(tol)!r}, or to 0 on a point counting 0; they do not at "
                         f"point_id {bad}")
    out = table.assign(point_id=keys["point_id"], lag=keys["lag"],
                       pols_waived_init=shares["pols_waived_init"],
                       pols_minor_init=shares["pols_minor_init"])
    return out.set_index(["point_id", "lag"]).sort_index()


def diag_cohorts_count():
    """The number of lags *diag_cohorts_sec.csv* holds for each model point, in table
    order: int64 [point], 0 where the file holds none.

    Read from :func:`diag_cohorts`, which checks the file first, refusing a lag that is not
    whole, a lag held twice and a lag outside 1 to its point's ``min(60, duration_mth -
    W)``.  So a point whose count is the number of lags it reads holds each of them once,
    lags 1 to the count, which ``Projection.proj_len`` asks, at the point's position.
    """
    held = diag_cohorts().groupby(level="point_id").size()
    return held.reindex(model_point_table().index, fill_value=0).to_numpy(dtype="int64")


def mort_table():
    """The **[std]** all-cause mortality table by sex and age, from *mort_table.csv*.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`mort_age_first` checks the table.  A
    Makeham ``q(x) = 1 - exp(-(A + B c^(x+0.5)))`` whose two free parameters reproduce the
    국가데이터처 생명표's 2024 40세 and 65세 기대여명 exactly [REG-R38], **not** a copy of the
    제10회 경험생명표, which 보험개발원 does not publish in full [REG-R33] [REG-R34].  Ages 15
    to 100, the composite's issue-age range and its 100세 만기.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate`` asks it, and :func:`mort_age_last`, before it reads the
    table, so a table it cannot read is refused before any value of it is, and
    ``Projection.proj_len`` holds the two to every age of the contract.  The rules, each
    over the whole table, the first that fails raising ``ValueError`` and naming the lines,
    the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53`` in
       size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age, none
       below 0: the projection reads a rate at each attained age a policy reaches.  Every
       fault is named in one message: an age below 0 and an age a sex repeats each with its
       lines, and each span of ages a sex lacks, found from the ages it holds, so that a
       stray age far past the others is named at once;
    4. each ``mort_rate`` is a number from 0 to 1, a probability: past 1
       :mod:`~.Cancer_KR_S`'s monthly rate ``1 - (1 - q)^(1/12)`` has no real value, and
       below 0 it would add lives.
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
    :func:`mort_age_first` has checked the table.  ``Projection.proj_len`` holds it at or
    past ``expiry_age_max``, so that ``Projection.mort_rate``'s clamp to it, kept from
    :mod:`~.Cancer_KR_S`, binds at no age a frame reads."""
    mort_age_first()
    ages = pd.to_numeric(mort_table().reset_index()["age"], errors="coerce")  # noqa: F821
    return int(ages.max())


def incidence_table():
    """보험개발원 「기타피부암 및 갑상선암 이외의 암 발생률」, from *incidence_table.csv*.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`incidence_grid` checks the table.  The
    참조순보험요율 display in force from 2024-04-01, by age and sex, on the published
    ten-year grid [R5] [REG-R61]; the two rows above 80 are **[std]** extrapolations.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / incidence_table_file,                          # noqa: F821
        index_col=["sex", "age"])


def incidence_grid():
    """The incidence table, checked, indexed by ``sex`` and ``age`` in the order of its
    ages.

    ``Projection.inc_rate`` reads it, where :mod:`~.Cancer_KR_S` read
    :func:`incidence_table` in the file's order and took its first and last row as the
    grid's ends: held in the order of its ages, the table reads the same whatever the
    file's order, and as :mod:`~.Cancer_KR_S` reads the shipped one.  The rules, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``sex`` is M or F, and each holds at least one line, which a projection of that
       sex reads;
    2. each ``age`` is a whole number, read by its value, 0 or more, below ``2**53`` in
       size;
    3. no ``sex`` and ``age`` appear together twice;
    4. no two consecutive ages of a sex lie more than 20 years apart, the published grid's
       being ten: :func:`inc_rate_by_age` holds every age from the grid's first to its
       last, so that a far age would stretch it past any memory, in both engines, before
       a frame read it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*; M12's review,
       finding 2), where a grid moved whole to far ages is held at its own span;
    5. each ``inc_rate`` is a finite number above 0: the interpolation takes its logarithm,
       which :mod:`~.Cancer_KR_S` raised an unnamed ``math domain error`` on at 0 or below.
    """
    name = incidence_table_file                                      # noqa: F821
    tbl = incidence_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    absent = [s for s in ("M", "F") if not (tbl["sex"] == s).any()]
    if absent:
        raise ValueError(f"{name}: each sex must hold an age; no line holds sex "
                         f"{' or '.join(absent)}")
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~(ages % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number; it is not on line {bad}")
    bad = lines[(~((ages >= 0) & (ages < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be 0 or more, below 2**53 in size; it is not "
                         f"on line {bad}")
    ages = ages.astype("int64")
    pairs = pd.MultiIndex.from_arrays([tbl["sex"], ages])            # noqa: F821
    faults = []
    for s, a in sorted(set(pairs[pairs.duplicated()])):
        faults.append(f"sex {s} age {a} is on line "
                      f"{lines[((tbl['sex'] == s) & (ages == a)).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each sex and age must have one row; "
                         + "; ".join(faults))
    held = []
    for s in ("M", "F"):
        at = (tbl["sex"] == s).to_numpy()
        order = np.argsort(ages[at].to_numpy(), kind="stable")       # noqa: F821
        run, where = ages[at].to_numpy()[order], lines[at].to_numpy()[order]
        for i in range(1, len(run)):
            if run[i] - run[i - 1] > 20:
                held.append(f"sex {s} age {int(run[i])} on line {int(where[i])} lies "
                            f"{int(run[i] - run[i - 1])} years past age {int(run[i - 1])} "
                            f"on line {int(where[i - 1])}")
    if held:
        raise ValueError(f"{name}: the ages of each sex must lie at most 20 years apart, one "
                         f"row to the next; " + "; ".join(held))
    rates = pd.to_numeric(tbl["inc_rate"], errors="coerce")          # noqa: F821
    bad = lines[(~((rates > 0) & (rates < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: inc_rate must be a finite number above 0; it is not on "
                         f"line {bad}")
    out = tbl.assign(age=ages, inc_rate=rates)
    return out.set_index(["sex", "age"]).sort_index()


def tier_share_table():
    """The **[std]** tier decomposition of the base incidence rate, by sex and age.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`tier_share_grid` checks the table.
    Three shares per row: ``minor_share``, the 특정소액암 tier's share of the base rate, its
    complement the 일반암 tier; ``high_share``, the 고액암 sub-share, which pays in addition;
    and ``similar_share``, 유사암 incidence as a ratio to the base rate, additive to it.
    Anchored at ages 20, 40, 60 and 80 and interpolated linearly in age.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / tier_share_file,                               # noqa: F821
        index_col=["sex", "age"])


def tier_share_grid():
    """The tier share table, checked, indexed by ``sex`` and ``age`` in the order of its
    ages.

    ``Projection.tier_share`` reads it, as ``Projection.inc_rate`` reads
    :func:`incidence_grid`.  The rules, the first that fails raising ``ValueError`` and
    naming the lines, the header line 1:

    1. each ``sex`` is M or F, and each holds at least one line;
    2. each ``age`` is a whole number, read by its value, 0 or more, below ``2**53`` in
       size;
    3. no ``sex`` and ``age`` appear together twice;
    4. no two consecutive ages of a sex lie more than 20 years apart, the shipped anchors'
       distance, as :func:`incidence_grid` holds its ages, for :func:`tier_share_by_age`'s
       span;
    5. ``minor_share`` and ``high_share`` are each a number from 0 to 1, a share of the base
       rate, and ``similar_share`` a finite number, zero or more, a ratio to it, which may
       pass 1 where the 유사암 tier is the larger;
    6. ``high_share`` is at most ``1 - minor_share``: the 고액암 tier is a subset of the
       일반암 tier, which :mod:`~.Cancer_KR_S`'s ``check_tier_shares`` holds and fails
       otherwise (KRLIB-SEC-PLAN.md §6.5, *Decided* 4).  The additive rule, a 유사암 rate
       of 0 or more, is rule 5's.
    """
    name = tier_share_file                                           # noqa: F821
    tbl = tier_share_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    absent = [s for s in ("M", "F") if not (tbl["sex"] == s).any()]
    if absent:
        raise ValueError(f"{name}: each sex must hold an age; no line holds sex "
                         f"{' or '.join(absent)}")
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~(ages % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number; it is not on line {bad}")
    bad = lines[(~((ages >= 0) & (ages < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be 0 or more, below 2**53 in size; it is not "
                         f"on line {bad}")
    ages = ages.astype("int64")
    pairs = pd.MultiIndex.from_arrays([tbl["sex"], ages])            # noqa: F821
    faults = []
    for s, a in sorted(set(pairs[pairs.duplicated()])):
        faults.append(f"sex {s} age {a} is on line "
                      f"{lines[((tbl['sex'] == s) & (ages == a)).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each sex and age must have one row; "
                         + "; ".join(faults))
    held = []
    for s in ("M", "F"):
        at = (tbl["sex"] == s).to_numpy()
        order = np.argsort(ages[at].to_numpy(), kind="stable")       # noqa: F821
        run, where = ages[at].to_numpy()[order], lines[at].to_numpy()[order]
        for i in range(1, len(run)):
            if run[i] - run[i - 1] > 20:
                held.append(f"sex {s} age {int(run[i])} on line {int(where[i])} lies "
                            f"{int(run[i] - run[i - 1])} years past age {int(run[i - 1])} "
                            f"on line {int(where[i - 1])}")
    if held:
        raise ValueError(f"{name}: the ages of each sex must lie at most 20 years apart, one "
                         f"row to the next; " + "; ".join(held))
    shares = {}
    for column in ("minor_share", "high_share"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v <= 1))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not on "
                             f"line {bad}")
        shares[column] = v
    v = pd.to_numeric(tbl["similar_share"], errors="coerce")         # noqa: F821
    bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: similar_share must be a finite number, zero or more; it "
                         f"is not on line {bad}")
    shares["similar_share"] = v
    bad = lines[(~(shares["high_share"] <= 1.0 - shares["minor_share"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: high_share must be at most 1 - minor_share, the 고액암 "
                         f"tier a subset of the 일반암 tier; it is not on line {bad}")
    out = tbl.assign(age=ages, **shares)
    return out.set_index(["sex", "age"]).sort_index()


def tier_table():
    """The benefit ladder and each tier's own 면책기간, from *tier_table.csv*.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`tier_ladder` checks the table.  Four
    rows: ``high`` (고액암, 100% *in addition*), ``general`` (일반암, 100%), ``minor``
    (특정소액암, 60%) and ``similar`` (유사암, 20%) [S3 별표 1].  ``wait_months`` is 3 for
    the invasive tiers and **0** for 유사암, the product's two start dates;
    ``waives_premium``, which no formula reads, is 1 for 일반암 and 고액암 alone [S3
    제14조제1항] [S1 제9조제1항], the waiver being wired to them through ``pols_payer``.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / tier_table_file, index_col="tier")             # noqa: F821


def tier_ladder():
    """The tier table, checked, indexed by ``tier``.

    ``Projection.benefit_ratio`` and ``Projection.tier_wait_months`` read it, where
    :mod:`~.Cancer_KR_S` read :func:`tier_table` in every call.  The rules, the first that
    fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``tier`` is high, general, minor or similar, and each of the four is on exactly
       one line, every fault named in one message;
    2. each ``benefit_ratio`` is a finite number, zero or more, a share of the 보험가입금액;
    3. each ``wait_months`` is a whole number, zero or more, below ``2**53`` in size, which
       :mod:`~.Cancer_KR_S` reads with ``int``.

    ``waives_premium`` is read by no formula and held to nothing; the similar row's
    ``benefit_ratio`` and the high and minor rows' ``wait_months`` are read by none either,
    and held all the same.
    """
    name = tier_table_file                                           # noqa: F821
    tbl = tier_table().reset_index()
    lines = tbl.index + 2
    tiers = ("high", "general", "minor", "similar")
    faults = []
    bad = lines[(~tbl["tier"].isin(tiers)).to_numpy()].tolist()
    if bad:
        faults.append(f"lines {bad} name no tier")
    for tier in tiers:
        at = (tbl["tier"] == tier).to_numpy()
        if at.sum() != 1:
            faults.append(f"tier {tier} is on {int(at.sum())} lines"
                          + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: the tiers must be high, general, minor and similar, one "
                         f"line each; " + "; ".join(faults))
    ratios = pd.to_numeric(tbl["benefit_ratio"], errors="coerce")    # noqa: F821
    bad = lines[(~((ratios >= 0) & (ratios < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: benefit_ratio must be a finite number, zero or more; it "
                         f"is not on line {bad}")
    waits = pd.to_numeric(tbl["wait_months"], errors="coerce")       # noqa: F821
    bad = lines[(~((waits % 1 == 0) & (waits >= 0)
                   & (waits < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: wait_months must be a whole number, zero or more, below "
                         f"2**53 in size; it is not on line {bad}")
    out = tbl.assign(benefit_ratio=ratios, wait_months=waits)
    return out.set_index("tier")


def survival_table():
    """The **[std]** post-diagnosis excess hazard by sex, tier and select year.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`excess_hazards` checks the table.
    Indexed by ``sex``, ``tier`` and ``dur_year`` 1 to 5 with 6 standing for the ultimate,
    calibrated so that ``exp(-sum of the five annual hazards)`` reproduces the published
    2019-2023 5년 상대생존율 excluding thyroid, 남 65.9% / 여 74.0% [R1], for the general
    tier, and an [R1]-derived 87.1% / 88.8% for the 특정소액암 tier.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / survival_table_file,                           # noqa: F821
        index_col=["sex", "tier", "dur_year"])


def excess_hazards():
    """The survival table, checked, indexed by ``sex``, ``tier`` and ``dur_year``.

    ``Projection.excess_hazard`` reads it, where :mod:`~.Cancer_KR_S` read
    :func:`survival_table` in every call.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``sex`` is M or F and each ``tier`` general or minor, the two diagnosed states;
    2. each ``dur_year`` is a whole number from 1 to 6, the five select years and the
       ultimate, below ``2**53`` in size;
    3. each sex, tier and select year is on exactly one line, all 24 of them: a projection
       reads every one, and a gap would read as pandas' ``KeyError`` only where it reached
       it.  Every fault is named in one message;
    4. each ``excess_hazard`` is a finite number, zero or more: below 0 the diagnosed lives
       would grow, which :mod:`~.Cancer_KR_S` projects with every check passing.
    """
    name = survival_table_file                                       # noqa: F821
    tbl = survival_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    bad = lines[(~tbl["tier"].isin(["general", "minor"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: tier must be general or minor; it is not on line {bad}")
    years = pd.to_numeric(tbl["dur_year"], errors="coerce")          # noqa: F821
    bad = lines[(~((years % 1 == 0) & (years >= 1) & (years <= 6))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: dur_year must be a whole number from 1 to 6; it is not "
                         f"on line {bad}")
    years = years.astype("int64")
    faults = []
    for s in ("M", "F"):
        for tier in ("general", "minor"):
            for k in range(1, 7):
                at = ((tbl["sex"] == s) & (tbl["tier"] == tier) & (years == k)).to_numpy()
                if at.sum() != 1:
                    faults.append(f"sex {s}, tier {tier}, dur_year {k} is on "
                                  f"{int(at.sum())} lines"
                                  + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: each sex, tier and dur_year 1 to 6 must be on one line; "
                         + "; ".join(faults))
    hazards = pd.to_numeric(tbl["excess_hazard"], errors="coerce")   # noqa: F821
    bad = lines[(~((hazards >= 0) & (hazards < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: excess_hazard must be a finite number, zero or more; it "
                         f"is not on line {bad}")
    out = tbl.assign(dur_year=years, excess_hazard=hazards)
    return out.set_index(["sex", "tier", "dur_year"])


def care_table():
    """The **[std]** care intensities per diagnosed life, by select year since diagnosis.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`care_rows` checks the table.  Cancer
    admissions and mean days per admission, 관혈 and 비관혈 operations, and the annual hazard
    of the *first* qualifying 항암약물.방사선 treatment, by ``dur_year`` 1 to 5 with 6
    standing for the ultimate.  Every figure is a standardization [R5].
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / care_table_file, index_col="dur_year")         # noqa: F821


def care_rows():
    """The care table, checked, indexed by ``dur_year``.

    ``Projection.claims``, ``Projection.claim_expenses``, ``Projection.treat_avail`` and
    ``Projection.treat_cum_pp`` read it, where :mod:`~.Cancer_KR_S` read
    :func:`care_table` in every call.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``dur_year`` is a whole number from 1 to 6, and each of the six is on exactly
       one line, every fault named in one message;
    2. each of ``hosp_adm_yr``, ``hosp_days_adm``, ``surg_open_yr``, ``surg_closed_yr`` and
       ``treat_hazard_yr`` is a finite number, zero or more: a frequency, a mean stay or a
       hazard;
    3. the ultimate's ``treat_hazard_yr``, ``dur_year`` 6, is 0: the 치료급여금 is
       「최초 1회한」 [S1] [S4] [S5], and a non-zero ultimate hazard lets its cumulative
       payment pass 1 on a long frame, which :mod:`~.Cancer_KR_S`'s ``check_treat_ledger``
       fails (KRLIB-SEC-PLAN.md §6.5, *Decided* 4).
    """
    name = care_table_file                                           # noqa: F821
    tbl = care_table().reset_index()
    lines = tbl.index + 2
    years = pd.to_numeric(tbl["dur_year"], errors="coerce")          # noqa: F821
    faults = []
    bad = lines[(~((years % 1 == 0) & (years >= 1) & (years <= 6))).to_numpy()].tolist()
    if bad:
        faults.append(f"lines {bad} hold no dur_year 1 to 6")
    for k in range(1, 7):
        at = (years == k).to_numpy()
        if at.sum() != 1:
            faults.append(f"dur_year {k} is on {int(at.sum())} lines"
                          + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: dur_year must be 1 to 6, one line each; "
                         + "; ".join(faults))
    values = {}
    for column in ("hosp_adm_yr", "hosp_days_adm", "surg_open_yr", "surg_closed_yr",
                   "treat_hazard_yr"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a finite number, zero or more; it "
                             f"is not on line {bad}")
        values[column] = v
    ultimate = (years == 6).to_numpy()
    bad = lines[ultimate & (values["treat_hazard_yr"] != 0).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: the ultimate's treat_hazard_yr, dur_year 6, must be 0, "
                         f"the once-only treatment benefit's cap; it is not on line {bad}")
    out = tbl.assign(dur_year=years.astype("int64"), **values)
    return out.set_index("dur_year")


def care_longest_stay():
    """The longest mean stay per admission *care_table.csv* gives, in days, the table
    checked first by :func:`care_rows`.  ``Projection.proj_len`` refuses a
    ``hosp_day_cap_days`` below it, where :mod:`~.Cancer_KR_S`'s ``check_hosp_cap``
    fails."""
    return float(care_rows()["hosp_days_adm"].max())


def lapse_table():
    """The three-segment **[std]** lapse basis, from *lapse_table.csv*.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`lapse_rate_first` checks the table.
    ``first_year`` 4.6%, ``at_completion`` 0.1% and ``post_payment`` 0.8%, a 로그-선형
    model converging to 0.1% at 완납 with a 0.8% post-완납 ultimate [REG-R27].
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="segment")         # noqa: F821


def lapse_rate_first():
    """The lapse rate of the first policy year, ``first_year``, the table checked first.

    ``Projection.lapse_rate`` reads the curve's three rates from here,
    :func:`lapse_rate_completion` and :func:`lapse_rate_post`, each of which asks this
    cell first, so a table it cannot read is refused before any rate of it is read, where
    :mod:`~.Cancer_KR_S` read the three by ``.loc`` in every call.  The rules, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``segment`` is first_year, at_completion or post_payment, and each of the three
       is on exactly one line, every fault named in one message;
    2. each ``lapse_rate`` is a number from 0 to 1, a probability: past 1 the monthly rate
       has no real value, which :mod:`~.Cancer_KR_S` meets as a ``TypeError``;
    3. ``first_year``'s rate is above 0: the log-linear curve divides by it
       (KRLIB-SEC-PLAN.md §6.5, *S's own defects met*).
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table().reset_index()
    lines = tbl.index + 2
    segments = ("first_year", "at_completion", "post_payment")
    faults = []
    bad = lines[(~tbl["segment"].isin(segments)).to_numpy()].tolist()
    if bad:
        faults.append(f"lines {bad} name no segment")
    for s in segments:
        at = (tbl["segment"] == s).to_numpy()
        if at.sum() != 1:
            faults.append(f"segment {s} is on {int(at.sum())} lines"
                          + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: the segments must be first_year, at_completion and "
                         f"post_payment, one line each; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    first = float(rates[(tbl["segment"] == "first_year").to_numpy()].iloc[0])
    if not first > 0:
        line = lines[(tbl["segment"] == "first_year").to_numpy()].tolist()
        raise ValueError(f"{name}: first_year's lapse_rate must be above 0, the log-linear "
                         f"curve's base, which it divides by; it is not on line {line}")
    return first


def lapse_rate_completion():
    """The lapse rate at 납입완료, ``at_completion``, the convergence point of the
    log-linear curve, read once :func:`lapse_rate_first` has checked the table."""
    lapse_rate_first()
    return float(lapse_table().loc["at_completion", "lapse_rate"])


def lapse_rate_post():
    """The post-완납 ultimate lapse rate, ``post_payment``, read once
    :func:`lapse_rate_first` has checked the table."""
    lapse_rate_first()
    return float(lapse_table().loc["post_payment", "lapse_rate"])


def lapse_rate_max():
    """The largest annual rate the lapse table's curve can give, the table checked first.

    ``Projection.lapse_rate`` gives the post-완납 rate past the 납입기간, and otherwise
    ``first (completion / first)^((y - 1) / (n - 1))``, whose exponent runs from 0 to 1
    over the paying years, so that its largest value is at one end, ``first`` at 0 or
    ``first (completion / first)`` at 1, as the cell computes each.  This is the largest of
    the three, each formed in the cell's own order, so that it is the largest value the
    curve can take, float for float (JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*).
    ``Projection.proj_len`` reads it to refuse a ``lapse_canc_factor`` under which a
    diagnosed life's monthly lapse could pass 1.
    """
    first, completion = lapse_rate_first(), lapse_rate_completion()
    post = lapse_rate_post()
    return max(post, first * (completion / first) ** 0.0,
               first * (completion / first) ** 1.0)


# ===== Cells: the vectors a compiled projection reads (the docstring's table) =====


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


def sex_code():
    """The row of the mortality, incidence, tier share and survival arrays each model
    point's sex selects: int64 [point], 0 for M and 1 for F.

    The key :mod:`~.Cancer_KR_S` reads each of those tables by, numbered as the arrays
    number the two sexes.  :func:`model_point_table` has refused any other sex, and each
    table's check a table that lacks a row of either.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def issue_age():
    """The age at issue of every model point, on a 만나이 basis: int64 [point].

    Read as :mod:`~.Cancer_KR_S` reads it, ``int`` of the number; :func:`model_point_table`
    has refused one that is not a whole number below ``2**53`` in size, so none is cut.
    """
    return pd.to_numeric(model_point_table()["issue_age"]).to_numpy(  # noqa: F821
        dtype="int64")


def expiry_age():
    """The 만나이 at which every model point's cover ends: int64 [point], 100 on every
    point the contract's menu admits."""
    return pd.to_numeric(model_point_table()["expiry_age"]).to_numpy(  # noqa: F821
        dtype="int64")


def pay_term_y():
    """The 납입기간 of every model point in years, 0 for 전기납: int64 [point]."""
    return pd.to_numeric(model_point_table()["pay_term_y"]).to_numpy(  # noqa: F821
        dtype="int64")


def sum_assured():
    """The 보험가입금액 of every model point, KRW: float64 [point]."""
    return pd.to_numeric(model_point_table()["sum_assured"]).to_numpy(  # noqa: F821
        dtype="float64")


def premium():
    """The level monthly office premium of every model point at issue, KRW: float64
    [point]."""
    return pd.to_numeric(model_point_table()["premium"]).to_numpy(  # noqa: F821
        dtype="float64")


def is_gaengsin():
    """Whether each model point is on the 10년 갱신형 chassis: int64 [point], 1 for
    ``gaengsin`` and 0 for ``bi_gaengsin``.

    :mod:`~.Cancer_KR_S`'s formulas branch on ``chassis() != "gaengsin"``, the repricing
    alone, and :func:`model_point_table` has refused any other code.
    """
    chassis = model_point_table()["chassis"].tolist()
    out = np.zeros(len(chassis), dtype="int64")                      # noqa: F821
    for i in range(len(chassis)):
        out[i] = 1 if chassis[i] == "gaengsin" else 0
    return out


def wait_months():
    """The 면책기간 every model point carries, in months: int64 [point]."""
    return pd.to_numeric(model_point_table()["wait_months"]).to_numpy(  # noqa: F821
        dtype="int64")


def reduction_months():
    """The 감액기간 of every model point, in months: int64 [point]."""
    return pd.to_numeric(model_point_table()["reduction_months"]).to_numpy(  # noqa: F821
        dtype="int64")


def similar_ratio():
    """The 유사암 benefit of every model point as a fraction of its 보험가입금액: float64
    [point]."""
    return pd.to_numeric(model_point_table()["similar_ratio"]).to_numpy(  # noqa: F821
        dtype="float64")


def hosp_module():
    """Whether each model point holds the 암 직접치료 입원급여금 module: int64 [point], 1 or
    0, as :mod:`~.Cancer_KR_S` reads it with ``int``."""
    return pd.to_numeric(model_point_table()["hosp_module"]).to_numpy(  # noqa: F821
        dtype="int64")


def surg_module():
    """Whether each model point holds the 암 수술급여금 module: int64 [point], 1 or 0."""
    return pd.to_numeric(model_point_table()["surg_module"]).to_numpy(  # noqa: F821
        dtype="int64")


def treat_module():
    """Whether each model point holds the 항암약물.방사선 치료급여금 module: int64 [point],
    1 or 0."""
    return pd.to_numeric(model_point_table()["treat_module"]).to_numpy(  # noqa: F821
        dtype="int64")


def diag_module():
    """Whether each model point holds the graded diagnosis benefit: int64 [point], 1 or
    0."""
    return pd.to_numeric(model_point_table()["diag_module"]).to_numpy(  # noqa: F821
        dtype="int64")


def is_diag_waiver():
    """Whether each model point's premium is waived on a first 일반암 or 고액암: int64
    [point], 1 for ``cancer_diag`` and 0 for ``none``.

    :mod:`~.Cancer_KR_S`'s formulas branch on ``waiver_trigger() == "cancer_diag"``, and
    :func:`model_point_table` has refused any other code.
    """
    triggers = model_point_table()["waiver_trigger"].tolist()
    out = np.zeros(len(triggers), dtype="int64")                     # noqa: F821
    for i in range(len(triggers)):
        out[i] = 1 if triggers[i] == "cancer_diag" else 0
    return out


def is_pyojun():
    """Whether each model point is on the 표준형 surrender basis: int64 [point], 1 for
    ``pyojun`` and 0 for ``mijigeup``.

    :mod:`~.Cancer_KR_S`'s formulas branch on ``cv_form() == "pyojun"`` and on its
    complement, ``cv_form() == "mijigeup"``, and :func:`model_point_table` has refused any
    other code, so that one flag says both.
    """
    forms = model_point_table()["cv_form"].tolist()
    out = np.zeros(len(forms), dtype="int64")                        # noqa: F821
    for i in range(len(forms)):
        out[i] = 1 if forms[i] == "pyojun" else 0
    return out


def policy_count():
    """The number of policies every model point stands for: float64 [point]."""
    return pd.to_numeric(model_point_table()["policy_count"]).to_numpy(  # noqa: F821
        dtype="float64")


def duration_mth():
    """The completed policy months of every model point at the valuation date: int64
    [point].

    Negative for a point issued after it.  :func:`model_point_table` has refused one that
    is not a whole number below ``2**53`` in size, so none is cut.
    """
    return pd.to_numeric(model_point_table()["duration_mth"]).to_numpy(  # noqa: F821
        dtype="int64")


def pols_healthy_init():
    """The share of every model point's policies in force never diagnosed with an invasive
    cancer at the valuation instant: float64 [point]."""
    return pd.to_numeric(model_point_table()["pols_healthy_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def pols_waived_ult_init():
    """The 일반암 / 고액암 ultimate bucket of every model point at the valuation instant, a
    share of its policies in force: float64 [point]."""
    return pd.to_numeric(model_point_table()["pols_waived_ult_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def pols_minor_ult_init():
    """The 특정소액암 ultimate bucket of every model point at the valuation instant, a share
    of its policies in force: float64 [point]."""
    return pd.to_numeric(model_point_table()["pols_minor_ult_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def similar_avail_init():
    """The probability every model point's once-only 유사암 benefit is unused at the
    valuation instant: float64 [point]."""
    return pd.to_numeric(model_point_table()["similar_avail_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def av_pp_init():
    """The 계약자적립액 per policy in force of every model point at the valuation instant,
    KRW: float64 [point]."""
    return pd.to_numeric(model_point_table()["av_pp_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def premium_factor_init():
    """The repricing every model point's 갱신 renewals before the valuation instant have
    given: float64 [point], 1 off the 갱신형 chassis."""
    return pd.to_numeric(model_point_table()["premium_factor_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def pols_waived_init():
    """The diagnosed cohorts' 일반암 / 고액암 lives by model point and lag, from
    *diag_cohorts_sec.csv*: float64 [point, lag], 61 wide.

    Row ``i`` is the table's ``i``-th point, column ``l`` the cohort diagnosed ``l`` months
    before the valuation instant, as a share of the point's policies in force there.  The
    width, 61, is lags 1 to 60, five select years of twelve months, which
    :mod:`~.Cancer_KR_S`'s formulas fix and no Reference or column moves, and the lag 0
    beside them, so that the index is the lag.  NaN at lag 0 and past each point's last
    lag, ``min(60, duration_mth - W)``, which :func:`diag_cohorts` holds every lag to and
    ``Projection.proj_len`` holds the count of a point's lags to before
    ``Projection.pols_waived_init``, the array's one reader, reads a lag.
    """
    table = model_point_table()
    cohorts = diag_cohorts()
    rows = table.index.get_indexer(cohorts.index.get_level_values("point_id"))
    lags = cohorts.index.get_level_values("lag").tolist()
    shares = cohorts["pols_waived_init"].tolist()
    out = np.full((len(table), 61), np.nan)                          # noqa: F821
    for i in range(len(shares)):
        out[rows[i], lags[i]] = shares[i]
    return out


def pols_minor_init():
    """The diagnosed cohorts' 특정소액암 lives by model point and lag, from
    *diag_cohorts_sec.csv*: float64 [point, lag], 61 wide, held as :func:`pols_waived_init`
    is, NaN at lag 0 and past each point's last; ``Projection.pols_minor_init`` is its one
    reader."""
    table = model_point_table()
    cohorts = diag_cohorts()
    rows = table.index.get_indexer(cohorts.index.get_level_values("point_id"))
    lags = cohorts.index.get_level_values("lag").tolist()
    shares = cohorts["pols_minor_init"].tolist()
    out = np.full((len(table), 61), np.nan)                          # noqa: F821
    for i in range(len(shares)):
        out[rows[i], lags[i]] = shares[i]
    return out


def mort_table_array():
    """The mortality rates by sex and attained 만나이, from *mort_table.csv*: float64
    [sex, age].

    Row ``s`` is a sex, M 0 and F 1, as :func:`sex_code` numbers each point's, and column
    ``a - first`` the attained age ``a``, ``first`` being :func:`mort_age_first`, 15 as
    shipped: the table's ages alone, from the first to :func:`mort_age_last`, 86 wide as
    shipped.  ``basiclife.BasicTerm_SC``'s ``mort_table_array`` pads its table from age 0,
    so that the index is the age; padded so, a table moved whole to far ages, which every
    frame refuses by name, would be as wide as its last age when this cell is asked alone,
    16 TiB at ``2**40`` (KRLIB-SEC-PLAN.md §4, *Decided at M2*, after JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M8*).  ``Projection.mort_rate``, its one reader, reads it at
    the age less the first, refusing an age below the first before it reads, naming the
    point, and holding an age past the last at the last, as :mod:`~.Cancer_KR_S` does.
    Asks :func:`mort_age_first` first, which checks the table: each sex runs over every age
    from the first to the last, one row an age, so no cell is padding, and each rate is a
    number from 0 to 1.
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


def inc_age_first():
    """The incidence grid's first age, the grid checked first by :func:`incidence_grid`: the
    first age :func:`inc_rate_by_age` holds."""
    return int(incidence_grid().index.get_level_values("age").min())


def inc_age_last():
    """The incidence grid's last age: the last age :func:`inc_rate_by_age` holds."""
    return int(incidence_grid().index.get_level_values("age").max())


def inc_rate_by_age():
    """The annual invasive incidence of each sex at every age of the incidence grid, before
    ``Projection.inc_be_factor``: float64 [sex, grid age].

    Row ``s`` is a sex, M 0 and F 1, and column ``x - first`` the whole age ``x``, from
    :func:`inc_age_first` to :func:`inc_age_last`, the grid's own first age to its last,
    which :func:`incidence_grid` holds within 20 years of each other, row to row, so that
    the array is sized by the file's own rows.  Each value is formed as
    :mod:`~.Cancer_KR_S`'s ``inc_rate`` forms it at that age, with the same expressions in
    the same order, on :func:`incidence_grid`: the age held to the grid's own first and
    last, the grid's rate where the age is one of its rows, and otherwise the log-linear
    interpolation between the rows either side, ``math.exp`` of the logarithms, which no
    compiled projection cell may call.  ``Projection.inc_rate`` reads it at the attained
    age held to the grid's span, which reads the grid's end where :mod:`~.Cancer_KR_S`'s
    clamp would, and multiplies the loading in, in :mod:`~.Cancer_KR_S`'s order;
    ``Projection.proj_len`` reads it over the ages of the contract to bound the loading.
    Nothing in it is padding.
    """
    first = inc_age_first()
    last = inc_age_last()
    inc = incidence_grid()
    out = np.full((2, last - first + 1), np.nan)                     # noqa: F821
    for s in range(2):
        tbl = inc.loc[("M", "F")[s]]
        ages = list(tbl.index)
        for x in range(first, last + 1):
            a = min(max(x, ages[0]), ages[-1])
            lo = max(g for g in ages if g <= a)
            hi = min(g for g in ages if g >= a)
            r_lo = float(tbl.loc[lo, "inc_rate"])
            if hi == lo:
                out[s, x - first] = r_lo
            else:
                r_hi = float(tbl.loc[hi, "inc_rate"])
                frac = (a - lo) / (hi - lo)
                out[s, x - first] = math.exp(math.log(r_lo) + frac * (  # noqa: F821
                    math.log(r_hi) - math.log(r_lo)))                # noqa: F821
    return out


def share_age_first():
    """The tier share table's first age, the table checked first by
    :func:`tier_share_grid`: the first age :func:`tier_share_by_age` holds."""
    return int(tier_share_grid().index.get_level_values("age").min())


def share_age_last():
    """The tier share table's last age: the last age :func:`tier_share_by_age` holds."""
    return int(tier_share_grid().index.get_level_values("age").max())


def tier_share_by_age():
    """The three tier shares of each sex at every age of the tier share table: float64
    [share, sex, share age].

    Row ``c`` is a share, in ``Projection``'s codes, ``MINOR_SHARE`` 0, ``HIGH_SHARE`` 1
    and ``SIMILAR_SHARE`` 2, the columns ``minor_share``, ``high_share`` and
    ``similar_share``; ``s`` a sex, M 0 and F 1; and ``x - first`` the whole age ``x``,
    from :func:`share_age_first` to :func:`share_age_last`, the table's own first age to
    its last, which :func:`tier_share_grid` holds within 20 years of each other, row to
    row.  Each value is formed as :mod:`~.Cancer_KR_S`'s ``tier_share`` forms it at that
    age, on :func:`tier_share_grid`: the age held to the share table's own first and last,
    the row's share where the age is one of its rows, and otherwise linear between the
    rows either side.  ``Projection.tier_share`` reads it at the attained age held to the
    table's span, and ``Projection.proj_len`` the 유사암 ratio over the ages of the
    contract.  Nothing in it is padding.
    """
    first = share_age_first()
    last = share_age_last()
    shares = tier_share_grid()
    columns = ("minor_share", "high_share", "similar_share")
    out = np.full((3, 2, last - first + 1), np.nan)                  # noqa: F821
    for s in range(2):
        tbl = shares.loc[("M", "F")[s]]
        ages = list(tbl.index)
        for c in range(3):
            col = columns[c]
            for x in range(first, last + 1):
                a = min(max(x, ages[0]), ages[-1])
                lo = max(g for g in ages if g <= a)
                hi = min(g for g in ages if g >= a)
                v_lo = float(tbl.loc[lo, col])
                if hi == lo:
                    out[c, s, x - first] = v_lo
                else:
                    v_hi = float(tbl.loc[hi, col])
                    out[c, s, x - first] = v_lo + (v_hi - v_lo) * (a - lo) / (hi - lo)
    return out


def tier_benefit_ratio():
    """Each tier's benefit as a fraction of the 보험가입금액, from *tier_table.csv*: float64
    [tier], by ``Projection``'s tier codes, ``HIGH`` 0, ``GENERAL`` 1, ``MINOR`` 2 and
    ``SIMILAR`` 3.  :func:`tier_ladder` checks the table first, each tier on one line; the
    similar row's ratio is read by no formula, the model point's ``similar_ratio`` being
    read in its place."""
    ladder = tier_ladder()
    out = np.zeros(4, dtype="float64")                               # noqa: F821
    tiers = ("high", "general", "minor", "similar")
    for i in range(4):
        out[i] = float(ladder.loc[tiers[i], "benefit_ratio"])
    return out


def tier_wait():
    """Each tier's own 면책기간 in months, from *tier_table.csv*: int64 [tier], by
    ``Projection``'s tier codes, as :func:`tier_benefit_ratio` holds them, ``int`` of each,
    as :mod:`~.Cancer_KR_S` reads it, :func:`tier_ladder` holding each to a whole number
    below ``2**53``."""
    ladder = tier_ladder()
    out = np.zeros(4, dtype="int64")                                 # noqa: F821
    tiers = ("high", "general", "minor", "similar")
    for i in range(4):
        out[i] = int(ladder.loc[tiers[i], "wait_months"])
    return out


def excess_hazard_array():
    """The annual excess hazard of a diagnosed life by sex, tier and select year, from
    *survival_table.csv*: float64 [sex, tier, k].

    Row ``s`` is a sex, M 0 and F 1; ``tier`` a tier code, ``GENERAL`` 1 and ``MINOR`` 2
    holding the table's general and minor rows; and ``k`` the select year, 1 to 5, and the
    ultimate, 6.  NaN at the high and similar tiers and at ``k`` 0, where the table holds no
    row.  :func:`excess_hazards` checks the table first, every sex, tier and year on one
    line, each hazard a finite number, zero or more.  ``Projection.excess_hazard`` is its
    one reader.
    """
    tbl = excess_hazards().reset_index()
    sexes = tbl["sex"].tolist()
    tiers = tbl["tier"].tolist()
    years = tbl["dur_year"].tolist()
    hazards = pd.to_numeric(tbl["excess_hazard"]).tolist()           # noqa: F821
    out = np.full((2, 4, 7), np.nan)                                 # noqa: F821
    for i in range(len(hazards)):
        out[("M", "F").index(sexes[i]),
            ("high", "general", "minor", "similar").index(tiers[i]),
            years[i]] = float(hazards[i])
    return out


def excess_surv_array():
    """The month's excess survival of a diagnosed life by sex, tier and select year,
    ``exp(-mu / 12)``, from *survival_table.csv*: float64 [sex, tier, k].

    Held as :func:`excess_hazard_array` is, NaN where the table holds no row; each value is
    :mod:`~.Cancer_KR_S`'s factor in ``mort_rate_waived_mth`` and ``mort_rate_minor_mth``,
    ``math.exp(-mu / 12.0)``, formed here once, with ``math``, which no compiled projection
    cell may call.  ``Projection.excess_surv_mth`` is its one reader.
    """
    tbl = excess_hazards().reset_index()
    sexes = tbl["sex"].tolist()
    tiers = tbl["tier"].tolist()
    years = tbl["dur_year"].tolist()
    hazards = pd.to_numeric(tbl["excess_hazard"]).tolist()           # noqa: F821
    out = np.full((2, 4, 7), np.nan)                                 # noqa: F821
    for i in range(len(hazards)):
        out[("M", "F").index(sexes[i]),
            ("high", "general", "minor", "similar").index(tiers[i]),
            years[i]] = math.exp(-float(hazards[i]) / 12.0)          # noqa: F821
    return out


def hosp_adm_yr():
    """Cancer admissions a year per diagnosed life, by select year, from
    *care_table.csv*: float64 [k], 7 wide, NaN at 0.

    Element ``k`` is select year ``k``, 1 to 5, and the ultimate, 6.  :func:`care_rows`
    checks the table first, each year on one line and each value a finite number, zero or
    more.  ``Projection.hosp_adm_yr`` is its one reader.
    """
    values = care_rows()["hosp_adm_yr"]
    out = np.full(7, np.nan)                                         # noqa: F821
    for k, v in values.items():
        out[int(k)] = float(v)
    return out


def hosp_days_adm():
    """Mean days per cancer admission, by select year, from *care_table.csv*: float64 [k],
    held as :func:`hosp_adm_yr` is.  ``Projection.hosp_days_adm`` is its one reader."""
    values = care_rows()["hosp_days_adm"]
    out = np.full(7, np.nan)                                         # noqa: F821
    for k, v in values.items():
        out[int(k)] = float(v)
    return out


def surg_open_yr():
    """관혈 (open) operations a year per diagnosed life, by select year, from
    *care_table.csv*: float64 [k], held as :func:`hosp_adm_yr` is.
    ``Projection.surg_open_yr`` is its one reader."""
    values = care_rows()["surg_open_yr"]
    out = np.full(7, np.nan)                                         # noqa: F821
    for k, v in values.items():
        out[int(k)] = float(v)
    return out


def surg_closed_yr():
    """비관혈 operations a year per diagnosed life, by select year, from *care_table.csv*:
    float64 [k], held as :func:`hosp_adm_yr` is.  ``Projection.surg_closed_yr`` is its one
    reader."""
    values = care_rows()["surg_closed_yr"]
    out = np.full(7, np.nan)                                         # noqa: F821
    for k, v in values.items():
        out[int(k)] = float(v)
    return out


def treat_hazard_yr():
    """The annual hazard of the first qualifying 항암약물.방사선 treatment, by select year,
    from *care_table.csv*: float64 [k], held as :func:`hosp_adm_yr` is, the ultimate's 0,
    which :func:`care_rows` requires.  ``Projection.treat_hazard_yr`` is its one reader."""
    values = care_rows()["treat_hazard_yr"]
    out = np.full(7, np.nan)                                         # noqa: F821
    for k, v in values.items():
        out[int(k)] = float(v)
    return out


def treat_avail():
    """The probability a diagnosed life's 치료급여금 is still unused, by select-duration
    bucket: float64 [k], 7 wide, NaN at 0.

    Element ``k`` is :mod:`~.Cancer_KR_S`'s ``treat_avail(k)``, ``exp(-H(m_k))``, ``H`` the
    cumulative first-treatment hazard of *care_table.csv* and ``m_k`` the bucket's midpoint
    in months, each formed as its cell forms it, the same loop in the same order, with
    ``math``, which no compiled projection cell may call, for ``k`` 1 to 6, the buckets a
    claim reads.  :func:`care_rows` checks the table first.  ``Projection.treat_avail`` is
    its one reader.
    """
    tbl = care_rows()
    out = np.full(7, np.nan)                                         # noqa: F821
    for k in range(1, 7):
        m = 12 * (k - 1) + 6
        cum = 0.0
        for j in range(1, min(k, 6) + 1):
            span = min(12, m - 12 * (j - 1)) / 12.0
            cum = cum + float(tbl.loc[j, "treat_hazard_yr"]) * span
        out[k] = math.exp(-cum)                                      # noqa: F821
    return out


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

diag_cohorts_file = "diag_cohorts_sec.csv"

mort_table_file = "mort_table.csv"

incidence_table_file = "incidence_table.csv"

tier_share_file = "tier_share_table.csv"

tier_table_file = "tier_table.csv"

survival_table_file = "survival_table.csv"

care_table_file = "care_table.csv"

lapse_table_file = "lapse_table.csv"

future_horizon_mth = 120

state_sum_tol = 1e-10

math = ("Module", "math")

pd = ("Module", "pandas")

np = ("Module", "numpy")
