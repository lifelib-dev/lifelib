# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The seven input CSVs are read here, **once per model**, and referenced from
:mod:`~.Annuity_JP_SEC.Projection` as ``data``. :mod:`~.Annuity_JP_SEC.Projection` is
parameterized by ``idx``, the position of a model point in the table, so each
``Projection[i]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized
Space reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/individual_annuity/``, rather than data stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only. This follows
``annuallife.TradLife_A``; contrast ``basiclife.BasicTerm_S``, which keeps its inputs
*inside* the model through modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Annuity_JP_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Six of the tables are Annuity_JP_S's.** The mortality, anchor, lapse, pricing, expense
and commutation tables are the files :mod:`~.Annuity_JP_S` reads, read here in place: one
copy of each table serves both models, so an edit to one reaches both. The pricing,
expense and commutation tables are read by :mod:`~.Annuity_JP_S`'s own readers. The other
three, which :mod:`~.Annuity_JP_S`'s readers sort by their keys, are each read once by a
cell of the file's rows in the order of its lines: the table's check reads those, so that
a line it names is the file's, and :mod:`~.Annuity_JP_S`'s reader sorts them, its value
unchanged. The model point table, ``model_point_table_sec.csv``, is this model's
own, beside :mod:`~.Annuity_JP_S`'s ``model_point_table.csv``, which this model never
opens. Three rows of the pricing table, ``int_rate_defer``, ``int_rate_payout`` and
``loan_rate``, are :mod:`~.Annuity_JP_S`'s rates on the current issue cohort; this model
reads each point's own from its row instead, the rate its contract was issued on.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        model_point_table()             model_point_table_sec.csv
mort_table_file         mort_table_rows()               mort_table.csv
mort_anchor_file        mort_anchor_table_rows()        mort_anchor_table.csv
lapse_table_file        lapse_table_rows()              lapse_table.csv
pricing_table_file      pricing_table()                 pricing_table.csv
expense_table_file      expense_table()                 expense_table.csv
commute_factor_file     commute_factor_table()          commute_factor_table.csv
======================  ==============================  ==========================

