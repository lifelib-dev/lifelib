# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.WholeLife_KR_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.WholeLife_KR_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[10]`` is an ItemSpace projecting the table's eleventh row, model point 11,
:mod:`~.WholeLife_KR_S`'s anchor cell restated in force 15 months, and :func:`point_id` is
its label::

    >>> Projection[10].result_cf()          # one row per month from the valuation date
    >>> Projection[10].result_val()         # the account and the loan behind it
    >>> Projection[10].point_id()           # 11, the row's point_id
    >>> Projection.idx = 2                  # or switch the default, before it computes

Compiled, no cache is ever cleared: set ``idx``, like every Reference, on a model just
imported, before anything is computed, or project through ``Projection[i]``. modelx
recomputes what a Reference reaches when it is set; a compiled ItemSpace takes the
References when it is made and keeps every value it has computed until it is deleted, and
the base ``Projection`` and ``Data`` keep theirs for good.

Any ``idx`` makes an ItemSpace, and none is refused here. ``Projection[-1]`` reads every
vector at its last element, as numpy and a compiled memoryview both do, so it is the
table's last point, under that point's own :func:`point_id`; an ``idx`` past the last row
raises ``IndexError`` at its first read of a vector, which modelx reports inside its
``FormulaError``.

This is :mod:`~.WholeLife_KR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.2), and
then made to compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
A formula of :mod:`~.WholeLife_KR_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, where it read a policy month as
``t``, or where it read the basis fixed at issue from a Reference the whole block shares;
every other formula is :mod:`~.WholeLife_KR_S`'s own, the caps on mortality, on lapse and on
the loan's elected share, each with its bound second, among them.
``products/whole_life/model-sec.md`` lists the rewritten cells with the reason for each.
Making it compile changed how each cell reads its inputs and spells its codes, and no
number: every model point attribute a projection cell uses is read as a number from a
``Data`` vector, every table as an array indexed by integers, every timing and kind is an
int code (*Codes*, below), every text column is decoded into the number a formula branches
on, every sum Python's ``sum`` took is written out as the loop ``sum`` runs, and a cell of
two parameters that :mod:`~.WholeLife_KR_S` asked along a band is a cell of one, the band
its key.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model
point, however old the policy, month ``t`` runs from time ``t`` to time ``t + 1``, and the
frame is ``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts the months from the
valuation date to the end of cover, the last month of the terminal year of the mortality
table. Row ``t`` is the same month for every point, so the frames of a block line up and
sum row by row.

``duration_mth(t)`` counts **policy months**, the months the policy has been in force at
time ``t``: ``duration_mth(t) = duration_mth_init() + t``, where
:func:`duration_mth_init` is read from the model point — positive for a policy in force at
the valuation date, 0 for one issued at it, ``-k`` for one issued ``k`` months later, at
most ten years later. Everything contractual reads it: the contractual 1-based label
``policy_year(t) = duration_mth(t) // 12 + 1``, the attained 보험나이 ``age(t) =
age_at_entry() + duration_mth(t) // 12``, the terminal year's uniform spread, the lapse
curve and its bonus-date spike, the waiver's end at 납입완료, the months a premium is due
in, the 감액's month, renewal commission from the second policy year, and the 부활 lag.
:func:`end_mth` is :mod:`~.WholeLife_KR_S`'s frame from issue on that clock, the policy
month cover ends at.

The values keep :mod:`~.WholeLife_KR_S`'s second index, the **month-end** ``d`` on the
policy clock, ``d = 0`` at issue: the 계약자적립액, the 해약공제액, the two surrender values,
the premiums paid and the 보험계약대출 are values *at* a policy month-end, and the flows of
month ``t`` read ``d = duration_mth(t)``, the month-end that opens it, and
``d = duration_mth(t) + 1``, the one that closes it. On a point in force they run from
:func:`d_base`, the month-end of the valuation date, where the balances the point carries
open them; the month-ends before it are history the point does not carry.

