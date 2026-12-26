# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The seven input CSVs are read here, **once per model**, and referenced from
:mod:`~.Medical_KR_SEC.Projection` as ``data``. :mod:`~.Medical_KR_SEC.Projection` is
parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file.
Holding them in an unparameterized Space reads each file once no matter how many policies
are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/indemnity_medical/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Medical_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Six of the tables are Medical_KR_S's.** The mortality, lapse, utilisation, severity,
claim-shape and 본인부담상한제 tables are the files :mod:`~.Medical_KR_S` reads, read here
in place by :mod:`~.Medical_KR_S`'s own readers: one copy of each table serves both
models, so an edit to one reaches both. The model point table,
``model_point_table_sec.csv``, is this model's own, and sits beside
:mod:`~.Medical_KR_S`'s ``model_point_table.csv``, which this model never opens. There is
no companion: the opening state of a point in force is ten scalar columns of its row.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

======================  ============================  ==========================
Reference               Cells                         File
======================  ============================  ==========================
model_point_file        model_point_table()           model_point_table_sec.csv
mort_table_file         mort_table()                  mort_table.csv
lapse_table_file        lapse_table()                 lapse_table.csv
utilisation_table_file  utilisation_table()           utilisation_table.csv
severity_table_file     severity_table()              severity_table.csv
claim_shape_file        claim_shape_table()           claim_shape_table.csv
oop_ceiling_file        oop_ceiling_table()           oop_ceiling_table.csv
======================  ============================  ==========================