**The model point table is checked as it is read.** Twelve of its columns are the
in-force interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``;
the basis fixed at issue, ``int_rate_defer``, ``int_rate_payout`` and ``loan_rate``, which
:mod:`~.Annuity_JP_S` reads from the pricing table; and the opening state of a point in
force, ``lives_if_init``, ``av_pp_prev_anniv_init``, ``apl_bal_init``, ``loan_pp_init``,
``div_acc_pp_init``, ``annuity_amount_pp_init`` and ``surv_to_payout_init``, the last five
each present exactly where a formula reads it and blank everywhere else.
:func:`model_point_table` refuses a table that lacks a column, holds a ``point_id`` that
is not a whole number below ``2**53`` in size or repeats one, holds a count, a duration, a
basis or a state no policy can have, or a policy to be issued more than
``future_horizon_mth`` months after the valuation date, 120 as shipped.
It refuses, too, what :mod:`~.Annuity_JP_S` projects without a word or raises on naming
nothing (JPLIB-SEC-PLAN.md §6.9, *S's own defects met*): a flag that is not True or False,
or 0 or 1, since ``bool`` of a blank is True and one text cell makes the column text,
where ``bool("0")`` is True; a blank ``rate_new``, which ``max(0.0, ·)`` loses; a blank
``div_rate`` or ``db_ratio``, which raises ``int(nan)`` deep in the annuity's amount; an
integer column that is not whole, which ``int()`` truncates, 30.6 to 30; a
``commute_rate`` past 1, which drives the count below 0 with every check passing; a
guarantee past the payout table's terminal age, of which 58 of 60 instalments are paid
while the check passes; the 税制適格特約 claimed where its conditions fail, which
``tax_rider()`` would refuse but no formula calls; and the three zero divisors the tables
and the point's columns decide, on each of which :mod:`~.Annuity_JP_S` raises
``ZeroDivisionError`` naming nothing: a deferral table's rate of 1 at an age the fund's
recursion reads; on the life form a best-estimate deferral rate of 1, which takes every
life, so that the share in payout divides by a survival to the switch of 0; and on the
certain form a payout rate above 0 too small to move 1, whose annuity factor is 0. The
checks run in turn, and the first that fails raises, naming the missing column or every
point that fails it.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, is refused, naming the file, the column and its lines; so are keys that repeat or
leave a gap the projection would read. A value that is blank, text, infinite or outside
its range is refused, naming the file, the column and its lines, whether or not a point
reads it. The check of each table is in the cell a projection asks before it reads the
table, and the one its arrays and extents are sized from: :func:`mort_ages` for the
mortality table, beside :func:`mort_age_first`; :func:`omega_ages` for the anchor table;
:func:`lapse_rates` for the lapse table; :func:`pricing_values` and
:func:`expense_values` for the two bases; and :func:`commute_last_year` for the
commutation factors. A read below a mortality table's first age is refused by the one
``Projection`` cell that reads the table, naming the point, where :mod:`~.Annuity_JP_S`'s
lookup raised ``KeyError``: ``mort_rate_at_age``.

The anchors are held, besides, inside the domain of the graduation check that reads them,
:mod:`~.Annuity_JP_S`'s Makeham law fitted through the payout table's three and its
log-linear interpolation between the death-cover table's. Where the fit or the check
would raise, naming nothing, ``ZeroDivisionError``, ``OverflowError``, ``TypeError`` or
``ValueError``, or would fit a law through ages it does not take, :func:`omega_ages`
refuses the anchors, or the rate whose log the check takes, by name, before any point
reads them (JPLIB-SEC-PLAN.md §9 item 7: S's defect, refused in the SEC model only).

**The vectors.** The readers and the checks return what the files hold, and no
:mod:`~.Annuity_JP_SEC.Projection` cell but ``model_point``, a reporting cell, and the
label accessors that read through it, reads them; nor does any but three of the four
engine cells, ``pricing_basis``, ``expense_basis`` and ``mort_anchor_ages``, kept for a
reader and for the comparison with :mod:`~.Annuity_JP_S`, which no compiled cell calls.
The others read the arrays and numbers below instead, an array one element at a time, a
model point's attribute being the element at its position, ``data.issue_age()[idx]``.
That is what lets the model compile to C, as ``basiclife.BasicTerm_SC`` does: each array
is a numpy vector or table of int64 or float64, which compiles to a typed memoryview,
never one of bools, objects or text, and each count, extent, bound or rate is an int or a
float.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.Annuity_JP_S` reads each value: the sex into the row of the mortality
tables it selects, M 0 and F 1; the payout form into a flag, 1 where it is ``life_guar``,
:mod:`~.Annuity_JP_S`'s ``payout_form() == "certain"`` negated; and each flag column, True
or False or 0 or 1 as read, into an int, ``bool`` of the value as :mod:`~.Annuity_JP_S`
reads it. The policy's label and the three columns that record where the generator took a
row from stay text: no formula reads them. And each table keyed by more than a number
becomes an integer-indexed array, or a number. The two mortality tables, keyed by table,
sex and age, are tabled by table and sex, row ``2 * table + sex`` in the numbering of
``Projection``'s table codes, each row held from its own first age, :func:`mort_age_first`,
each row's terminal age beside it; the anchors are tabled by table and sex alike, each
row's in the order of their ages, beside its count; the lapse table's premium-paying
segment is held as its steps, their keys and their rates by step, beside their count, and
the one row of each other segment that a formula reads as a float; the commutation factors
are a vector by the instalments left; and each row of the pricing table but the three
rates this model reads from the point, and each row of the expense table, is a float, or
an int where it is a whole number of years, ``surr_charge_years`` and ``loan_draw_year``:

==============================  =======  =====================  ===========================
Cells                           dtype    Shape                  From
==============================  =======  =====================  ===========================
point_id()                      int64    [point]                the table's index
issue_age()                     int64    [point]                ``issue_age``
sex_code()                      int64    [point]                ``sex``: 0 for M, 1 for F
premium_term_y()                int64    [point]                ``premium_term_y``
defer_gap_y()                   int64    [point]                ``defer_gap_y``
annuity_start_age()             int64    [point]                ``annuity_start_age``
premium_pp()                    float64  [point]                ``premium_pp``
is_life_form()                  int64    [point]                ``payout_form``, 1 where
                                                                ``life_guar``
payout_term_y()                 int64    [point]                ``payout_term_y``
guar_term_y()                   int64    [point]                ``guar_term_y``
db_ratio()                      float64  [point]                ``db_ratio``
tax_rider()                     int64    [point]                ``tax_rider``, 0/1
apl_on()                        int64    [point]                ``apl_on``, 0/1
loan_on()                       int64    [point]                ``loan_on``, 0/1
commute_rate()                  float64  [point]                ``commute_rate``
div_rate()                      float64  [point]                ``div_rate``
rate_new()                      float64  [point]                ``rate_new``
policy_count()                  float64  [point]                ``policy_count``
duration_mth()                  int64    [point]                ``duration_mth``
int_rate_defer()                float64  [point]                ``int_rate_defer``
int_rate_payout()               float64  [point]                ``int_rate_payout``
loan_rate()                     float64  [point]                ``loan_rate``
lives_if_init()                 float64  [point]                ``lives_if_init``
av_pp_prev_anniv_init()         float64  [point]                ``av_pp_prev_anniv_init``
apl_bal_init()                  float64  [point]                ``apl_bal_init``, NaN if
                                                                blank
loan_pp_init()                  float64  [point]                ``loan_pp_init``, NaN if
                                                                blank
div_acc_pp_init()               float64  [point]                ``div_acc_pp_init``, NaN if
                                                                blank
annuity_amount_pp_init()        float64  [point]                ``annuity_amount_pp_init``,
                                                                NaN if blank
surv_to_payout_init()           float64  [point]                ``surv_to_payout_init``,
                                                                NaN if blank
mort_age_first()                int64    [table × sex]          *mort_table.csv*, checked
mort_table_array()              float64  [table × sex, age]     *mort_table.csv*
omega_age_array()               int64    [table × sex]          *mort_anchor_table.csv*,
                                                                checked
mort_anchor_count()             int64    [table × sex]          *mort_anchor_table.csv*
mort_anchor_age_array()         int64    [table × sex, anchor]  *mort_anchor_table.csv*
mort_anchor_rate_array()        float64  [table × sex, anchor]  *mort_anchor_table.csv*
lapse_step_count()              int      scalar                 *lapse_table.csv*, checked
lapse_step_years()              int64    [step]                 *lapse_table.csv*
lapse_step_rates()              float64  [step]                 *lapse_table.csv*
lapse_rate_defer_gap()          float    scalar                 *lapse_table.csv*
lapse_rate_pre_annuitisation()  float    scalar                 *lapse_table.csv*
commute_last_year()             int      scalar                 *commute_factor_table.csv*,
                                                                checked
commute_factor_array()          float64  [instalments left]     *commute_factor_table.csv*
expense_loading()               float    scalar                 *pricing_table.csv*,
                                                                checked
annuitisation_charge()          float    scalar                 *pricing_table.csv*
surr_charge_years()             int      scalar                 *pricing_table.csv*
surr_charge_prems()             float    scalar                 *pricing_table.csv*
mort_be_factor_defer()          float    scalar                 *pricing_table.csv*
mort_be_factor_payout()         float    scalar                 *pricing_table.csv*
annuity_round_to()              float    scalar                 *pricing_table.csv*
div_int_rate()                  float    scalar                 *pricing_table.csv*
apl_rate()                      float    scalar                 *pricing_table.csv*
loan_draw_frac()                float    scalar                 *pricing_table.csv*
loan_draw_year()                int      scalar                 *pricing_table.csv*
lapse_dyn_phi()                 float    scalar                 *pricing_table.csv*
lapse_dyn_cap()                 float    scalar                 *pricing_table.csv*
commute_int_rate()              float    scalar                 *pricing_table.csv*
expense_acq()                   float    scalar                 *expense_table.csv*,
                                                                checked
comm_init_rate()                float    scalar                 *expense_table.csv*
comm_renewal_rate()             float    scalar                 *expense_table.csv*
expense_maint_defer()           float    scalar                 *expense_table.csv*
expense_maint_payout()          float    scalar                 *expense_table.csv*
expense_claim()                 float    scalar                 *expense_table.csv*
inflation_rate()                float    scalar                 *expense_table.csv*
fund_unknown()                  float    scalar                 NaN: no file gives it
==============================  =======  =====================  ===========================

**An array is read by element, never whole,** in this Space as in
:mod:`~.Annuity_JP_SEC.Projection`. The compiler types an array cell as a memoryview only
once it has seen that every use of it, in either Space, is an element read: one ``len()``,
slice, loop over it or numpy call on it anywhere, and the cell compiles as a Python object.
So an array derived here reads the table's column, or another cell's array element by
element, and a width comes from a table or an extent cell.

**No array is sized by a key a file gives** (JPLIB-SEC-PLAN.md §4, *Decided at the review
of M8*). The lapse table's steps are held as rows, not filled out by policy year: a step's
key is a year the file gives, and a vector by year would be as long as the last key, 8 TiB
at ``2**40``, which :func:`lapse_rates` accepts and :mod:`~.Annuity_JP_S` reads.
``Projection.lapse_rate_base`` reads the last step at or below the completed policy years
by a loop over the steps, as :mod:`~.Annuity_JP_S`'s
``max(y for y in seg.index if y <= d)`` does. The mortality arrays are held from each
row's first age, as wide as the longest row, and the anchors' arrays as wide as the most
anchors a row holds, so that a table moved whole to far ages, which every frame refuses
by name, is no wider.

**The graduated rate is not tabled by age.** ``Projection.mort_rate_graduated``, the rate
the graduation check compares, computes :mod:`~.Annuity_JP_S`'s Makeham law at the age it
reads, or its log-linear interpolation between the death-cover table's anchors, and
``Projection.makeham_coeff`` fits the law through the payout table's anchors, with Python's
``math.log`` and ``math.exp``, and ``round``, the calls a compiled projection cell of this
model keeps, admitted in those two cells alone, so that every age has
:mod:`~.Annuity_JP_S`'s rate.

**What cannot be held is refused** when the table is first read, naming every point at
fault, beside the checks above: a ``point_id`` that is not a whole number below ``2**53``
in size, when :func:`point_id` is first read, as a refusal reads it.
:func:`model_point_table` has already refused an age, a term or a duration that is not a
whole number below ``2**53`` in size, which numpy would otherwise cast to the least int64
without a word, and :func:`mort_ages`, :func:`omega_ages`, :func:`lapse_rates`,
:func:`pricing_values` and :func:`commute_last_year` an age, a key or a count of years
likewise. Each padded array pads what no file holds, NaN where it holds floats and -1
where it holds ints, and its readers read inside what the file holds alone: the mortality
rates past a row's last age, the anchors past a row's count, and the commutation factor
at no instalments left.

.. rubric:: The mortality tables are constructions, not copies

生保標準生命表2018（死亡保険用）and 生保標準生命表2007（年金開始後用）are published by 日本アクチュアリー会 at
stable public URLs, free and in full — anyone can retrieve them and check a rate. But the
publisher's site terms prohibit reproduction, alteration and transmission to third
parties without written consent, so **this library ships no copy of either table**.

What :func:`mort_table` reads is :mod:`~.Annuity_JP_S`'s **[std] construction**: 死亡保険用
the canonical jplib table, its anchors quoted under attribution [REG-R18] and joined
log-linearly in age from 18, the table's first age, and 年金開始後用 a Makeham law fitted to
three published male spot rates, the female rows a four-year age setback.
:mod:`~.Annuity_JP_S`'s ``Data`` docstring gives the construction. To swap in a licensed
or company basis, replace ``mort_table.csv`` with a same-schema file, or point
``mort_table_file`` at a different name, and clear the cache; the change reaches
:mod:`~.Annuity_JP_S` too, which reads the same file. A compiled model clears no cache,
so there the name is set on a package just imported, before anything is read.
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

    Indexed by ``point_id``.  Twelve columns are the in-force interface:
    ``policy_count`` and ``duration_mth``, the completed policy months at the valuation
    date, as in ``basiclife.BasicTerm_SE``; ``int_rate_defer``, ``int_rate_payout`` and
    ``loan_rate``, the basis the contract was issued on; and the seven of a point's opening
    state.  The rest are :mod:`~.Annuity_JP_S`'s, but ``pols_if_init``, which
    ``policy_count`` replaces, and ``row_kind``, ``source_policy_id`` and ``source_mth``,
    which record where the generator took each shipped row from and which no formula
    reads.

    Below, ``n`` is the policy month of the 年金支払開始日, ``12 (annuity_start_age -
    issue_age)``, ``d_0`` the anniversary on or before the valuation date,
    ``max(duration_mth, 0) // 12``, and a point *in payout* one valued after ``n``.  The
    checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` among them;
    2. each ``point_id`` is a whole number, read by its value, so that a label written
       ``3.0`` is 3, and below ``2**53`` in size, as the family's compiled models hold
       it, a refusal naming every label at fault, text and a blank among them; and no
       ``point_id`` appears twice;
    3. ``policy_id`` is text, which the reports print as it is;
    4. ``policy_count`` is a number, zero or more;
    5. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a policy in force, 0 for one issued at the valuation date, negative for one issued
       later; and a policy in force counts above 0 policies: a point whose policies have
       all left owes nothing, as :mod:`~.Annuity_JP_S`'s rows do after the 自動振替貸付
       lapses every policy or every policy commutes, at a count of 0;
    6. no policy is issued more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a horizon that is not a finite
       number, not whole or below 0 is itself refused;
    7. each of ``tax_rider``, ``apl_on`` and ``loan_on`` is True or False, or 0 or 1, as
       read: :mod:`~.Annuity_JP_S` reads each with ``bool``, and ``bool`` of a blank, NaN,
       is True, and of any text, ``"0"`` and ``"False"`` among it, True too;
    8. ``sex`` is M or F, and ``payout_form`` certain or life_guar;
    9. ``issue_age``, ``premium_term_y``, ``defer_gap_y``, ``annuity_start_age``,
       ``payout_term_y`` and ``guar_term_y`` are whole numbers, below ``2**53`` in size,
       which :mod:`~.Annuity_JP_S` reads with ``int``, so that 30.6 would be 30;
    10. ``annuity_start_age`` is ``issue_age + premium_term_y + defer_gap_y``, which
        :mod:`~.Annuity_JP_S` raises on naming no point;
    11. ``premium_term_y`` and ``defer_gap_y``, the 据置期間, are 0 or more, ``guar_term_y``
        0 or more, and ``payout_term_y`` 1 or more, where the certain annuity-due factor
        would divide by 0;
    12. ``premium_pp`` is a number above 0; ``db_ratio`` and ``commute_rate`` are numbers
        from 0 to 1, a blank among what fails; ``div_rate`` a number, 0 or more, the
        契約者配当 being a share of surplus, 0 where there is none, and never a charge; and
        ``rate_new`` a finite number;
    13. the 税制適格特約, where claimed, is the contract the rider allows [S1]: a 保険料払込期間
        of 10 years or more, a start age of 60 or more, and a payment or guarantee period
        of 10 years or more, ``payout_term_y`` on the certain form and ``guar_term_y`` on
        the life form;
    14. the payout ends at or below the payout table's terminal age for the sex, ω, as
        :func:`omega_ages` gives it: ``annuity_start_age + guar_term_y`` at most ω on the
        life form, whose guarantee would otherwise pay past the frame, and
        ``annuity_start_age + payout_term_y`` at most ω on the certain form, whose cover
        is then no longer than the life form's at the same issue age; the start age is at
        most the deferral table's terminal age, past which the fund's recursion divides by
        ``1 - q'``, 0 there; and at each age the deferral reads, from ``issue_age + d_0``
        to ``annuity_start_age - 1``, on a point valued at or before ``n``, the deferral
        table's rate for the sex is below 1, where the fund's recursion divides by ``1 -
        q'`` too, and, on the life form, ``mort_be_factor_defer`` times it is below 1,
        where ``Projection.mort_rate``, ``min(f q, 1.0)``, is 1 and takes every life, and
        the share in payout divides by the survival to the switch, 0 there.  A rate of 1
        at the start age is read by neither, and a product an ulp below 1 takes no life
        whole: each is accepted, as :mod:`~.Annuity_JP_S` runs on each;
    15. ``int_rate_defer``, ``int_rate_payout`` and ``loan_rate`` are finite numbers, 0 or
        more: no 算出方法書 of the product's took a negative rate; and on a certain-form
        point valued at or before ``n``, ``int_rate_payout`` is 0 or above ``2**-53``,
        where a rate that does not move 1, ``1.0 + i == 1.0``, makes the annuity-due
        factor 0, which the 基本年金額 divides by;
    16. ``lives_if_init``, the annuitant's survival entering month 0, is a number from 0 to
        1, 1 on a policy not yet in force, and above 0 on a point valued at or before
        ``n`` and on a life-form point valued at or after its guarantee's end, where an
        annuitant who has died leaves no contract; 0 is the state of a point in payout
        inside its certain period or guarantee whose annuitant has died;
    17. ``av_pp_prev_anniv_init``, the 保険料積立金 at ``d_0``, before its premium, or on a
        point in payout ``V(n_y)``, :mod:`~.Annuity_JP_S`'s ``av_pp(n_y)``, the fund at the
        switch before the loan and the APL are taken from it, the 年金原資 plus those
        balances, is a finite number, and 0 at ``d_0 = 0``, where :mod:`~.Annuity_JP_S`
        holds it 0.  It is required on every row, where rules 18 to 22 hold each balance
        after it present exactly where a formula reads it: in payout, whether a formula
        reads this one turns on the tables as well as the point, ``av_at_m``'s
        interpolation reading it through the first payout year and the 契約者貸付's cap at
        each anniversary past the draw the frame reaches, on a point with ``loan_on``,
        where the pricing table's draw year and the payout table's terminal age put them;
        so it is held on every row, 0 at ``d_0 = 0``, as Endowment_JP_SEC's and
        WholeLife_JP_SEC's loan columns are 0 before their first anniversary;
    18. ``apl_bal_init``, the 自動振替貸付 balance at ``d_0``, is a finite number, 0 or
        more, on a point with ``apl_on`` at ``d_0`` 1 or more, and blank on every other;
    19. ``loan_pp_init``, the 契約者貸付 at ``d_0``, is a finite number, 0 or more, on a
        point with ``loan_on`` valued after the draw, ``duration_mth`` above ``12
        loan_draw_year``, and blank on every other, the draw at the valuation date being
        month 0's event;
    20. ``div_acc_pp_init``, the accumulated 契約者配当 at ``d_0``, is a finite number, 0
        or more, on a point valued at ``d_0`` 1 or more and at or before ``n``, where the
        基本年金額 is struck in the frame, and blank on every other;
    21. ``annuity_amount_pp_init``, the 基本年金額 struck at ``n``, is a finite number, 0 or
        more, on a point in payout, and blank on every other;
    22. ``surv_to_payout_init``, the annuitant's survival to ``n``, is a number above 0
        and at most 1 on a life-form point in payout inside its guarantee, at or above
        ``lives_if_init``, survival only falling, and blank on every other.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    held = ("apl_bal_init", "loan_pp_init", "div_acc_pp_init", "annuity_amount_pp_init",
            "surv_to_payout_init")
    read = ("point_id", "policy_id", "sex", "issue_age", "premium_term_y", "defer_gap_y",
            "annuity_start_age", "premium_pp", "payout_form", "payout_term_y",
            "guar_term_y", "db_ratio", "tax_rider", "apl_on", "loan_on", "commute_rate",
            "div_rate", "rate_new", "policy_count", "duration_mth", "int_rate_defer",
            "int_rate_payout", "loan_rate", "lives_if_init", "av_pp_prev_anniv_init",
            *held)
    for column in read:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    table = table.set_index("point_id")
    labels = pd.to_numeric(pd.Series(table.index), errors="coerce")  # noqa: F821
    bad = table.index[~(labels % 1 == 0).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: point_id must be a whole number; {bad} is not")
    bad = table.index[~(labels.astype("float64").abs() < 2.0 ** 53).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: point_id must be below 2**53 in size; {bad} is not")
    table.index = pd.Index(labels.to_numpy(dtype="int64"), name="point_id")  # noqa: F821
    repeated = table.index[table.index.duplicated()].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")

    def number(column):
        return pd.to_numeric(table[column], errors="coerce")         # noqa: F821

    def refuse(bad, what):
        points = table.index[bad].tolist()
        if points:
            raise ValueError(f"{name}: {what}; it is not at point_id {points}")

    text = table["policy_id"].map(lambda v: isinstance(v, str)).astype(bool)
    refuse(~text, "policy_id must be text")
    count = number("policy_count")
    refuse(~((count >= 0) & (count < float("inf"))),
           "policy_count must be a number, zero or more")
    months = number("duration_mth")
    refuse(~(months % 1 == 0), "duration_mth must be a whole number of months")
    refuse(~(months.abs() < 2.0 ** 53), "duration_mth must be below 2**53 months")
    refuse((months > 0) & ~(count > 0),
           "policy_count must be above 0 on a policy in force, duration_mth above 0: a "
           "point whose policies have all lapsed, commuted or died owes nothing")
    horizon = future_horizon_mth                                     # noqa: F821
    if not horizon - horizon == 0.0:
        raise ValueError(f"future_horizon_mth must be a finite number of months, not "
                         f"{float(horizon)}")
    if not horizon % 1.0 == 0.0:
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
    for column in ("tax_rider", "apl_on", "loan_on"):
        flag = table[column].map(
            lambda v: isinstance(v, (bool, np.bool_))                # noqa: F821
            or (isinstance(v, (int, float, np.integer, np.floating))  # noqa: F821
                and (v == 0 or v == 1))).astype(bool)
        refuse(~flag, f"{column} must be True or False, or 0 or 1")
    refuse(~table["sex"].isin(("M", "F")), "sex must be M or F")
    refuse(~table["payout_form"].isin(("certain", "life_guar")),
           "payout_form must be certain or life_guar")
    ints = {}
    for column in ("issue_age", "premium_term_y", "defer_gap_y", "annuity_start_age",
                   "payout_term_y", "guar_term_y"):
        v = number(column)
        refuse(~(v % 1 == 0), f"{column} must be a whole number")
        refuse(~(v.abs() < 2.0 ** 53), f"{column} must be below 2**53 in size")
        ints[column] = v.astype("int64")
    x, m, d = ints["issue_age"], ints["premium_term_y"], ints["defer_gap_y"]
    start, k, g = (ints["annuity_start_age"], ints["payout_term_y"],
                   ints["guar_term_y"])
    refuse(~(start == x + m + d),
           "annuity_start_age must be issue_age + premium_term_y + defer_gap_y")
    refuse(~(m >= 0), "premium_term_y must be 0 or more")
    refuse(~(d >= 0), "defer_gap_y, the sueoki kikan, must be 0 or more")
    refuse(~(k >= 1), "payout_term_y must be 1 or more")
    refuse(~(g >= 0), "guar_term_y must be 0 or more")
    premium = number("premium_pp")
    refuse(~((premium > 0) & (premium < float("inf"))),
           "premium_pp must be a number above 0")
    for column in ("db_ratio", "commute_rate"):
        v = number(column)
        refuse(~((v >= 0) & (v <= 1)), f"{column} must be a number from 0 to 1")
    v = number("div_rate")
    refuse(~((v >= 0) & (v < float("inf"))), "div_rate must be a number, 0 or more")
    v = number("rate_new")
    refuse(~((v > -float("inf")) & (v < float("inf"))),
           "rate_new must be a finite number")
    life = table["payout_form"] == "life_guar"
    rider = table["tax_rider"].map(bool).astype(bool)
    term = k.where(~life, g)
    refuse(rider & ~((m >= 10) & (start >= 60) & (term >= 10)),
           "the zeisei tekikaku tokuyaku, where claimed, needs a premium_term_y of 10 or "
           "more, an annuity_start_age of 60 or more, and a payout_term_y on the certain "
           "form, or a guar_term_y on the life form, of 10 or more")
    omega = omega_ages()
    payout = table["sex"].map(lambda s: omega.loc[("annuity_payout_2007", s)])
    death = table["sex"].map(lambda s: omega.loc[("death_cover_2018", s)])
    refuse(life & ~(start + g <= payout),
           "annuity_start_age + guar_term_y must be at most the payout table's terminal "
           "age for the sex, a guarantee that ends inside the frame")
    refuse(~life & ~(start + k <= payout),
           "annuity_start_age + payout_term_y must be at most the payout table's "
           "terminal age for the sex, so that the certain form's cover is no longer than "
           "the life form's")
    refuse(~(start <= death),
           "annuity_start_age must be at most the death_cover_2018 table's terminal age "
           "for the sex, past which the fund's recursion divides by 0")
    n = 12 * (start - x)
    s0 = months.clip(lower=0) // 12
    rows = mort_table_rows()
    cover = (rows["table"] == "death_cover_2018").to_numpy()
    rates = pd.to_numeric(rows["mort_rate"]).to_numpy()              # noqa: F821
    factor = float(pricing_values().loc["mort_be_factor_defer"])

    def deferral_reads(hit, on):
        # The points ``on`` whose deferral reads an age where ``hit`` holds for their sex,
        # from issue_age + d_0 to annuity_start_age - 1, empty from the switch on.
        found = pd.Series(False, index=table.index)                  # noqa: F821
        for age, sex in zip(pd.to_numeric(rows["age"])[cover & hit],  # noqa: F821
                            rows["sex"][cover & hit]):
            found = found | (on & (table["sex"] == sex) & (x + s0 <= age)
                             & (start - 1 >= age))
        return found

    refuse(deferral_reads(rates == 1.0, True),
           "the death_cover_2018 table's rate for the sex must be below 1 at each age the "
           "fund's recursion reads, issue_age + max(duration_mth, 0) // 12 to "
           "annuity_start_age - 1, where it divides by 1 - q', 0 at a rate of 1")
    refuse(deferral_reads(factor * rates >= 1.0, life),
           "mort_be_factor_defer times the death_cover_2018 table's rate for the sex must "
           "be below 1 at each age the deferral reads on the life form, issue_age + "
           "max(duration_mth, 0) // 12 to annuity_start_age - 1, where a rate of 1 takes "
           "every life and the share in payout divides by the survival to the switch, 0")
    for column in ("int_rate_defer", "int_rate_payout", "loan_rate"):
        v = number(column)
        refuse(~((v >= 0) & (v < float("inf"))),
               f"{column} must be a finite number, 0 or more")
    i = number("int_rate_payout")
    refuse(~life & (months <= n) & (i > 0) & (1.0 + i == 1.0),
           "int_rate_payout must be 0 or above 2**-53 on a certain-form point valued at "
           "or before the switch, 12 (annuity_start_age - issue_age), where a rate that "
           "does not move 1 makes the annuity factor annuity_amount_pp divides by 0")
    lives = number("lives_if_init")
    refuse(~((lives >= 0) & (lives <= 1)), "lives_if_init must be a number from 0 to 1")
    refuse((months <= 0) & ~(lives == 1),
           "lives_if_init must be 1 on a policy not yet in force, duration_mth 0 or less")
    guarantee_end = n + 12 * g
    refuse(((months <= n) | (life & (months >= guarantee_end))) & ~(lives > 0),
           "lives_if_init must be above 0 on a point valued at or before the switch, "
           "12 (annuity_start_age - issue_age), and on a life-form point valued at or "
           "after its guarantee's end, where an annuitant who has died leaves no "
           "contract")
    fund = number("av_pp_prev_anniv_init")
    refuse(~((fund > -float("inf")) & (fund < float("inf"))),
           "av_pp_prev_anniv_init must be a finite number")
    refuse((s0 == 0) & ~(fund == 0),
           "av_pp_prev_anniv_init must be 0 at the issue anniversary, duration_mth "
           "below 12")
    loan_year = pricing_values().loc["loan_draw_year"]
    where = {
        "apl_bal_init": (table["apl_on"].map(bool).astype(bool) & (s0 >= 1),
                         "on a point with apl_on valued at its first anniversary or "
                         "later, duration_mth 12 or more"),
        "loan_pp_init": (table["loan_on"].map(bool).astype(bool)
                         & (months > 12 * loan_year),
                         f"on a point with loan_on valued after the draw, duration_mth "
                         f"above 12 loan_draw_year, {int(12 * loan_year)}"),
        "div_acc_pp_init": ((s0 >= 1) & (months <= n),
                            "on a point valued at its first anniversary or later, "
                            "duration_mth 12 or more, and at or before the switch, "
                            "12 (annuity_start_age - issue_age)"),
        "annuity_amount_pp_init": (months > n,
                                   "on a point valued after the switch, duration_mth "
                                   "above 12 (annuity_start_age - issue_age)"),
        "surv_to_payout_init": (life & (months > n) & (months < guarantee_end),
                                "on a life-form point valued after the switch inside "
                                "its guarantee, duration_mth above 12 (annuity_start_age "
                                "- issue_age) and below that plus 12 guar_term_y"),
    }
    for column, (read_at, what) in where.items():
        v = number(column)
        if column == "surv_to_payout_init":
            ok, domain = (v > 0) & (v <= 1), "a number above 0 and at most 1"
        else:
            ok, domain = (v >= 0) & (v < float("inf")), "a finite number, 0 or more"
        refuse(read_at & ~ok, f"{column} must be {domain} {what}")
        refuse(~read_at & table[column].notna(),
               f"{column} must be blank but {what}, where no formula reads it")
    survival = number("surv_to_payout_init")
    refuse(where["surv_to_payout_init"][0] & ~(lives <= survival),
           "lives_if_init must be at most surv_to_payout_init, survival only falling")
    return table


def mort_table_rows():
    """*mort_table.csv*'s rows in the order of its lines, the file's one read.

    :func:`mort_ages` checks them, naming the file's lines, and :func:`mort_table` sorts
    them by their keys.
    """
    return pd.read_csv(input_dir() / mort_table_file)                # noqa: F821


def mort_table():
    """The [std] mortality rates by table, sex and age, from *mort_table.csv*.

    :mod:`~.Annuity_JP_S`'s reader's value, unchanged: :func:`mort_table_rows` indexed by
    ``table``, ``sex`` and ``age`` and sorted, as :mod:`~.Annuity_JP_S` reads the file;
    :func:`mort_ages` checks the table.  Two
    tables live in the file under the ``table`` key: ``death_cover_2018`` for the deferral
    phase and ``annuity_payout_2007`` for the annuity in payment.  Neither is a copy of a
    日本アクチュアリー会 file; both are constructions anchored to the quoted rates in
    :func:`mort_anchor_table`.  The ``age`` key is an attained 保険年齢, read at
    ``Projection.age(t)`` on the policy clock.
    """
    return mort_table_rows().set_index(["table", "sex", "age"]).sort_index()


def mort_anchor_table_rows():
    """*mort_anchor_table.csv*'s rows in the order of its lines, the file's one read.

    :func:`omega_ages` checks them, naming the file's lines, and :func:`mort_anchor_table`
    sorts them by their keys.
    """
    return pd.read_csv(input_dir() / mort_anchor_file)               # noqa: F821


def mort_anchor_table():
    """The published spot rates each construction is anchored to, and its omega age.

    :mod:`~.Annuity_JP_S`'s reader's value, unchanged: :func:`mort_anchor_table_rows`
    indexed by ``table`` and ``sex`` and sorted; :func:`omega_ages` checks the table.  Read
    from *mort_anchor_table.csv*: the sourced ages of the canonical 死亡保険用 table, and
    three spot rates per sex on 年金開始後用.
    """
    return mort_anchor_table_rows().set_index(["table", "sex"]).sort_index()


def lapse_table_rows():
    """*lapse_table.csv*'s rows in the order of its lines, the file's one read.

    :func:`lapse_rates` checks them, naming the file's lines, and :func:`lapse_table` sorts
    them by their keys.
    """
    return pd.read_csv(input_dir() / lapse_table_file)               # noqa: F821


def lapse_table():
    """The [std] 解約・失効 rates by phase segment, read from *lapse_table.csv*.

    :mod:`~.Annuity_JP_S`'s reader's value, unchanged: :func:`lapse_table_rows` indexed by
    ``segment`` and ``from_year`` and sorted; :func:`lapse_rates` checks the table, and
    returns it with its keys and rates read by their value, which the projection reads.
    Three segments: ``premium_paying`` carries a duration curve keyed by the first
    completed policy year it applies from, ``defer_gap`` the single rate applying through
    the 据置期間, and ``pre_annuitisation`` the zero that applies over the last twelve
    months before the 年金支払開始日.  The ``from_year`` key is a 0-based count of completed
    policy years, read at ``Projection.duration(t)`` on the policy clock.
    """
    return lapse_table_rows().set_index(["segment", "from_year"]).sort_index()


def pricing_table():
    """The pricing and module basis, one row per item, from *pricing_table.csv*.

    :mod:`~.Annuity_JP_S`'s reader, unchanged; :func:`pricing_values` checks the table.
    Its ``int_rate_defer``, ``int_rate_payout`` and ``loan_rate`` rows are
    :mod:`~.Annuity_JP_S`'s rates on the current issue cohort, which this model reads from
    each point's row instead.  Two rows are time quantities in **years**:
    ``loan_draw_year``, the anniversary the modelled 契約者貸付 is drawn at, and
    ``surr_charge_years``, the length of the 解約控除 run-off.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / pricing_table_file, index_col="item")          # noqa: F821


def expense_table():
    """The best-estimate cash expense and commission levels, from *expense_table.csv*.

    :mod:`~.Annuity_JP_S`'s reader, unchanged; :func:`expense_values` checks the table.
    These are cash flows, entirely separate from the 予定事業費率 in :func:`pricing_table`,
    a pricing loading living inside the fund.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / expense_table_file, index_col="item")          # noqa: F821


def commute_factor_table():
    """The published 年金の一括払 factors by remaining instalments.

    :mod:`~.Annuity_JP_S`'s reader, unchanged; :func:`commute_last_year` checks the table.
    One carrier's table, verbatim over 1-14 remaining instalments.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / commute_factor_file,                           # noqa: F821
        index_col="remaining_years")


def mort_ages():
    """The first and last attained age *mort_table.csv* gives a rate for, by table and
    sex, the table checked first.

    A frame indexed by ``table`` and ``sex``, its columns ``first`` and ``last``.
    ``Projection.mort_rate_at_age`` asks it before it reads the table, so a table it cannot
    read is refused before any value of it is.  It reads :func:`mort_table_rows`, the
    file's rows in the order of its lines, so that a line it names is the file's.  The
    rules, each over the whole table, the first that fails raising ``ValueError`` and
    naming the lines, the header line 1:

    1. each ``table`` is ``death_cover_2018`` or ``annuity_payout_2007``, and each ``sex``
       M or F, the codes the model reads;
    2. each age is a whole number, read by its value, so ``65.0`` is 65, below ``2**53``
       in size;
    3. each table and sex runs from its first age to its last, one row an age, none below
       0, and each of the four is present: a projection reads a rate at each attained age
       from the issue age, or the start age, to the terminal age.  Every fault is named in
       one message: an age below 0 and an age that repeats each with its lines, and each
       span of ages a table and sex lacks;
    4. each ``mort_rate`` is a number from 0 to 1, a probability.
    """
    name = mort_table_file                                           # noqa: F821
    tbl = mort_table_rows()
    lines = tbl.index + 2
    tables = ("death_cover_2018", "annuity_payout_2007")
    bad = lines[(~tbl["table"].isin(tables)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: table must be death_cover_2018 or annuity_payout_2007; "
                         f"it is not on line {bad}")
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    def key_faults(column, keys):
        bad = lines[(~(keys % 1 == 0)).to_numpy()].tolist()
        if bad:
            return f"{name}: {column} must be a whole number; it is not on line {bad}"
        bad = lines[(~(keys.abs() < 2.0 ** 53)).to_numpy()].tolist()
        if bad:
            return f"{name}: {column} must be below 2**53 in size; it is not on line {bad}"
        return None

    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    fault = key_faults("age", ages)
    if fault:
        raise ValueError(fault)
    ages = ages.astype("int64")
    faults = []
    for a in sorted(set(ages[ages < 0])):
        faults.append(f"age {a}, below 0, is on lines "
                      f"{lines[(ages == a).to_numpy()].tolist()}")
    rows = []
    for table in tables:
        for s in ("M", "F"):
            group = ((tbl["table"] == table) & (tbl["sex"] == s) & (ages >= 0)).to_numpy()
            run = ages[group]
            for a in sorted(set(run[run.duplicated()])):
                faults.append(f"{table} sex {s}, age {a} repeats on lines "
                              f"{lines[group & (ages == a).to_numpy()].tolist()}")
            held = sorted(set(run))
            if not held:
                faults.append(f"no line holds {table} sex {s}")
                continue
            spans = [(a + 1, b - 1) for a, b in zip(held, held[1:]) if b > a + 1]
            for low, high in spans:
                faults.append(f"no line holds {table} sex {s}, "
                              + (f"ages {low} to {high}" if high > low else f"age {low}"))
            rows.append((table, s, held[0], held[-1]))
    if faults:
        raise ValueError(f"{name}: each table and sex must run from its first age to its "
                         f"last, one row an age, none below 0; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return pd.DataFrame(rows, columns=["table", "sex", "first", "last"]).set_index(  # noqa: F821
        ["table", "sex"])


def omega_ages():
    """The terminal age of each table and sex, from *mort_anchor_table.csv*, the table
    checked first: a Series indexed by ``table`` and ``sex``.

    ``Projection.omega_age`` reads it, :mod:`~.Annuity_JP_S`'s ``omega_age`` of the first
    anchor row, and the projection takes every age at or past it as certain death.  It
    asks :func:`mort_ages` first, since a terminal age is checked against the rates the
    table holds, and reads :func:`mort_anchor_table_rows`, the file's rows in the order of
    its lines.  The rules, the first that fails raising ``ValueError`` and naming the
    lines, the header line 1:

    1. each ``table`` is ``death_cover_2018`` or ``annuity_payout_2007``, and each ``sex``
       M or F;
    2. each anchor ``age`` and each ``omega_age`` is a whole number, read by its value,
       below ``2**53`` in size, and each anchor ``mort_rate`` a number from 0 to 1;
    3. each table and sex holds one ``omega_age`` on every row, and each of the four is
       present;
    4. each terminal age is at most one past the last age *mort_table.csv* holds for the
       table and sex, and above its first, so that every age a projection reads below it
       has a rate;
    5. ``annuity_payout_2007`` holds three anchors for each sex, whose rates are above 0
       and below 1, the three points the graduation check fits a Makeham law through.

    The rest hold the anchors inside the domain of the graduation check,
    ``Projection.check_mort_graduation``, which reads them at every age a point's cover
    reaches below ω, each sex in turn, the payout table's first:

    6. the three ``annuity_payout_2007`` anchors are at distinct ages, equally spaced:
       ``Projection.makeham_coeff`` takes the step between the first two and the third
       one step on, so two at one age divide by 0, and a third elsewhere is fitted where
       it is not, the check passing on a law the anchor does not give;
    7. their forces of mortality, ``-log(1 - mort_rate)``, rise or fall strictly, and the
       second step's ratio to the first is other than 1: a force that repeats, or a ratio
       of 1, divides by 0, and steps of opposite sign give a ``c`` that is not a real
       number, the check raising ``TypeError``, or, a year apart, a negative one, no
       Makeham law;
    8. the law, ``A``, ``B`` and ``c``, is finite, and so are ``B * c ** x`` and the rate
       ``1 - exp(-(A + B * c ** x))`` at each age ``x`` from the payout table's first to
       the last below ω, each computed as ``Projection.mort_rate_graduated`` computes it:
       where a step leaves the floats, the check raises ``OverflowError`` or
       ``ZeroDivisionError``, or reads an infinity or a NaN without a word;
    9. the ``death_cover_2018`` anchors hold the table's first age and an age at or above
       ω - 1: the check interpolates each other age it reads between the anchors on either
       side, raising ``ValueError`` where there is none;
    10. *mort_table.csv*'s ``death_cover_2018`` rate is above 0 at each anchor the check
        interpolates from, where it takes the rate's log, ``log(0)`` raising
        ``ValueError``; this rule names *mort_table.csv*'s lines.
    """
    name = mort_anchor_file                                          # noqa: F821
    tbl = mort_anchor_table_rows()
    lines = tbl.index + 2
    tables = ("death_cover_2018", "annuity_payout_2007")
    bad = lines[(~tbl["table"].isin(tables)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: table must be death_cover_2018 or annuity_payout_2007; "
                         f"it is not on line {bad}")
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    def key_faults(column, keys):
        bad = lines[(~(keys % 1 == 0)).to_numpy()].tolist()
        if bad:
            return f"{name}: {column} must be a whole number; it is not on line {bad}"
        bad = lines[(~(keys.abs() < 2.0 ** 53)).to_numpy()].tolist()
        if bad:
            return f"{name}: {column} must be below 2**53 in size; it is not on line {bad}"
        return None

    for column in ("age", "omega_age"):
        fault = key_faults(column, pd.to_numeric(                    # noqa: F821
            tbl[column], errors="coerce"))
        if fault:
            raise ValueError(fault)
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    omega = pd.to_numeric(tbl["omega_age"]).astype("int64")          # noqa: F821
    ages = mort_ages()
    out = {}
    for table in tables:
        for s in ("M", "F"):
            group = ((tbl["table"] == table) & (tbl["sex"] == s)).to_numpy()
            held = sorted(set(omega[group]))
            if not held:
                raise ValueError(f"{name}: no line holds {table} sex {s}")
            if len(held) > 1:
                raise ValueError(f"{name}: {table} sex {s} must hold one omega_age; it "
                                 f"holds {held} on lines {lines[group].tolist()}")
            first, last = ages.loc[(table, s), "first"], ages.loc[(table, s), "last"]
            if not first < held[0] <= last + 1:
                raise ValueError(
                    f"{name}: the omega_age of {table} sex {s}, {held[0]}, must be above "
                    f"{first} and at most {last + 1}, one past the last age "
                    f"{mort_table_file} holds for it; it is not on lines "  # noqa: F821
                    f"{lines[group].tolist()}")
            if table == "annuity_payout_2007":
                q = rates[group]
                if len(q) != 3 or not ((q > 0) & (q < 1)).all():
                    raise ValueError(
                        f"{name}: annuity_payout_2007 sex {s} must hold three anchors "
                        f"whose mort_rate is above 0 and below 1; it does not on lines "
                        f"{lines[group].tolist()}")
            out[(table, s)] = int(held[0])
    anchor_ages = pd.to_numeric(tbl["age"]).astype("int64")          # noqa: F821
    for s in ("M", "F"):
        group = ((tbl["table"] == "annuity_payout_2007") & (tbl["sex"] == s)).to_numpy()
        at = lines[group].tolist()
        fit = sorted(zip(anchor_ages[group].tolist(), rates[group].tolist()))
        x = [int(a) for a, _ in fit]
        if not (x[0] < x[1] < x[2] and x[2] - x[1] == x[1] - x[0]):
            raise ValueError(
                f"{name}: annuity_payout_2007 sex {s} must hold its anchors at three "
                f"distinct ages, equally spaced, where the graduation check fits its "
                f"Makeham law; it does not on lines {at}")
        mu = [-math.log(1.0 - float(q)) for _, q in fit]             # noqa: F821
        if mu[1] - mu[0] == 0.0 or not ((mu[2] - mu[1]) / (mu[1] - mu[0]) > 0.0
                                        and (mu[2] - mu[1]) / (mu[1] - mu[0]) != 1.0):
            raise ValueError(
                f"{name}: the forces of mortality at the annuity_payout_2007 sex {s} "
                f"anchors must rise or fall strictly, the second step's ratio to the "
                f"first other than 1, for the graduation check's Makeham law; they do "
                f"not on lines {at}")
        first = int(ages.loc[("annuity_payout_2007", s), "first"])
        omega_x = out[("annuity_payout_2007", s)]
        h = x[1] - x[0]
        ch = (mu[2] - mu[1]) / (mu[1] - mu[0])
        try:
            c = ch ** (1.0 / h)
            b = (mu[1] - mu[0]) / (c ** x[0] * (ch - 1.0))
            a = mu[0] - b * c ** x[0]
            finite = all(math.isfinite(v) for v in (a, b, c))        # noqa: F821
            for age in range(first, omega_x):
                bcx = b * c ** age
                finite = finite and math.isfinite(bcx) and math.isfinite(  # noqa: F821
                    1.0 - math.exp(-(a + bcx)))                      # noqa: F821
        except ArithmeticError:
            finite = False
        if not finite:
            raise ValueError(
                f"{name}: the Makeham law through the annuity_payout_2007 sex {s} anchors "
                f"must be finite, and so must B * c ** x and the rate it gives at each "
                f"age x from {first} to {omega_x - 1}, which the graduation check reads; "
                f"it is not on lines {at}")
    mort, mort_name = mort_table_rows(), mort_table_file              # noqa: F821
    mort_lines = mort.index + 2
    mort_at = pd.to_numeric(mort["age"]).astype("int64")             # noqa: F821
    for s in ("M", "F"):
        group = ((tbl["table"] == "death_cover_2018") & (tbl["sex"] == s)).to_numpy()
        held = sorted(set(anchor_ages[group].tolist()))
        first = int(ages.loc[("death_cover_2018", s), "first"])
        omega_x = out[("death_cover_2018", s)]
        if first not in held or held[-1] < omega_x - 1:
            raise ValueError(
                f"{name}: the death_cover_2018 sex {s} anchors must hold its first age, "
                f"{first}, and an age at or above {omega_x - 1}, so that the graduation "
                f"check has an anchor on either side of each age it reads; they do not "
                f"on lines {lines[group].tolist()}")
        logged = set()
        for age in range(first, omega_x):
            if age not in held:
                logged |= {max(a for a in held if a < age),
                           min(a for a in held if a > age)}
        rows = ((mort["table"] == "death_cover_2018") & (mort["sex"] == s)
                & mort_at.isin([a for a in logged if a < omega_x])
                & ~(pd.to_numeric(mort["mort_rate"]) > 0.0)).to_numpy()  # noqa: F821
        if rows.any():
            raise ValueError(
                f"{mort_name}: the death_cover_2018 sex {s} mort_rate must be "
                f"above 0 at each anchor the graduation check interpolates from, where "
                f"it takes the rate's log; it is not on line {mort_lines[rows].tolist()}")
    return pd.Series(out).rename_axis(["table", "sex"])              # noqa: F821


def lapse_rates():
    """*lapse_table.csv*, checked, for ``Projection.lapse_rate_base`` to read: indexed by
    ``segment`` and ``from_year``, as :mod:`~.Annuity_JP_S`'s reader, its ``lapse_rate``
    read as floats.

    It reads :func:`lapse_table_rows`, the file's rows in the order of its lines.  The
    rules, the first that fails raising ``ValueError`` and naming the lines, the header
    line 1: each ``segment`` is ``premium_paying``, ``defer_gap`` or
    ``pre_annuitisation``; each ``from_year`` is a whole number, read by its value, below
    ``2**53`` in size, and 0 or more; no segment repeats a year; ``premium_paying`` holds
    year 0, so that every duration finds the step it falls in, and ``defer_gap`` and
    ``pre_annuitisation`` hold year 0, the one row each is read at; and each
    ``lapse_rate`` is a number from 0 to 1, a probability, past which the monthly rate has
    no real value.
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table_rows()
    lines = tbl.index + 2
    segments = ("premium_paying", "defer_gap", "pre_annuitisation")
    bad = lines[(~tbl["segment"].isin(segments)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: segment must be premium_paying, defer_gap or "
                         f"pre_annuitisation; it is not on line {bad}")
    def key_faults(column, keys):
        bad = lines[(~(keys % 1 == 0)).to_numpy()].tolist()
        if bad:
            return f"{name}: {column} must be a whole number; it is not on line {bad}"
        bad = lines[(~(keys.abs() < 2.0 ** 53)).to_numpy()].tolist()
        if bad:
            return f"{name}: {column} must be below 2**53 in size; it is not on line {bad}"
        return None

    years = pd.to_numeric(tbl["from_year"], errors="coerce")         # noqa: F821
    fault = key_faults("from_year", years)
    if fault:
        raise ValueError(fault)
    years = years.astype("int64")
    bad = lines[(years < 0).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: from_year must be 0 or more; it is not on line {bad}")
    faults = []
    for seg in segments:
        group = (tbl["segment"] == seg).to_numpy()
        run = years[group]
        for y in sorted(set(run[run.duplicated()])):
            faults.append(f"segment {seg}, from_year {y} repeats on lines "
                          f"{lines[group & (years == y).to_numpy()].tolist()}")
        if 0 not in set(run):
            faults.append(f"no line holds segment {seg}, from_year 0")
    if faults:
        raise ValueError(f"{name}: each segment must hold from_year 0 and no year twice; "
                         + "; ".join(faults))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return tbl.assign(from_year=years, lapse_rate=rates).set_index(
        ["segment", "from_year"]).sort_index()


def pricing_values():
    """*pricing_table.csv*, checked, for ``Projection.pricing_basis`` to read: its
    ``value`` as floats, by ``item``.

    The rules, the first that fails raising ``ValueError`` and naming the lines, the
    header line 1: no item appears twice; each item the projection reads is present; each
    value is a finite number, :mod:`~.Annuity_JP_S`'s three rates on the current issue
    cohort among them, which this model reads from each point instead; and each item the
    projection reads lies in its domain: ``expense_loading``, ``annuitisation_charge``
    and ``loan_draw_frac`` from 0 to 1, shares of a premium, a fund and a value;
    ``surr_charge_years`` and ``loan_draw_year``, counts of years, whole, below ``2**53``,
    and 1 or more and 0 or more, the run-off dividing by its length; ``annuity_round_to``
    above 0, which the 基本年金額 divides by; ``commute_int_rate`` above 0, which the
    commutation factor past the table divides by; ``lapse_dyn_cap`` 1 or more, the
    multiplier's cap above its floor; and every other 0 or more.
    """
    def checked(name, tbl, domains):
        tbl = tbl.reset_index()
        lines = tbl.index + 2
        items = tbl["item"].astype(str)
        faults = [f"item {i} is on lines {lines[(items == i).to_numpy()].tolist()}"
                  for i in sorted(set(items[items.duplicated()]))]
        if faults:
            raise ValueError(f"{name}: each item must have one row; " + "; ".join(faults))
        for item in domains:
            if not (items == item).any():
                raise ValueError(f"{name}: no line holds item {item}")
        values = pd.to_numeric(tbl["value"], errors="coerce")        # noqa: F821
        bad = lines[(~((values > -float("inf"))
                       & (values < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: value must be a finite number; it is not on line "
                             f"{bad}")
        out = pd.Series(values.to_numpy(), index=items.to_numpy())   # noqa: F821
        for item, (test, words) in domains.items():
            if not test(float(out.loc[item])):
                line = lines[(items == item).to_numpy()].tolist()
                raise ValueError(f"{name}: {item} must be {words}; it is not on line "
                                 f"{line}")
        return out

    def whole(low):
        return (lambda v: v % 1.0 == 0.0 and abs(v) < 2.0 ** 53 and v >= low)

    def at_least(low):
        return lambda v: v >= low

    share = (lambda v: 0.0 <= v <= 1.0, "a number from 0 to 1")
    domains = {
        "expense_loading": share,
        "annuitisation_charge": share,
        "surr_charge_years": (whole(1), "a whole number of years, below 2**53, 1 or more"),
        "surr_charge_prems": (at_least(0.0), "a number, 0 or more"),
        "mort_be_factor_defer": (at_least(0.0), "a number, 0 or more"),
        "mort_be_factor_payout": (at_least(0.0), "a number, 0 or more"),
        "annuity_round_to": (lambda v: v > 0.0, "a number above 0"),
        "div_int_rate": (at_least(0.0), "a number, 0 or more"),
        "apl_rate": (at_least(0.0), "a number, 0 or more"),
        "loan_draw_frac": share,
        "loan_draw_year": (whole(0), "a whole number of years, below 2**53, 0 or more"),
        "lapse_dyn_phi": (at_least(0.0), "a number, 0 or more"),
        "lapse_dyn_cap": (at_least(1.0), "a number, 1 or more"),
        "commute_int_rate": (lambda v: v > 0.0, "a number above 0"),
    }
    return checked(pricing_table_file, pricing_table(), domains)    # noqa: F821


def expense_values():
    """*expense_table.csv*, checked, for ``Projection.expense_basis`` to read: its
    ``value`` as floats, by ``item``.

    The rules, the first that fails raising ``ValueError`` and naming the lines, the
    header line 1: no item appears twice; each of the seven items is present; each value
    is a finite number; and each but ``inflation_rate`` is 0 or more, an expense or a
    commission rate.
    """
    def checked(name, tbl, domains):
        tbl = tbl.reset_index()
        lines = tbl.index + 2
        items = tbl["item"].astype(str)
        faults = [f"item {i} is on lines {lines[(items == i).to_numpy()].tolist()}"
                  for i in sorted(set(items[items.duplicated()]))]
        if faults:
            raise ValueError(f"{name}: each item must have one row; " + "; ".join(faults))
        for item in domains:
            if not (items == item).any():
                raise ValueError(f"{name}: no line holds item {item}")
        values = pd.to_numeric(tbl["value"], errors="coerce")        # noqa: F821
        bad = lines[(~((values > -float("inf"))
                       & (values < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: value must be a finite number; it is not on line "
                             f"{bad}")
        out = pd.Series(values.to_numpy(), index=items.to_numpy())   # noqa: F821
        for item, (test, words) in domains.items():
            if not test(float(out.loc[item])):
                line = lines[(items == item).to_numpy()].tolist()
                raise ValueError(f"{name}: {item} must be {words}; it is not on line "
                                 f"{line}")
        return out

    level = (lambda v: v >= 0.0, "a number, 0 or more")
    domains = {
        "expense_acq": level, "comm_init_rate": level, "comm_renewal_rate": level,
        "expense_maint_defer": level, "expense_maint_payout": level,
        "expense_claim": level,
        "inflation_rate": (lambda v: True, "a finite number"),
    }
    return checked(expense_table_file, expense_table(), domains)    # noqa: F821


def commute_last_year():
    """The last remaining-instalment count *commute_factor_table.csv* gives a factor for,
    the table checked first.

    ``Projection.commute_factor`` asks it before it reads the table, and prices every
    longer count on the implied rate, :mod:`~.Annuity_JP_S`'s ``int(tbl.index.max())``.
    The rules, the first that fails raising ``ValueError`` and naming the lines, the
    header line 1: each ``remaining_years`` is a whole number, read by its value, below
    ``2**53`` in size; the counts run from 1, one row a count, without a gap or a repeat,
    every fault named in one message; and each ``factor`` is a finite number, 0 or more.
    """
    name = commute_factor_file                                       # noqa: F821
    tbl = commute_factor_table().reset_index()
    lines = tbl.index + 2
    def key_faults(column, keys):
        bad = lines[(~(keys % 1 == 0)).to_numpy()].tolist()
        if bad:
            return f"{name}: {column} must be a whole number; it is not on line {bad}"
        bad = lines[(~(keys.abs() < 2.0 ** 53)).to_numpy()].tolist()
        if bad:
            return f"{name}: {column} must be below 2**53 in size; it is not on line {bad}"
        return None

    keys = pd.to_numeric(tbl["remaining_years"], errors="coerce")    # noqa: F821
    fault = key_faults("remaining_years", keys)
    if fault:
        raise ValueError(fault)
    keys = keys.astype("int64")
    faults = []
    for j in sorted(set(keys[keys < 1])):
        faults.append(f"remaining_years {j}, below 1, is on lines "
                      f"{lines[(keys == j).to_numpy()].tolist()}")
    for j in sorted(set(keys[keys.duplicated() & (keys >= 1)])):
        faults.append(f"remaining_years {j} repeats on lines "
                      f"{lines[(keys == j).to_numpy()].tolist()}")
    held = sorted(set(keys[keys >= 1]))
    spans = [] if not held or held[0] == 1 else [(1, held[0] - 1)]
    spans += [(a + 1, b - 1) for a, b in zip(held, held[1:]) if b > a + 1]
    if not held:
        spans = [(1, 1)]
    for low, high in spans:
        faults.append("no line holds " + (f"remaining_years {low} to {high}" if high > low
                                          else f"remaining_years {low}"))
    if faults:
        raise ValueError(f"{name}: the remaining years must run from 1, one row a count, "
                         f"without a gap or a repeat; " + "; ".join(faults))
    factors = pd.to_numeric(tbl["factor"], errors="coerce")          # noqa: F821
    bad = lines[(~((factors >= 0) & (factors < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: factor must be a finite number, 0 or more; it is not "
                         f"on line {bad}")
    return int(held[-1])


# --- the vectors: what Projection reads, one element at a time ---

def point_id():
    """The label of each point, ``point_id``, an int64 vector in the table's order.

    ``Projection.point_id`` reads it at the point's position, for the refusals that name
    a point.  :func:`model_point_table` has refused a label that is not a whole number
    below ``2**53`` in size as it read the file; the same rule is held here, as the
    family's compiled models hold it, so that a table handed to the projection by another
    route, with a label of 1.5 or ``2**53`` among its index, is refused by name when this
    cell is first read, naming every label at fault, rather than cast by numpy, 1.5 to 1,
    without a word.
    """
    table = model_point_table()
    labels = pd.to_numeric(pd.Series(table.index), errors="coerce")  # noqa: F821
    bad = table.index[~(labels % 1 == 0).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: point_id must be a whole "  # noqa: F821
                         f"number; {bad} is not")
    bad = table.index[~(labels.astype("float64").abs() < 2.0 ** 53).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: point_id must be below 2**53 "  # noqa: F821
                         f"in size; {bad} is not")
    return labels.to_numpy(dtype="int64")


def issue_age():
    """``issue_age``, int64 [point]."""
    return pd.to_numeric(model_point_table()["issue_age"]).to_numpy(  # noqa: F821
        dtype="int64")


def sex_code():
    """The sex as the row of the mortality tables it selects, int64 [point]: 0 for M, 1
    for F.

    Read element by element as :mod:`~.Annuity_JP_S` compares the text, ``("M",
    "F").index`` of the value; :func:`model_point_table` has refused any other value, so
    each element is 0 or 1.  ``Projection.sex_code`` reads it, and the row of a table and
    sex in :func:`mort_age_first`, :func:`mort_table_array`, :func:`omega_age_array` and
    the anchors' arrays is ``2 * table + sex_code``.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def premium_term_y():
    """``premium_term_y``, int64 [point]."""
    return pd.to_numeric(model_point_table()["premium_term_y"]).to_numpy(  # noqa: F821
        dtype="int64")


def defer_gap_y():
    """``defer_gap_y``, int64 [point]."""
    return pd.to_numeric(model_point_table()["defer_gap_y"]).to_numpy(  # noqa: F821
        dtype="int64")


def annuity_start_age():
    """``annuity_start_age``, int64 [point]."""
    return pd.to_numeric(model_point_table()["annuity_start_age"]).to_numpy(  # noqa: F821
        dtype="int64")


def premium_pp():
    """``premium_pp``, float64 [point]."""
    return pd.to_numeric(model_point_table()["premium_pp"]).to_numpy(  # noqa: F821
        dtype="float64")


def is_life_form():
    """The payout form as a flag, int64 [point]: 0 where it is ``certain``, the 確定年金,
    and 1 otherwise, ``life_guar``, the 保証期間付終身年金.

    :mod:`~.Annuity_JP_S`'s formulas branch on ``payout_form() == "certain"``, and this
    is that comparison, made element by element and negated; :func:`model_point_table`
    has refused any value but the two, so 1 is ``life_guar`` exactly.
    ``Projection.is_life_form`` reads it.
    """
    forms = model_point_table()["payout_form"].tolist()
    out = np.zeros(len(forms), dtype="int64")                        # noqa: F821
    for i in range(len(forms)):
        out[i] = 0 if forms[i] == "certain" else 1
    return out


def payout_term_y():
    """``payout_term_y``, int64 [point]."""
    return pd.to_numeric(model_point_table()["payout_term_y"]).to_numpy(  # noqa: F821
        dtype="int64")


def guar_term_y():
    """``guar_term_y``, int64 [point]."""
    return pd.to_numeric(model_point_table()["guar_term_y"]).to_numpy(  # noqa: F821
        dtype="int64")


def db_ratio():
    """``db_ratio``, float64 [point]."""
    return pd.to_numeric(model_point_table()["db_ratio"]).to_numpy(  # noqa: F821
        dtype="float64")


def tax_rider():
    """The 税制適格特約 flag, ``tax_rider``, int64 [point]: ``bool`` of the value, 1 or 0.

    :mod:`~.Annuity_JP_S` reads each flag as ``bool(model_point()[column])``, and this is
    that reading, made element by element.  :func:`model_point_table` has refused a value
    that is not True or False, or 0 or 1, rule 7, so each element is the flag's value, a
    NaN, a 2 or a 0.5, which ``bool`` reads as on, never reaching it: no ``Projection``
    Reference ships as a bool, and the flags are columns, held by ``Data`` alike in both
    engines (JPLIB-SEC-PLAN.md §4, *Decided at the review of M6*).
    """
    flags = model_point_table()["tax_rider"].tolist()
    out = np.zeros(len(flags), dtype="int64")                        # noqa: F821
    for i in range(len(flags)):
        out[i] = 1 if bool(flags[i]) else 0
    return out


def apl_on():
    """The 自動振替貸付 flag, ``apl_on``, int64 [point], read as :func:`tax_rider` is."""
    flags = model_point_table()["apl_on"].tolist()
    out = np.zeros(len(flags), dtype="int64")                        # noqa: F821
    for i in range(len(flags)):
        out[i] = 1 if bool(flags[i]) else 0
    return out


def loan_on():
    """The 契約者貸付 flag, ``loan_on``, int64 [point], read as :func:`tax_rider` is."""
    flags = model_point_table()["loan_on"].tolist()
    out = np.zeros(len(flags), dtype="int64")                        # noqa: F821
    for i in range(len(flags)):
        out[i] = 1 if bool(flags[i]) else 0
    return out


def commute_rate():
    """``commute_rate``, float64 [point]."""
    return pd.to_numeric(model_point_table()["commute_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def div_rate():
    """``div_rate``, float64 [point]."""
    return pd.to_numeric(model_point_table()["div_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def rate_new():
    """``rate_new``, float64 [point]."""
    return pd.to_numeric(model_point_table()["rate_new"]).to_numpy(  # noqa: F821
        dtype="float64")


def policy_count():
    """``policy_count``, float64 [point]."""
    return pd.to_numeric(model_point_table()["policy_count"]).to_numpy(  # noqa: F821
        dtype="float64")


def duration_mth():
    """``duration_mth``, int64 [point]."""
    return pd.to_numeric(model_point_table()["duration_mth"]).to_numpy(  # noqa: F821
        dtype="int64")


def int_rate_defer():
    """``int_rate_defer``, float64 [point]."""
    return pd.to_numeric(model_point_table()["int_rate_defer"]).to_numpy(  # noqa: F821
        dtype="float64")


def int_rate_payout():
    """``int_rate_payout``, float64 [point]."""
    return pd.to_numeric(model_point_table()["int_rate_payout"]).to_numpy(  # noqa: F821
        dtype="float64")


def loan_rate():
    """``loan_rate``, float64 [point]."""
    return pd.to_numeric(model_point_table()["loan_rate"]).to_numpy(  # noqa: F821
        dtype="float64")


def lives_if_init():
    """``lives_if_init``, float64 [point]."""
    return pd.to_numeric(model_point_table()["lives_if_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def av_pp_prev_anniv_init():
    """``av_pp_prev_anniv_init``, float64 [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["av_pp_prev_anniv_init"]).to_numpy(dtype="float64")


def apl_bal_init():
    """``apl_bal_init``, float64 [point], NaN where the column is blank, on every point
    no formula reads it on (:func:`model_point_table`, rule 21)."""
    return pd.to_numeric(model_point_table()["apl_bal_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def loan_pp_init():
    """``loan_pp_init``, float64 [point], NaN where the column is blank."""
    return pd.to_numeric(model_point_table()["loan_pp_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def div_acc_pp_init():
    """``div_acc_pp_init``, float64 [point], NaN where the column is blank."""
    return pd.to_numeric(model_point_table()["div_acc_pp_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def annuity_amount_pp_init():
    """``annuity_amount_pp_init``, float64 [point], NaN where the column is blank."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["annuity_amount_pp_init"]).to_numpy(dtype="float64")


def surv_to_payout_init():
    """``surv_to_payout_init``, float64 [point], NaN where the column is blank."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["surv_to_payout_init"]).to_numpy(dtype="float64")


def mort_age_first():
    """The first age of each mortality table and sex, int64 [table × sex], the table
    checked first.

    Row ``2 * table + sex`` is the table, ``death_cover_2018`` 0 and
    ``annuity_payout_2007`` 1, as ``Projection``'s codes ``DEATH_COVER_2018`` and
    ``ANNUITY_PAYOUT_2007`` number them, and the sex, M 0 and F 1, as :func:`sex_code`
    numbers it: 18, 18, 50 and 50 as shipped.  From :func:`mort_ages`, the table's check,
    which holds each table and sex to a run from its first age to its last, one row an
    age.  ``Projection.mort_rate_at_age`` reads it twice: to refuse an age below the
    row's first by name, and to read :func:`mort_table_array` at the age less the first.
    """
    ages = mort_ages()
    out = np.zeros(4, dtype="int64")                                 # noqa: F821
    for row in range(4):
        key = (("death_cover_2018", "annuity_payout_2007")[row // 2], ("M", "F")[row % 2])
        out[row] = int(ages.loc[key, "first"])
    return out


def mort_table_array():
    """The mortality rates, float64 [table × sex, age], each row held from its own first
    age.

    Row ``2 * table + sex`` as :func:`mort_age_first` numbers it, and column ``a -
    first`` the attained age ``a``, ``first`` being the row's first age: the table's
    ages alone, from each row's first to its last, as wide as the longest row, 96 as
    shipped, the death-cover table's female rows from 18 to 113.  Padded from age 0, a
    table moved whole to far ages, which every frame refuses by name, would be as wide as
    its last age when this cell is asked alone, 16 TiB at ``2**40``; held from each row's
    first age it is no wider (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).  Past
    a row's last age the row holds NaN, which no formula reads:
    ``Projection.mort_rate_at_age`` returns 1 at the row's terminal age,
    :func:`omega_age_array`, and past it, which :func:`omega_ages` holds at one past the
    row's last age or below, refuses an age below the first by name, and reads the row
    at the age less the first in between.  Asks :func:`mort_ages` first, which checks
    the table: each row runs from its first age to its last, one row an age, so no cell
    between them is padding, and each rate is a number from 0 to 1.  Each element is
    placed by its own key, so the order of the file's lines moves none.
    """
    ages = mort_ages()
    names = ("death_cover_2018", "annuity_payout_2007")
    firsts = [int(ages.loc[(names[row // 2], ("M", "F")[row % 2]), "first"])
              for row in range(4)]
    width = int((ages["last"] - ages["first"]).max()) + 1
    tbl = mort_table_rows()
    keys = pd.to_numeric(tbl["age"]).to_numpy(dtype="int64")         # noqa: F821
    rates = pd.to_numeric(tbl["mort_rate"]).to_numpy(dtype="float64")  # noqa: F821
    tables = tbl["table"].tolist()
    sexes = tbl["sex"].tolist()
    out = np.full((4, width), np.nan)                                # noqa: F821
    for i in range(len(sexes)):
        row = 2 * names.index(tables[i]) + ("M", "F").index(sexes[i])
        out[row, keys[i] - firsts[row]] = rates[i]
    return out


def omega_age_array():
    """The terminal age of each mortality table and sex, int64 [table × sex], the
    anchor table checked first.

    Row ``2 * table + sex`` as :func:`mort_age_first` numbers it: 109, 113, 122 and 126
    as shipped.  From :func:`omega_ages`, the anchor table's check, which holds each to
    above the row's first age and at most one past its last; ``Projection.omega_age``
    reads it at the table's row for the point's sex.
    """
    omega = omega_ages()
    out = np.zeros(4, dtype="int64")                                 # noqa: F821
    for row in range(4):
        key = (("death_cover_2018", "annuity_payout_2007")[row // 2], ("M", "F")[row % 2])
        out[row] = int(omega.loc[key])
    return out


def mort_anchor_count():
    """How many anchors each mortality table and sex holds, int64 [table × sex], the
    anchor table checked first: 25, 22, 3 and 3 as shipped.

    Row ``2 * table + sex`` as :func:`mort_age_first` numbers it.  The anchors' arrays,
    :func:`mort_anchor_age_array` and :func:`mort_anchor_rate_array`, hold a row's
    anchors at ``0`` to its count less 1, and ``Projection.mort_rate_graduated`` reads no
    further.
    """
    omega_ages()
    tbl = mort_anchor_table_rows()
    names = ("death_cover_2018", "annuity_payout_2007")
    out = np.zeros(4, dtype="int64")                                 # noqa: F821
    for row in range(4):
        out[row] = int(((tbl["table"] == names[row // 2])
                        & (tbl["sex"] == ("M", "F")[row % 2])).sum())
    return out


def mort_anchor_age_array():
    """The anchors' ages, int64 [table × sex, anchor], each row ascending, -1 past its
    count.

    Row ``2 * table + sex`` as :func:`mort_age_first` numbers it, and its anchors in the
    order of their ages, as :mod:`~.Annuity_JP_S`'s ``mort_anchor_ages`` sorts them, from
    0 to :func:`mort_anchor_count` less 1; as wide as the most anchors a row holds, 25 as
    shipped.  The elements past a row's count hold -1, which no formula reads:
    ``Projection.mort_rate_graduated`` reads a row from 0 to its count less 1, and
    ``Projection.makeham_coeff`` the payout table's first three, which :func:`omega_ages`
    holds to exactly three.  Asks :func:`omega_ages` first, which checks the anchors: each
    age is a whole number below ``2**53`` in size, so the cast moves none.  The width comes
    from the rows, not from an age, so no age sizes the array.
    """
    width = 0
    for row in range(4):
        width = max(width, int(mort_anchor_count()[row]))
    tbl = mort_anchor_table_rows()
    names = ("death_cover_2018", "annuity_payout_2007")
    ages = pd.to_numeric(tbl["age"]).astype("int64")                 # noqa: F821
    out = np.full((4, width), -1, dtype="int64")                     # noqa: F821
    for row in range(4):
        group = ((tbl["table"] == names[row // 2])
                 & (tbl["sex"] == ("M", "F")[row % 2])).to_numpy()
        held = sorted(ages[group].tolist())
        for j in range(len(held)):
            out[row, j] = held[j]
    return out


def mort_anchor_rate_array():
    """The anchors' quoted rates, float64 [table × sex, anchor], in the order of
    :func:`mort_anchor_age_array`, NaN past each row's count.

    ``Projection.makeham_coeff`` fits its Makeham law through the payout table's three,
    the rates of the anchor table, as :mod:`~.Annuity_JP_S`'s ``makeham_coeff`` reads
    them, in the order of their ages; the death-cover table's are carried for the same
    shape, and no formula reads them, :mod:`~.Annuity_JP_S`'s interpolation reading the
    mortality table at each anchor's age instead.  Each row's anchors are sorted by age,
    a tie kept in the order of the file's lines; :func:`omega_ages` holds the payout
    table's three ages distinct.
    """
    width = 0
    for row in range(4):
        width = max(width, int(mort_anchor_count()[row]))
    tbl = mort_anchor_table_rows()
    names = ("death_cover_2018", "annuity_payout_2007")
    ages = pd.to_numeric(tbl["age"]).astype("int64").tolist()       # noqa: F821
    rates = pd.to_numeric(tbl["mort_rate"]).astype("float64").tolist()  # noqa: F821
    out = np.full((4, width), np.nan)                                # noqa: F821
    for row in range(4):
        group = ((tbl["table"] == names[row // 2])
                 & (tbl["sex"] == ("M", "F")[row % 2])).to_numpy()
        held = sorted((ages[i], i) for i in range(len(ages)) if group[i])
        for j in range(len(held)):
            out[row, j] = rates[held[j][1]]
    return out


def lapse_step_count():
    """How many steps the premium-paying segment of *lapse_table.csv* holds, an int, the
    table checked first: 5 as shipped, its ``from_year`` 0, 1, 2, 3 and 10."""
    return int(len(lapse_rates().loc["premium_paying"]))


def lapse_step_years():
    """The premium-paying segment's ``from_year`` keys, int64 [step], ascending.

    ``Projection.lapse_rate_base`` reads the rate of the last step at or below the
    completed policy years, :mod:`~.Annuity_JP_S`'s ``max(y for y in seg.index if y <=
    d)``, by a loop over these, which :func:`lapse_rates` holds to whole numbers below
    ``2**53`` in size, 0 among them and none twice.  The segment's steps are held as rows,
    one element a step, not filled out by policy year, since a step's key is a year the
    file gives, which would size such a vector: a last step at ``2**40``, which
    :func:`lapse_rates` accepts and :mod:`~.Annuity_JP_S` reads, would ask 8 TiB for it
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
    """
    seg = lapse_rates().loc["premium_paying"]
    out = np.zeros(len(seg), dtype="int64")                          # noqa: F821
    keys = sorted(int(y) for y in seg.index)
    for j in range(len(keys)):
        out[j] = keys[j]
    return out


def lapse_step_rates():
    """The premium-paying segment's rates, float64 [step], in the order of
    :func:`lapse_step_years`."""
    seg = lapse_rates().loc["premium_paying"]
    out = np.zeros(len(seg), dtype="float64")                        # noqa: F821
    keys = sorted(int(y) for y in seg.index)
    for j in range(len(keys)):
        out[j] = float(seg.loc[keys[j], "lapse_rate"])
    return out


def lapse_rate_defer_gap():
    """The 据置期間's lapse rate, a float: the ``defer_gap`` segment's ``from_year`` 0,
    the one row of it :mod:`~.Annuity_JP_S` reads, 0.010 as shipped."""
    return float(lapse_rates().loc[("defer_gap", 0), "lapse_rate"])


def lapse_rate_pre_annuitisation():
    """The lapse rate in the year before the 年金支払開始日, a float: the
    ``pre_annuitisation`` segment's ``from_year`` 0, the one row of it
    :mod:`~.Annuity_JP_S` reads, 0 as shipped."""
    return float(lapse_rates().loc[("pre_annuitisation", 0), "lapse_rate"])


def commute_factor_array():
    """The 年金の一括払 factors, float64 [remaining instalments], from
    *commute_factor_table.csv*.

    Element ``j`` is the factor at ``j`` instalments left, from 1 to
    :func:`commute_last_year`, 14 as shipped, which checks the table first: the counts
    run from 1 without a gap or a repeat, so the array is as wide as the file's rows and
    one, and no count sizes it past them.  Element 0, no count, holds NaN, which no
    formula reads: ``Projection.commute_factor`` returns 0 at a count of 0 or less, reads
    a count from 1 to the last here, and prices a longer one on the implied rate.
    """
    last = commute_last_year()
    tbl = commute_factor_table().reset_index()
    keys = pd.to_numeric(tbl["remaining_years"]).to_numpy(dtype="int64")  # noqa: F821
    factors = pd.to_numeric(tbl["factor"]).to_numpy(dtype="float64")  # noqa: F821
    out = np.full(last + 1, np.nan)                                  # noqa: F821
    for i in range(len(keys)):
        out[keys[i]] = factors[i]
    return out


def expense_loading():
    """The 予定事業費率 on premium, ``expense_loading`` of *pricing_table.csv*, a float,
    the table checked first by :func:`pricing_values`."""
    return float(pricing_values().loc["expense_loading"])


def annuitisation_charge():
    """The 年金支払開始時費用 on the 年金原資, ``annuitisation_charge``, a float."""
    return float(pricing_values().loc["annuitisation_charge"])


def surr_charge_years():
    """The years the 解約控除 runs off over, ``surr_charge_years``, an int.

    :func:`pricing_values` holds it to a whole number of years below ``2**53``, 1 or
    more, so the cast moves nothing; ``Projection.surr_charge_pp`` and
    ``Projection.surr_charge_at_m`` compute in floats on it as :mod:`~.Annuity_JP_S`
    does.
    """
    return int(pricing_values().loc["surr_charge_years"])


def surr_charge_prems():
    """The 解約控除 at issue in annual premiums, ``surr_charge_prems``, a float."""
    return float(pricing_values().loc["surr_charge_prems"])


def mort_be_factor_defer():
    """The best-estimate factor on the death-cover table, ``mort_be_factor_defer``, a
    float."""
    return float(pricing_values().loc["mort_be_factor_defer"])


def mort_be_factor_payout():
    """The best-estimate factor on the payout table, ``mort_be_factor_payout``, a
    float."""
    return float(pricing_values().loc["mort_be_factor_payout"])


def annuity_round_to():
    """The step the 基本年金額 is struck down to, ``annuity_round_to``, a float."""
    return float(pricing_values().loc["annuity_round_to"])


def div_int_rate():
    """The rate accumulated 契約者配当 earn, ``div_int_rate``, a float."""
    return float(pricing_values().loc["div_int_rate"])


def apl_rate():
    """The 自動振替貸付's rate, ``apl_rate``, a float."""
    return float(pricing_values().loc["apl_rate"])


def loan_draw_frac():
    """The share of the cash value a 契約者貸付 draws, ``loan_draw_frac``, a float."""
    return float(pricing_values().loc["loan_draw_frac"])


def loan_draw_year():
    """The anniversary the 契約者貸付 is drawn at, ``loan_draw_year``, an int.

    :func:`pricing_values` holds it to a whole number of years below ``2**53``, 0 or
    more, so the cast moves nothing, and each comparison ``Projection`` makes with it, of
    an anniversary or of a policy month, is the one :mod:`~.Annuity_JP_S` makes with the
    float, at every value the check accepts.
    """
    return int(pricing_values().loc["loan_draw_year"])


def lapse_dyn_phi():
    """The dynamic lapse's slope, ``lapse_dyn_phi``, a float."""
    return float(pricing_values().loc["lapse_dyn_phi"])


def lapse_dyn_cap():
    """The dynamic lapse's cap, ``lapse_dyn_cap``, a float."""
    return float(pricing_values().loc["lapse_dyn_cap"])


def commute_int_rate():
    """The rate a commutation past the factor table is priced on, ``commute_int_rate``,
    a float."""
    return float(pricing_values().loc["commute_int_rate"])


def expense_acq():
    """The acquisition expense per policy issued, ``expense_acq`` of
    *expense_table.csv*, a float, the table checked first by :func:`expense_values`."""
    return float(expense_values().loc["expense_acq"])


def comm_init_rate():
    """The initial commission on the first premium, ``comm_init_rate``, a float."""
    return float(expense_values().loc["comm_init_rate"])


def comm_renewal_rate():
    """The renewal commission on later premiums, ``comm_renewal_rate``, a float."""
    return float(expense_values().loc["comm_renewal_rate"])


def expense_maint_defer():
    """The annual maintenance expense in the deferral, ``expense_maint_defer``, a
    float."""
    return float(expense_values().loc["expense_maint_defer"])


def expense_maint_payout():
    """The annual maintenance expense in payout, ``expense_maint_payout``, a float."""
    return float(expense_values().loc["expense_maint_payout"])


def expense_claim():
    """The expense per death claim, ``expense_claim``, a float."""
    return float(expense_values().loc["expense_claim"])


def inflation_rate():
    """The annual expense inflation, ``inflation_rate``, a float."""
    return float(expense_values().loc["inflation_rate"])


def fund_unknown():
    """NaN, a float: the 年金原資 on a point valued after the switch, which no column
    gives.

    :mod:`~.Annuity_JP_S` has no such point; ``Projection.annuity_fund_pp`` returns
    ``float("nan")`` on one, which no formula reads, the 基本年金額 being read from the
    point instead.  A compiled formula holds no text, so it reads the value here, as
    ``RILA_US_SEC``'s ``Data.cap_uncapped()`` holds its ``+inf``.
    """
    return float("nan")


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

mort_anchor_file = "mort_anchor_table.csv"

lapse_table_file = "lapse_table.csv"

pricing_table_file = "pricing_table.csv"

expense_table_file = "expense_table.csv"

commute_factor_file = "commute_factor_table.csv"

future_horizon_mth = 120

math = ("Module", "math")

pd = ("Module", "pandas")

np = ("Module", "numpy")
