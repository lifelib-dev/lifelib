# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection of :mod:`~.Pension_KR_SEC`.

The nine input CSVs are read here, **once per model**, and referenced from
:mod:`~.Pension_KR_SEC.Projection` as ``data``. :mod:`~.Pension_KR_SEC.Projection` is
parameterized by ``idx``, the position of a model point in the table and in every vector
below, so each ``Projection[i]`` is a separate ItemSpace with its own cells cache; if the
readers lived there, every model point would re-read every file. Holding them in an
unparameterized Space reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/pension_savings/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Pension_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Six of the tables are Pension_KR_S's**, read in place: the mortality and anchor tables,
the lapse table, and the pricing, expense and tax bases. One copy of each serves both
models, so an edit to one reaches both. Three are this model's own, generated from
:mod:`~.Pension_KR_S` and its tables by ``tools/gen_sec_points.py``: the model point table,
``model_point_table_sec.csv``; the 공시이율 paths on the valuation clock,
``decl_rate_table_sec.csv``, :mod:`~.Pension_KR_S`'s scenarios and each restated or future
row's copy re-based to its month, each row keeping the scenario's ``provenance``; and the
최저보증이율 ladders, ``guar_rate_table_sec.csv``, :mod:`~.Pension_KR_S`'s ladder under a
key of its own, ``modal``, its ``provenance`` kept (KRLIB-SEC-PLAN.md KR5).
:mod:`~.Pension_KR_S`'s ``model_point_table.csv``, ``decl_rate_table.csv`` and
``guar_rate_table.csv`` sit beside them, and this model never opens them.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each file has a filename Reference, a
reader that reads it once, as the file holds it, and a cell that checks it before a value
of it is read:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        model_point_table()             model_point_table_sec.csv
mort_table_file         mort_table(), mort_rates()      mort_table.csv
mort_anchor_file        mort_anchor_table(),            mort_anchor_table.csv
                        mort_anchors()
lapse_table_file        lapse_table(), lapse_rates()    lapse_table.csv
decl_rate_file          decl_rate_table(),              decl_rate_table_sec.csv
                        decl_paths()
guar_rate_file          guar_rate_table(),              guar_rate_table_sec.csv
                        guar_ladders()
pricing_table_file      pricing_table(),                pricing_table.csv
                        pricing_values()
expense_table_file      expense_table(),                expense_table.csv
                        expense_values()
tax_table_file          tax_table(), tax_values()       tax_table.csv
======================  ==============================  ==========================

**The model point table is checked as it is read.** Its in-force interface is
``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and the opening
state of a contract in force: the annuitant's survival and the premiums paid on every
point in force; the 계약자적립액, the loan and the dividends in the deferral; and in payment
the 연금연액 struck at the 연금개시일, its 평가액, the survival to the 연금개시일 and the
vintage struck. Beside them, the basis the contract was issued on: its 공시이율 path, its
최저보증이율 ladder and its 연금사망률. :func:`model_point_table` refuses a table that lacks
a column a formula reads, repeats a ``point_id``, holds a count, a duration or a state no
contract can have, or a contract issued more than ``future_horizon_mth`` months after the
valuation date, 120 as shipped: future new business is written over a stated horizon, so
that no frame runs longer than the frame from issue plus that horizon. Set to 0, the
Reference refuses future new business altogether. It refuses, too, what
:mod:`~.Pension_KR_S` projects without a word, or refuses naming no point: a flag that is
not 0 or 1, which :mod:`~.Pension_KR_S` reads with ``bool``, a blank or a text ``"0"``
reading as on; a code outside its set; an age, a term or a count of years that is not a
whole number below ``2**53`` in size, which :mod:`~.Pension_KR_S` truncates with ``int``;
a 연금개시나이 that is not ``x + m + d``; a 납입기간, a certain period or a 보증지급기간 the
contract's menu does not write; a premium that is not a number above 0; a 추가납입 past its
200% cap or the contribution ceiling; a negative 해약공제액 or dividend, or a dividend on a
무배당 contract; a 납입유예 past its maximum or outside the premium term; and a path, a
ladder or a table the files do not hold. The checks run in turn, and the first that fails
raises, naming the missing column or every point that fails it. Whether a point is still
inside its frame at the valuation date, and whether the contract issues its ages, are rules
of the product, which ``Projection.proj_len`` checks against its own References.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``60.0`` is age 60, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, and a table
that leaves a key a projection reads uncovered. A value that is blank, text, infinite or
outside its range is refused, naming the file, the column and its lines, on every row a
formula can read, whether or not a shipped point reads it. A read below the mortality
table's first age, or of a 공시이율 path before its first month, is refused by the
``Projection`` cell that reads it, naming the point, where :mod:`~.Pension_KR_S`'s lookups
raised ``KeyError`` or an empty ``max()`` and named no point.

**The vectors.** The readers and their checks return what the files hold, and no
:mod:`~.Pension_KR_SEC.Projection` cell but ``model_point``, a reporting cell, and the
engine cells ``pricing_basis``, ``expense_basis``, ``tax_basis`` and ``mort_anchor``,
which no compiled cell calls, reads them. Every other reads the arrays below instead, one
element at a time, a model point's attribute being the element at its position,
``data.issue_age()[idx]``. That is what lets the model compile to C, as
``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or
float64, which compiles to a typed memoryview, never one of bools, objects or text, and
each count, extent and basis item is an int or a float.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.Pension_KR_S` reads each value: the sex into the row of the mortality
table, M 0 and F 1; the payout form into a flag, 1 on the 종신연금형; the vintage into
``Projection``'s codes ``ISSUE`` 0, ``COMMENCEMENT`` 1 and ``RATCHET`` 2; the vintage
struck into ``Projection``'s table codes, ``ANNUITANT_ISSUE`` 0 where it is the point's
issue table and ``ANNUITANT_REVISED`` 1 where it is ``annuitant_revised``, -1 where blank;
and the 해지 basis, the 공시이율 path, the ladder and the issue table each into its number
among its table's keys, in their sorted order, as the checks sort them. The opening state,
blank on the points that do not carry it, becomes values, 0.0 where blank, each read only
where :func:`model_point_table` holds it present (USLIB-SEC-PLAN.md R8). And each table
keyed by more than a number becomes an integer-indexed array or vector, held from its own
keys, never padded from 0 or sized by a key the file gives (KRLIB-SEC-PLAN.md §4, *Decided
at M2*, after JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*): the mortality table,
keyed by table, sex and age, is tabled by row, two to a table, ``2 table + sex``, each row
held from its own first age, so that the index is the attained age less that age, with
each row's terminal age and the five parameters of its law beside it; the 해지 table's
premium-paying steps, the ladders' floors and nothing else are held line by line, each
line's keys and value a vector, which ``Projection``'s readers scan as
:mod:`~.Pension_KR_S`'s ``max(k for k ...)`` matches its keys, the lines in the checks'
sorted order, and the paid-up and in-payment rates a vector by basis; the paths are held by
month of the valuation clock to the last month a frame reads, ``read_last_mth``; and the
pricing, expense and tax items are each a number of their own:

=================================  =======  ===============  ==============================
Cells                              dtype    Shape            From
=================================  =======  ===============  ==============================
point_id()                         int64    [point]          the table's index
sex_code()                         int64    [point]          ``sex``: 0 for M, 1 for F
issue_age()                        int64    [point]          ``issue_age``
premium_term_y()                   int64    [point]          ``premium_term_y``
defer_gap_y()                      int64    [point]          ``defer_gap_y``
annuity_start_age()                int64    [point]          ``annuity_start_age``
premium_pp()                       float64  [point]          ``premium_pp``
addl_prem_pp()                     float64  [point]          ``addl_prem_pp``
is_life_form()                     int64    [point]          ``payout_form``: 1 for
                                                             ``life_guar``, 0 for
                                                             ``certain``
payout_term_y()                    int64    [point]          ``payout_term_y``
guar_term_y()                      int64    [point]          ``guar_term_y``
vintage_code()                     int64    [point]          ``mort_vintage``: 0 for
                                                             ``issue``, 1 for
                                                             ``commencement``, 2 for
                                                             ``ratchet``
min_fund_on()                      int64    [point]          ``min_fund_on``
surr_chg_rate()                    float64  [point]          ``surr_chg_rate``
holiday_years()                    int64    [point]          ``holiday_years``
loan_on()                          int64    [point]          ``loan_on``
par()                              int64    [point]          ``par``
div_rate()                         float64  [point]          ``div_rate``
lapse_basis_code()                 int64    [point]          ``lapse_basis``: its number
                                                             among *lapse_table.csv*'s
                                                             bases
path_code()                        int64    [point]          ``decl_path_id``: its number
                                                             among
                                                             *decl_rate_table_sec.csv*'s
                                                             paths
ladder_code()                      int64    [point]          ``guar_ladder``: its number
                                                             among
                                                             *guar_rate_table_sec.csv*'s
                                                             ladders
mort_issue_row()                   int64    [point]          ``mort_table_issue``: its
                                                             number among
                                                             *mort_table.csv*'s tables
mort_table_struck_code()           int64    [point]          ``mort_table_struck``: 0 for
                                                             ``mort_table_issue``, 1 for
                                                             *mort_table.csv*'s
                                                             ``annuitant_revised``, -1
                                                             where blank
policy_count()                     float64  [point]          ``policy_count``
duration_mth()                     int64    [point]          ``duration_mth``
lives_if_init()                    float64  [point]          ``lives_if_init``
cum_prem_pp_init()                 float64  [point]          ``cum_prem_pp_init``, 0.0
                                                             where blank
av_pp_init()                       float64  [point]          ``av_pp_init``, 0.0 where
                                                             blank
loan_pp_init()                     float64  [point]          ``loan_pp_init``, 0.0 where
                                                             blank
div_acc_pp_init()                  float64  [point]          ``div_acc_pp_init``, 0.0 where
                                                             blank
annuity_amount_pp_init()           float64  [point]          ``annuity_amount_pp_init``,
                                                             0.0 where blank
annuity_fund_net_pp_init()         float64  [point]          ``annuity_fund_net_pp_init``,
                                                             0.0 where blank
surv_to_payout_init()              float64  [point]          ``surv_to_payout_init``, 0.0
                                                             where blank
mort_revised_row()                 int      scalar           *mort_table.csv*: the number
                                                             of ``annuitant_revised``, -1
                                                             where it holds none
mort_age_first()                   int64    [row]            *mort_table.csv*'s ``age``:
                                                             each table and sex's first,
                                                             -1 where it has none
mort_rate_array()                  float64  [row, age]       *mort_table.csv*'s
                                                             ``mort_rate``
omega_age_array()                  int64    [row]            *mort_anchor_table.csv*'s
                                                             ``omega_age``, -1 where none
law_a()                            float64  [row]            *mort_anchor_table.csv*'s
                                                             ``law_a``
law_b()                            float64  [row]            *mort_anchor_table.csv*'s
                                                             ``law_b``
law_c()                            float64  [row]            *mort_anchor_table.csv*'s
                                                             ``law_c``
law_setback()                      float64  [row]            *mort_anchor_table.csv*'s
                                                             ``age_setback``
law_improve()                      float64  [row]            *mort_anchor_table.csv*'s
                                                             ``improve_factor``
lapse_paid_up()                    float64  [basis]          *lapse_table.csv*'s
                                                             ``paid_up`` ``lapse_rate`` at
                                                             ``from_year`` 0
lapse_in_payment()                 float64  [basis]          *lapse_table.csv*'s
                                                             ``in_payment`` ``lapse_rate``
                                                             at ``from_year`` 0
lapse_step_count()                 int      scalar           *lapse_table.csv*, checked
lapse_step_basis()                 int64    [step]           ``basis``: its number, as a
                                                             point's is numbered
lapse_step_from()                  int64    [step]           ``from_year``
lapse_step_rate()                  float64  [step]           ``lapse_rate``
decl_path_last()                   int      scalar           ``read_last_mth``, checked
decl_path_array()                  float64  [path, month]    *decl_rate_table_sec.csv*'s
                                                             ``decl_rate`` by ``from_mth``
decl_path_first()                  int64    [path]           *decl_rate_table_sec.csv*'s
                                                             ``from_mth``: each path's
                                                             first
decl_path_beyond()                 int64    [path]           *decl_rate_table_sec.csv*'s
                                                             ``from_mth``: each path's
                                                             first move past
                                                             ``read_last_mth``, -1 where
                                                             none
ladder_line_count()                int      scalar           *guar_rate_table_sec.csv*,
                                                             checked
ladder_line_ladder()               int64    [line]           ``guar_ladder``: its number,
                                                             as a point's is numbered
ladder_line_from()                 int64    [line]           ``from_year``
ladder_line_rate()                 float64  [line]           ``min_guar_rate``
prem_freq()                        int      scalar           *pricing_table.csv*'s
                                                             ``prem_freq``
annuity_freq()                     int      scalar           *pricing_table.csv*'s
                                                             ``annuity_freq``
prem_int_rate()                    float    scalar           *pricing_table.csv*'s
                                                             ``prem_int_rate``
avg_decl_rate()                    float    scalar           *pricing_table.csv*'s
                                                             ``avg_decl_rate``
acq_charge_rate()                  float    scalar           *pricing_table.csv*'s
                                                             ``acq_charge_rate``
acq_charge_years()                 int      scalar           *pricing_table.csv*'s
                                                             ``acq_charge_years``
maint_charge_rate()                float    scalar           *pricing_table.csv*'s
                                                             ``maint_charge_rate``
maint_charge_rate_paid_up()        float    scalar           *pricing_table.csv*'s
                                                             ``maint_charge_rate_paid_up``
addl_charge_rate()                 float    scalar           *pricing_table.csv*'s
                                                             ``addl_charge_rate``
annuity_charge_rate()              float    scalar           *pricing_table.csv*'s
                                                             ``annuity_charge_rate``
min_fund_ratio()                   float    scalar           *pricing_table.csv*'s
                                                             ``min_fund_ratio``
mort_be_factor()                   float    scalar           *pricing_table.csv*'s
                                                             ``mort_be_factor``
surr_chg_years()                   int      scalar           *pricing_table.csv*'s
                                                             ``surr_chg_years``
surr_chg_cap_rate()                float    scalar           *pricing_table.csv*'s
                                                             ``surr_chg_cap_rate``
surr_chg_cap_rate_par()            float    scalar           *pricing_table.csv*'s
                                                             ``surr_chg_cap_rate_par``
surr_chg_cap_term_cap()            int      scalar           *pricing_table.csv*'s
                                                             ``surr_chg_cap_term_cap``
surr_chg_cap_level_years()         int      scalar           *pricing_table.csv*'s
                                                             ``surr_chg_cap_level_years``
loan_rate()                        float    scalar           *pricing_table.csv*'s
                                                             ``loan_rate``
loan_draw_frac()                   float    scalar           *pricing_table.csv*'s
                                                             ``loan_draw_frac``
loan_draw_year()                   int      scalar           *pricing_table.csv*'s
                                                             ``loan_draw_year``
holiday_start_year()               int      scalar           *pricing_table.csv*'s
                                                             ``holiday_start_year``
div_int_rate()                     float    scalar           *pricing_table.csv*'s
                                                             ``div_int_rate``
expense_acq()                      float    scalar           *expense_table.csv*'s
                                                             ``expense_acq``
expense_maint_defer()              float    scalar           *expense_table.csv*'s
                                                             ``expense_maint_defer``
expense_maint_payout()             float    scalar           *expense_table.csv*'s
                                                             ``expense_maint_payout``
expense_claim()                    float    scalar           *expense_table.csv*'s
                                                             ``expense_claim``
inflation_rate()                   float    scalar           *expense_table.csv*'s
                                                             ``inflation_rate``
comm_init_rate()                   float    scalar           *expense_table.csv*'s
                                                             ``comm_init_rate``
comm_renewal_rate()                float    scalar           *expense_table.csv*'s
                                                             ``comm_renewal_rate``
credit_rate_low_income()           float    scalar           *tax_table.csv*'s
                                                             ``credit_rate_low_income``
credit_cap()                       float    scalar           *tax_table.csv*'s
                                                             ``credit_cap``
other_income_tax_rate()            float    scalar           *tax_table.csv*'s
                                                             ``other_income_tax_rate``
pension_tax_rate_under70()         float    scalar           *tax_table.csv*'s
                                                             ``pension_tax_rate_under70``
pension_tax_rate_70to79()          float    scalar           *tax_table.csv*'s
                                                             ``pension_tax_rate_70to79``
pension_tax_rate_80plus()          float    scalar           *tax_table.csv*'s
                                                             ``pension_tax_rate_80plus``
pension_tax_rate_life()            float    scalar           *tax_table.csv*'s
                                                             ``pension_tax_rate_life``
min_annuity_age()                  int      scalar           *tax_table.csv*'s
                                                             ``min_annuity_age``
min_account_years()                int      scalar           *tax_table.csv*'s
                                                             ``min_account_years``
limit_denominator_base()           int      scalar           *tax_table.csv*'s
                                                             ``limit_denominator_base``
limit_uplift()                     float    scalar           *tax_table.csv*'s
                                                             ``limit_uplift``
struck_unknown()                   float    scalar           NaN
=================================  =======  ===============  ==============================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Pension_KR_SEC.Projection`. The compiler types an array cell as a memoryview only
once it has seen that every use of it, in either Space, is an element read: one ``len()``,
slice, loop over it or numpy call on it anywhere, and the cell compiles as a Python object.
So an array derived here reads the table's column, never another cell's array, and a width
comes from a table, a count cell or ``read_last_mth``.