**The model point table is checked as it is read.** Twelve of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and the
ten of a point's opening state, the renewal ledger of the policy year in force entering the
valuation month. :func:`model_point_table` refuses a table that lacks one, repeats a
``point_id``, holds a count, a duration or a state no policy can have, or a policy to be
issued more than ``future_horizon_mth`` months after the valuation date, 120 as shipped:
future new business is written over a stated horizon, so that no frame runs longer than
cover from issue plus that horizon. Set to 0, the Reference refuses future new business
altogether. It refuses, too, what :mod:`~.Medical_KR_S` projects without a word or meets
only when a projection reaches it: a flag that is not 0 or 1, which
:mod:`~.Medical_KR_S`'s ``bool(int(...))`` reads as off at 0.5 and as on at 2, and raises
on unnamed at a blank; a sex it does not know; an issue age or a decile that is not a
whole number, which ``int`` truncates, or a decile the 본인부담상한제 does not have; an
issue premium, a rider's share, an annual limit, a per-visit cap, a provider mix, a
suspension rate or a multiplier outside its domain. The checks run in turn, and the first
that fails raises, naming the missing column or every point that fails it.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, that name a
code no model point holds, or that leave a gap the projection would read, naming the keys.
A value that is blank, text, infinite or outside its range is refused, naming the file,
the column and its lines, whether or not a point reads it. :mod:`~.Medical_KR_S` reads a
blank rate as NaN, which every flow would carry, and a severity distribution whose
probabilities sum to 0.95 or a negative 본인부담상한액 projects with every check passing
(KRLIB-SEC-PLAN.md §6.4, *S's own defects met*). The check of each table is in the cell a
projection asks before it reads the table: :func:`mort_age_first`, beside
:func:`mort_age_last`, for the mortality table; :func:`lapse_last_year` for the lapse
table; :func:`util_band_last` for the utilisation table; :func:`sev_table` for the severity
table; :func:`shape_table` for the claim-shape table; and :func:`oop_ceilings` for the
본인부담상한제 table. A read below the mortality table's first age is refused by the
``Projection`` cell that reads it, naming the point, where :mod:`~.Medical_KR_S`'s lookup
raised ``KeyError``.

**The vectors.** The readers return what the files hold, and no
:mod:`~.Medical_KR_SEC.Projection` cell but ``model_point``, a reporting cell, reads them.
The others read the arrays below instead, one element at a time, a model point's attribute
being the element at its position, ``data.issue_age()[idx]``. That is what lets the model
compile to C, as ``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of
int64 or float64, which compiles to a typed memoryview, never one of bools, objects or
text, and each count, extent or mean is an int or a float.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.Medical_KR_S` reads each value: the sex into the row of the mortality
table and of the utilisation arrays it selects, M 0 and F 1; and each flag column into an
int, ``bool`` of which is :mod:`~.Medical_KR_S`'s ``bool(int(...))``. The ten columns of
opening state, blank where a point does not hold them, become values, 0.0 where blank, and
the two whose presence a formula asks, the rated claim of a year closed and the office
premium of a year under way, a 0/1 flag beside each, so that no NaN reaches a formula
(USLIB-SEC-PLAN.md R8); the other eight are present exactly on a point in force, which
``Projection.policy_year_init`` asks. And each table keyed by more than a number becomes an
integer-indexed array: the mortality table, keyed by sex and age, is tabled by sex and held
from its first age, so that the index is the attained age less the first; the lapse table
is a vector held from policy year 1; the utilisation table, keyed by sex and band, is seven
arrays, one a column, by sex and band, the band's lower edge over 5; the severity table,
keyed by stream and point, is two arrays by stream, in ``Projection``'s codes, and by each
point's position in the file's order, padded with NaN past each stream's count, beside the
counts; the claim-shape table, keyed by bucket, is two vectors by each bucket's position in
the file's order, beside their count and their mean, which :mod:`~.Medical_KR_S` takes with
pandas and this computes with pandas, in its order; and the 본인부담상한제 table, keyed by
decile, is a vector held from decile 1:

==============================  =======  ================  =================================
Cells                           dtype    Shape             From
==============================  =======  ================  =================================
point_id()                      int64    [point]           the table's index
sex_code()                      int64    [point]           ``sex``: 0 for M, 1 for F
issue_age()                     int64    [point]           ``issue_age``
premium()                       float64  [point]           ``premium``
np_share()                      float64  [point]           ``np_share``
np_rider()                      int64    [point]           ``np_rider``, 0/1
three_np()                      int64    [point]           ``three_np``, 0/1
annual_limit()                  float64  [point]           ``annual_limit``
visit_cap()                     float64  [point]           ``visit_cap``
oop_decile()                    int64    [point]           ``oop_decile``
clinic_share()                  float64  [point]           ``clinic_share``
nhi_covered()                   int64    [point]           ``nhi_covered``, 0/1
trend_mult()                    float64  [point]           ``trend_mult``
util_mult()                     float64  [point]           ``util_mult``
reld_on()                       int64    [point]           ``reld_on``, 0/1
noclaim_on()                    int64    [point]           ``noclaim_on``, 0/1
suspend_rate()                  float64  [point]           ``suspend_rate``
policy_count()                  float64  [point]           ``policy_count``
duration_mth()                  int64    [point]           ``duration_mth``
prem_ge_base_init()             float64  [point]           ``prem_ge_base_init``, 0.0 where
                                                           blank
prem_np_base_init()             float64  [point]           ``prem_np_base_init``, 0.0 where
                                                           blank
band_share_1_init()             float64  [point]           ``band_share_1_init``, 0.0 where
                                                           blank
band_share_2_init()             float64  [point]           ``band_share_2_init``, 0.0 where
                                                           blank
band_share_3_init()             float64  [point]           ``band_share_3_init``, 0.0 where
                                                           blank
band_share_4_init()             float64  [point]           ``band_share_4_init``, 0.0 where
                                                           blank
band_share_5_init()             float64  [point]           ``band_share_5_init``, 0.0 where
                                                           blank
noclaim_share_init()            float64  [point]           ``noclaim_share_init``, 0.0 where
                                                           blank
claims_np_rated_init()          float64  [point]           ``claims_np_rated_init``, 0.0
                                                           where blank
has_claims_np_rated_init()      int64    [point]           1 where ``claims_np_rated_init``
                                                           is given, 0 where blank
prem_gross_mth_init()           float64  [point]           ``prem_gross_mth_init``, 0.0
                                                           where blank
has_prem_gross_mth_init()       int64    [point]           1 where ``prem_gross_mth_init`` is
                                                           given, 0 where blank
mort_age_first()                int      scalar            *mort_table.csv*, checked
mort_age_last()                 int      scalar            *mort_table.csv*
mort_table_array()              float64  [sex, age]        *mort_table.csv*'s ``mort_rate``
lapse_last_year()               int      scalar            *lapse_table.csv*, checked
lapse_table_array()             float64  [policy year]     *lapse_table.csv*'s
                                                           ``lapse_rate``
util_band_last()                int      scalar            *utilisation_table.csv*, checked
util_adm_rate()                 float64  [sex, band]       ``adm_rate``
util_los_days()                 float64  [sex, band]       ``los_days``
util_visit_rate_ge()            float64  [sex, band]       ``visit_rate_ge``
util_visit_rate_np()            float64  [sex, band]       ``visit_rate_np``
util_act_rate_physio()          float64  [sex, band]       ``act_rate_physio``
util_act_rate_inject()          float64  [sex, band]       ``act_rate_inject``
util_act_rate_mri()             float64  [sex, band]       ``act_rate_mri``
sev_count()                     int64    [stream]          *severity_table.csv*
sev_cost()                      float64  [stream, point]   ``cost``, NaN past a count
sev_prob()                      float64  [stream, point]   ``prob``, NaN past a count
shape_count()                   int      scalar            *claim_shape_table.csv*
shape_share()                   float64  [bucket]          ``share``
shape_amount()                  float64  [bucket]          ``claim_amount``
shape_mean()                    float    scalar            *claim_shape_table.csv*
oop_ceiling_array()             float64  [decile]          *oop_ceiling_table.csv*'s
                                                           ``ceiling``
==============================  =======  ================  =================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Medical_KR_SEC.Projection`. The compiler types an array cell as a memoryview only
once it has seen that every use of it, in either Space, is an element read: one ``len()``,
slice, loop over it or numpy call on it anywhere, and the cell compiles as a Python object.
So an array derived here reads the table's column, never another cell's array, and a width
comes from a table or a count cell.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53``
in size, when :func:`point_id` is first read, as a refusal reads it; and a duration, an
issue age or a decile that is not a whole number below ``2**53`` in size, by
:func:`model_point_table` itself, which numpy would otherwise cast to the least int64
without a word, and whose fraction :mod:`~.Medical_KR_S`'s ``int`` cuts off. The one
padded array, the severity table's, pads what no file holds with NaN, and its readers read
to each stream's count alone.

.. rubric:: Every one of these files is a [std] construction, and that is a finding

As in :mod:`~.Medical_KR_S`: 보험개발원 (Korea Insurance Development Institute) is the
statutory 보험요율 산출기관 under 보험업법 제176조, and the 장기손해보험 참조순보험요율 it
publishes does not cover 실손의료보험; the 산출방법서, where an insurer's 예정위험률 and
예정사업비율 live, is a 기초서류 filed under 보험업법 제5조제3호 and 제127조 and not
published. There is therefore **no public Korean indemnity-medical morbidity or severity
basis at all**, and every table here is anchored on the aggregate experience the supervisor
does publish; :mod:`~.Medical_KR_S`'s ``Data`` docstring gives each construction. The one
transcription is ``oop_ceiling_table.csv``, the 2026 본인부담상한제 scale. To swap in a
company basis, replace the CSVs with same-schema files, or point the ``*_file`` References
at different names, and clear the cache; the change reaches :mod:`~.Medical_KR_S` too,
which reads the same files.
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

    Indexed by ``point_id``.  Twelve columns are the in-force interface: ``policy_count``
    and ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``, and the ten of a point's opening state, each the
    :mod:`~.Medical_KR_S` value of the policy year in force entering the valuation month,
    the year of policy month ``duration_mth - 1``: its two 기준보험료 (``prem_ge_base_init``
    and ``prem_np_base_init``), its five 요율 상대도 band shares (``band_share_1_init`` to
    ``band_share_5_init``), its 무사고 share (``noclaim_share_init``), and, where read, the
    rated 비급여 claim of a year that closed at the valuation date
    (``claims_np_rated_init``) and the office premium of a year under way
    (``prem_gross_mth_init``).  The rest are :mod:`~.Medical_KR_S`'s, but ``pols_if_init``,
    which ``policy_count`` replaces, and ``row_kind``, ``source_policy_id``,
    ``source_mth`` and ``source_refs``, which record where the generator took each shipped
    row from and which no formula reads.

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
       months (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the review of
       M12*);
    6. each of ``np_rider``, ``three_np``, ``nhi_covered``, ``reld_on`` and ``noclaim_on``
       is 0 or 1.  :mod:`~.Medical_KR_S` reads each with ``bool(int(...))``, which raises
       an unnamed ``ValueError`` at a blank, reads 0.5 as off and 2 as on;
    7. ``sex`` is M or F;
    8. ``issue_age`` and ``oop_decile`` are whole numbers, below ``2**53`` in size:
       :mod:`~.Medical_KR_S` reads each with ``int``, which truncates 40.9 to 40;
    9. ``oop_decile`` is from 1 to 10, the deciles of the 본인부담상한제 [R10];
    10. ``premium``, the first-year office premium, is a number above 0;
    11. ``np_share``, the rider's share of it, is a number above 0 and below 1 on a point
        holding the rider, ``np_rider`` 1, and 0 on one without: at 0 with the rider its
        premium would be nothing, and without it the share would take the main contract's
        premium away (KRLIB-SEC-PLAN.md §6.4, *Caches and bounds*);
    12. ``annual_limit`` is a number above 0, at most 50,000,000 won, and ``visit_cap`` one
        above 0, at most 200,000 won, the ceilings of the 표준약관 [S1 제5조];
    13. ``clinic_share`` and ``suspend_rate`` are numbers from 0 to 1, a share and an
        annual rate, which past 1 :mod:`~.Medical_KR_S` projects as a complex count;
    14. ``trend_mult`` is a finite number and ``util_mult`` a number, zero or more, a
        multiplier on frequencies;
    15. a policy not yet in force, ``duration_mth`` 0 or less, holds no opening state:
        each of the ten columns is blank, the policy having no year in force;
    16. on a point in force, ``prem_ge_base_init`` is a number above 0, and
        ``prem_np_base_init`` a number above 0 on a point holding the rider and 0 on one
        without, as :mod:`~.Medical_KR_S` holds it;
    17. on a point in force, each ``band_share_b_init`` is a number from 0 to 1, and the
        five sum to 1 within ``band_share_tol``, a partition of the contracts; in the first
        policy year, ``duration_mth`` 12 or less, they are 0, 1, 0, 0 and 0, every contract
        at 2단계; and past it, on a point without the rider, whose rated 비급여 claim is 0
        in every year, bands 2 to 5 are 0, every contract at 1단계, band 1 then 1 within
        the tolerance: each as :mod:`~.Medical_KR_S` holds them.  The tolerance itself is
        refused unless a finite number, at which no sum could fail the rule or every sum
        would, before the sums are compared (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md
        §4);
    18. on a point in force, ``noclaim_share_init`` is a number from 0 to
        ``band_share_1_init``, the product of two years' band-1 shares, and 0 where
        :mod:`~.Medical_KR_S` holds it 0: without the 무사고 할인, ``noclaim_on`` 0, and
        before the third policy year; and on a point without the rider holding the
        discount, from the third policy year, band 1's share squared, within
        ``band_share_tol``, two years at 1단계, as :mod:`~.Medical_KR_S` holds it;
    19. ``claims_np_rated_init`` is a number, zero or more, on a point in force valued on a
        policy anniversary, ``duration_mth`` above 0 and a whole number of years, whose
        renewal at ``t = 0`` draws its band mix from that claim, 0 on such a point without
        the rider; and blank on every other point, which no formula reads it on;
    20. ``prem_gross_mth_init`` is a number above 0 on a point in force valued in the
        middle of a policy year, ``duration_mth`` above 0 and not a whole number of years,
        whose office premium was fixed at the renewal that opened the year; and blank on
        every other point, whose year at ``t = 0``, if any, is priced at the valuation
        date's References.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    state = ("prem_ge_base_init", "prem_np_base_init", "band_share_1_init",
             "band_share_2_init", "band_share_3_init", "band_share_4_init",
             "band_share_5_init", "noclaim_share_init", "claims_np_rated_init",
             "prem_gross_mth_init")
    read = ("point_id", "policy_count", "duration_mth", *state, "sex", "issue_age",
            "premium", "np_share", "np_rider", "three_np", "annual_limit", "visit_cap",
            "oop_decile", "clinic_share", "nhi_covered", "trend_mult", "util_mult",
            "reld_on", "noclaim_on", "suspend_rate")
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
    for column in ("np_rider", "three_np", "nhi_covered", "reld_on", "noclaim_on"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v == 0) | (v == 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or 1; it is not at point_id "
                             f"{bad}")
    bad = table.index[~table["sex"].isin(("M", "F"))].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not at point_id {bad}")
    for column in ("issue_age", "oop_decile"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~(v % 1 == 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not at "
                             f"point_id {bad}")
        bad = table.index[~(v.abs() < 2.0 ** 53)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not at "
                             f"point_id {bad}")
    decile = pd.to_numeric(table["oop_decile"], errors="coerce")     # noqa: F821
    bad = table.index[~((decile >= 1) & (decile <= 10))].tolist()
    if bad:
        raise ValueError(f"{name}: oop_decile must be from 1 to 10; it is not at point_id "
                         f"{bad}")
    v = pd.to_numeric(table["premium"], errors="coerce")             # noqa: F821
    bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: premium must be a number above 0; it is not at "
                         f"point_id {bad}")
    rider = pd.to_numeric(table["np_rider"], errors="coerce") == 1   # noqa: F821
    share = pd.to_numeric(table["np_share"], errors="coerce")        # noqa: F821
    bad = table.index[rider & ~((share > 0) & (share < 1))].tolist()
    if bad:
        raise ValueError(f"{name}: np_share must be a number above 0 and below 1 on a "
                         f"point holding the rider; it is not at point_id {bad}")
    bad = table.index[~rider & ~(share == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: np_share must be 0 on a point without the rider; it is "
                         f"not at point_id {bad}")
    for column, ceiling in (("annual_limit", 50000000), ("visit_cap", 200000)):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v > 0) & (v <= ceiling))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number above 0, at most "
                             f"{ceiling:,} won; it is not at point_id {bad}")
    for column in ("clinic_share", "suspend_rate"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
    v = pd.to_numeric(table["trend_mult"], errors="coerce")          # noqa: F821
    bad = table.index[~((v > -float("inf")) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: trend_mult must be a finite number; it is not at "
                         f"point_id {bad}")
    v = pd.to_numeric(table["util_mult"], errors="coerce")           # noqa: F821
    bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: util_mult must be a number, zero or more; it is not "
                         f"at point_id {bad}")
    in_force = months > 0
    bad = table.index[~in_force & table[list(state)].notna().any(axis=1)].tolist()
    if bad:
        raise ValueError(f"{name}: the opening state must be blank on a policy not yet in "
                         f"force, duration_mth 0 or less; it is not at point_id {bad}")
    ge = pd.to_numeric(table["prem_ge_base_init"], errors="coerce")  # noqa: F821
    bad = table.index[in_force & ~((ge > 0) & (ge < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_ge_base_init must be a number above 0 on a point "
                         f"in force; it is not at point_id {bad}")
    rider_base = pd.to_numeric(table["prem_np_base_init"], errors="coerce")  # noqa: F821
    bad = table.index[in_force & rider & ~((rider_base > 0)
                                           & (rider_base < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_np_base_init must be a number above 0 on a point "
                         f"in force holding the rider; it is not at point_id {bad}")
    bad = table.index[in_force & ~rider & ~(rider_base == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: prem_np_base_init must be 0 on a point in force "
                         f"without the rider; it is not at point_id {bad}")
    bands = pd.DataFrame({b: pd.to_numeric(table[f"band_share_{b}_init"],  # noqa: F821
                                            errors="coerce")
                          for b in range(1, 6)})
    bad = table.index[in_force & ~((bands >= 0) & (bands <= 1)).all(axis=1)].tolist()
    if bad:
        raise ValueError(f"{name}: each band_share_b_init must be a number from 0 to 1 on "
                         f"a point in force; it is not at point_id {bad}")
    if not band_share_tol - band_share_tol == 0.0:                   # noqa: F821
        raise ValueError(f"band_share_tol must be a finite number, not "
                         f"{float(band_share_tol)}")                 # noqa: F821
    total = bands[1] + bands[2] + bands[3] + bands[4] + bands[5]
    bad = table.index[in_force & ~((total - 1.0).abs() <= band_share_tol)].tolist()  # noqa: F821
    if bad:
        raise ValueError(f"{name}: the five band_share_b_init must sum to 1 within "
                         f"band_share_tol, {float(band_share_tol)!r}, on a point in force; "
                         f"they do not at point_id {bad}")       # noqa: F821
    first = in_force & (months <= 12)
    year_one = ((bands[1] == 0) & (bands[2] == 1) & (bands[3] == 0) & (bands[4] == 0)
                & (bands[5] == 0))
    bad = table.index[first & ~year_one].tolist()
    if bad:
        raise ValueError(f"{name}: the band shares must be 0, 1, 0, 0 and 0, every "
                         f"contract at 2단계, in the first policy year; they are not at "
                         f"point_id {bad}")
    upper = (bands[2] == 0) & (bands[3] == 0) & (bands[4] == 0) & (bands[5] == 0)
    bad = table.index[in_force & ~rider & (months > 12) & ~upper].tolist()
    if bad:
        raise ValueError(f"{name}: band_share_2_init to band_share_5_init must be 0 on a "
                         f"point without the rider past its first policy year, whose rated "
                         f"claim is 0, every contract at 1단계; they are not at point_id "
                         f"{bad}")
    noclaim = pd.to_numeric(table["noclaim_share_init"], errors="coerce")  # noqa: F821
    bad = table.index[in_force & ~((noclaim >= 0) & (noclaim <= bands[1]))].tolist()
    if bad:
        raise ValueError(f"{name}: noclaim_share_init must be a number from 0 to "
                         f"band_share_1_init on a point in force; it is not at point_id "
                         f"{bad}")
    year = (months - 1) // 12 + 1
    held_off = (pd.to_numeric(table["noclaim_on"], errors="coerce") == 0) | (year < 3)  # noqa: F821
    bad = table.index[in_force & held_off & ~(noclaim == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: noclaim_share_init must be 0 without the noclaim "
                         f"discount and before the third policy year; it is not at "
                         f"point_id {bad}")
    off_square = ~((noclaim - bands[1] * bands[1]).abs() <= band_share_tol)  # noqa: F821
    bad = table.index[in_force & ~rider & ~held_off & off_square].tolist()
    if bad:
        raise ValueError(f"{name}: noclaim_share_init must be band_share_1_init squared, "
                         f"within band_share_tol, {float(band_share_tol)!r}, on a point "  # noqa: F821
                         f"without the rider holding the noclaim discount from the third "
                         f"policy year, two years at 1단계; it is not at point_id {bad}")
    anniversary = in_force & (months % 12 == 0)
    rated = pd.to_numeric(table["claims_np_rated_init"], errors="coerce")  # noqa: F821
    bad = table.index[anniversary & ~((rated >= 0) & (rated < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: claims_np_rated_init must be a number, zero or more, on "
                         f"a point in force valued on a policy anniversary; it is not at "
                         f"point_id {bad}")
    bad = table.index[anniversary & ~rider & ~(rated == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: claims_np_rated_init must be 0 on a point without the "
                         f"rider; it is not at point_id {bad}")
    bad = table.index[~anniversary & table["claims_np_rated_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: claims_np_rated_init must be blank where no year closed "
                         f"at the valuation date, the only one whose claim a renewal at "
                         f"t = 0 reads; it is not at point_id {bad}")
    mid_year = in_force & (months % 12 != 0)
    gross = pd.to_numeric(table["prem_gross_mth_init"], errors="coerce")  # noqa: F821
    bad = table.index[mid_year & ~((gross > 0) & (gross < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_gross_mth_init must be a number above 0 on a point "
                         f"in force valued in the middle of a policy year; it is not at "
                         f"point_id {bad}")
    bad = table.index[~mid_year & table["prem_gross_mth_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: prem_gross_mth_init must be blank where no policy year "
                         f"under way began before the valuation month, whose premium is "
                         f"priced at the valuation date; it is not at point_id {bad}")
    return table


def mort_table():
    """The **[std]** mortality construction by sex and age, from *mort_table.csv*.

    :mod:`~.Medical_KR_S`'s reader, unchanged; :func:`mort_age_first` checks the table.
    Not a copy of 제10회 경험생명표, which 보험개발원 does not publish in full: a Makeham
    construction fitted to the four summary statistics 국가데이터처 does publish.  Read as
    an annual rate of mortality at 만나이 ``age``.  On this product death is a liability
    *release*, so the usual direction of prudence is inverted.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate`` asks it, and :func:`mort_age_last`, before it reads the
    table, so a table it cannot read is refused before any value of it is.  The rules,
    each over the whole table, the first that fails raising ``ValueError`` and naming the
    lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53`` in
       size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age, none
       below 0: the projection reads a rate at each attained age a policy reaches, and
       holds the last age's rate past it.  Every fault is named in one message: an age
       below 0 and an age a sex repeats each with its lines, and each span of ages a sex
       lacks, found from the ages it holds, so that a stray age far past the others is
       named at once;
    4. each ``mort_rate`` is a number from 0 to 1, a probability: past 1
       :mod:`~.Medical_KR_S`'s monthly rate ``1 - (1 - q)^(1/12)`` has no real value, and
       its counts go complex with every check passing (KRLIB-SEC-PLAN.md §6.4, *Caps*).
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
    :func:`mort_age_first` has checked the table.  ``Projection.mort_rate`` holds the rate
    there past it, as :mod:`~.Medical_KR_S` does."""
    mort_age_first()
    ages = pd.to_numeric(mort_table().reset_index()["age"], errors="coerce")  # noqa: F821
    return int(ages.max())


def lapse_table():
    """The **[std]** annual lapse rates by policy year, from *lapse_table.csv*.

    :mod:`~.Medical_KR_S`'s reader, unchanged; :func:`lapse_last_year` checks the table.
    Policy years beyond the last row take that row.  Non-payment lapse only: the
    policyholder's separate right to decline the annual renewal is a different decrement
    and carries its own rate, ``Projection.renewal_decline_rate``.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="policy_year")     # noqa: F821


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate`` asks it before it reads the table, where
    :mod:`~.Medical_KR_S` read ``tbl.index.max()`` in every call, so a table it cannot read
    is refused before any rate of it is.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``policy_year`` is a whole number, read by its value, below ``2**53`` in size;
    2. the policy years run from 1 to the table's last, one row a year: every policy year
       of a frame up to the last reads its own row, and a gap would read as pandas'
       ``KeyError`` only where a projection reached it.  Every fault is named in one
       message: a year below 1 or repeated with its lines, and each span the table lacks;
    3. each ``lapse_rate`` is a number from 0 to 1, a probability: past 1 the monthly rate
       has no real value, which :mod:`~.Medical_KR_S` projects as a complex count.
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
        faults.append(f"policy_year {y}, below 1, is on lines "
                      f"{lines[(years == y).to_numpy()].tolist()}")
    kept = years[years >= 1]
    for y in sorted(set(kept[kept.duplicated()])):
        faults.append(f"policy_year {y} repeats on lines "
                      f"{lines[(years == y).to_numpy()].tolist()}")
    last = int(kept.max()) if not kept.empty else 0
    expected = 1
    for y in sorted(set(kept.tolist())):
        if y > expected:
            faults.append(f"no line holds "
                          + (f"policy years {expected} to {y - 1}" if y - 1 > expected
                             else f"policy year {expected}"))
        expected = y + 1
    if kept.empty:
        faults.append("no line holds policy year 1")
    if faults:
        raise ValueError(f"{name}: the policy years must run from 1 to {last}, the "
                         f"table's last, one row a year; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return last


def utilisation_table():
    """The **[std]** annual claim frequencies by sex and age band, from
    *utilisation_table.csv*.

    :mod:`~.Medical_KR_S`'s reader, unchanged; :func:`util_band_last` checks the table.
    Indexed by ``sex`` and ``age_start``, the lower edge of the five-year band.  The
    columns are the frequencies of events giving rise to a **paid** claim, per policy per
    year, averaged over a population most of which claims nothing: ``adm_rate``,
    ``visit_rate_ge``, ``visit_rate_np``, ``act_rate_physio``, ``act_rate_inject`` and
    ``act_rate_mri``, plus ``los_days``, the mean length of stay the 상급병실료
    daily-average cap is applied against.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / utilisation_table_file,                        # noqa: F821
        index_col=["sex", "age_start"])


def util_band_last():
    """The lower edge of the utilisation table's last five-year band, the table checked
    first.

    ``Projection.util_band`` asks it, where :mod:`~.Medical_KR_S` read the index's largest
    ``age_start`` in every call, so a table it cannot read is refused before any value of
    it is.  The rules, the first that fails raising ``ValueError`` and naming the lines,
    the header line 1:

    1. each ``sex`` is M or F, the codes the model point table holds;
    2. each ``age_start`` is a whole number, read by its value, below ``2**53`` in size;
    3. each sex holds the bands 0, 5, 10, ... to the table's last, one row a band: a band
       is ``5 (x // 5)`` of the attained age ``x``, held at the last past it, and every band
       a frame reaches reads its own row.  Every fault is named in one message: an
       ``age_start`` that is not a band's edge, a band a sex repeats, each with its lines,
       and each span of bands a sex lacks, found from the bands it holds, in order, and
       never by counting over the table's extent, which a band far past the rest would
       stretch past any memory (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*; the
       review of M10, finding 6), as :func:`mort_age_first` finds the ages;
    4. each of the six frequencies, ``adm_rate`` to ``act_rate_mri``, and ``los_days`` is a
       number, zero or more: a count of events a year, or of days.
    """
    name = utilisation_table_file                                    # noqa: F821
    tbl = utilisation_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    starts = pd.to_numeric(tbl["age_start"], errors="coerce")        # noqa: F821
    bad = lines[(~(starts % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age_start must be a whole number; it is not on line "
                         f"{bad}")
    bad = lines[(~(starts.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age_start must be below 2**53 in size; it is not on "
                         f"line {bad}")
    starts = starts.astype("int64")
    faults = []
    off = (starts < 0) | (starts % 5 != 0)
    for a in sorted(set(starts[off])):
        faults.append(f"age_start {a}, not a band's edge 0, 5, 10, ..., is on lines "
                      f"{lines[(starts == a).to_numpy()].tolist()}")
    edges = starts[~off]
    last = int(edges.max()) if not edges.empty else 0
    for s in ("M", "F"):
        group = ((tbl["sex"] == s) & ~off).to_numpy()
        run = starts[group]
        for a in sorted(set(run[run.duplicated()])):
            faults.append(f"sex {s}, age_start {a} repeats on lines "
                          f"{lines[group & (starts == a).to_numpy()].tolist()}")
        spans, expected = [], 0
        for a in sorted(set(run.tolist())):
            if a > expected:
                spans.append([expected, a - 5])
            expected = a + 5
        if expected <= last:
            spans.append([expected, last])
        for low, high in spans:
            faults.append(f"no line holds sex {s}, "
                          + (f"age_start {low} to {high}" if high > low
                             else f"age_start {low}"))
    if faults:
        raise ValueError(f"{name}: each sex must hold the bands 0, 5, 10, ... to {last}, "
                         f"the table's last, one row a band; " + "; ".join(faults))
    for column in ("adm_rate", "los_days", "visit_rate_ge", "visit_rate_np",
                   "act_rate_physio", "act_rate_inject", "act_rate_mri"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, zero or more; it is not "
                             f"on line {bad}")
    return last


def severity_table():
    """The **[std]** discrete cost distribution per event, from *severity_table.csv*.

    :mod:`~.Medical_KR_S`'s reader, unchanged; :func:`sev_table` checks the table.
    Indexed by ``stream`` and ``point``.  Eight streams: ``ge_in`` and ``ge_out`` are the
    급여 본인부담금 per admission and per visit, ``np_in`` and ``np_room`` the 비급여 cost
    per admission excluding and comprising the 상급병실료 차액, ``np_out`` the 비급여 cost
    per visit, and ``physio``, ``inject`` and ``mri`` the per-act cost of the three
    3대비급여 classes.  The deductible is a kinked function of cost, so the shape of each
    distribution, not its mean, decides the claim.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / severity_table_file,                           # noqa: F821
        index_col=["stream", "point"])


def sev_table():
    """The severity table, indexed by ``stream`` and ``point``, checked first.

    :func:`sev_count`, :func:`sev_cost` and :func:`sev_prob` read a stream's rows of it, in
    the file's order, as :mod:`~.Medical_KR_S` reads them, and ``Projection.sev_mean``, the
    per-visit and per-act payments (``paid_clinic_visit``, ``paid_hospital_visit``,
    ``paid_np_visit``, ``paid_physio_act``, ``paid_inject_act`` and ``paid_mri_act``) and
    ``Projection.claims_np_in_pp`` read those, so a table they cannot read is refused
    before any value of it is.  The rules, each over the whole table, the first that fails
    raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``stream`` is one of the eight the projection reads, ``ge_in``, ``ge_out``,
       ``np_in``, ``np_room``, ``np_out``, ``physio``, ``inject`` and ``mri``, and each of
       the eight has a line: a stream the projection reads and the table lacks would read
       as pandas' ``KeyError``;
    2. each ``point`` is a whole number, read by its value, 1 or more, below ``2**53`` in
       size, and no stream and point appear together twice;
    3. each ``cost`` is a number, zero or more, an amount of money: a negative cost would
       pay a benefit no loss incurred (KRLIB-SEC-PLAN.md §6.4, *S's own defects met*);
    4. each ``prob`` is a number from 0 to 1, a probability;
    5. each stream's probabilities sum to 1 within ``sev_prob_tol``: a distribution summing
       to 0.95 would take 5% of every expected cost away with every check passing.  The
       tolerance itself is refused unless a finite number, before the sums are compared.
    """
    name = severity_table_file                                       # noqa: F821
    tbl = severity_table().reset_index()
    lines = tbl.index + 2
    streams = ("ge_in", "ge_out", "np_in", "np_room", "np_out", "physio", "inject", "mri")
    faults = []
    bad = lines[(~tbl["stream"].isin(streams)).to_numpy()].tolist()
    if bad:
        faults.append(f"lines {bad} name no stream")
    missing = [s for s in streams if not (tbl["stream"] == s).any()]
    if missing:
        faults.append(f"no line holds stream {missing}")
    if faults:
        raise ValueError(f"{name}: the streams must be {', '.join(streams)}, each on a "
                         f"line; " + "; ".join(faults))
    points = pd.to_numeric(tbl["point"], errors="coerce")            # noqa: F821
    bad = lines[(~((points % 1 == 0) & (points >= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: point must be a whole number, 1 or more; it is not on "
                         f"line {bad}")
    bad = lines[(~(points.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: point must be below 2**53 in size; it is not on line "
                         f"{bad}")
    keys = pd.MultiIndex.from_arrays([tbl["stream"], points.astype("int64")])  # noqa: F821
    faults = []
    for s, p in sorted(set(keys[keys.duplicated()])):
        at = ((tbl["stream"] == s) & (points == p)).to_numpy()
        faults.append(f"stream {s}, point {p} is on lines {lines[at].tolist()}")
    if faults:
        raise ValueError(f"{name}: each stream and point must have one row; "
                         + "; ".join(faults))
    cost = pd.to_numeric(tbl["cost"], errors="coerce")               # noqa: F821
    bad = lines[(~((cost >= 0) & (cost < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: cost must be a number, zero or more; it is not on line "
                         f"{bad}")
    prob = pd.to_numeric(tbl["prob"], errors="coerce")               # noqa: F821
    bad = lines[(~((prob >= 0) & (prob <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: prob must be a number from 0 to 1; it is not on line "
                         f"{bad}")
    if not sev_prob_tol - sev_prob_tol == 0.0:                       # noqa: F821
        raise ValueError(f"sev_prob_tol must be a finite number, not "
                         f"{float(sev_prob_tol)}")                   # noqa: F821
    faults = []
    for s in streams:
        at = (tbl["stream"] == s).to_numpy()
        total = sum(prob[at].tolist())
        if not abs(total - 1.0) <= sev_prob_tol:                     # noqa: F821
            faults.append(f"stream {s} sums to {total!r} on lines {lines[at].tolist()}")
    if faults:
        raise ValueError(f"{name}: each stream's prob must sum to 1 within sev_prob_tol, "
                         f"{float(sev_prob_tol)!r}; " + "; ".join(faults))  # noqa: F821
    return severity_table()


def claim_shape_table():
    """The **[std]** distribution of a policy's annual rated 비급여 claim, from
    *claim_shape_table.csv*.

    :mod:`~.Medical_KR_S`'s reader, unchanged; :func:`shape_table` checks the table.
    Indexed by ``bucket``.  ``share`` is the proportion of contracts in the bucket and
    ``claim_amount`` the representative annual rated 비급여 claim of a contract in it, in
    KRW at the anchor cell's first-year level; the model reads the amounts as multiples of
    the table's own mean and rescales them to whatever claim level it is projecting.
    Bucket 0 is the no-claim mass that becomes 1단계.  This is the table the 비급여
    할인·할증 loop runs on.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / claim_shape_file, index_col="bucket")          # noqa: F821


def shape_table():
    """The claim-shape table, indexed by ``bucket``, checked first.

    :func:`shape_count`, :func:`shape_share`, :func:`shape_amount` and :func:`shape_mean`
    read it, in the file's order, as :mod:`~.Medical_KR_S` reads it;
    ``Projection.band_share`` and ``Projection.check_claim_shape_resid`` read the first
    three, and ``Projection.shape_mean`` the last, so a table they cannot read is refused
    before any value of it is.  The rules, the first that fails raising ``ValueError`` and
    naming the lines, the header line 1:

    1. each ``bucket`` is a whole number, read by its value, below ``2**53`` in size, and
       no bucket appears twice;
    2. each ``claim_amount`` is a number, zero or more, an annual claim: a negative one
       would sit in 1단계 as no claim at all;
    3. each ``share`` is a number from 0 to 1, a share of the contracts.

    That the shares sum to 1 and the relative amounts average to 1 is
    ``Projection.check_claim_shape``'s, as in :mod:`~.Medical_KR_S`, which a table whose
    shares do not sum to 1 fails.
    """
    name = claim_shape_file                                          # noqa: F821
    tbl = claim_shape_table().reset_index()
    lines = tbl.index + 2
    buckets = pd.to_numeric(tbl["bucket"], errors="coerce")          # noqa: F821
    bad = lines[(~(buckets % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: bucket must be a whole number; it is not on line {bad}")
    bad = lines[(~(buckets.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: bucket must be below 2**53 in size; it is not on line "
                         f"{bad}")
    faults = []
    for k in sorted(set(buckets[buckets.duplicated()].astype("int64"))):
        faults.append(f"bucket {k} is on lines {lines[(buckets == k).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each bucket must have one row; " + "; ".join(faults))
    amounts = pd.to_numeric(tbl["claim_amount"], errors="coerce")    # noqa: F821
    bad = lines[(~((amounts >= 0) & (amounts < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: claim_amount must be a number, zero or more; it is not "
                         f"on line {bad}")
    shares = pd.to_numeric(tbl["share"], errors="coerce")            # noqa: F821
    bad = lines[(~((shares >= 0) & (shares <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: share must be a number from 0 to 1; it is not on line "
                         f"{bad}")
    return claim_shape_table()


def oop_ceiling_table():
    """The 본인부담상한제 annual ceiling by NHI-contribution decile, from
    *oop_ceiling_table.csv*.

    :mod:`~.Medical_KR_S`'s reader, unchanged; :func:`oop_ceilings` checks the table.
    Indexed by ``decile``, 1 to 10, on the 2026 scale.  The NHIS refunds a member's annual
    본인일부부담금 above this amount, and the 표준약관 excludes anything so refundable from
    cover outright, so this is the level at which the 급여 half of the insured loss stops
    accruing.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / oop_ceiling_file, index_col="decile")          # noqa: F821


def oop_ceilings():
    """The 본인부담상한제 table, indexed by ``decile``, checked first.

    ``Projection.oop_ceiling`` reads the point's decile of it, so a table it cannot read is
    refused before any value of it is.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``decile`` is a whole number, read by its value, below ``2**53`` in size;
    2. the deciles are 1 to 10, one row each, the deciles a model point may hold: every
       fault is named in one message, a decile outside them or repeated with its lines, and
       each the table lacks;
    3. each ``ceiling`` is a number above 0, an annual amount of money: a negative ceiling
       would truncate the 급여 claim below nothing with every check passing
       (KRLIB-SEC-PLAN.md §6.4, *S's own defects met*).
    """
    name = oop_ceiling_file                                          # noqa: F821
    tbl = oop_ceiling_table().reset_index()
    lines = tbl.index + 2
    deciles = pd.to_numeric(tbl["decile"], errors="coerce")          # noqa: F821
    bad = lines[(~(deciles % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: decile must be a whole number; it is not on line {bad}")
    bad = lines[(~(deciles.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: decile must be below 2**53 in size; it is not on line "
                         f"{bad}")
    deciles = deciles.astype("int64")
    faults = []
    for k in sorted(set(deciles[(deciles < 1) | (deciles > 10)])):
        faults.append(f"decile {k}, outside 1 to 10, is on lines "
                      f"{lines[(deciles == k).to_numpy()].tolist()}")
    for k in range(1, 11):
        at = (deciles == k).to_numpy()
        if at.sum() > 1:
            faults.append(f"decile {k} repeats on lines {lines[at].tolist()}")
        if at.sum() == 0:
            faults.append(f"no line holds decile {k}")
    if faults:
        raise ValueError(f"{name}: the deciles must be 1 to 10, one row each; "
                         + "; ".join(faults))
    ceilings = pd.to_numeric(tbl["ceiling"], errors="coerce")        # noqa: F821
    bad = lines[(~((ceilings > 0) & (ceilings < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: ceiling must be a number above 0; it is not on line "
                         f"{bad}")
    return oop_ceiling_table()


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
    """The row of the mortality table and of the utilisation arrays each model point's sex
    selects: int64 [point], 0 for M and 1 for F.

    The key :mod:`~.Medical_KR_S` reads *mort_table.csv* and *utilisation_table.csv* by,
    numbered as :func:`mort_table_array` and the utilisation arrays number the two sexes.
    :func:`model_point_table` has refused any other sex, and :func:`mort_age_first` and
    :func:`util_band_last` a table that lacks an age or a band of either.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def issue_age():
    """The 가입나이 of every model point, on a 만나이 basis: int64 [point].

    Read as :mod:`~.Medical_KR_S` reads it, ``int`` of the number; :func:`model_point_table`
    has refused one that is not a whole number below ``2**53`` in size, so none is cut.
    """
    ages = pd.to_numeric(model_point_table()["issue_age"])           # noqa: F821
    return ages.to_numpy(dtype="int64")


def premium():
    """The first-year monthly office premium of every model point, KRW: float64 [point]."""
    return pd.to_numeric(model_point_table()["premium"]).to_numpy(   # noqa: F821
        dtype="float64")


def np_share():
    """The 비급여 특약's share of every model point's first-year premium: float64 [point]."""
    return pd.to_numeric(model_point_table()["np_share"]).to_numpy(  # noqa: F821
        dtype="float64")


def np_rider():
    """Whether each model point holds the 비급여 특약: int64 [point], 1 or 0.

    The number :func:`model_point_table` has held to 0 or 1, as an int: ``bool`` of it is
    :mod:`~.Medical_KR_S`'s reading of the column, ``bool(int(...))``.
    """
    flags = pd.to_numeric(model_point_table()["np_rider"])           # noqa: F821
    return flags.to_numpy(dtype="int64")


def three_np():
    """Whether each model point holds 3대비급여형: int64 [point], 1 or 0, read as
    :func:`np_rider` is."""
    flags = pd.to_numeric(model_point_table()["three_np"])           # noqa: F821
    return flags.to_numpy(dtype="int64")


def annual_limit():
    """The 연간 보험가입금액 per 보장종목 of every model point, KRW: float64 [point]."""
    return pd.to_numeric(model_point_table()["annual_limit"]).to_numpy(  # noqa: F821
        dtype="float64")


def visit_cap():
    """The 통원 1회당 한도 of every model point, KRW: float64 [point]."""
    return pd.to_numeric(model_point_table()["visit_cap"]).to_numpy(  # noqa: F821
        dtype="float64")


def oop_decile():
    """The NHI-contribution decile of every model point, 1 to 10: int64 [point].

    Read as :mod:`~.Medical_KR_S` reads it, ``int`` of the number; :func:`model_point_table`
    has refused one that is not a whole number from 1 to 10.
    """
    deciles = pd.to_numeric(model_point_table()["oop_decile"])       # noqa: F821
    return deciles.to_numpy(dtype="int64")


def clinic_share():
    """The share of 급여 통원 visits at the clinic tier of every model point: float64
    [point]."""
    return pd.to_numeric(model_point_table()["clinic_share"]).to_numpy(  # noqa: F821
        dtype="float64")


def nhi_covered():
    """Whether each model point's insured is inside 국민건강보험: int64 [point], 1 or 0,
    read as :func:`np_rider` is."""
    flags = pd.to_numeric(model_point_table()["nhi_covered"])        # noqa: F821
    return flags.to_numpy(dtype="int64")


def trend_mult():
    """The multiplier on the cost trend of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["trend_mult"]).to_numpy(  # noqa: F821
        dtype="float64")


def util_mult():
    """The multiplier on the claim frequencies of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["util_mult"]).to_numpy(  # noqa: F821
        dtype="float64")


def reld_on():
    """Whether each model point elects the 요율 상대도: int64 [point], 1 or 0, read as
    :func:`np_rider` is."""
    flags = pd.to_numeric(model_point_table()["reld_on"])            # noqa: F821
    return flags.to_numpy(dtype="int64")


def noclaim_on():
    """Whether each model point elects the 무사고 할인: int64 [point], 1 or 0, read as
    :func:`np_rider` is."""
    flags = pd.to_numeric(model_point_table()["noclaim_on"])         # noqa: F821
    return flags.to_numpy(dtype="int64")


def suspend_rate():
    """The annual 개인실손 중지 decrement of every model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["suspend_rate"]).to_numpy(  # noqa: F821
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
    so a duration written as ``65.0`` is the int 65.
    """
    months = pd.to_numeric(model_point_table()["duration_mth"])      # noqa: F821
    return months.to_numpy(dtype="int64")


def prem_ge_base_init():
    """The 급여 기준보험료 a month of the policy year in force entering the valuation month,
    KRW: float64 [point], 0.0 where the column is blank.

    History, present exactly on a point in force, which :func:`model_point_table` holds,
    and blank on a point not yet in force, whose recursions open at issue: no formula reads
    the 0.0 of a blank, ``Projection.policy_year_init`` being 0 on such a point, so that no
    year reads the opening state (USLIB-SEC-PLAN.md R8).
    """
    base = pd.to_numeric(model_point_table()["prem_ge_base_init"])   # noqa: F821
    return base.fillna(0.0).to_numpy(dtype="float64")


def prem_np_base_init():
    """The 비급여 특약 기준보험료 a month of the policy year in force entering the valuation
    month, KRW: float64 [point], 0.0 where the column is blank, read as
    :func:`prem_ge_base_init` is."""
    base = pd.to_numeric(model_point_table()["prem_np_base_init"])   # noqa: F821
    return base.fillna(0.0).to_numpy(dtype="float64")


def band_share_1_init():
    """The share of the contracts in 1단계 in the policy year in force entering the
    valuation month: float64 [point], 0.0 where the column is blank, read as
    :func:`prem_ge_base_init` is."""
    share = pd.to_numeric(model_point_table()["band_share_1_init"])  # noqa: F821
    return share.fillna(0.0).to_numpy(dtype="float64")


def band_share_2_init():
    """The share in 2단계, as :func:`band_share_1_init` is: float64 [point]."""
    share = pd.to_numeric(model_point_table()["band_share_2_init"])  # noqa: F821
    return share.fillna(0.0).to_numpy(dtype="float64")


def band_share_3_init():
    """The share in 3단계, as :func:`band_share_1_init` is: float64 [point]."""
    share = pd.to_numeric(model_point_table()["band_share_3_init"])  # noqa: F821
    return share.fillna(0.0).to_numpy(dtype="float64")


def band_share_4_init():
    """The share in 4단계, as :func:`band_share_1_init` is: float64 [point]."""
    share = pd.to_numeric(model_point_table()["band_share_4_init"])  # noqa: F821
    return share.fillna(0.0).to_numpy(dtype="float64")


def band_share_5_init():
    """The share in 5단계, as :func:`band_share_1_init` is: float64 [point]."""
    share = pd.to_numeric(model_point_table()["band_share_5_init"])  # noqa: F821
    return share.fillna(0.0).to_numpy(dtype="float64")


def noclaim_share_init():
    """The share of the contracts on the 무사고 할인 in the policy year in force entering the
    valuation month: float64 [point], 0.0 where the column is blank, read as
    :func:`prem_ge_base_init` is."""
    share = pd.to_numeric(model_point_table()["noclaim_share_init"])  # noqa: F821
    return share.fillna(0.0).to_numpy(dtype="float64")


def claims_np_rated_init():
    """The rated 비급여 claim per policy of the policy year that closed at the valuation
    date, KRW: float64 [point], 0.0 where the column is blank.

    History, present exactly on a point in force valued on an anniversary, which
    :func:`model_point_table` holds; :func:`has_claims_np_rated_init` is the flag beside
    it, which ``Projection.claims_np_rated_pp`` asks first, so that no NaN reaches a
    formula and the 0.0 of a blank is never read.
    """
    rated = pd.to_numeric(model_point_table()["claims_np_rated_init"])  # noqa: F821
    return rated.fillna(0.0).to_numpy(dtype="float64")


def has_claims_np_rated_init():
    """1 where a model point carries the rated claim of the year that closed at the
    valuation date, 0 where the column is blank: int64 [point].

    The flag of :func:`claims_np_rated_init`, which :func:`model_point_table` holds present
    exactly on a point in force valued on a policy anniversary.
    """
    given = model_point_table()["claims_np_rated_init"].notna()
    return given.to_numpy(dtype="int64")


def prem_gross_mth_init():
    """The office premium a month of the policy year under way at the valuation date, KRW:
    float64 [point], 0.0 where the column is blank.

    History, present exactly on a point in force valued in the middle of a policy year,
    which :func:`model_point_table` holds; :func:`has_prem_gross_mth_init` is the flag
    beside it, which ``Projection.prem_gross_held`` asks first, so that no NaN reaches a
    formula and the 0.0 of a blank is never read.
    """
    gross = pd.to_numeric(model_point_table()["prem_gross_mth_init"])  # noqa: F821
    return gross.fillna(0.0).to_numpy(dtype="float64")


def has_prem_gross_mth_init():
    """1 where a model point carries the office premium of the year under way, 0 where the
    column is blank: int64 [point].

    The flag of :func:`prem_gross_mth_init`, which :func:`model_point_table` holds present
    exactly on a point in force valued in the middle of a policy year.
    """
    given = model_point_table()["prem_gross_mth_init"].notna()
    return given.to_numpy(dtype="int64")


def mort_table_array():
    """The mortality rates by sex and attained 만나이, from *mort_table.csv*: float64
    [sex, age].

    Row ``s`` is a sex, M 0 and F 1, as :func:`sex_code` numbers each point's, and column
    ``a - first`` the attained age ``a``, ``first`` being :func:`mort_age_first`, 0 as
    shipped: the table's ages alone, from the first to :func:`mort_age_last`, 111 wide as
    shipped.  ``basiclife.BasicTerm_SC``'s ``mort_table_array`` pads its table from age 0,
    so that the index is the age; padded so, a table moved whole to far ages, which every
    frame refuses by name, would be as wide as its last age when this cell is asked alone,
    16 TiB at ``2**40`` (KRLIB-SEC-PLAN.md §4, *Decided at M2*, after JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M8*).  ``Projection.mort_rate`` reads it at the age less the
    first, refusing an age below the first before it reads, naming the point, and holding
    an age past the last at the last.  Asks :func:`mort_age_first` first, which checks the
    table: each sex runs over every age from the first to the last, one row an age, so no
    cell is padding, and each rate is a number from 0 to 1.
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
    """The annual lapse rates by policy year, from *lapse_table.csv*: float64 [policy
    year].

    Element ``y - 1`` is policy year ``y``'s rate: the table is held from its first policy
    year, 1, to its last, :func:`lapse_last_year`, 10 as shipped, which
    ``Projection.lapse_rate`` reads it at, holding a later year at the last.  Asks
    :func:`lapse_last_year` first, which checks the table: the policy years run from 1 to
    the last, one row a year, so no element is padding, and each rate is a number from 0 to
    1.
    """
    last = lapse_last_year()
    tbl = lapse_table().reset_index()
    years = pd.to_numeric(tbl["policy_year"]).to_numpy(dtype="int64")  # noqa: F821
    rates = pd.to_numeric(tbl["lapse_rate"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full(last, np.nan)                                      # noqa: F821
    for i in range(len(years)):
        out[years[i] - 1] = rates[i]
    return out


def util_adm_rate():
    """The admissions a year per policy by sex and five-year band, from
    *utilisation_table.csv*'s ``adm_rate``: float64 [sex, band].

    Row ``s`` is a sex, M 0 and F 1, and column ``a // 5`` the band whose lower edge is
    ``a``, the ``age_start`` of the table's row: held from the first band, 0, to the last,
    :func:`util_band_last`, 85 as shipped, 18 wide.  ``Projection.adm_rate`` reads it at
    ``Projection.util_band(y) // 5``, which refuses an attained age below 0 and holds one
    past the last band at the last.  Asks :func:`util_band_last` first, which checks the
    table: each sex holds every band from 0 to the last, one row a band, so no cell is
    padding, and each value is a number, zero or more.  The six other arrays below are the
    table's six other columns, read the same way.
    """
    last = util_band_last()
    tbl = utilisation_table().reset_index()
    starts = pd.to_numeric(tbl["age_start"]).to_numpy(dtype="int64")  # noqa: F821
    values = pd.to_numeric(tbl["adm_rate"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.full((2, last // 5 + 1), np.nan)                        # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), starts[i] // 5] = values[i]
    return out


def util_los_days():
    """The mean length of stay by sex and band, *utilisation_table.csv*'s ``los_days``:
    float64 [sex, band], as :func:`util_adm_rate` is."""
    last = util_band_last()
    tbl = utilisation_table().reset_index()
    starts = pd.to_numeric(tbl["age_start"]).to_numpy(dtype="int64")  # noqa: F821
    values = pd.to_numeric(tbl["los_days"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.full((2, last // 5 + 1), np.nan)                        # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), starts[i] // 5] = values[i]
    return out


def util_visit_rate_ge():
    """The 급여 통원 visits a year by sex and band, ``visit_rate_ge``: float64 [sex,
    band], as :func:`util_adm_rate` is."""
    last = util_band_last()
    tbl = utilisation_table().reset_index()
    starts = pd.to_numeric(tbl["age_start"]).to_numpy(dtype="int64")  # noqa: F821
    values = pd.to_numeric(tbl["visit_rate_ge"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.full((2, last // 5 + 1), np.nan)                        # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), starts[i] // 5] = values[i]
    return out


def util_visit_rate_np():
    """The 비급여 통원 visits a year by sex and band, ``visit_rate_np``: float64 [sex,
    band], as :func:`util_adm_rate` is."""
    last = util_band_last()
    tbl = utilisation_table().reset_index()
    starts = pd.to_numeric(tbl["age_start"]).to_numpy(dtype="int64")  # noqa: F821
    values = pd.to_numeric(tbl["visit_rate_np"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.full((2, last // 5 + 1), np.nan)                        # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), starts[i] // 5] = values[i]
    return out


def util_act_rate_physio():
    """The 도수·체외충격파·증식치료 acts a year by sex and band, ``act_rate_physio``:
    float64 [sex, band], as :func:`util_adm_rate` is."""
    last = util_band_last()
    tbl = utilisation_table().reset_index()
    starts = pd.to_numeric(tbl["age_start"]).to_numpy(dtype="int64")  # noqa: F821
    values = pd.to_numeric(tbl["act_rate_physio"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.full((2, last // 5 + 1), np.nan)                        # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), starts[i] // 5] = values[i]
    return out


def util_act_rate_inject():
    """The non-covered injection acts a year by sex and band, ``act_rate_inject``:
    float64 [sex, band], as :func:`util_adm_rate` is."""
    last = util_band_last()
    tbl = utilisation_table().reset_index()
    starts = pd.to_numeric(tbl["age_start"]).to_numpy(dtype="int64")  # noqa: F821
    values = pd.to_numeric(tbl["act_rate_inject"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.full((2, last // 5 + 1), np.nan)                        # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), starts[i] // 5] = values[i]
    return out


def util_act_rate_mri():
    """The non-covered MRI acts a year by sex and band, ``act_rate_mri``: float64 [sex,
    band], as :func:`util_adm_rate` is."""
    last = util_band_last()
    tbl = utilisation_table().reset_index()
    starts = pd.to_numeric(tbl["age_start"]).to_numpy(dtype="int64")  # noqa: F821
    values = pd.to_numeric(tbl["act_rate_mri"]).to_numpy(dtype="float64")  # noqa: F821
    sexes = tbl["sex"].tolist()
    out = np.full((2, last // 5 + 1), np.nan)                        # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), starts[i] // 5] = values[i]
    return out


def sev_count():
    """The number of points of each severity stream: int64 [stream].

    Element ``s`` is the stream whose code is ``s``, ``Projection.SEV_GE_IN`` 0 to
    ``Projection.SEV_MRI`` 7, in the order :func:`sev_table`'s first rule names the eight:
    ``ge_in``, ``ge_out``, ``np_in``, ``np_room``, ``np_out``, ``physio``, ``inject`` and
    ``mri``.  Asks :func:`sev_table` first, which checks the table: each of the eight has a
    line, so each count is 1 or more, 5 at most as shipped.
    """
    tbl = sev_table().reset_index()
    streams = ("ge_in", "ge_out", "np_in", "np_room", "np_out", "physio", "inject", "mri")
    out = np.zeros(len(streams), dtype="int64")                      # noqa: F821
    for s in range(len(streams)):
        out[s] = int((tbl["stream"] == streams[s]).sum())
    return out


def sev_cost():
    """The cost of each point of each severity stream, KRW, from *severity_table.csv*'s
    ``cost``: float64 [stream, point], NaN past each stream's count.

    Row ``s`` is the stream of code ``s``, as :func:`sev_count` numbers them, and column
    ``i`` its ``i``-th line in the file's order, the order :mod:`~.Medical_KR_S` reads a
    stream's points in, ``loc[stream]``: as wide as the stream with the most points, 5 as
    shipped, each row padded with NaN past its stream's count, which no reader reads.
    ``Projection.sev_mean`` and the per-visit and per-act payments read it point by point
    to the stream's count.  Asks :func:`sev_table` first, which checks the table.
    """
    tbl = sev_table().reset_index()
    streams = ("ge_in", "ge_out", "np_in", "np_room", "np_out", "physio", "inject", "mri")
    width = 0
    for s in range(len(streams)):
        width = max(width, int((tbl["stream"] == streams[s]).sum()))
    out = np.full((len(streams), width), np.nan)                     # noqa: F821
    for s in range(len(streams)):
        costs = pd.to_numeric(                                       # noqa: F821
            tbl.loc[tbl["stream"] == streams[s], "cost"]).to_numpy(dtype="float64")
        for i in range(len(costs)):
            out[s, i] = costs[i]
    return out


def sev_prob():
    """The probability of each point of each severity stream, from *severity_table.csv*'s
    ``prob``: float64 [stream, point], NaN past each stream's count, held as
    :func:`sev_cost` is."""
    tbl = sev_table().reset_index()
    streams = ("ge_in", "ge_out", "np_in", "np_room", "np_out", "physio", "inject", "mri")
    width = 0
    for s in range(len(streams)):
        width = max(width, int((tbl["stream"] == streams[s]).sum()))
    out = np.full((len(streams), width), np.nan)                     # noqa: F821
    for s in range(len(streams)):
        probs = pd.to_numeric(                                       # noqa: F821
            tbl.loc[tbl["stream"] == streams[s], "prob"]).to_numpy(dtype="float64")
        for i in range(len(probs)):
            out[s, i] = probs[i]
    return out


def shape_count():
    """The number of buckets of the claim-shape table, an int: 10 as shipped.

    Asks :func:`shape_table` first, which checks the table.
    """
    return int(len(shape_table()))


def shape_share():
    """The share of the contracts in each bucket of the claim-shape table, in the file's
    order: float64 [bucket], *claim_shape_table.csv*'s ``share``.

    Element ``i`` is the table's ``i``-th line, the order :mod:`~.Medical_KR_S` reads the
    buckets in, ``shape_buckets()``, whatever their ids: an id is a key the file gives,
    which no array is sized by, so the buckets are held by position, and
    ``Projection.band_share`` and ``Projection.check_claim_shape_resid`` read them to
    :func:`shape_count`.  Asks :func:`shape_table` first, which checks the table.
    """
    tbl = shape_table()
    return pd.to_numeric(tbl["share"]).to_numpy(dtype="float64")    # noqa: F821


def shape_amount():
    """The representative annual rated 비급여 claim of each bucket of the claim-shape table,
    KRW, in the file's order: float64 [bucket], *claim_shape_table.csv*'s ``claim_amount``,
    held as :func:`shape_share` is."""
    tbl = shape_table()
    return pd.to_numeric(tbl["claim_amount"]).to_numpy(dtype="float64")  # noqa: F821


def shape_mean():
    """The mean annual rated 비급여 claim of the claim-shape table as tabulated, KRW: a
    float.

    :mod:`~.Medical_KR_S`'s ``shape_mean()``, ``(share x claim_amount).sum()``, pandas'
    sum, which adds in numpy's pairwise order and not left to right: the two part in the
    last bit on 658 of 2,000 random ten-bucket tables, though not on the shipped one
    (KRLIB-SEC-PLAN.md §6.4, *Sums*).  A compiled cell calls no pandas, so this computes it
    here, with :mod:`~.Medical_KR_S`'s own expression, once a model, and
    ``Projection.shape_mean`` reads it.  Asks :func:`shape_table` first, which checks the
    table.
    """
    tbl = shape_table()
    return float((tbl["share"] * tbl["claim_amount"]).sum())


def oop_ceiling_array():
    """The 본인부담상한액 by NHI-contribution decile, KRW, from *oop_ceiling_table.csv*'s
    ``ceiling``: float64 [decile].

    Element ``k - 1`` is decile ``k``'s: the table held from its first decile, 1, to its
    tenth, which :func:`oop_ceilings` checks first, one row each, so no element is padding.
    ``Projection.oop_ceiling`` reads it at the point's decile less 1, which
    :func:`model_point_table` holds to 1 to 10.
    """
    tbl = oop_ceilings().reset_index()
    deciles = pd.to_numeric(tbl["decile"]).to_numpy(dtype="int64")  # noqa: F821
    ceilings = pd.to_numeric(tbl["ceiling"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full(10, np.nan)                                        # noqa: F821
    for i in range(len(deciles)):
        out[deciles[i] - 1] = ceilings[i]
    return out


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

utilisation_table_file = "utilisation_table.csv"

severity_table_file = "severity_table.csv"

claim_shape_file = "claim_shape_table.csv"

oop_ceiling_file = "oop_ceiling_table.csv"

future_horizon_mth = 120

band_share_tol = 1e-12

sev_prob_tol = 1e-12

pd = ("Module", "pandas")

np = ("Module", "numpy")