One input reads the valuation clock instead: expense inflation,
``inflation_factor(t) = (1 + inflation_rate) ** (t // 12)``, its text unchanged, now
stepping on each anniversary of the valuation date, so that the maintenance charge is in
valuation-date won for every point alike. Acquisition and the initial commission are
charged per policy issued, in the issue month, and not inflated, as in
``basiclife.BasicTerm_SE``. On a 금리연동형 point the declared rate is a column read as the
rate in force at the valuation date and held flat after it, as :mod:`~.WholeLife_KR_S`
holds it from issue.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.WholeLife_KR_S` computes: every cell the two share agrees at every argument
:mod:`~.WholeLife_KR_S` evaluates in its sweep, but ``pols_if_init``, now the count already
in force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_kr.py`` asserts it cell by cell.

.. rubric:: Counts

The count runs in two strands, as in :mod:`~.WholeLife_KR_S`: the premium-paying policies,
:func:`pols_if_pay`, and those whose premium is waived, :func:`pols_waived`, a second count
beside the first that pays no premium, is paid every benefit and takes the paying strand's
decrements. ``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t,
BEF_DECR)``, the count carried in from ``t - 1`` with the lapses the 부활 returns at the
start of month ``t`` (``BEF_NB``), plus the month's new business, :func:`pols_new_biz`,
before the month's decrements. A point in force at the valuation date opens with
:func:`pols_if_init`, the paying policies in force, those whose premium is waived and the
lapses the 부활 returns at the start of month 0; one issued at or after the valuation date
opens with none, and takes its ``policy_count`` as new business in its issue month. Each
strand's recursion is based at :func:`t_entry`, the first month on the books, and nothing is
counted before issue: there every count, and so every cash flow, is zero.
:mod:`~.WholeLife_KR_S`'s three timings are kept, ``BEF_DECR``, ``BEF_LAPSE`` and
``AFT_DECR``, and ``BEF_NB`` is the one running in force adds. The terminal year's
uniform spread ends at a rate of 1 in the last month of cover, so the count carried into
``t = proj_len()``, the month after the frame, is 0.0, as :mod:`~.WholeLife_KR_S`'s
``pols_if(proj_len())`` is; every flow and every other count is zero there too
(:func:`is_active`).

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.WholeLife_KR_S` carries into the
month a point is valued at, measured at the valuation instant, the start of month 0, before
any month-0 event, the 부활 at the start of month 0 among them:

* ``policy_count``, the paying policies entering month 0 before its 부활;
* :func:`pols_waived_init`, the policies whose premium is waived, the second strand;
* :func:`loan_pp_init`, the 보험계약대출 balance at the month-end opening month 0, before
  any draw made then: history, compounded since the draw at the loan rate of the years it
  ran, which a 가산금리 or, on a 금리연동형 point, a declared rate revised since would not
  rebuild;
* :func:`pol_val_init`, the 계약자적립액 at that month-end on the issue 보험가입금액, before
  any 감액: history on a 금리연동형 point, accrued at each month's declared rate, and on a
  금리확정형 point held by :func:`proj_len` to the prospective value on the point's basis;
* and, in the companion ``reinstate_pipeline_sec.csv``, the lapses of each of the last 12
  policy months, :func:`pols_lapse_init`, a share of which the 부활 returns to the paying
  strand twelve months after each lapsed, counted as the policies are, on a point with the
  부활 module alone.

Each is read from the model point or the companion, never recomputed from a Reference or a
table, which is an assumption from the valuation date on. An event that falls at the
valuation date itself is month 0's, the projection's first, made at the References, the
tables and the point's columns of the valuation date, as on a point issued then: on a point
valued at its loan's draw month, the draw is month 0's, made off the value there; on a point
valued at 납입완료, its premium stops and its value steps up at month 0's close. The
premiums paid to date, the 유지보너스 and the surrender charge need no column: each is a
schedule fixed at issue, a closed form or a loop over the policy months from issue
(:func:`cum_prem_pp`, :func:`bonus_pp`, :func:`surr_chg_pp`).

.. rubric:: The basis fixed at issue

:mod:`~.WholeLife_KR_S` holds the 예정이율, the 최저보증이율 and the loan's 가산금리 as
References, one value for the whole block, which is right for one vintage of contracts and
wrong for a block of several: the 예정이율 fixes the net premium, so the 표준해약공제액, the
surrender charge and the account, and a contract issued at 5.0% projected at the shipped
2.50% carries its account at 납입완료 75.6% high (KRLIB-SEC-PLAN.md §6.2, I3). So each is
the point's own here, a model point column read by a cell of the Reference's name:
:func:`prem_int_rate`, :func:`min_guar_rate` and :func:`loan_spread`, each equal to
:mod:`~.WholeLife_KR_S`'s Reference on every generated row (§9 item 11). The 별표 14
parameters, the ``surr_chg_*`` References, are the regulation in force at issue and stay
References, and the mortality table is the one file both models read.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/whole_life/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``WholeLife_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The two assumption tables are the files :mod:`~.WholeLife_KR_S` reads, read in place; the
model point table and the 부활 pipeline are this model's own. Each table has a filename
Reference and a reader Cells, both on :mod:`~.WholeLife_KR_SEC.Data`, reached here through
the ``data`` Reference:

========================  ==================================  ===========================
Reference                 Cells                               File
========================  ==================================  ===========================
model_point_file          data.model_point_table()            model_point_table_sec.csv
reinstate_pipeline_file   data.reinstate_pipeline()           reinstate_pipeline_sec.csv
mort_table_file           data.mort_table()                   mort_table.csv
lapse_table_file          data.lapse_table()                  lapse_table.csv
========================  ==================================  ===========================

No cell here but :func:`model_point`, a reporting cell, reads the readers' DataFrames, and
the label accessors read through it. Every other reads :mod:`~.WholeLife_KR_SEC.Data`'s
vectors and arrays, one element at a time: a model point's attribute at its position,
``data.issue_age()[idx]``, decoded already into the number the formula needs; the
mortality table at the sex's row and the attained age less the table's first,
``data.mort_table_array()[sex_code(), y - data.mort_age_first()]``, and the sex's terminal
age, ``data.omega_age()[sex_code()]``; the lapse table at the basis's row and the
parameter's column, ``data.lapse_table_array()[lapse_basis_code(), j]``; and the 부활
pipeline at the point and the lag, ``data.reinstate_pipeline_init()[idx, lag]``.
``Data``'s docstring lists them.

.. rubric:: Codes

What :mod:`~.WholeLife_KR_S` spells as text, a timing or a kind, is here an int Reference
named as the text it replaces, so that every cell takes and returns C numbers. A call site
reads as it did, less the quotes: ``pols_if_at(t, BEF_DECR)``, ``claims(t, DEATH)``.

=============  =====  ===========================================================
Reference      Value  Meaning
=============  =====  ===========================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE      2      :func:`pols_if_at`: after the month's deaths, before its lapses
AFT_DECR       3      :func:`pols_if_at`: the end of the month, after its decrements
DEATH          0      :func:`claims`: the 사망보험금, net of the loan
LAPSE          1      :func:`claims`: the 해약환급금 on 해지, net of the loan
REDUCTION      2      :func:`claims`: the 감액 proceeds, net of the loan
ALL            3      :func:`claims`: the three kinds' total
=============  =====  ===========================================================

A code a cell takes indexes that cell's cache, a C array of four codes a month for
:func:`pols_if_at` and :func:`claims` alike, so codes are numbered densely from 0. Timings
are numbered in the order of their instants within the month, ``BEF_NB`` before
``BEF_DECR``, as in every SEC model, then :mod:`~.WholeLife_KR_S`'s two others in its
processing order; kinds in :func:`result_cf`'s order, the order :mod:`~.WholeLife_KR_S` adds
them in its total, and then ``ALL``, which is :mod:`~.WholeLife_KR_S`'s ``kind=None``. A
code a cell does not take raises, ``invalid timing`` or ``invalid kind``. They are
References, not cells, so the symbol map below does not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`sex`, :func:`int_basis` and
:func:`lapse_basis`, and the reports :func:`result_cf`, :func:`result_pols` and
:func:`result_val` return Python values, a table row, text and DataFrames, for a reader and
for the comparison with :mod:`~.WholeLife_KR_S`, which has every one of them but
:func:`result_pols`'s new column. No cell but these calls a label accessor or a report:
every other reads the number ``Data`` decoded from the same column instead, the sex's row,
the crediting basis's flag and the lapse basis's row. So they stay Python when the model
compiles, and every other cell returns a C ``bint``, ``long long`` or ``double``. Each
label validates its column, as :mod:`~.WholeLife_KR_S`'s do, so each returns text or
raises. The nine checks, :func:`check_pols_roll_fwd`, :func:`check_decrement_sum`,
:func:`check_pol_val_roll_fwd`, :func:`check_pol_val_prosp`, :func:`check_surr_chg_cap`,
:func:`check_cv_cliff`, :func:`check_loan_roll_fwd`, :func:`check_acq_cost_cap` and
:func:`check_net_cf`, are reporting cells too, which no cell calls, and each compiles to a
``bint``, a verdict over cells that compile.

.. rubric:: The age basis is 보험나이

Ages are **보험나이** (*boheom nai*, insurance age) throughout — the model point's
``issue_age``, the mortality table's index and :func:`age`. 보험나이 is the 만 나이 at the
계약일 with a fraction under six months discarded and six months or more rounded up, and it
increments on each 계약해당일 (policy anniversary) rather than on the birthday [REG-R25
제21조]. Its step falls on the policy clock, at ``duration_mth(t) = 12, 24, ...``,
wherever the valuation date falls. The public statistics the shipped ``mort_table.csv`` is
calibrated against — 국가데이터처 완전생명표 and its 기대여명 [REG-R38] — are published on
**만나이**, and no public mapping between the two bases exists, so no conversion is applied
**[std]**, as in :mod:`~.WholeLife_KR_S`.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and ``savings.CashValue_SE``
wherever those models have an analogue — ``pols_*`` for policy counts, plural nouns for
cash flows, ``*_rate`` for rates, ``*_pp`` for per-policy amounts, ``claims(t, kind)`` with
a ``kind`` code, ``pols_if_at(t, timing)`` for the within-month in-force reads.
What running in force adds is named as ``basiclife.BasicTerm_SE`` names it:
``duration_mth`` read from the model point, ``policy_count``, ``pols_new_biz``,
``pols_if_at``'s ``BEF_NB`` timing, ``is_active`` and ``result_pols``'s new column.
``duration_mth_init``, the policy months completed at the valuation date, takes
``UL_US_S``'s name; ``t_entry`` and ``end_mth`` are uslib's and uklib's, and ``d_base`` the
month-end the balances open at; each opening-state cell is the cell it opens with ``_init``
added, and each cell of the basis takes the name of the Reference it replaces. ``t`` below
is the month from the valuation date and ``d`` the policy month-end; a cells taking ``d``,
or ``u``, a policy month, is on the policy clock. What compiling adds is named as
``basiclife.BasicTerm_SC`` names it: ``idx``, ``point_id`` and the ``Data`` vectors under
their columns' names; a decoded text column is the number it selects, ``sex_code`` the
sex's row of the mortality table, ``lapse_basis_code`` the lapse basis's row of the lapse
table and ``is_linked`` the 금리연동형's flag; and ``annuity_due_20yr`` is the annuity of the
20년납 footing, the second band of :mod:`~.WholeLife_KR_S`'s ``annuity_due``. The mapping
is:

=========================  ======================================  =========================
Notes symbol               Cells                                   Meaning
=========================  ======================================  =========================
(row label)                model_point()                           The selected model point
(none)                     point_id()                              The model point's label
(sex decoded)              sex_code()                              The sex's row of tables
t                          (the index of result_cf)                Month from valuation
(none)                     duration_mth_init()                     Policy months at t = 0
(none)                     duration_mth(t)                         Policy months, month t
(none)                     t_entry()                               First month on the books
(none)                     is_active(t)                            In cover in month t
(none)                     d_base()                                Month-end values open
x                          age_at_entry()                          가입나이 at issue
x + d//12                  age(t)                                  Attained 보험나이
y(t)                       policy_year(t)                          Policy year, 1-based
omega                      omega_age()                             Terminal age of table
T_y                        proj_years()                            Cover from issue, years
12 T_y                     end_mth()                               Policy month cover ends
(frame)                    proj_len()                              Months to end of cover
m                          prem_term(), prem_period()              납입기간; 0 전기납
12m                        prem_period_mths()                      납입기간 in months
(none)                     prem_end()                              Last premium year
n_sc                       surr_chg_period()                       해약공제기간, min(m, 7)
12 n_sc                    surr_chg_period_mths()                  The same, in months
SA                         sum_assured(), sum_assured_at(t)        보험가입금액
G                          premium_pp(), premium_at_pp(t)          Annual 영업보험료
G^m                        premium_mth_pp(), premium_mth_at_pp(t)  Monthly 영업보험료
(none)                     prem_gross_calc_pp()                    Loaded premium, [std]
P                          prem_net_level_pp()                     연납순보험료, 별표 14
P^m                        prem_net_level_mth_pp()                 월납순보험료
P20                        prem_net_20yr_pp()                      연납순보험료, 20년납
a-due(x, 20)               annuity_due_20yr(y)                     The 20년납 annuity-due
i                          prem_int_rate()                         예정이율, the point's
j                          prem_int_rate_mth()                     The same, per month
(declared)                 decl_rate()                             공시이율, 금리연동형
(floor)                    min_guar_rate()                         최저보증이율, the point's
(basis decoded)            is_linked()                             The 금리연동형's flag
i_acc                      acc_int_rate()                          Account's accrual rate
j_acc                      acc_int_rate_mth()                      The same, per month
q(t)                       mort_rate(t)                            **Annual** 적용위험률
q^m(t)                     mort_rate_mth(t)                        Monthly decrement
(table q)                  mort_rate_at_age(y)                     Table rate at age y
(table q^m)                mort_rate_mth_at(u)                     Table q^m, policy month
(none)                     mort_be_factor()                        Multiplier on table q
w(t)                       lapse_rate(t)                           **Annual** 해지율
w^m(t)                     lapse_rate_mth(t)                       Monthly decrement
(base w)                   lapse_rate_base(t)                      Before the spike
(basis decoded)            lapse_basis_code()                      Lapse basis's table row
u(t), u^m(t)               waiver_rate(t), waiver_rate_mth(t)      납입면제 incidence
s                          lapse_spike()                           Lapse at a bonus date
(감액)                     sa_factor(d)                            SA in force at d
V(d)                       pol_val_pp(d)                           계약자적립액 at d
(unreduced V)              pol_val_base_pp(d)                      The same, before 감액
(V at d_base)              pol_val_init()                          The account carried in
(prospective V)            prosp_val_pp(d)                         The same, prospectively
SC(d)                      surr_chg_pp(d)                          해약공제액
(cap)                      surr_chg_cap_pp()                       표준해약공제액
W(d)                       cv_std_pp(d)                            표준형 해약환급금
k                          cv_floor_ratio()                        Suppression factor
(none)                     cv_mult(d)                              k, then 1 at 납입완료
CV(d)                      cv_pp(d)                                해약환급금 payable
k W(d)                     cv_susp_pp(d)                           Suppressed value at d
(bonus)                    bonus_pp(d)                             유지보너스
cumprem(d)                 cum_prem_pp(d)                          Premiums paid by d
(환급률)                   refund_ratio(d)                         CV(d) / cumprem(d)
L(d)                       loan_pp(d)                              보험계약대출 at d
(L at d_base)              loan_pp_init()                          The loan carried in
D(u)                       loan_draw(u)                            Drawn at policy month u
(spread)                   loan_spread()                           가산금리, the point's
i_L, j_L                   loan_int_rate(), loan_int_rate_mth()    보험계약대출이율
(none)                     policy_count()                          Paying policies or issued
l(0)                       pols_if_init()                          Count opening month 0
(none)                     pols_new_biz(t)                         Issued in month t
(none)                     pols_on_books()                         Lives on books at t = 0
l(t)                       pols_if(t)                              Count weighting month t
(paying)                   pols_if_pay(t)                          In force and paying
(waived)                   pols_waived(t)                          In force, waived
(waived at t = 0)          pols_waived_init()                      Waived strand carried in
(within-month)             pols_if_at(t, timing)                   BEF_NB / BEF_DECR / ...
(deaths)                   pols_death(t)                           Deaths in month t
(lapses)                   pols_lapse(t)                           해지 in month t
(lapses by lag)            pols_lapse_init(lag)                    Pipeline carried in
(surrenders paid)          pols_surr(t)                            Lapses not reinstated
(부활)                     pols_reinstate(t)                       Reinstated, start of t
(exits to date)            pols_exit_cum(t)                        Exits, t_entry() to t
(부활 to date)             pols_reinstate_cum(t)                   부활 after t_entry() to t
G lp(t)                    premiums(t)                             Premium income
(SA - L)D, (CV - L)S       claims(t, kind)                         Benefit outgo by kind
ec D(t)                    claim_expenses(t)                       Claim handling expense
E0, e(t)                   expenses(t)                             Acquisition, maintenance
(none)                     acq_cost_pp()                           계약체결비용 at issue
c0, c_r                    commissions(t)                          Commission outgo
CF(t)                      net_cf(t)                               Net cash flow, income +
(none)                     result_pols()                           Counts, month by month
=========================  ======================================  =========================

Three names needed care in :mod:`~.WholeLife_KR_S`, and keep their reasons here.

``surr_chg_pp`` is the 해약공제액 and ``surr_chg_cap_pp`` the **표준해약공제액** that bounds
it; the ``_cap_`` in the middle is what says which of the two a reader is looking at.
``cv_floor_ratio`` is ``k``, the suppression factor, and :func:`refund_ratio` the 환급률:
a Korean whole life model carries two ratios on the same object, and a name that does not
say which is which is a bug waiting to be written. ``pol_val_pp`` is the **계약자적립액**, a
contractual quantity, and not a reserve: **this model computes no 책임준비금 at all**, and
none of ``pol_val_pp``, ``cv_std_pp`` or ``cv_pp`` may be read as one.

.. rubric:: The monthly grid

As in :mod:`~.WholeLife_KR_S`: the sourced basis is annual — both disclosed Korean
적용위험률 grids are annual rates by age [S2] [S8] and the FSS 원칙모형 lapse vector is an
annual rate by 경과기간 [REG-R27] — so :func:`mort_rate` and :func:`lapse_rate` carry them,
and the monthly decrements :func:`mort_rate_mth` and :func:`lapse_rate_mth` are ``1 - (1 -
q)^(1/12)`` **[std]**, level inside a policy year and stepping at each 계약해당일 on the
policy clock. The account accrues monthly at ``(1 + i)^(1/12) - 1`` on a 월납순보험료 struck
by monthly equivalence, :func:`prem_net_level_mth_pp`, which 감독규정 제7-66조제1항제4호
describes for the paying period [REG-R18] [REG-R19]. The 유지보너스 lapse spike is not
converted: it enters whole in the one month whose end is 납입완료 [REG-R27]. In the
terminal year of the table every remaining life dies, spread uniformly over its twelve
months, the last month's rate 1, so the frame ends with no rows of zeros, as in
:mod:`~.WholeLife_KR_S`.

.. rubric:: The 무해지 / 저해지 cliff is a step, not a ramp

``CV(d) = k W(d)`` for ``d < 12m`` and ``CV(d) = W(d)`` from ``d = 12m``, where ``W(d)`` is
the **표준형 comparison twin's** surrender value, a product with identical benefits priced
with the lapse assumption switched off, which four carriers name and say they do not sell
[S1] [S2] [S3] [S4]. The factor multiplies **one** policy value, so there is no second
account run anywhere in this model; the transition at ``d = 12m`` is a step, and
:func:`check_cv_cliff` asserts it, on the month-ends from :func:`d_base`. On a 전기납 point
(``prem_term = 0``) the suppressed period runs for life and the step never happens.

.. rubric:: Lapse is behavioural, and the lapse vector is the whole argument

No 자동대출납입 was found in any Korean document read for this library **[unverified]**: a
policyholder who misses a 14-day 납입최고기간 loses the contract whatever its cash value,
and on a 무해지 form receives nothing at all. :func:`lapse_rate` reads ``lapse_table.csv``
by basis: ``loglinear``, the FSS 원칙모형 of the November 2024 계리가정 decision,
converging on **0.1% at 납입완료** and then an ultimate **0.8%**, and ``flat``, the level
comparison basis the same guidance obliges an insurer to disclose against it [REG-R27].

.. rubric:: Modules that are off in the base run

The six modules of :mod:`~.WholeLife_KR_S` are kept, each a model point column, and each
carries its state in force, so a point valued at any month continues as it would have from
issue: the **보험계약대출** (``loan_util``, ``loan_year``), its balance carried; **보험료
납입면제** (``waiver_rate``), its waived strand carried; the **유지보너스** with its
mandatory lapse spike (``bonus_rate``), a closed form of the premiums paid; the
**금리연동형** crediting basis (``int_basis``, ``decl_rate``), its account carried; **감액**
(``reduce_year``, ``reduce_frac``), a closed form of the month-end; and **부활**
(``reinstate_rate``), its pipeline carried. A point that would draw its loan at or before
its 감액's anniversary, which :mod:`~.WholeLife_KR_S` nets twice before it and lends against
the unreduced value at it, is refused by ``Data`` (KRLIB-SEC-PLAN.md §6.2, *Decided* 3).
``mort_be_factor`` is the last lever, 1.00 on every shipped point but one.

.. rubric:: The contract's bounds

:mod:`~.WholeLife_KR_S` enforces none of the product's bounds. :func:`proj_len` holds a
point to them, through lower-case References: an issue age from ``issue_age_min``, 15, to
``issue_age_max``, 65; a sum assured from ``sum_assured_min``, 10,000,000 won, to
``sum_assured_max``, 1,000,000,000; and a mortality table whose terminal age for the point's
sex is ``omega_age_max``, 115, or less. ``Data`` holds the menus to their sets, as it holds
each code: a 납입기간 of 5, 7, 10, 15, 20 or 30 years, to age 60, 65 or 70, or 전기납, and
cover in units of 1,000,000 won (``product-spec.md``).

Each bound on an age is an int, which the compiled model holds as a C ``long long``: a
float set on one is truncated as it is set, 15.5 to 15, and NaN or an infinity raises as it
is set, naming nothing. modelx refuses each by name on every point, :func:`proj_len`
refusing a bound that is not a finite whole number before a message prints it as an int,
so set each as a whole number; the sums assured are amounts, floats, as the compiled model
holds them. No formula but :func:`proj_len`'s refusals reads a bound, so a bound truncated
changes which points are refused, never a number of a point both engines accept. The
별표 14 parameters the projection computes with, the 해약공제계수 ``surr_chg_coef``, the
20년납 footing's ``surr_chg_prem_years`` and the 해약공제기간's cap ``surr_chg_max_years``,
are floats instead, 20.0, 20.0 and 7.0, C ``double`` s compiled, refused in both engines
unless each is a whole number, so that one that is not is refused as set, where an int
would be truncated when the model compiles and project on the truncated value without a
word (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*). The years are counted to, never
converted: :func:`surr_chg_period` and :func:`annuity_due_20yr` count their years up to
each, so that no cell keeps an ``int`` of a double.

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — premiums less claims, claim expense, expenses and
commission — which is both the notes' own sign and the library-wide one, so there is no
outgo-positive ``liability_cf`` companion to publish: one stream, one sign, one name.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda idx: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

def model_point():
    """The selected model point, its row of ``model_point_table_sec.csv``, as a Series.

    Row ``idx`` of this model's own table, which carries the in-force interface and the
    basis fixed at issue beside :mod:`~.WholeLife_KR_S`'s columns, checked as
    :mod:`~.WholeLife_KR_SEC.Data` reads it, for a reader who wants every column at once:
    a reporting cell (the Space docstring), which no projection cell reads.  Each attribute
    a formula reads has an accessor below, which reads its own ``Data`` vector instead.
    """
    return data.model_point_table().iloc[idx]                        # noqa: F821


def point_id():
    """The label of the selected model point, its ``point_id``, from ``Data.point_id``.

    ``Projection`` is indexed by position, ``idx``, as ``basiclife.BasicTerm_SC`` is; the
    label is what a reader finds in the table, so every refusal names it.
    """
    return int(data.point_id()[idx])                                 # noqa: F821


def sex():
    """The sex of the insured, M or F; the two are rated and tabulated separately.

    The female premium runs 84%-91% of the male at 보험나이 40 across the three published
    grids, and the female issue-age ceiling is 3 to 8 years higher at the same payment term
    everywhere it is stated.  ``Data`` holds it to M or F.  A reporting cell (the Space
    docstring), :mod:`~.WholeLife_KR_S`'s, which returns the column as read, refusing any
    other value: no projection cell reads it here, and each reads ``Data``'s decode of the
    same column instead, :func:`sex_code`.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def sex_code():
    """The row of the mortality table the sex selects, from ``Data.sex_code``: 0 for M, 1
    for F.

    ``Data`` decodes the ``sex`` column into the row ``Data.mort_table_array`` and
    ``Data.omega_age`` number the sexes by, and refuses a sex other than the two.
    """
    return int(data.sex_code()[idx])                                 # noqa: F821


def age_at_entry():
    """x: the 가입나이 at issue, on **보험나이**, 15 to 65 on the composite envelope.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.
    보험나이 is the 만 나이 at the 계약일 with a fraction under six months discarded and six
    months or more rounded up, incrementing on each 계약해당일 rather than on the birthday
    [REG-R25 제21조].  The minimum of 15 is statutory: 상법 제732조 voids a contract on the
    death of a person under 15.  :func:`proj_len` refuses an issue age outside
    ``issue_age_min`` to ``issue_age_max``, 15 to 65, and ``Data`` one that is not a whole
    number.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def sum_assured():
    """SA: the 보험가입금액 at issue, level for life on the 평준형 composite.

    ₩10,000,000 to ₩1,000,000,000 (1,000만원 ~ 10억원) in ₩1,000,000 units on the composite
    envelope, which :func:`proj_len` and ``Data`` hold.  One amount pays one benefit: Korea
    puts **no severe-disability acceleration** on this chassis.
    """
    return float(data.sum_assured()[idx])                            # noqa: F821


def prem_term():
    """m: the 보험료 납입기간 in years as entered, with **0 denoting 전기납 (종신납)**.

    The composite menu is 5 / 7 / 10 / 15 / 20 / 30년납, 60 / 65 / 70세납 and 전기납, a
    세납 form entered as the years it runs from issue, which ``Data`` holds.  On a 전기납
    contract there is no 납입완료 date, the suppressed period runs for life and the cliff
    never occurs; use :func:`prem_period` for the effective number of years.
    """
    return int(data.prem_term()[idx])                                # noqa: F821


def prem_period():
    """m: the effective 납입기간 **in policy years**, ``proj_years()`` on a 전기납 contract.

    A count of policy years and so a 1-based contractual quantity: premiums are due in
    policy years 1 to m, the policy months ``0 ... 12m - 1``; :func:`prem_period_mths` is
    that month count.  On a 전기납 contract the 납입기간 is every year of cover from issue,
    ``proj_years()`` of them.  The suppressed period is identical to the premium-paying
    period on the composite design.
    """
    return prem_term() if prem_term() > 0 else proj_years()


def prem_period_mths():
    """12 m: the 납입기간 in **policy months** — the grid's own unit for it.

    Premiums are due in the policy months ``duration_mth(t) = 0 ... prem_period_mths() -
    1``, the suppressed period runs over the month-ends ``d = 1 ... prem_period_mths() -
    1``, and 납입완료 is the month-end ``d = prem_period_mths()`` at which the surrender value
    steps up.  :func:`proj_len` refuses a 납입기간 that does not end before cover does.
    """
    return 12 * prem_period()


def prem_end():
    """The last policy year in which a premium is due, which is ``prem_period()``.

    Kept as its own cells because nothing else about the contract stops there: maintenance
    expense, death claims, surrender benefits and the account all continue for life.
    """
    return prem_period()


def premium_pp():
    """G: the level **annual** 영업보험료 per policy, a reporting figure and the commission
    base.

    The month's actual premium income is :func:`premium_mth_pp`, one twelfth of this.
    Level and guaranteed for the whole of 납입기간 on the 금리확정형 composite, fixed at
    issue: a column of the model point, so it is the premium the point pays, at any
    valuation date.  On model point 2 the value is **sourced**: ₩257,050 a month is
    published for exactly that cell [S4], and the annual column is 12 times it; the
    anchor's own premium is that figure times **0.900 [std]**, and the other points a
    **[std]** loading of :func:`prem_net_level_pp` rounded to the won.  The published
    figure is already **net of the 1.5% 고액계약할인** [S1].  ``Data`` holds it a number
    above 0.
    """
    return float(data.premium_annual()[idx])                         # noqa: F821


def prem_susp_ratio():
    """The ratio of this form's premium to the 표준형's — the price of the suppression.

    1.000 표준형; **0.900** at ``k = 0.50`` **[std]**, a rounding of the 89.9% one carrier
    publishes at that suppression factor [S1]; **0.815** at ``k = 0.30``, a second
    carrier's observation [S4]; and **0.780** at ``k = 0.00`` **[std]**, extrapolating the
    observed relation below the deepest sold design in the set.  Read by
    :func:`prem_gross_calc_pp` alone.  ``Data`` holds it from 0 to 1.
    """
    return float(data.prem_susp_ratio()[idx])                        # noqa: F821


def cv_floor_ratio():
    """k: the suppression factor — 1.00 표준형, 0.50 저해지환급형, 0.00 무해지환급형.

    A **multiplier on one common policy value**, not a second reserve basis: from 납입완료
    the suppressed and the 표준형 surrender values are identical to the won in every
    published grid [S1] [S4] [S6].  ``Data`` holds it from 0 to 1, as
    :mod:`~.WholeLife_KR_S` raises outside that range when the projection reads it.
    """
    k = float(data.cv_floor_ratio()[idx])                            # noqa: F821
    if not 0.0 <= k <= 1.0:
        raise ValueError("cv_floor_ratio must lie in [0, 1]")
    return k


def int_basis():
    """The crediting basis: ``fixed`` (금리확정형, the composite) or ``linked`` (금리연동형).

    The composite is 금리확정형 for an evidential reason: the 상품요약서 that publish
    complete cash values are 금리확정형 [S8].  ``Data`` holds it to the two codes.  A
    reporting cell (the Space docstring), :mod:`~.WholeLife_KR_S`'s, which returns the
    column as read, refusing any other value: each projection cell branches on ``Data``'s
    decode of the same column instead, :func:`is_linked`.
    """
    v = model_point()["int_basis"]
    if v not in ("fixed", "linked"):
        raise ValueError("invalid int_basis")
    return v


def is_linked():
    """Whether the crediting basis is ``linked``, the 금리연동형, from ``Data.is_linked``.

    ``Data`` decodes the ``int_basis`` column as :mod:`~.WholeLife_KR_S`'s ``int_basis() ==
    "linked"`` compares it, and refuses a basis other than ``fixed`` and ``linked``.
    """
    return bool(data.is_linked()[idx])                               # noqa: F821


def decl_rate():
    """The declared 공시이율 on a 금리연동형 contract; ignored on a 금리확정형 one.

    A column, read as the rate in force at the valuation date and held flat from it on, as
    :mod:`~.WholeLife_KR_S` holds it flat from issue: the rates declared before the
    valuation date are history, in the account the point carries (:func:`pol_val_init`).
    A Korean declared rate is 공시기준이율 plus or minus a 조정률, the 공시기준이율 weighted
    at most 60% to an external index and the rest to the insurer's own 운용자산이익률
    [REG-R23] [REG-R24], which is why it is a slow-moving **[std]** scalar here.  The
    shipped value on the 금리연동형 point is 2.75% [S10] [REG-R48].  ``Data`` holds it a
    number, 0 or more.
    """
    return float(data.decl_rate()[idx])                              # noqa: F821


def prem_int_rate():
    """i: the 예정이율, the pricing rate fixed at issue, the point's own.

    Its ``prem_int_rate`` column, where :mod:`~.WholeLife_KR_S` holds one Reference of the
    name for the whole block, 2.50% **[std]**, of which every generated row carries the
    value.  It fixes the net premiums :func:`prem_net_level_pp`,
    :func:`prem_net_level_mth_pp` and :func:`prem_net_20yr_pp`, so the 표준해약공제액, the
    surrender charge and the account, and it is the account's accrual rate and the loan
    rate's base on a 금리확정형 point: a vintage rate, which a block of several vintages
    holds at several values (KRLIB-SEC-PLAN.md §6.2, *Decided* 2; §9 item 11).  The
    예정이율 the product's sources disclose runs from 2.25% to 2.75% over 2021-2025 [S1]
    [S2] [S7] [S8], and contracts of 5% and more are in force.  ``Data`` holds it a
    number, 0 or more.
    """
    return float(data.prem_int_rate()[idx])                          # noqa: F821


def min_guar_rate():
    """The 최저보증이율 of a 금리연동형 contract, fixed at issue, the point's own.

    Its ``min_guar_rate`` column, where :mod:`~.WholeLife_KR_S` holds one Reference of the
    name, 0.75%, the floor stated in the one full 약관 retrieved [S5], of which every
    generated row carries the value.  감독규정 제7-60조제10호 requires such a product to set
    one [REG-R16]; read on a 금리연동형 point alone, by :func:`acc_int_rate`.  ``Data``
    holds it a number, 0 or more.
    """
    return float(data.min_guar_rate()[idx])                          # noqa: F821


def acc_int_rate():
    """i_acc: the rate the 계약자적립액 accrues at.

    The point's 예정이율, :func:`prem_int_rate`, on a 금리확정형 contract, and the declared
    공시이율 floored at the point's 최저보증이율, :func:`min_guar_rate`, on a 금리연동형
    one [S5] [REG-R16].  The **net premium stays on the 예정이율**, fixed at issue: only
    the accrual moves, which is what makes the linked account path-dependent and the
    account the point carries its history.
    """
    if is_linked():
        return max(decl_rate(), min_guar_rate())
    return prem_int_rate()


def lapse_basis():
    """The lapse basis in force: ``loglinear`` (the FSS 원칙모형) or ``flat``.

    ``Data`` holds it to the two codes, and the lapse table to one row of each.  A
    reporting cell (the Space docstring), :mod:`~.WholeLife_KR_S`'s, which returns the
    column as read, refusing any other value: :func:`lapse_rate_base` reads ``Data``'s
    decode of the same column instead, :func:`lapse_basis_code`.
    """
    v = model_point()["lapse_basis"]
    if v not in ("loglinear", "flat"):
        raise ValueError("invalid lapse_basis")
    return v


def lapse_basis_code():
    """The row of the lapse table the lapse basis selects, from ``Data.lapse_basis_code``: 0
    for loglinear, 1 for flat.

    ``Data`` decodes the ``lapse_basis`` column into the row ``Data.lapse_table_array``
    numbers the bases by, and refuses a basis other than the two.
    """
    return int(data.lapse_basis_code()[idx])                         # noqa: F821


def mort_be_factor():
    """The multiplier on the table mortality rate; **1.00 on every shipped point but one**.

    1.00 is a choice, not a default: the base run is a **pricing-table run, not a best
    estimate**, the two disclosed grids differing from each other by up to 24% [S2] [S8].
    ``Data`` holds it a number, 0 or more: below 0 it would grow the count in force with
    every check passing.  Above 1.1145 (male; 1.1211 female) the cap binds at age 114, and
    every life dies in that year, the frame ending in twelve empty rows, as
    :mod:`~.WholeLife_KR_S`'s does, the cover being the table's.
    """
    return float(data.mort_be_factor()[idx])                         # noqa: F821


def waiver_rate(t):
    """u(t): the 보험료 납입면제 incidence rate in month t; **0 in the base run**.

    The transition out of the premium-paying strand into the waived one, on a **50%
    장해지급률** aggregated across body parts from one cause [S2] [S3] [S6] [S8] [REG-R25].
    Zero from the policy year after 납입완료, ``policy_year(t) > prem_end()`` on the policy
    clock, there being nothing to waive, and outside cover, where
    :mod:`~.WholeLife_KR_S`'s ``t < 0`` no longer guards a point issued later.  The level is
    **[std]**.  ``Data`` holds the column from 0 to 1: past 1 the monthly rate has no real
    value, which :mod:`~.WholeLife_KR_S` projects as a complex count.
    """
    if not is_active(t) or policy_year(t) > prem_end():
        return 0.0
    return float(data.waiver_rate()[idx])                            # noqa: F821


def waiver_rate_mth(t):
    """u^m(t): the monthly 납입면제 incidence, ``1 - (1 - u(t))^(1/12)`` **[std]**.

    A **probability** over the year turned monthly, so the constant-force monthly
    equivalent sits slightly above a twelfth of it.  0 outside cover.
    """
    return 1.0 - (1.0 - waiver_rate(t)) ** (1.0 / 12.0)


def loan_util():
    """The fraction of the **contractual** 보험계약대출 limit drawn; 0 in the base run.

    1.0 draws the contractual maximum.  **[std]**: there is no public Korean take-up data.
    ``Data`` holds it from 0 to 1, where :mod:`~.WholeLife_KR_S` reads a blank as the
    whole limit, through its cap, and cuts 2.0 to 1.
    """
    return float(data.loan_util()[idx])                              # noqa: F821


def loan_year():
    """The **policy year** at whose start the 보험계약대출 is drawn, or 0 for no drawdown.

    A contractual, 1-based label read straight from the model point table, so the draw
    falls at the policy month ``12 (loan_year() - 1)``, the 계약해당일 that opens it, on
    the policy clock; on a point valued after it the draw is history, in the balance the
    point carries (:func:`loan_pp_init`).  Policy year 1 is rejected: the draw is made off
    the value at the anniversary it falls on, and at issue there is none.  ``Data`` holds
    it a whole number, 0 or 2 and more, and :func:`proj_len` a draw that falls past cover.
    """
    v = data.loan_year()[idx]                                        # noqa: F821
    if v == 1:
        raise ValueError("loan_year must be 0 or at least 2")
    return int(v)


def bonus_rate():
    """The 유지보너스 rate credited to the 계약자적립액 at 납입완료; 0 in the base run.

    A **단기납** feature: 13.8% of total 주보험 premiums on a 7년납 design [S7].  Switching
    it on switches :func:`lapse_spike` on with it, because the supervisor requires an
    additional lapse of at least 30% at the bonus date [REG-R27].  ``Data`` holds it from
    0 to 1: :mod:`~.WholeLife_KR_S` compares it with 0 in two cells, so that a blank,
    comparing false both ways, would credit a bonus without its spike.
    """
    return float(data.bonus_rate()[idx])                             # noqa: F821


def reduce_year():
    """The **policy year** at whose closing anniversary a 감액 is made, or 0 for none.

    A contractual, 1-based label, like :func:`loan_year`: the reduction falls at the end of
    the policy month ``12 reduce_year() - 1``, the 계약해당일 ``d = 12 reduce_year()``.
    감액 is a **partial surrender**: 「그 감액된 부분은 해지된 것으로 보며 … 해지환급금을
    계약자에게 지급합니다」 [S5 제20조].  ``Data`` holds it a whole number, 0 or more, and
    refuses a loan drawn at or before the 감액's anniversary, which :mod:`~.WholeLife_KR_S`
    nets twice before it and lends against the unreduced value at it; :func:`proj_len`
    refuses a 감액 past cover.
    """
    v = data.reduce_year()[idx]                                      # noqa: F821
    if v < 0:
        raise ValueError("reduce_year must be 0 or positive")
    return int(v)


def reduce_frac():
    """The fraction of the 보험가입금액 surrendered at :func:`reduce_year`.

    The sum assured, the premium and the account all restate pro rata, which is **exact**
    on this design, because each is proportional to the 보험가입금액 [S5 제20조].
    ``Data`` holds it from 0 to below 1, as :mod:`~.WholeLife_KR_S` raises outside it.
    """
    f = float(data.reduce_frac()[idx])                               # noqa: F821
    if not 0.0 <= f < 1.0:
        raise ValueError("reduce_frac must lie in [0, 1)")
    return f


def reinstate_rate():
    """The proportion of a month's lapses reinstated twelve months later; 0 in the base run.

    부활 is available within **three years** of a 해지, on fresh 고지 and payment of the
    arrears with interest, and a 무해지 contract is always reinstatable, there having been
    no value to draw [S5 제26조] [REG-R25 제27조].  The proportion is **[std]**, and the lag
    **twelve months**, :mod:`~.WholeLife_KR_S`'s literal, which the pipeline a point in
    force carries spans (:func:`pols_lapse_init`).  ``Data`` holds it from 0 to 1: past 1
    it would reinstate more than lapsed and pay negative surrenders.
    """
    return float(data.reinstate_rate()[idx])                         # noqa: F821


def pols_if_init():
    """l at t = 0: the policies in force as month 0 opens, before its decrements.

    On a point in force at ``t = 0`` (``duration_mth_init() > 0``), the paying policies
    carried in, ``policy_count()``, the lapses the 부활 returns to them at the start of
    month 0, ``pols_reinstate(0)``, and the waived strand, :func:`pols_waived_init`; 0 on a
    point issued at or after the valuation date, whose policies enter through
    :func:`pols_new_biz` in the issue month instead, as in ``basiclife.BasicTerm_SE``.  So
    on a point issued at ``t = 0`` this is 0, and ``pols_if(0)`` is the issued count; and
    ``pols_if_at(t_entry(), BEF_NB)`` is this on every point.  The 부활 joins the paying
    strand at the start of the month, before its decrements, as in
    :mod:`~.WholeLife_KR_S`, where ``policy_count`` is measured before it, so that the count
    opening month 0 includes it.
    """
    if duration_mth_init() <= 0:
        return 0.0
    return (policy_count() + pols_reinstate(0)) + pols_waived_init()


def omega_age():
    """omega: the terminal age of the mortality table for the point's sex, the first age at
    which q = 1.

    115 on the shipped **[std]** table, for both sexes.  A hard model parameter and not a
    rounding: a 종신 contract has no expiry, so the horizon is the table's.  From
    ``Data.omega_age``, the sex's terminal age, which ``Data`` finds once for each sex
    where :mod:`~.WholeLife_KR_S` found it in every call with pandas, after
    ``Data.mort_age_first`` has checked the table and held each sex to a rate of 1;
    :func:`proj_len` refuses a terminal age past ``omega_age_max``, 115, the last age the
    compiled model's caches are sized from.  The least age whose rate is 1, whatever the
    order of the file's rows, which ``Data`` accepts in any order: :mod:`~.WholeLife_KR_S`
    takes the first such row in the file's order, the same age on a table listed by age,
    and on one listed otherwise a later one, past which the account divides by ``1 - q`` at
    0 (KRLIB-SEC-PLAN.md §6.2, M3's review, finding 3).
    """
    return int(data.omega_age()[sex_code()])                         # noqa: F821


def proj_years():
    """T_y = omega - x + 1: the number of policy **years** of cover from issue.

    There is no maturity date and no 만기보험금, so the horizon is the mortality table's:
    the last policy year of cover is the one at attained age ``omega_age()``, whose table
    rate is 1.  The frame from issue in the unit the contract states its schedules in,
    which 전기납 resolves to (:func:`prem_period`).
    """
    return omega_age() - age_at_entry() + 1


def end_mth():
    """The policy month cover ends at: :mod:`~.WholeLife_KR_S`'s frame from issue,
    ``12 T_y``.

    ``12 proj_years()``: 912 on the anchor cell, a 보험나이-40 life to the table's terminal
    age 115.  The last covered month is ``duration_mth(t) = end_mth() - 1``, in which the
    terminal year's uniform spread reaches a rate of 1, and :func:`is_active` is false from
    ``end_mth()`` on.  It is also the last month-end of the values, ``d = end_mth()``.
    """
    return 12 * proj_years()


def proj_len():
    """The number of months from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``: 912 for the anchor cell issued at ``t = 0``, 897
    for it in force 15 months, and the frame from issue plus ``k`` for a point issued ``k``
    months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.  There is
    no maturity date, so the horizon is the table's, not the contract's.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point alike, first, a Reference set to a value some point would read as
      another, by which a check would pass whatever its residual, or whose refusal could
      not be formed (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the
      reviews of M10, M4 and Term's pool*, *of M5* and *of M7*): a contract bound,
      ``issue_age_min``, ``issue_age_max`` or ``omega_age_max``, which only refusals read,
      not a finite number, at NaN bounding nothing and at an infinity bounding nothing or
      its refusal's ``int()`` raising ``OverflowError`` in place of the message, or not a
      whole number; ``sum_assured_min`` or ``sum_assured_max`` not a finite number;
      ``roll_fwd_tol`` or ``val_tol`` not finite, at which the checks would pass every
      residual or fail them all; and ``prem_loading``, ``surr_chg_prem_rate``,
      ``surr_chg_coef``, ``surr_chg_sa_rate``, ``surr_chg_prem_years``,
      ``surr_chg_max_years``, ``acq_cost_ratio``, ``acq_cost_tolerance``,
      ``comm_init_share``, ``comm_cap_rate``, ``loan_limit`` or ``lapse_bonus_spike`` not
      finite, on every point: the 표준해약공제액 and the acquisition cost an infinity of
      which the surrender value's and the acquisition expense's floors would read as 0,
      the first-year commission's cap a NaN or an infinity of which would read as no cap,
      the acquisition check's bound an infinity of which would pass every residual, the
      loan's limit and the bonus-date spike, each read by a whole kind of point alone, and
      the loading, read by no projection;
    * a point the contract does not issue: an issue age below ``issue_age_min``, 15, or
      above ``issue_age_max``, 65; and a sum assured below ``sum_assured_min``, 10,000,000,
      or above ``sum_assured_max``, 1,000,000,000.  ``Data`` refuses a 납입기간 or a unit of
      cover the contract does not write, as it refuses a code outside its set;
    * a mortality table whose terminal age for the point's sex is past ``omega_age_max``,
      115, the last age the compiled model's caches are sized from: a longer table
      would project a frame past them;
    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * on every point alike, a Reference off its domain, each a domain chosen: the
      표준해약공제액's ``surr_chg_prem_years`` or ``surr_chg_max_years`` not a whole number
      of years, 1 or more, an annuity of a fraction of a year or a run-off over one or over
      none, which divides by 0; ``prem_loading``, ``surr_chg_prem_rate``,
      ``surr_chg_sa_rate``, ``acq_cost_ratio``, ``acq_cost_tolerance`` or
      ``comm_cap_rate`` below 0, or ``comm_init_share`` outside 0 to 1, an amount or a
      share of one below nothing; and ``surr_chg_coef``, the 해약공제계수, not a whole
      number, 0 or more.  The three are floats, 20.0, 20.0 and 7.0, which the compiled
      model holds as set, so that a fraction is refused in both engines, where an int would
      be cut as it is set and project on the cut value (JPLIB-SEC-PLAN.md §4, *Settled by
      Term's C step* and *Decided at the review of M12*);
    * a 납입기간 that does not end before cover does, ``12 m`` at or past :func:`end_mth`,
      on which :mod:`~.WholeLife_KR_S` charges premiums for life and never reaches its
      cliff; a loan drawn, or a 감액 made, past cover, which :mod:`~.WholeLife_KR_S`
      projects as none;
    * on a loan point, a ``loan_limit`` outside 0 to 1, a share of the value, a domain
      chosen, a share's range;
    * on a 금리확정형 loan point valued past its draw, a balance carried in,
      :func:`loan_pp_init`, above a won where the draw lent nothing, the payable value at
      the draw's month-end, ``12 (loan_year() - 1)``, being 0 at every account within
      ``check_pol_val_prosp``'s tolerance, ``12 val_tol max(SA, 1)``, of the prospective
      value there, :func:`prosp_val_pp`: that value stands for the account at the draw,
      history no column carries, as the last rule below holds the account carried to it,
      and the payable value rises with the account, so it is read at the tolerance's top.
      Under any cap and any history of the loan rate a draw off a value of 0 lends
      nothing (JPLIB-SEC-PLAN.md §4, *Settled by WholeLife's E step*; M4's review,
      finding 2, after M5's, finding 1, as CI's rework holds it).  The most a draw could
      have lent is not held: the elected share of the value accrued at the loan rate,
      which is not fixed at issue, its history in the balance alone (K14), and no ceiling
      on that history is sourced; nor is any 금리연동형 point's balance held, the account at
      its draw being history no prospective value gives;
    * on a bonus point, a ``lapse_bonus_spike`` outside 0 to 1, a rate added to the
      year's, a domain chosen, a probability's range;
    * a 부활 pipeline in ``reinstate_pipeline_sec.csv`` that does not hold exactly one lag
      for each of the point's last ``min(12, duration_mth)`` policy months on a
      reinstatement point in force, lags 1 to that, and none on any other point: the
      12-month lag is :mod:`~.WholeLife_KR_S`'s, and ``Data`` refuses a lag outside it,
      while a lag missing is this point's to say;
    * on a 금리확정형 point in force, a 계약자적립액, :func:`pol_val_init`, that is not, to
      ``check_pol_val_prosp``'s tolerance, ``12 val_tol max(SA, 1)``, the prospective value
      on the point's basis at :func:`d_base`, ``prosp_val_pp(d_base())``: the account
      accrued at the point's 예정이율 is that value whatever the history, so an account of
      another basis or table edition is refused rather than projected (KRLIB-SEC-PLAN.md
      §6.2, *Decided* 1).

    Every report and check reads this cell first, so no point outside them is projected.
    They are the contract the compiled model's caches are sized from: a cover of at
    most 1,212 months from issue, from ``issue_age_min``, 15, to the terminal age
    ``omega_age_max``, 115, and ``Data.future_horizon_mth``, 120 months, so a frame of
    1,332 months.  A point without a module reads none of its References, and projects
    whatever finite numbers they are, the first rule refusing the rest on every point.  A
    refusal prints a Reference as the compiled model holds it, a rate or an amount as a
    float and an age or a bound as an int, so that the message is the same in both.
    """
    # The References are held alike on every point, before any point's own rule: a value
    # one point would refuse, every point refuses (KRLIB-SEC-PLAN.md §4).
    if not issue_age_min - issue_age_min == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a finite number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max - issue_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a finite number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not omega_age_max - omega_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age_max must be a finite number, "
                         f"not {float(omega_age_max)}")              # noqa: F821
    if not issue_age_min % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a whole number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a whole number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not omega_age_max % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age_max must be a whole number, "
                         f"not {float(omega_age_max)}")              # noqa: F821
    if not sum_assured_min - sum_assured_min == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: sum_assured_min must be a finite number, "
                         f"not {float(sum_assured_min)}")            # noqa: F821
    if not sum_assured_max - sum_assured_max == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: sum_assured_max must be a finite number, "
                         f"not {float(sum_assured_max)}")            # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: roll_fwd_tol must be a finite number, "
                         f"not {float(roll_fwd_tol)}")               # noqa: F821
    if not val_tol - val_tol == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: val_tol must be a finite number, not "
                         f"{float(val_tol)}")                        # noqa: F821
    if not prem_loading - prem_loading == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: prem_loading must be a finite number, "
                         f"not {float(prem_loading)}")               # noqa: F821
    if not surr_chg_prem_rate - surr_chg_prem_rate == 0.0:           # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_prem_rate must be a finite "
                         f"number, not {float(surr_chg_prem_rate)}")  # noqa: F821
    if not surr_chg_coef - surr_chg_coef == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_coef must be a finite number, "
                         f"not {float(surr_chg_coef)}")              # noqa: F821
    if not surr_chg_sa_rate - surr_chg_sa_rate == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_sa_rate must be a finite "
                         f"number, not {float(surr_chg_sa_rate)}")   # noqa: F821
    if not surr_chg_prem_years - surr_chg_prem_years == 0.0:         # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_prem_years must be a finite "
                         f"number, not {float(surr_chg_prem_years)}")  # noqa: F821
    if not surr_chg_max_years - surr_chg_max_years == 0.0:           # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_max_years must be a finite "
                         f"number, not {float(surr_chg_max_years)}")  # noqa: F821
    if not acq_cost_ratio - acq_cost_ratio == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: acq_cost_ratio must be a finite number, "
                         f"not {float(acq_cost_ratio)}")             # noqa: F821
    if not acq_cost_tolerance - acq_cost_tolerance == 0.0:           # noqa: F821
        raise ValueError(f"point_id {point_id()}: acq_cost_tolerance must be a finite "
                         f"number, not {float(acq_cost_tolerance)}")  # noqa: F821
    if not comm_init_share - comm_init_share == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_init_share must be a finite number, "
                         f"not {float(comm_init_share)}")            # noqa: F821
    if not comm_cap_rate - comm_cap_rate == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_cap_rate must be a finite number, "
                         f"not {float(comm_cap_rate)}")              # noqa: F821
    if not loan_limit - loan_limit == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: loan_limit must be a finite number, not "
                         f"{float(loan_limit)}")                     # noqa: F821
    if not lapse_bonus_spike - lapse_bonus_spike == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_bonus_spike must be a finite "
                         f"number, not {float(lapse_bonus_spike)}")  # noqa: F821
    x = age_at_entry()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    if sum_assured() < sum_assured_min or sum_assured() > sum_assured_max:  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the sum assured, {sum_assured()}, is outside "
            f"sum_assured_min to sum_assured_max, {float(sum_assured_min)} to "
            f"{float(sum_assured_max)}")                             # noqa: F821
    if omega_age() > omega_age_max:                                  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: mort_table.csv's terminal age for the point's sex, "
            f"{omega_age()}, is past omega_age_max, {int(omega_age_max)}")  # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id()}: duration_mth {duration_mth_init()} is at or past the "
            f"end of cover, policy month {end_mth()}")
    if not (surr_chg_prem_years >= 1 and surr_chg_prem_years % 1 == 0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_prem_years must be a whole "
                         f"number of years, 1 or more, not "
                         f"{float(surr_chg_prem_years)}")            # noqa: F821
    if not (surr_chg_max_years >= 1 and surr_chg_max_years % 1 == 0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_max_years must be a whole "
                         f"number of years, 1 or more, not "
                         f"{float(surr_chg_max_years)}")             # noqa: F821
    if not prem_loading >= 0.0:                                      # noqa: F821
        raise ValueError(f"point_id {point_id()}: prem_loading must be a number, 0 or "
                         f"more, not {float(prem_loading)}")         # noqa: F821
    if not surr_chg_prem_rate >= 0.0:                                # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_prem_rate must be a number, 0 "
                         f"or more, not {float(surr_chg_prem_rate)}")  # noqa: F821
    if not (surr_chg_coef >= 0.0 and surr_chg_coef % 1 == 0):        # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_coef must be a whole number, 0 "
                         f"or more, not {float(surr_chg_coef)}")     # noqa: F821
    if not surr_chg_sa_rate >= 0.0:                                  # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_sa_rate must be a number, 0 or "
                         f"more, not {float(surr_chg_sa_rate)}")     # noqa: F821
    if not acq_cost_ratio >= 0.0:                                    # noqa: F821
        raise ValueError(f"point_id {point_id()}: acq_cost_ratio must be a number, 0 or "
                         f"more, not {float(acq_cost_ratio)}")       # noqa: F821
    if not acq_cost_tolerance >= 0.0:                                # noqa: F821
        raise ValueError(f"point_id {point_id()}: acq_cost_tolerance must be a number, 0 "
                         f"or more, not {float(acq_cost_tolerance)}")  # noqa: F821
    if not (comm_init_share >= 0.0 and comm_init_share <= 1.0):      # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_init_share must be a number from 0 "
                         f"to 1, not {float(comm_init_share)}")      # noqa: F821
    if not comm_cap_rate >= 0.0:                                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_cap_rate must be a number, 0 or "
                         f"more, not {float(comm_cap_rate)}")        # noqa: F821
    if prem_term() > 0 and prem_period_mths() >= end_mth():
        raise ValueError(
            f"point_id {point_id()}: the premium term, {prem_term()} years, does not end "
            f"before cover does, at policy month {end_mth()}")
    if loan_util() > 0.0 and loan_year() > 0 and 12 * (loan_year() - 1) >= end_mth():
        raise ValueError(
            f"point_id {point_id()}: the loan is drawn at policy month "
            f"{12 * (loan_year() - 1)}, past cover, which ends at policy month "
            f"{end_mth()}")
    if reduce_year() > 0 and 12 * reduce_year() > end_mth():
        raise ValueError(
            f"point_id {point_id()}: the 감액 falls at policy month-end "
            f"{12 * reduce_year()}, past cover, which ends at policy month {end_mth()}")
    if loan_util() > 0.0 and loan_year() > 0:
        if not (loan_limit >= 0.0 and loan_limit <= 1.0):            # noqa: F821
            raise ValueError(f"point_id {point_id()}: loan_limit must be a number from 0 "
                             f"to 1, not {float(loan_limit)}")       # noqa: F821
    draw = 12 * (loan_year() - 1)
    if (loan_util() > 0.0 and loan_year() > 0 and duration_mth_init() > draw
            and not is_linked()):
        tol = max(12.0 * val_tol * max(sum_assured(), 1.0), 0.0)     # noqa: F821
        value = (cv_mult(draw) * max((prosp_val_pp(draw) + tol) * sa_factor(draw)
                                     - surr_chg_pp(draw), 0.0) + bonus_pp(draw))
        if not value > 0.0 and not loan_pp_init() <= 1.0:
            raise ValueError(
                f"point_id {point_id()}: loan_pp_init, {loan_pp_init():.2f}, is carried "
                f"from the draw at policy month-end {draw}, which lent nothing, the "
                f"payable value there being 0")
    if bonus_rate() > 0.0:
        if not (lapse_bonus_spike >= 0.0 and lapse_bonus_spike <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: lapse_bonus_spike must be a number "
                             f"from 0 to 1, not {float(lapse_bonus_spike)}")  # noqa: F821
    lags = 0
    if reinstate_rate() > 0.0:
        lags = min(12, max(duration_mth_init(), 0))
    held = data.reinstate_pipeline_count()[idx]                      # noqa: F821
    last = data.reinstate_pipeline_last()[idx]                       # noqa: F821
    if held != lags or last != lags:
        raise ValueError(
            f"point_id {point_id()}: reinstate_pipeline_sec.csv holds {held} lags, its "
            f"last {last}, where this point holds {lags}: one for each of its last min(12, "
            f"duration_mth) policy months on a reinstatement point in force, and none on "
            f"any other")
    if duration_mth_init() > 0 and not is_linked():
        want = prosp_val_pp(d_base())
        tol = 12.0 * val_tol * max(sum_assured(), 1.0)               # noqa: F821
        if not abs(pol_val_init() - want) <= tol:
            raise ValueError(
                f"point_id {point_id()}: pol_val_init, {pol_val_init()}, is not the "
                f"account the point's basis gives at month-end {d_base()}, {want}, to "
                f"{tol}, 12 val_tol max(sum_assured, 1)")
    return n


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the **paying** policies in force then,
    before any month-0 event, the 부활 at the start of month 0 among them:
    :mod:`~.WholeLife_KR_S`'s paying strand entering month ``d``, ``pols_pay_exp(d - 1)
    (1 - q^m(d - 1)) (1 - w^m(d - 1))``, the first term of its ``pols_if_pay(d)`` before it
    adds ``pols_reinstate(d)``; the waived strand is its own column,
    :func:`pols_waived_init`, and the lapses still to return are the pipeline's,
    :func:`pols_lapse_init` (KRLIB-SEC-PLAN.md §6.2, after JPLIB-SEC-PLAN.md §6.2,
    *Record — M15*).  Any other point counts the policies it issues.  Either way the count
    enters the projection once: through :func:`pols_if_init` for the first, as
    :func:`pols_new_biz` in the issue month for the second.  It is the one weight on every
    flow from the paying policies; every other opening-state column is a balance, a rate
    or a count of its own.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 15 for the anchor cell in force in its second
    policy year, 0 for a point issued at the valuation date, and -13 for one to be issued
    13 months after it, which ``Data`` admits up to ``future_horizon_mth`` months ahead.  It
    is read as ``basiclife.BasicTerm_SE`` reads it, and is the one fact the policy clock
    takes from the model point.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """Completed policy months at the start of month t, the **policy** clock.

    ``duration_mth_init() + t``: ``t`` counts months from the valuation date and
    ``duration_mth(t)`` months from issue, and the two move together.  A closed form, where
    ``basiclife.BasicTerm_SE`` adds one a month by recursion: the same numbers, without a
    call chain as long as the frame.  Negative before issue.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued
    ``k`` months later.  It is the base of every recursion of ``t``: the two strands open
    there, from the opening state, and none reads a month before it.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover: issued, and not past the terminal year.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from the month cover has
    ended, ``t = proj_len()``.  Outside cover every flow is zero, and no count cell
    evaluates a rate there: no table is read at a policy year or an attained age the policy
    does not have.
    """
    return 0 <= duration_mth(t) < end_mth()


