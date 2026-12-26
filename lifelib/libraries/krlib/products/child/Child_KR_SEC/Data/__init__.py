# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The seven input CSVs are read here, **once per model**, and referenced from
:mod:`~.Child_KR_SEC.Projection` as ``data``. :mod:`~.Child_KR_SEC.Projection` is
parameterized by ``idx``, so each ``Projection[N]`` is a separate ItemSpace with its own
cells cache; if the readers lived there, every model point would re-read every file.
Holding them in an unparameterized Space reads each file once no matter how many policies
are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/child/``, rather than data stored inside the model. The model folder therefore
holds nothing but formulas -- no ``_data/``, no IOSpec, no embedded values -- so a diff of
the model shows logic changes only. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's
IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Child_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Six of the tables are Child_KR_S's.** The mortality, incidence, basis, neonatal, lapse
and 환급률 tables are the files :mod:`~.Child_KR_S` reads, read here in place: one copy of
each table serves both models, so an edit to one reaches both.  :mod:`~.Child_KR_S`'s own
readers are kept beside the cells that check each table, and the projection reads each
table through its check, which reads the file once. The model point table, ``model_point_table_sec.csv``, is this model's
own, and sits beside :mod:`~.Child_KR_S`'s ``model_point_table.csv``, which this model
never opens. No companion: the opening state is each point's few columns.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
the Cells the projection reads it through:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        model_point_table()             model_point_table_sec.csv
mort_table_file         mort_rates()                    mort_table.csv
incidence_file          incidence_rates()               incidence_table.csv
basis_file              basis_params()                  basis_table.csv
neonatal_file           neonatal_limbs()                neonatal_table.csv
lapse_table_file        lapse_params()                  lapse_table.csv
av_table_file           av_curves()                     av_table.csv
======================  ==============================  ==========================

**The model point table is checked as it is read.** Eight of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, the
waived strand, the four once-only ledgers and the 표준해약공제액 fixed at issue.
:func:`model_point_table` refuses a table that lacks a column a formula or a check reads,
repeats a ``point_id``, holds a count, a duration or a state no policy can have, or a policy
to be issued more than ``future_horizon_mth`` months after the valuation date, 120 as
shipped: future new business is written over a stated horizon, so that no frame runs longer
than cover from issue plus that horizon. Set to 0, the Reference refuses future new business
altogether. It refuses, too, what :mod:`~.Child_KR_S` projects without a word or meets only
when a projection reaches it: a flag that is not 0 or 1, which :mod:`~.Child_KR_S`'s
``bool(int(...))`` raises at unnamed at a blank and reads as off at 0.5; a code it does not
know; an age, a term, a month or a period that is not a whole number, which ``int``
truncates; a point the contract does not issue, off the 만기 ladder or the 납입기간 menu, a
태아 point not issued at 계약나이 0, or a 면책기간 where the contract writes none; and an
amount below 0, a premium of 0 or a share outside 0 to 1 (KRLIB-SEC-PLAN.md §6.7, *S's own
defects met*). The checks run in turn, and the first that fails raises, naming the missing
column or every point that fails it.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, that name a
code no formula reads, or that leave a gap the projection would read, naming the keys. A
value that is blank, text, infinite or outside its range is refused, naming the file, the
column and its lines, whether or not a point reads it: :mod:`~.Child_KR_S` reads a blank
rate as NaN, which every flow would carry, a rate past 1 as a complex count, and a zero or
negative incidence or first-year lapse rate as a ``math.log`` domain error. The check of
each table is in the cell a projection asks before it reads the table:
:func:`mort_rates`, beside :func:`mort_age_first` and :func:`mort_age_last`, for the
mortality table;
:func:`incidence_rates` for the incidence table; :func:`basis_params` for the basis;
:func:`neonatal_limbs` for the 태아 module; :func:`lapse_params` for the lapse bases; and
:func:`av_curves` for the 환급률 progression.

**The vectors.** The readers and the checks return what the files hold, and no
:mod:`~.Child_KR_SEC.Projection` cell but ``model_point``, a reporting cell, and the label
accessors and the engine cells, which no compiled cell calls, reads them. The others read
the arrays below instead, one element at a time, a model point's attribute being the
element at its position, ``data.issue_age()[idx]``. That is what lets the model compile to
C, as ``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or
float64, which compiles to a typed memoryview, never one of bools, objects or text, and
each count, extent or scalar of the basis is an int or a float.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.Child_KR_S` reads each value: each life's sex into the row of the
mortality table it selects, M 0 and F 1, the insured's into the incidence array's row too;
the surrender-value form and the lapse basis into ``Projection``'s codes; and each flag
column into an int, ``bool`` of which is :mod:`~.Child_KR_S`'s ``bool(int(...))``. The
opening state's cap, blank on a point not yet in force, becomes a value, 0.0 where blank,
read only on a point in force (USLIB-SEC-PLAN.md R8). Each table keyed by more than a
number becomes an integer-indexed array, held from its own keys, never padded from 0 or
sized by a key the file gives (KRLIB-SEC-PLAN.md §4, *Decided at M2*, after
JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*): the eleven sums assured by point and
cover, in ``Projection``'s cover codes; the mortality table by sex and attained age, held
from its first age; the incidence by cause, sex and 만나이, its value at each whole 만나이
from 0 to 100 formed here as :mod:`~.Child_KR_S` interpolates it, the ages the projection
reads; the basis's thirteen scalars by name; the 태아 module's limbs in the file's order;
the lapse table's three rates by basis, and the log-linear curve by point and policy month
over each point's 납입기간, formed here with :mod:`~.Child_KR_S`'s expression; and each
curve of the 환급률 progression as its sorted keys and their values, beside their count:

================================  =======  ==================  ============================
Cells                             dtype    Shape               From
================================  =======  ==================  ============================
point_id()                        int64    [point]             the table's index
sex_code()                        int64    [point]             ``sex``: 0 for M, 1 for F
payer_sex_code()                  int64    [point]             ``payer_sex``: 0 for M, 1
                                                               for F
cv_form_code()                    int64    [point]             ``cv_form``: ``STD``,
                                                               ``SUSP`` or ``GRADED``
lapse_basis_code()                int64    [point]             ``lapse_basis``:
                                                               ``LOGLINEAR``,
                                                               ``DISCLOSED`` or ``FLAT``
issue_age()                       int64    [point]             ``issue_age``
foetal()                          int64    [point]             ``foetal``, 0/1
birth_month()                     int64    [point]             ``birth_month``
term_age()                        int64    [point]             ``term_age``
prem_period_years()               int64    [point]             ``prem_period_years``
payer_age()                       int64    [point]             ``payer_age``
waiting_mths()                    int64    [point]             ``waiting_mths``
reduction_mths()                  int64    [point]             ``reduction_mths``
prem_discount_mths()              int64    [point]             ``prem_discount_mths``
duration_mth()                    int64    [point]             ``duration_mth``
waiver_child()                    int64    [point]             ``waiver_child``, 0/1
waiver_payer()                    int64    [point]             ``waiver_payer``, 0/1
broad_def()                       int64    [point]             ``broad_def``, 0/1
premium_mth()                     float64  [point]             ``premium_mth``
premium_foetal_mth()              float64  [point]             ``premium_foetal_mth``
cv_floor_ratio()                  float64  [point]             ``cv_floor_ratio``
hosp_daily()                      float64  [point]             ``hosp_daily``
prem_discount_rate()              float64  [point]             ``prem_discount_rate``
mort_be_factor()                  float64  [point]             ``mort_be_factor``
policy_count()                    float64  [point]             ``policy_count``
pols_waived_init()                float64  [point]             ``pols_waived_init``
frac_open_cancer_init()           float64  [point]             ``frac_open_cancer_init``
frac_open_minor_cancer_init()     float64  [point]             ``frac_open_minor_cancer_init``
frac_open_cerebral_init()         float64  [point]             ``frac_open_cerebral_init``
frac_open_cardiac_init()          float64  [point]             ``frac_open_cardiac_init``
surr_chg_cap_pp_init()            float64  [point]             ``surr_chg_cap_pp_init``,
                                                               0.0 where blank
sum_assured()                     float64  [point, cover]      the eleven ``sa_*``, by
                                                               the cover codes
mort_age_first()                  int      scalar              *mort_table.csv*, checked
mort_age_last()                   int      scalar              *mort_table.csv*
mort_table_array()                float64  [sex, age]          *mort_table.csv*'s
                                                               ``mort_rate``
inc_rate_array()                  float64  [cause, sex, age]   *incidence_table.csv*'s
                                                               ``rate``, interpolated
disab_severity()                  float    scalar              *basis_table.csv*
disease_disab_severity()          float    scalar              *basis_table.csv*
surgery_rate_cancer()             float    scalar              *basis_table.csv*
surgery_rate_cerebral()           float    scalar              *basis_table.csv*
surgery_rate_cardiac()            float    scalar              *basis_table.csv*
liability_severity()              float    scalar              *basis_table.csv*
hosp_cap_factor()                 float    scalar              *basis_table.csv*
waiver_disab_share()              float    scalar              *basis_table.csv*
payer_disab_ratio()               float    scalar              *basis_table.csv*
leak_share()                      float    scalar              *basis_table.csv*
void_rate_ann()                   float    scalar              *basis_table.csv*
broad_def_factor()                float    scalar              *basis_table.csv*
net_prem_ratio()                  float    scalar              *basis_table.csv*
neonatal_count()                  int      scalar              *neonatal_table.csv*'s lines
neonatal_timing()                 int64    [limb]              *neonatal_table.csv*'s
                                                               ``timing``: ``BIRTH`` or
                                                               ``BLOCK``
neonatal_freq()                   float64  [limb]              *neonatal_table.csv*'s
                                                               ``freq``
neonatal_amount()                 float64  [limb]              *neonatal_table.csv*'s
                                                               ``amount``
neonatal_amount_ratio()           float64  [limb]              *neonatal_table.csv*'s
                                                               ``amount_ratio``
neonatal_units()                  float64  [limb]              *neonatal_table.csv*'s
                                                               ``units``
lapse_table_array()               float64  [basis, rate]       *lapse_table.csv*'s three
                                                               rates
lapse_curve()                     float64  [point, month]      *lapse_table.csv*'s
                                                               ``loglinear`` row and
                                                               ``prem_period_years``
av_build_count()                  int      scalar              *av_table.csv*'s ``build``
av_build_keys()                   float64  [key]               *av_table.csv*'s ``build``
                                                               ``key``
av_build_values()                 float64  [key]               *av_table.csv*'s ``build``
                                                               ``value``
av_taper_count()                  int      scalar              *av_table.csv*'s ``taper``
av_taper_keys()                   float64  [key]               *av_table.csv*'s ``taper``
                                                               ``key``
av_taper_values()                 float64  [key]               *av_table.csv*'s ``taper``
                                                               ``value``
================================  =======  ==================  ============================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Child_KR_SEC.Projection`. The compiler types an array cell as a memoryview only
once it has seen that every use of it, in either Space, is an element read: one ``len()``,
slice, loop over it or numpy call on it anywhere, and the cell compiles as a Python object.
So an array derived here reads the table's column, never another cell's array, and a width
comes from a table, a count cell, a menu's literal or the projection's ages.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53`` in
size, when :func:`point_id` is first read, as a refusal reads it; and an age, a month, a
term or a period that is not a whole number below ``2**53`` in size, by
:func:`model_point_table` itself, which numpy would otherwise cast to the least int64
without a word, and whose fraction :mod:`~.Child_KR_S`'s ``int`` cuts off.