**The paths are held to the last month a frame reads.** ``read_last_mth``, 1,573, is the
last element of ``Projection``'s ``t`` cache, ``12 * (omega_age_max - issue_age_min + 1) +
future_horizon_mth + 1``, derived in ``spec_sec.py``, since ``Data`` cannot read
``Projection``'s References; a test holds it to the spec, and a change to one of the three
needs it derived again. :func:`decl_path_array` holds each path by month of the valuation
clock to it, filled by slices, the level in force there carried to the end, as
:mod:`~.Pension_KR_S`'s step function carries it, and a row past it, which
:func:`decl_paths` checks as it checks every other, is held nowhere: so a month the file
gives far ahead, which no frame reaches, neither widens the array nor refuses a point.
``Projection.decl_rate`` reads every month past it at it, and ``Projection.proj_len``
refuses a frame that would read a path at a month past it where the path moves,
:func:`decl_path_beyond`, which no frame does as shipped.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53`` in
size, when :func:`point_id` is first read, as a refusal reads it; and an age, a term, a
count of years or a duration that is not a whole number below ``2**53`` in size, by
:func:`model_point_table` itself, which numpy would otherwise cast to the least int64
without a word, and whose fraction :mod:`~.Pension_KR_S`'s ``int`` cuts off; and
``future_horizon_mth``, the one bound of the table, and ``read_last_mth``, the paths', where
either is not a whole number of months, which the compiled model's int would cut; and
``holiday_max_years_max``, 3, the bound of the pricing table's ``holiday_max_years``, where
it is not a whole number of years, 0 or more, by :func:`pricing_values`.

**The longest 납입유예 is a Reference.** ``holiday_max_years_max``, 3, the product's "up to
three spells of one year during the premium term" (the pricing item's provenance [S8]),
bounds the pricing table's ``holiday_max_years``, which :func:`pricing_values` refuses past
it by file and line: a 납입유예 lengthens a 확정기간연금형 frame from issue,
``12 (Y - x + h + k)``, and ``spec_sec.py`` sizes every cache from the frames the
References bound, the certain form's at most ``annuity_start_age_max +
holiday_max_years_max - issue_age_min + 20`` years from issue, 103 as shipped, inside the
life form's 121. A longer bound needs the caches derived again (KRLIB-SEC-PLAN.md §4, after
JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*: an input that
lengthens cover is bounded by a Reference).

.. rubric:: The mortality table is a construction, not a copy