def d_base():
    """The month-end the values open at: ``max(duration_mth_init(), 0)``.

    The policy month-end at the valuation date on a point in force, ``d = duration_mth``,
    and issue, ``d = 0``, on a point issued at or after the valuation date.  The account
    and the loan, chains of the month-end, open there from the balances the point carries,
    :func:`pol_val_init` and :func:`loan_pp_init`, which are 0 at issue, as
    :mod:`~.WholeLife_KR_S`'s are; the checks of the month-end run from it.  A month-end
    before it is history the point does not carry.
    """
    return max(duration_mth_init(), 0)


def pols_waived_init():
    """The 납입면제 strand at the valuation instant: the policies whose premium is waived.

    :mod:`~.WholeLife_KR_S`'s ``pols_waived(d)``, read from the model point, counted as
    the policies are, as ``policy_count`` counts the paying ones: a second count beside it,
    as a stock in payment is (KRLIB-SEC-PLAN.md §9 item 13), never a share of it, so that a
    point whose payers have all left still carries it.  It pays no premium, is paid every
    benefit and takes the paying strand's decrements, and from 납입완료 on it stays in
    force, paying nothing as every policy pays nothing.  :mod:`~.WholeLife_KR_S` reads no
    share of the issued cohort anywhere, so no cohort share is carried.  ``Data`` holds it
    a number, 0 or more, and 0 on a point not yet in force and where ``waiver_rate`` is 0,
    no policy ever entering the strand.
    """
    return float(data.pols_waived_init()[idx])                       # noqa: F821