.. rubric:: The data position for this product is the worst in the library

As in :mod:`~.Child_KR_S`: **no Korean mortality table in this library is a published
table** [REG-R33] [REG-R34], so ``mort_table.csv`` is a **[std] construction** shaped on the
통계청 완전생명표 age pattern [REG-R38] [REG-R39], used for the insured child **and** for the
계약자. Every rate in ``incidence_table.csv`` is a **[std] construction** whose provenance
cell names the authority its shape rests on [REG-R40] [REG-R61] [REG-R41], save the one
published 적용위험률 of the basic contract [S1]. ``basis_table.csv`` carries the scalar
[std] parameters, ``neonatal_table.csv`` the 태아 module's nine limbs, ``lapse_table.csv``
three bases [REG-R27] [S1], and ``av_table.csv`` the published 표준형 환급률 progression
[S2] and its terminal taper. **This model is a mechanics demonstration, not a pricing or
reserving result.** To swap in a company basis, replace the CSVs with same-schema files, or
point the ``*_file`` References at different names, and clear the cache; the change
reaches :mod:`~.Child_KR_S` too, which reads the same files.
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

    Indexed by ``point_id``.  Eight columns are the in-force interface: ``policy_count``,
    the paying strand in force at the valuation date or the count issued, and
    ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``; and the opening state, each :mod:`~.Child_KR_S`'s state
    entering the valuation month: ``pols_waived_init``, the waived strand, a count;
    ``frac_open_cancer_init``, ``frac_open_minor_cancer_init``, ``frac_open_cerebral_init``
    and ``frac_open_cardiac_init``, the four once-only ledgers, each a share of the policies
    in force; and ``surr_chg_cap_pp_init``, the 표준해약공제액 fixed at issue.  The rest are
    :mod:`~.Child_KR_S`'s, but ``pols_if_init``, which ``policy_count`` replaces, and
    ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs``, which record
    where the generator took each shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` among them;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for a
       policy in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no policy is issued more than ``future_horizon_mth`` months after the valuation date,
       so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes no
       future new business, and the message says so; a negative horizon is itself refused,
       and so is one that is not a finite number, at which no comparison would hold, or the
       message's ``int()`` raise, and one that is not a whole number of months, which a
       compiled model would truncate as it is set (KRLIB-SEC-PLAN.md §4, after
       JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*);
    6. ``foetal``, ``waiver_child``, ``waiver_payer`` and ``broad_def`` are each 0 or 1,
       read by value, where :mod:`~.Child_KR_S`'s ``bool(int(...))`` raised unnamed at a
       blank or a text and read 0.5 as off;
    7. ``policy_id`` is text, which :mod:`~.Child_KR_S` reads with ``str``, so that a number
       would be its digits and a blank the label ``nan``; ``sex`` and ``payer_sex`` are M or
       F, ``cv_form`` std, susp or graded, and ``lapse_basis`` loglinear, disclosed or flat,
       the three :mod:`~.Child_KR_S`'s lapse curve knows;
    8. ``issue_age``, ``birth_month``, ``term_age``, ``prem_period_years``, ``payer_age``,
       ``waiting_mths``, ``reduction_mths`` and ``prem_discount_mths`` are whole numbers,
       below ``2**53`` in size, which :mod:`~.Child_KR_S` reads with ``int``, so that 40.5
       would be 40; and then ``issue_age`` is 0 or more, the 계약나이 of a 태아 point [S8
       제60조] the youngest, so that no frame runs past the 만기 ladder's top from issue at
       0, the contract's longest cover, whatever ``Projection.issue_age_min`` is set to;
    9. ``term_age`` is on the contract's 만기 ladder, 10, 20, 30, 80, 90, 100 or 110 [S2]
       [S4], and ``prem_period_years`` on its 납입기간 menu, 10, 15, 20, 25 or 30 [S2] [S4],
       at most the years of cover, ``term_age - issue_age``: past it the premium would
       outrun the cover, and at a cover of 0 years :mod:`~.Child_KR_S` divides by zero.  The
       issue age, the ladder's top and the 계약자's age are held to the contract by
       ``Projection.proj_len``, through References a variant can move;
    10. a 태아 point is issued at 보험나이 0, its 계약나이 [S8 제60조], and born in policy
        month 1 or later, after the 계약일; any other point's ``birth_month`` is 0.  The cap
        on the pre-birth period, six months [S8 제61조], is ``Projection.proj_len``'s;
    11. ``waiting_mths``, ``reduction_mths`` and ``prem_discount_mths`` are 0 or more, and
        ``waiting_mths`` is 0 below 보험나이 15 and on a 태아 point, where the contract writes
        no 면책기간 [S3] [S11] (KRLIB-SEC-PLAN.md §6.7, *Decided* 8);
    12. ``premium_mth`` is a number above 0, the divisor of ``Projection.acq_cost_months``;
        ``premium_foetal_mth``, ``hosp_daily`` and the eleven ``sa_*`` amounts are numbers, 0
        or more, where :mod:`~.Child_KR_S` projected a negative sum assured without a word;
        ``cv_floor_ratio`` and ``prem_discount_rate`` are numbers from 0 to 1, where a NaN
        floor paid nothing after 납입완료 and a discount past 1 made every premium negative;
        and ``mort_be_factor`` is a number, 0 or more;
    13. ``pols_waived_init`` is a number, 0 or more, and each of the four ledgers a number
        from 0 to 1;
    14. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue values: a
        waived strand of 0, every ledger 1, and ``surr_chg_cap_pp_init`` blank, its cap
        being computed by :mod:`~.Child_KR_S`'s rule;
    15. a policy in force holds ``surr_chg_cap_pp_init``, a number, 0 or more, the cap fixed
        at its 계약일 (KRLIB-SEC-PLAN.md §6.7, *Decided* 2);
    16. the waived strand is 0 at a ``duration_mth`` at or before the first policy month in
        which a waiver of the point can fire, none having fired yet: month 0 for the
        계약자's, the birth for the child's on an ordinary point and the P코드 carve-out's
        end, ``birth_month + 12``, on a 태아 point; never, where neither waiver is attached;
    17. each ledger is 1 at a ``duration_mth`` at or before ``birth_month``, no diagnosis
        having been made before the birth;
    18. ``lapse_basis`` is a basis *lapse_table.csv* holds, read through
        :func:`lapse_params`, which checks that table first, where :mod:`~.Child_KR_S`
        raised a bare "invalid lapse_basis".
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    flags = ("foetal", "waiver_child", "waiver_payer", "broad_def")
    ledgers = ("frac_open_cancer_init", "frac_open_minor_cancer_init",
               "frac_open_cerebral_init", "frac_open_cardiac_init")
    covers = ("disability", "disease_disab", "cancer", "minor_cancer", "cerebral",
              "cardiac", "surgery", "fracture", "burn", "liability", "neonatal")
    ints = ("issue_age", "birth_month", "term_age", "prem_period_years", "payer_age",
            "waiting_mths", "reduction_mths", "prem_discount_mths")
    read = ("point_id", "policy_count", "duration_mth", "pols_waived_init", *ledgers,
            "surr_chg_cap_pp_init", "policy_id", "sex", "payer_sex", "cv_form",
            "lapse_basis", *flags, *ints, "premium_mth", "premium_foetal_mth",
            "cv_floor_ratio", "hosp_daily", *[f"sa_{c}" for c in covers],
            "prem_discount_rate", "mort_be_factor")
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
    on = {}
    for column in flags:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v == 0) | (v == 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or 1; it is not at point_id "
                             f"{bad}")
        on[column] = v.astype("int64")
    text = table["policy_id"].map(lambda v: isinstance(v, str))
    bad = table.index[~text.astype(bool)].tolist()
    if bad:
        raise ValueError(f"{name}: policy_id must be text; it is not at point_id {bad}")
    for column, codes in (("sex", ("M", "F")), ("payer_sex", ("M", "F")),
                          ("cv_form", ("std", "susp", "graded")),
                          ("lapse_basis", ("loglinear", "disclosed", "flat"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    whole = {}
    for column in ints:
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
    bad = table.index[~(whole["issue_age"] >= 0)].tolist()
    if bad:
        raise ValueError(f"{name}: issue_age must be 0 or more; it is not at point_id "
                         f"{bad}")
    bad = table.index[~whole["term_age"].isin((10, 20, 30, 80, 90, 100, 110))].tolist()
    if bad:
        raise ValueError(f"{name}: term_age must be 10, 20, 30, 80, 90, 100 or 110, the "
                         f"contract's 만기 ladder; it is not at point_id {bad}")
    years = whole["term_age"] - whole["issue_age"]
    bad = table.index[~(whole["prem_period_years"].isin((10, 15, 20, 25, 30))
                        & (whole["prem_period_years"] <= years))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_period_years must be 10, 15, 20, 25 or 30, at most "
                         f"the years of cover, term_age - issue_age; it is not at point_id "
                         f"{bad}")
    foetal = on["foetal"] == 1
    bad = table.index[foetal & ~((whole["issue_age"] == 0)
                                 & (whole["birth_month"] >= 1))].tolist()
    if bad:
        raise ValueError(f"{name}: a foetal point must be issued at issue_age 0, its "
                         f"gyeyak nai, and born in policy month 1 or later; it is not at "
                         f"point_id {bad}")
    bad = table.index[~foetal & (whole["birth_month"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: birth_month must be 0 on a point that is not foetal; it "
                         f"is not at point_id {bad}")
    for column in ("waiting_mths", "reduction_mths", "prem_discount_mths"):
        bad = table.index[~(whole[column] >= 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or more; it is not at point_id "
                             f"{bad}")
    bad = table.index[(foetal | (whole["issue_age"] < 15))
                      & (whole["waiting_mths"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: waiting_mths must be 0 below boheom nai 15 and on a "
                         f"foetal point, where the contract writes no waiting period; it "
                         f"is not at point_id {bad}")
    v = pd.to_numeric(table["premium_mth"], errors="coerce")         # noqa: F821
    bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: premium_mth must be a number above 0; it is not at "
                         f"point_id {bad}")
    for column in ("premium_foetal_mth", "hosp_daily", *[f"sa_{c}" for c in covers],
                   "mort_be_factor"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, 0 or more; it is not at "
                             f"point_id {bad}")
    for column in ("cv_floor_ratio", "prem_discount_rate"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not at "
                             f"point_id {bad}")
    waived = pd.to_numeric(table["pols_waived_init"], errors="coerce")  # noqa: F821
    bad = table.index[~((waived >= 0) & (waived < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: pols_waived_init must be a number, 0 or more; it is not "
                         f"at point_id {bad}")
    shares = {}
    for column in ledgers:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not at "
                             f"point_id {bad}")
        shares[column] = v
    raw = table["surr_chg_cap_pp_init"]
    cap = pd.to_numeric(raw, errors="coerce")                        # noqa: F821
    issued = months <= 0
    bad = table.index[issued & (waived != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: pols_waived_init must be 0 on a policy not yet in force, "
                         f"duration_mth 0 or less; it is not at point_id {bad}")
    for column in ledgers:
        bad = table.index[issued & (shares[column] != 1)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 1 on a policy not yet in force, "
                             f"duration_mth 0 or less; it is not at point_id {bad}")
    bad = table.index[issued & ~raw.isna()].tolist()
    if bad:
        raise ValueError(f"{name}: surr_chg_cap_pp_init must be blank on a policy not yet "
                         f"in force, duration_mth 0 or less, whose cap the model computes; "
                         f"it is not at point_id {bad}")
    bad = table.index[~issued & ~((cap >= 0) & (cap < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: surr_chg_cap_pp_init must be a number, 0 or more, on a "
                         f"policy in force, the cap fixed at its gyeyagil; it is not at "
                         f"point_id {bad}")
    child = (whole["birth_month"] + 12).where(foetal, whole["birth_month"])
    first = child.where(on["waiver_child"] == 1, float("inf"))
    first = first.where(on["waiver_payer"] == 0, 0)
    bad = table.index[(months <= first) & (waived != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: pols_waived_init must be 0 at a duration_mth at or "
                         f"before the first policy month a waiver of the point can fire; "
                         f"it is not at point_id {bad}")
    for column in ledgers:
        bad = table.index[(months <= whole["birth_month"])
                          & (shares[column] != 1)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 1 at a duration_mth at or before "
                             f"birth_month, no diagnosis having been made; it is not at "
                             f"point_id {bad}")
    held = set(lapse_params().index)
    bad = table.index[~table["lapse_basis"].isin(held)].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_basis must be a basis {lapse_table_file} holds, "
                         f"{sorted(held)}; it is not at point_id {bad}")  # noqa: F821
    return table.assign(**on)


def mort_table():
    """Annual mortality by sex and 만나이, from *mort_table.csv*.

    :mod:`~.Child_KR_S`'s reader, unchanged; :func:`mort_rates` checks the table.  A
    **[std] construction**, log-linear between anchor ages shaped on the Korean 완전생명표
    age pattern [REG-R38] [REG-R39]; the 제10회 경험생명표 is published only as summary
    statistics [REG-R33] [REG-R34].  It serves two lives: the insured child, from birth, and
    the 계약자.  The largest age present is 120, where the rate is 1.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"]).sort_index()


def mort_rates():
    """The mortality table, checked, indexed by ``sex`` and ``age``, sorted.

    ``Projection.mort_series`` reads it, where :mod:`~.Child_KR_S` read :func:`mort_table`
    unchecked, and it reads the file once: :func:`mort_table`, :mod:`~.Child_KR_S`'s reader,
    is kept and read by no cell of the projection.  The rules, each over the whole table,
    read in the file's order, the first that fails raising ``ValueError`` and naming the
    lines, the header line 1:

    1. the three columns ``sex``, ``age`` and ``mort_rate`` are present;
    2. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53`` in
       size, which an int64 age cannot hold whole;
    3. each sex is M or F, the codes the model point table holds;
    4. each sex runs over the table's ages from the first to the last, one row an age, none
       below 0: the projection reads a rate at each attained age a life reaches.  Every
       fault is named in one message: an age below 0 and an age a sex repeats each with its
       lines, and each span of ages a sex lacks, found from the ages it holds, so that a
       stray age far past the others is named at once;
    5. each ``mort_rate`` is a number from 0 to 1, a probability: past 1
       :mod:`~.Child_KR_S`'s monthly rate ``1 - (1 - q)^(1/12)`` has no real value, and below
       0 it would add lives.
    """
    name = mort_table_file                                           # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    for column in ("sex", "age", "mort_rate"):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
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
    return (tbl.assign(age=ages, mort_rate=rates)
            .set_index(["sex", "age"]).sort_index())


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, read from
    :func:`mort_rates`, which checks the table first.  ``Projection.proj_len`` holds it and
    :func:`mort_age_last` to every age from 0 to 120, which :mod:`~.Child_KR_S`'s clamp
    reads."""
    return int(mort_rates().index.get_level_values("age").min())


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, read from
    :func:`mort_rates`, which checks the table first.  ``Projection.proj_len`` holds it at
    120 or past, so that :mod:`~.Child_KR_S`'s clamp to 120 reads an age the table holds at
    every age a frame reads."""
    return int(mort_rates().index.get_level_values("age").max())


def incidence_table():
    """Annual incidence by cause, sex and pivot 만나이, from *incidence_table.csv*.

    :mod:`~.Child_KR_S`'s reader, unchanged; :func:`incidence_rates` checks the table.
    Eleven causes at fourteen pivot ages from 0 to 100, interpolated log-linearly in
    ``Projection.inc_rate_at``.  The two ``hosp_*`` causes are expected **days** per policy
    year rather than event frequencies; every other cause is an annual event frequency.
    **Every rate here is a [std] construction** save the 일반상해 후유장해 발생률(3~100%) at
    5세, 상해 1급 [S1].
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / incidence_file,                                # noqa: F821
        index_col=["cause", "sex", "age"]).sort_index()


def incidence_rates():
    """The incidence table, checked, indexed by ``cause``, ``sex`` and ``age``, sorted.

    ``Projection.inc_pivots`` reads it, where :mod:`~.Child_KR_S` read
    :func:`incidence_table` unchecked.  The rules, each over the whole table, read in the
    file's order, the first that fails raising ``ValueError`` and naming the lines, the
    header line 1:

    1. the four columns ``cause``, ``sex``, ``age`` and ``rate`` are present;
    2. each ``cause`` is one of the eleven the projection reads, ``disability``,
       ``disease_disab``, ``cancer``, ``minor_cancer``, ``cerebral``, ``cardiac``,
       ``fracture``, ``burn``, ``hosp_acc``, ``hosp_dis`` and ``liability``, and each
       ``sex`` M or F;
    3. each ``age`` is a whole number, 0 or more, below ``2**53`` in size, read by its
       value, where :mod:`~.Child_KR_S`'s ``int`` would cut 5.5 to 5;
    4. no ``cause``, ``sex`` and ``age`` appear together twice, where the rate read at the
       age would hang on the sort's order;
    5. each cause holds both sexes, at least one pivot each, where :mod:`~.Child_KR_S` read
       an empty list's first pivot;
    6. each ``rate`` is a finite number above 0, the logarithm's domain, where
       :mod:`~.Child_KR_S` met ``math.log`` of 0 unnamed; and on the nine causes that are
       probabilities, all but the two ``hosp_*`` causes, at most 1: past it
       :mod:`~.Child_KR_S`'s monthly rate ``1 - (1 - i)^(1/12)`` has no real value.  A rate
       interpolated between two pivots lies between them, so no rate read passes 1 on these
       causes; on the broad definitions ``Projection.proj_len`` holds the product with
       ``broad_def_factor``.
    """
    name = incidence_file                                            # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    for column in ("cause", "sex", "age", "rate"):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    days = ("hosp_acc", "hosp_dis")
    causes = ("disability", "disease_disab", "cancer", "minor_cancer", "cerebral",
              "cardiac", "fracture", "burn", "liability", *days)
    bad = lines[(~tbl["cause"].isin(causes)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: cause must be one of {', '.join(causes)}; it is not on "
                         f"line {bad}")
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~((ages % 1 == 0) & (ages >= 0))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number, 0 or more; it is not on "
                         f"line {bad}")
    bad = lines[(~(ages < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be below 2**53 in size; it is not on line "
                         f"{bad}")
    ages = ages.astype("int64")
    keys = pd.MultiIndex.from_arrays([tbl["cause"], tbl["sex"], ages])  # noqa: F821
    faults = []
    for c, s, a in sorted(set(keys[keys.duplicated()])):
        hit = (tbl["cause"] == c) & (tbl["sex"] == s) & (ages == a)
        faults.append(f"cause {c} sex {s} age {a} is on line "
                      f"{lines[hit.to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each cause, sex and age must have one row; "
                         + "; ".join(faults))
    absent = [f"{c} {s}" for c in causes for s in ("M", "F")
              if not ((tbl["cause"] == c) & (tbl["sex"] == s)).any()]
    if absent:
        raise ValueError(f"{name}: each cause must hold both sexes, at least one age each; "
                         f"no line holds {absent}")
    rates = pd.to_numeric(tbl["rate"], errors="coerce")              # noqa: F821
    bad = lines[(~((rates > 0) & (rates < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: rate must be a finite number above 0, the logarithm's "
                         f"domain; it is not on line {bad}")
    chance = (~tbl["cause"].isin(days)).to_numpy()
    bad = lines[chance & (~(rates <= 1)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: rate must be at most 1 on a cause that is a "
                         f"probability, every cause but hosp_acc and hosp_dis; it is not "
                         f"on line {bad}")
    return (tbl.assign(age=ages, rate=rates)
            .set_index(["cause", "sex", "age"]).sort_index())


def basis_table():
    """The scalar [std] parameters of the benefit basis, from *basis_table.csv*.

    :mod:`~.Child_KR_S`'s reader, unchanged; :func:`basis_params` checks the table.
    Thirteen values, each with its own provenance: the mean 장해지급률 on an accident and on
    a disease impairment, the three surgery rates given a diagnosis, the liability severity,
    the per-stay cap factor, the 50%-severity share that fires the waiver, the 계약자's
    disability-to-mortality ratio, the 누수사고 share, the foetal-loss rate, the
    broad-definition factor and the 순보험료 share of the 표준해약공제액.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / basis_file, index_col="param")                 # noqa: F821


def basis_params():
    """The basis table, checked, indexed by ``param``.

    ``Projection.basis_param`` reads it, where :mod:`~.Child_KR_S` read
    :func:`basis_table` unchecked.  The rules, the first that fails raising ``ValueError``
    and naming the lines, the header line 1, or the parameters:

    1. the two columns ``param`` and ``value`` are present;
    2. each ``param`` is one of the thirteen the projection reads, and no ``param`` appears
       twice;
    3. each of the thirteen is present;
    4. each ``value`` is a finite number;
    5. the shares and the probabilities are from 0 to 1 -- ``disab_severity`` and
       ``disease_disab_severity``, mean 장해지급률; the three ``surgery_rate_*``;
       ``hosp_cap_factor``; ``waiver_disab_share``; ``leak_share``; ``void_rate_ann``, an
       annual rate, past 1 a complex monthly rate; and ``net_prem_ratio`` -- and
       ``liability_severity``, ``payer_disab_ratio`` and ``broad_def_factor`` are 0 or more,
       each a domain chosen where :mod:`~.Child_KR_S` states none.  The products of the
       last two with a rate are held at or below 1 by ``Projection.proj_len``, at the ages a
       point's cover reads.
    """
    name = basis_file                                                # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    for column in ("param", "value"):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    shares = ("disab_severity", "disease_disab_severity", "surgery_rate_cancer",
              "surgery_rate_cerebral", "surgery_rate_cardiac", "hosp_cap_factor",
              "waiver_disab_share", "leak_share", "void_rate_ann", "net_prem_ratio")
    positive = ("liability_severity", "payer_disab_ratio", "broad_def_factor")
    params = (*shares, *positive)
    bad = lines[(~tbl["param"].isin(params)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: param must be one of {', '.join(params)}; it is not on "
                         f"line {bad}")
    faults = []
    for p in sorted(set(tbl["param"][tbl["param"].duplicated()])):
        faults.append(f"{p} is on line {lines[(tbl['param'] == p).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each param must have one row; " + "; ".join(faults))
    absent = [p for p in params if not (tbl["param"] == p).any()]
    if absent:
        raise ValueError(f"{name}: no line holds {absent}")
    values = pd.to_numeric(tbl["value"], errors="coerce")            # noqa: F821
    bad = lines[(~(values - values == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be a finite number; it is not on line {bad}")
    share = tbl["param"].isin(shares).to_numpy()
    bad = lines[share & (~((values >= 0) & (values <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be from 0 to 1 on a share or a probability, "
                         f"{', '.join(shares)}; it is not on line {bad}")
    bad = lines[~share & (~(values >= 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be 0 or more on {', '.join(positive)}; it is "
                         f"not on line {bad}")
    return tbl.assign(value=values).set_index("param")


def neonatal_table():
    """The 태아 module's nine limbs, from *neonatal_table.csv*.

    :mod:`~.Child_KR_S`'s reader, unchanged; :func:`neonatal_limbs` checks the table.  Each
    row carries a ``timing`` -- ``birth`` for a 태아보장기간 limb paid at birth, ``block``
    for a limb of the 1년만기 신생아 block -- a frequency per birth, a fixed ``amount``, an
    ``amount_ratio`` to the module's own 가입금액, and the expected number of ``units`` [S1]
    [S8] [R3].
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / neonatal_file, index_col="item")               # noqa: F821


def neonatal_limbs():
    """The 태아 module's limbs, checked, indexed by ``item`` in the file's order.

    ``Projection.neonatal_cost_pp`` reads it and sums its limbs in the file's order,
    :mod:`~.Child_KR_S`'s.  The rules, the first that fails raising ``ValueError`` and
    naming the lines, the header line 1:

    1. the six columns ``item``, ``timing``, ``freq``, ``amount``, ``amount_ratio`` and
       ``units`` are present;
    2. no ``item`` appears twice, where :mod:`~.Child_KR_S`'s row read would be a frame;
    3. each ``timing`` is ``birth`` or ``block``, the two terms the module pays on;
    4. each of ``freq``, ``amount``, ``amount_ratio`` and ``units`` is a finite number, 0 or
       more.
    """
    name = neonatal_file                                             # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    numbers = ("freq", "amount", "amount_ratio", "units")
    for column in ("item", "timing", *numbers):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    faults = []
    for item in sorted(set(tbl["item"][tbl["item"].duplicated()].astype(str))):
        hit = (tbl["item"].astype(str) == item).to_numpy()
        faults.append(f"{item} is on line {lines[hit].tolist()}")
    if faults:
        raise ValueError(f"{name}: each item must have one row; " + "; ".join(faults))
    bad = lines[(~tbl["timing"].isin(["birth", "block"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: timing must be birth or block; it is not on line {bad}")
    out = {}
    for column in numbers:
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a finite number, 0 or more; it is "
                             f"not on line {bad}")
        out[column] = v
    return tbl.assign(**out).set_index("item")


def lapse_table():
    """The three lapse bases, from *lapse_table.csv*.

    :mod:`~.Child_KR_S`'s reader, unchanged; :func:`lapse_params` checks the table.  Each
    basis carries a first-year rate, the rate reached at 납입완료 and the ultimate rate
    afterwards; ``loglinear`` is the 2024 계리가정 guideline's 원칙모형 [REG-R27] [R11],
    ``disclosed`` the 적용해지율 one carrier publishes [S1], and ``flat`` a level comparison
    vector.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="lapse_basis")     # noqa: F821


def lapse_params():
    """The lapse table, checked, indexed by ``lapse_basis``.

    ``Projection.lapse_param`` and ``Projection.lapse_basis`` read it, and
    :func:`model_point_table` holds each point's basis to it.  The rules, the first that
    fails raising ``ValueError`` and naming the lines, the header line 1:

    1. the four columns ``lapse_basis``, ``first_year_rate``, ``completion_rate`` and
       ``ultimate_rate`` are present;
    2. each ``lapse_basis`` is loglinear, disclosed or flat, the three
       ``Projection.lapse_rate`` knows, and none appears twice;
    3. each rate is a number from 0 to 1: past 1 :mod:`~.Child_KR_S`'s monthly rate has no
       real value;
    4. on the ``loglinear`` basis the first-year and completion rates are above 0, the
       logarithm's domain, where :mod:`~.Child_KR_S` met ``math.log`` of 0 unnamed.
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    rates = ("first_year_rate", "completion_rate", "ultimate_rate")
    for column in ("lapse_basis", *rates):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    bases = ("loglinear", "disclosed", "flat")
    bad = lines[(~tbl["lapse_basis"].isin(bases)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_basis must be loglinear, disclosed or flat; it is "
                         f"not on line {bad}")
    faults = []
    for b in sorted(set(tbl["lapse_basis"][tbl["lapse_basis"].duplicated()])):
        hit = (tbl["lapse_basis"] == b).to_numpy()
        faults.append(f"{b} is on line {lines[hit].tolist()}")
    if faults:
        raise ValueError(f"{name}: each lapse_basis must have one row; "
                         + "; ".join(faults))
    out = {}
    for column in rates:
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v <= 1))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not on "
                             f"line {bad}")
        out[column] = v
    logged = (tbl["lapse_basis"] == "loglinear").to_numpy()
    for column in ("first_year_rate", "completion_rate"):
        bad = lines[logged & (~(out[column] > 0)).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be above 0 on the loglinear basis, "
                             f"the logarithm's domain; it is not on line {bad}")
    return tbl.assign(**out).set_index("lapse_basis")


def av_table():
    """The 해약환급금 progression, read from *av_table.csv*.

    :mod:`~.Child_KR_S`'s reader, unchanged; :func:`av_curves` checks the table.  Two curves
    in one file, keyed by the ``curve`` column: ``build``, the published 표준형 환급률 grid
    of a current 상품요약서 [S2], indexed by duration in years and held flat beyond 60, and
    ``taper``, the terminal collapse, indexed by the fraction of the 보험기간 run off.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / av_table_file,                                 # noqa: F821
        index_col=["curve", "key"]).sort_index()


def av_curves():
    """The 환급률 progression, checked, indexed by ``curve`` and ``key``, sorted.

    ``Projection.refund_build`` and ``Projection.refund_taper`` read it, each scanning its
    curve's keys in order, as :mod:`~.Child_KR_S` scans them.  The rules, the first that
    fails raising ``ValueError`` and naming the lines, the header line 1:

    1. the three columns ``curve``, ``key`` and ``value`` are present;
    2. each ``curve`` is ``build`` or ``taper``;
    3. each ``key`` is a finite number, and no ``curve`` and ``key`` appear together twice,
       where :mod:`~.Child_KR_S`'s interpolation between two equal keys divided by zero;
    4. each curve holds at least one key;
    5. each ``value`` is a finite number, 0 or more, a ratio to the premiums paid, and on the
       ``taper`` at most 1, a share of the build-up value, each a domain chosen.
    """
    name = av_table_file                                             # noqa: F821
    tbl = pd.read_csv(input_dir() / name)                            # noqa: F821
    for column in ("curve", "key", "value"):
        if column not in tbl.columns:
            raise ValueError(f"{name} has no {column} column")
    lines = tbl.index + 2
    bad = lines[(~tbl["curve"].isin(["build", "taper"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: curve must be build or taper; it is not on line {bad}")
    keys = pd.to_numeric(tbl["key"], errors="coerce")                # noqa: F821
    bad = lines[(~(keys - keys == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: key must be a finite number; it is not on line {bad}")
    pairs = pd.MultiIndex.from_arrays([tbl["curve"], keys])          # noqa: F821
    faults = []
    for c, k in sorted(set(pairs[pairs.duplicated()])):
        hit = ((tbl["curve"] == c) & (keys == k)).to_numpy()
        faults.append(f"curve {c} key {k!r} is on line {lines[hit].tolist()}")
    if faults:
        raise ValueError(f"{name}: each curve and key must have one row; "
                         + "; ".join(faults))
    absent = [c for c in ("build", "taper") if not (tbl["curve"] == c).any()]
    if absent:
        raise ValueError(f"{name}: each curve must hold at least one key; no line holds "
                         f"{absent}")
    values = pd.to_numeric(tbl["value"], errors="coerce")            # noqa: F821
    bad = lines[(~((values >= 0) & (values < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be a finite number, 0 or more; it is not on "
                         f"line {bad}")
    taper = (tbl["curve"] == "taper").to_numpy()
    bad = lines[taper & (~(values <= 1)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be at most 1 on the taper; it is not on line "
                         f"{bad}")
    return (tbl.assign(key=keys, value=values)
            .set_index(["curve", "key"]).sort_index())


# --- the vectors: each model point attribute and each table the projection reads, as
# numpy arrays of int64 or float64 read by element, and the counts and extents that bound
# them (the Space docstring, *The vectors*) ---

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
    """The row of the mortality and incidence arrays each model point's sex selects: int64
    [point], 0 for M and 1 for F.

    The key :mod:`~.Child_KR_S` reads *mort_table.csv* and *incidence_table.csv* by,
    numbered as :func:`mort_table_array` and :func:`inc_rate_array` number the two sexes;
    :func:`model_point_table` has refused any other sex.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def payer_sex_code():
    """The row of the mortality array each model point's 계약자's sex selects: int64
    [point], 0 for M and 1 for F, numbered as :func:`sex_code` numbers the insured's.
    :func:`model_point_table` has refused any other sex, on every point, whether its
    계약자's waiver is attached or not."""
    sexes = model_point_table()["payer_sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def cv_form_code():
    """The surrender-value form of every model point: int64 [point], in ``Projection``'s
    codes, ``STD`` 0 for ``std``, ``SUSP`` 1 for ``susp`` and ``GRADED`` 2 for
    ``graded``, the three :func:`model_point_table` holds the column to."""
    forms = model_point_table()["cv_form"].tolist()
    out = np.zeros(len(forms), dtype="int64")                        # noqa: F821
    for i in range(len(forms)):
        out[i] = ("std", "susp", "graded").index(forms[i])
    return out


def lapse_basis_code():
    """The row of :func:`lapse_table_array` each model point's ``lapse_basis`` selects:
    int64 [point], in ``Projection``'s codes, ``LOGLINEAR`` 0, ``DISCLOSED`` 1 and ``FLAT``
    2, numbered as :func:`lapse_table_array` numbers its rows; :func:`model_point_table`
    has refused a basis other than the three, or one *lapse_table.csv* lacks."""
    bases = model_point_table()["lapse_basis"].tolist()
    out = np.zeros(len(bases), dtype="int64")                        # noqa: F821
    for i in range(len(bases)):
        out[i] = ("loglinear", "disclosed", "flat").index(bases[i])
    return out


def issue_age():
    """The 보험나이 at the 계약일 of every model point: int64 [point].

    Read as :mod:`~.Child_KR_S` reads it, ``int`` of the number; :func:`model_point_table`
    has refused one that is not a whole number below ``2**53`` in size, so none is cut.
    """
    return pd.to_numeric(model_point_table()["issue_age"]).to_numpy(  # noqa: F821
        dtype="int64")


def foetal():
    """1 where a model point is a 태아가입, else 0: int64 [point], ``bool`` of which is
    :mod:`~.Child_KR_S`'s ``bool(int(...))``; :func:`model_point_table` has held the
    column to 0 or 1."""
    return model_point_table()["foetal"].to_numpy(dtype="int64")


def birth_month():
    """The policy month in which each model point's insured is born, 0 on an ordinary
    point: int64 [point], read as :func:`issue_age` is."""
    return pd.to_numeric(model_point_table()["birth_month"]).to_numpy(  # noqa: F821
        dtype="int64")


def term_age():
    """The 보험나이 at which each model point's 보험기간 ends, on the 만기 ladder: int64
    [point], read as :func:`issue_age` is."""
    return pd.to_numeric(model_point_table()["term_age"]).to_numpy(  # noqa: F821
        dtype="int64")


def prem_period_years():
    """The 납입기간 of each model point's core covers in years, on its menu: int64
    [point], read as :func:`issue_age` is."""
    return pd.to_numeric(model_point_table()["prem_period_years"]).to_numpy(  # noqa: F821
        dtype="int64")


def payer_age():
    """The 만나이 of each model point's 계약자 at the 계약일: int64 [point], read as
    :func:`issue_age` is."""
    return pd.to_numeric(model_point_table()["payer_age"]).to_numpy(  # noqa: F821
        dtype="int64")


def waiting_mths():
    """The 면책기간 of each model point in months: int64 [point], read as
    :func:`issue_age` is."""
    return pd.to_numeric(model_point_table()["waiting_mths"]).to_numpy(  # noqa: F821
        dtype="int64")


def reduction_mths():
    """The 감액기간 of each model point in months: int64 [point], read as
    :func:`issue_age` is."""
    return pd.to_numeric(model_point_table()["reduction_mths"]).to_numpy(  # noqa: F821
        dtype="int64")


def prem_discount_mths():
    """The policy months each model point's 2026 저출산 discount runs for: int64 [point],
    read as :func:`issue_age` is."""
    return pd.to_numeric(model_point_table()["prem_discount_mths"]).to_numpy(  # noqa: F821
        dtype="int64")


def duration_mth():
    """The ``duration_mth`` of every model point, in whole months: int64 [point].

    :func:`model_point_table` has checked that each is whole and below ``2**53`` in size,
    so a duration written as ``300.0`` is the int 300.
    """
    return pd.to_numeric(model_point_table()["duration_mth"]).to_numpy(  # noqa: F821
        dtype="int64")


def waiver_child():
    """1 where a model point's child's 납입면제 is attached, else 0: int64 [point], held
    as :func:`foetal` is."""
    return model_point_table()["waiver_child"].to_numpy(dtype="int64")


def waiver_payer():
    """1 where a model point's 계약자's 납입면제 is attached, else 0: int64 [point], held
    as :func:`foetal` is."""
    return model_point_table()["waiver_payer"].to_numpy(dtype="int64")


def broad_def():
    """1 where a model point's two adult-disease limbs are on the broad definitions, else
    0: int64 [point], held as :func:`foetal` is."""
    return model_point_table()["broad_def"].to_numpy(dtype="int64")


def premium_mth():
    """The monthly office premium of each model point's core covers: float64 [point]."""
    return pd.to_numeric(model_point_table()["premium_mth"]).to_numpy(  # noqa: F821
        dtype="float64")


def premium_foetal_mth():
    """The monthly premium of each model point's 태아 module, as the column holds it, read
    by ``Projection`` on a 태아 point alone: float64 [point]."""
    return pd.to_numeric(model_point_table()["premium_foetal_mth"]).to_numpy(  # noqa: F821
        dtype="float64")


def cv_floor_ratio():
    """The suppressed forms' fraction of the notional 표준형 value of each model point:
    float64 [point]."""
    return pd.to_numeric(model_point_table()["cv_floor_ratio"]).to_numpy(  # noqa: F821
        dtype="float64")


def hosp_daily():
    """The 입원일당 per day of each model point: float64 [point]."""
    return pd.to_numeric(model_point_table()["hosp_daily"]).to_numpy(  # noqa: F821
        dtype="float64")


def prem_discount_rate():
    """The 2026 저출산 discount of each model point, a fraction of the office premium:
    float64 [point]."""
    return pd.to_numeric(model_point_table()["prem_discount_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def mort_be_factor():
    """The multiplier on each model point's insured's table mortality: float64 [point]."""
    return pd.to_numeric(model_point_table()["mort_be_factor"]).to_numpy(  # noqa: F821
        dtype="float64")


def policy_count():
    """The ``policy_count`` of every model point, the paying strand in force or the count
    issued: float64 [point], a number, zero or more, as :func:`model_point_table` holds
    it."""
    return pd.to_numeric(model_point_table()["policy_count"]).to_numpy(  # noqa: F821
        dtype="float64")


def pols_waived_init():
    """The waived strand each model point carries at the valuation instant, 0 on a point
    not yet in force: float64 [point]."""
    return pd.to_numeric(model_point_table()["pols_waived_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def frac_open_cancer_init():
    """The 암진단비 ledger each model point carries at the valuation instant, 1 on a point
    not yet in force: float64 [point]."""
    return pd.to_numeric(model_point_table()["frac_open_cancer_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def frac_open_minor_cancer_init():
    """The 유사암진단비 ledger each model point carries at the valuation instant: float64
    [point]."""
    return pd.to_numeric(  # noqa: F821
        model_point_table()["frac_open_minor_cancer_init"]).to_numpy(dtype="float64")


def frac_open_cerebral_init():
    """The 뇌출혈진단비 ledger each model point carries at the valuation instant: float64
    [point]."""
    return pd.to_numeric(  # noqa: F821
        model_point_table()["frac_open_cerebral_init"]).to_numpy(dtype="float64")


def frac_open_cardiac_init():
    """The 급성심근경색증진단비 ledger each model point carries at the valuation instant:
    float64 [point]."""
    return pd.to_numeric(  # noqa: F821
        model_point_table()["frac_open_cardiac_init"]).to_numpy(dtype="float64")


def surr_chg_cap_pp_init():
    """The 표준해약공제액 fixed at issue each model point carries, 0.0 where the column is
    blank: float64 [point].

    :func:`model_point_table` holds the column present exactly on a point in force, a
    number, 0 or more, and blank on a point not yet in force, whose cap
    ``Projection.surr_chg_cap_pp`` computes by :mod:`~.Child_KR_S`'s rule, reading this on
    a point in force alone, as ``Projection.duration_mth_init`` decides.  So a blank is a
    value, 0.0, and no flag stands beside it: no formula asks whether the column is present
    (USLIB-SEC-PLAN.md R8).
    """
    cap = pd.to_numeric(model_point_table()["surr_chg_cap_pp_init"])  # noqa: F821
    return cap.fillna(0.0).to_numpy(dtype="float64")


def sum_assured():
    """The 보험가입금액 of each model point's eleven covers: float64 [point, cover].

    Column ``j`` is a cover in ``Projection``'s codes, the order of the eleven ``sa_*``
    columns: ``SA_DISABILITY`` 0, ``SA_DISEASE_DISAB`` 1, ``SA_CANCER`` 2,
    ``SA_MINOR_CANCER`` 3, ``SA_CEREBRAL`` 4, ``SA_CARDIAC`` 5, ``SA_SURGERY`` 6,
    ``SA_FRACTURE`` 7, ``SA_BURN`` 8, ``SA_LIABILITY`` 9 and ``SA_NEONATAL`` 10, where
    :mod:`~.Child_KR_S` read ``"sa_" + cover`` from the row.  :func:`model_point_table`
    has held each to a number, 0 or more, so none is padding.
    """
    table = model_point_table()
    covers = ("disability", "disease_disab", "cancer", "minor_cancer", "cerebral",
              "cardiac", "surgery", "fracture", "burn", "liability", "neonatal")
    out = np.zeros((len(table), 11), dtype="float64")                # noqa: F821
    for j in range(11):
        column = pd.to_numeric(table["sa_" + covers[j]])             # noqa: F821
        out[:, j] = column.to_numpy(dtype="float64")
    return out


def mort_table_array():
    """The annual mortality rates by sex and 만나이, from *mort_table.csv*: float64 [sex,
    age].

    Row ``s`` is a sex, M 0 and F 1, as :func:`sex_code` and :func:`payer_sex_code` number
    each life's, and column ``a - first`` the attained 만나이 ``a``, ``first`` being
    :func:`mort_age_first`, 0 as shipped: the table's ages alone, from the first to
    :func:`mort_age_last`, 121 wide as shipped.  ``basiclife.BasicTerm_SC``'s
    ``mort_table_array`` pads its table from age 0, so that the index is the age; padded so,
    a table moved whole to far ages, which every frame refuses by name, would be as wide as
    its last age when this cell is asked alone, 16 TiB at ``2**40`` (KRLIB-SEC-PLAN.md §4,
    *Decided at M2*, after JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
    ``Projection.mort_rate_at_age``, its one reader, reads it at the age less the first,
    refusing an age outside the table before it reads, naming the point.  :func:`mort_rates`
    checks the table first: each sex runs over every age from the first to the last, one
    row an age, none below 0, so no cell is padding, and each rate is a number from 0 to 1.
    """
    first = mort_age_first()
    last = mort_age_last()
    tbl = mort_rates().reset_index()
    ages = tbl["age"].to_numpy(dtype="int64")
    rates = tbl["mort_rate"].to_numpy(dtype="float64")
    sexes = tbl["sex"].tolist()
    out = np.full((2, last - first + 1), np.nan)                     # noqa: F821
    for i in range(len(sexes)):
        out[("M", "F").index(sexes[i]), ages[i] - first] = rates[i]
    return out


def inc_rate_array():
    """The annual incidence of each cause by sex at every whole 만나이 from 0 to 100, from
    *incidence_table.csv*: float64 [cause, sex, age].

    Row ``c`` is a cause in ``Projection``'s codes, the order of :func:`incidence_rates`'s
    eleven: ``INC_DISABILITY`` 0, ``INC_DISEASE_DISAB`` 1, ``INC_CANCER`` 2,
    ``INC_MINOR_CANCER`` 3, ``INC_CEREBRAL`` 4, ``INC_CARDIAC`` 5, ``INC_FRACTURE`` 6,
    ``INC_BURN`` 7, ``INC_LIABILITY`` 8, ``INC_HOSP_ACC`` 9 and ``INC_HOSP_DIS`` 10; ``s`` a
    sex, M 0 and F 1, as :func:`sex_code` numbers each point's; and ``x`` the whole 만나이
    ``x``, 0 to 100, 101 wide, the ages :mod:`~.Child_KR_S`'s ``inc_rate`` reads, its
    ``min(x, 100)`` holding every age past 100 at 100.  Each value is formed as
    :mod:`~.Child_KR_S`'s ``inc_rate_at(x, cause)`` forms it at that age, on the sex's
    pivots of :func:`incidence_rates`, sorted by age, with the same expressions in the same
    order: the first pivot's rate at or below its age, the last's at or above its age, a
    pivot's own rate at its age, and otherwise the log-linear interpolation between the
    pivots either side, ``math.exp`` of the logarithms, which no compiled projection cell
    may call.  So every element is :mod:`~.Child_KR_S`'s float, to the bit, and its ages are
    the projection's, never the table's keys, so that no key a file gives sizes it
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).  ``Projection.inc_rate_by_age``,
    its one reader, reads it at the 만나이 held to 0 to 100, and multiplies the broad
    definitions' factor in, in :mod:`~.Child_KR_S`'s order.  :func:`incidence_rates`
    checks the table first, every cause holding both sexes and every rate a finite number
    above 0, so nothing in it is padding.
    """
    tbl = incidence_rates()
    causes = ("disability", "disease_disab", "cancer", "minor_cancer", "cerebral",
              "cardiac", "fracture", "burn", "liability", "hosp_acc", "hosp_dis")
    out = np.full((11, 2, 101), np.nan)                              # noqa: F821
    for c in range(11):
        for s in range(2):
            rates = tbl.loc[(causes[c], ("M", "F")[s])]["rate"]
            pv = [(int(a), float(r)) for a, r in rates.items()]
            for x in range(0, 101):
                if x <= pv[0][0]:
                    out[c, s, x] = pv[0][1]
                    continue
                if x >= pv[-1][0]:
                    out[c, s, x] = pv[-1][1]
                    continue
                exact = [r for a, r in pv if a == x]
                if exact:
                    out[c, s, x] = exact[0]
                    continue
                for i in range(len(pv) - 1):
                    x0, y0 = pv[i]
                    x1, y1 = pv[i + 1]
                    if x0 <= x <= x1:
                        w = (x - x0) / (x1 - x0)
                        out[c, s, x] = math.exp(math.log(y0)  # noqa: F821
                                                + w * (math.log(y1)  # noqa: F821
                                                       - math.log(y0)))  # noqa: F821
                        break
    return out


def disab_severity():
    """The mean 장해지급률 on a 일반상해후유장해 event, *basis_table.csv*'s
    ``disab_severity``, through :func:`basis_params`, which checks the table first: a float,
    the value :mod:`~.Child_KR_S`'s ``basis_param`` reads by name."""
    return float(basis_params().loc["disab_severity", "value"])


def disease_disab_severity():
    """The mean 장해지급률 on a 질병후유장해 event, ``disease_disab_severity``, read as
    :func:`disab_severity` is."""
    return float(basis_params().loc["disease_disab_severity", "value"])


def surgery_rate_cancer():
    """The probability that a 암 diagnosis produces a qualifying 수술,
    ``surgery_rate_cancer``, read as :func:`disab_severity` is."""
    return float(basis_params().loc["surgery_rate_cancer", "value"])


def surgery_rate_cerebral():
    """The probability that a 뇌출혈 diagnosis produces a qualifying 수술,
    ``surgery_rate_cerebral``, read as :func:`disab_severity` is."""
    return float(basis_params().loc["surgery_rate_cerebral", "value"])


def surgery_rate_cardiac():
    """The probability that an 급성심근경색증 diagnosis produces a qualifying 수술,
    ``surgery_rate_cardiac``, read as :func:`disab_severity` is."""
    return float(basis_params().loc["surgery_rate_cardiac", "value"])


def liability_severity():
    """The mean amount paid on a 가족일상생활배상책임 claim, ``liability_severity``, read as
    :func:`disab_severity` is."""
    return float(basis_params().loc["liability_severity", "value"])


def hosp_cap_factor():
    """The share of expected 입원 days that survives the per-stay cap,
    ``hosp_cap_factor``, read as :func:`disab_severity` is."""
    return float(basis_params().loc["hosp_cap_factor", "value"])


def waiver_disab_share():
    """The share of 후유장해 events reaching the 50% threshold that fires the child's
    납입면제, ``waiver_disab_share``, read as :func:`disab_severity` is."""
    return float(basis_params().loc["waiver_disab_share", "value"])


def payer_disab_ratio():
    """The 계약자's 50% 이상 장해 incidence as a ratio to mortality,
    ``payer_disab_ratio``, read as :func:`disab_severity` is."""
    return float(basis_params().loc["payer_disab_ratio", "value"])


def leak_share():
    """The 누수사고 share of the 가족일상생활배상책임 loss cost, ``leak_share``, read as
    :func:`disab_severity` is."""
    return float(basis_params().loc["leak_share", "value"])


def void_rate_ann():
    """The annualised rate at which a 태아 contract is voided before birth,
    ``void_rate_ann``, read as :func:`disab_severity` is."""
    return float(basis_params().loc["void_rate_ann", "value"])


def broad_def_factor():
    """The ratio of the broad definitions' incidence to the narrow ones',
    ``broad_def_factor``, read as :func:`disab_severity` is."""
    return float(basis_params().loc["broad_def_factor", "value"])


def net_prem_ratio():
    """순보험료 as a share of 영업보험료, ``net_prem_ratio``, read as
    :func:`disab_severity` is."""
    return float(basis_params().loc["net_prem_ratio", "value"])


def neonatal_count():
    """The number of the 태아 module's limbs, the lines of *neonatal_table.csv*, through
    :func:`neonatal_limbs`, which checks the table first: an int, the extent
    ``Projection.neonatal_cost_pp`` loops over."""
    return int(len(neonatal_limbs()))


def neonatal_timing():
    """Each of the 태아 module's limbs' term, in the file's order: int64 [limb], in
    ``Projection``'s codes, ``BIRTH`` 0 for ``birth``, a 태아보장기간 limb paid at birth,
    and ``BLOCK`` 1 for ``block``, a limb of the 1년만기 신생아 block, the two
    :func:`neonatal_limbs` holds the column to."""
    timings = neonatal_limbs()["timing"].tolist()
    out = np.zeros(len(timings), dtype="int64")                      # noqa: F821
    for i in range(len(timings)):
        out[i] = ("birth", "block").index(timings[i])
    return out


def neonatal_freq():
    """Each limb's frequency per birth, in the file's order: float64 [limb]."""
    return neonatal_limbs()["freq"].to_numpy(dtype="float64")


def neonatal_amount():
    """Each limb's fixed amount, in the file's order: float64 [limb]."""
    return neonatal_limbs()["amount"].to_numpy(dtype="float64")


def neonatal_amount_ratio():
    """Each limb's amount as a ratio to the module's own 가입금액, in the file's order:
    float64 [limb]."""
    return neonatal_limbs()["amount_ratio"].to_numpy(dtype="float64")


def neonatal_units():
    """Each limb's expected number of units, in the file's order: float64 [limb]."""
    return neonatal_limbs()["units"].to_numpy(dtype="float64")


def lapse_table_array():
    """The three lapse rates of each basis, from *lapse_table.csv*: float64 [basis, rate].

    Row ``b`` is a basis in ``Projection``'s codes, ``LOGLINEAR`` 0, ``DISCLOSED`` 1 and
    ``FLAT`` 2, as :func:`lapse_basis_code` numbers each point's, and column ``j`` a rate,
    ``first_year_rate`` 0, ``completion_rate`` 1 and ``ultimate_rate`` 2: 3 x 3.  A basis
    the table lacks is a row of NaN, which no point reads, :func:`model_point_table`
    holding each point's basis to one the table holds.  ``Projection.lapse_rate``, its one
    reader, reads the point's row, where :mod:`~.Child_KR_S` read the table by ``.loc`` in
    every call.  :func:`lapse_params` checks the table first, each basis on one line and
    each rate a number from 0 to 1.
    """
    tbl = lapse_params()
    out = np.full((3, 3), np.nan)                                    # noqa: F821
    for b, basis in enumerate(("loglinear", "disclosed", "flat")):
        if basis in tbl.index:
            for j, column in enumerate(("first_year_rate", "completion_rate",
                                        "ultimate_rate")):
                out[b, j] = float(tbl.loc[basis, column])
    return out


def lapse_curve():
    """The ``loglinear`` basis's lapse rate in each policy month of each model point's
    납입기간: float64 [point, policy month], 360 wide, the 30년납, the longest 납입기간 the
    menu holds.

    Row ``i`` is a point, column ``u`` a policy month: :mod:`~.Child_KR_S`'s log-linear
    decay from the first-year rate to the rate at 납입완료, ``exp(log(first) + (u / m)
    (log(completion) - log(first)))``, ``m`` the point's 납입기간 in months, formed here
    with the same expression in the same order, Python's ``math``, which no compiled
    projection cell may call, on the ``loglinear`` row of :func:`lapse_params`, so that
    every element is :mod:`~.Child_KR_S`'s float.  It is filled on the points whose basis
    is ``loglinear``, at ``u`` from 0 to ``m - 1``, the months ``Projection.lapse_rate``
    reads it at, its one reader, which takes the ultimate rate from 납입완료; every other
    element is NaN, padding no formula reads.  :func:`model_point_table` holds each
    납입기간 to the menu, 10 to 30 years, so ``m`` is at most 360, and :func:`lapse_params`
    the two rates above 0, the logarithm's domain.
    """
    table = model_point_table()
    tbl = lapse_params()
    bases = table["lapse_basis"].tolist()
    years = pd.to_numeric(table["prem_period_years"]).tolist()      # noqa: F821
    out = np.full((len(bases), 360), np.nan)                         # noqa: F821
    for i in range(len(bases)):
        if bases[i] != "loglinear":
            continue
        first = float(tbl.loc["loglinear", "first_year_rate"])
        completion = float(tbl.loc["loglinear", "completion_rate"])
        m = 12 * int(years[i])
        for u in range(0, m):
            frac = u / m
            out[i, u] = math.exp(math.log(first) + frac * (  # noqa: F821
                math.log(completion) - math.log(first)))             # noqa: F821
    return out


def av_build_count():
    """The number of keys of the 환급률 progression's ``build`` curve, through
    :func:`av_curves`, which checks the table first: an int, at least 1."""
    return int(len(av_curves().loc["build"]))


def av_build_keys():
    """The ``build`` curve's keys, durations in years, sorted: float64 [key]."""
    return np.asarray(av_curves().loc["build"].index, dtype="float64")  # noqa: F821


def av_build_values():
    """The ``build`` curve's 환급률 at each key, in the keys' order: float64 [key]."""
    return av_curves().loc["build"]["value"].to_numpy(dtype="float64")


def av_taper_count():
    """The number of keys of the 환급률 progression's ``taper`` curve, through
    :func:`av_curves`, which checks the table first: an int, at least 1."""
    return int(len(av_curves().loc["taper"]))


def av_taper_keys():
    """The ``taper`` curve's keys, fractions of the 보험기간 run off, sorted: float64
    [key]."""
    return np.asarray(av_curves().loc["taper"].index, dtype="float64")  # noqa: F821


def av_taper_values():
    """The ``taper`` curve's factor at each key, in the keys' order: float64 [key]."""
    return av_curves().loc["taper"]["value"].to_numpy(dtype="float64")


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

incidence_file = "incidence_table.csv"

basis_file = "basis_table.csv"

neonatal_file = "neonatal_table.csv"

lapse_table_file = "lapse_table.csv"

av_table_file = "av_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")

math = ("Module", "math")