As in :mod:`~.Pension_KR_S`: **no Korean industry mortality table is public.** The
경험생명표 is produced by 보험개발원 and released only as summary statistics
[REG-R33], so ``mort_table.csv`` is a **[std]** Makeham construction on the annuitant basis,
fitted to the six annuitant rates two carriers publish in their 상품요약서 [S1] [S7] and to
the annuity factors one published illustration implies [S2], with a female table set back
four years and a revised vintage at 0.85 times the issue one. Its recipe is
``mort_anchor_table.csv``, which ``Projection.check_mort_law`` re-derives the rates from;
:func:`mort_anchors` holds the recipe to the domain on which that law yields a number at
every age a point reads.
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

    Indexed by ``point_id``.  The in-force interface is ``policy_count``, the contracts the
    point stands for at the valuation date, and ``duration_mth``, the completed policy
    months then, as in ``basiclife.BasicTerm_SE``, and the opening state of a contract in
    force, per policy, measured at the valuation instant, the start of month 0, before any
    month-0 event.  ``n`` below is the 연금개시일's policy month, ``12 (annuity_start_age -
    issue_age + holiday_years)``, and ``g`` the 보증지급기간 in years.  The rest are
    :mod:`~.Pension_KR_S`'s columns, ``rate_scenario`` renamed ``decl_path_id`` for the path
    it now names, but ``pols_if_init``, which ``policy_count`` replaces; and ``policy_id``,
    ``row_kind``, ``source_policy_id`` and ``source_mth``, which label the point or record
    where the generator took each shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` first;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a contract in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no contract is issued more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a horizon that is not a finite
       whole number of months, 0 or more, is itself refused (KRLIB-SEC-PLAN.md §4, after
       JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*);
    6. ``min_fund_on``, ``loan_on`` and ``par`` are each 0 or 1, read by value:
       :mod:`~.Pension_KR_S` reads each with ``bool``, which reads a blank as on, and one
       text value in a column makes ``"0"`` read as on;
    7. ``sex`` is M or F, ``payout_form`` ``life_guar`` or ``certain``, ``mort_vintage``
       ``issue``, ``commencement`` or ``ratchet``, and ``lapse_basis`` ``pension`` or
       ``savings``;
    8. ``issue_age``, ``premium_term_y``, ``defer_gap_y``, ``annuity_start_age``,
       ``payout_term_y``, ``guar_term_y`` and ``holiday_years`` are whole numbers, 0 or
       more, below ``2**53`` in size: :mod:`~.Pension_KR_S` reads each with ``int``, which
       truncates 40.5 to 40;
    9. ``annuity_start_age`` is ``issue_age + premium_term_y + defer_gap_y``, which
       :mod:`~.Pension_KR_S` refuses otherwise naming no point;
    10. the menus (``product-spec.md``): a ``premium_term_y`` of 5, 10, 15 or 20 years, or
        전기납, the whole deferral, ``defer_gap_y`` 0, of at least 5 years; on a
        확정기간연금형 point a ``payout_term_y`` of 10, 15 or 20 years, which at 0 divides by
        zero in :mod:`~.Pension_KR_S`; and on a 종신연금형 point a ``guar_term_y`` of 10 or
        20 years;
    11. ``premium_pp`` is a number above 0 and ``addl_prem_pp`` a number, 0 or more, at
        most ``addl_prem_cap_ratio`` times ``premium_pp``, and the two together at most
        the ``contribution_ceiling``, both of which :mod:`~.Pension_KR_S` refuses naming
        no point;
    12. ``surr_chg_rate`` and ``div_rate`` are each a number, 0 or more, and ``div_rate``
        is 0 on a 무배당 point, ``par`` 0, which :mod:`~.Pension_KR_S` refuses naming no
        point, and on a blank reads as declared;
    13. ``holiday_years`` is at most ``holiday_max_years``, which :mod:`~.Pension_KR_S`
        refuses naming no point, and on a point with a 납입유예 the holiday falls inside
        the premium term, ``holiday_start_year`` at most ``premium_term_y``, where
        :mod:`~.Pension_KR_S` would collect premiums past the term;
    14. ``lives_if_init`` is a number from 0 to 1 on every point, exactly 1 on a point not
        yet in force, and above 0 on a 종신연금형 point valued past its 보증지급기간,
        ``duration_mth >= n + 12 g``, whose count the survival is divided by there: an
        annuitant dead past the guarantee owes nothing; and above 0 on a contract in force
        at or before its 연금개시일, ``0 < duration_mth <= n``, on a 종신연금형 point, whose
        count :mod:`~.Pension_KR_S` divides by the survival to the 연금개시일 in every month
        from it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*), and on any point
        counting contracts, a survival of 0 holding none in :mod:`~.Pension_KR_S`, whose
        count through the deferral is the survival times the surrenders' survival: only a
        확정기간연금형 point counting none may carry a survival of 0 there, which its
        instalments do not divide by;
    15. ``cum_prem_pp_init`` is a number, 0 or more, on a contract in force,
        ``duration_mth`` above 0, and blank on one not yet in force; and it lies, to 1e-12
        of itself, between the premiums of the months a 납입유예 cannot have suspended,
        ``(P + Pa) / 12 x max(0, min(d, 12 (m + h)) - 12 h)``, and those of every month
        since issue within the premium term, ``(P + Pa) / 12 x min(d, 12 m)``: no state
        :mod:`~.Pension_KR_S` reaches lies outside, whatever year the model-wide
        ``holiday_start_year`` puts the 납입유예 in;
    16. ``av_pp_init`` is a finite number on a contract in force at or before its
        연금개시일, ``0 < duration_mth <= n``, and blank on every other: a 납입유예 the fund
        cannot bear takes it below 0 in :mod:`~.Pension_KR_S`, which does not end the
        holiday early, and the state is accepted as reached;
    17. ``loan_pp_init`` is a number, 0 or more, on a 보험계약대출 point valued after the
        draw and at or before its 연금개시일, ``12 loan_draw_year < duration_mth <= n``,
        and blank on every other;
    18. ``div_acc_pp_init`` is a finite number on a 배당 point in force at or before its
        연금개시일, and blank on every other; and 0 where its ``div_rate`` is 0, which
        declares none, or where it has been in force one month, the dividend of month 0
        being declared on a fund that opens at nil;
    19. ``annuity_amount_pp_init`` and ``annuity_fund_net_pp_init`` are each a number, 0
        or more, on a contract valued after its 연금개시일, ``duration_mth > n``, history no
        table of today rebuilds (UKLIB-SEC-PLAN.md K14), and blank on every other; and the
        annuity is 0 where its 평가액 is 0, the 연금연액 being struck from the 평가액 by a
        factor (:mod:`~.Pension_KR_S`'s ``F_net / adue x (1 - c)``); an annuity of 0 on a
        평가액 above 0 is history S reaches, under an annuity charge of 1 or a credited rate
        at the switch near -1, whose factor overflows.  The 평가액 is at least
        ``min_fund_ratio`` times ``cum_prem_pp_init``, less 1e-12 of it, on a point whose
        100.1% floor applies, ``min_fund_on`` 1, and that carries no loan and no dividend,
        ``loan_on`` 0 and ``par`` 0: :mod:`~.Pension_KR_S` strikes it there as the fund at
        its floor, ``max(av, min_fund_ratio x cum_prem)``, and no premium moves the
        premiums paid after the 연금개시일; on a 배당 or a loan point no such bound holds,
        a 납입유예's charges taking the dividends below 0 and the loan netting against the
        fund.  And the annuity is at most what its 평가액 can strike, ``12 (1 - c)`` times
        it on a 확정기간연금형 point and ``24/13 (1 - c)`` times it on a 종신연금형 point,
        ``c`` the ``annuity_charge_rate``, to 1e-12 of it: the certain factor is at least
        a twelfth, its first instalment's term, and the life factor at least 13/24, its
        first year less the ``(f - 1) / (2f)`` correction, each met only as the credited
        rate at the switch grows without bound;
    20. ``surv_to_payout_init`` is a number above 0 and at most 1, and at least
        ``lives_if_init``, survival only falling, on a 종신연금형 point valued after its
        연금개시일 inside its 보증지급기간, ``n < duration_mth < n + 12 g``, and blank on
        every other;
    21. ``mort_table_struck`` is set on a ``ratchet`` 종신연금형 point valued after its
        연금개시일, to ``mort_table_issue`` or ``annuitant_revised``, the two the ratchet
        strikes between, and blank on every other;
    22. each point's ``lapse_basis`` is a basis of :func:`lapse_rates`; its
        ``decl_path_id`` a path of :func:`decl_paths`; its ``guar_ladder`` a ladder of
        :func:`guar_ladders`; and each annuitant table it reads, ``mort_table_issue``,
        ``annuitant_revised`` on a ``commencement`` or ``ratchet`` point and
        ``mort_table_struck`` where set, a table :func:`mort_anchors` holds for its sex.
        So reading the table reads the lapse, path, ladder, mortality and anchor tables,
        each checked, and the pricing and tax tables, which rules 11, 13, 17, 19, 23 to 25
        read;
    23. on a 종신연금형 point valued at or before its 연금개시일, on the ``issue`` vintage
        or the ``commencement`` one, ``mort_be_factor`` times the rate of the table its
        deferral reads, ``mort_table_issue`` or ``annuitant_revised``, is below 1 at every
        age the deferral reads, from the attained age at the valuation date to the one
        before ``annuity_age_eff()``: at 1 or more the survival falls to 0 by the
        연금개시일, which :mod:`~.Pension_KR_S` divides every payout month's count by,
        raising its unnamed ``ZeroDivisionError`` (JPLIB-SEC-PLAN.md §4, *Decided at the
        review of M18*).  On a ``ratchet`` point the projection decides the table at the
        연금개시일, and on a survival that underflows there the projection alone decides
        it, so each keeps :mod:`~.Pension_KR_S`'s own words, raised by
        ``Projection.pols_if_at``;
    24. on a point valued at or before its 연금개시일, the credited rate there, the
        greater of its path's 공시이율 at month ``n - duration_mth`` and its ladder's
        floor at policy year ``n / 12``, leaves each annuity factor's divisor above 0, as
        :mod:`~.Pension_KR_S` divides by it naming nothing: on a 확정기간연금형 point a rate
        above 0 at which ``d^(12) = f (1 - (1 - i / (1 + i)) ** (1 / f))`` rounds to 0,
        and on a 종신연금형 point one at which ``(1 + i) ** j`` underflows to 0 by the
        table's terminal age, ``j`` to ``omega - annuity_age_eff()``, on each table the
        factor reads, both on a ``ratchet`` point, are refused, a rate below 0 alone
        bringing a power below 1;
    25. the 평균공시이율, ``avg_decl_rate`` (the pricing table's), leaves ``(1 +
        avg_decl_rate) ** s`` above 0 at every year ``s`` of the 계약체결비용 within the
        point's premium term, ``s`` below ``min(premium_term_y, acq_charge_years)``: the
        표준해약공제액's 별표 14 주6 deduction divides the acquisition amount by it, and a rate
        just above -1 takes a power past the least float to 0, where
        :mod:`~.Pension_KR_S` divides by zero naming nothing (M20, the C step's reading of
        every ``**`` against the frame's domains).
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    read = ("point_id", "policy_count", "duration_mth", "sex", "issue_age",
            "premium_term_y", "defer_gap_y", "annuity_start_age", "premium_pp",
            "addl_prem_pp", "payout_form", "payout_term_y", "guar_term_y", "mort_vintage",
            "min_fund_on", "surr_chg_rate", "holiday_years", "loan_on", "par", "div_rate",
            "lapse_basis", "decl_path_id", "guar_ladder", "mort_table_issue",
            "lives_if_init", "cum_prem_pp_init", "av_pp_init", "loan_pp_init",
            "div_acc_pp_init", "annuity_amount_pp_init", "annuity_fund_net_pp_init",
            "surv_to_payout_init", "mort_table_struck")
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
    decl_path_last()
    bad = table.index[months < -horizon].tolist()
    if bad and horizon == 0:
        raise ValueError(f"{name}: duration_mth must be 0 or more: this model takes no "
                         f"future new business; it is not at point_id {bad}")
    if bad:
        raise ValueError(f"{name}: duration_mth must be -{int(horizon)} or more, a "
                         f"contract issued at most {int(horizon)} months after the "
                         f"valuation date; it is not at point_id {bad}")
    for column in ("min_fund_on", "loan_on", "par"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v == 0) | (v == 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or 1; it is not at point_id "
                             f"{bad}")
    for column, codes in (("sex", ("M", "F")),
                          ("payout_form", ("life_guar", "certain")),
                          ("mort_vintage", ("issue", "commencement", "ratchet")),
                          ("lapse_basis", ("pension", "savings"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    ints = {}
    for column in ("issue_age", "premium_term_y", "defer_gap_y", "annuity_start_age",
                   "payout_term_y", "guar_term_y", "holiday_years"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v % 1 == 0))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number, 0 or more; it is "
                             f"not at point_id {bad}")
        bad = table.index[~(v < 2.0 ** 53)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not at "
                             f"point_id {bad}")
        ints[column] = v.astype("int64")
    x, m, d = ints["issue_age"], ints["premium_term_y"], ints["defer_gap_y"]
    bad = table.index[~(ints["annuity_start_age"] == x + m + d)].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_start_age must be issue_age + premium_term_y + "
                         f"defer_gap_y; it is not at point_id {bad}")
    bad = table.index[~(m.isin((5, 10, 15, 20)) | ((d == 0) & (m >= 5)))].tolist()
    if bad:
        raise ValueError(f"{name}: premium_term_y must be 5, 10, 15 or 20 years, or the "
                         f"whole deferral, jeongi nap, defer_gap_y 0, of 5 years or more; "
                         f"it is not at point_id {bad}")
    certain = table["payout_form"] == "certain"
    bad = table.index[certain & ~ints["payout_term_y"].isin((10, 15, 20))].tolist()
    if bad:
        raise ValueError(f"{name}: payout_term_y must be 10, 15 or 20 years on a "
                         f"hwakjeong gigan yeongeum-hyeong point; it is not at point_id "
                         f"{bad}")
    g = ints["guar_term_y"]
    bad = table.index[~certain & ~g.isin((10, 20))].tolist()
    if bad:
        raise ValueError(f"{name}: guar_term_y must be 10 or 20 years on a jongsin "
                         f"yeongeum-hyeong point; it is not at point_id {bad}")
    pricing = pricing_values()
    taxes = tax_values()
    premium = pd.to_numeric(table["premium_pp"], errors="coerce")    # noqa: F821
    bad = table.index[~((premium > 0) & (premium < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: premium_pp must be a number above 0; it is not at "
                         f"point_id {bad}")
    addl = pd.to_numeric(table["addl_prem_pp"], errors="coerce")     # noqa: F821
    bad = table.index[~((addl >= 0) & (addl < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: addl_prem_pp must be a number, 0 or more; it is not at "
                         f"point_id {bad}")
    cap = float(pricing.loc["addl_prem_cap_ratio", "value"])
    bad = table.index[addl > cap * premium].tolist()
    if bad:
        raise ValueError(f"{name}: addl_prem_pp must be at most addl_prem_cap_ratio, "
                         f"{cap}, times premium_pp; it is not at point_id {bad}")
    ceiling = float(taxes.loc["contribution_ceiling", "value"])
    bad = table.index[addl + premium > ceiling].tolist()
    if bad:
        raise ValueError(f"{name}: premium_pp + addl_prem_pp must be at most the "
                         f"contribution_ceiling, {ceiling}; it is not at point_id {bad}")
    for column in ("surr_chg_rate", "div_rate"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, 0 or more; it is not "
                             f"at point_id {bad}")
    div = pd.to_numeric(table["div_rate"], errors="coerce")          # noqa: F821
    par = pd.to_numeric(table["par"], errors="coerce") == 1          # noqa: F821
    bad = table.index[~par & (div != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: div_rate must be 0 on a mubaedang point, par 0; it is "
                         f"not at point_id {bad}")
    h = ints["holiday_years"]
    longest = float(pricing.loc["holiday_max_years", "value"])
    bad = table.index[h > longest].tolist()
    if bad:
        raise ValueError(f"{name}: holiday_years must be at most holiday_max_years, "
                         f"{int(longest)}; it is not at point_id {bad}")
    holiday_from = float(pricing.loc["holiday_start_year", "value"])
    bad = table.index[(h > 0) & (m < holiday_from)].tolist()
    if bad:
        raise ValueError(f"{name}: a napip yuye must fall inside the premium term, "
                         f"holiday_start_year, {int(holiday_from)}, at most premium_term_y; "
                         f"it does not at point_id {bad}")
    n = 12 * (ints["annuity_start_age"] - x + h)
    in_force = months > 0
    deferral = in_force & (months <= n)
    payout = months > n
    life = ~certain
    lives = pd.to_numeric(table["lives_if_init"], errors="coerce")   # noqa: F821
    bad = table.index[~((lives >= 0) & (lives <= 1))].tolist()
    if bad:
        raise ValueError(f"{name}: lives_if_init must be a number from 0 to 1; it is not "
                         f"at point_id {bad}")
    bad = table.index[~in_force & (lives != 1)].tolist()
    if bad:
        raise ValueError(f"{name}: lives_if_init must be 1 on a contract not yet in "
                         f"force; it is not at point_id {bad}")
    bad = table.index[life & (months >= n + 12 * g) & ~(lives > 0)].tolist()
    if bad:
        raise ValueError(f"{name}: lives_if_init must be above 0 on a jongsin "
                         f"yeongeum-hyeong point valued past its bojeung jigeup gigan, "
                         f"whose count it divides; it is not at point_id {bad}")
    bad = table.index[deferral & (life | (count > 0)) & ~(lives > 0)].tolist()
    if bad:
        raise ValueError(f"{name}: lives_if_init must be above 0 on a contract in force at "
                         f"or before its yeongeum gaesiil, on a jongsin yeongeum-hyeong "
                         f"point, whose count is divided by the survival to the yeongeum "
                         f"gaesiil, and on any point counting contracts, a survival of 0 "
                         f"holding none; it is not at point_id {bad}")
    paid = pd.to_numeric(table["cum_prem_pp_init"], errors="coerce")  # noqa: F821
    bad = table.index[in_force & ~((paid >= 0) & (paid < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: cum_prem_pp_init must be a number, 0 or more, on a "
                         f"contract in force; it is not at point_id {bad}")
    instalment = (premium + addl) / 12.0
    most = instalment * months.clip(upper=12 * m)
    least = instalment * (months.clip(upper=12 * (m + h)) - 12 * h).clip(lower=0)
    bad = table.index[in_force & ~((paid <= most * (1.0 + 1e-12))
                                   & (paid >= least * (1.0 - 1e-12)))].tolist()
    if bad:
        raise ValueError(f"{name}: cum_prem_pp_init must lie between the premiums of the "
                         f"months a napip yuye cannot have suspended and those of every "
                         f"month since issue within the premium term, to 1e-12; it does "
                         f"not at point_id {bad}")
    bad = table.index[~in_force & table["cum_prem_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: cum_prem_pp_init must be blank on a contract not yet "
                         f"in force, whose premiums paid open at nil; it is not at "
                         f"point_id {bad}")
    fund = pd.to_numeric(table["av_pp_init"], errors="coerce")       # noqa: F821
    bad = table.index[deferral & ~(fund - fund == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: av_pp_init must be a finite number on a contract in "
                         f"force at or before its yeongeum gaesiil; it is not at "
                         f"point_id {bad}")
    bad = table.index[~deferral & table["av_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: av_pp_init must be blank but on a contract in force at "
                         f"or before its yeongeum gaesiil; it is not at point_id {bad}")
    draw = 12 * int(float(pricing.loc["loan_draw_year", "value"]))
    loan_on = pd.to_numeric(table["loan_on"], errors="coerce") == 1  # noqa: F821
    drawn = loan_on & (months > draw) & (months <= n)
    loan = pd.to_numeric(table["loan_pp_init"], errors="coerce")     # noqa: F821
    bad = table.index[drawn & ~((loan >= 0) & (loan < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: loan_pp_init must be a number, 0 or more, on a loan "
                         f"point valued after the draw and at or before its yeongeum "
                         f"gaesiil; it is not at point_id {bad}")
    bad = table.index[~drawn & table["loan_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: loan_pp_init must be blank but on a loan point valued "
                         f"after the draw and at or before its yeongeum gaesiil; it is "
                         f"not at point_id {bad}")
    declared = par & deferral
    acc = pd.to_numeric(table["div_acc_pp_init"], errors="coerce")   # noqa: F821
    bad = table.index[declared & ~(acc - acc == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: div_acc_pp_init must be a finite number on a baedang "
                         f"point in force at or before its yeongeum gaesiil; it is not at "
                         f"point_id {bad}")
    bad = table.index[declared & ((div == 0) | (months == 1)) & (acc != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: div_acc_pp_init must be 0 on a baedang point whose "
                         f"div_rate is 0, which declares none, or in force one month, "
                         f"whose fund opened at nil; it is not at point_id {bad}")
    bad = table.index[~declared & table["div_acc_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: div_acc_pp_init must be blank but on a baedang point "
                         f"in force at or before its yeongeum gaesiil; it is not at "
                         f"point_id {bad}")
    for column in ("annuity_amount_pp_init", "annuity_fund_net_pp_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[payout & ~((v >= 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, 0 or more, on a "
                             f"contract valued after its yeongeum gaesiil; it is not at "
                             f"point_id {bad}")
        bad = table.index[~payout & table[column].notna()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be blank but on a contract valued "
                             f"after its yeongeum gaesiil; it is not at point_id {bad}")
    amount = pd.to_numeric(table["annuity_amount_pp_init"], errors="coerce")  # noqa: F821
    net = pd.to_numeric(table["annuity_fund_net_pp_init"], errors="coerce")   # noqa: F821
    bad = table.index[payout & (net == 0) & (amount != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_amount_pp_init must be 0 where "
                         f"annuity_fund_net_pp_init is 0, the yeongeon-aek being struck "
                         f"from the pyeonggaaek; it is not at point_id {bad}")
    floor_on = pd.to_numeric(table["min_fund_on"], errors="coerce") == 1  # noqa: F821
    ratio = float(pricing.loc["min_fund_ratio", "value"])
    bad = table.index[payout & floor_on & ~loan_on & ~par
                      & (net < ratio * paid * (1.0 - 1e-12))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_fund_net_pp_init must be at least "
                         f"min_fund_ratio, {ratio}, times cum_prem_pp_init, to 1e-12, on a "
                         f"contract valued after its yeongeum gaesiil whose floor applies, "
                         f"min_fund_on 1, with no loan and no dividend, loan_on 0 and par "
                         f"0; it is not at point_id {bad}")
    charge = float(pricing.loc["annuity_charge_rate", "value"])
    scale = certain.map({True: 12.0, False: 24.0 / 13.0})
    bad = table.index[payout & (amount > net * (scale * (1.0 - charge))
                                * (1.0 + 1e-12))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_amount_pp_init must be at most what its "
                         f"annuity_fund_net_pp_init can strike, 12 times it on a hwakjeong "
                         f"gigan yeongeum-hyeong point and 24/13 times it on a jongsin "
                         f"yeongeum-hyeong point, less the annuity_charge_rate, {charge}, "
                         f"to 1e-12; it is not at point_id {bad}")
    guaranteed = life & payout & (months < n + 12 * g)
    surv = pd.to_numeric(table["surv_to_payout_init"], errors="coerce")  # noqa: F821
    bad = table.index[guaranteed & ~((surv > 0) & (surv <= 1)
                                     & (surv >= lives))].tolist()
    if bad:
        raise ValueError(f"{name}: surv_to_payout_init must be a number above 0, at most "
                         f"1 and at least lives_if_init on a jongsin yeongeum-hyeong point "
                         f"valued inside its bojeung jigeup gigan; it is not at point_id "
                         f"{bad}")
    bad = table.index[~guaranteed & table["surv_to_payout_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: surv_to_payout_init must be blank but on a jongsin "
                         f"yeongeum-hyeong point valued inside its bojeung jigeup gigan; "
                         f"it is not at point_id {bad}")
    ratchet = (table["mort_vintage"] == "ratchet") & life & payout
    bad = table.index[ratchet & table["mort_table_struck"].isna()].tolist()
    if bad:
        raise ValueError(f"{name}: mort_table_struck must be set on a ratchet jongsin "
                         f"yeongeum-hyeong point valued after its yeongeum gaesiil; it is "
                         f"not at point_id {bad}")
    struck = table["mort_table_struck"]
    bad = table.index[ratchet & ~((struck == table["mort_table_issue"])
                                  | (struck == "annuitant_revised"))].tolist()
    if bad:
        raise ValueError(f"{name}: mort_table_struck must be mort_table_issue or "
                         f"annuitant_revised, the two the ratchet strikes between; it is "
                         f"not at point_id {bad}")
    bad = table.index[~ratchet & table["mort_table_struck"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: mort_table_struck must be blank but on a ratchet "
                         f"jongsin yeongeum-hyeong point valued after its yeongeum "
                         f"gaesiil; it is not at point_id {bad}")
    # join keys, last
    bases = set(lapse_rates().index.get_level_values("basis"))
    bad = table.index[~table["lapse_basis"].isin(bases)].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_basis must be a basis of {lapse_table_file}; it "
                         f"is not at point_id {bad}")                # noqa: F821
    paths = set(decl_paths().index.get_level_values("decl_path_id"))
    bad = table.index[~table["decl_path_id"].isin(paths)].tolist()
    if bad:
        raise ValueError(f"{name}: decl_path_id must be a path of {decl_rate_file}; it "
                         f"is not at point_id {bad}")                # noqa: F821
    ladders = set(guar_ladders().index.get_level_values("guar_ladder"))
    bad = table.index[~table["guar_ladder"].isin(ladders)].tolist()
    if bad:
        raise ValueError(f"{name}: guar_ladder must be a ladder of {guar_rate_file}; it "
                         f"is not at point_id {bad}")                # noqa: F821
    held = ({(t, s) for t, s, _ in mort_rates().index}
            & {(t, s) for t, s, _ in mort_anchors().index})
    revised = table["mort_vintage"] != "issue"
    bad = [label for label in table.index
           if (table.at[label, "mort_table_issue"], table.at[label, "sex"]) not in held
           or (revised[label]
               and ("annuitant_revised", table.at[label, "sex"]) not in held)
           or (ratchet[label]
               and (table.at[label, "mort_table_struck"], table.at[label, "sex"])
               not in held)]
    if bad:
        raise ValueError(f"{name}: each annuitant table a point reads, mort_table_issue, "
                         f"annuitant_revised on a commencement or ratchet point and "
                         f"mort_table_struck where set, must be a table of "
                         f"{mort_table_file} and {mort_anchor_file} for the point's sex; "
                         f"it is not at point_id {bad}")             # noqa: F821
    # the zero divisors the tables and the point decide, which Pension_KR_S raises unnamed
    factor = float(pricing.loc["mort_be_factor", "value"])
    rates = {key: float(v) for key, v in mort_rates()["mort_rate"].items()}
    omegas = {(t, s): int(v) for (t, s, item), v in mort_anchors()["value"].items()
              if item == "omega_age"}
    vintage = table["mort_vintage"]
    deferred = months <= n
    bad = []
    for label in table.index[life & deferred & (vintage != "ratchet")]:
        tbl = (table.at[label, "mort_table_issue"] if vintage[label] == "issue"
               else "annuitant_revised")
        sex = table.at[label, "sex"]
        first_age = int(x[label]) + max(int(months[label]), 0) // 12
        stop_age = min(int(x[label]) + int(n[label]) // 12, omegas[(tbl, sex)])
        if any(factor * rates[(tbl, sex, age)] >= 1.0
               for age in range(first_age, stop_age) if (tbl, sex, age) in rates):
            bad.append(label)
    if bad:
        raise ValueError(f"{name}: mort_be_factor, {factor}, times the rate of the table "
                         f"a jongsin yeongeum-hyeong point's deferral reads must be below "
                         f"1 at every age it reads, the survival to the yeongeum gaesiil, "
                         f"which its count is divided by from there, falling to 0 "
                         f"otherwise; it is not at point_id {bad}")
    path_of, ladder_of = {}, {}
    for (path, month), rate in decl_paths()["decl_rate"].items():
        path_of.setdefault(path, []).append((month, float(rate)))
    for (ladder, year), rate in guar_ladders()["min_guar_rate"].items():
        ladder_of.setdefault(ladder, []).append((year, float(rate)))
    f = int(float(pricing.loc["annuity_freq", "value"]))
    certain_bad, life_bad = [], []
    for label in table.index[deferred]:
        at = int(n[label]) - int(months[label])
        held = [(month, rate) for month, rate in path_of[table.at[label, "decl_path_id"]]
                if month <= at]
        if not held:
            continue
        year = int(n[label]) // 12
        floor = max((y, rate) for y, rate in ladder_of[table.at[label, "guar_ladder"]]
                    if y <= year)[1]
        i = max(max(held)[1], floor)
        if certain[label]:
            if i > 0.0 and f * (1.0 - (1.0 - i / (1.0 + i)) ** (1.0 / f)) == 0.0:
                certain_bad.append(label)
            continue
        x0 = int(x[label]) + int(n[label]) // 12
        sex = table.at[label, "sex"]
        read = {"issue": [table.at[label, "mort_table_issue"]],
                "commencement": ["annuitant_revised"],
                "ratchet": [table.at[label, "mort_table_issue"], "annuitant_revised"]}
        if i < 0.0 and any(omegas[(tbl, sex)] >= x0
                           and (1.0 + i) ** (omegas[(tbl, sex)] - x0) == 0.0
                           for tbl in read[vintage[label]]):
            life_bad.append(label)
    if certain_bad:
        raise ValueError(f"{name}: the credited rate at the yeongeum gaesiil, the greater "
                         f"of the decl_path_id's gongsi iyul and the guar_ladder's floor "
                         f"there, must leave the hwakjeong gigan yeongeum-hyeong factor's "
                         f"d^(12), which it divides by, above 0 where the rate is above 0; "
                         f"it does not at point_id {certain_bad}")
    if life_bad:
        raise ValueError(f"{name}: the credited rate at the yeongeum gaesiil, the greater "
                         f"of the decl_path_id's gongsi iyul and the guar_ladder's floor "
                         f"there, must leave (1 + i) ** j, which the jongsin "
                         f"yeongeum-hyeong factor divides by, above 0 at every year j to "
                         f"the terminal age of each table it reads; it does not at "
                         f"point_id {life_bad}")
    i_avg = float(pricing.loc["avg_decl_rate", "value"])
    acq_years = int(float(pricing.loc["acq_charge_years", "value"]))
    years = m.clip(upper=acq_years)
    bad = (table.index[(years > 0) & years.map(
        lambda k: i_avg < 0.0 and (1.0 + i_avg) ** (int(k) - 1) == 0.0)].tolist()
        if i_avg < 0.0 else [])
    if bad:
        raise ValueError(f"{name}: avg_decl_rate, {i_avg}, must leave (1 + avg_decl_rate) "
                         f"** s, which the pyojun haeyak gongjeaek's acquisition deduction "
                         f"divides by, above 0 at every year s of the acq_charge_years "
                         f"within the premium term; it does not at point_id {bad}")
    return table


def mort_table():
    """*mort_table.csv* as the file holds it, unsorted, on a default index.

    Row ``r`` is the file's line ``r + 2``, the header line 1, so that :func:`mort_rates`
    names a fault by the file's own lines.  The file is read here, once.
    """
    return pd.read_csv(input_dir() / mort_table_file)                # noqa: F821


def mort_rates():
    """The [std] annuitant mortality rates by table, sex and age, checked, indexed by
    ``table``, ``sex`` and ``age`` and sorted, as :mod:`~.Pension_KR_S` reads them.

    Two vintages live in the file under the ``table`` key: ``annuitant_issue``, the basis
    filed at 가입, and ``annuitant_revised``, the lighter table a 경험생명표 revision would
    produce.  The checks, in turn, each naming the file, the column and its lines:

    1. the columns ``table``, ``sex``, ``age`` and ``mort_rate`` are present;
    2. ``table`` is text and ``sex`` M or F;
    3. ``age`` is a whole number, 0 or more, below ``2**53`` in size;
    4. no ``(table, sex, age)`` appears twice;
    5. each table and sex's ages run without a gap from its first, the first age missing
       named;
    6. ``mort_rate`` is a number from 0 to 1.
    """
    name = mort_table_file                                           # noqa: F821
    lines = mort_table()
    for column in ("table", "sex", "age", "mort_rate"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    bad = (lines.index[~lines["table"].map(lambda v: isinstance(v, str))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: table must be text; it is not on line {bad}")
    bad = (lines.index[~lines["sex"].isin(("M", "F"))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    ages = pd.to_numeric(lines["age"], errors="coerce")              # noqa: F821
    bad = (lines.index[~((ages >= 0) & (ages % 1 == 0))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number, 0 or more; it is not on "
                         f"line {bad}")
    bad = (lines.index[~(ages < 2.0 ** 53)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: age must be below 2**53; it is not on line {bad}")
    keyed = lines.assign(age=ages.astype("int64"))
    twice = keyed.duplicated(["table", "sex", "age"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each (table, sex, age) must appear once; one appears "
                         f"twice on line {bad}")
    for (table, sex), group in keyed.groupby(["table", "sex"], sort=True):
        held = set(group["age"].tolist())
        first = min(held)
        gap = min(age for age in range(first, first + len(held) + 1) if age not in held)
        if gap < max(held):
            raise ValueError(f"{name}: the ages of {table} {sex} must run without a gap "
                             f"from its first, {first}; no line holds age {gap}")
    rates = pd.to_numeric(lines["mort_rate"], errors="coerce")       # noqa: F821
    bad = (lines.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return keyed.set_index(["table", "sex", "age"]).sort_index()


def mort_anchor_table():
    """*mort_anchor_table.csv* as the file holds it, unsorted, on a default index.

    The law parameters, the terminal age and the published anchor rates, by table and sex,
    read here, once; :func:`mort_anchors` checks it.
    """
    return pd.read_csv(input_dir() / mort_anchor_file)               # noqa: F821


def mort_anchors():
    """The [std] construction's parameters by table, sex and item, checked, indexed by
    ``table``, ``sex`` and ``item`` and sorted, as :mod:`~.Pension_KR_S` reads them.

    The ``law_a``, ``law_b``, ``law_c``, ``age_setback`` and ``improve_factor`` rows are
    what ``Projection.check_mort_law`` re-derives the rates from, and ``omega_age`` is the
    terminal age; the ``pub_q_*`` rows quote the published anchor rates and no formula
    reads them.  The checks, in turn, each naming the file, the column and its lines:

    1. the columns ``table``, ``sex``, ``item`` and ``value`` are present;
    2. no ``(table, sex, item)`` appears twice;
    3. each table and sex of :func:`mort_rates` holds the six items a formula reads, and
       each table and sex that holds a terminal age has rates;
    4. each of the six is a finite number, ``law_c`` above 0, ``improve_factor`` 0 or
       more, and ``omega_age`` a whole number of at least 1, below ``2**53`` in size;
    5. the rates of each table and sex run to its terminal age less one, the last age a
       projection reads a rate at, ``q`` being 1 from it;
    6. the law, ``A + B c**y``, ``y = max(0, x - setback)``, is a number whose
       ``exp(-mu)`` is one at each age from the table's first to its terminal age, ``c**y``
       below the largest float: where it is not, :mod:`~.Pension_KR_S`'s
       ``mort_rate_law`` raises ``OverflowError`` or ``TypeError`` naming nothing, which
       ``Projection.check_mort_law`` would meet.
    """
    name = mort_anchor_file                                          # noqa: F821
    lines = mort_anchor_table()
    for column in ("table", "sex", "item", "value"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    twice = lines.duplicated(["table", "sex", "item"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each (table, sex, item) must appear once; one appears "
                         f"twice on line {bad}")
    items = ("law_a", "law_b", "law_c", "age_setback", "improve_factor", "omega_age")
    rated = mort_rates().reset_index()
    ages = pd.DataFrame({"first": rated.groupby(["table", "sex"])["age"].min(),  # noqa: F821
                         "last": rated.groupby(["table", "sex"])["age"].max()})
    keys = set(zip(lines["table"], lines["sex"], lines["item"]))
    for table, sex in ages.index:
        missing = [item for item in items if (table, sex, item) not in keys]
        if missing:
            raise ValueError(f"{name}: {table} {sex} must hold {', '.join(items)}; it "
                             f"lacks {', '.join(missing)}")
    held = set(ages.index)
    bad = (lines.index[(lines["item"] == "omega_age")
                       & ~pd.Series([(a, b) in held for a, b in               # noqa: F821
                                     zip(lines["table"], lines["sex"])],
                                    index=lines.index)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each table and sex given a terminal age must have "
                         f"rates in {mort_table_file}; it has none on line {bad}")  # noqa
    values = pd.to_numeric(lines["value"], errors="coerce")          # noqa: F821
    read = lines["item"].isin(items)
    bad = (lines.index[read & ~(values - values == 0)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: value must be a finite number on each item a formula "
                         f"reads; it is not on line {bad}")
    bad = (lines.index[(lines["item"] == "law_c") & ~(values > 0)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: law_c must be above 0; it is not on line {bad}")
    bad = (lines.index[(lines["item"] == "improve_factor") & ~(values >= 0)]
           + 2).tolist()
    if bad:
        raise ValueError(f"{name}: improve_factor must be 0 or more; it is not on line "
                         f"{bad}")
    omega = lines["item"] == "omega_age"
    bad = (lines.index[omega & ~((values >= 1) & (values % 1 == 0)
                                 & (values < 2.0 ** 53))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: omega_age must be a whole number, 1 or more, below "
                         f"2**53; it is not on line {bad}")
    keyed = lines.assign(value=values).set_index(["table", "sex", "item"]).sort_index()
    for table, sex in ages.index:
        top = int(keyed.loc[(table, sex, "omega_age"), "value"])
        if ages.loc[(table, sex), "last"] < top - 1:
            raise ValueError(
                f"{name}: {table} {sex} has terminal age {top}, but {mort_table_file} "
                f"gives its rates only to age {int(ages.loc[(table, sex), 'last'])}, "
                f"short of {top - 1}")                               # noqa: F821
        a = float(keyed.loc[(table, sex, "law_a"), "value"])
        b = float(keyed.loc[(table, sex, "law_b"), "value"])
        c = float(keyed.loc[(table, sex, "law_c"), "value"])
        setback = float(keyed.loc[(table, sex, "age_setback"), "value"])
        for x in range(int(ages.loc[(table, sex), "first"]), top):
            y = max(0.0, x - setback)
            # c**y past the largest float raises OverflowError in Python and is an infinity
            # compiled, C's pow; either refuses (M22's reading of a power, c finite).
            try:
                power = c ** y
                q = (1.0 - math.exp(-(a + b * power))                # noqa: F821
                     if power - power == 0.0 else float("nan"))
            except (OverflowError, TypeError):
                q = float("nan")
            if not q - q == 0.0:
                raise ValueError(
                    f"{name}: the law of {table} {sex}, A + B c**y, yields no rate at age "
                    f"{x}, which a projection reads; its parameters are outside the "
                    f"law's domain")
    return keyed


def lapse_table():
    """*lapse_table.csv* as the file holds it, unsorted, on a default index; read here,
    once.  :func:`lapse_rates` checks it."""
    return pd.read_csv(input_dir() / lapse_table_file)               # noqa: F821


def lapse_rates():
    """The [std] 해지 rates by basis, segment and policy year, checked, indexed by
    ``basis``, ``segment`` and ``from_year`` and sorted, as :mod:`~.Pension_KR_S` reads
    them.

    ``from_year`` is the first **0-based** policy year index the rate applies from, on the
    policy clock.  The checks, in turn, each naming the file, the column and its lines:

    1. the columns ``basis``, ``segment``, ``from_year`` and ``lapse_rate`` are present;
    2. ``segment`` is ``premium_paying``, ``paid_up`` or ``in_payment``;
    3. ``from_year`` is a whole number, 0 or more, below ``2**53`` in size;
    4. no ``(basis, segment, from_year)`` appears twice;
    5. each basis holds a ``premium_paying`` rate from year 0, and a ``paid_up`` and an
       ``in_payment`` rate at year 0, the keys ``Projection.lapse_rate`` reads;
    6. ``lapse_rate`` is a number from 0 to 1: past 1 the monthly rate is complex.
    """
    name = lapse_table_file                                          # noqa: F821
    lines = lapse_table()
    for column in ("basis", "segment", "from_year", "lapse_rate"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    segments = ("premium_paying", "paid_up", "in_payment")
    bad = (lines.index[~lines["segment"].isin(segments)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: segment must be premium_paying, paid_up or "
                         f"in_payment; it is not on line {bad}")
    years = pd.to_numeric(lines["from_year"], errors="coerce")       # noqa: F821
    bad = (lines.index[~((years >= 0) & (years % 1 == 0))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: from_year must be a whole number, 0 or more; it is not "
                         f"on line {bad}")
    bad = (lines.index[~(years < 2.0 ** 53)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: from_year must be below 2**53; it is not on line "
                         f"{bad}")
    keyed = lines.assign(from_year=years.astype("int64"))
    twice = keyed.duplicated(["basis", "segment", "from_year"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each (basis, segment, from_year) must appear once; one "
                         f"appears twice on line {bad}")
    keys = set(zip(keyed["basis"], keyed["segment"], keyed["from_year"]))
    for basis in sorted(set(keyed["basis"])):
        missing = [segment for segment in segments if (basis, segment, 0) not in keys]
        if missing:
            raise ValueError(f"{name}: basis {basis} must hold a rate at from_year 0 in "
                             f"each segment; it lacks {', '.join(missing)}")
    rates = pd.to_numeric(lines["lapse_rate"], errors="coerce")      # noqa: F821
    bad = (lines.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return keyed.set_index(["basis", "segment", "from_year"]).sort_index()


def decl_rate_table():
    """*decl_rate_table_sec.csv* as the file holds it, unsorted, on a default index; read
    here, once.  :func:`decl_paths` checks it."""
    return pd.read_csv(input_dir() / decl_rate_file)                 # noqa: F821


def decl_paths():
    """The 공시이율 paths on the valuation clock, checked, indexed by ``decl_path_id`` and
    ``from_mth`` and sorted.

    This model's own file (D7, D8): :mod:`~.Pension_KR_S`'s scenarios, ``base``, ``floor``
    and ``hybrid``, at ``from_mth = 12 from_year``, which a point issued at the valuation
    date reads, and each restated or future row's copy re-based to its month, ``base-M125``
    or ``hybrid-F13``, by ``kr_sec_support.shift_months``, each keeping the scenario's
    ``provenance`` (KRLIB-SEC-PLAN.md KR5).  A path's rate at month ``t`` is its last row's
    at or before ``t``.  The checks, in turn, each naming the file, the column and its
    lines:

    1. the columns ``decl_path_id``, ``from_mth`` and ``decl_rate`` are present;
    2. ``decl_path_id`` is text;
    3. ``from_mth`` is a whole number, 0 or more, below ``2**53`` in size;
    4. no ``(decl_path_id, from_mth)`` appears twice;
    5. ``decl_rate`` is a number above -1, the domain of a real credited rate: at or below
       -1 the monthly rate is complex or the account divides by zero (a domain chosen, as
       ``reinst_int_rate``'s is, JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*).
    """
    name = decl_rate_file                                            # noqa: F821
    lines = decl_rate_table()
    for column in ("decl_path_id", "from_mth", "decl_rate"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    bad = (lines.index[~lines["decl_path_id"].map(lambda v: isinstance(v, str))]
           + 2).tolist()
    if bad:
        raise ValueError(f"{name}: decl_path_id must be text; it is not on line {bad}")
    months = pd.to_numeric(lines["from_mth"], errors="coerce")       # noqa: F821
    bad = (lines.index[~((months >= 0) & (months % 1 == 0))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: from_mth must be a whole number, 0 or more; it is not "
                         f"on line {bad}")
    bad = (lines.index[~(months < 2.0 ** 53)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: from_mth must be below 2**53; it is not on line {bad}")
    keyed = lines.assign(from_mth=months.astype("int64"))
    twice = keyed.duplicated(["decl_path_id", "from_mth"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each (decl_path_id, from_mth) must appear once; one "
                         f"appears twice on line {bad}")
    rates = pd.to_numeric(lines["decl_rate"], errors="coerce")       # noqa: F821
    bad = (lines.index[~((rates > -1) & (rates < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: decl_rate must be a number above -1; it is not on line "
                         f"{bad}")
    return keyed.set_index(["decl_path_id", "from_mth"]).sort_index()


def guar_rate_table():
    """*guar_rate_table_sec.csv* as the file holds it, unsorted, on a default index; read
    here, once.  :func:`guar_ladders` checks it."""
    return pd.read_csv(input_dir() / guar_rate_file)                 # noqa: F821


def guar_ladders():
    """The 최저보증이율 ladders by ladder and policy year, checked, indexed by
    ``guar_ladder`` and ``from_year`` and sorted.

    This model's own file (KRLIB-SEC-PLAN.md §6.8, *Decided* 2): :mod:`~.Pension_KR_S`'s
    ladder under the key ``modal``, the modal current ladder [S1] [S2] [S13], each row
    keeping its ``provenance`` (KR5); a contract sold under another ladder names its own.
    ``from_year`` is the first **0-based** policy year index the floor applies from, on the
    policy clock.  The checks, in turn, each naming the file, the column and its lines:

    1. the columns ``guar_ladder``, ``from_year`` and ``min_guar_rate`` are present;
    2. ``guar_ladder`` is text;
    3. ``from_year`` is a whole number, 0 or more, below ``2**53`` in size;
    4. no ``(guar_ladder, from_year)`` appears twice;
    5. each ladder holds a floor from year 0, which ``Projection.min_guar_rate`` reads
       first;
    6. ``min_guar_rate`` is a number above -1, the domain of a real credited rate, as the
       paths' (a domain chosen).
    """
    name = guar_rate_file                                            # noqa: F821
    lines = guar_rate_table()
    for column in ("guar_ladder", "from_year", "min_guar_rate"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    bad = (lines.index[~lines["guar_ladder"].map(lambda v: isinstance(v, str))]
           + 2).tolist()
    if bad:
        raise ValueError(f"{name}: guar_ladder must be text; it is not on line {bad}")
    years = pd.to_numeric(lines["from_year"], errors="coerce")       # noqa: F821
    bad = (lines.index[~((years >= 0) & (years % 1 == 0))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: from_year must be a whole number, 0 or more; it is not "
                         f"on line {bad}")
    bad = (lines.index[~(years < 2.0 ** 53)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: from_year must be below 2**53; it is not on line "
                         f"{bad}")
    keyed = lines.assign(from_year=years.astype("int64"))
    twice = keyed.duplicated(["guar_ladder", "from_year"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each (guar_ladder, from_year) must appear once; one "
                         f"appears twice on line {bad}")
    for ladder, group in keyed.groupby("guar_ladder", sort=True):
        if 0 not in set(group["from_year"]):
            bad = (group.index + 2).tolist()
            raise ValueError(f"{name}: ladder {ladder} must hold a floor from year 0; it "
                             f"does not on line {bad}")
    rates = pd.to_numeric(lines["min_guar_rate"], errors="coerce")   # noqa: F821
    bad = (lines.index[~((rates > -1) & (rates < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: min_guar_rate must be a number above -1; it is not on "
                         f"line {bad}")
    return keyed.set_index(["guar_ladder", "from_year"]).sort_index()


def pricing_table():
    """*pricing_table.csv* as the file holds it, unsorted, on a default index; read here,
    once.  :func:`pricing_values` checks it."""
    return pd.read_csv(input_dir() / pricing_table_file)             # noqa: F821


def pricing_values():
    """The pricing, charge and module basis, checked, indexed by ``item``.

    Every item a formula reads is present and a number in its range, each naming the file's
    lines where it is not:

    * ``prem_freq`` and ``annuity_freq`` exactly 12: the instalments are monthly, and
      :mod:`~.Pension_KR_S` prices the factor at the frequency while it always pays ``B /
      12`` (KRLIB-SEC-PLAN.md §6.8, *Decided* 8);
    * the charge rates, ``acq_charge_rate``, ``maint_charge_rate``,
      ``maint_charge_rate_paid_up``, ``addl_charge_rate`` and ``annuity_charge_rate``, the
      별표 14 coefficients ``surr_chg_cap_rate`` and ``surr_chg_cap_rate_par``, and
      ``loan_draw_frac``, a share of the 해약환급금, each from 0 to 1; and
      ``acq_charge_rate`` and ``maint_charge_rate`` together at most 1, the 기본보험료
      bearing both: past it the premium credits the fund less than nothing;
    * the rates ``prem_int_rate``, ``avg_decl_rate``, ``div_int_rate`` and ``loan_rate``
      each above -1, the domain of a real compounding rate (a domain chosen);
    * the counts of years ``acq_charge_years``, ``loan_draw_year``, ``holiday_start_year``,
      ``holiday_max_years`` and ``surr_chg_cap_term_cap`` each a whole number, 0 or more,
      below ``2**53``, which :mod:`~.Pension_KR_S` reads with ``int`` or compares with
      months, and the C step's int would cut; ``surr_chg_cap_level_years`` a whole number
      of at least 1, a divisor; and ``surr_chg_years`` a whole number of at least 2, the
      run-off dividing by ``surr_chg_years - 1``, which at 1 divides by zero in
      :mod:`~.Pension_KR_S`;
    * ``addl_prem_cap_ratio``, ``min_fund_ratio`` and ``mort_be_factor`` each a number, 0
      or more;
    * ``holiday_max_years`` at most ``holiday_max_years_max``, 3, the Reference the caches
      are sized from (the Space's docstring): a 납입유예 lengthens a 확정기간연금형 frame, and
      past the bound one could run past every cache ``spec_sec.py`` sizes, where modelx
      would project it.

    First, before the file is read, the Reference itself: a finite number of years, a
    whole one, which the compiled model's int would cut, and 0 or more; the refusals print
    it as the compiled model holds it, an int, so that the message is the same in both.
    """
    bound = holiday_max_years_max                                    # noqa: F821
    if not bound - bound == 0.0:
        raise ValueError(f"holiday_max_years_max must be a finite number of years, not "
                         f"{float(bound)}")
    if not bound % 1 == 0:
        raise ValueError(f"holiday_max_years_max must be a whole number of years, not "
                         f"{float(bound)}")
    if bound < 0:
        raise ValueError(f"holiday_max_years_max must be 0 years or more, not "
                         f"{int(bound)}")
    name = pricing_table_file                                        # noqa: F821
    lines = pricing_table()
    tests = {"share": lambda v: bool(v >= 0 and v <= 1),
             "rate": lambda v: bool(v > -1 and v < float("inf")),
             "years": lambda v: bool(v >= 0 and v % 1 == 0 and v < 2.0 ** 53),
             "positive": lambda v: bool(v >= 0 and v < float("inf")),
             "twelve": lambda v: bool(v == 12),
             "divisor": lambda v: bool(v >= 1 and v % 1 == 0 and v < 2.0 ** 53),
             "runoff": lambda v: bool(v >= 2 and v % 1 == 0 and v < 2.0 ** 53)}
    share = ("share", "a number from 0 to 1")
    rate = ("rate", "a number above -1")
    years = ("years", "a whole number, 0 or more, below 2**53")
    positive = ("positive", "a number, 0 or more")
    domains = {
        "prem_freq": ("twelve", "12"),
        "annuity_freq": ("twelve", "12"),
        "prem_int_rate": rate,
        "avg_decl_rate": rate,
        "acq_charge_rate": share,
        "acq_charge_years": years,
        "maint_charge_rate": share,
        "maint_charge_rate_paid_up": share,
        "addl_charge_rate": share,
        "addl_prem_cap_ratio": positive,
        "annuity_charge_rate": share,
        "min_fund_ratio": positive,
        "mort_be_factor": positive,
        "surr_chg_years": ("runoff", "a whole number, 2 or more, below 2**53"),
        "surr_chg_cap_rate": share,
        "surr_chg_cap_rate_par": share,
        "surr_chg_cap_term_cap": years,
        "surr_chg_cap_level_years": ("divisor", "a whole number, 1 or more, below 2**53"),
        "loan_rate": rate,
        "loan_draw_frac": share,
        "loan_draw_year": years,
        "holiday_start_year": years,
        "holiday_max_years": years,
        "div_int_rate": rate,
    }
    for column in ("item", "value"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    twice = lines.duplicated(["item"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each item must appear once; one appears twice on line "
                         f"{bad}")
    missing = [item for item in domains if item not in set(lines["item"])]
    if missing:
        raise ValueError(f"{name}: each item a formula reads must be present; "
                         f"{', '.join(missing)} is not")
    values = pd.to_numeric(lines["value"], errors="coerce")          # noqa: F821
    for item, (kind, words) in domains.items():
        test = tests[kind]
        at = lines["item"] == item
        bad = (lines.index[at & ~values.map(test)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {item} must be {words}; it is not on line {bad}")
    at = lines["item"] == "holiday_max_years"
    bad = (lines.index[at & ~(values <= bound)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: holiday_max_years must be at most holiday_max_years_max, "
                         f"{int(bound)}, the longest napip yuye the caches are sized for "
                         f"(spec_sec.py); it is not on line {bad}")
    keyed = lines.assign(value=values).set_index("item")
    charges = (float(keyed.loc["acq_charge_rate", "value"])
               + float(keyed.loc["maint_charge_rate", "value"]))
    if charges > 1:
        bad = (lines.index[lines["item"].isin(("acq_charge_rate", "maint_charge_rate"))]
               + 2).tolist()
        raise ValueError(f"{name}: acq_charge_rate + maint_charge_rate must be at most 1, "
                         f"the gibon boheomnyo bearing both; it is {charges} on line "
                         f"{bad}")
    return keyed


def expense_table():
    """*expense_table.csv* as the file holds it, unsorted, on a default index; read here,
    once.  :func:`expense_values` checks it."""
    return pd.read_csv(input_dir() / expense_table_file)             # noqa: F821


def expense_values():
    """The best-estimate cash expense and commission levels, checked, indexed by ``item``.

    These are **cash flows**, separate from the 계약체결비용 and 계약관리비용 of
    :func:`pricing_values`.  Every item a formula reads is present and a number in its
    range, each naming the file's lines where it is not: the four expense amounts and the
    two commission rates each a number, 0 or more, and ``inflation_rate`` a number above
    -1 (a domain chosen).
    """
    name = expense_table_file                                        # noqa: F821
    lines = expense_table()
    tests = {"rate": lambda v: bool(v > -1 and v < float("inf")),
             "positive": lambda v: bool(v >= 0 and v < float("inf"))}
    positive = ("positive", "a number, 0 or more")
    domains = {
        "expense_acq": positive,
        "expense_maint_defer": positive,
        "expense_maint_payout": positive,
        "expense_claim": positive,
        "inflation_rate": ("rate", "a number above -1"),
        "comm_init_rate": positive,
        "comm_renewal_rate": positive,
    }
    for column in ("item", "value"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    twice = lines.duplicated(["item"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each item must appear once; one appears twice on line "
                         f"{bad}")
    missing = [item for item in domains if item not in set(lines["item"])]
    if missing:
        raise ValueError(f"{name}: each item a formula reads must be present; "
                         f"{', '.join(missing)} is not")
    values = pd.to_numeric(lines["value"], errors="coerce")          # noqa: F821
    for item, (kind, words) in domains.items():
        test = tests[kind]
        at = lines["item"] == item
        bad = (lines.index[at & ~values.map(test)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {item} must be {words}; it is not on line {bad}")
    keyed = lines.assign(value=values).set_index("item")
    return keyed


def tax_table():
    """*tax_table.csv* as the file holds it, unsorted, on a default index; read here, once.
    :func:`tax_values` checks it."""
    return pd.read_csv(input_dir() / tax_table_file)                 # noqa: F821


def tax_values():
    """The 연금저축 tax parameters, checked, indexed by ``item``.

    **None of these is an insurer cash flow.**  Every item a formula reads is present and a
    number in its range, each naming the file's lines where it is not: the five rates, the
    세액공제's and the four withholding bands', each from 0 to 1, as is the 기타소득세 rate;
    the 세액공제 cap and the contribution ceiling each a number, 0 or more; the three limbs
    of the 연금수령 test, ``min_annuity_age``, ``min_account_years`` and
    ``limit_denominator_base``, each a whole number, 0 or more, below ``2**53``; and
    ``limit_uplift`` a number, 0 or more.  ``credit_rate_high_income``,
    ``credit_income_threshold`` and ``aggregation_threshold`` are read by no formula and
    held to nothing.
    """
    name = tax_table_file                                            # noqa: F821
    lines = tax_table()
    tests = {"share": lambda v: bool(v >= 0 and v <= 1),
             "years": lambda v: bool(v >= 0 and v % 1 == 0 and v < 2.0 ** 53),
             "positive": lambda v: bool(v >= 0 and v < float("inf"))}
    share = ("share", "a number from 0 to 1")
    positive = ("positive", "a number, 0 or more")
    years = ("years", "a whole number, 0 or more, below 2**53")
    domains = {
        "credit_rate_low_income": share,
        "credit_cap": positive,
        "contribution_ceiling": positive,
        "other_income_tax_rate": share,
        "pension_tax_rate_under70": share,
        "pension_tax_rate_70to79": share,
        "pension_tax_rate_80plus": share,
        "pension_tax_rate_life": share,
        "min_annuity_age": years,
        "min_account_years": years,
        "limit_denominator_base": years,
        "limit_uplift": positive,
    }
    for column in ("item", "value"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    twice = lines.duplicated(["item"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each item must appear once; one appears twice on line "
                         f"{bad}")
    missing = [item for item in domains if item not in set(lines["item"])]
    if missing:
        raise ValueError(f"{name}: each item a formula reads must be present; "
                         f"{', '.join(missing)} is not")
    values = pd.to_numeric(lines["value"], errors="coerce")          # noqa: F821
    for item, (kind, words) in domains.items():
        test = tests[kind]
        at = lines["item"] == item
        bad = (lines.index[at & ~values.map(test)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {item} must be {words}; it is not on line {bad}")
    keyed = lines.assign(value=values).set_index("item")
    return keyed


# --- The vectors: the model points ------------------------------------------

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


def sex_code():
    """The row of each table's two that each model point's sex selects: int64 [point], 0
    for M and 1 for F.

    The key :mod:`~.Pension_KR_S` reads *mort_table.csv* and *mort_anchor_table.csv* by,
    numbered as :func:`mort_rate_array` and the arrays beside it number the two sexes of a
    table.  :func:`model_point_table` has refused any other sex.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def issue_age():
    """The 가입나이 of every model point, in 보험나이: int64 [point].

    Read as :mod:`~.Pension_KR_S` reads it, ``int`` of the number; :func:`model_point_table`
    has refused one that is not a whole number below ``2**53`` in size, so none is cut.
    """
    ages = pd.to_numeric(model_point_table()["issue_age"])           # noqa: F821
    return ages.to_numpy(dtype="int64")


def premium_term_y():
    """The 납입기간 of every model point, in years: int64 [point], held whole and on the
    menu by :func:`model_point_table`."""
    years = pd.to_numeric(model_point_table()["premium_term_y"])     # noqa: F821
    return years.to_numpy(dtype="int64")


def defer_gap_y():
    """The gap between 납입완료 and the 연금개시일 of every model point, in years: int64
    [point]."""
    years = pd.to_numeric(model_point_table()["defer_gap_y"])        # noqa: F821
    return years.to_numpy(dtype="int64")


def annuity_start_age():
    """The 연금개시나이 of every model point, in 보험나이: int64 [point], held to ``x + m +
    d`` by :func:`model_point_table`."""
    ages = pd.to_numeric(model_point_table()["annuity_start_age"])   # noqa: F821
    return ages.to_numpy(dtype="int64")


def premium_pp():
    """The annual 기본보험료 of every model point: float64 [point], a number above 0."""
    return pd.to_numeric(model_point_table()["premium_pp"]).to_numpy(  # noqa: F821
        dtype="float64")


def addl_prem_pp():
    """The annual 추가납입보험료 of every model point: float64 [point], 0 or more."""
    return pd.to_numeric(model_point_table()["addl_prem_pp"]).to_numpy(  # noqa: F821
        dtype="float64")


def is_life_form():
    """1 where a model point's ``payout_form`` is ``life_guar``, the 종신연금형, and 0 where
    it is ``certain``, the 확정기간연금형: int64 [point].

    :mod:`~.Pension_KR_S`'s comparisons, ``payout_form() == "life_guar"`` and ``==
    "certain"``, made element by element; :func:`model_point_table` has refused any other
    form, so the two are each other's negation.
    """
    forms = model_point_table()["payout_form"].tolist()
    out = np.zeros(len(forms), dtype="int64")                        # noqa: F821
    for i in range(len(forms)):
        out[i] = 1 if forms[i] == "life_guar" else 0
    return out


def payout_term_y():
    """The 확정기간연금형 term of every model point, in years: int64 [point]."""
    years = pd.to_numeric(model_point_table()["payout_term_y"])      # noqa: F821
    return years.to_numpy(dtype="int64")


def guar_term_y():
    """The 보증지급기간 of every model point, in years: int64 [point]."""
    years = pd.to_numeric(model_point_table()["guar_term_y"])        # noqa: F821
    return years.to_numpy(dtype="int64")


def vintage_code():
    """The vintage each model point's annuity is struck on, ``mort_vintage``, as
    ``Projection``'s code: int64 [point], 0 for ``issue``, 1 for ``commencement`` and 2
    for ``ratchet``.

    :mod:`~.Pension_KR_S`'s comparisons of ``mort_vintage()`` with the three, made element
    by element; :func:`model_point_table` has refused any other vintage.
    """
    vintages = model_point_table()["mort_vintage"].tolist()
    out = np.zeros(len(vintages), dtype="int64")                     # noqa: F821
    for i in range(len(vintages)):
        out[i] = ("issue", "commencement", "ratchet").index(vintages[i])
    return out


def min_fund_on():
    """1 where the 100.1% minimum fund applies at a model point's 연금개시일, else 0: int64
    [point], read by value, the column held to 0 or 1 by :func:`model_point_table`."""
    flags = pd.to_numeric(model_point_table()["min_fund_on"])        # noqa: F821
    return flags.to_numpy(dtype="int64")


def surr_chg_rate():
    """The first-year 해약공제액 of every model point as a fraction of its annual premium:
    float64 [point], 0 or more."""
    return pd.to_numeric(model_point_table()["surr_chg_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def holiday_years():
    """The 납입유예 of every model point, in years: int64 [point]."""
    years = pd.to_numeric(model_point_table()["holiday_years"])      # noqa: F821
    return years.to_numpy(dtype="int64")


def loan_on():
    """1 where the 보험계약대출 module is on for a model point, else 0: int64 [point], read
    by value, the column held to 0 or 1."""
    flags = pd.to_numeric(model_point_table()["loan_on"])            # noqa: F821
    return flags.to_numpy(dtype="int64")


def par():
    """1 where a model point is 배당, else 0: int64 [point], read by value, the column held
    to 0 or 1."""
    flags = pd.to_numeric(model_point_table()["par"])                # noqa: F821
    return flags.to_numpy(dtype="int64")


def div_rate():
    """The declared 계약자배당 rate of every model point: float64 [point], 0 or more, and 0
    on a 무배당 point."""
    return pd.to_numeric(model_point_table()["div_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def lapse_basis_code():
    """The number of each model point's 해지 basis: int64 [point].

    The bases are numbered in their sorted order, as :func:`lapse_rates` sorts them and as
    :func:`lapse_step_basis`, :func:`lapse_paid_up` and :func:`lapse_in_payment` number
    theirs, and each point's ``lapse_basis`` is matched against them as
    :mod:`~.Pension_KR_S`'s ``.loc`` matches it, by equality; :func:`model_point_table` has
    refused a basis the table does not hold.
    """
    bases = sorted(set(lapse_rates().index.get_level_values("basis")))
    names = model_point_table()["lapse_basis"].tolist()
    out = np.zeros(len(names), dtype="int64")                        # noqa: F821
    for i in range(len(names)):
        out[i] = bases.index(names[i])
    return out


def path_code():
    """The number of each model point's 공시이율 path: int64 [point].

    The paths are numbered in their sorted order, as :func:`decl_paths` sorts them and as
    :func:`decl_path_array` numbers its rows, and each point's ``decl_path_id`` is matched
    against them by equality; :func:`model_point_table` has refused a path the table does
    not hold.
    """
    paths = sorted(set(decl_paths().index.get_level_values("decl_path_id")))
    names = model_point_table()["decl_path_id"].tolist()
    out = np.zeros(len(names), dtype="int64")                        # noqa: F821
    for i in range(len(names)):
        out[i] = paths.index(names[i])
    return out


def ladder_code():
    """The number of each model point's 최저보증이율 ladder: int64 [point].

    The ladders are numbered in their sorted order, as :func:`guar_ladders` sorts them and
    as :func:`ladder_line_ladder` numbers its lines, and each point's ``guar_ladder`` is
    matched against them by equality; :func:`model_point_table` has refused a ladder the
    table does not hold.
    """
    ladders = sorted(set(guar_ladders().index.get_level_values("guar_ladder")))
    names = model_point_table()["guar_ladder"].tolist()
    out = np.zeros(len(names), dtype="int64")                        # noqa: F821
    for i in range(len(names)):
        out[i] = ladders.index(names[i])
    return out


def mort_issue_row():
    """The number of each model point's issue table, ``mort_table_issue``, among the
    tables of *mort_table.csv*: int64 [point].

    The tables are numbered in their sorted order, as :func:`mort_rates` sorts them; the
    rows of :func:`mort_rate_array` and the arrays beside it are ``2 table + sex``.
    :func:`model_point_table` has refused a table the files do not hold for the point's
    sex.
    """
    tables = sorted(set(mort_rates().index.get_level_values("table")))
    names = model_point_table()["mort_table_issue"].tolist()
    out = np.zeros(len(names), dtype="int64")                        # noqa: F821
    for i in range(len(names)):
        out[i] = tables.index(names[i])
    return out


def mort_table_struck_code():
    """The vintage struck on each ``ratchet`` 종신연금형 point valued after its 연금개시일,
    as ``Projection``'s table code: int64 [point], 0 where ``mort_table_struck`` is the
    point's ``mort_table_issue``, 1 where it is ``annuitant_revised``, and -1 where it is
    blank.

    :func:`model_point_table` holds the column to the two the ratchet strikes between, and
    blank on every other point; a point whose issue table is ``annuitant_revised`` strikes
    the same table either way, and is read as its issue table.
    """
    table = model_point_table()
    struck = table["mort_table_struck"].tolist()
    issue = table["mort_table_issue"].tolist()
    out = np.zeros(len(struck), dtype="int64")                       # noqa: F821
    for i in range(len(struck)):
        if not isinstance(struck[i], str):
            out[i] = -1
        elif struck[i] == issue[i]:
            out[i] = 0
        else:
            out[i] = 1
    return out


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


def lives_if_init():
    """The annuitant's survival from issue entering month 0, ``lives_if_init``: float64
    [point], a number from 0 to 1 on every point, 1 on a point not yet in force."""
    return pd.to_numeric(model_point_table()["lives_if_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def cum_prem_pp_init():
    """The premiums paid per policy entering month 0, ``cum_prem_pp_init``: float64
    [point], 0.0 where blank, on a point not yet in force, whose premiums paid open at nil,
    and which ``Projection.cum_prem_pp`` reads only on a point in force."""
    values = pd.to_numeric(model_point_table()["cum_prem_pp_init"])  # noqa: F821
    return values.fillna(0.0).to_numpy(dtype="float64")


def av_pp_init():
    """The 계약자적립액 per policy entering month 0, ``av_pp_init``: float64 [point], 0.0
    where blank, which ``Projection.av_pp`` reads only on a point in force at or before its
    연금개시일, where :func:`model_point_table` holds it present."""
    values = pd.to_numeric(model_point_table()["av_pp_init"])  # noqa: F821
    return values.fillna(0.0).to_numpy(dtype="float64")


def loan_pp_init():
    """The 보험계약대출 balance per policy entering month 0, ``loan_pp_init``: float64
    [point], 0.0 where blank, which ``Projection.loan_pp`` and ``Projection.proj_len``
    read only on a loan point valued after the draw and at or before its 연금개시일."""
    values = pd.to_numeric(model_point_table()["loan_pp_init"])  # noqa: F821
    return values.fillna(0.0).to_numpy(dtype="float64")


def div_acc_pp_init():
    """The accumulated 계약자배당 per policy entering month 0, ``div_acc_pp_init``: float64
    [point], 0.0 where blank, which ``Projection.div_acc_pp`` reads only on a 배당 point in
    force at or before its 연금개시일."""
    values = pd.to_numeric(model_point_table()["div_acc_pp_init"])  # noqa: F821
    return values.fillna(0.0).to_numpy(dtype="float64")


def annuity_amount_pp_init():
    """The 연금연액 in payment, ``annuity_amount_pp_init``: float64 [point], 0.0 where
    blank, which ``Projection.annuity_amount_pp`` reads only on a point valued after its
    연금개시일."""
    values = pd.to_numeric(model_point_table()["annuity_amount_pp_init"])  # noqa: F821
    return values.fillna(0.0).to_numpy(dtype="float64")


def annuity_fund_net_pp_init():
    """The 평가액 of the annuity in payment, ``annuity_fund_net_pp_init``: float64 [point],
    0.0 where blank, which ``Projection.annuity_fund_net_pp`` reads only on a point valued
    after its 연금개시일."""
    values = pd.to_numeric(model_point_table()["annuity_fund_net_pp_init"])  # noqa: F821
    return values.fillna(0.0).to_numpy(dtype="float64")


def surv_to_payout_init():
    """The annuitant's survival to the 연금개시일, ``surv_to_payout_init``: float64
    [point], 0.0 where blank, which ``Projection.lives_if_base`` reads only on a 종신연금형
    point valued after its 연금개시일 inside its 보증지급기간."""
    values = pd.to_numeric(model_point_table()["surv_to_payout_init"])  # noqa: F821
    return values.fillna(0.0).to_numpy(dtype="float64")


# --- The vectors: the mortality and anchor tables ----------------------------

def mort_revised_row():
    """The number of ``annuitant_revised`` among the tables of *mort_table.csv*, the
    vintage in force at the 연금개시일, an int; -1 where the file holds none.

    The tables are numbered in their sorted order, as :func:`mort_issue_row` numbers each
    point's issue table.  :func:`model_point_table` has refused a ``commencement`` or
    ``ratchet`` point whose sex the table lacks, the points that read it.
    """
    tables = sorted(set(mort_rates().index.get_level_values("table")))
    return tables.index("annuitant_revised") if "annuitant_revised" in tables else -1


def mort_age_first():
    """The first age *mort_table.csv* holds a rate at for each table and sex: int64 [row],
    row ``2 table + sex``, the tables in their sorted order and the sexes M 0 and F 1; -1
    where the table holds no rate for that sex.

    :func:`mort_rates`, which it asks first, has checked the table: each table and sex
    runs without a gap from this age.  ``Projection.mort_rate_at_age`` reads the row's
    rates from it.
    """
    rates = mort_rates().reset_index()
    tables = sorted(set(rates["table"]))
    out = np.full(2 * len(tables), -1, dtype="int64")                # noqa: F821
    first = rates.groupby(["table", "sex"])["age"].min()
    for (table, sex), age in first.items():
        out[2 * tables.index(table) + ("M", "F").index(sex)] = int(age)
    return out


def mort_rate_array():
    """The annuitant rates by table, sex and attained 보험나이, from *mort_table.csv*:
    float64 [row, age].

    Row ``2 table + sex`` is a table and a sex, numbered as :func:`mort_age_first` numbers
    them, and column ``a - first`` the attained age ``a``, ``first`` being that row's first
    age: each row held from its own first age, as wide as the widest row, NaN past its own
    last age and on a row the table lacks.  ``basiclife.BasicTerm_SC``'s
    ``mort_table_array`` pads its table from age 0, so that the index is the age; padded so,
    a table moved whole to far ages would be as wide as its last age when this cell is
    asked alone, 16 TiB at ``2**40`` (KRLIB-SEC-PLAN.md §4, *Decided at M2*, after
    JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).  ``Projection.mort_rate_at_age``
    reads it at the age less the row's first, refusing an age below the first before it
    reads, naming the point, and answering 1 from the terminal age without a read.  Asks
    :func:`mort_rates` first, which checks the table: each rate is a number from 0 to 1.
    """
    rates = mort_rates().reset_index()
    tables = sorted(set(rates["table"]))
    first = rates.groupby(["table", "sex"])["age"].min()
    last = rates.groupby(["table", "sex"])["age"].max()
    width = int((last - first).max()) + 1
    out = np.full((2 * len(tables), width), np.nan)                  # noqa: F821
    ages = rates["age"].tolist()
    values = rates["mort_rate"].tolist()
    names = rates["table"].tolist()
    sexes = rates["sex"].tolist()
    for i in range(len(ages)):
        row = 2 * tables.index(names[i]) + ("M", "F").index(sexes[i])
        out[row, ages[i] - int(first[(names[i], sexes[i])])] = float(values[i])
    return out


def omega_age_array():
    """The terminal age of each table and sex, *mort_anchor_table.csv*'s ``omega_age``:
    int64 [row], numbered as :func:`mort_age_first` numbers them, -1 on a row the table
    lacks.

    :func:`mort_anchors`, which it asks first, has checked each a whole number of at least
    1, below ``2**53``, with the rates running to it less one.  ``Projection.omega_age``
    reads it, refusing one above ``omega_age_max``.
    """
    anchors = mort_anchors()
    tables = sorted(set(mort_rates().index.get_level_values("table")))
    out = np.full(2 * len(tables), -1, dtype="int64")                # noqa: F821
    for (table, sex, name), value in anchors["value"].items():
        if name == "omega_age" and table in tables:
            out[2 * tables.index(table) + ("M", "F").index(sex)] = int(value)
    return out


def law_a():
    """The Makeham law's ``A`` of each table and sex, *mort_anchor_table.csv*'s ``law_a``:
    float64 [row], which ``Projection.mort_rate_law`` reads."""
    anchors = mort_anchors()
    tables = sorted(set(mort_rates().index.get_level_values("table")))
    out = np.full(2 * len(tables), np.nan)                           # noqa: F821
    for (table, sex, name), value in anchors["value"].items():
        if name == "law_a" and table in tables:
            out[2 * tables.index(table) + ("M", "F").index(sex)] = float(value)
    return out


def law_b():
    """The Makeham law's ``B`` of each table and sex, *mort_anchor_table.csv*'s ``law_b``:
    float64 [row]."""
    anchors = mort_anchors()
    tables = sorted(set(mort_rates().index.get_level_values("table")))
    out = np.full(2 * len(tables), np.nan)                           # noqa: F821
    for (table, sex, name), value in anchors["value"].items():
        if name == "law_b" and table in tables:
            out[2 * tables.index(table) + ("M", "F").index(sex)] = float(value)
    return out


def law_c():
    """The Makeham law's ``c`` of each table and sex, *mort_anchor_table.csv*'s ``law_c``:
    float64 [row], above 0."""
    anchors = mort_anchors()
    tables = sorted(set(mort_rates().index.get_level_values("table")))
    out = np.full(2 * len(tables), np.nan)                           # noqa: F821
    for (table, sex, name), value in anchors["value"].items():
        if name == "law_c" and table in tables:
            out[2 * tables.index(table) + ("M", "F").index(sex)] = float(value)
    return out


def law_setback():
    """The age setback of each table and sex, *mort_anchor_table.csv*'s ``age_setback``:
    float64 [row]."""
    anchors = mort_anchors()
    tables = sorted(set(mort_rates().index.get_level_values("table")))
    out = np.full(2 * len(tables), np.nan)                           # noqa: F821
    for (table, sex, name), value in anchors["value"].items():
        if name == "age_setback" and table in tables:
            out[2 * tables.index(table) + ("M", "F").index(sex)] = float(value)
    return out


def law_improve():
    """The scaling of each table and sex, *mort_anchor_table.csv*'s ``improve_factor``:
    float64 [row], 0 or more, which makes the revised vintage of the issue one."""
    anchors = mort_anchors()
    tables = sorted(set(mort_rates().index.get_level_values("table")))
    out = np.full(2 * len(tables), np.nan)                           # noqa: F821
    for (table, sex, name), value in anchors["value"].items():
        if name == "improve_factor" and table in tables:
            out[2 * tables.index(table) + ("M", "F").index(sex)] = float(value)
    return out


# --- The vectors: the 해지 table ---------------------------------------------

def lapse_paid_up():
    """The ``paid_up`` 해지 rate of each basis, at ``from_year`` 0: float64 [basis], the
    bases numbered as :func:`lapse_basis_code` numbers each point's.

    :func:`lapse_rates` has checked that each basis holds it, a number from 0 to 1;
    ``Projection.lapse_rate`` reads it between 납입완료 and the 연금개시일.
    """
    tbl = lapse_rates()
    bases = sorted(set(lapse_rates().index.get_level_values("basis")))
    out = np.zeros(len(bases), dtype="float64")                      # noqa: F821
    for i in range(len(bases)):
        out[i] = float(tbl.loc[(bases[i], "paid_up", 0), "lapse_rate"])
    return out


def lapse_in_payment():
    """The ``in_payment`` 해지 rate of each basis, at ``from_year`` 0: float64 [basis],
    which ``Projection.lapse_rate`` reads from the 연금개시일."""
    tbl = lapse_rates()
    bases = sorted(set(lapse_rates().index.get_level_values("basis")))
    out = np.zeros(len(bases), dtype="float64")                      # noqa: F821
    for i in range(len(bases)):
        out[i] = float(tbl.loc[(bases[i], "in_payment", 0), "lapse_rate"])
    return out


def lapse_step_count():
    """The number of the 해지 table's premium-paying steps, its ``premium_paying`` lines:
    an int.

    The scan's check: it asks :func:`lapse_rates` first, which checks the table, so that
    ``Projection.lapse_rate``, which loops over the steps from it, refuses a table it
    cannot read before it reads a step.  The steps are held line by line, each one's basis,
    first policy year and rate a vector of this length, in :func:`lapse_rates`' sorted
    order, by basis and then ``from_year``, so that the last step of a basis at or below a
    year is :mod:`~.Pension_KR_S`'s ``max(k for k in seg.index if k <= y)``: a vector by
    policy year would be sized by the file's last ``from_year``, which no rule bounds
    (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
    """
    tbl = lapse_rates().reset_index()
    return int(len(tbl[tbl["segment"] == "premium_paying"]))


def lapse_step_basis():
    """The basis of each premium-paying step: int64 [step], numbered as
    :func:`lapse_basis_code` numbers each point's."""
    bases = sorted(set(lapse_rates().index.get_level_values("basis")))
    tbl = lapse_rates().reset_index()
    names = tbl["basis"][tbl["segment"] == "premium_paying"].tolist()
    out = np.zeros(len(names), dtype="int64")                        # noqa: F821
    for i in range(len(names)):
        out[i] = bases.index(names[i])
    return out


def lapse_step_from():
    """The first 0-based policy year of each premium-paying step, ``from_year``: int64
    [step], whole and below ``2**53``, as :func:`lapse_rates` checks it."""
    tbl = lapse_rates().reset_index()
    return tbl["from_year"][tbl["segment"] == "premium_paying"].to_numpy(
        dtype="int64")


def lapse_step_rate():
    """The annual 해지 rate of each premium-paying step, ``lapse_rate``: float64 [step], a
    number from 0 to 1."""
    tbl = lapse_rates().reset_index()
    rates = tbl["lapse_rate"][tbl["segment"] == "premium_paying"]
    return pd.to_numeric(rates).to_numpy(dtype="float64")              # noqa: F821


# --- The vectors: the 공시이율 paths and the ladders --------------------------

def decl_path_last():
    """The last month of the valuation clock the paths are held to, ``read_last_mth``, an
    int.

    The last month any frame reads, whatever the file's months: 1,573, the last element of
    ``Projection``'s ``t`` cache, ``12 * (omega_age_max - issue_age_min + 1) +
    future_horizon_mth + 1``, derived in ``spec_sec.py``, since ``Data`` reads no
    Reference of ``Projection``'s; a test holds it to the spec.  :func:`decl_path_array`
    is that month plus one wide, the level in force there carried to it, so
    ``Projection.decl_rate`` reads every later month at it, as :mod:`~.Pension_KR_S`'s step
    function carries the last level forward; a row past it, which :func:`decl_paths`
    checks as it checks every other, is held nowhere, and ``Projection.proj_len`` refuses a
    frame that reads a path where it moves past it (:func:`decl_path_beyond`).  A change to
    ``omega_age_max``, ``issue_age_min`` or ``future_horizon_mth`` needs it derived again
    with the spec.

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


def decl_path_array():
    """The 공시이율 paths on the valuation clock: float64 [path, month].

    Row ``p`` is a path, numbered as :func:`path_code` numbers each point's, and column
    ``m`` the month of the valuation clock, from 0 to :func:`decl_path_last`, the last
    month any frame reads: the rate in force at month ``m``, the path's row at the last
    month at or before ``m``, :mod:`~.Pension_KR_S`'s step function, filled by slices, each
    rate from its month to the next row's, the last before :func:`decl_path_last` carried
    to it.  A row past that month is held nowhere, so a month the file gives far ahead
    neither widens the array nor refuses a point.  The months before a path's first,
    :func:`decl_path_first`, hold NaN, which no formula reads: ``Projection.decl_rate``, the
    one cell that reads the array, refuses a month before the path's first, naming the
    point.
    """
    last = decl_path_last()
    rows = decl_paths().reset_index()
    names = sorted(set(rows["decl_path_id"]))
    out = np.full((len(names), last + 1), np.nan)                    # noqa: F821
    for i in range(len(names)):
        path = rows[rows["decl_path_id"] == names[i]]
        months = path["from_mth"].tolist()
        rates = path["decl_rate"].tolist()
        for j in range(len(months)):
            start = months[j]
            end = months[j + 1] if j + 1 < len(months) else last + 1
            if start <= last:
                out[i, start:min(end, last + 1)] = float(rates[j])
    return out


def decl_path_first():
    """The first month of each 공시이율 path: int64 [path], the paths numbered as
    :func:`path_code` numbers them, each path's least ``from_mth``, which
    ``Projection.decl_rate`` refuses a month before."""
    rows = decl_paths().reset_index()
    names = sorted(set(rows["decl_path_id"]))
    out = np.zeros(len(names), dtype="int64")                        # noqa: F821
    for i in range(len(names)):
        out[i] = int(rows["from_mth"][rows["decl_path_id"] == names[i]].min())
    return out


def decl_path_beyond():
    """The first month past :func:`decl_path_last` at which each path's rate is not the
    one held there: int64 [path], the paths numbered as :func:`path_code` numbers them, -1
    where the path keeps that rate to its end.

    :func:`decl_path_array` holds no month past :func:`decl_path_last`, and
    ``Projection.decl_rate`` reads every later month at it.  A frame that read a path at
    or past the month it moves at would read the rate held in place of the path's own,
    the rate :mod:`~.Pension_KR_S`'s step function reads there, so ``Projection.proj_len``
    refuses such a frame, naming the point, the path and the month.  As shipped no path
    holds a month past :func:`decl_path_last` and no frame reads one; a smaller
    ``read_last_mth``, or a longer horizon without it, would make such a frame.  On a path
    whose first month is past :func:`decl_path_last` no rate is held, so its first row
    moves it.
    """
    last = decl_path_last()
    rows = decl_paths().reset_index()
    names = sorted(set(rows["decl_path_id"]))
    out = np.full(len(names), -1, dtype="int64")                     # noqa: F821
    for i in range(len(names)):
        path = rows[rows["decl_path_id"] == names[i]]
        months = path["from_mth"].tolist()
        rates = path["decl_rate"].tolist()
        held = float("nan")
        for j in range(len(months)):
            if months[j] <= last:
                held = float(rates[j])
            elif not float(rates[j]) == held:
                out[i] = months[j]
                break
    return out


def ladder_line_count():
    """The number of the ladders' lines: an int.

    The scan's check: it asks :func:`guar_ladders` first, which checks the table, so that
    ``Projection.min_guar_rate``, which loops over the lines from it, refuses a table it
    cannot read before it reads a line.  The lines are held one by one, each one's ladder,
    first policy year and floor a vector of this length, in :func:`guar_ladders`' sorted
    order, by ladder and then ``from_year``, so that the last line of a ladder at or below
    a year is :mod:`~.Pension_KR_S`'s ``max(k for k in tbl.index if k <= y)``, and every
    ladder holds a floor from year 0.
    """
    return int(len(guar_ladders()))


def ladder_line_ladder():
    """The ladder of each line: int64 [line], numbered as :func:`ladder_code` numbers
    each point's."""
    rows = guar_ladders().reset_index()
    ladders = sorted(set(rows["guar_ladder"]))
    names = rows["guar_ladder"].tolist()
    out = np.zeros(len(names), dtype="int64")                        # noqa: F821
    for i in range(len(names)):
        out[i] = ladders.index(names[i])
    return out


def ladder_line_from():
    """The first 0-based policy year of each line, ``from_year``: int64 [line]."""
    return guar_ladders().reset_index()["from_year"].to_numpy(dtype="int64")


def ladder_line_rate():
    """The 최저보증이율 of each line, ``min_guar_rate``: float64 [line], a number above
    -1."""
    rates = guar_ladders().reset_index()["min_guar_rate"]
    return pd.to_numeric(rates).to_numpy(dtype="float64")              # noqa: F821


# --- The pricing, expense and tax items ---------------------------------------

def prem_freq():
    """The premium instalments a year, an int: 12, which :func:`pricing_values` holds."""
    return int(float(pricing_values().loc["prem_freq", "value"]))


def annuity_freq():
    """The annuity instalments a year, an int: 12, which :func:`pricing_values` holds."""
    return int(float(pricing_values().loc["annuity_freq", "value"]))


def prem_int_rate():
    """The 예정이율, a float above -1."""
    return float(pricing_values().loc["prem_int_rate", "value"])


def avg_decl_rate():
    """The 평균공시이율, a float above -1, which the 별표 14 주6 deduction discounts at."""
    return float(pricing_values().loc["avg_decl_rate", "value"])


def acq_charge_rate():
    """The 계약체결비용 rate on the monthly 기본보험료, a float from 0 to 1."""
    return float(pricing_values().loc["acq_charge_rate", "value"])


def acq_charge_years():
    """The 계약체결비용's policy years, an int: whole, 0 or more, below ``2**53``, as
    :func:`pricing_values` holds it, so the float :mod:`~.Pension_KR_S` reads is this int
    exactly."""
    return int(float(pricing_values().loc["acq_charge_years", "value"]))


def maint_charge_rate():
    """The 계약관리비용 rate on the monthly 기본보험료 while premiums are paid, a float."""
    return float(pricing_values().loc["maint_charge_rate", "value"])


def maint_charge_rate_paid_up():
    """The 계약관리비용 rate after 납입완료, a float."""
    return float(pricing_values().loc["maint_charge_rate_paid_up", "value"])


def addl_charge_rate():
    """The charge the 추가납입보험료 bears, a float from 0 to 1."""
    return float(pricing_values().loc["addl_charge_rate", "value"])


def annuity_charge_rate():
    """The 연금수령기간 중 관리비용 on the 연금연액, a float from 0 to 1."""
    return float(pricing_values().loc["annuity_charge_rate", "value"])


def min_fund_ratio():
    """The minimum fund at the 연금개시일 as a share of the premiums paid, a float."""
    return float(pricing_values().loc["min_fund_ratio", "value"])


def mort_be_factor():
    """The best-estimate uplift on the annuitant table, a float, 0 or more."""
    return float(pricing_values().loc["mort_be_factor", "value"])


def surr_chg_years():
    """The 해약공제액's run-off in policy years, an int: whole, 2 or more."""
    return int(float(pricing_values().loc["surr_chg_years", "value"]))


def surr_chg_cap_rate():
    """The 별표 14 coefficient of a 무배당 contract, a float from 0 to 1."""
    return float(pricing_values().loc["surr_chg_cap_rate", "value"])


def surr_chg_cap_rate_par():
    """The 별표 14 coefficient of a 배당 contract, a float from 0 to 1."""
    return float(pricing_values().loc["surr_chg_cap_rate_par", "value"])


def surr_chg_cap_term_cap():
    """The 해약공제계수's cap on the premium term, in years, an int: whole, 0 or more."""
    return int(float(pricing_values().loc["surr_chg_cap_term_cap", "value"]))


def surr_chg_cap_level_years():
    """The years the loading is levelled over at most, an int: whole, 1 or more, a
    divisor."""
    return int(float(pricing_values().loc["surr_chg_cap_level_years", "value"]))


def loan_rate():
    """The 보험계약대출이율, a float above -1."""
    return float(pricing_values().loc["loan_rate", "value"])


def loan_draw_frac():
    """The share of the 해약환급금 the modelled loan draws, a float from 0 to 1."""
    return float(pricing_values().loc["loan_draw_frac", "value"])


def loan_draw_year():
    """The policy year the modelled loan is drawn at, an int: whole, 0 or more."""
    return int(float(pricing_values().loc["loan_draw_year", "value"]))


def holiday_start_year():
    """The policy year the modelled 납입유예 starts at, an int: whole, 0 or more."""
    return int(float(pricing_values().loc["holiday_start_year", "value"]))


def div_int_rate():
    """The rate the 계약자배당 accumulates at, a float above -1."""
    return float(pricing_values().loc["div_int_rate", "value"])


def expense_acq():
    """The acquisition cash expense per policy issued, a float, 0 or more."""
    return float(expense_values().loc["expense_acq", "value"])


def expense_maint_defer():
    """The maintenance cash expense per policy a year before the 연금개시일, a float."""
    return float(expense_values().loc["expense_maint_defer", "value"])


def expense_maint_payout():
    """The maintenance cash expense per policy a year in payment, a float."""
    return float(expense_values().loc["expense_maint_payout", "value"])


def expense_claim():
    """The claim handling expense per death claim, a float."""
    return float(expense_values().loc["expense_claim", "value"])


def inflation_rate():
    """The expense inflation, a float above -1."""
    return float(expense_values().loc["inflation_rate", "value"])


def comm_init_rate():
    """The initial commission rate on the annual 기본보험료, a float, 0 or more."""
    return float(expense_values().loc["comm_init_rate", "value"])


def comm_renewal_rate():
    """The renewal commission rate on the month's premiums, a float, 0 or more."""
    return float(expense_values().loc["comm_renewal_rate", "value"])


def credit_rate_low_income():
    """The 세액공제 rate, a float from 0 to 1."""
    return float(tax_values().loc["credit_rate_low_income", "value"])


def credit_cap():
    """The 세액공제 ceiling on a year's contributions, a float, 0 or more."""
    return float(tax_values().loc["credit_cap", "value"])


def other_income_tax_rate():
    """The 기타소득세 rate on a 연금외수령, a float from 0 to 1."""
    return float(tax_values().loc["other_income_tax_rate", "value"])


def pension_tax_rate_under70():
    """The 연금소득세 withholding under 70, a float from 0 to 1."""
    return float(tax_values().loc["pension_tax_rate_under70", "value"])


def pension_tax_rate_70to79():
    """The 연금소득세 withholding from 70 to 79, a float from 0 to 1."""
    return float(tax_values().loc["pension_tax_rate_70to79", "value"])


def pension_tax_rate_80plus():
    """The 연금소득세 withholding from 80, a float from 0 to 1."""
    return float(tax_values().loc["pension_tax_rate_80plus", "value"])


def pension_tax_rate_life():
    """The 연금소득세 withholding on a 종신계약, a float from 0 to 1."""
    return float(tax_values().loc["pension_tax_rate_life", "value"])


def min_annuity_age():
    """The 연금수령 test's minimum age, an int: whole, 0 or more, below ``2**53``."""
    return int(float(tax_values().loc["min_annuity_age", "value"]))


def min_account_years():
    """The 연금수령 test's years since the account opened, an int: whole, 0 or more."""
    return int(float(tax_values().loc["min_account_years", "value"]))


def limit_denominator_base():
    """The 연금수령한도's denominator base, 11, an int: whole, 0 or more."""
    return int(float(tax_values().loc["limit_denominator_base", "value"]))


def limit_uplift():
    """The 연금수령한도's uplift, 120/100, a float, 0 or more."""
    return float(tax_values().loc["limit_uplift", "value"])


def struck_unknown():
    """NaN, a float: a quantity struck at the 연금개시일 on a point valued after it, which no
    column gives.

    :mod:`~.Pension_KR_S` has no such point; ``Projection.annuity_fund_pp``,
    ``Projection.min_fund_pp``, the three annuity factors and the dividends accumulated on
    a point valued after its 연금개시일 return it, which no formula reads there, the
    annuity in payment and its 평가액 being read from the point instead.  A compiled
    formula holds no text, so each reads the value here, as ``Annuity_JP_SEC``'s
    ``Data.fund_unknown()`` holds its own.
    """
    return float("nan")


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

mort_anchor_file = "mort_anchor_table.csv"

lapse_table_file = "lapse_table.csv"

decl_rate_file = "decl_rate_table_sec.csv"

guar_rate_file = "guar_rate_table_sec.csv"

pricing_table_file = "pricing_table.csv"

expense_table_file = "expense_table.csv"

tax_table_file = "tax_table.csv"

future_horizon_mth = 120

holiday_max_years_max = 3

read_last_mth = 1573

math = ("Module", "math")

pd = ("Module", "pandas")

np = ("Module", "numpy")