def loan_pp_init():
    """L at the valuation instant: the 보험계약대출 balance at month-end :func:`d_base`.

    :mod:`~.WholeLife_KR_S`'s ``loan_pp(d)``, the balance opening month 0, before any draw
    made then, read from the model point: the balance every benefit of month 0 is settled
    net of.  One instant suffices, the benefits of each month being netted off its own
    opening balance.  History: compounded since the draw at the loan rate of the months it
    ran, ``acc_int_rate() + loan_spread()`` then, which a 가산금리 revised since, or on a
    금리연동형 point a declared rate revised since, would not rebuild (K14) [S11] [S12].
    ``Data`` holds it a number, 0 or more, and 0 on a point not yet in force, on a point
    with no loan or whose draw falls at or after the valuation month, which is then month
    0's event or a later one, and on a 무해지 point whose draw fell inside 납입기간, there
    having been no value to lend against; and :func:`proj_len` holds a 금리확정형 point's
    to a won where its draw lent nothing, the payable value at the draw's month-end being
    0 (M4's review, finding 2).  The most a draw could have lent is held on no point, the
    loan rate of the months the balance ran being history, and a 금리연동형 point's account
    at its draw too.
    """
    return float(data.loan_pp_init()[idx])                           # noqa: F821


def pol_val_init():
    """V at the valuation instant: the 계약자적립액 at month-end :func:`d_base`, before any
    감액, on the issue 보험가입금액.

    :mod:`~.WholeLife_KR_S`'s ``pol_val_base_pp(d)``, read from the model point:
    :func:`sa_factor` applies any 감액 to it in both models, so an extract holding the
    reduced account divides by ``1 - reduce_frac`` after the 감액 anniversary.  On a
    금리연동형 point it is history, accrued at each month's declared 공시이율 floored at the
    최저보증이율, a path :mod:`~.WholeLife_KR_S` flattens into one column, and of either sign,
    as :mod:`~.WholeLife_KR_S` reaches a negative account by design at a declared rate near
    the floor.  On a 금리확정형 point it is the account accrued at the point's own
    예정이율, which :func:`proj_len` holds to the prospective value on the point's basis at
    ``check_pol_val_prosp``'s tolerance (KRLIB-SEC-PLAN.md §6.2, *Decided* 1).  ``Data``
    holds it a finite number, and 0 on a point not yet in force.
    """
    return float(data.pol_val_init()[idx])                           # noqa: F821


def pols_lapse_init(lag):
    """The 부활 pipeline at the valuation instant: the lapses of the policy month ``lag``
    months before the valuation date.

    :mod:`~.WholeLife_KR_S`'s ``pols_lapse(d - lag)``, both strands' lapses, every one of
    which returns to the paying strand if reinstated, counted as the policies are, as
    ``policy_count`` counts them, and measured before month ``d``'s 부활, the lapses of
    ``d - 12`` among them (KRLIB-SEC-PLAN.md §6.2, *Decided* 5, after JPLIB-SEC-PLAN.md
    §6.2's IncomeTerm).  A share, ``reinstate_rate()``, of lag ``lag`` returns at the start
    of month ``t = 12 - lag``, lag 12 being month 0's 부활: at the instant they are the
    lapses themselves, nothing having decremented them, and the rate applies when they
    return, a future event.  Not a ratio to the count in force, so a point that counts no
    policy in force at the valuation instant still carries the lapses it may yet take back.
    History, read from the companion ``reinstate_pipeline_sec.csv``, keyed ``(point_id,
    lag)``, on a reinstatement point in force alone, ``lag`` 1 to ``min(12,
    duration_mth_init())``, the 12 :mod:`~.WholeLife_KR_S`'s literal lag.

    Read after :func:`proj_len`, which refuses a point whose pipeline does not hold exactly
    the lags it reads, naming it; then a lag below 1 or past the point's last,
    ``Data.reinstate_pipeline_last``, is refused, naming the point and the lag, where a
    ``.loc`` would raise pandas' ``KeyError``.
    """
    proj_len()
    if lag < 1 or lag > data.reinstate_pipeline_last()[idx]:         # noqa: F821
        raise ValueError(f"point_id {point_id()}: reinstate_pipeline_sec.csv holds no lag "
                         f"{lag}")
    return float(data.reinstate_pipeline_init()[idx, lag])           # noqa: F821


def pols_on_books():
    """The lives on the books at the valuation instant, every count the checks carry.

    ``policy_count()``, the paying policies or the count issued, plus the waived strand,
    :func:`pols_waived_init`, plus the lapses the 부활 pipeline holds,
    :func:`pols_lapse_init` over its lags, each of which may come back into the count.  The
    count checks' residuals and the cash flow statement's round on that many lives, so
    their tolerances scale by it, at one life or fewer :mod:`~.WholeLife_KR_S`'s
    (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4
    and Term's pool*: a tolerance scaled by a count counts every count its residual's terms
    carry).  On a new-business twin it is the count issued, 1.0, and the tolerances are
    :mod:`~.WholeLife_KR_S`'s.
    """
    held = 0.0
    for lag in range(1, data.reinstate_pipeline_count()[idx] + 1):  # noqa: F821
        held = held + pols_lapse_init(lag)
    return policy_count() + pols_waived_init() + held


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.  New business enters the paying strand.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def policy_year(t):
    """y(t): the contractual policy year containing month t, ``duration_mth(t) // 12 + 1``.

    The **1-based** contractual label on the policy clock.  It is what the 납입기간, the
    lapse vector, :func:`loan_year` and :func:`reduce_year` are written in.  It is 0 or less
    before issue, where nothing reads a table by it.
    """
    return duration_mth(t) // 12 + 1


def age(t):
    """x + floor(d / 12): the attained **보험나이** in month t, ``d = duration_mth(t)``.

    보험나이 increments on the **계약해당일** and not on the birthday [REG-R25 제21조], so it
    steps on the policy clock, twelve policy months apart, wherever the valuation date
    falls: ``age(0)`` is the attained age at the valuation date.  Level through the twelve
    months of a policy year.
    """
    return age_at_entry() + duration_mth(t) // 12


def mort_rate_at_age(y):
    """The shipped table's 적용위험률 at attained 보험나이 y, before ``mort_be_factor``.

    A **[std]** construction anchored on the two disclosed carrier grids [S2] [S8] and
    calibrated to an insured 65세 기대여명 [REG-R38] [REG-R33]; **not** the 제10회
    경험생명표, which is not published.  This is the rate the contractual account
    construction uses, unadjusted.  ``Data.mort_age_first`` and ``Data.mort_age_last``
    check the table first, and an age outside them is refused, naming the point and the
    age, where :mod:`~.WholeLife_KR_S`'s lookup raised ``KeyError`` naming neither: the
    array, ``Data.mort_table_array``, is read at the sex's row and the age less the
    table's first, so an age below the first would read it at a negative index, which
    numpy and a compiled memoryview both read from the other end.  One of the array's two
    readers, with :func:`annuity_due_20yr`, which reads ages a Reference decides.
    """
    first = data.mort_age_first()                                    # noqa: F821
    if y < first or y > data.mort_age_last():                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {y}")
    return float(data.mort_table_array()[sex_code(), y - first])     # noqa: F821


def mort_rate_base(t):
    """The table mortality rate in month t, at attained 보험나이 ``age(t)``.

    0 outside cover, where ``age(t)`` is not an age the policy reaches in force: on a point
    issued after the valuation date, :mod:`~.WholeLife_KR_S`'s lookup raised ``KeyError``
    at an attained age below the table's first.
    """
    if not is_active(t):
        return 0.0
    return mort_rate_at_age(age(t))


def mort_rate(t):
    """q(t): the **annual** mortality decrement applied in month t.

    The table rate times :func:`mort_be_factor`, capped at 1 with the bound second, ``min(q,
    1.0)``, so that a missing input, a NaN, stays NaN where ``min(1.0, q)`` would read it as
    certain death: :mod:`~.WholeLife_KR_S`'s cap since M0, and no departure.  At the table's
    terminal age the rate is held at 1 whatever the factor is: ``omega_age`` is the horizon
    of the table, not an experience assumption.  **No separate disability decrement**:
    the disability trigger waives the premium and continues the contract.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    if age(t) >= omega_age():
        return 1.0
    return min(mort_rate_base(t) * mort_be_factor(), 1.0)


def mort_rate_mth(t):
    """q^m(t): the mortality decrement actually applied in month t.

    ``1 - (1 - q(t))^(1/12)`` **[std]**, the uniform-force conversion of the annual rate of
    the policy year month ``t`` falls in, as :mod:`~.WholeLife_KR_S` converts it.  **At a
    rate of 1 the conversion does not apply**: the certain death is spread uniformly over
    the twelve months of the policy year, ``1 / (12 - j)`` in its ``j``-th month,
    ``j = duration_mth(t) mod 12`` on the policy clock, so that the last month's rate is 1
    and nobody survives the year **[std]**.  0 outside cover.
    """
    q = mort_rate(t)
    if q >= 1.0:
        return 1.0 / (12 - duration_mth(t) % 12)
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def mort_rate_mth_at(u):
    """The **table** monthly rate in policy month u from issue, before ``mort_be_factor``.

    The contractual basis the 계약자적립액 and the net premium run on, converted to the
    grid's own step by the same rule :func:`mort_rate_mth` uses, the uniform spread at the
    terminal age included.  Keyed by the policy month, as in :mod:`~.WholeLife_KR_S`,
    because the account is a schedule of the contract, on the policy clock wherever the
    valuation date falls.
    """
    q = mort_rate_at_age(age_at_entry() + u // 12)
    if q >= 1.0:
        return 1.0 / (12 - u % 12)
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def acc_int_rate_mth():
    """j_acc = (1 + i_acc)^(1/12) - 1: the rate the account accrues at, per month.

    The 연복리 equivalent, so twelve months of accrual compound to the year's rate exactly;
    a **[std]** reading of 감독규정 제7-66조제1항제4호, whose formulas did not extract
    [REG-R19].
    """
    return (1.0 + acc_int_rate()) ** (1.0 / 12.0) - 1.0


def prem_int_rate_mth():
    """j = (1 + i)^(1/12) - 1: the point's 예정이율 per month, for the monthly equivalence."""
    return (1.0 + prem_int_rate()) ** (1.0 / 12.0) - 1.0


def disc_factor():
    """v = 1 / (1 + i_acc): the annual discount factor the account accrues on.

    A reporting cell, which no formula reads.
    """
    return 1.0 / (1.0 + acc_int_rate())


def disc_factor_prem():
    """v = 1 / (1 + i): the discount factor of the pricing basis, the point's 예정이율.

    2.50% on every generated row **[std]**, the centre of the 2.25%-2.75% band read from
    six carrier documents [S1] [S2] [S5] [S6] [S7] [S8] and equal to the 2026
    평균공시이율 [REG-R48]; a contract of another vintage carries its own (:func:`prem_int_rate`).
    """
    return 1.0 / (1.0 + prem_int_rate())


def epv_death(y):
    """A(y): the EPV at attained age y of 1 payable at the end of the year of death.

    On the point's 예정이율 and the shipped table, unadjusted by ``mort_be_factor``:
    ``A(y) = v [q(y) + (1 - q(y)) A(y + 1)]`` with ``A(omega + 1) = 0``.  Computed as one
    loop in this cell, from ``omega`` down to ``y``, :mod:`~.WholeLife_KR_S`'s products in
    its order, so the same floats, where :mod:`~.WholeLife_KR_S` recursed through ``A(y +
    1)``: a chain as deep as the ages to ``omega`` under the first value read
    (KRLIB-SEC-PLAN.md §6.2, *Decided* 7; R2).
    """
    if y > omega_age():
        return 0.0
    value = 0.0
    for a in range(omega_age(), y - 1, -1):
        q = mort_rate_at_age(a)
        value = disc_factor_prem() * (q + (1.0 - q) * value)
    return value


def annuity_due(y):
    """a-due(y, x + m - y): the annuity-due of 1 per year at age y to the end of the
    납입기간, on the pricing rate.

    :mod:`~.WholeLife_KR_S`'s ``a-due(y, n) = 1 + v p(y) a(y + 1, n - 1)``, zero for ``n <=
    0``, measured in years of premium, on the band its 연납순보험료 reads,
    :func:`prem_net_level_pp`, ``n = m`` at the issue age and one year fewer at each age
    after it, ``y + n = x + m``.  :mod:`~.WholeLife_KR_S`'s cell held two such bands, this
    one and the 20년납 footing's of :func:`prem_net_20yr_pp`, which coincide only at ``m =
    20``; a cell of two parameters would compile to a cache by every age and every term,
    so each band is a cell of the age, its term formed from it (USLIB-SEC-PLAN.md R15;
    KRLIB-SEC-PLAN.md §6.2, *C*), the other :func:`annuity_due_20yr`.  One loop in this
    cell, from the last year inward, :mod:`~.WholeLife_KR_S`'s products in its order, as
    :func:`epv_death` is.
    """
    n = age_at_entry() + prem_period() - y
    if n <= 0:
        return 0.0
    value = 0.0
    for k in range(n - 1, -1, -1):
        value = 1.0 + disc_factor_prem() * (1.0 - mort_rate_at_age(y + k)) * value
    return value


def annuity_due_20yr(y):
    """a-due(y, x + 20 - y): the annuity-due of 1 per year at age y to the end of the
    20년납 footing, on the pricing rate.

    :mod:`~.WholeLife_KR_S`'s ``a-due(y, n)`` on the band its 20년납 연납순보험료 reads,
    :func:`prem_net_20yr_pp`, ``n = surr_chg_prem_years`` at the issue age, 20 as shipped,
    and one year fewer at each age after it (:func:`annuity_due`, which holds the other
    band).  ``surr_chg_prem_years`` is a float Reference, so that the compiled model holds
    a fraction as set, which :func:`proj_len` refuses; the loop counts its years up to it,
    no ``int`` of the double kept.

    The term is a Reference's, which the contract does not bound, so the ages it reads,
    to ``x + surr_chg_prem_years - 1``, need not lie inside :func:`mort_rate_at_age`'s
    cache, which ``spec_sec.py`` sizes from the contract to the terminal age: a lookup an
    input keys reads its table, not a cache (JPLIB-SEC-PLAN.md §4, *Settled by Term's C
    step*).  So the loop reads ``Data.mort_table_array`` itself, the array's second reader,
    and refuses, before it reads, the first age outside the table that
    :mod:`~.WholeLife_KR_S`'s recursion reads, ascending from ``y``, naming the point and
    the age in :func:`mort_rate_at_age`'s words; the same rates, read in the same order,
    the same float.  One loop in this cell, from the last year inward,
    :mod:`~.WholeLife_KR_S`'s products in its order.
    """
    years = 0
    while years < surr_chg_prem_years:                               # noqa: F821
        years = years + 1
    n = age_at_entry() + years - y
    if n <= 0:
        return 0.0
    s = sex_code()
    first = data.mort_age_first()                                    # noqa: F821
    last = data.mort_age_last()                                      # noqa: F821
    if y < first:
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {y}")
    if y + n - 1 > last:
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {last + 1}")
    value = 0.0
    for k in range(n - 1, -1, -1):
        q = float(data.mort_table_array()[s, y + k - first])         # noqa: F821
        value = 1.0 + disc_factor_prem() * (1.0 - q) * value
    return value


def epv_death_mth(u):
    """A^m(u): the EPV at policy month u of 1 payable at the end of the month of death.

    On the point's 예정이율 and the shipped table, unadjusted by ``mort_be_factor``,
    walking the monthly grid to the end of cover: ``A(u) = v_m [q^m(u) + (1 - q^m(u))
    A(u + 1)]`` with ``A(end_mth()) = 0``.  One loop in this cell, from the last covered
    month down to ``u``, :mod:`~.WholeLife_KR_S`'s products in its order, so the same
    floats, where :mod:`~.WholeLife_KR_S` recursed through ``A(u + 1)``: a chain of 1,213
    calls cold under the account's first month, which the loop takes off the stack
    (KRLIB-SEC-PLAN.md §6.2, *Decided* 7).  Each month's rate is :func:`mort_rate_mth_at`'s,
    formed in the loop as that cell forms it, from the table's annual rate at the month's
    attained age, :func:`mort_rate_at_age`, the same float, once a policy year, the loop
    running over the years and, within each, its months: so modelx records one dependency
    a year, not one a month, which over every month-end :func:`prosp_val_pp` asks would
    hold the square of the frame's months in memory, and the loop calls one cell a year.
    Keyed by the policy month, which the valuation date does not move.
    """
    if u >= end_mth():
        return 0.0
    v = 1.0 / (1.0 + prem_int_rate_mth())
    x = age_at_entry()
    value = 0.0
    for k in range(end_mth() // 12 - 1, u // 12 - 1, -1):
        q = mort_rate_at_age(x + k)
        m = 1.0 - (1.0 - q) ** (1.0 / 12.0)
        for j in range(11, -1, -1):
            if 12 * k + j >= u:
                qm = 1.0 / (12 - j) if q >= 1.0 else m
                value = v * (qm + (1.0 - qm) * value)
    return value


def annuity_due_mth(u):
    """a-due^m(u, 12m - u): the annuity-due of 1 per month from policy month u to the end
    of the 납입기간, at the pricing rate.

    :mod:`~.WholeLife_KR_S`'s ``a-due^m(u, n) = 1 + v_m p^m(u) a(u + 1, n - 1)``, zero for
    ``n <= 0`` and from the end of cover on, measured in months of premium, so that ``SA
    A^m(0) / a^m(0, 12m)`` is the 월납순보험료, on the one band :mod:`~.WholeLife_KR_S` asks it
    along, ``n = 12m`` at issue and one month fewer at each month after it, ``u + n = 12m``:
    a cell of two parameters would compile to a cache by every month and every term, so
    it is keyed by the month alone, its term formed from it (USLIB-SEC-PLAN.md R15;
    KRLIB-SEC-PLAN.md §6.2, *C*).  One loop in this cell, from the last month inward,
    :mod:`~.WholeLife_KR_S`'s products in its order, each month's rate formed from the
    table's annual rate as :func:`epv_death_mth` forms it.
    """
    n = prem_period_mths() - u
    if n <= 0 or u >= end_mth():
        return 0.0
    v = 1.0 / (1.0 + prem_int_rate_mth())
    x = age_at_entry()
    top = min(u + n, end_mth()) - 1
    value = 0.0
    for k in range(top // 12, u // 12 - 1, -1):
        q = mort_rate_at_age(x + k)
        m = 1.0 - (1.0 - q) ** (1.0 / 12.0)
        for j in range(11, -1, -1):
            if u <= 12 * k + j <= top:
                qm = 1.0 / (12 - j) if q >= 1.0 else m
                value = 1.0 + v * (1.0 - qm) * value
    return value


def epv_death_acc_mth(u):
    """A^m(u) on the **accrual** rate — :func:`epv_death_mth` on i_acc, one loop.

    Identical to :func:`epv_death_mth` on a 금리확정형 contract, where the two rates
    coincide.  It exists so that :func:`prosp_val_pp` can state the prospective form of the
    account on the rate the account actually accrues at.  Each month's rate is formed from
    the table's annual rate as :func:`epv_death_mth` forms it.
    """
    if u >= end_mth():
        return 0.0
    v = 1.0 / (1.0 + acc_int_rate_mth())
    x = age_at_entry()
    value = 0.0
    for k in range(end_mth() // 12 - 1, u // 12 - 1, -1):
        q = mort_rate_at_age(x + k)
        m = 1.0 - (1.0 - q) ** (1.0 / 12.0)
        for j in range(11, -1, -1):
            if 12 * k + j >= u:
                qm = 1.0 / (12 - j) if q >= 1.0 else m
                value = v * (qm + (1.0 - qm) * value)
    return value


def annuity_due_acc_mth(u):
    """a-due^m(u, 12m - u) on the **accrual** rate; see :func:`epv_death_acc_mth`.

    :mod:`~.WholeLife_KR_S`'s ``a-due^m(u, n)`` on the accrual rate, on the one band
    :func:`prosp_val_pp` asks it along, ``n = max(12m - u, 0)``, keyed by the month alone,
    as :func:`annuity_due_mth` is (R15): 0 from 납입완료 on, where no premium remains.  One
    loop in this cell, each month's rate formed from the table's annual rate as
    :func:`epv_death_mth` forms it.
    """
    n = max(prem_period_mths() - u, 0)
    if n <= 0 or u >= end_mth():
        return 0.0
    v = 1.0 / (1.0 + acc_int_rate_mth())
    x = age_at_entry()
    top = min(u + n, end_mth()) - 1
    value = 0.0
    for k in range(top // 12, u // 12 - 1, -1):
        q = mort_rate_at_age(x + k)
        m = 1.0 - (1.0 - q) ** (1.0 / 12.0)
        for j in range(11, -1, -1):
            if u <= 12 * k + j <= top:
                qm = 1.0 / (12 - j) if q >= 1.0 else m
                value = 1.0 + v * (1.0 - qm) * value
    return value


def prem_net_level_pp():
    """P: the 연납순보험료, fixed at issue by equivalence over the 납입기간.

    ``P a-due(x, m) = SA A(x)`` on the point's 예정이율 and the shipped 적용위험률.  It is
    **net level**, so the acquisition cost is not Zillmerised into the account but deducted
    from it; it runs on the **표준형** net premium; and the account it feeds is bounded
    below by nothing, the 해약환급금 being floored at zero rather than going negative
    [REG-R19 제7-66조제1항제1호].  A schedule fixed at issue on the point's basis, the same at
    every valuation date.
    """
    return sum_assured() * epv_death(age_at_entry()) / annuity_due(age_at_entry())


def prem_net_level_mth_pp():
    """P^m: the 월납순보험료, fixed at issue by equivalence over the 납입기간 in months.

    ``P^m a-due^m(0, 12m) = SA A^m(0)`` on the point's 예정이율 and the shipped 적용위험률,
    both converted to the projection's own step.  The premium the 계약자적립액 recursion
    consumes, and **not** :func:`prem_net_level_pp` divided by twelve.  Fixed at issue, on
    the point's basis, whatever the valuation date.
    """
    return sum_assured() * epv_death_mth(0) / annuity_due_mth(0)


def prem_net_20yr_pp():
    """P20: the 연납순보험료 recomputed on a **20년납** footing, for 별표 14.

    별표 14 주3 recomputes the 연납순보험료 that enters the 표준해약공제액 on a **20년납**
    basis where the 보험기간 is 20 years or more, which for a 종신 contract it always is
    [REG-R20]: ``surr_chg_prem_years``, which :func:`proj_len` holds to a whole number of
    years, 1 or more.
    """
    return sum_assured() * epv_death(age_at_entry()) / annuity_due_20yr(age_at_entry())


def prem_gross_calc_pp():
    """G on the model's own **[std]** loading rule, for comparison with :func:`premium_pp`.

    ``prem_loading x P x prem_susp_ratio()``, calibrated once so that the 표준형 anchor cell
    reproduces the published 12 x ₩257,050 [S4].  A reporting cell, which no other formula
    reads.  **No expense basis is behind the loading** [S2] [S5] [S8] [REG-R2].
    """
    return prem_loading * prem_net_level_pp() * prem_susp_ratio()    # noqa: F821


def surr_chg_cap_pp():
    """표준해약공제액: the statutory cap on the surrender charge, from 별표 14.

    ``연납순보험료 x 5% x 해약공제계수 + 보험가입금액 x 10/1000``, the 해약공제계수 of a
    보장성보험 the **보험기간 capped at 20 years** and the 연납순보험료 recomputed on a 20년납
    footing [REG-R20]: one year's net premium plus one per cent of the sum assured.  A
    schedule fixed at issue, on the point's basis.  The FSC states the same cap as
    「보장성보험 월 보험료의 13배 수준」 [REG-R29].
    """
    return (surr_chg_prem_rate * surr_chg_coef * prem_net_20yr_pp()  # noqa: F821
            + surr_chg_sa_rate * sum_assured())                      # noqa: F821


def surr_chg_period():
    """n_sc: the 해약공제기간 = min(m, 7) years [REG-R19].

    감독규정 제7-66조제1항제2호 caps the 해약공제기간 at seven years: on the anchor's 20년납
    contract the charge is fully amortised by duration 7, thirteen years before the cliff.
    ``surr_chg_max_years``, which :func:`proj_len` holds to a whole number of years, 1 or
    more, is a float Reference, 7.0, so that the compiled model holds a fraction as set,
    which :func:`proj_len` refuses, where an int would be cut as it is set: the cell counts
    the years up to it and to the 납입기간, :mod:`~.WholeLife_KR_S`'s ``min`` of the two as
    the int it returns on every point, no ``int`` of the double kept.
    """
    m = prem_period()
    years = 0
    while years < m and years < surr_chg_max_years:                  # noqa: F821
        years = years + 1
    return years


def surr_chg_period_mths():
    """12 n_sc: the 해약공제기간 in **months**, the unit :func:`surr_chg_pp` runs off."""
    return 12 * surr_chg_period()


def surr_chg_pp(d):
    """SC(d): the 해약공제액 embedded in the surrender value at policy month-end d.

    ``표준해약공제액 x max(1 - d / n_sc, 0)`` **[std]**, a straight-line run-off of the
    unrecovered 계약체결비용 [S5 제2조], scaled with any 감액.  A closed form of the
    month-end, so it needs no column on a point in force.  The floor is written with its
    value first, so that a NaN would reach the checks (KRLIB-SEC-PLAN.md §4, after
    JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*); no number moves.
    """
    return (surr_chg_cap_pp() * max(1.0 - d / surr_chg_period_mths(), 0.0)
            * sa_factor(d))


def acq_cost_pp():
    """계약체결비용: the acquisition cost incurred at issue, per policy issued **[std]**.

    Set at the **표준해약공제액 exactly**, which makes :func:`surr_chg_pp` literally the
    unamortised balance of it; within the **1.4 x** tolerance under which a whole-life
    보장성보험 need not publish a 계약체결비용지수 [REG-R22] [REG-R37].  Charged on new business
    alone, through :func:`pols_new_biz`.
    """
    return acq_cost_ratio * surr_chg_cap_pp()                        # noqa: F821


def comm_init_pp():
    """The first-year distributor remuneration per policy issued **[std]**.

    A share of :func:`acq_cost_pp`, capped by 감독규정 제4-32조제5항 at the **first year's
    expected premium** [REG-R22] [REG-R29], the cap's bound second.  :func:`proj_len`
    refuses a ``comm_cap_rate`` that is not a finite number, which the cap would read as
    no cap, and a ``comm_init_share`` not a finite number, an infinity of which it would
    absorb.  Charged on new business alone, through :func:`pols_new_biz`, and never clawed
    back, so a point in force needs no record of what it paid.
    """
    return min(comm_init_share * acq_cost_pp(),                      # noqa: F821
               comm_cap_rate * premium_pp())                         # noqa: F821


def sa_factor(d):
    """The proportion of the issue 보험가입금액 in force at policy month-end d, **before**
    any 감액 made there.

    1 up to and including the 감액 anniversary ``d = 12 reduce_year()`` — the reduction is
    paid at that instant on the unreduced value — and ``1 - reduce_frac()`` after it.  A
    closed form of the month-end, on the policy clock, so a point valued after its 감액
    reads the reduced factor with no column of its own.
    """
    if reduce_year() <= 0 or d <= 12 * reduce_year():
        return 1.0
    return 1.0 - reduce_frac()


def sum_assured_at(t):
    """The 사망보험금 in force in month t: ``SA`` scaled by any 감액.

    Read at the month-end that closes the month, ``d = duration_mth(t) + 1`` on the policy
    clock: a 감액 made at the start of month t has already cut the benefit its deaths are
    paid.  0 outside cover, where the policy has no month-end to read.
    """
    if not is_active(t):
        return 0.0
    return sum_assured() * sa_factor(duration_mth(t) + 1)


def premium_mth_pp():
    """G^m: the level **monthly** 영업보험료 per policy, the month's actual premium income.

    ``premium_pp() / 12``, which on model point 2 recovers the published ₩257,050 a month
    exactly [S4].
    """
    return premium_pp() / 12.0


def premium_at_pp(t):
    """The annual 영업보험료 in force in month t, scaled by any 감액; a reporting figure.

    Read at ``d = duration_mth(t) + 1``, as :func:`sum_assured_at` is; 0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return premium_pp() * sa_factor(duration_mth(t) + 1)


def premium_mth_at_pp(t):
    """The **monthly** 영업보험료 due at the start of month t, scaled by any 감액.

    The premium the contract actually collects in the month, read at ``d = duration_mth(t)
    + 1``, and the one :func:`premiums` is built from; 0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return premium_mth_pp() * sa_factor(duration_mth(t) + 1)


def pol_val_base_pp(d):
    """V(d): the 계약자적립액 at policy month-end d on the **issue** sum assured.

    A value **at a point in time**, so its index is the policy month-end ``d``.  The
    classical net level recursion, solved forward on the **monthly** grid from
    :func:`d_base`, the month-end of the valuation date, where it is the account the point
    carries, :func:`pol_val_init`, 0 at issue as :mod:`~.WholeLife_KR_S`'s ``V(0)`` is::

        V(d) (1 - q^m) = ( V(d-1) + P^m 1{d <= 12m} ) (1 + j_acc) - q^m SA

    with ``q^m = q^m(d - 1)`` the table's rate of the policy month just ended and ``j_acc``
    the monthly accrual rate, the point's.  ``V`` is defined as zero from ``d = end_mth()``:
    in the last month the rate is 1 and the recursion degenerates.  One cell a month, back
    to :func:`d_base` and no further: a month-end before it is history the point does not
    carry, which no formula reads, and which raises.  **[std]** reading of 감독규정
    제7-65조제1항 and 제7-66조제1항제4호 [REG-R18] [REG-R19].
    """
    if d >= end_mth():
        return 0.0
    if d == d_base():
        return pol_val_init()
    if d < d_base():
        raise ValueError("pol_val_base_pp is history before the valuation date")
    q = mort_rate_mth_at(d - 1)
    prem = prem_net_level_mth_pp() if d <= prem_period_mths() else 0.0
    return (((pol_val_base_pp(d - 1) + prem) * (1.0 + acc_int_rate_mth())
             - q * sum_assured()) / (1.0 - q))


def pol_val_pp(d):
    """V(d): the 계약자적립액 actually held at policy month-end d, any 감액 applied.

    :func:`pol_val_base_pp` scaled by :func:`sa_factor`.  A **contractual** quantity and
    not a 책임준비금 [S2] [S8]; what it produces is :func:`cv_std_pp`.
    """
    return pol_val_base_pp(d) * sa_factor(d)


def prosp_val_pp(d):
    """The same account at policy month-end d, prospectively: ``SA A(x+d) - P a-due(x+d,
    m-d)`` on i_acc.

    Equal to :func:`pol_val_base_pp` at every month-end **when the accrual rate is the
    pricing rate**, which :func:`check_pol_val_prosp` asserts and :func:`proj_len` holds the
    account a 금리확정형 point carries to.  On a 금리연동형 contract the account is
    path-dependent, and this cells is a diagnostic.
    """
    return (sum_assured() * epv_death_acc_mth(d)
            - prem_net_level_mth_pp() * annuity_due_acc_mth(d))


def cv_std_pp(d):
    """W(d): the **표준형** twin's 해약환급금 at policy month-end d.

    ``max(V(d) - SC(d), 0)``.  The identity 해약환급금 = 적립금 − 해약공제액 is sourced and
    the floor is regulatory: 감독규정 제7-66조제1항제1호 says a negative difference
    「이를 영(零)으로 처리한다」 [S2] [S8] [REG-R19].  This is the quantity the suppression
    multiplies.  The floor is written with its value first, so that a NaN account reaches
    the checks, where :mod:`~.WholeLife_KR_S`'s ``max(0.0, x)`` reads it as 0; no number
    moves (KRLIB-SEC-PLAN.md §6.2).
    """
    return max(pol_val_pp(d) - surr_chg_pp(d), 0.0)


def cv_mult(d):
    """The multiplier applying to :func:`cv_std_pp` at policy month-end d: ``k``, then 1.

    ``k`` for ``d < 12m`` and 1 from ``d = 12m``, a **step**; always ``k`` on a 전기납
    contract.  A closed form of the month-end, on the policy clock.
    """
    if prem_term() == 0:
        return cv_floor_ratio()
    return cv_floor_ratio() if d < prem_period_mths() else 1.0


def cum_prem_pp(d):
    """cumprem(d): 영업보험료 due per policy by policy month-end d, from issue.

    The premium of each policy month ``0 .. d - 1`` inside the 납입기간, any 감액 applied,
    added from issue in :mod:`~.WholeLife_KR_S`'s order, so the same float: a schedule fixed
    at issue, waived months counting as paid, S's deemed-paid rule, so a point in force
    needs no column for it.  One loop in this cell, where :mod:`~.WholeLife_KR_S` recursed
    through ``cumprem(d - 1)`` back to issue, a chain the valuation date does not shorten
    (KRLIB-SEC-PLAN.md §6.2; R2).  The month closing at ``k`` pays
    :mod:`~.WholeLife_KR_S`'s ``premium_mth_pp() sa_factor(k)``, which takes two values,
    before the 감액 anniversary ``12 reduce_year()`` and after it, each read once here, the
    same floats, so that modelx records two dependencies a month-end, not one a month.  The
    second is read only where a premium falls after the 감액, so no month-end past the
    frame's last, ``end_mth()``, is read.  The denominator of the **환급률** [REG-R19].
    """
    cut = 12 * reduce_year() if reduce_year() > 0 else prem_period_mths()
    before = premium_mth_pp() * sa_factor(1)
    if cut < prem_period_mths():
        after = premium_mth_pp() * sa_factor(cut + 1)
    else:
        after = before
    total = 0.0
    for k in range(1, min(d, prem_period_mths()) + 1):
        total = total + (before if k <= cut else after)
    return total


def bonus_pp(d):
    """The 유지보너스 credited at 납입완료 and carried thereafter; 0 in the base run.

    ``bonus_rate() x cum_prem_pp(12m)`` from the policy month-end ``d >= 12m``, an addition
    to the payable surrender value **[std]**.  A closed form of the premiums paid, so a
    point valued after the bonus date reads it with no column.  Never credited on a 전기납
    contract, which has no 납입완료 date.
    """
    if bonus_rate() <= 0.0 or prem_term() == 0 or d < prem_period_mths():
        return 0.0
    return bonus_rate() * cum_prem_pp(prem_period_mths())


def cv_pp(d):
    """CV(d): the 해약환급금 actually payable at policy month-end d, per policy.

    ``cv_mult(d) W(d)`` plus any 유지보너스.  The 보험계약대출 limit and the 감액 proceeds
    are computed off this number, so on a 무해지 contract during 납입기간 both are **zero**
    [REG-R28] [REG-R25 제33조].
    """
    return cv_mult(d) * cv_std_pp(d) + bonus_pp(d)


def cv_susp_pp(d):
    """k W(d): the suppressed value at **every** month-end, step or no step.

    The value an instant before the step at ``d = 12m``, against which :func:`cv_pp` an
    instant after stands in the exact ratio ``1 / k`` [S1].
    """
    return cv_floor_ratio() * cv_std_pp(d)


def refund_ratio(d):
    """환급률: the payable surrender value over the premiums paid, at policy month-end d.

    Zero where no premium has yet been paid.  The suppressed form's ratio after the cliff is
    mechanically **higher** than the 표준형's [S4].
    """
    cp = cum_prem_pp(d)
    return cv_pp(d) / cp if cp > 0.0 else 0.0


def lapse_rate_base(t):
    """The base annual 해지율 in month t, before any bonus-date spike.

    Written on the contractual policy year ``y = policy_year(t)``, on the policy clock.  On
    the ``loglinear`` basis, log-linear from the first-year value to the completion value at
    ``y = m``, then flat at the ultimate value — the FSS **원칙모형** [REG-R27]; on the
    ``flat`` basis, a level rate.  The three rates are the basis's row of
    ``Data.lapse_table_array``, its one reader, at the row :func:`lapse_basis_code` gives,
    the table checked first by ``Data.lapse_bases``; the **shape between them is [std]**
    [S2] [S8].  0 outside cover, where :mod:`~.WholeLife_KR_S`'s clamp read policy year 0
    as year 1's rate.
    """
    if not is_active(t):
        return 0.0
    b = lapse_basis_code()
    w1 = float(data.lapse_table_array()[b, 0])                       # noqa: F821
    wm = float(data.lapse_table_array()[b, 1])                       # noqa: F821
    wu = float(data.lapse_table_array()[b, 2])                       # noqa: F821
    m = prem_period()
    y = policy_year(t)
    if y > m:
        return wu
    if m <= 1 or w1 <= 0.0:
        return wm
    return w1 * (wm / w1) ** ((min(max(y, 1), m) - 1) / (m - 1))


def lapse_spike():
    """s: the additional 해지율 applied at a 유지보너스 date; 0 unless the bonus is on.

    **30 percentage points**: the supervisor requires an additional lapse of at least 30%
    at any bonus date on a 단기납 design [REG-R27].  On a bonus point :func:`proj_len` holds
    ``lapse_bonus_spike`` from 0 to 1.
    """
    return lapse_bonus_spike if bonus_rate() > 0.0 else 0.0          # noqa: F821


def lapse_rate(t):
    """w(t): the **annual** 해지율 of the policy year month t falls in.

    The base rate plus any bonus-date spike in the policy year that ends at 납입완료, capped
    at 1 with the bound second, :mod:`~.WholeLife_KR_S`'s cap since M0.  A lapse is not a
    pure decrement here: unless it is reinstated it pays :func:`cv_pp` net of any
    보험계약대출 [REG-R28].  0 outside cover, before the policy year is read.
    """
    if not is_active(t):
        return 0.0
    w = lapse_rate_base(t)
    if bonus_rate() > 0.0 and prem_term() > 0 and policy_year(t) == prem_period():
        w = w + lapse_spike()
    return min(w, 1.0)


def lapse_rate_mth(t):
    """w^m(t): the monthly 해지율 applied at the end of month t.

    ``1 - (1 - w_base(t))^(1/12)`` **[std]** on the base curve, and **the 유지보너스 spike
    unconverted**, whole, in the one month whose end is 납입완료, ``duration_mth(t) =
    prem_period_mths() - 1`` on the policy clock [REG-R27], capped at 1 with the bound
    second.  0 outside cover.
    """
    w = 1.0 - (1.0 - lapse_rate_base(t)) ** (1.0 / 12.0)
    if (bonus_rate() > 0.0 and prem_term() > 0
            and duration_mth(t) == prem_period_mths() - 1):
        w = w + lapse_spike()
    return min(w, 1.0)


def loan_spread():
    """The 보험계약대출 가산금리, fixed at issue, the point's own.

    Its ``loan_spread`` column, where :mod:`~.WholeLife_KR_S` holds one Reference of the
    name, +1.50% [S9] [S11] [S13], of which every generated row carries the value.  A
    vintage rate: one carrier's 가산금리 runs +1.50% (2026), +1.90% (2020-2024), +2.00%
    (2018-2020) and +2.50% (2013-2018), with fixed loan rates of 8.50% and 10.00% in the
    2000s [S12], so a block holds it at several values (KRLIB-SEC-PLAN.md §6.2, *Decided*
    2).  ``Data`` holds it a number, 0 or more.
    """
    return float(data.loan_spread()[idx])                            # noqa: F821


def loan_int_rate():
    """i_L: the 보험계약대출이율 — the point's 예정이율 + 가산금리, or its 공시이율 + 가산금리
    on a 금리연동형.

    A **vintage** rate on its 금리확정형 base [S9] [S11] [S12] [S13]: ``acc_int_rate() +
    loan_spread()``, the point's own.  From the valuation date on it applies to the balance
    the point carries; the rate the balance grew at before is history, in the balance.
    """
    return acc_int_rate() + loan_spread()


def loan_int_rate_mth():
    """j_L = (1 + i_L)^(1/12) - 1: the 보험계약대출이율 per month **[std]**."""
    return (1.0 + loan_int_rate()) ** (1.0 / 12.0) - 1.0


def loan_draw(u):
    """D(u): the 보험계약대출 drawn at the start of policy month u; zero in the base run.

    A single drawdown in policy year :func:`loan_year`, the policy month ``12 (loan_year() -
    1)`` **[std]**, of the elected fraction of the contractual limit, **80% of the payable
    해약환급금 at the month-end the draw is made at**, ``d = u``, net of any existing balance
    [S5 제34조] [S11] [S13] [REG-R25 제33조].  Keyed by the policy month, ``u``, as
    :mod:`~.WholeLife_KR_S`'s is: on a point valued after it the draw is history, in the
    balance the point carries, and on one valued at it the draw is month 0's, made off the
    value there.  The elected fraction is capped at 1 with its bound second, and the floor
    written with its value first, so that a NaN reaches the checks where
    :mod:`~.WholeLife_KR_S`'s floor reads it as 0 (KRLIB-SEC-PLAN.md §3, *Decided* 1);
    ``Data`` holds ``loan_util`` from 0 to 1.
    """
    if (loan_util() <= 0.0 or loan_year() <= 0
            or u != 12 * (loan_year() - 1)):
        return 0.0
    room = loan_limit * cv_pp(u) - loan_pp(u)                        # noqa: F821
    return max(min(loan_util(), 1.0) * room, 0.0)


def loan_pp(d):
    """L(d): the 보험계약대출 principal and interest at policy month-end d.

    ``L(t)`` on the policy clock is the balance opening that policy month — the balance
    every benefit of it is settled net of — and ``L(d + 1) = (L(d) + D(d)) (1 + j_L)``,
    compound, interest capitalised, **no repayment modelled [std]**.  Rolled forward from
    :func:`d_base`, where it is the balance the point carries, :func:`loan_pp_init`, 0 at
    issue as :mod:`~.WholeLife_KR_S`'s is, at the point's loan rate from the valuation date
    on: one cell a month, back to :func:`d_base` and no further; a month-end before it is
    history the point does not carry, which no formula reads, and which raises.  The
    balance is settled **first on every exit**, and a balance that outgrows the value or
    the sum assured floors the payment at zero [S5 제34조] [REG-R25 제26조].
    """
    if d == d_base():
        return loan_pp_init()
    if d < d_base():
        raise ValueError("loan_pp is history before the valuation date")
    return (loan_pp(d - 1) + loan_draw(d - 1)) * (1.0 + loan_int_rate_mth())


def pols_waiver(t):
    """Policies moving out of the paying strand into the 납입면제 state at the start of month t.

    ``pols_if_pay(t) u^m(t)``.  Zero in the base run, from the policy year after 납입완료,
    and outside cover.
    """
    return pols_if_pay(t) * waiver_rate_mth(t)


def pols_pay_exp(t):
    """The premium-paying strand exposed to the month-t decrements, after the waiver
    exit."""
    return pols_if_pay(t) - pols_waiver(t)


def pols_waived_exp(t):
    """The 납입면제 strand exposed to the month-t decrements, this month's entrants included."""
    return pols_waived(t) + pols_waiver(t)


def pols_if_pay(t):
    """The premium-paying strand in force at the **start** of month t, its 부활 and new
    business in.

    At :func:`t_entry`, the paying policies carried in, ``policy_count()`` on a point in
    force, plus the lapses the 부활 returns at the start of the month, plus the month's new
    business, of which one or the other is 0; after it, the survivors of the previous
    month's mortality and lapse plus any 부활, as :mod:`~.WholeLife_KR_S` adds them.  It
    reads the month before **first** and then forms ``pols_pay_exp`` of it, as
    :func:`pols_pay_exp` does, in the same operations, so the same floats: the chain runs
    one cell a month back to :func:`t_entry`, where :mod:`~.WholeLife_KR_S`'s ran two,
    ``pols_if_pay`` and ``pols_pay_exp``.  It runs to ``t = proj_len()``, the survivors of
    the last month of cover, 0, and is 0 before ``t_entry()`` and after ``proj_len()``.
    """
    if t < t_entry() or duration_mth(t) > end_mth():
        return 0.0
    if t == t_entry():
        carried = policy_count() if duration_mth_init() > 0 else 0.0
        return (carried + pols_reinstate(t)) + pols_new_biz(t)
    pay = pols_if_pay(t - 1)
    return (((pay - pols_waiver(t - 1)) * (1.0 - mort_rate_mth(t - 1))
             * (1.0 - lapse_rate_mth(t - 1)) + pols_reinstate(t)) + pols_new_biz(t))


def pols_waived(t):
    """The 납입면제 strand in force at the **start** of month t.

    A distinct in-force state with its own persistency: **no premium income, full benefit
    outgo, full account accrual** — the premiums are deemed paid to the end of 납입기간 for
    both the 사망보험금 and the 해약환급금 [S2] [S3] [S6] [S8] — and the ordinary mortality
    and lapse decrements **[std]**.  At :func:`t_entry` it is the strand carried in,
    :func:`pols_waived_init`, 0 on new business; after it, last month's strand and its
    entrants through the month's decrements.  It reads the month before **first** and then
    forms ``pols_waived_exp`` of it, in :func:`pols_waived_exp`'s operations, so the same
    floats and one cell a month, where :mod:`~.WholeLife_KR_S`'s chain ran two.  It runs to
    ``t = proj_len()``, where it is 0, and is 0 before ``t_entry()`` and after it.
    """
    if t < t_entry() or duration_mth(t) > end_mth():
        return 0.0
    if t == t_entry():
        return pols_waived_init()
    prev = pols_waived(t - 1)
    return ((prev + pols_waiver(t - 1)) * (1.0 - mort_rate_mth(t - 1))
            * (1.0 - lapse_rate_mth(t - 1)))


def pols_if(t):
    """l(t): the number of policies in force at time t, the count that weights row t.

    ``pols_if_at(t, BEF_DECR)``: the paying strand and the 납입면제 strand carried in from
    month t - 1, with the month's 부활, plus month t's new business, before month t's
    decrements.  On a point issued at ``t = 0`` that is exactly :mod:`~.WholeLife_KR_S`'s
    ``pols_if``.  At ``t = proj_len()`` it is 0.0, every remaining life having died in the
    last month of cover, as :mod:`~.WholeLife_KR_S`'s is; 0 before issue and after that.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t.

    ``BEF_NB``
        The count carried in from month t - 1, before month t's new business: the paying
        strand, its 부활 at the start of month t in it, and the 납입면제 strand,
        :func:`pols_if_pay` and :func:`pols_waived`.  At :func:`t_entry`, the first month
        on the books, it is :func:`pols_if_init` (0 for a point issued at or after the
        valuation date).  It runs to ``t = proj_len()``, where it is 0.0, and is 0 before
        ``t_entry()`` and after ``proj_len()``.

    ``BEF_DECR``
        ``BEF_NB`` plus :func:`pols_new_biz`: l(t), the start of the month, before
        anything happens; the count that weights month t, which :func:`pols_if` returns.

    ``BEF_LAPSE``
        after deaths and before 해지 — the processing order is **death before lapse**
        **[std order]** — the population surrenders and any 감액 are taken from.

    ``AFT_DECR``
        l(t+1) before any 부활, and zero in the last month of cover, because the terminal
        year's rate is 1 there.

    The last two are 0 outside cover, before any rate is read.  The two strands' chains run
    one cell a month each (:func:`pols_if_pay`, :func:`pols_waived`), where
    :mod:`~.WholeLife_KR_S`'s ran two: a compiled model runs each on the C stack.  Any other
    timing raises.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if t < t_entry() or duration_mth(t) > end_mth():
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return pols_if_pay(t) + pols_waived(t)
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    if timing == BEF_LAPSE:                                          # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    if timing == AFT_DECR:                                           # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if_at(t, BEF_LAPSE) * (1.0 - lapse_rate_mth(t))  # noqa: F821
    raise ValueError("invalid timing")


def pols_death(t):
    """Expected 사망보험금 claims in month t, falling at the end of the month.

    One decrement on one amount, both strands' deaths.  There is no 고도장해 acceleration
    and no separate disability exit.  Zero outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Expected 해지 at the end of month t, on the survivors of mortality, both strands.

    The gross count.  Those that return under 부활 twelve months later are
    :func:`pols_reinstate` and are **not** paid a surrender value; the rest are
    :func:`pols_surr`.  Zero outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, BEF_LAPSE) * lapse_rate_mth(t)              # noqa: F821


def pols_reinstate(t):
    """부활: policies returning to the paying strand at the start of month t.

    ``reinstate_rate()`` of the lapses of the policy month twelve months before,
    ``duration_mth(t) - 12`` on the policy clock, a one-year lag **[std]** inside the
    three-year 부활 window [S5 제26조] [REG-R25 제27조]: the frame's own lapses,
    ``pols_lapse(t - 12)``, where that month is on the books, from :func:`t_entry`, and
    where it is before the valuation date, the pipeline the point carries, lag ``12 - t``,
    :func:`pols_lapse_init`.  Zero in the base run, in the first twelve policy months and
    outside cover, where there is no contract to reinstate into.  A waived policy that
    lapses returns to the paying strand and pays premiums again, as in
    :mod:`~.WholeLife_KR_S`, kept and recorded.  The 보장개시일 resets, which produces no cash
    flow here.
    """
    if not is_active(t) or reinstate_rate() <= 0.0 or duration_mth(t) < 12:
        return 0.0
    if t - 12 < t_entry():
        return reinstate_rate() * pols_lapse_init(12 - t)
    return reinstate_rate() * pols_lapse(t - 12)


def pols_surr(t):
    """The lapses of month t that are actually paid a 해약환급금.

    ``pols_lapse(t)`` less those reinstated twelve months later, where that month is still
    in cover: :mod:`~.WholeLife_KR_S` reads them as ``pols_reinstate(t + 12)``, a count
    twelve months ahead, which is ``reinstate_rate() pols_lapse(t)`` where
    ``duration_mth(t) + 12 < end_mth()``, and is written here as what it reads, the same
    float, so that no month reads a month ahead (R2).  From the last twelve months of cover
    on every lapse is paid whole, no 부활 of it falling inside cover.  The 약관 conditions
    부활 on the 해약환급금 not having been drawn [S5 제26조].
    """
    if reinstate_rate() > 0.0 and duration_mth(t) + 12 < end_mth():
        return pols_lapse(t) - reinstate_rate() * pols_lapse(t)
    return pols_lapse(t)


def premiums(t):
    """Premium income at the start of month t, an inflow.

    Carried on :func:`pols_pay_exp` alone: the 납입면제 strand pays nothing while its
    premiums are **deemed paid** for every benefit purpose.  Zero from 납입완료,
    ``duration_mth(t) >= prem_period_mths()`` on the policy clock, and outside cover.
    """
    if not is_active(t) or duration_mth(t) >= prem_period_mths():
        return 0.0
    return premium_mth_at_pp(t) * pols_pay_exp(t)


def claims(t, kind):
    """Benefit outgo in month t, by kind, and the three kinds' total.

    Every kind is settled net of the 보험계약대출 balance opening the month, ``loan_pp(d)``
    at ``d = duration_mth(t)``, and the surrender-value kinds are paid on the value at the
    month-end that **closes** it, ``cv_pp(d + 1)``, both on the policy clock.  The balance
    is the one before the month's draw, so the draw month's benefits are not net of it:
    :mod:`~.WholeLife_KR_S`'s, which its goldens pin, kept in both models and recorded
    (KRLIB-SEC-PLAN.md §6.2, *Decided* 4).

    ``DEATH``
        the 사망보험금 at the end of the month of death, ``(SA - L) D(t)`` floored at zero,
        net of any outstanding 보험계약대출 원금과 이자 [S5 제34조] [REG-R25 제33조].

    ``LAPSE``
        the 해약환급금 on voluntary 해지, ``(CV(d+1) - L) S(t)`` floored at zero, paid on the
        survivors of mortality that are not reinstated; identically zero on a 무해지
        contract during 납입기간.

    ``REDUCTION``
        the 감액 proceeds, ``f (CV(d+1) - L)`` on the continuing policies at the reduction
        anniversary, the policy month ``12 reduce_year() - 1``.

    ``ALL``
        the three kinds' total, :mod:`~.WholeLife_KR_S`'s ``claims(t)``, whose
        ``kind=None`` sums the three in its order with Python's ``sum``, which compiles to
        no C.  All three are non-zero together in the 감액's month on a point whose value
        is payable then, and where three are, a total added left to right can part from
        ``sum``'s in its last bit, ``sum`` compensating its additions since Python 3.12.
        So the total is the loop ``sum`` runs on floats, written out over the three kinds
        in :mod:`~.WholeLife_KR_S`'s order, ``DEATH`` to ``REDUCTION``: Neumaier's
        improvement of Kahan's summation, the rounding error of each addition carried and
        added back once at the end, unless it is not a finite number; its start, ``0.0 +``
        the first kind, is ``sum``'s, the int 0, which turns a negative zero to ``0.0``.
        So it is :mod:`~.WholeLife_KR_S`'s float in every month (USLIB-SEC-PLAN.md R12;
        KRLIB-SEC-PLAN.md §6.2, *C*, *Sums*).  The loop's running sum is a local of its
        own, ``s``: compiled, a local takes one type through its cell, and the policy month
        ``u`` the kinds read is an int.

    These are int References, ``DEATH`` 0 to ``REDUCTION`` 2 in :mod:`~.WholeLife_KR_S`'s
    order and ``ALL`` 3, named as :mod:`~.WholeLife_KR_S`'s strings (the Space docstring's
    *Codes*), and any other raises.  Every kind is floored at zero, the floor written with
    its value first, so that a NaN balance or value reaches the checks, where
    :mod:`~.WholeLife_KR_S`'s ``max(0.0, x)`` reads it as 0 (KRLIB-SEC-PLAN.md §6.2); no
    number moves.  An unknown kind raises before the guard, so a bad kind is refused in
    every month; every kind is zero outside cover.
    """
    if kind == ALL:                                                  # noqa: F821
        total = 0.0
        c = 0.0
        for k in range(DEATH, REDUCTION + 1):                        # noqa: F821
            x = claims(t, k)
            s = total + x
            if abs(total) >= abs(x):
                c = c + ((total - s) + x)
            else:
                c = c + ((x - s) + total)
            total = s
        if c != 0.0 and abs(c) <= 1.7976931348623157e308:
            total = total + c
        return total
    if kind != DEATH and kind != LAPSE and kind != REDUCTION:        # noqa: F821
        raise ValueError("invalid kind")
    if not is_active(t):
        return 0.0
    u = duration_mth(t)
    if kind == DEATH:                                                # noqa: F821
        return max(sum_assured_at(t) - loan_pp(u), 0.0) * pols_death(t)
    if kind == LAPSE:                                                # noqa: F821
        return max(cv_pp(u + 1) - loan_pp(u), 0.0) * pols_surr(t)
    if reduce_year() <= 0 or u != 12 * reduce_year() - 1:
        return 0.0
    return (reduce_frac() * max(cv_pp(u + 1) - loan_pp(u), 0.0)
            * pols_if_at(t, AFT_DECR))                               # noqa: F821


def claim_expenses(t):
    """The claim handling expense on the month's death claims **[std]**.

    ₩300,000 per claim, uninflated [S2] [S5] [S8] [REG-R2].  Published in its own
    ``claim_expenses`` column, **not** inside :func:`expenses`.
    """
    return expense_claim_pp * pols_death(t)                          # noqa: F821


def inflation_factor(t):
    """The expense inflation factor in month t, ``(1 + pi)^(t // 12)`` **[std]**.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance charge it inflates is in valuation-date won, whatever the policy's age, and
    every point of a block inflates alike, stepping on each anniversary of the valuation
    date (D7).  :mod:`~.WholeLife_KR_S`'s text, which inflated from issue on its own clock;
    on a point issued at ``t = 0`` the two are the same.  2.0% a year, the Bank of Korea's
    inflation target.

    Written in uslib's M22 form: where the power is infinite from a finite base, which
    Python's float power refuses with ``OverflowError`` and C's ``pow`` gives as an
    infinity, the cell calls Python's own power, so that the compiled model raises as
    :mod:`~.WholeLife_KR_S` does; from a base that is not finite, an inflation of NaN or
    infinity, it returns the NaN or the infinity Python's power gives, in both engines.
    Expense inflation is held, not refused, failing ``check_net_cf`` where it is not a
    finite number (KRLIB-SEC-PLAN.md §6.2, *C*: M22's form covers ``(1 + pi)^(t // 12)``).
    """
    base = 1.0 + inflation_rate                                      # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def expenses(t):
    """계약체결비용 and 계약관리비용 in month t **[std]** — acquisition and maintenance.

    The part of :func:`acq_cost_pp` not paid away as :func:`comm_init_pp`, per policy
    issued, ``pols_new_biz(t)``: in the issue month, never for a point already in force at
    the valuation date, and not inflated, as in ``basiclife.BasicTerm_SE``;
    :mod:`~.WholeLife_KR_S` charges it on the count at ``t = 0``, which on a point issued
    then is the count issued.  Its floor is written with its value first, so that a NaN
    reaches the checks; no number moves.  Then ₩5,000 per policy a month, inflating on the
    valuation clock, plus 2% of premium income, for life.  The claim handling expense is
    :func:`claim_expenses`.
    """
    acq = max(acq_cost_pp() - comm_init_pp(), 0.0) * pols_new_biz(t)
    maint = expense_maint_pp * inflation_factor(t) * pols_if(t)      # noqa: F821
    return acq + maint + expense_maint_prem_rate * premiums(t)       # noqa: F821


def commissions(t):
    """Commission outgo in month t **[std]**.

    The initial commission on the policies issued in the month,
    ``comm_init_pp() * pols_new_biz(t)``, then 3% of premium income from the start of
    policy year 2 to 납입완료, ``2 <= policy_year(t) <= prem_end()`` on the policy clock,
    and only in cover.  Renewal commission rides on :func:`premiums`, so it stops when the
    납입면제 stops the premium and when the 납입기간 ends [REG-R22] [REG-R29].  No clawback
    is modelled.
    """
    init = comm_init_pp() * pols_new_biz(t)
    renew = (comm_renewal_rate * premiums(t)                         # noqa: F821
             if is_active(t) and 2 <= policy_year(t) <= prem_end() else 0.0)
    return init + renew


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**.

    Premiums less death claims, surrender and 감액 benefits, claim handling expense,
    acquisition and maintenance expense and commission.
    """
    return (premiums(t) - claims(t, ALL) - claim_expenses(t) - expenses(t)  # noqa: F821
            - commissions(t))


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``l(t) - l'(t+1)`` less deaths and lapses plus the 부활 entering at ``t + 1``, where
    ``l'(t+1)`` is the count carried into month t + 1 before its new business,
    ``pols_if_at(t + 1, BEF_NB)``, which is no part of month t's movement: a point issued
    in month t + 1 would otherwise appear to gain lives in month t from nowhere.  On a point
    issued at the valuation date it is :mod:`~.WholeLife_KR_S`'s residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB) - pols_death(t)   # noqa: F821
            - pols_lapse(t) + pols_reinstate(t + 1))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every month of the frame.

    The tolerance is ``roll_fwd_tol`` times ``max(pols_on_books(), 1)``, the lives on the
    books at the valuation instant, since the residual accumulates rounding on that many
    lives; at one life or fewer it is :mod:`~.WholeLife_KR_S`'s.  It reads :func:`proj_len`
    first, as every check does.
    """
    proj_len()
    tol = roll_fwd_tol * max(pols_on_books(), 1.0)                   # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(proj_len()))


def pols_exit_cum(t):
    """Every exit from :func:`t_entry` to month t inclusive, the deaths and the 해지.

    A running total, one cell a month, based at :func:`t_entry`, where it is the month's
    exits alone, and reading no month before it: 0 before it.
    :mod:`~.WholeLife_KR_S`'s ``check_decrement_sum_resid`` re-adds the whole history at
    every month, ``sum(pols_death(u) + pols_lapse(u) for u in range(t + 1))``, which modelx
    holds in memory as the square of the frame's months, 318 MiB on the anchor; this carries
    the total instead (KRLIB-SEC-PLAN.md §6.2, *Decided* 6's alternative), each month's
    exits added to the total before it, left to right.  So it is S's ``sum`` to the bit
    where ``sum`` adds left to right, on Python 3.11, its first term ``0 + x``, which is
    ``x``, and parts from it in its last bits where ``sum`` compensates, from 3.12.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return pols_death(t) + pols_lapse(t)
    return pols_exit_cum(t - 1) + (pols_death(t) + pols_lapse(t))


def pols_reinstate_cum(t):
    """Every 부활 after :func:`t_entry`'s, from the month after it to month t inclusive.

    A running total, one cell a month, as :func:`pols_exit_cum` is: 0 at and before
    ``t_entry()``, whose 부활 is in ``pols_if(t_entry())``, and each month's 부활 added to the
    total before it, left to right, where :mod:`~.WholeLife_KR_S` re-adds them at every
    month.
    """
    if t <= t_entry():
        return 0.0
    return pols_reinstate_cum(t - 1) + pols_reinstate(t)


def check_decrement_sum_resid(t):
    """The cumulative-decrement residual at month t; zero everywhere.

    ``l(t_entry)`` plus every 부활 after it up to ``t + 1``, less every exit from
    :func:`t_entry` up to and including month t, less ``l(t+1)``: the count on the books in
    the first month, every 부활 it took since, and every exit, from :func:`t_entry` rather
    than from issue, on the running totals :func:`pols_reinstate_cum` and
    :func:`pols_exit_cum` (KRLIB-SEC-PLAN.md §6.2, *Decided* 6's alternative), in
    :mod:`~.WholeLife_KR_S`'s order.  0 before ``t_entry()``.  Because the table terminates,
    every life leaves by one of the decrements by the end of cover.
    """
    if t < t_entry():
        return 0.0
    return (pols_if(t_entry()) + pols_reinstate_cum(t + 1) - pols_exit_cum(t)
            - pols_if(t + 1))


def check_decrement_sum():
    """True when every policy on the books leaves by a modelled decrement, in every month.

    To ``roll_fwd_tol`` times ``max(pols_on_books(), 1)``, as :func:`check_pols_roll_fwd`'s.
    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = roll_fwd_tol * max(pols_on_books(), 1.0)                   # noqa: F821
    return all(abs(check_decrement_sum_resid(t)) <= tol for t in range(proj_len()))


def check_pol_val_roll_fwd_resid(d):
    """The 계약자적립액 recursion residual over policy month d; zero everywhere.

    ``(V(d) + P^m 1{d < 12m}) (1 + j_acc) - [q^m SA + (1 - q^m) V(d+1)]`` on the issue sum
    assured and the table rate, from the month-end opening the policy month to the one
    closing it.  Keyed by the policy month-end, ``d``, which :mod:`~.WholeLife_KR_S` passed
    as ``t``.
    """
    q = mort_rate_mth_at(d)
    prem = prem_net_level_mth_pp() if d < prem_period_mths() else 0.0
    return ((pol_val_base_pp(d) + prem) * (1.0 + acc_int_rate_mth())
            - q * sum_assured() - (1.0 - q) * pol_val_base_pp(d + 1))


def check_pol_val_roll_fwd():
    """True when the account rolls forward on its own basis over every policy month from
    :func:`d_base` but the last of cover.

    A per-policy amount, so ``val_tol`` times ``max(SA, 1)`` unscaled, as in
    :mod:`~.WholeLife_KR_S`.  It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_pol_val_roll_fwd_resid(d)) <= tol
               for d in range(d_base(), end_mth() - 1))


def check_pol_val_prosp_resid(d):
    """The retrospective-to-prospective residual at policy month-end d; zero everywhere.

    ``V(d) - [SA A^m(d) - P^m a-due^m(d, 12m - d)]``, the substantive cross-check on the
    account.  Defined as zero on every **금리연동형** contract, where the account is
    genuinely path-dependent and the identity is not a property of the contract; so there
    a check cannot fail on what it claims, kept and recorded.  :mod:`~.WholeLife_KR_S`
    tests the rate, ``acc_int_rate() != prem_int_rate``, which on a 금리연동형 point
    declared, or floored, at its 예정이율 computes the identity: there it holds, S accruing
    the account from issue at that one rate, but here the account is history, accrued at
    the rates declared before the valuation date, and the identity is not the contract's
    (KRLIB-SEC-PLAN.md §6.2, M3's review, finding 2).  The two tests agree on every point
    but one so declared.
    """
    if is_linked():
        return 0.0
    return pol_val_base_pp(d) - prosp_val_pp(d)


def check_pol_val_prosp():
    """True when the account's retrospective and prospective forms agree at every month-end
    from :func:`d_base`.

    The tolerance carries :mod:`~.WholeLife_KR_S`'s **twelvefold allowance**, the terminal
    year's twelve divisors amplifying any rounding the account carries twelvefold.  On a
    point in force the first month-end is the account carried in, which :func:`proj_len`
    holds to the same tolerance on a 금리확정형 point.  It reads :func:`proj_len` first, as
    every check does.
    """
    proj_len()
    tol = 12.0 * val_tol * max(sum_assured(), 1.0)                   # noqa: F821
    return all(abs(check_pol_val_prosp_resid(d)) <= tol
               for d in range(max(1, d_base()), end_mth()))


def check_surr_chg_cap_resid(d):
    """The 표준해약공제액 breach at policy month-end d; zero everywhere.

    The 해약공제액 may not exceed the 표준해약공제액 [REG-R20] and must be gone by the end of
    the 해약공제기간 [REG-R19].  The first floor is written with its value first, so that a
    NaN reaches the check; no number moves.
    """
    over = max(surr_chg_pp(d) - surr_chg_cap_pp(), 0.0)
    late = surr_chg_pp(d) if d >= surr_chg_period_mths() else 0.0
    return over + late


def check_surr_chg_cap():
    """True when the 해약공제액 stays under the statutory cap and dies at the 해약공제기간,
    over every month-end of the frame, ``d = d_base() … end_mth()``.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_surr_chg_cap_resid(d)) <= tol
               for d in range(d_base(), end_mth() + 1))


def check_cv_cliff_resid(d):
    """The suppression residual at policy month-end d; zero everywhere.

    ``CV(d) - [k W(d) 1{d < 12m} + W(d) 1{d >= 12m}] - bonus``: one policy value, one
    multiplier, a step at 납입완료 and nothing in between.
    """
    return cv_pp(d) - cv_mult(d) * cv_std_pp(d) - bonus_pp(d)


def check_cv_cliff():
    """True when the payable value is the multiplier times the twin's, at every month-end of
    the frame.

    The residual closes and the payable value never exceeds the 표준형 twin's, over ``d =
    d_base() … end_mth()``; and at 납입완료 the suppressed and 표준형 values are identical,
    where 납입완료 falls at or after :func:`d_base`: on a point valued after it, the step is
    history the point does not carry.  It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    ok = all(abs(check_cv_cliff_resid(d)) <= tol
             for d in range(d_base(), end_mth() + 1))
    ok = ok and all(cv_pp(d) - bonus_pp(d) <= cv_std_pp(d) + tol
                    for d in range(d_base(), end_mth() + 1))
    if prem_term() > 0 and prem_period_mths() >= d_base():
        m = prem_period_mths()
        ok = ok and abs(cv_pp(m) - bonus_pp(m) - cv_std_pp(m)) <= tol
    return bool(ok)


def check_loan_roll_fwd_resid(d):
    """The 보험계약대출 roll-forward residual over policy month d; zero everywhere.

    ``L(d + 1) - (L(d) + D(d)) (1 + j_L)`` on the monthly loan rate.  Identically zero on a
    point without a loan, where it cannot fail on what it claims, as in
    :mod:`~.WholeLife_KR_S`.  Keyed by the policy month-end, ``d``, which
    :mod:`~.WholeLife_KR_S` passed as ``t``.
    """
    return (loan_pp(d + 1)
            - (loan_pp(d) + loan_draw(d)) * (1.0 + loan_int_rate_mth()))


def check_loan_roll_fwd():
    """True when the loan balance accumulates at the 보험계약대출이율 over every policy month
    from :func:`d_base` but the last of cover.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_loan_roll_fwd_resid(d)) <= tol
               for d in range(d_base(), end_mth() - 1))


def check_acq_cost_cap_resid(t):
    """The acquisition-cost overrun in month t; zero everywhere.

    Non-zero only in the issue month, ``duration_mth(t) = 0``, both charges falling at
    issue: 계약체결비용 within **1.4 x** the 표준해약공제액 [REG-R22 제7-45조제11항]; and
    first-year remuneration within the **first year's expected premium** [REG-R22].  The
    floors are written with their values first, so that a NaN reaches the check; no number
    moves.
    """
    if duration_mth(t) != 0:
        return 0.0
    return (max(acq_cost_pp() - acq_cost_tolerance * surr_chg_cap_pp(), 0.0)  # noqa: F821
            + max(comm_init_pp() - comm_cap_rate * premium_pp(), 0.0))        # noqa: F821


def check_acq_cost_cap():
    """True when the acquisition cost and the first-year commission are inside their caps.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_acq_cost_cap_resid(t)) <= tol
               for t in range(proj_len()))


def check_net_cf_resid(t):
    """The published cash-flow statement's residual in month t; zero everywhere.

    :func:`net_cf` less the published ``result_cf()`` columns of the same row, written on
    the cells, as :mod:`~.WholeLife_KR_S`'s is.
    """
    return (net_cf(t) - premiums(t) + claims(t, DEATH)               # noqa: F821
            + claims(t, LAPSE) + claims(t, REDUCTION)                # noqa: F821
            + claim_expenses(t) + expenses(t) + commissions(t))


def check_net_cf():
    """True when the net cash flow equals the sum of its published columns, every month.

    Tested against ``val_tol`` times ``max(SA, 1)`` times ``max(pols_on_books(), 1)``: won
    amounts on that many lives, the lives on the books at the valuation instant; at one
    life or fewer it is :mod:`~.WholeLife_KR_S`'s tolerance.  It reads :func:`proj_len`
    first, as every check does.
    """
    proj_len()
    tol = (val_tol * max(sum_assured(), 1.0)                         # noqa: F821
           * max(pols_on_books(), 1.0))
    return all(abs(check_net_cf_resid(t)) <= tol
               for t in range(proj_len()))


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up
    and sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are :mod:`~.WholeLife_KR_S`'s: ``pols_if`` is the count that
    weights every cash flow on the same row, ``net_cf`` is income positive, and
    ``claims_reduction`` is a column of zeros on every point without a 감액.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "claims_reduction": [claims(t, REDUCTION) for t in ts],  # noqa: F821
            "claim_expenses": [claim_expenses(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of policy counts and decrement rates, one row per month.

    The same rows as :func:`result_cf`.  :mod:`~.WholeLife_KR_S`'s columns, with
    ``pols_new_biz``, the part of ``pols_if`` issued in month t, second, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it: row by row, ``pols_if`` at
    ``t + 1`` is ``pols_if`` less the month's deaths and lapses, plus the 부활 at ``t + 1``
    and the new business of month ``t + 1``.  The rates are 0 outside cover, where the
    model evaluates no rate, the report asking each month whether it is in cover first.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_if_pay": [pols_if_pay(t) for t in ts],
            "pols_waived": [pols_waived(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_surr": [pols_surr(t) for t in ts],
            "pols_reinstate": [pols_reinstate(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) if is_active(t) else 0.0 for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_val():
    """Result table of the account, the surrender charge and the surrender value, by
    month t.

    Indexed by the same ``t`` as :func:`result_cf`, so the two read together — but the
    value columns are values at a policy **month-end**, and the month-end that belongs on
    the row of month ``t`` is the one that **closes** it, ``d = duration_mth(t) + 1``: the
    value a surrender in that month is paid on.  ``loan_pp`` is the balance at the **start**
    of the month, ``d = duration_mth(t)``, the balance every benefit of the month is settled
    net of.  Each column is 0 outside cover, on the rows before a point issued later.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pol_val_pp": [pol_val_pp(duration_mth(t) + 1) if is_active(t) else 0.0
                           for t in ts],
            "surr_chg_pp": [surr_chg_pp(duration_mth(t) + 1) if is_active(t) else 0.0
                            for t in ts],
            "cv_std_pp": [cv_std_pp(duration_mth(t) + 1) if is_active(t) else 0.0
                          for t in ts],
            "cv_pp": [cv_pp(duration_mth(t) + 1) if is_active(t) else 0.0 for t in ts],
            "cv_susp_pp": [cv_susp_pp(duration_mth(t) + 1) if is_active(t) else 0.0
                           for t in ts],
            "cum_prem_pp": [cum_prem_pp(duration_mth(t) + 1) if is_active(t) else 0.0
                            for t in ts],
            "refund_ratio": [refund_ratio(duration_mth(t) + 1) if is_active(t) else 0.0
                             for t in ts],
            "loan_pp": [loan_pp(duration_mth(t)) if is_active(t) else 0.0 for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

idx = 0

BEF_NB = 0

BEF_DECR = 1

BEF_LAPSE = 2

AFT_DECR = 3

DEATH = 0

LAPSE = 1

REDUCTION = 2

ALL = 3

issue_age_min = 15

issue_age_max = 65

omega_age_max = 115

sum_assured_min = 10000000.0

sum_assured_max = 1000000000.0

prem_loading = 1.4642

surr_chg_prem_rate = 0.05

surr_chg_coef = 20.0

surr_chg_sa_rate = 0.01

surr_chg_prem_years = 20.0

surr_chg_max_years = 7.0

acq_cost_ratio = 1.0

acq_cost_tolerance = 1.4

comm_init_share = 0.65

comm_cap_rate = 1.0

comm_renewal_rate = 0.03

expense_maint_pp = 5000.0

expense_maint_prem_rate = 0.02

expense_claim_pp = 300000.0

inflation_rate = 0.02

loan_limit = 0.8

lapse_bonus_spike = 0.3

roll_fwd_tol = 1e-10

val_tol = 1e-07

pd = ("Module", "pandas")
