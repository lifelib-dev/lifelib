# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.CI_KR_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.CI_KR_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is: ``Projection[9]``
is an ItemSpace projecting the table's tenth row, model point 10, :mod:`~.CI_KR_S`'s
anchor cell restated in force 13 months, and :func:`point_id` is its label::

    >>> Projection[9].result_cf()           # one row per month from the valuation date
    >>> Projection[9].result_val()          # the account, the residuals and the loan
    >>> Projection[9].point_id()            # 10, the row's point_id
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

This is :mod:`~.CI_KR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.3), and
then made to compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
A formula of :mod:`~.CI_KR_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, where it read a policy month as
``t``, where it read the basis fixed at issue from a Reference the whole block shares, or
where it read a post-CI cohort by a signed label; every other formula is
:mod:`~.CI_KR_S`'s own, the ten caps on mortality, incidence and lapse, each with its bound
second, among them.  ``products/ci_insurance/model-sec.md`` lists the rewritten cells with
the reason for each.  Making it compile changed how each cell reads its inputs and spells
its codes, and no number but the decrement sum's: every model point attribute a projection
cell uses is read as a number from a ``Data`` vector, every table as an array indexed by
integers, every timing, kind, cause and cohort flag is an int code (*Codes*, below), every
text column is decoded into the number a formula branches on, and every sum Python's
``sum`` took is written out as the loop ``sum`` runs, the decrement sum's total among them,
which at the E step added the months' exits left to right and now carries ``sum``'s
compensation, so that it is :mod:`~.CI_KR_S`'s to the bit where ``sum`` compensates.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model
point, however old the policy, month ``t`` runs from time ``t`` to time ``t + 1``, and the
frame is ``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts the months from the
valuation date to the end of cover, the last month of the terminal year of the mortality
table. Row ``t`` is the same month for every point, so the frames of a block line up and
sum row by row.

``duration_mth(t)`` counts **policy months**, the months the policy has been in force at
time ``t``: ``duration_mth(t) = duration_mth_init() + t``, where :func:`duration_mth_init`
is read from the model point — positive for a policy in force at the valuation date, 0 for
one issued at it, ``-k`` for one issued ``k`` months later, at most ten years later.
Everything contractual reads it: the contractual 1-based label ``policy_year(t) =
duration_mth(t) // 12 + 1``, the attained 보험나이 ``age(t) = age_at_entry() +
duration_mth(t) // 12``, the terminal year's uniform spread, the 90-day 보장개시일, the
first-year 감액, the CI cover's end at the 100세 계약해당일, the lapse curve, the waiver's
and the premium's end at 납입완료, renewal commission from the second policy year and the
loan's draw. :func:`end_mth` is :mod:`~.CI_KR_S`'s frame from issue on that clock, the
policy month cover ends at.

The contract's values keep :mod:`~.CI_KR_S`'s second index, the **month-end** ``d`` on the
policy clock, ``d = 0`` at issue: the 계약자적립액, the 해약공제액, the surrender values,
the 기본보험금, the premiums paid and the 보험계약대출 are values *at* a policy month-end,
and the flows of month ``t`` read ``d = duration_mth(t)``, the month-end that opens it, and
``d = duration_mth(t) + 1``, the one that closes it. Every value but the loan is a closed
form of the month-end on the point's basis, the account a prospective net level reserve,
and is read at any month-end of cover; the loan is a balance, carried in at
:func:`d_base`, the month-end of the valuation date, the month-ends before it history the
point does not carry. The pricing recursions are keyed by the **policy month** ``u`` from
issue, which the valuation date does not move. And a post-CI cohort keeps
:mod:`~.CI_KR_S`'s label, the policy month-end its acceleration was paid at, now always
positive, ``s``, with a flag, ``reduced``, where :mod:`~.CI_KR_S` gave the first year's
감액 cohorts the negative labels ``-s`` (KRLIB-SEC-PLAN.md §6.3, *Decided* 7).

One input reads the valuation clock instead: expense inflation,
``inflation_factor(t) = (1 + inflation_rate) ** (t // 12)``, its text unchanged, now
stepping on each anniversary of the valuation date, so that the maintenance charge is in
valuation-date won for every point alike. Acquisition and the initial commission are
charged per policy issued, in the issue month, and not inflated, as in
``basiclife.BasicTerm_SE``. The loan accrues from the valuation date at the point's
보험계약대출이율, :func:`i_loan`.

On a point issued at the valuation date the two clocks coincide and this model computes
what :mod:`~.CI_KR_S` computes: every cell the two share agrees at every argument
:mod:`~.CI_KR_S` evaluates in its sweep, a cohort's signed label read as its positive label
and its flag, but ``pols_if_init``, now the count already in force at the valuation date,
``model_point``, a row of another table, and :func:`result_pols`, which gains the month's
new business beside the count. ``tests/test_model_conventions_kr.py`` asserts it cell by
cell.

.. rubric:: Counts

The count runs in :mod:`~.CI_KR_S`'s two states: the **pre-CI** policies,
:func:`pols_if_pre`, the 장해 50%+ waived subset among them, :func:`pols_waived`, and the
**post-CI** ones, :func:`pols_if_ci`, every cohort together, each cohort a closed form of
its entrants and the post-CI survival :func:`ci_surv`. ``pols_if(t)`` is the count that
weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the two states carried in from ``t - 1``
(``BEF_NB``), plus the month's new business, :func:`pols_new_biz`, which enters pre-CI,
before the month's decrements. A point in force at the valuation date opens with
:func:`pols_if_init`, the pre-CI policies in force and the post-CI cohorts carried; one
issued at or after the valuation date opens with none, and takes its ``policy_count`` as
new business in its issue month. Each recursion is based at :func:`t_entry`, the first
month on the books, and nothing is counted before issue: there every count, and so every
cash flow, is zero. :mod:`~.CI_KR_S`'s three timings are kept, ``BEF_DECR``,
``BEF_LAPSE`` and ``AFT_DECR``, and ``BEF_NB`` is the one running in force adds. The
terminal year's uniform spread ends at a rate of 1 in the last month of cover, pre-CI and
post-CI alike, and CI cover ends a year or more before cover does, :func:`proj_len`
refusing a point where it does not (M5's review, finding 2): no acceleration is paid in
the terminal year, so the frame's last month carries no life out, pre-CI or post-CI, and
the counts at ``t = proj_len()``, the month after the frame, are 0.0, as
:mod:`~.CI_KR_S`'s ``pols_if(proj_len())`` and ``pols_if_ci(proj_len())`` are, the pre-CI
count by the guard of cover as well; every flow and every other count is zero there too
(:func:`is_active`).

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.CI_KR_S` carries into the month a
point is valued at, measured at the valuation instant, the start of month 0, before any
month-0 event:

* ``policy_count``, the **pre-CI** policies in force, :mod:`~.CI_KR_S`'s
  ``pols_if_pre(d)``, not the total: a post-CI policy is a stock of its own beside it
  (KRLIB-SEC-PLAN.md §9 item 13);
* :func:`waived_frac_init`, the share of the pre-CI count on the 장해 50%+ 납입면제;
* :func:`loan_pp_init`, the 보험계약대출 balance, interest accrued to it, before any draw
  made at the valuation date: history, compounded since the draw at the loan rate of the
  years it ran, which a rate revised since would not rebuild;
* the basis fixed at issue, :func:`prem_int_rate`, the 예정이율 that fixes the net premium
  and so every value, and :func:`i_loan`, the 보험계약대출이율 that moves with it, each the
  point's own (§9 item 11);
* and, in the companion ``ci_cohort_sec.csv``, keyed by the point, the policy month-end a
  cohort's acceleration was paid at and the 감액 flag, each post-CI cohort holding lives at
  the valuation instant, in :mod:`~.CI_KR_S`'s order, the first year's 감액 cohorts first:
  its count, :func:`pols_if_ci_init`, a stock counted as the policies are, and its nominal
  residual, :func:`resid_nominal_pp_init`, 「지급사유 발생 당시의 기본보험금」 times the
  residual fraction, fixed at the claim, history a 중도인출 before the claim or a basis
  revised since would not rebuild (§6.3, *Decided* 1).

Each is read from the model point or the companion, never recomputed from a Reference or a
table, which is an assumption from the valuation date on. An event that falls at the
valuation date itself is month 0's, the projection's first, made at the References, the
tables and the point's columns of the valuation date, as on a point issued then: on a point
valued at its loan's draw month-end, the draw is month 0's, made off the value there; on a
point valued at 납입완료, its premium stops and its value steps up at month 0's close. The
account, the premiums paid, the 기본보험금, the surrender charge and the surrender values
need no column: each is a closed form of the month-end on the point's basis, the account
:mod:`~.CI_KR_S`'s prospective form, one for the pre-CI and the post-CI policies alike.
The post-CI survival is :mod:`~.CI_KR_S`'s normalisation, which the cohorts' closed form
divides out, and opens at 1 on the books.

.. rubric:: The basis fixed at issue

:mod:`~.CI_KR_S` holds the 예정이율 and the 보험계약대출이율 as References, one value for the
whole block, which is right for one vintage of contracts and wrong for a block of several:
the 예정이율 fixes the net premium, so the account, the 기본보험금, both floors, every
surrender value and the floor's crossing, and the sources span 2.25% to 4.0% across the
vintages in force (KRLIB-SEC-PLAN.md §6.3, I3). So each is the point's own here, a model
point column read by a cell of the Reference's name: :func:`prem_int_rate` and
:func:`i_loan`, each equal to :mod:`~.CI_KR_S`'s Reference on every generated row (§9 item
11). The 표준해약공제액's parameters and ``ci_cover_end_age`` stay References, named, and
``mort_ci_factor`` stays the one column :mod:`~.CI_KR_S` has, the pricing basis of the
residual and the projection's post-CI lever both (§6.3, *Decided* 4 and 5).

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/ci_insurance/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values
— so a diff of the model shows logic changes only, and an input can be edited or swapped
without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``CI_KR_SEC`` folder without its parent's CSVs produces a model that reads and then fails on
first evaluation.

The three assumption tables are the files :mod:`~.CI_KR_S` reads, read in place; the model
point table and the post-CI cohorts are this model's own. Each table has a filename
Reference and a reader Cells, both on :mod:`~.CI_KR_SEC.Data`, reached here through the
``data`` Reference:

======================  ==================================  ==========================
Reference               Cells                               File
======================  ==================================  ==========================
model_point_file        data.model_point_table()            model_point_table_sec.csv
ci_cohort_file          data.ci_cohorts()                   ci_cohort_sec.csv
mort_table_file         data.mort_table()                   mort_table.csv
ci_incidence_file       data.ci_incidence_table()           ci_incidence_table.csv
lapse_table_file        data.lapse_table()                  lapse_table.csv
======================  ==================================  ==========================

No cell here but :func:`model_point`, a reporting cell, reads the readers' DataFrames, and
the label accessors read through it. Every other reads :mod:`~.CI_KR_SEC.Data`'s vectors
and arrays, one element at a time: a model point's attribute at its position,
``data.issue_age()[idx]``, decoded already into the number the formula needs; the
mortality table at the sex's row and the attained age less the table's first,
``data.mort_table_array()[sex_code(), y - data.mort_age_first()]``, and the sex's terminal
age, ``data.omega_age()[sex_code()]``; the incidence table at the sex's row, the age less
its first and the cause, ``data.ci_incidence_array()[sex_code(), y - data.ci_age_first(),
cause]``; the lapse table at the policy year less 1, ``data.lapse_table_array()[y - 1]``;
and the post-CI cohorts at the point and the cohort, ``data.pols_if_ci_init()[idx, j]``.
``Data``'s docstring lists them.

.. rubric:: Codes

What :mod:`~.CI_KR_S` spells as text, a timing, a kind or a cause, or as a cohort's sign,
is here an int Reference named as the text it replaces, so that every cell takes and
returns C numbers. A call site reads as it did, less the quotes: ``pols_if_at(t,
BEF_DECR)``, ``claims(t, DEATH_CI)``, ``ci_rate_at_age(y, CANCER)``, ``pols_ci_in(t,
REDUCED)``.

=============  =====  ===========================================================
Reference      Value  Meaning
=============  =====  ===========================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE      2      :func:`pols_if_at`: after the CI transition and the deaths
AFT_DECR       3      :func:`pols_if_at`: the end of the month, after its decrements
CI             0      :func:`claims`: the 선지급 CI/LTC보험금
DEATH          1      :func:`claims`: the 사망보험금 of a pre-CI policy, net of the loan
DEATH_CI       2      :func:`claims`: the residual death benefit, net of the loan
LAPSE          3      :func:`claims`: the 해약환급금 on a pre-CI surrender, net
LAPSE_CI       4      :func:`claims`: the 해약환급금 on a post-CI surrender, net
ALL            5      :func:`claims`: the five kinds' total
CANCER         0      :func:`ci_rate_at_age`: 중대한 암
AMI            1      :func:`ci_rate_at_age`: 중대한 급성심근경색증
STROKE         2      :func:`ci_rate_at_age`: 중대한 뇌졸중
OTHER          3      :func:`ci_rate_at_age`: the other triggers
LTC            4      :func:`ci_rate_at_age`: 장기요양상태
FULL           0      :func:`pols_ci_in`: a full cohort, paid ``a B``
REDUCED        1      :func:`pols_ci_in`: a first-year 감액 cohort, paid ``a f B``
=============  =====  ===========================================================

A code a cell takes indexes that cell's cache, a C array of codes a month, by age or by
label, so codes are numbered densely from 0. Timings are numbered in the order of their
instants within the month, ``BEF_NB`` before ``BEF_DECR``, as in every SEC model, then
:mod:`~.CI_KR_S`'s two others in its processing order; kinds in :func:`result_cf`'s order,
the order :mod:`~.CI_KR_S` adds them in its total, and then ``ALL``, which is
:mod:`~.CI_KR_S`'s ``kind=None``; causes in the order :mod:`~.CI_KR_S` sums the five; and
the flags as the E step's ``reduced``, 0 and 1, which :mod:`~.CI_KR_S` spelt as a cohort's
sign. The flags key :func:`accel_benefit_pp` and :func:`resid_nominal_pp` too, beside a
cohort's label. A code a cell does not take raises, ``invalid timing``, ``invalid kind``,
``invalid cause`` or ``invalid flag``. They are References, not cells, so the symbol map
below does not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`sex`, :func:`first_year_scope` and
:func:`lapse_basis`, and the reports :func:`result_cf`, :func:`result_pols` and
:func:`result_val` return Python values, a table row, text and DataFrames, for a reader and
for the comparison with :mod:`~.CI_KR_S`, which has every one of them but
:func:`result_pols`'s new column. No cell but these calls a label accessor or a report:
every other reads the number ``Data`` decoded from the same column instead, the sex's row,
the 감액 scope's flag and the lapse basis's flag. So they stay Python when the model
compiles, and every other cell returns a C ``bint``, ``long long`` or ``double``. Each
label validates its column, as :mod:`~.CI_KR_S`'s do, so each returns text or raises. The
nine checks, :func:`check_pols_roll_fwd`, :func:`check_ci_state_roll_fwd`,
:func:`check_decrement_sum`, :func:`check_pol_val_roll_fwd`,
:func:`check_accel_complement`, :func:`check_resid_floor`, :func:`check_cv_carve_out`,
:func:`check_loan_roll_fwd` and :func:`check_net_cf`, are reporting cells too, which no
cell calls, and each compiles to a ``bint``, a verdict over cells that compile. One cell
keeps a call into Python: :func:`lapse_rate`'s ``math.log`` and ``math.exp``, the
원칙모형's curve, a formula of its policy year and of References ``Data`` cannot read,
admitted there alone.

.. rubric:: The age basis is 보험나이

Ages are **보험나이** (*boheom nai*, insurance age) throughout — the model point's
``issue_age``, the tables' index and :func:`age`. 보험나이 is 만나이 at the 계약일 with a
fraction under six months discarded and six months or more rounded up, incrementing on each
계약해당일 (policy anniversary) rather than on the birthday [S1 제26조] [REG-R25 제21조]. It
is the contractual age, the index of every Korean rate card, and the basis [S3]'s disclosed
예정위험률 grid is stated on. Its step falls on the policy clock, at ``duration_mth(t) =
12, 24, ...``, wherever the valuation date falls, and one table rate holds for the twelve
months of a policy year. The one contractual exception — 계약의 무효 for an age outside the
permitted range, which is judged on 만나이 — produces no cash flow and is not modelled.
This is a **보험나이** model throughout, as :mod:`~.CI_KR_S` is.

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
month-end the loan opens at; each opening-state cell is the cell it opens with ``_init``
added, and each cell of the basis takes the name of the Reference it replaces. ``t`` below
is the month from the valuation date, ``u`` the policy month and ``d`` the policy
month-end, and ``s`` a cohort's label, the month-end its acceleration was paid at; ``j``
counts a point's carried cohorts in the companion's order. What compiling adds is named as
``basiclife.BasicTerm_SC`` names it: ``idx``, ``point_id`` and the ``Data`` vectors under
their columns' names; a decoded text column is the number it selects, ``sex_code`` the
sex's row of the mortality and incidence tables, ``is_scope_all`` the all-trigger 감액's
flag and ``is_log_linear`` the 원칙모형's; the companion's label and flag are read by
``ci_cohort_s_init`` and ``ci_cohort_reduced_init``, as its count and nominal by their
cells of ``_init``; and the decrement sum's total carries ``sum``'s running sum,
``pols_exit_run``, and its error, ``pols_exit_err``. The mapping is:

=========================  ==================================  ============================
Notes symbol               Cells                               Meaning
=========================  ==================================  ============================
(row label)                model_point()                       The selected model point
(none)                     point_id()                          The model point's label
(sex decoded)              sex_code()                          The sex's row of tables
t                          (the index of result_cf)            Month from valuation
(none)                     duration_mth_init()                 Policy months at t = 0
(none)                     duration_mth(t)                     Policy months, month t
(none)                     t_entry()                           First month on the books
(none)                     is_active(t)                        In cover in month t
(none)                     d_base()                            Month-end the loan opens at
x                          age_at_entry()                      가입나이 at issue, 보험나이
x + d//12                  age(t)                              Attained age in month t
(none)                     policy_year(t)                      1-based policy year label
omega                      omega_age()                         Terminal age of the table
T_y                        proj_years()                        Cover from issue, years
12 T_y                     end_mth()                           Policy month cover ends
(frame)                    proj_len()                          Months to end of cover
m                          prem_term(), prem_period()          납입기간, in years
12m                        prem_period_mths()                  납입기간, in months
(none)                     prem_end()                          Years a premium is due
n_CI                       ci_cover_end()                      Months of CI cover
SA                         sum_assured()                       보험가입금액
G                          premium_pp()                        Annual gross premium
G^m                        premium_mth_pp()                    Monthly gross premium
P^m                        prem_net_level_mth_pp()             Monthly net level premium
P                          prem_net_level_pp()                 12 x the monthly one
i                          prem_int_rate()                     예정이율, the point's
j                          prem_int_rate_mth()                 Its monthly equivalent
a                          accel_rate()                        선지급 비율
r = 1 - a                  resid_rate()                        Residual death fraction
c                          resid_floor_mult()                  계약자적립금 floor multiple
f                          first_year_factor                   First-year 감액 factor
k                          cv_floor_ratio()                    저해지 suppression factor
q(t)                       mort_rate(t)                        Pre-CI death rate, annual
q^m(t)                     mort_rate_mth(t)                    Pre-CI death decrement
q'(t)                      mort_rate_ci(t)                     Post-CI death rate, annual
q'^m(t)                    mort_rate_ci_mth(t)                 Post-CI death decrement
(table q)                  mort_rate_at_age(y)                 Table rate at attained age y
(none)                     mort_rate_base(u)                   Pricing-basis rate, annual
(none)                     mort_rate_base_mth(u)               Pricing-basis rate, monthly
(none)                     mort_rate_ci_base(u)                Post-CI pricing, annual
(none)                     mort_rate_ci_base_mth(u)            Post-CI pricing, monthly
(none)                     mort_be_factor()                    Lever on the decrement
(none)                     mort_ci_factor()                    Post-CI multiple
q_ci(t)                    ci_rate(t)                          The CI rate, annual
q_ci^m(t)                  ci_rate_mth(t)                      The CI decrement
(none)                     ci_rate_base(u)                     Pricing-basis CI rate
(none)                     ci_rate_mth_base(u)                 Pricing-basis CI, monthly
(by cause)                 ci_rate_at_age(y, cause)            Table rate by cause
(none)                     ci_be_factor()                      Lever on the CI rate
(none)                     ci_wait_factor()                    The wait, first year
(none)                     ci_wait_factor_mth(u)               90-day 보장개시일, by month
(none)                     ci_wait_share(u)                    Share the wait applies to
(none)                     ci_reduced_share(t)                 Share paid reduced
(none)                     ci_reduced_share_at(u)              The same, policy month u
(scope decoded)            is_scope_all()                      The all-trigger 감액's flag
(none)                     breast_share()                      Breast cancer's share
w(t)                       lapse_rate(t)                       Pre-CI surrender, annual
w^m(t)                     lapse_rate_mth(t)                   Pre-CI surrender decrement
(table w)                  lapse_rate_base(u)                  표준형 curve, policy month
(ultimate)                 lapse_rate_ult()                    Post-납입완료 rate
(basis decoded)            is_log_linear()                     The 원칙모형's flag
w'(t)                      lapse_rate_ci(t)                    Post-CI surrender, annual
w'^m(t)                    lapse_rate_ci_mth(t)                Post-CI surrender decrement
u(t), u^m(t)               waiver_rate(t), waiver_rate_mth(t)  납입면제 incidence
(none)                     disc_factor()                       1 / (1 + i)
v^m                        disc_factor_mth()                   1 / (1 + j)
A1(u)                      epv_resid(u)                        EPV of the residual, post-CI
A0(u)                      epv_ben(u)                          EPV of all benefits, pre-CI
a-double-dot(u)            annuity_due(u)                      EPV of 1 a month while due
V(d)                       pol_val_pp(d)                       계약자적립액 at month-end d
cumprem(d)                 cum_prem_pp(d)                      Premiums paid by month-end d
B(d)                       base_benefit_pp(d)                  기본보험금 at month-end d
SC_max                     surr_chg_cap_pp()                   표준해약공제액
12 n_sc                    surr_chg_period_mths()              해약공제기간, in months
SC(d)                      surr_chg_pp(d)                      해약공제액 at month-end d
W(d)                       cv_std_pp(d)                        표준형 twin's 해약환급금
(none)                     cv_mult(d)                          k or 1, by month-end
CV(d)                      cv_pp(d)                            Payable value, pre-CI
CV'(d)                     cv_pp_ci(d)                         Payable value, post-CI
a B(s)                     accel_benefit_pp(s, reduced)        The 선지급 of cohort s
r B(s)                     resid_nominal_pp(s, reduced)        Nominal residual of cohort s
(carried)                  resid_nominal_pp_init(j)            Carried cohort's nominal
(min)                      resid_nom_min_pp(t)                 Least nominal, month t
(max)                      resid_nom_max_pp(t)                 Largest nominal, month t
(sum)                      resid_nom_total_pp(t)               Count x nominal residual
(sum)                      resid_db_total_pp(t)                Count x payable residual
(weighted mean)            resid_db_avg_pp(t)                  In-force mean residual
L(d)                       loan_pp(d)                          보험계약대출 at month-end d
(L carried)                loan_pp_init()                      The loan carried in
i_L                        i_loan()                            보험계약대출이율, the point's
j_L                        i_loan_mth()                        Its monthly equivalent
Delta(d)                   pol_loan_draw(d)                    Draw at month-end d
(available)                loan_avail_pp(d)                    Loan limit, pre-CI
(available)                loan_avail_ci_pp(d)                 Loan limit, post-CI
(none)                     pol_loan_util()                     Share of the limit drawn
(none)                     pol_loan_year()                     Anniversary of the draw
(none)                     policy_count()                      Pre-CI policies, or issued
l(0)                       pols_if_init()                      Count opening month 0
(none)                     pols_new_biz(t)                     Issued in month t
(none)                     pols_on_books()                     Lives on books at t = 0
l(t)                       pols_if(t)                          In force, start of month t
l0(t)                      pols_if_pre(t)                      In force and pre-CI
l1(t)                      pols_if_ci(t)                       In force and post-CI
(within-month)             pols_if_at(t, timing)               BEF_NB / BEF_DECR / ...
(survivorship)             ci_surv(t)                          Post-CI survival from t_entry
lp(t)                      pols_if_pay(t)                      In force and paying
(waived)                   pols_waived(t)                      Waived on 장해 50%+
(waived share)             waived_frac_init()                  Waived share carried in
C(t)                       pols_ci(t)                          CI accelerations in month t
C(t, s)                    pols_ci_in(t, reduced)              Entrants of month t's cohort
(cohorts held)             ci_cohorts_held()                   Cohorts carried in
(감액 cohorts held)        ci_cohorts_reduced_held()           감액 cohorts carried in
l1(0, s)                   pols_if_ci_init(j)                  Carried cohort's count
s (carried)                ci_cohort_s_init(j)                 Carried cohort's label
(flag, carried)            ci_cohort_reduced_init(j)           Carried cohort's 감액 flag
D(t)                       pols_death(t)                       Pre-CI deaths in month t
D'(t)                      pols_death_ci(t)                    Post-CI deaths in month t
S(t)                       pols_lapse(t)                       Pre-CI surrenders
S'(t)                      pols_lapse_ci(t)                    Post-CI surrenders
(exits to date)            pols_exit_cum(t)                    Exits, t_entry() to t
(running sum)              pols_exit_run(t)                    Exits summed in order
(carried error)            pols_exit_err(t)                    Its rounding, carried
G^m lp(t)                  premiums(t)                         Premium income
(by kind)                  claims(t, kind)                     Benefit outgo by kind
ec                         claim_expenses(t)                   Claim expense
(none)                     inflation_factor(t)                 Expense inflation, month t
E0, e(t)                   expenses(t)                         Acquisition and maintenance
c0, c_r                    commissions(t)                      Commission outgo
CF(t)                      net_cf(t)                           Net cash flow, income +
=========================  ==================================  ============================

.. rubric:: The acceleration, in one paragraph

On the first qualifying event the insurer pays ``a B(s)`` at the month-end ``s`` that closes
the month of the event, the contract does **not** terminate, the death benefit becomes
``max(r B(s), c V(d))`` at every later month-end ``d``, and the premium stops. The
contract's survival is a regulatory requirement and not a design choice: 감독규정
제7-60조제8호 forbids a contract to be extinguished while the risk it covers remains
effective [REG-R16]. **The complement is exact** — ``a + r = 1``, and
:func:`check_accel_complement` asserts it cohort by cohort — so the acceleration
redistributes one sum assured across two dates and never adds cover.

.. rubric:: Two states, and why the post-CI one is kept by cohort

:func:`pols_if_pre` and :func:`pols_if_ci` are the two states, and the second is carried
**by the policy month-end at which it accelerated**: a life accelerating in month ``t`` is
paid at month-end ``duration_mth(t) + 1`` and joins the cohort of that label at the start
of month ``t + 1``. The residual a post-CI policy carries was fixed at its own acceleration
date, at ``r`` times the 기본보험금 *then*, and the 기본보험금 grows with the account and with
the premiums paid, so the cohorts are not merged. Every post-CI cohort runs the same two
decrements, so the aggregates the cash flow needs, :func:`pols_if_ci`,
:func:`resid_nom_total_pp` and :func:`resid_db_total_pp`, are carried as recursions of their
own, and the cohorts are read one by one only inside :func:`resid_db_total_pp`'s loop, where
the 105% account floor sits between the least and the largest nominal, and inside
``claims(t, "DEATH_CI")``'s loop, where the loan does: no Cells is keyed by a month and a
cohort. A cohort's count in month
``t`` is its count where it joined the books times ``ci_surv(t)`` over :func:`ci_surv`
there: for a cohort carried in, its count at the valuation instant, :func:`pols_if_ci_init`,
at :func:`t_entry`; for one formed since, the entrants of the month it accelerated in,
:func:`pols_ci_in`, at the month after it. The first policy year's 감액 cohorts, each paid
``a f B(s)`` and leaving ``(1 - a f) B(s)``, carry the flag ``reduced``; and every sum over
the cohorts runs in :mod:`~.CI_KR_S`'s order, the 감액 cohorts first and then the full
ones, each by its label, those carried in before those formed since.

.. rubric:: Processing order

Within month ``t``, in this order **[std order]**: premium, acquisition expense,
maintenance expense and commission at the start of the month; then the CI transition; then
death among those who did not accelerate; then surrender among those who neither
accelerated nor died. A life accelerating in month ``t`` receives ``a B`` at the end of the
month and joins the post-CI cohort at the start of month ``t + 1``, so it is not exposed to
the residual death benefit until the following month, as in :mod:`~.CI_KR_S`; the 장해분류표
defers the assessment of a 중대한 뇌졸중 for twelve months after onset [S1 별표3], so a CI
claim and the death that may follow it are not simultaneous events on any grid.

.. rubric:: One policy value, three surrender values

There is a single ``V(d)`` in this model, :func:`pol_val_pp`, the 계약자적립액 of the
**표준형 twin** at month-end ``d``. The 해약환급금 is ``W(d) = max(V(d) - SC(d), 0)`` and the
amount payable is a multiplier on it: ``cv_pp(d) = k W(d)`` for a pre-CI policy inside the
납입기간, ``W(d)`` after it; ``cv_pp_ci(d) = W(d)`` for a post-CI policy at **every**
duration. **The suppression has two exits, 납입완료 and a CI/LTC 지급사유** [S2] [S4], and
:func:`check_cv_carve_out` asserts the consequence: a CI claimant is never worse off on
surrender than an unaccelerated policyholder at the same duration. The same carve-out
doubles the policy loan available at the acceleration date (:func:`loan_avail_ci_pp`), which
is published and never drawn on: the draw is off the pre-CI room, applied to post-CI
policies too, as in :mod:`~.CI_KR_S`, kept in both models.

.. rubric:: The pricing basis, and the recursions by policy year

:func:`pol_val_pp` is a prospective net level premium reserve on the point's 예정이율 and
the shipped tables, solved from :func:`epv_ben` and :func:`annuity_due` and asserted by
:func:`check_pol_val_roll_fwd`. Each of the three pricing recursions runs backward to the
end of cover, as :mod:`~.CI_KR_S`'s do, but **blocked by policy year**: a cell loops over
the months of its own policy year, from the next anniversary down, and recurses only at the
anniversary, so a cold read runs one cell a policy year deep, about a hundred at the longest
cover, where :mod:`~.CI_KR_S`'s ran one a month, the frame's length (KRLIB-SEC-PLAN.md §6.3,
*Decided* 3). Each loop forms :mod:`~.CI_KR_S`'s products in its order, so every value is
:mod:`~.CI_KR_S`'s to the bit. The recursion values the residual at its nominal ``r SA`` and
ignores both floors **[std]**, and runs on the **pricing** decrements, not the best-estimate
ones, as :mod:`~.CI_KR_S`'s does.

.. rubric:: Modules that are off in the base run

As in :mod:`~.CI_KR_S`, each a model point column: the **보험계약대출**, drawn on model point
7 at duration 12, its balance carried; the **표준형 lapse basis**; the **all-trigger
first-year 감액**, on model point 4; and the **best-estimate levers**, on model point 9,
which also carries the 110% residual floor multiple [S3]. The waiver's share is carried on
every point in force that carries the waiver.

.. rubric:: The contract's bounds

:mod:`~.CI_KR_S` enforces none of the product's bounds. :func:`proj_len` holds a point to
them, through lower-case References: an issue age from ``issue_age_min``, 15, to
``issue_age_max``, 60; a sum assured from ``sum_assured_min``, 10,000,000 won, to
``sum_assured_max``, 200,000,000; and a mortality table whose terminal age for the point's
sex is ``omega_age_max``, 110, or less. ``Data`` holds the menus to their sets, as it holds
each code: a 납입기간 of 15, 20, 25 or 30 years, 5 or 10 years on the 기본환급형 alone, to
age 55, 60, 65, 70, 75 or 80, or 전기납, the chassis's 종신납; a 선지급 비율 of 50% or
80%; and a residual floor multiple of 105% or 110% (``product-spec.md``). Each bound is an
int, but the sums assured, which are amounts and floats: set each as a whole number. No
formula but :func:`proj_len`'s refusals reads a bound.

.. rubric:: What is not modelled, and is named so that it is not mistaken for absent

As in :mod:`~.CI_KR_S`: 중도인출 and 추가납입 are arguments of the 기본보험금 definition
[S1 별표1 주7] held at **zero** in the projection, though a cohort carried in keeps the
nominal its claim was paid at, whatever they were then; 부활 and the 90-day 보장개시일 it
restarts, the 예정위험률 revision right, the 가지급제도, 감액, 연금전환 and the multi-pay CI
generation are outside this model; and so is any 요구자본.

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — premiums less claims, expenses and commission —
which is the notes' own sign and the library-wide one, so there is no outgo-positive
``liability_cf`` companion to publish.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda idx: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

def model_point():
    """The selected model point as a Series, row ``idx`` of *model_point_table_sec.csv*.

    This model's own table, which carries the in-force interface and the basis fixed at
    issue beside :mod:`~.CI_KR_S`'s columns, checked as :mod:`~.CI_KR_SEC.Data` reads it,
    for a reader who wants every column at once: a reporting cell (the Space docstring),
    which no projection cell reads.  Each attribute a formula reads has an accessor below,
    which reads its own ``Data`` vector instead.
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

    The sex effect on this product runs in **opposite directions** on price and on
    incidence, and a reader must not infer one from the other.  Female premium is
    0.808-0.872 of male across the published grid [S4], while at age 40 the three headline
    CI rates sum to 1.10 times the male ones [S3] — the excess being breast and thyroid
    cancer, which is exactly the exposure that broke the 2002 pricing [R1].  ``Data``
    refuses any other code, so :mod:`~.CI_KR_S`'s own refusal is never reached.  A
    reporting cell (the Space docstring), :mod:`~.CI_KR_S`'s, which returns the column as
    read, refusing any other value: no projection cell reads it here, and each reads
    ``Data``'s decode of the same column instead, :func:`sex_code`.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def sex_code():
    """The row of the mortality and incidence tables the sex selects, from
    ``Data.sex_code``: 0 for M, 1 for F.

    ``Data`` decodes the ``sex`` column into the row ``Data.mort_table_array``,
    ``Data.omega_age`` and ``Data.ci_incidence_array`` number the sexes by, and refuses a
    sex other than the two.
    """
    return int(data.sex_code()[idx])                                 # noqa: F821


def age_at_entry():
    """x: the 가입나이 at issue on **보험나이**, 15 to 60.

    보험나이 (*boheom nai*, insurance age) is 만나이 at the 계약일 with a fraction under
    six months discarded and six months or more rounded up, incrementing on each
    계약해당일 [S1 제26조] [REG-R25 제21조].  The 15-60 envelope is invariant across every
    CI source retrieved [S3] [S4] [R13]; :func:`proj_len` holds a point to it, and ``Data``
    refuses an age that is not a whole number, which ``int`` would cut without a word.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def sum_assured():
    """SA: the 보험가입금액 at issue, level for life.

    The envelope is ₩10,000,000 to ₩200,000,000, which :func:`proj_len` holds a point to,
    and the underwriting cap binds the **accelerated** exposure rather than the face amount
    [S3].  중도인출 and 추가납입 are held at zero in the projection **[std]**, so ``SA`` is also
    the 기본사망보험금 of [S1 별표1 주7].
    """
    return float(data.sum_assured()[idx])                            # noqa: F821


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the **pre-CI** policies in force then,
    before any month-0 event, :mod:`~.CI_KR_S`'s ``pols_if_pre(d)``, the 장해 50%+ waived
    subset among them: a post-CI policy is not counted here but in its cohort, a stock of
    its own beside this count, :func:`pols_if_ci_init` (KRLIB-SEC-PLAN.md §6.3; §9 item 13).
    So a point of claimants alone counts 0 here and carries its cohorts.  Any other point
    counts the policies it issues.  Either way the count enters the projection once:
    through :func:`pols_if_init` for the first, as :func:`pols_new_biz` in the issue month
    for the second.  It is the one weight on every flow from the pre-CI policies.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def pols_if_init():
    """l at t = 0: the policies in force as month 0 opens, before its decrements.

    On a point in force at ``t = 0`` (``duration_mth_init() > 0``), the pre-CI policies
    carried in, ``policy_count()``, and the post-CI policies of every cohort carried in,
    ``pols_if_ci(t_entry())``; 0 on a point issued at or after the valuation date, whose
    policies enter through :func:`pols_new_biz` in the issue month instead, as in
    ``basiclife.BasicTerm_SE``.  So on a point issued at ``t = 0`` this is 0, and
    ``pols_if(0)`` is the issued count; and ``pols_if_at(t_entry(), "BEF_NB")`` is this on
    every point.
    """
    if duration_mth_init() <= 0:
        return 0.0
    return policy_count() + pols_if_ci(t_entry())


def prem_term():
    """m: the 납입기간 in years, as entered on the model point; 0 for 전기납.

    20년납 on the anchor, which is the term every published Korean CI rate card and every
    해약환급금 illustration in the source set is quoted on [S3] [S4], and which puts
    납입완료 at attained age 60 — well inside the CI cover period, so the surrender-value
    step and the acceleration can be observed separately.  The menu runs 5 to 30년납 in
    fives and 55 to 80세납, with 5년납 and 10년납 offered on the 기본환급형 only [S4]; 0 is
    the chassis's 종신납, on which the suppressed period runs for life.  ``Data`` holds the
    term to that menu.
    """
    return int(data.prem_term()[idx])                                # noqa: F821


def prem_period():
    """m: the effective 납입기간, and the duration at which the suppression would end.

    :func:`prem_term` but on a 전기납 point, ``prem_term`` 0, where it is the whole cover,
    :func:`proj_years`: the chassis admits a 종신납 form on which the suppressed period runs
    for life.
    """
    return prem_term() if prem_term() > 0 else proj_years()


def prem_period_mths():
    """12 m: the 납입기간 in **months**, the unit the monthly grid steps in.

    The paying months are the policy months ``0 … prem_period_mths() - 1`` and 납입완료
    falls at the 계약해당일 ``d = prem_period_mths()``, on the policy clock, wherever the
    valuation date falls.  The 납입기간 itself is a contractual term quoted in **years**;
    this cells multiplies it out and is the only place the projection needs the product.
    """
    return 12 * prem_period()


def prem_end():
    """The **number** of policy years in which a premium is actually due.

    ``prem_period()``, so the paying months are the policy months ``0 …
    prem_period_mths() - 1`` and 납입완료 falls at the 계약해당일 ``d =
    prem_period_mths()``.  Nothing else about the contract stops there: maintenance expense,
    death cover, CI cover to 100세 and the account value all continue.
    """
    return prem_period()


def premium_pp():
    """G: the level annual gross premium per policy, the model point's column.

    Level and guaranteed for the whole of 납입기간, subject only to the statutory
    예정위험률 revision right from five years, which, where it bites, is applied by
    **reducing the benefit or the sum assured** rather than by raising the premium [S3].
    On the anchor cell the value is **sourced**: ₩306,740 a month is published for 남 40,
    80% 선지급형, [S4]'s widest cover menu, the reduced-surrender form, 1억원, 20년납, 월납,
    net of the 고액계약할인, and the annual figure is twelve times it **[std]** [S4].  On
    the other cells it is :mod:`~.CI_KR_S`'s own net premium grossed up by the loading the
    anchor implies, times a published form factor **[std]**.  A term of the contract, fixed
    at issue, read from the model point on every point alike.
    """
    return float(data.premium_annual()[idx])                         # noqa: F821


def premium_mth_pp():
    """G^m: the level **monthly** gross premium, the instalment the projection collects.

    ``premium_pp() / 12``, which on the anchor cell returns the published ₩306,740 a month
    exactly [S4].  The annual column survives because a Korean commission scale is written
    in annual units and :func:`commissions` reads it.  No modal loading is applied in either
    direction **[std]**.
    """
    return premium_pp() / 12.0


def accel_rate():
    """a: the 선지급 비율, the fraction of the 기본보험금 the CI benefit pays.

    0.80 on the composite, 0.50 as a model point flag; both appear together in every
    complete 약관 retrieved [S1] [S2] [S3] [S4] [S5] [S6], and ``Data`` holds the column to
    the two.  **Paid once only across the whole trigger set** — eight 중대한 질병, four
    중대한 수술, 중대한 화상 및 부식 and 장기요양상태 — so ``ci_rate`` is a first-event rate
    and not a sum of marginal incidences [S1 별표1] [R1].  The 100% form one carrier sells
    is excluded because it is not a pure acceleration: it extinguishes the death benefit and
    replaces it with a separately funded 유족위로금 [S4].
    """
    a = float(data.accel_rate()[idx])                                # noqa: F821
    if not 0.0 < a < 1.0:
        raise ValueError("accel_rate must lie strictly between 0 and 1")
    return a


def resid_rate():
    """r = 1 - a: the residual death fraction, the exact complement of the acceleration.

    ``80 + 20 = 100`` and ``40 + 60 = 100`` exactly [S1] [S2].  **The acceleration never
    adds cover**, and keeping ``r`` as the arithmetic complement rather than as a second
    model point column is what makes that unfalsifiable here;
    :func:`check_accel_complement` asserts it against the 기본보험금 cohort by cohort.
    """
    return 1.0 - accel_rate()


def resid_floor_mult():
    """c: the 계약자적립금 multiple flooring the post-CI death benefit.

    1.05 at [S1 별표1 주8], 1.10 at [S3]'s older universal version of the same product, so
    it is a carrier and vintage parameter, carried as a model point column, which ``Data``
    holds to the two.  The clause reads 「CI/LTC보험금 지급사유 발생당시의 기본보험금의
    20%와 … 계약자적립금의 105% 중 큰 금액」, which is why the residual is a **growing**
    quantity and not the stated complement.
    """
    return float(data.resid_floor_mult()[idx])                       # noqa: F821


def cv_floor_ratio():
    """k: the 저해지환급형 suppression factor applied to the 표준형 twin's 해약환급금.

    1.00 표준형 / 기본환급형, 0.50 저해지환급형, 0.00 무해지환급형.  [S2] states the grades
    it offers in terms, and 0.50 is taken because it is the modal fraction on the chassis
    **[std]**.  The suppression is a **regulatory dispensation**: 감독규정 제7-66조제4항
    permits an insurer to pay less than the 별표-14 floor only where the premium was
    calculated on a 최적해지율 [REG-R19] [REG-R27].  ``Data`` holds it from 0 to 1, so
    :mod:`~.CI_KR_S`'s own refusal is never reached.
    """
    k = float(data.cv_floor_ratio()[idx])                            # noqa: F821
    if not 0.0 <= k <= 1.0:
        raise ValueError("invalid cv_floor_ratio")
    return k


def first_year_scope():
    """The scope of the first-year 감액: ``breast`` (the composite) or ``all``.

    Two designs are in the sources and they differ in **scope, not in depth** — both halve.
    [S1] and [S2] reduce only for breast cancer and only in the first policy year, so an
    80% form pays 40% and the death benefit's complement rises to 60% [S1 별표1] [S2 별표1].
    [S4]'s GI product halves **every** trigger in the first year, carving back only a
    중대한 화상 및 부식 claim on its widest menu [S4].  ``Data`` refuses any other code.  A
    reporting cell (the Space docstring), :mod:`~.CI_KR_S`'s, which returns the column as
    read, refusing any other value: :func:`ci_reduced_share_at` and :func:`proj_len` read
    ``Data``'s decode of the same column instead, :func:`is_scope_all`.
    """
    v = model_point()["first_year_scope"]
    if v not in ("breast", "all"):
        raise ValueError("invalid first_year_scope")
    return v


def is_scope_all():
    """Whether the first-year 감액 takes every trigger, ``first_year_scope`` ``all``, from
    ``Data.is_scope_all``.

    ``Data`` decodes the ``first_year_scope`` column as :mod:`~.CI_KR_S`'s
    ``first_year_scope() == "all"`` compares it, and refuses a scope other than ``breast``
    and ``all``.
    """
    return bool(data.is_scope_all()[idx])                            # noqa: F821


def breast_share():
    """The share of 중대한 암 incidence attributable to breast cancer **[std]**.

    0.268 for females and 0.005 for males, calibrated on the national cancer registry
    [REG-R40]: 유방 29,871 cases in 2023 against female cases of 137,487 less the 19.0% of
    the female burden that is 갑상선, which 중대한 암 excludes as C73.  Read only in the first
    policy year of a ``breast`` point; :func:`proj_len` refuses either share outside 0 to 1
    on the points that read it, and not finite on every point.  The sex is ``Data``'s
    decode, :func:`sex_code`, 1 for F, where :mod:`~.CI_KR_S` compares ``sex() == "F"``.
    """
    return breast_share_f if sex_code() == 1 else breast_share_m     # noqa: F821


def lapse_basis():
    """The surrender basis: ``log_linear`` (the 원칙모형) or ``table`` (the 표준형 curve).

    The IFRS17 주요 계리가정 가이드라인 of 2024-11-07 adopts a **로그-선형 모형** as the
    원칙모형 for 무·저해지 lapse rates, converging to 0.1% at 납입완료 with a 0.8%
    post-완납 ultimate [REG-R27] [R3].  The suppressed model points run it; the 기본환급형
    points run the 표준형 duration curve in ``lapse_table.csv``.  ``Data`` refuses any other
    code.  A reporting cell (the Space docstring), :mod:`~.CI_KR_S`'s, which returns the
    column as read, refusing any other value: :func:`lapse_rate` and
    :func:`lapse_rate_ult` read ``Data``'s decode of the same column instead,
    :func:`is_log_linear`.
    """
    v = model_point()["lapse_basis"]
    if v not in ("log_linear", "table"):
        raise ValueError("invalid lapse_basis")
    return v


def is_log_linear():
    """Whether the surrender basis is the 원칙모형, ``lapse_basis`` ``log_linear``, from
    ``Data.is_log_linear``.

    ``Data`` decodes the ``lapse_basis`` column as :mod:`~.CI_KR_S`'s ``lapse_basis() ==
    "log_linear"`` compares it, and refuses a basis other than ``log_linear`` and
    ``table``.
    """
    return bool(data.is_log_linear()[idx])                           # noqa: F821


def mort_be_factor():
    """The multiplier turning the shipped valuation mortality into the projection basis.

    1.00 on every shipped point but 9, so the base run is a **valuation-basis run and not
    a best estimate** [R1].  Claims move proportionately with it; the terminal rate is held
    at 1 whatever it is set to.  ``Data`` holds it a number, 0 or more, and
    :func:`proj_len` refuses a point on which, with :func:`mort_ci_factor`, the post-CI
    annual mortality reaches 1 inside CI cover.
    """
    return float(data.mort_adj()[idx])                               # noqa: F821


def ci_be_factor():
    """The same lever on the CI decrement; 1.00 on every shipped point but 9 **[std]**.

    Held apart from :func:`mort_be_factor` because the two margins are not the same size:
    the mortality basis is a life table and the CI basis is a morbidity table built on six
    disclosed numbers.  0.75 on model point 9 [R1].  ``Data`` holds it a number, 0 or more.
    """
    return float(data.ci_adj()[idx])                                 # noqa: F821


def mort_ci_factor():
    """The multiplier on mortality after a CI event **[std]**; 3.00 in the base run.

    **The CI and death decrements are not independent competing risks**: there is no
    survival period anywhere in a Korean CI contract [R1], so a fraction of what would be a
    death claim on an ordinary 종신보험 is a CI claim here followed shortly by a residual
    death claim.  No Korean post-CI mortality is published; 3.00 is a standardization on
    the registry's own survival data [REG-R40].  It is the pricing basis of the residual,
    :func:`epv_resid`, and the projection's post-CI lever both, one column, as in
    :mod:`~.CI_KR_S` (KRLIB-SEC-PLAN.md §6.3, *Decided* 5), so a best-estimate change to
    post-CI mortality moves the contractual account; model point 9 runs it at 2.00.
    """
    return float(data.mort_ci_factor()[idx])                         # noqa: F821


def waiver_rate(t):
    """The **annual** 납입면제 rate on the **장해 50%+** limb alone, in month t **[std]**.

    [S1] waives all future 기본보험료 on either a 장해지급률 of 50% or more, **or** any
    CI/LTC 지급사유 [S1 별표1 주4]; the second limb is implicit in the post-CI state, which
    pays no premium at all, so what is left is the first.  0.03% a year during the 납입기간
    on every shipped point but 9, which runs 0.05% **[std]**.  A waived policy stays pre-CI,
    keeps its full death cover and accrues surrender value on the full premium scale.
    Zero once no premium is due, from the policy month ``prem_period_mths()``, and outside
    cover.  Its monthly companion is :func:`waiver_rate_mth`.
    """
    if not is_active(t) or duration_mth(t) >= prem_period_mths():
        return 0.0
    return float(data.waiver_rate()[idx])                            # noqa: F821


def pol_loan_util():
    """The fraction of the available 보험계약대출 drawn; 0 in the base run **[std]**.

    There is no public Korean take-up data of any kind, so the level is a model point input
    and the contractual limit in :func:`loan_avail_pp` binds it whatever it is set to.
    ``Data`` holds it from 0 to 1.  Model point 7 draws half the available amount at
    duration 12, inside the 납입기간.
    """
    return float(data.pol_loan_util()[idx])                          # noqa: F821


def pol_loan_year():
    """The **anniversary** at which the 보험계약대출 is drawn; 0 for no draw.

    An elapsed count of completed policy years — duration 12 on model point 7 — on the
    policy clock: the draw falls at the 계약해당일, the month-end ``d = 12 *
    pol_loan_year()``, wherever the valuation date falls.  ``Data`` refuses a year that is
    not a whole number, 0 or more.
    """
    return int(data.pol_loan_year()[idx])                            # noqa: F821


def omega_age():
    """omega: the terminal age of the mortality table, the first age at which q = 1.

    110 on the shipped construction, for both sexes **[std]**.  The 제10회 경험생명표's
    terminal age is not published [REG-R33] [REG-R34], so the horizon is a stated property
    of the constructed table.  Read once ``Data.mort_age_first`` has checked the table,
    which holds each sex to a rate of 1; :func:`proj_len` refuses a terminal age past
    ``omega_age_max``, 110, the last age the compiled model's caches are sized from.  The
    least such age, whatever order the file holds its rows in, where :mod:`~.CI_KR_S` takes
    the first row in the file's order.  From ``Data.omega_age``, the sex's terminal age,
    which ``Data`` finds once for each sex where :mod:`~.CI_KR_S` found it in every call
    with pandas.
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
    """The policy month cover ends at: :mod:`~.CI_KR_S`'s frame from issue, ``12 T_y``.

    ``12 proj_years()``: 852 on the anchor cell, a 보험나이-40 life to the table's terminal
    age 110.  The last covered month is ``duration_mth(t) = end_mth() - 1``, in which the
    terminal year's uniform spread reaches a rate of 1, and :func:`is_active` is false from
    ``end_mth()`` on.  It is also the last month-end of the values, ``d = end_mth()``.
    """
    return 12 * proj_years()


def proj_len():
    """The number of months from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``: 852 for the anchor cell issued at ``t = 0``, 839
    for it in force 13 months, and the frame from issue plus ``k`` for a point issued ``k``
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
      residual or fail them all; and ``loan_cap_rate``, ``net_prem_ratio``,
      ``surr_chg_rate``, ``surr_chg_coef_cap``, ``surr_chg_sa_rate``,
      ``surr_chg_years_cap``, ``ci_cover_end_age``, ``ci_wait_days``, ``first_year_factor``,
      ``breast_share_m``, ``breast_share_f``, ``lapse_ll_first``, ``lapse_ll_target``,
      ``lapse_post_paidup``, ``lapse_ci_factor`` or ``comm_renewal_rate`` not finite, on
      every point: each read by a whole kind of point alone, or read as another value by a
      floor or a clamp;
    * a point the contract does not issue: an issue age below ``issue_age_min``, 15, or
      above ``issue_age_max``, 60; and a sum assured below ``sum_assured_min``,
      10,000,000, or above ``sum_assured_max``, 200,000,000.  ``Data`` refuses a 납입기간,
      a 선지급 비율 or a floor multiple the contract does not write, as it refuses a code
      outside its set;
    * a mortality table whose terminal age for the point's sex is past ``omega_age_max``,
      110, the last age the compiled model's caches are sized from: a longer table would
      project a frame past them;
    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * on every point alike, a Reference off its domain, each a domain chosen:
      ``surr_chg_years_cap`` or ``surr_chg_coef_cap`` not a whole number of years, 0 or
      more; ``net_prem_ratio``, ``surr_chg_rate`` or ``surr_chg_sa_rate`` below 0, an
      amount or a share of one below nothing; ``ci_cover_end_age`` not a whole age, 0 or
      more, or past the incidence table's last age plus one, where CI cover would read
      rates the table lacks; ``ci_wait_days`` not a whole number of days, 0 or more; and
      ``lapse_ci_factor`` below 0;
    * a 납입기간 that does not end before cover does, ``12 m`` at or past :func:`end_mth`,
      on which :mod:`~.CI_KR_S` reads its annuity past the table; a CI cover that does not
      end before cover does, :func:`ci_cover_end` at or past :func:`end_mth`, the terminal
      age below ``ci_cover_end_age``, where cover's last month's accelerations would enter
      the post-CI count past the frame and leave the books by no decrement (M5's review,
      finding 2); and a loan drawn past cover, which :mod:`~.CI_KR_S` projects as none;
    * on a loan point, a ``loan_cap_rate`` outside 0 to 1, a share of the value;
    * on a loan point valued past its draw, a balance carried in, :func:`loan_pp_init`,
      above a won where the draw lent nothing, the payable value at its month-end,
      ``cv_pp(12 pol_loan_year())``, being 0: under any cap and any history of the loan
      rate, a draw off a value of 0 lends nothing (JPLIB-SEC-PLAN.md §4, *Settled by
      WholeLife's E step*; M5's review, finding 1);
    * on a point whose first policy year is at or after the valuation date, or that
      carries a cohort paid in it, whose claim month the last refusal reads the first
      year's References at, a ``first_year_factor`` outside 0 to 1, a reduction's share,
      and on such a ``breast`` point the ``breast_share`` of its sex outside 0 to 1; on a
      ``log_linear`` point, a ``lapse_ll_first`` or ``lapse_ll_target`` outside above 0
      to 1, whose ratio the curve takes the logarithm of, or a ``lapse_post_paidup``
      outside 0 to 1: each a domain chosen, a probability's or a share's range;
    * a point whose post-CI annual surrender rate, ``lapse_ci_factor`` times the ultimate,
      or whose post-CI annual mortality, ``mort_adj`` times ``mort_ci_factor`` times the
      table rate, at an attained age inside CI cover, reaches 1: the year's monthly rate
      then ends on exactly 1, :func:`ci_surv` reaches 0, and :mod:`~.CI_KR_S`'s closed form
      reads every cohort formed after it as empty while its aggregate carries them
      (KRLIB-SEC-PLAN.md §6.3, *Decided* 6), CI cover ending before the terminal age;
    * a post-CI cohort carried in ``ci_cohort_sec.csv`` whose label, the month-end its
      acceleration was paid at, is past CI cover, ``ci_cover_end()``: no claim is paid
      after cover ends.  ``Data`` refuses a cohort formed after the valuation date, or a
      감액 cohort past the first policy year;
    * a carried cohort at a label :mod:`~.CI_KR_S` leaves empty, by its reduced share of
      the claim month, :func:`ci_reduced_share_at`: a full cohort where that share is 1,
      every first-year claim of an ``all`` point below a ``first_year_factor`` of 1, and a
      감액 cohort where it is 0, the 90-day wait on a ``breast`` point, a factor of 1 or
      more, a breast share of 0 (M5's review, finding 3).

    Every report and check reads this cell first, so no point outside them is projected.
    They are the contract the compiled model's caches are sized from: a cover of at most
    1,152 months from issue, from ``issue_age_min``, 15, to the terminal age
    ``omega_age_max``, 110, and ``Data.future_horizon_mth``, 120 months, so a frame of
    1,272 months.  A point without a module reads none of its References, and projects
    whatever finite numbers they are, the first rule refusing the rest on every point.  A
    refusal prints a Reference as the compiled model holds it, a rate, an amount or a
    computation parameter as a float and an age or a bound as an int, so that the message
    is the same in both.  Of the References whose message prints them as an int,
    ``ci_cover_end_age``, ``surr_chg_coef_cap`` and ``surr_chg_years_cap`` are floats,
    100.0, 20.0 and 7.0, which the compiled model holds as set, so that a fraction is
    refused in both engines, where an int would be cut as it is set and project on the cut
    value; each is printed as the whole number it must be (JPLIB-SEC-PLAN.md §4, *Settled
    by Term's C step*).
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
    if not loan_cap_rate - loan_cap_rate == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: loan_cap_rate must be a finite number, "
                         f"not {float(loan_cap_rate)}")              # noqa: F821
    if not net_prem_ratio - net_prem_ratio == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: net_prem_ratio must be a finite number, "
                         f"not {float(net_prem_ratio)}")             # noqa: F821
    if not surr_chg_rate - surr_chg_rate == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_rate must be a finite number, "
                         f"not {float(surr_chg_rate)}")              # noqa: F821
    if not surr_chg_coef_cap - surr_chg_coef_cap == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_coef_cap must be a finite "
                         f"number, not {float(surr_chg_coef_cap)}")  # noqa: F821
    if not surr_chg_sa_rate - surr_chg_sa_rate == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_sa_rate must be a finite number, "
                         f"not {float(surr_chg_sa_rate)}")           # noqa: F821
    if not surr_chg_years_cap - surr_chg_years_cap == 0.0:           # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_years_cap must be a finite "
                         f"number, not {float(surr_chg_years_cap)}")  # noqa: F821
    if not ci_cover_end_age - ci_cover_end_age == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id()}: ci_cover_end_age must be a finite number, "
                         f"not {float(ci_cover_end_age)}")           # noqa: F821
    if not ci_wait_days - ci_wait_days == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: ci_wait_days must be a finite number, "
                         f"not {float(ci_wait_days)}")               # noqa: F821
    if not first_year_factor - first_year_factor == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: first_year_factor must be a finite "
                         f"number, not {float(first_year_factor)}")  # noqa: F821
    if not breast_share_m - breast_share_m == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: breast_share_m must be a finite number, "
                         f"not {float(breast_share_m)}")             # noqa: F821
    if not breast_share_f - breast_share_f == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: breast_share_f must be a finite number, "
                         f"not {float(breast_share_f)}")             # noqa: F821
    if not lapse_ll_first - lapse_ll_first == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_ll_first must be a finite number, "
                         f"not {float(lapse_ll_first)}")             # noqa: F821
    if not lapse_ll_target - lapse_ll_target == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_ll_target must be a finite number, "
                         f"not {float(lapse_ll_target)}")            # noqa: F821
    if not lapse_post_paidup - lapse_post_paidup == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_post_paidup must be a finite "
                         f"number, not {float(lapse_post_paidup)}")  # noqa: F821
    if not lapse_ci_factor - lapse_ci_factor == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_ci_factor must be a finite number, "
                         f"not {float(lapse_ci_factor)}")            # noqa: F821
    if not comm_renewal_rate - comm_renewal_rate == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_renewal_rate must be a finite "
                         f"number, not {float(comm_renewal_rate)}")  # noqa: F821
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
    if not (surr_chg_years_cap >= 0 and surr_chg_years_cap % 1 == 0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_years_cap must be a whole number "
                         f"of years, 0 or more, not "
                         f"{float(surr_chg_years_cap)}")             # noqa: F821
    if not (surr_chg_coef_cap >= 0 and surr_chg_coef_cap % 1 == 0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_coef_cap must be a whole number "
                         f"of years, 0 or more, not "
                         f"{float(surr_chg_coef_cap)}")              # noqa: F821
    if not net_prem_ratio >= 0.0:                                    # noqa: F821
        raise ValueError(f"point_id {point_id()}: net_prem_ratio must be a number, 0 or "
                         f"more, not {float(net_prem_ratio)}")       # noqa: F821
    if not surr_chg_rate >= 0.0:                                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_rate must be a number, 0 or "
                         f"more, not {float(surr_chg_rate)}")        # noqa: F821
    if not surr_chg_sa_rate >= 0.0:                                  # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_sa_rate must be a number, 0 or "
                         f"more, not {float(surr_chg_sa_rate)}")     # noqa: F821
    top = data.ci_age_last() + 1                                     # noqa: F821
    if not (ci_cover_end_age >= 0 and ci_cover_end_age % 1 == 0      # noqa: F821
            and ci_cover_end_age <= top):                            # noqa: F821
        raise ValueError(f"point_id {point_id()}: ci_cover_end_age must be a whole age, 0 "
                         f"or more and at most ci_incidence_table.csv's last age plus "
                         f"one, {top}, not {float(ci_cover_end_age)}")  # noqa: F821
    if not (ci_wait_days >= 0 and ci_wait_days % 1 == 0):            # noqa: F821
        raise ValueError(f"point_id {point_id()}: ci_wait_days must be a whole number of "
                         f"days, 0 or more, not {float(ci_wait_days)}")  # noqa: F821
    if not lapse_ci_factor >= 0.0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_ci_factor must be a number, 0 or "
                         f"more, not {float(lapse_ci_factor)}")      # noqa: F821
    if prem_term() > 0 and prem_period_mths() >= end_mth():
        raise ValueError(
            f"point_id {point_id()}: the premium term, {prem_term()} years, does not end "
            f"before cover does, at policy month {end_mth()}")
    if ci_cover_end() >= end_mth():
        raise ValueError(
            f"point_id {point_id()}: CI cover, to ci_cover_end_age, "
            f"{int(ci_cover_end_age)}, does not end before cover does, at the mortality "
            f"table's terminal age for the point's sex, {omega_age()}: the accelerations "
            f"of cover's last month would enter the post-CI count past the "
            f"frame")                                                # noqa: F821
    if (pol_loan_util() > 0.0 and pol_loan_year() > 0
            and 12 * pol_loan_year() >= end_mth()):
        raise ValueError(
            f"point_id {point_id()}: the loan is drawn at policy month-end "
            f"{12 * pol_loan_year()}, past cover, which ends at policy month "
            f"{end_mth()}")
    if pol_loan_util() > 0.0 and pol_loan_year() > 0:
        if not (loan_cap_rate >= 0.0 and loan_cap_rate <= 1.0):      # noqa: F821
            raise ValueError(f"point_id {point_id()}: loan_cap_rate must be a number from 0 "
                             f"to 1, not {float(loan_cap_rate)}")    # noqa: F821
    draw = 12 * pol_loan_year()
    if (pol_loan_util() > 0.0 and pol_loan_year() > 0 and duration_mth_init() > draw
            and not cv_pp(draw) > 0.0 and not loan_pp_init() <= 1.0):
        raise ValueError(
            f"point_id {point_id()}: loan_pp_init, {loan_pp_init():.2f}, is carried from the "
            f"draw at policy month-end {draw}, which lent nothing, the payable value there "
            f"being 0")
    first_year = 1 if duration_mth_init() < 12 else 0
    for j in range(1, ci_cohorts_held() + 1):
        if ci_cohort_s_init(j) <= 12:
            first_year = 1
    if first_year == 1:
        if not (first_year_factor >= 0.0 and first_year_factor <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: first_year_factor must be a number "
                             f"from 0 to 1, not {float(first_year_factor)}")  # noqa: F821
        if not is_scope_all() and sex_code() == 1:
            if not (breast_share_f >= 0.0 and breast_share_f <= 1.0):  # noqa: F821
                raise ValueError(f"point_id {point_id()}: breast_share_f must be a number "
                                 f"from 0 to 1, not {float(breast_share_f)}")  # noqa: F821
        if not is_scope_all() and sex_code() == 0:
            if not (breast_share_m >= 0.0 and breast_share_m <= 1.0):  # noqa: F821
                raise ValueError(f"point_id {point_id()}: breast_share_m must be a number "
                                 f"from 0 to 1, not {float(breast_share_m)}")  # noqa: F821
    if is_log_linear():
        if not (lapse_ll_first > 0.0 and lapse_ll_first <= 1.0):     # noqa: F821
            raise ValueError(f"point_id {point_id()}: lapse_ll_first must be a number above "
                             f"0 and at most 1, not {float(lapse_ll_first)}")  # noqa: F821
        if not (lapse_ll_target > 0.0 and lapse_ll_target <= 1.0):   # noqa: F821
            raise ValueError(f"point_id {point_id()}: lapse_ll_target must be a number above "
                             f"0 and at most 1, not {float(lapse_ll_target)}")  # noqa: F821
        if not (lapse_post_paidup >= 0.0 and lapse_post_paidup <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: lapse_post_paidup must be a number "
                             f"from 0 to 1, not {float(lapse_post_paidup)}")  # noqa: F821
    if not min(lapse_ci_factor * lapse_rate_ult(), 1.0) < 1.0:       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the post-CI annual surrender rate, lapse_ci_factor "
            f"times the ultimate rate, reaches 1, where CI_KR_S's cohort closed form "
            f"would read every cohort formed after it as empty")
    y = x
    while y < ci_cover_end_age:                                      # noqa: F821
        q = min(mort_rate_at_age(y) * mort_be_factor(), 1.0)
        if not min(q * mort_ci_factor(), 1.0) < 1.0:
            raise ValueError(
                f"point_id {point_id()}: the post-CI annual mortality, mort_adj times "
                f"mort_ci_factor times the table rate, reaches 1 at attained age {y}, "
                f"inside CI cover, which ends at ci_cover_end_age, "
                f"{int(ci_cover_end_age)}: CI_KR_S's cohort closed form would read every "
                f"cohort formed after it as empty")                  # noqa: F821
        y = y + 1
    last = data.ci_cohort_last()[idx]                                # noqa: F821
    if last > ci_cover_end():
        raise ValueError(
            f"point_id {point_id()}: ci_cohort_sec.csv carries a cohort paid at policy "
            f"month-end {int(last)}, past CI cover, which ends at policy month "
            f"{ci_cover_end()}")
    for j in range(1, ci_cohorts_held() + 1):
        label = ci_cohort_s_init(j)
        reduced = ci_cohort_reduced_init(j)
        if (reduced == FULL and label <= 12                          # noqa: F821
                and ci_reduced_share_at(label - 1) >= 1.0):
            raise ValueError(
                f"point_id {point_id()}: ci_cohort_sec.csv carries a full cohort paid "
                f"at policy month-end {label}, where CI_KR_S pays every claim of the "
                f"month at the reduced first-year rate")
        if reduced != FULL and not ci_reduced_share_at(label - 1) > 0.0:  # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: ci_cohort_sec.csv carries a 감액 cohort paid at "
                f"policy month-end {label}, where CI_KR_S's reduced share of the "
                f"month's claims is 0")
    return n


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 13 for the anchor cell in force in its second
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
    ``k`` months later.  It is the base of every recursion of ``t``: the counts, the
    post-CI survival, the nominals' running total and bounds, and the exits' running total
    open there, from the opening state, and none reads a month before it.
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
    """The month-end the loan opens at: ``max(duration_mth_init(), 0)``.

    The policy month-end at the valuation date on a point in force, ``d =
    duration_mth``, and issue, ``d = 0``, on a point issued at or after the valuation
    date.  The 보험계약대출 balance, a chain of the month-end, opens there from the balance
    the point carries, :func:`loan_pp_init`, 0 at issue as :mod:`~.CI_KR_S`'s is; the loan's
    check runs from it.  A month-end before it is history the point does not carry.  Every
    other value is a closed form of the month-end, read at any month-end of cover.
    """
    return max(duration_mth_init(), 0)


def waived_frac_init():
    """The 장해 50%+ 납입면제 share of the pre-CI count at the valuation instant.

    :mod:`~.CI_KR_S`'s ``pols_waived(d) / pols_if_pre(d)``, read from the model point: the
    waived subset is ``waived_frac_init() * policy_count()`` as month 0 opens.  A share, so
    it moves with no count, and the count it is a share of is ``policy_count``.  Only
    :func:`pols_if_pay` reads the waived count, and only inside the 납입기간; it rolls on past
    납입완료 as :mod:`~.CI_KR_S`'s does.  ``Data`` holds it from 0 to 1, and 0 on a point
    not yet in force and where ``waiver_rate`` is 0, no policy ever entering the subset.
    """
    return float(data.waived_frac_init()[idx])                       # noqa: F821


def loan_pp_init():
    """L at the valuation instant: the 보험계약대출 balance carried into month 0.

    :mod:`~.CI_KR_S`'s ``loan_pp(d - 1)``, read from the model point: the balance at the
    month-end ``d`` with the interest accrued to it, before any draw made there, from which
    :func:`loan_pp` forms the balance month 0's benefits are netted by.  One balance per
    policy, pre-CI and post-CI alike, as :mod:`~.CI_KR_S`'s is.  History: compounded since
    the draw at the loan rate of the months it ran, which a rate revised since would not
    rebuild (K14).  ``Data`` holds it a number, 0 or more, and 0 on a point not yet in
    force, on a point with no loan or valued at or before its draw's month-end, which is
    then month 0's event or a later one, and on a 무해지 point whose draw fell inside 납입기간 or
    on 전기납, there having been no value to lend against; and :func:`proj_len` holds it to
    a won where the draw lent nothing, the payable value at its month-end being 0.
    """
    return float(data.loan_pp_init()[idx])                           # noqa: F821


def prem_int_rate():
    """i: the 예정이율, the point's own, fixed at issue.

    2.50% on every shipped point, :mod:`~.CI_KR_S`'s Reference of this name, which holds one
    rate for the whole block; here a model point column (KRLIB-SEC-PLAN.md §6.3, *Decided*
    4; §9 item 11).  It fixes the net premium and so the account, the 기본보험금, both
    floors, every surrender value and the floor's crossing.  No CI-specific pricing rate
    later than 2011 was retrieved: 연복리 4.0% on a January 2011 CI product [S3] and about
    2.75% on a 2019 종신 illustration basis [S4], and the chassis reads 2.25% to 2.75% off
    2021-2025 documents.  ``Data`` holds it a number, 0 or more.
    """
    return float(data.prem_int_rate()[idx])                          # noqa: F821


def i_loan():
    """i_L: the 보험계약대출이율, the point's own, ``예정이율 + 1.5%``.

    4.00% on every shipped point, :mod:`~.CI_KR_S`'s Reference of this name; here a model
    point column, the point's, as its 예정이율 is (KRLIB-SEC-PLAN.md §6.3, *Decided* 4).  The
    balance accrues at it from the valuation date; what it accrued at before is in
    :func:`loan_pp_init`.  ``Data`` holds it a number, 0 or more.
    """
    return float(data.i_loan()[idx])                                 # noqa: F821


def ci_cohorts_held():
    """The number of post-CI cohorts the point carries in ``ci_cohort_sec.csv``.

    Each a cohort holding lives at the valuation instant (KRLIB-SEC-PLAN.md §6.3, *Decided*
    1), 0 on a point not yet in force and on one whose post-CI policies have all left.
    From ``Data.ci_cohort_count``, the point's element.
    """
    return int(data.ci_cohort_count()[idx])                          # noqa: F821


def ci_cohorts_reduced_held():
    """How many of the cohorts the point carries are first-year 감액 cohorts.

    They come first in the companion's order, :mod:`~.CI_KR_S`'s, so the point's cohorts
    ``j = 1 .. ci_cohorts_reduced_held()`` are 감액 cohorts and the rest full ones.  From
    ``Data.ci_cohort_reduced_count``, the point's element.
    """
    return int(data.ci_cohort_reduced_count()[idx])                  # noqa: F821


def ci_cohort_s_init(j):
    """The ``j``-th post-CI cohort carried in: its label, the policy month-end its
    acceleration was paid at.

    The companion's ``s``, from ``Data.ci_cohort_s``, its one reader, at the point's row
    and ``j``, the point's cohorts counted in :mod:`~.CI_KR_S`'s order, as
    :func:`pols_if_ci_init` counts them.  :func:`proj_len` reads it, to hold the cohorts
    the point carries to a month :mod:`~.CI_KR_S` could form them in, so it does not ask
    :func:`proj_len` first; a ``j`` outside the point's cohorts, which the array holds as
    padding, is refused, naming the point, before it reads.
    """
    if j < 1 or j > ci_cohorts_held():
        raise ValueError(f"point_id {point_id()}: ci_cohort_sec.csv holds no cohort {j} for "
                         f"this point")
    return int(data.ci_cohort_s()[idx, j])                           # noqa: F821


def ci_cohort_reduced_init(j):
    """The ``j``-th post-CI cohort carried in: its 감액 flag, ``REDUCED`` 1 for a first-year
    감액 cohort and ``FULL`` 0 for a full one.

    The companion's ``reduced``, from ``Data.ci_cohort_reduced``, its one reader, read as
    :func:`ci_cohort_s_init` reads its label, and refusing a ``j`` outside the point's
    cohorts as it does, before it reads.
    """
    if j < 1 or j > ci_cohorts_held():
        raise ValueError(f"point_id {point_id()}: ci_cohort_sec.csv holds no cohort {j} for "
                         f"this point")
    return int(data.ci_cohort_reduced()[idx, j])                     # noqa: F821


def pols_if_ci_init(j):
    """The ``j``-th post-CI cohort carried in: its policies at the valuation instant.

    :mod:`~.CI_KR_S`'s ``pols_if_ci_at(d, s)``, read from ``ci_cohort_sec.csv``, keyed by
    the point, the policy month-end ``s`` the cohort's acceleration was paid at and its 감액
    flag, ``j`` counting the point's cohorts in :mod:`~.CI_KR_S`'s order, the 감액 cohorts
    first, then the full ones, each by its label.  A stock counted as the policies are,
    beside ``policy_count``, not a share of it, so a point of claimants alone carries its
    cohorts.  From ``Data.pols_if_ci_init``, its one reader, at the point's row and ``j``.
    Read after :func:`proj_len`; a ``j`` outside the point's cohorts, which the array holds
    as padding, is refused, naming the point, before it reads.
    """
    proj_len()
    if j < 1 or j > ci_cohorts_held():
        raise ValueError(f"point_id {point_id()}: ci_cohort_sec.csv holds no cohort {j} for "
                         f"this point")
    return float(data.pols_if_ci_init()[idx, j])                     # noqa: F821


def resid_nominal_pp_init(j):
    """The ``j``-th post-CI cohort carried in: the nominal residual its claim fixed.

    :mod:`~.CI_KR_S`'s ``resid_nominal_pp(s)``, read from ``ci_cohort_sec.csv``: ``r B(s)``,
    or ``(1 - a f) B(s)`` on a 감액 cohort, 「지급사유 발생 당시의 기본보험금」 times the
    residual fraction, fixed at the month-end ``s`` the claim was paid at.  History
    :mod:`~.CI_KR_S` recomputes from today's References, which a 중도인출 before the claim, an
    argument of the 기본보험금 [S1 별표1 주7], or a basis revised since would not rebuild
    (K14).  The death benefit a carried cohort is paid is this or the 105% floor of the
    account at the death's month-end, whichever is the larger.  From
    ``Data.resid_nominal_pp_init``, its one reader, at the point's row and ``j``.  Read
    after :func:`proj_len`; a ``j`` outside the point's cohorts, which the array holds as
    padding, is refused, naming the point, before it reads.
    """
    proj_len()
    if j < 1 or j > ci_cohorts_held():
        raise ValueError(f"point_id {point_id()}: ci_cohort_sec.csv holds no cohort {j} for "
                         f"this point")
    return float(data.resid_nominal_pp_init()[idx, j])               # noqa: F821


def pols_on_books():
    """The lives on the books at the valuation instant, every count the checks carry.

    ``policy_count()``, the pre-CI policies or the count issued, plus the post-CI policies
    of every cohort carried in, ``pols_if_ci(t_entry())``.  The count checks' residuals and
    the cash flow statement's round on that many lives, so their tolerances scale by it, at
    one life or fewer :mod:`~.CI_KR_S`'s (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4,
    *Decided at the reviews of M10, M4 and Term's pool*: a tolerance scaled by a count
    counts every count its residual's terms carry).  On a new-business twin it is the count
    issued, 1.0, and the tolerances are :mod:`~.CI_KR_S`'s.
    """
    return policy_count() + pols_if_ci(t_entry())


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.  New business enters pre-CI.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def policy_year(t):
    """The contractual, 1-based policy year label of month t: ``duration_mth(t) // 12 + 1``.

    On the policy clock.  The 계약해당일 closing policy year ``y`` is the month-end ``d =
    12 y``, and everything the contract quotes in policy years — the 납입기간, the
    해약공제기간, the lapse curve, the CI cover period — is read through this.  It is 0 or
    less before issue, where nothing reads a table by it.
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


def ci_cover_end():
    """n_CI: the **number** of policy months from issue in which the CI benefit is covered.

    The death benefit is 종신 but **CI/LTC cover ends at the 100세 계약해당일**, so the last
    covered policy month is ``n_CI - 1`` and ``n_CI = 12 (100 - x)``, on the policy clock.
    This is the post-2008 design [S6] [R1]; the 2002 product's 제1보험기간 to the 80세
    계약해당일 is named in ``product-spec.md`` and not modelled.  :mod:`~.CI_KR_S`'s ``12
    max(0, ci_cover_end_age - x)``, the years counted up to ``ci_cover_end_age``, a float
    Reference, 100.0, so that the compiled model holds a fraction as set, which
    :func:`proj_len` refuses, where an int would be cut as it is set: the same whole number
    of months at every whole age, no ``int`` of the double kept (JPLIB-SEC-PLAN.md §4,
    *Settled by Term's C step*).
    """
    years = 0
    while age_at_entry() + years < ci_cover_end_age:                 # noqa: F821
        years = years + 1
    return 12 * years


def mort_rate_at_age(y):
    """The shipped table's mortality rate at attained age y, before any adjustment.

    Read from ``mort_table.csv``, a **[std]** construction anchored on the 예정 경험 사망률
    one Korean CI 상품요약서 discloses at ages 20, 40 and 60 [S3]; see
    :mod:`~.CI_KR_SEC.Data`.  This is the rate the pricing recursions use unadjusted.
    ``Data.mort_age_first`` and ``Data.mort_age_last`` check the table first, and an age
    outside them is refused, naming the point and the age, where :mod:`~.CI_KR_S`'s lookup
    raised ``KeyError`` naming neither: the array, ``Data.mort_table_array``, its one reader, is
    read at the sex's row and the age less the table's first, so an age below the first
    would read it at a negative index, which numpy and a compiled memoryview both read from
    the other end.
    """
    first = data.mort_age_first()                                    # noqa: F821
    if y < first or y > data.mort_age_last():                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {y}")
    return float(data.mort_table_array()[sex_code(), y - first])     # noqa: F821


def mort_rate_base(u):
    """The **annual** pricing-basis mortality rate in policy month u from issue.

    The table rate at the attained age of the policy month, ``age_at_entry() + u // 12``:
    one table rate holds for the twelve months of a policy year, because 보험나이 steps on
    the 계약해당일.  Keyed by the policy month, as the pricing recursions that read it are,
    which the valuation date does not move; :func:`mort_rate` reads it at
    ``duration_mth(t)``.
    """
    return mort_rate_at_age(age_at_entry() + u // 12)


def mort_rate_base_mth(u):
    """The monthly pricing-basis mortality rate in policy month u.

    ``1 - (1 - q)^(1/12)`` on :func:`mort_rate_base`, so twelve months compound back to
    exactly the year's tabulated rate, and ``1 / (12 - u mod 12)`` in the terminal policy
    year where ``q = 1``.
    """
    q = mort_rate_base(u)
    if q >= 1.0:
        return 1.0 / (12 - u % 12)
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def mort_rate(t):
    """q(t): the **annual** death rate of the **pre-CI** cohort in month t.

    The table rate at the policy month ``duration_mth(t)`` times :func:`mort_be_factor`,
    capped at 1 with the bound second, ``min(q, 1.0)``, so that a missing input, a NaN,
    stays NaN where ``min(1.0, q)`` would read it as certain death: :mod:`~.CI_KR_S`'s cap
    since M0, and no departure.  Held at 1 at the table's terminal age whatever the factor
    is.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    if age(t) >= omega_age():
        return 1.0
    return min(mort_rate_base(duration_mth(t)) * mort_be_factor(), 1.0)


def mort_rate_mth(t):
    """q^m(t): the death decrement applied to the **pre-CI** cohort in month t.

    ``1 - (1 - q(t))^(1/12)`` **[std]**, the uniform-force conversion, so that the twelve
    months of a policy year compound back to exactly the annual rate.  At a rate of 1 the
    certain death is spread **uniformly** over the year as ``1 / (12 - j)`` in its ``j``-th
    month, ``j = duration_mth(t) mod 12`` on the policy clock.  0 outside cover.
    """
    q = mort_rate(t)
    if q >= 1.0:
        return 1.0 / (12 - duration_mth(t) % 12)
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def mort_rate_ci_base(u):
    """The **annual** pricing-basis mortality of a **post-CI** life in policy month u.

    The table rate times :func:`mort_ci_factor`, capped at 1 with the bound second, and 1 at
    the table's terminal age.  It is what :func:`epv_resid` values the residual on, so the
    reserve carries the same excess mortality the projection does.
    """
    if age_at_entry() + u // 12 >= omega_age():
        return 1.0
    return min(mort_rate_base(u) * mort_ci_factor(), 1.0)


def mort_rate_ci_base_mth(u):
    """The monthly pricing-basis mortality of a post-CI life in policy month u.

    ``1 - (1 - q')^(1/12)``, and the terminal-year uniform spread of
    :func:`mort_rate_base_mth`.
    """
    q = mort_rate_ci_base(u)
    if q >= 1.0:
        return 1.0 / (12 - u % 12)
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def mort_rate_ci(t):
    """q'(t): the **annual** death rate of the **post-CI** cohort in month t.

    :func:`mort_rate` times :func:`mort_ci_factor`, capped at 1 with the bound second.  The
    post-CI cohort is the only place in this model where the correlation between the two
    decrements appears as a number.  :func:`proj_len` refuses a point on which it reaches 1
    at an attained age inside CI cover (KRLIB-SEC-PLAN.md §6.3, *Decided* 6).  0 outside
    cover.
    """
    if not is_active(t):
        return 0.0
    if age(t) >= omega_age():
        return 1.0
    return min(mort_rate(t) * mort_ci_factor(), 1.0)


def mort_rate_ci_mth(t):
    """q'^m(t): the death decrement applied to the **post-CI** cohort in month t.

    ``1 - (1 - q'(t))^(1/12)`` **[std]**, with the terminal-year uniform spread of
    :func:`mort_rate_mth` on the policy clock.  **The excess mortality is applied to the
    annual probability and then converted**, not to the converted one.  0 outside cover.
    """
    q = mort_rate_ci(t)
    if q >= 1.0:
        return 1.0 / (12 - duration_mth(t) % 12)
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def ci_rate_at_age(y, cause):
    """The shipped incidence rate at attained age y for one of the five modelled causes.

    ``cancer``, ``ami`` and ``stroke`` are 중대한 암, 중대한 급성심근경색증 and 중대한 뇌졸중,
    sourced at ages 20, 40 and 60 [S3] and constructed elsewhere; ``other`` covers the five
    remaining 중대한 질병, the four 중대한 수술 and 중대한 화상 및 부식; ``ltc`` is 장기요양상태
    on 노인장기요양 1·2등급.  See :mod:`~.CI_KR_SEC.Data`.  Zero above ``ci_cover_end_age``.
    ``Data.ci_age_first`` and ``Data.ci_age_last`` check the table first, and an age outside
    them is refused, naming the point and the age, where :mod:`~.CI_KR_S`'s lookup raised
    ``KeyError`` naming neither: the array, ``Data.ci_incidence_array``, its one reader, is
    read at the sex's row, the age less the table's first and the cause, so an age below
    the first would read it at a negative index, which numpy and a compiled memoryview both
    read from the other end.  ``cause`` is a code, ``CANCER`` 0 to ``LTC`` 4, where
    :mod:`~.CI_KR_S` takes the cause's name, and any other raises, before the cover's
    guard, so that an unknown cause is refused at every age: this model's rule, as an
    unknown kind or timing is refused outside cover too (KRLIB-SEC-PLAN.md §6.3, *Record
    — M5*, *Departures* 21), where :mod:`~.CI_KR_S` returns 0.0 above
    ``ci_cover_end_age`` at any cause and raises only inside cover, its table's
    ``KeyError``.
    """
    if cause < CANCER or cause > LTC:                                # noqa: F821
        raise ValueError("invalid cause")
    if y > ci_cover_end_age:                                         # noqa: F821
        return 0.0
    first = data.ci_age_first()                                      # noqa: F821
    if y < first or y > data.ci_age_last():                          # noqa: F821
        raise ValueError(f"point_id {point_id()}: ci_incidence_table.csv has no rate at "
                         f"attained age {y}")
    return float(data.ci_incidence_array()[sex_code(), y - first, cause])  # noqa: F821


def ci_wait_factor():
    """The first-year proration for the 90-day 보장개시일 **[std]**.

    ``1 - 90/365 = 0.7534``.  The 중대한 암 보장개시일 is 「계약일(부활일)부터 그 날을 포함하여
    90일이 지난날의 다음날」 [S1 제7조] [S1 별표1 주1] and is **invariant across every
    document retrieved** [S1] [S2] [S3] [S4]; 장기요양상태 carries the same 90 days [S1 별표1
    주2].  It is what the twelve monthly factors of :func:`ci_wait_factor_mth` add up to,
    published as the figure an annual-step model would use.  A reporting cell, which no
    formula reads.
    """
    return 1.0 - ci_wait_days / 365.0                                # noqa: F821


def ci_wait_factor_mth(u):
    """The fraction of policy month u that falls **after** the 90-day 보장개시일.

    ``clamp(((u + 1) * 365/12 - 90) / (365/12), 0, 1)`` on a mean month of 365/12 days:
    **zero in policy months 0 and 1**, 0.0411 in month 2, and 1 from month 3 on, on the
    policy clock: the 보장개시일 is a **date** from the 계약일 [S1 제7조] [S1 별표1 주1], which
    the valuation date does not move.  The twelve factors sum to ``12 * (1 - 90/365)``
    months of exposure.  The clamp is written with the value first, ``min(max(x, 0.0),
    1.0)``, where :mod:`~.CI_KR_S` writes ``min(1.0, max(0.0, x))``, so that a NaN stays
    NaN and is not read as no wait; the two agree at every other value.
    :func:`proj_len` refuses a ``ci_wait_days`` that is not a whole number of days, 0 or
    more, NaN among them.
    """
    if u < 0:
        return 0.0
    days = 365.0 / 12.0
    return min(max(((u + 1) * days - ci_wait_days) / days, 0.0), 1.0)  # noqa: F821


def ci_wait_share(u):
    """The share of policy month u's tabulated CI incidence that carries the 90-day wait.

    ``(cancer + ltc) / total`` at the attained age of the policy month, over the five-cause
    first-event total.  Used only to apply :func:`ci_wait_factor_mth` to the part of the
    decrement it belongs to; zero where there is no cover at all, from the policy month
    ``ci_cover_end()``.
    """
    if u < 0 or u >= ci_cover_end():
        return 0.0
    y = age_at_entry() + u // 12
    total = 0.0
    for cause in range(CANCER, LTC + 1):                             # noqa: F821
        total = total + ci_rate_at_age(y, cause)
    if total <= 0.0:
        return 0.0
    return (ci_rate_at_age(y, CANCER) + ci_rate_at_age(y, LTC)) / total  # noqa: F821


def ci_rate_base(u):
    """The **annual** pricing-basis CI decrement of the policy year of policy month u.

    The five causes summed at the attained age, capped at 1 with the bound second, and
    **zero from** the policy month ``ci_cover_end()``.  This is the rate the source
    tabulates, **before** the 90-day 보장개시일 is applied.  Summing is legitimate here only
    because the shipped rates are themselves first-event rates across the competing-risk
    set: the benefit is payable once only across every trigger [S1 별표1], and Korea's
    supervisor required the overlap between CI causes to be reflected in the filed rate
    [R1].
    """
    if u < 0 or u >= ci_cover_end():
        return 0.0
    y = age_at_entry() + u // 12
    total = 0.0
    for cause in range(CANCER, LTC + 1):                             # noqa: F821
        total = total + ci_rate_at_age(y, cause)
    return min(total, 1.0)


def ci_rate_mth_base(u):
    """The monthly pricing-basis CI decrement in policy month u, the wait applied in it.

    ``[1 - (1 - q_ci)^(1/12)]`` on the year's first-event total, times the month's cover
    factor ``1 - (1 - ci_wait_factor_mth(u)) * ci_wait_share(u)``, which removes the 중대한
    암 and 장기요양 limbs from the two policy months the 보장개시일 has not yet passed and 96%
    of them from the third.  The projection's decrement, :func:`ci_rate_mth`, is this at
    ``duration_mth(t)`` times the best-estimate lever.
    """
    if u < 0 or u >= ci_cover_end():
        return 0.0
    q = ci_rate_base(u)
    if q >= 1.0:
        return 1.0
    mth = 1.0 - (1.0 - q) ** (1.0 / 12.0)
    return mth * (1.0 - (1.0 - ci_wait_factor_mth(u)) * ci_wait_share(u))


def ci_rate(t):
    """q_ci(t): the **annual** CI rate of the policy year of month t.

    :func:`ci_rate_base` at ``duration_mth(t)`` times :func:`ci_be_factor`, capped at 1 with
    the bound second.  **Morbidity dominates mortality on this chassis** [S3].  A reporting
    cell, which no formula reads: the projection applies the lever to the **monthly** base
    rate, :func:`ci_rate_mth`, as :mod:`~.CI_KR_S` does, so on point 9 the twelve months
    compound to an annual rate a little off this one, kept in both models.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return min(ci_rate_base(duration_mth(t)) * ci_be_factor(), 1.0)


def ci_rate_mth(t):
    """q_ci^m(t): the CI decrement applied in month t.

    :func:`ci_rate_mth_base` at the policy month ``duration_mth(t)`` times
    :func:`ci_be_factor`, capped at 1 with the bound second.  It is zero in the first two
    policy months for the 중대한 암 and 장기요양 limbs and positive for the rest from the
    계약일, and zero from the end of CI cover.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return min(ci_rate_mth_base(duration_mth(t)) * ci_be_factor(), 1.0)


def ci_reduced_share(t):
    """The share of month t's CI claims paid at the reduced first-year rate.

    Zero in every month but the twelve of the **first policy year**, ``duration_mth(t) =
    0 … 11`` on the policy clock.  Inside that year it is 1 where ``first_year_scope`` is
    ``all``, and otherwise the breast-cancer share of that month's own CI decrement —
    :func:`breast_share` times the 중대한 암 component after the month's 보장개시일 factor,
    over :func:`ci_rate_mth_base` — capped at 1 with the bound second.  So it is zero in the
    first two policy months, where no 중대한 암 is covered at all.  Zero, too, at a
    ``first_year_factor`` of 1 or more, no claim being reduced, and outside cover.
    """
    if not is_active(t):
        return 0.0
    return ci_reduced_share_at(duration_mth(t))


def ci_reduced_share_at(u):
    """The share of policy month u's CI claims paid at the reduced first-year rate.

    :func:`ci_reduced_share`'s value, on the policy clock alone: zero outside the first
    policy year, ``u = 0 … 11``, and at a ``first_year_factor`` of 1 or more; 1 on an
    ``all`` point; and on a ``breast`` point the breast share of the month's 중대한 암
    decrement after the 보장개시일 factor over :func:`ci_rate_mth_base`, capped at 1 with
    the bound second, as :mod:`~.CI_KR_S` writes it.  A closed form of the pricing basis's
    rates, so :func:`proj_len` reads it at a carried cohort's claim month, before the
    valuation date, to hold the cohort to a month :mod:`~.CI_KR_S` could form it in.
    """
    if u < 0 or u >= 12 or first_year_factor >= 1.0:                # noqa: F821
        return 0.0
    if is_scope_all():
        return 1.0
    base = ci_rate_mth_base(u)
    if base <= 0.0:
        return 0.0
    q = ci_rate_base(u)
    if q >= 1.0:
        return 0.0
    y = age_at_entry() + u // 12
    total = 0.0
    for cause in range(CANCER, LTC + 1):                             # noqa: F821
        total = total + ci_rate_at_age(y, cause)
    if total <= 0.0:
        return 0.0
    mth = 1.0 - (1.0 - q) ** (1.0 / 12.0)
    cancer = (mth * ci_rate_at_age(y, CANCER) / total                # noqa: F821
              * ci_wait_factor_mth(u))
    return min(breast_share() * cancer / base, 1.0)


def lapse_rate_base(u):
    """The **annual** 표준형 surrender rate of the policy year of policy month u.

    The file is keyed by the **contractual, 1-based ``policy_year`` label**, so policy
    month ``u`` is read at row ``u // 12 + 1``, rows past the last being the level tail, in
    :mod:`~.CI_KR_S`'s clamp order.  9% / 7% / 5.5% / 4.5% / 3.8% / 3.2% and a 2.8% tail,
    all **[std]** [R1].  Keyed by the policy month, a schedule of the contract: on the
    valuation clock :func:`lapse_rate` reads it at ``duration_mth(t)``, and
    :func:`lapse_rate_ult` at the 납입완료 month.  ``Data.lapse_last_year`` checks the table
    first.  The year is read from ``Data.lapse_table_array``, its one reader, at the year
    less 1, the table's first, after :mod:`~.CI_KR_S`'s clamp to the table's years, which
    keeps every read inside it at both ends.
    """
    last = data.lapse_last_year()                                    # noqa: F821
    return float(data.lapse_table_array()[min(max(u // 12 + 1, 1), last) - 1])  # noqa: F821


def lapse_rate_ult():
    """The post-납입완료 ultimate surrender rate of whichever basis is in force.

    0.8% on the 로그-선형 원칙모형 [REG-R27]; the table's own rate otherwise, read at the
    policy month of 납입완료, ``prem_period_mths()``.  Annual, like everything in the table.
    """
    if is_log_linear():
        return lapse_post_paidup                                     # noqa: F821
    return lapse_rate_base(prem_period_mths())


def lapse_rate(t):
    """w(t): the **annual** surrender rate of the **pre-CI** cohort in month t.

    On the ``log_linear`` basis the guideline's 원칙모형 — geometric decay from a first-year
    10% **[std]** in policy year 1 to the 0.1% the guideline sets at 납입완료, reached in the
    last paying year, then the 0.8% post-완납 ultimate [REG-R27] — on the policy year of
    ``duration_mth(t)``; on the ``table`` basis :func:`lapse_rate_base` there, capped at 1
    with the bound second.  **No separate 완납 surrender spike is imposed.**  0 outside
    cover.
    """
    if not is_active(t):
        return 0.0
    if not is_log_linear():
        return min(lapse_rate_base(duration_mth(t)), 1.0)
    m = prem_end()
    y = policy_year(t) - 1
    if y >= m:
        return lapse_post_paidup                                     # noqa: F821
    if m <= 1:
        return lapse_ll_target                                       # noqa: F821
    lam = float(math.log(lapse_ll_first / lapse_ll_target)) / (m - 1)  # noqa: F821
    return min(lapse_ll_first * float(math.exp(-lam * y)), 1.0)      # noqa: F821


def lapse_rate_mth(t):
    """w^m(t): the surrender decrement applied to the **pre-CI** cohort in month t.

    ``1 - (1 - w(t))^(1/12)`` **[std]**, so that the twelve months of a policy year compound
    back to exactly the annual rate.  0 outside cover.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def lapse_rate_ci(t):
    """w'(t): the **annual** voluntary surrender rate of the **post-CI** cohort.

    The ultimate rate of the basis in force times ``lapse_ci_factor`` **[std]**, level in t,
    capped at 1 with the bound second.  A post-CI policy is premium-waived, so it is in the
    paid-up state by construction.  :func:`proj_len` refuses a point on which it reaches 1,
    where :func:`ci_surv` would reach 0 (KRLIB-SEC-PLAN.md §6.3).  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return min(lapse_ci_factor * lapse_rate_ult(), 1.0)              # noqa: F821


def lapse_rate_ci_mth(t):
    """w'^m(t): the surrender decrement applied to the **post-CI** cohort in month t.

    ``1 - (1 - w'(t))^(1/12)``, level in t like the annual rate it converts.  0 outside
    cover.
    """
    return 1.0 - (1.0 - lapse_rate_ci(t)) ** (1.0 / 12.0)


def waiver_rate_mth(t):
    """u^m(t): the 장해 50%+ 납입면제 incidence applied in month t.

    ``1 - (1 - u(t))^(1/12)`` on :func:`waiver_rate`, so twelve compound back to the annual
    figure the model point carries.  0 outside cover and from 납입완료.
    """
    return 1.0 - (1.0 - waiver_rate(t)) ** (1.0 / 12.0)


def prem_int_rate_mth():
    """j: the monthly equivalent of the point's 예정이율, ``(1 + i)^(1/12) - 1``."""
    return (1.0 + prem_int_rate()) ** (1.0 / 12.0) - 1.0


def i_loan_mth():
    """j_L: the monthly equivalent of the point's 보험계약대출이율, ``(1 + i_L)^(1/12) - 1``.

    Twelve months compound back to exactly the annual figure the 약관 quotes.
    """
    return (1.0 + i_loan()) ** (1.0 / 12.0) - 1.0


def disc_factor_mth():
    """v^m = 1 / (1 + j): the **monthly** discount factor of the point's 예정이율.

    What every EPV in this model discounts on.
    """
    return 1.0 / (1.0 + prem_int_rate_mth())


def disc_factor():
    """v = 1 / (1 + i): the annual discount factor of the point's 예정이율.

    A reporting cell, which no formula reads.  Note that **예정이율 is not a regulatory
    term in Korea**: the regulation speaks only of the 계약자적립액 적용이율 and of the
    금리연동형 / 금리확정형 distinction [REG-R9] [REG-R48].
    """
    return 1.0 / (1.0 + prem_int_rate())


def epv_resid(u):
    """A1(u): the EPV at the start of **policy month** u of the residual, post-CI.

    ``v^m [q'^m r SA + (1 - q'^m) A1(u + 1)]`` on the pricing basis, with ``A1(end_mth())
    = 0``: :mod:`~.CI_KR_S`'s recursion, **blocked by policy year** (KRLIB-SEC-PLAN.md
    §6.3, *Decided* 3).  The cell reads ``A1`` at the next anniversary, the policy month
    ``12 (u // 12 + 1)``, and loops down from it over the months of ``u``'s policy year,
    forming :mod:`~.CI_KR_S`'s products in its order: the same floats at every ``u``, where
    a cold read runs one cell a policy year deep, not one a month.  It values the residual
    at its **nominal** ``r SA`` and ignores the 105% account floor **[std]**, which would
    make the reserve self-referential.  Keyed by the policy month, which the valuation date
    does not move.
    """
    if u < 0 or u >= end_mth():
        return 0.0
    top = 12 * (u // 12 + 1)
    value = epv_resid(top) if top < end_mth() else 0.0
    for v in range(top - 1, u - 1, -1):
        q = mort_rate_ci_base_mth(v)
        value = disc_factor_mth() * (q * resid_rate() * sum_assured()
                                     + (1.0 - q) * value)
    return value


def epv_ben(u):
    """A0(u): the EPV at the start of **policy month** u of every future benefit, pre-CI.

    The two-state recursion this whole product reduces to, a month at a time::

        A0(u) = v^m [ q_ci^m a SA + (1 - q_ci^m) q^m SA
                      + q_ci^m A1(u + 1) + (1 - q_ci^m)(1 - q^m) A0(u + 1) ]

    with ``A0(end_mth()) = 0``, **blocked by policy year** as :func:`epv_resid` is: the
    value at the next anniversary, then a loop down over the months of ``u``'s year in
    :mod:`~.CI_KR_S`'s order, the same floats.  **The acceleration is a timing effect and
    nothing else**: because ``a + r = 1`` exactly, a life that accelerates and then dies
    pays the same total as a life that simply dies.
    """
    if u < 0 or u >= end_mth():
        return 0.0
    top = 12 * (u // 12 + 1)
    value = epv_ben(top) if top < end_mth() else 0.0
    for v in range(top - 1, u - 1, -1):
        qc = ci_rate_mth_base(v)
        qd = mort_rate_base_mth(v)
        value = disc_factor_mth() * (
            qc * accel_rate() * sum_assured()
            + (1.0 - qc) * qd * sum_assured()
            + qc * epv_resid(v + 1)
            + (1.0 - qc) * (1.0 - qd) * value)
    return value


def annuity_due(u):
    """The EPV at the start of **policy month** u of 1 a month while pre-CI and premium due.

    ``1 + v^m (1 - q_ci^m)(1 - q^m) a(u + 1)`` for ``u < 12m``, zero from ``u = 12m``,
    measured in **months** of premium, **blocked by policy year** as :func:`epv_resid` is,
    the same floats as :mod:`~.CI_KR_S`'s.  **The CI decrement is in the annuity as well as
    in the benefit**, because any CI/LTC 지급사유 waives all future 기본보험료 [S1 별표1 주4].
    :func:`proj_len` refuses a 납입기간 that does not end before cover does, past which
    :mod:`~.CI_KR_S`'s read a rate beyond the table.
    """
    if u < 0 or u >= prem_period_mths():
        return 0.0
    top = 12 * (u // 12 + 1)
    value = annuity_due(top) if top < prem_period_mths() else 0.0
    for v in range(top - 1, u - 1, -1):
        value = 1.0 + disc_factor_mth() * (1.0 - ci_rate_mth_base(v)) * (
            1.0 - mort_rate_base_mth(v)) * value
    return value


def prem_net_level_mth_pp():
    """P^m: the **monthly** net level premium on the pricing basis, ``A0(0) / a(0)``.

    Solved at issue, policy month 0, from the point's basis: a schedule of the contract,
    the same at every valuation date.  A **pricing** quantity that never becomes a cash
    flow: what is collected is :func:`premium_mth_pp`.
    """
    return epv_ben(0) / annuity_due(0)


def prem_net_level_pp():
    """P: the annualised net level premium, ``12 P^m``.

    Published so that the loading can be read against the **annual** gross the model point
    carries: on the anchor it is ₩3,051,133.35 against a gross of ₩3,680,880.  It is
    **not** an annual-equivalence premium, nor the 연납순보험료 that enters the
    표준해약공제액, which is :func:`surr_chg_cap_pp`'s 80% of the gross **[std]**.  A
    reporting cell, which no formula reads.
    """
    return 12.0 * prem_net_level_mth_pp()


def pol_val_pp(d):
    """V(d): the 계약자적립액 at policy **month-end** d, prospective and net level premium.

    ``A0(d) - P^m a(d)``, zero at ``d = 0`` — by the definition of ``P^m`` — and at
    ``d = end_mth()``.  A closed form of the month-end on the point's basis, read at any
    month-end of cover, not a balance carried (KRLIB-SEC-PLAN.md §6.3, *E — the opening
    state*, (d)): no account per strand and no column, the same value for the pre-CI and
    the post-CI policies.  It is the account of
    the **표준형 twin**, and there is exactly one of it in this model: the suppression is a
    haircut on it, the post-CI carve-out lifts the haircut off it, and the 기본보험금 and the
    residual floors read off it.  The recursion it satisfies is asserted by
    :func:`check_pol_val_roll_fwd`.
    """
    if d <= 0:
        return 0.0
    return epv_ben(d) - prem_net_level_mth_pp() * annuity_due(d)


def cum_prem_pp(d):
    """cumprem(d): gross premiums paid per policy by policy **month-end** d.

    ``G^m min(d, 12m)``, the instalments falling at the month-ends ``0 … 12m - 1``, a
    closed form of the month-end.  **Waived premiums count as paid** — the chassis's rule —
    so a policy on the 장해 50%+ waiver reaches the same cumulative figure without funding
    it.
    """
    return premium_mth_pp() * min(d, prem_period_mths())


def base_benefit_pp(d):
    """B(d): the 기본보험금 at policy **month-end** d, the base every percentage applies to.

    ``max(기본사망보험금, 이미 납입한 보험료, c V(d))`` with 기본사망보험금 = 보험가입금액 -
    중도인출금액 + 추가납입보험료 [S1 별표1 주7], the last two held at zero **[std]**.  A
    claim arising in month ``t`` is paid off ``B(duration_mth(t) + 1)``.  The
    premiums-paid limb is the contractual form of 감독규정 제7-60조제9호 [REG-R16].
    """
    return max(sum_assured(), cum_prem_pp(d),
               resid_floor_mult() * pol_val_pp(d))


def surr_chg_cap_pp():
    """SC_max: the statutory 표준해약공제액, the cap on the surrender charge.

    ``연납순보험료 x 5% x 해약공제계수 + 보험가입금액 x 10/1000`` [REG-R20], the
    해약공제계수 being the 보험기간 capped at 20 years for a 보장성보험, so on a 종신 contract
    one year's net premium plus 1% of the sum assured; the 연납순보험료 is taken as 80% of
    the gross **[std]**.  The 보험가입금액 that enters it is the **pre-acceleration** death
    benefit [REG-R21].  A schedule fixed at issue.
    """
    return (net_prem_ratio * premium_pp() * surr_chg_rate            # noqa: F821
            * surr_chg_coef_cap                                      # noqa: F821
            + surr_chg_sa_rate * sum_assured())                      # noqa: F821


def surr_chg_period_mths():
    """12 n_sc: the 해약공제기간 in **months**.

    The 납입기간 or the 신계약비 부가기간 **capped at 7 years** [REG-R19 제7-66조제1항제2호],
    multiplied out, on the policy clock.  ``surr_chg_years_cap``, which :func:`proj_len`
    holds to a whole number of years, 0 or more, is a float Reference, 7.0, so that the
    compiled model holds a fraction as set, which :func:`proj_len` refuses, where an int
    would be cut as it is set: the cell counts the years up to it and to the 납입기간,
    :mod:`~.CI_KR_S`'s ``min`` of the two as the int it gives on every point, no ``int`` of
    the double kept.
    """
    m = prem_period()
    years = 0
    while years < m and years < surr_chg_years_cap:                  # noqa: F821
        years = years + 1
    return 12 * years


def surr_chg_pp(d):
    """SC(d): the 해약공제액 (미상각신계약비) outstanding at policy **month-end** d.

    The cap running off in a straight line over the 해약공제기간, in monthly steps, ``d = 0``
    at issue where the whole cap is outstanding, so a surrender arising in month ``t`` bears
    ``SC(duration_mth(t) + 1)``.  The straight-line run-off is **[std]**.
    """
    n = surr_chg_period_mths()
    if n <= 0 or d >= n:
        return 0.0
    return surr_chg_cap_pp() * (n - d) / n


def cv_std_pp(d):
    """W(d): the 표준형 twin's 해약환급금 at policy month-end d, floored at zero.

    ``max(V(d) - SC(d), 0)``, the floor written with its value first, so that a NaN account
    reaches the checks, where :mod:`~.CI_KR_S`'s ``max(0.0, x)`` reads it as 0; no number
    moves (KRLIB-SEC-PLAN.md §6.3).  The 미경과보험료 is not modelled **[std]**.
    """
    return max(pol_val_pp(d) - surr_chg_pp(d), 0.0)


def cv_mult(d):
    """The multiplier on W(d) at policy **month-end** d: k inside the 납입기간, 1 from 납입완료.

    A **step, not a ramp**, at the 계약해당일 ``d = 12m``, on the policy clock.  On a 전기납
    point the 납입기간 is the whole cover, and the step never falls inside it.
    """
    return 1.0 if d >= prem_period_mths() else cv_floor_ratio()


def cv_pp(d):
    """CV(d): the 해약환급금 payable on a **pre-CI** surrender at policy month-end d.

    ``cv_mult(d) W(d)``.  On the 무해지 form (``k = 0``) this is nil throughout the
    납입기간 [REG-R28] [REG-R25 제33조].
    """
    return cv_mult(d) * cv_std_pp(d)


def cv_pp_ci(d):
    """CV'(d): the 해약환급금 payable on a **post-CI** surrender at policy month-end d.

    ``W(d)``, the full 표준형 value, at **every** duration, before and after 납입완료 [S2]
    [S4]: the CI-specific delta on the chassis, and contractual.
    """
    return cv_std_pp(d)

def accel_benefit_pp(s, reduced):
    """a B(s): the 선지급 CI/LTC보험금 paid to cohort s, per policy.

    ``a B(s)`` for a full claim paid at the policy month-end ``s``, and ``a f B(s)`` for a
    first-year 감액 claim, ``reduced`` 1; ``f = 0.5``, so 40% of the 기본보험금 instead of 80%
    on the composite [S1 별표1] [S2 별표1].  Paid at the end of the **month** of the event,
    **once only** across the whole trigger set, and **not** netted against any policy loan.
    :mod:`~.CI_KR_S` labelled a 감액 cohort ``-s``; here it is ``s`` with its flag
    (KRLIB-SEC-PLAN.md §6.3, *Decided* 7), the flag an int Reference, ``FULL`` 0 or
    ``REDUCED`` 1, and any other raising.
    """
    if reduced != FULL and reduced != REDUCED:                       # noqa: F821
        raise ValueError("invalid flag")
    if reduced == REDUCED:                                           # noqa: F821
        return accel_rate() * first_year_factor * base_benefit_pp(s)  # noqa: F821
    return accel_rate() * base_benefit_pp(s)


def resid_nominal_pp(s, reduced):
    """r B(s): the nominal residual death benefit a cohort formed at month-end s carries.

    The exact complement of what was paid — ``(1 - a) B(s)``, and ``(1 - a f) B(s)`` for a
    first-year 감액 cohort, ``reduced`` 1, so 60% where 40% was accelerated [S1] [S2]: a
    closed form of the month-end on the point's basis, the nominal of every cohort formed
    in the frame.  A cohort carried in keeps the nominal its claim was paid at,
    :func:`resid_nominal_pp_init`, history this would rebuild from today's References.
    The flag is an int Reference, ``FULL`` 0 or ``REDUCED`` 1, and any other raises.
    """
    if reduced != FULL and reduced != REDUCED:                       # noqa: F821
        raise ValueError("invalid flag")
    if reduced == REDUCED:                                           # noqa: F821
        return (1.0 - accel_rate() * first_year_factor) * base_benefit_pp(s)  # noqa: F821
    return resid_rate() * base_benefit_pp(s)


def resid_nom_min_pp(t):
    """The smallest nominal residual carried by any cohort live at the start of month t.

    A running minimum, one cell a month from :func:`t_entry`, where it is the least nominal
    of the cohorts carried in, :func:`resid_nominal_pp_init`, 0 where none is; after it,
    each month adds the nominals of the cohorts formed in the month before by
    :mod:`~.CI_KR_S`'s rule, the full cohort's always and the 감액 cohort's where its share
    is above 0.  So it runs over the cohorts carried and those formed since, where
    :mod:`~.CI_KR_S`'s ran over every label formed from issue, a full label with no entrants
    among them: a departure in this cell and :func:`resid_nom_max_pp` alone, which choose
    among three exact forms of the payable residual and move no number past rounding
    (KRLIB-SEC-PLAN.md §6.3, *Decided* 2).  Read only where the post-CI count is above 0.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        low = 0.0
        for j in range(1, ci_cohorts_held() + 1):
            here = resid_nominal_pp_init(j)
            low = here if j == 1 else min(low, here)
        return low
    s = duration_mth(t)
    here = resid_nominal_pp(s, FULL)                                 # noqa: F821
    if s <= 12 and ci_reduced_share(t - 1) > 0.0:
        here = min(here, resid_nominal_pp(s, REDUCED))               # noqa: F821
    if t == t_entry() + 1 and ci_cohorts_held() == 0:
        return here
    return min(resid_nom_min_pp(t - 1), here)


def resid_nom_max_pp(t):
    """The largest nominal residual carried by any cohort live at the start of month t.

    The companion running maximum to :func:`resid_nom_min_pp`, over the cohorts carried and
    those formed since (KRLIB-SEC-PLAN.md §6.3, *Decided* 2).
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        high = 0.0
        for j in range(1, ci_cohorts_held() + 1):
            here = resid_nominal_pp_init(j)
            high = here if j == 1 else max(high, here)
        return high
    s = duration_mth(t)
    here = resid_nominal_pp(s, FULL)                                 # noqa: F821
    if s <= 12 and ci_reduced_share(t - 1) > 0.0:
        here = max(here, resid_nominal_pp(s, REDUCED))               # noqa: F821
    if t == t_entry() + 1 and ci_cohorts_held() == 0:
        return here
    return max(resid_nom_max_pp(t - 1), here)


def resid_nom_total_pp(t):
    """Sum over the post-CI cohorts of count times **nominal** residual, at month t.

    ``sum(l1(t, s) r B(s))``, carried as its own recursion, one cell a month from
    :func:`t_entry`, where it is the cohorts carried in, each count times its nominal,
    :func:`pols_if_ci_init` and :func:`resid_nominal_pp_init`; after it, last month's total
    through the post-CI decrements, plus the month's entrants at their own nominal: every
    post-CI cohort carries the same two decrements, so the aggregate rolls forward exactly
    as a single cohort would.  The entrants are formed before the month before is read, the
    same floats in :mod:`~.CI_KR_S`'s order, so that a cold read reaches the pricing basis
    at the top of the chain and not at its foot.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        total = 0.0
        for j in range(1, ci_cohorts_held() + 1):
            total = total + pols_if_ci_init(j) * resid_nominal_pp_init(j)
        return total
    u = t - 1
    s = duration_mth(t)
    entrants = 0.0
    for r in range(FULL, REDUCED + 1):                               # noqa: F821
        entrants = entrants + pols_ci_in(u, r) * resid_nominal_pp(s, r)
    prev = resid_nom_total_pp(u) * (1.0 - mort_rate_ci_mth(u)) * (
        1.0 - lapse_rate_ci_mth(u))
    return prev + entrants


def resid_db_total_pp(t):
    """Sum over the post-CI cohorts of count times **payable** residual, at month t.

    ``sum(l1(t, s) max(r B(s), c V(d + 1)))``, ``d = duration_mth(t)``: the amounts payable
    at the month-end that closes month ``t``, where a post-CI death in it is paid.  It is
    what :func:`claims` weights ``"DEATH_CI"`` by and what :func:`resid_db_avg_pp` averages.
    Three cases, the first two exact one-liners: the floor **below every** cohort's nominal,
    then :func:`resid_nom_total_pp`; the floor **at or above every** nominal, then the floor
    times the count; otherwise the cohorts straddle the floor and the sum is taken cohort by
    cohort.  The loop runs over the cohorts carried in, each count at ``t`` its count at the
    valuation instant times ``ci_surv(t)`` over ``ci_surv(t_entry())``, and those formed
    since, each the entrants of the month it accelerated in times ``ci_surv(t)`` over
    ``ci_surv`` the month after, in :mod:`~.CI_KR_S`'s order: the 감액 cohorts, carried then
    formed since, then the full ones, carried then formed since.  The sum is
    :mod:`~.CI_KR_S`'s ``sum`` over its terms in its order, a cohort that holds no lives
    adding nothing, so a new-business twin's is :mod:`~.CI_KR_S`'s to the bit.  The
    survival, both nominal bounds and the nominal total are read in every month the post-CI
    count is above 0, before the case is chosen, so that a sweep in ascending ``t`` finds
    the month before cached, and no chain runs back from the first month a case is taken
    (R2).

    ``sum`` compiles to no C, so the loop is the one ``sum`` runs on floats, written out,
    Neumaier's improvement of Kahan's summation, each addition's rounding error carried and
    added back once at the end, unless it is not a finite number, from a start of ``0.0``,
    ``sum``'s int 0 (USLIB-SEC-PLAN.md R12; KRLIB-SEC-PLAN.md §6.3, *C*, *Sums*).  Where
    ``sum`` adds left to right, on Python 3.11, the two part in their last bits, which
    ``test_model_conventions_kr.py`` floors there.
    """
    n = pols_if_ci(t)
    if n <= 0.0:
        return 0.0
    first = t_entry()
    surv = ci_surv(t)
    low = resid_nom_min_pp(t)
    high = resid_nom_max_pp(t)
    total = resid_nom_total_pp(t)
    floor = resid_floor_mult() * pol_val_pp(duration_mth(t) + 1)
    if floor <= low:
        return total
    if floor >= high:
        return floor * n
    base = ci_surv(first)
    held = ci_cohorts_held()
    red = ci_cohorts_reduced_held()
    acc = 0.0
    c = 0.0
    for j in range(1, red + 1):
        x = pols_if_ci_init(j) * surv / base * max(resid_nominal_pp_init(j), floor)
        nxt = acc + x
        if abs(acc) >= abs(x):
            c = c + ((acc - nxt) + x)
        else:
            c = c + ((x - nxt) + acc)
        acc = nxt
    for u in range(first, t):
        if duration_mth(u) < 12:
            w = (pols_ci_in(u, REDUCED) * surv / ci_surv(u + 1)      # noqa: F821
                 if ci_surv(u + 1) > 0.0 else 0.0)
            x = w * max(resid_nominal_pp(duration_mth(u) + 1, REDUCED), floor)  # noqa: F821
            nxt = acc + x
            if abs(acc) >= abs(x):
                c = c + ((acc - nxt) + x)
            else:
                c = c + ((x - nxt) + acc)
            acc = nxt
    for j in range(red + 1, held + 1):
        x = pols_if_ci_init(j) * surv / base * max(resid_nominal_pp_init(j), floor)
        nxt = acc + x
        if abs(acc) >= abs(x):
            c = c + ((acc - nxt) + x)
        else:
            c = c + ((x - nxt) + acc)
        acc = nxt
    for u in range(first, t):
        w = (pols_ci_in(u, FULL) * surv / ci_surv(u + 1)              # noqa: F821
             if ci_surv(u + 1) > 0.0 else 0.0)
        x = w * max(resid_nominal_pp(duration_mth(u) + 1, FULL), floor)  # noqa: F821
        nxt = acc + x
        if abs(acc) >= abs(x):
            c = c + ((acc - nxt) + x)
        else:
            c = c + ((x - nxt) + acc)
        acc = nxt
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        acc = acc + c
    return acc


def resid_db_avg_pp(t):
    """The in-force-weighted mean residual death benefit over the cohorts, in month t.

    The weights are the post-CI counts at the **start** of month ``t`` and the amounts are
    the benefits payable at its **end**, the pairing :func:`claims` uses for
    ``"DEATH_CI"``.  A reporting quantity only; no cash flow uses it.
    """
    n = pols_if_ci(t)
    if n <= 0.0:
        return 0.0
    return resid_db_total_pp(t) / n


def loan_avail_pp(d):
    """The 보험계약대출 available at policy month-end d to a **pre-CI** policy.

    80% of the *payable* 해약환급금 [REG-R25 제33조], which during the 납입기간 is the
    **suppressed** value.
    """
    return loan_cap_rate * cv_pp(d)                                  # noqa: F821


def loan_avail_ci_pp(d):
    """The 보험계약대출 available at policy month-end d to a **post-CI** policy.

    The same 80% of the payable value, which after a CI event is the **full** 표준형 value —
    so on the composite's ``k = 0.50`` form **the available loan doubles the moment a CI/LTC
    지급사유 arises**.  Published and never drawn on: the draw is off the pre-CI room, as in
    :mod:`~.CI_KR_S`, kept in both models.  A reporting cell, which no formula reads.
    """
    return loan_cap_rate * cv_pp_ci(d)                               # noqa: F821


def pol_loan_draw(d):
    """Delta(d): the 보험계약대출 drawn at policy **month-end** d, per policy; nil in the
    base run.

    ``pol_loan_year`` is a contractual duration in **policy years**: the draw falls at the
    계약해당일 ``d = 12 * pol_loan_year()``, on the policy clock, of the elected share of
    the pre-CI room there.  On a point valued after it, the draw is history, in the balance
    the point carries; on one valued at it, the draw is month 0's, made off the value
    there.
    """
    if pol_loan_year() <= 0 or d != 12 * pol_loan_year():
        return 0.0
    return pol_loan_util() * loan_avail_pp(d)


def loan_pp(d):
    """L(d): the 보험계약대출 balance at policy month-end d, the one month d's benefits are
    netted by.

    ``L(d) = (L(d - 1) + Delta(d))(1 + j_L)`` on the monthly equivalent of the point's
    보험계약대출이율, :mod:`~.CI_KR_S`'s recursion, so a draw is booked with one month's interest in
    the month it is taken **[std]**.  Rolled forward from :func:`d_base`, the month-end of
    the valuation date, where it is the balance carried in, :func:`loan_pp_init`, with any
    draw made there, at the point's rate from the valuation date on; 0 at issue, as
    :mod:`~.CI_KR_S`'s is.  One cell a month, back to :func:`d_base` and no further: a
    month-end before it is history the point does not carry, which no formula reads, and
    which raises.  One balance per policy, carried unchanged across the CI transition, and
    deducted from every terminal payment, floored at zero.  The draw is formed before the
    month-end before is read, the same floats.
    """
    if d < d_base():
        raise ValueError("loan_pp is history before the valuation date")
    draw = pol_loan_draw(d)
    if d == d_base():
        if d <= 0:
            return 0.0
        return (loan_pp_init() + draw) * (1.0 + i_loan_mth())
    return (loan_pp(d - 1) + draw) * (1.0 + i_loan_mth())


def pols_if_pre(t):
    """l0(t): policies in force and **pre-CI** at the start of month t.

    Decremented in the month by the CI transition first, then death among those who did not
    accelerate, then surrender among those who neither accelerated nor died, so ``l0(t +
    1) = l0(t) - C(t) - D(t) - S(t)``, as :mod:`~.CI_KR_S` forms it, one cell a month back
    to :func:`t_entry`, where it is the pre-CI count carried in, ``policy_count()`` on a
    point in force, plus the month's new business, of which one or the other is 0.  0
    before ``t_entry()`` and from the end of cover.
    """
    if t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        carried = policy_count() if duration_mth_init() > 0 else 0.0
        return carried + pols_new_biz(t)
    u = t - 1
    return (pols_if_pre(u) - pols_ci(u) - pols_death(u) - pols_lapse(u))


def pols_waived(t):
    """Policies in force, pre-CI and on the **장해 50%+** premium waiver at the start of t.

    A subset of :func:`pols_if_pre`, not a separate state: a waived policy keeps its full
    death cover, stays exposed to the CI decrement and accrues surrender value on the full
    premium scale.  At :func:`t_entry` it is the subset carried in, ``waived_frac_init()``
    of ``policy_count()`` on a point in force, and 0 on new business, nobody having yet been
    on the waiver; after it, :mod:`~.CI_KR_S`'s recursion, one cell a month, the waived
    read before the month's entrants are formed.  It rolls on past 납입완료, where nothing
    reads it, as :mod:`~.CI_KR_S`'s does.  0 before ``t_entry()`` and from the end of cover.
    """
    if t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        if duration_mth_init() <= 0:
            return 0.0
        return waived_frac_init() * policy_count()
    u = t - 1
    entered = (pols_waived(u)
               + (pols_if_pre(u) - pols_waived(u)) * waiver_rate_mth(u))
    return entered * (1.0 - ci_rate_mth(u)) * (1.0 - mort_rate_mth(u)) * (
        1.0 - lapse_rate_mth(u))


def pols_if_pay(t):
    """lp(t): policies in force, pre-CI and actually paying a premium in month t.

    ``l0(t)`` less the waived subset, and nil once no premium is due, from the policy month
    ``prem_period_mths()``.  **The post-CI cohort never appears here**: any CI/LTC 지급사유
    waives all future 기본보험료 [S1 별표1 주4] [S4].  0 outside cover.
    """
    if not is_active(t) or duration_mth(t) >= prem_period_mths():
        return 0.0
    return pols_if_pre(t) - pols_waived(t)


def pols_ci(t):
    """C(t): CI/LTC accelerations in month t, taken from the pre-CI cohort.

    ``l0(t) q_ci^m(t)``.  A **state transition and not an exit**: the contract continues
    [REG-R16], so these policies reappear in :func:`pols_if_ci` at the start of the next
    month and stay in :func:`pols_if` throughout.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if_pre(t) * ci_rate_mth(t)


def pols_ci_in(t, reduced):
    """C(t, s): the accelerations of month t entering the cohort they form.

    The month's claims are paid at the policy month-end ``duration_mth(t) + 1``, the label
    of the cohort they form.  The full-benefit claims form the full cohort, ``reduced`` 0;
    the reduced ones the 감액 cohort, ``reduced`` 1, empty outside the twelve months of the
    first policy year.  :mod:`~.CI_KR_S` keyed the entrants by the cohort's signed label;
    here by the month and the flag (KRLIB-SEC-PLAN.md §6.3, *Decided* 7), an int Reference,
    ``FULL`` 0 or ``REDUCED`` 1, and any other flag raises, before the cover's guard.  0
    outside cover.
    """
    if reduced != FULL and reduced != REDUCED:                       # noqa: F821
        raise ValueError("invalid flag")
    if not is_active(t):
        return 0.0
    if reduced == REDUCED:                                           # noqa: F821
        if duration_mth(t) >= 12:
            return 0.0
        return pols_ci(t) * ci_reduced_share(t)
    return pols_ci(t) * (1.0 - ci_reduced_share(t))


def ci_surv(t):
    """The post-CI survivorship from :func:`t_entry` to the start of month t.

    ``prod (1 - q'^m(u))(1 - w'^m(u))`` over ``t_entry() <= u < t``, with
    ``ci_surv(t_entry()) = 1``.  Every post-CI cohort carries the same two decrements, so a
    cohort's in-force at ``t`` is its count where it joined the books times the ratio of
    this factor at ``t`` to its value there.  :mod:`~.CI_KR_S`'s runs from issue; the ratio
    is the same, its base a normalisation the closed form divides out
    (KRLIB-SEC-PLAN.md §6.3, *E — the opening state*, (d)), so it opens at 1 on the books.
    """
    if t <= t_entry():
        return 1.0
    u = t - 1
    return ci_surv(u) * (1.0 - mort_rate_ci_mth(u)) * (1.0 - lapse_rate_ci_mth(u))


def pols_if_ci(t):
    """l1(t): policies in force and post-CI at the start of month t, all cohorts.

    At :func:`t_entry`, every cohort carried in, :func:`pols_if_ci_init` summed in the
    companion's order, 0 on new business; after it, :mod:`~.CI_KR_S`'s recursion, the
    month's entrants plus last month's survivors, one cell a month.  Every post-CI cohort
    runs the same two decrements, so the aggregate rolls forward exactly as the sum of the
    cohorts does, which :func:`check_ci_state_roll_fwd` asserts.  0 before ``t_entry()``.
    """
    if t < t_entry() or duration_mth(t) > end_mth():
        return 0.0
    if t == t_entry():
        held = 0.0
        for j in range(1, ci_cohorts_held() + 1):
            held = held + pols_if_ci_init(j)
        return held
    u = t - 1
    return (pols_ci(u) + pols_if_ci(u) * (1.0 - mort_rate_ci_mth(u))
            * (1.0 - lapse_rate_ci_mth(u)))


def pols_if(t):
    """l(t): the number of policies in force at time t, the count that weights row t.

    ``pols_if_at(t, BEF_DECR)``: the pre-CI and the post-CI policies carried in from month
    t - 1, plus month t's new business, before month t's decrements.  A CI claimant's
    contract is still in force, so both states are counted.  On a point issued at ``t = 0``
    that is exactly :mod:`~.CI_KR_S`'s ``pols_if``.  At ``t = proj_len()`` it is 0.0,
    every remaining life having died in the last month of cover, as :mod:`~.CI_KR_S`'s is;
    0 before issue and after that.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t.

    ``BEF_NB``
        The count carried in from month t - 1, before month t's new business, both states,
        :func:`pols_if_pre` and :func:`pols_if_ci`.  At :func:`t_entry`, the first month on
        the books, it is :func:`pols_if_init` (0 for a point issued at or after the
        valuation date).  0 before ``t_entry()`` and from ``t = proj_len()``.

    ``BEF_DECR``
        ``BEF_NB`` plus :func:`pols_new_biz`: l(t), the start of the month, before
        anything happens; the count that weights month t, which :func:`pols_if` returns.

    ``BEF_LAPSE``
        after the CI transition and after deaths, before surrenders — the processing order
        is **CI, then death, then lapse** **[std order]**.

    ``AFT_DECR``
        the count carried into month t + 1, ``BEF_NB`` there, and zero in the last month
        of cover, because the table's terminal rate is 1.

    The last two are 0 outside cover, before any rate is read.  The timings are int
    References, ``BEF_NB`` 0 to ``AFT_DECR`` 3, named as :mod:`~.CI_KR_S`'s strings (the
    Space docstring's *Codes*), and any other raises.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if t < t_entry() or duration_mth(t) >= end_mth():
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return pols_if_pre(t) + pols_if_ci(t)
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    if timing == BEF_LAPSE:                                          # noqa: F821
        if not is_active(t):
            return 0.0
        return (pols_if_pre(t) * (1.0 - ci_rate_mth(t))
                * (1.0 - mort_rate_mth(t))
                + pols_ci(t)
                + pols_if_ci(t) * (1.0 - mort_rate_ci_mth(t)))
    if timing == AFT_DECR:                                           # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if_at(t + 1, BEF_NB)                             # noqa: F821
    raise ValueError("invalid timing")


def pols_death(t):
    """D(t): expected deaths of **pre-CI** policies in month t, at the end of it.

    Taken from the survivors of the CI transition, and paid the whole 기본보험금 [S1].  0
    outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if_pre(t) * (1.0 - ci_rate_mth(t)) * mort_rate_mth(t)


def pols_death_ci(t):
    """D'(t): expected deaths of **post-CI** policies in month t, at the end of it.

    On :func:`mort_rate_ci_mth`.  Each cohort is paid its own residual, so the aggregate
    count here is a reporting figure and the benefit is weighted by
    :func:`resid_db_total_pp` in :func:`claims`.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if_ci(t) * mort_rate_ci_mth(t)


def pols_lapse(t):
    """S(t): expected surrenders of **pre-CI** policies at the end of month t.

    Taken from the survivors of the CI transition and of mortality, and paid :func:`cv_pp`
    net of any loan, which inside the 납입기간 is the *suppressed* value.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return (pols_if_pre(t) * (1.0 - ci_rate_mth(t)) * (1.0 - mort_rate_mth(t))
            * lapse_rate_mth(t))


def pols_lapse_ci(t):
    """S'(t): expected surrenders of **post-CI** policies at the end of month t.

    Paid :func:`cv_pp_ci`, the **full** 표준형 value, at every duration.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if_ci(t) * (1.0 - mort_rate_ci_mth(t)) * lapse_rate_ci_mth(t)


def premiums(t):
    """Premium income at the start of month t, an inflow.

    ``G^m lp(t)``, carried on the paying pre-CI policies alone: the post-CI cohort pays
    nothing, and the waived subset pays nothing either.  Zero from 납입완료,
    ``duration_mth(t) >= prem_period_mths()`` on the policy clock, and outside cover.
    """
    return premium_mth_pp() * pols_if_pay(t)


def claims(t, kind):
    """Benefit outgo in month t, by kind, and the five kinds' total.

    Every payment here falls at the **end** of month ``t``, the policy month-end ``d + 1``,
    ``d = duration_mth(t)``, so every amount is read off the month-end clock one step ahead
    of the row: ``B(d + 1)``, ``CV(d + 1)``, ``W(d + 1)``, the residual at ``d + 1``.  The
    loan netted off is ``loan_pp(d)``, the balance month ``t`` is netted by.

    ``CI``
        the 선지급 CI/LTC보험금, ``a B(d + 1)`` on the full-benefit claims and ``a f B(d +
        1)`` on the first-year reduced ones, **not** netted against any policy loan:
        :mod:`~.CI_KR_S`'s ``sum`` over the two cohorts the month forms, the full one
        first, written out as the loop ``sum`` runs, as every sum below is.  Two terms
        give the same float in either order, and the loop's the left-to-right pair's.

    ``DEATH``
        the 사망보험금 of a policy with no prior CI payment, ``B(d + 1)`` net of any loan.

    ``DEATH_CI``
        the residual death benefit, ``max(r B(s), c V(d + 1))`` net of any loan, summed
        cohort by cohort where the loan falls among the residuals, in
        :func:`resid_db_total_pp`'s order: a carried cohort's nominal is the one its claim
        was paid at, :func:`resid_nominal_pp_init`.  The post-CI survival and both nominal
        bounds are read in every month the post-CI count is above 0, before the case is
        chosen, as :func:`resid_db_total_pp` reads them (R2).

    ``LAPSE``
        the 해약환급금 on a pre-CI surrender, ``CV(d + 1)`` net of any loan.

    ``LAPSE_CI``
        the 해약환급금 on a post-CI surrender, the **full** ``W(d + 1)`` net of any loan.

    ``ALL``
        the five kinds' total, :mod:`~.CI_KR_S`'s ``claims(t)``, whose ``kind=None`` adds
        the five left to right, ``claims(t, "CI") + claims(t, "DEATH") + ...``, in
        :func:`result_cf`'s order, with no ``sum``: so the total here is that expression,
        :mod:`~.CI_KR_S`'s float on any Python (KRLIB-SEC-PLAN.md §6.3, *C*, *Sums*).

    These are int References, ``CI`` 0 to ``LAPSE_CI`` 4 in :mod:`~.CI_KR_S`'s order and
    ``ALL`` 5, named as :mod:`~.CI_KR_S`'s strings (the Space docstring's *Codes*), and any
    other raises.  The two sums that are :mod:`~.CI_KR_S`'s ``sum`` over a generator,
    ``CI``'s and ``DEATH_CI``'s, are the loop ``sum`` runs on floats, written out:
    Neumaier's improvement of Kahan's summation, each addition's rounding error carried and
    added back once at the end, unless it is not a finite number, from a start of ``0.0``,
    ``sum``'s int 0, which turns a negative zero to ``0.0``, so that each is
    :mod:`~.CI_KR_S`'s float where ``sum`` compensates, from Python 3.12
    (USLIB-SEC-PLAN.md R12).  Every kind is floored at zero, the floor written with its
    value first, so that a NaN balance or value reaches the checks, where
    :mod:`~.CI_KR_S`'s ``max(0.0, x)`` reads it as 0; no number moves (KRLIB-SEC-PLAN.md
    §6.3).  An unknown kind raises before the guard, so a bad kind is refused in every
    month; every kind is zero outside cover.
    """
    if kind == ALL:                                                  # noqa: F821
        return (claims(t, CI) + claims(t, DEATH) + claims(t, DEATH_CI)  # noqa: F821
                + claims(t, LAPSE) + claims(t, LAPSE_CI))            # noqa: F821
    if (kind != CI and kind != DEATH and kind != DEATH_CI            # noqa: F821
            and kind != LAPSE and kind != LAPSE_CI):                 # noqa: F821
        raise ValueError("invalid kind")
    if not is_active(t):
        return 0.0
    d = duration_mth(t)
    if kind == CI:                                                   # noqa: F821
        acc = 0.0
        c = 0.0
        for r in range(FULL, REDUCED + 1):                           # noqa: F821
            x = pols_ci_in(t, r) * accel_benefit_pp(d + 1, r)
            nxt = acc + x
            if abs(acc) >= abs(x):
                c = c + ((acc - nxt) + x)
            else:
                c = c + ((x - nxt) + acc)
            acc = nxt
        if c != 0.0 and abs(c) <= 1.7976931348623157e308:
            acc = acc + c
        return acc
    if kind == DEATH:                                                # noqa: F821
        return max(base_benefit_pp(d + 1) - loan_pp(d), 0.0) * pols_death(t)
    if kind == DEATH_CI:                                             # noqa: F821
        n = pols_if_ci(t)
        if n <= 0.0:
            return 0.0
        first = t_entry()
        surv = ci_surv(t)
        q = mort_rate_ci_mth(t)
        loan = loan_pp(d)
        floor = resid_floor_mult() * pol_val_pp(d + 1)
        low = min(resid_nom_min_pp(t), floor)
        high = max(resid_nom_max_pp(t), floor)
        if loan <= low:
            return mort_rate_ci_mth(t) * (resid_db_total_pp(t) - loan * n)
        if loan >= high:
            return 0.0
        base = ci_surv(first)
        held = ci_cohorts_held()
        red = ci_cohorts_reduced_held()
        acc = 0.0
        c = 0.0
        for j in range(1, red + 1):
            x = (pols_if_ci_init(j) * surv / base * q
                 * max(max(resid_nominal_pp_init(j), floor) - loan, 0.0))
            nxt = acc + x
            if abs(acc) >= abs(x):
                c = c + ((acc - nxt) + x)
            else:
                c = c + ((x - nxt) + acc)
            acc = nxt
        for u in range(first, t):
            if duration_mth(u) < 12:
                w = (pols_ci_in(u, REDUCED) * surv / ci_surv(u + 1)  # noqa: F821
                     if ci_surv(u + 1) > 0.0 else 0.0)
                x = w * q * max(max(resid_nominal_pp(duration_mth(u) + 1,
                                                     REDUCED), floor)  # noqa: F821
                                - loan, 0.0)
                nxt = acc + x
                if abs(acc) >= abs(x):
                    c = c + ((acc - nxt) + x)
                else:
                    c = c + ((x - nxt) + acc)
                acc = nxt
        for j in range(red + 1, held + 1):
            x = (pols_if_ci_init(j) * surv / base * q
                 * max(max(resid_nominal_pp_init(j), floor) - loan, 0.0))
            nxt = acc + x
            if abs(acc) >= abs(x):
                c = c + ((acc - nxt) + x)
            else:
                c = c + ((x - nxt) + acc)
            acc = nxt
        for u in range(first, t):
            w = (pols_ci_in(u, FULL) * surv / ci_surv(u + 1)          # noqa: F821
                 if ci_surv(u + 1) > 0.0 else 0.0)
            x = w * q * max(max(resid_nominal_pp(duration_mth(u) + 1, FULL),  # noqa: F821
                                floor) - loan, 0.0)
            nxt = acc + x
            if abs(acc) >= abs(x):
                c = c + ((acc - nxt) + x)
            else:
                c = c + ((x - nxt) + acc)
            acc = nxt
        if c != 0.0 and abs(c) <= 1.7976931348623157e308:
            acc = acc + c
        return acc
    if kind == LAPSE:                                                # noqa: F821
        return max(cv_pp(d + 1) - loan_pp(d), 0.0) * pols_lapse(t)
    return max(cv_pp_ci(d + 1) - loan_pp(d), 0.0) * pols_lapse_ci(t)


def claim_expenses(t):
    """The claim handling expense on the month's claim events **[std]**.

    ₩300,000 per event, uninflated, on CI accelerations and on both kinds of death.  **A CI
    claim is charged the same as a death claim**, a standardization and probably a generous
    one [S1 별표3].  Published as its own ``claim_expenses`` column and deducted explicitly
    in :func:`net_cf`; it is **not** inside :func:`expenses`.
    """
    return expense_claim * (pols_ci(t) + pols_death(t)               # noqa: F821
                            + pols_death_ci(t))


def inflation_factor(t):
    """The expense inflation factor in month t, ``(1 + pi)^(t // 12)`` **[std]**.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance charge it inflates is in valuation-date won, whatever the policy's age, and
    every point of a block inflates alike, stepping on each anniversary of the valuation
    date (D7).  :mod:`~.CI_KR_S`'s text, which inflated from issue on its own clock; on a
    point issued at ``t = 0`` the two are the same.  1.0% a year.

    Written in uslib's M22 form: where the power is infinite from a finite base, which
    Python's float power refuses with ``OverflowError`` and C's ``pow`` gives as an
    infinity, the cell calls Python's own power, so that the compiled model raises as
    :mod:`~.CI_KR_S` does; from a base that is not finite, an inflation of NaN or
    infinity, it returns the NaN or the infinity Python's power gives, in both engines.
    Expense inflation is held, not refused, failing ``check_net_cf`` where it is not a
    finite number (KRLIB-SEC-PLAN.md §6.3, *Record — M5*, *Departures* 8).
    """
    base = 1.0 + inflation_rate                                      # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def expenses(t):
    """E0 and e(t) in month t: **acquisition and maintenance only** **[std]**.

    ₩500,000 per policy issued, ``pols_new_biz(t)``: in the issue month, never for a point
    already in force at the valuation date, and not inflated, as in
    ``basiclife.BasicTerm_SE``; :mod:`~.CI_KR_S` charges it on the count at ``t = 0``, which
    on a point issued then is the count issued.  Then ₩5,000 per policy per **month**
    inflating on the valuation clock, at the start of the month, on :func:`pols_if`, the
    **total** in force, for life.  The claim handling expense is :func:`claim_expenses`.
    """
    acq = expense_acq * pols_new_biz(t)                              # noqa: F821
    maint = expense_maint * inflation_factor(t) * pols_if(t)         # noqa: F821
    return acq + maint


def commissions(t):
    """Commission outgo in month t **[std]**.

    80% of the **annual** premium on the policies issued in the month,
    ``pols_new_biz(t)``, then 3% of premium income in the months of policy years 2 to m,
    ``12 <= duration_mth(t) < 12m`` on the policy clock, and only in cover.  The initial
    commission sits under the 1,200% rule of the 2019 사업비 reform [REG-R29].  Renewal
    commission follows the premium **actually collected in cash**, so neither the waived
    subset nor the post-CI cohort produces any, and none is paid after 납입완료.
    """
    init = comm_init_rate * premium_pp() * pols_new_biz(t)           # noqa: F821
    renew = (comm_renewal_rate * premiums(t)                         # noqa: F821
             if is_active(t) and 12 <= duration_mth(t) < prem_period_mths() else 0.0)
    return init + renew


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**.

    Premiums less the five kinds of benefit, claim expense, acquisition and maintenance
    expense and commission.
    """
    return (premiums(t) - claims(t, ALL) - claim_expenses(t) - expenses(t)  # noqa: F821
            - commissions(t))


def check_pols_roll_fwd_resid(t):
    """The total in-force roll-forward residual in month t; zero everywhere.

    ``l(t) - l'(t + 1)`` less deaths and surrenders in **both** states, where ``l'(t + 1)``
    is the count carried into month t + 1 before its new business, ``pols_if_at(t + 1,
    "BEF_NB")``, which is no part of month t's movement.  The CI acceleration is
    deliberately absent: it is a transition and not an exit.  On a point issued at the
    valuation date it is :mod:`~.CI_KR_S`'s residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB) - pols_death(t)
            - pols_death_ci(t) - pols_lapse(t) - pols_lapse_ci(t))


def check_pols_roll_fwd():
    """True when the total in-force roll-forward closes in every month of the frame.

    The tolerance is ``roll_fwd_tol`` times ``max(pols_on_books(), 1)``, the lives on the
    books at the valuation instant, since the residual accumulates rounding on that many
    lives; at one life or fewer it is :mod:`~.CI_KR_S`'s.  It reads :func:`proj_len` first,
    as every check does.
    """
    proj_len()
    tol = roll_fwd_tol * max(pols_on_books(), 1.0)                   # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(proj_len()))


def check_ci_state_roll_fwd_resid(t):
    """The two-state transition residual in month t; zero everywhere.

    Two identities added: the pre-CI policies lose exactly their accelerations, deaths and
    surrenders, and the post-CI ones gain exactly the accelerations and lose exactly their
    own deaths and surrenders.  The pre-CI count carried into month t + 1 is read before its
    new business, which is no part of month t's movement.
    """
    pre = (pols_if_pre(t) - (pols_if_pre(t + 1) - pols_new_biz(t + 1)) - pols_ci(t)
           - pols_death(t) - pols_lapse(t))
    post = (pols_if_ci(t + 1) - pols_if_ci(t) - pols_ci(t)
            + pols_death_ci(t) + pols_lapse_ci(t))
    return pre + post


def check_ci_state_roll_fwd():
    """True when both states roll forward and the transition between them balances.

    To ``roll_fwd_tol`` times ``max(pols_on_books(), 1)``, as :func:`check_pols_roll_fwd`'s.
    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = roll_fwd_tol * max(pols_on_books(), 1.0)                   # noqa: F821
    return all(abs(check_ci_state_roll_fwd_resid(t)) <= tol for t in range(proj_len()))


def pols_exit_run(t):
    """The exits from :func:`t_entry` to month t inclusive, summed left to right: the
    running sum ``sum`` keeps, before the error it carries.

    One cell a month, based at :func:`t_entry`, where it is ``0.0`` plus the month's exits,
    ``sum``'s start, the int 0, plus its first term; after it, the running sum before it
    plus the month's exits, the deaths and the surrenders of both states in
    :mod:`~.CI_KR_S`'s grouping, left to right.  0 before ``t_entry()``.  It is
    :mod:`~.CI_KR_S`'s ``sum`` over the months to ``t`` where ``sum`` adds left to right, on
    Python 3.11; from 3.12 ``sum`` carries each addition's rounding error,
    :func:`pols_exit_err`, and adds it back at the end, :func:`pols_exit_cum`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return 0.0 + (pols_death(t) + pols_death_ci(t) + pols_lapse(t) + pols_lapse_ci(t))
    return pols_exit_run(t - 1) + (pols_death(t) + pols_death_ci(t) + pols_lapse(t)
                                   + pols_lapse_ci(t))


def pols_exit_err(t):
    """The rounding error ``sum`` carries over the exits from :func:`t_entry` to month t:
    Neumaier's compensation of :func:`pols_exit_run`.

    0.0 at and before ``t_entry()``, the first term's addition to ``0.0`` being exact; after
    it, the error before it plus the rounding error of adding the month's exits to the
    running sum before it, :func:`pols_exit_run` at ``t - 1``, taken as ``sum`` takes it on
    floats from Python 3.12: the larger operand's difference from the new running sum, plus
    the smaller.  One cell a month, as the running sum is.
    """
    if t <= t_entry():
        return 0.0
    acc = pols_exit_run(t - 1)
    x = pols_death(t) + pols_death_ci(t) + pols_lapse(t) + pols_lapse_ci(t)
    nxt = acc + x
    if abs(acc) >= abs(x):
        e = (acc - nxt) + x
    else:
        e = (x - nxt) + acc
    return pols_exit_err(t - 1) + e


def pols_exit_cum(t):
    """Every exit from :func:`t_entry` to month t inclusive: both states' deaths and
    surrenders.

    :mod:`~.CI_KR_S`'s ``check_decrement_sum_resid`` re-adds the whole history at every
    month with ``sum``, which modelx holds in memory as the square of the frame's months;
    this carries the sum instead, as ``sum`` carries it, from :func:`t_entry`: the running
    sum, :func:`pols_exit_run`, and the error it carries, :func:`pols_exit_err`, added back
    once, unless it is 0 or not a finite number, as ``sum`` adds its compensation back at
    the end (USLIB-SEC-PLAN.md R12; KRLIB-SEC-PLAN.md §6.3, *C*, *Sums*).  So on a point
    issued at the valuation date, whose terms are :mod:`~.CI_KR_S`'s in its order, it is
    :mod:`~.CI_KR_S`'s ``sum`` to the bit where ``sum`` compensates, from Python 3.12, and
    parts from it in its last bits where ``sum`` adds left to right, on 3.11, which
    ``test_model_conventions_kr.py`` floors there.  At its E step this model carried the
    plain running sum alone (KRLIB-SEC-PLAN.md §6.3, *Record — M5*, *Departures* 12), and
    the C step adds the error back, as §6.3's *C* asks.  0 before ``t_entry()``.
    """
    if t < t_entry():
        return 0.0
    total = pols_exit_run(t)
    c = pols_exit_err(t)
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def check_decrement_sum_resid(t):
    """The cumulative-decrement residual at month t; zero everywhere.

    ``l(t_entry)`` less every exit from :func:`t_entry` up to and including month t less
    ``l(t + 1)``, on the total :func:`pols_exit_cum`, in :mod:`~.CI_KR_S`'s order.
    0 before ``t_entry()``.  Because the table terminates, every policy on the books leaves
    by a death or a surrender in one of the two states, and there is no tail state.
    """
    if t < t_entry():
        return 0.0
    return pols_if(t_entry()) - pols_exit_cum(t) - pols_if(t + 1)


def check_decrement_sum():
    """True when every policy on the books leaves by a modelled decrement, in every month.

    To ``roll_fwd_tol`` times ``max(pols_on_books(), 1)``, as :func:`check_pols_roll_fwd`'s.
    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = roll_fwd_tol * max(pols_on_books(), 1.0)                   # noqa: F821
    return all(abs(check_decrement_sum_resid(t)) <= tol for t in range(proj_len()))


def check_pol_val_roll_fwd_resid(u):
    """The 계약자적립액 recursion residual over policy month u; zero everywhere.

    ``(V(u) + P^m 1{u < 12m})(1 + j)`` less ``q_ci^m [a SA + A1(u+1)] + (1 - q_ci^m) q^m
    SA + (1 - q_ci^m)(1 - q^m) V(u + 1)`` on the pricing decrements — the retrospective form
    of the same prospective value, rolling the account the policy month **opens** with into
    the one it **closes** with.  Keyed by the policy month, which :mod:`~.CI_KR_S` passed as
    ``t``.
    """
    pi = prem_net_level_mth_pp() if u < prem_period_mths() else 0.0
    qc = ci_rate_mth_base(u)
    qd = mort_rate_base_mth(u)
    return ((pol_val_pp(u) + pi) * (1.0 + prem_int_rate_mth())
            - qc * (accel_rate() * sum_assured() + epv_resid(u + 1))
            - (1.0 - qc) * qd * sum_assured()
            - (1.0 - qc) * (1.0 - qd) * pol_val_pp(u + 1))


def check_pol_val_roll_fwd():
    """True when the 계약자적립액 rolls forward on its own basis over every policy month of
    the frame, from :func:`d_base`.

    A per-policy amount, so ``val_tol`` times ``max(SA, 1)`` unscaled, as in
    :mod:`~.CI_KR_S`.  It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_pol_val_roll_fwd_resid(u)) <= tol
               for u in range(d_base(), end_mth()))


def check_accel_complement_resid(t):
    """The complement residual for every cohort formed in month t; zero everywhere.

    **The identity this product exists to demonstrate**: what is accelerated and what is
    left add to exactly the 기본보험금 in force when the claim arose, ``a B + r B = B`` and
    ``a f B + (1 - a f) B = B`` [S1] [S2].  Exactly two cohorts can be formed in a month,
    the full one and the 감액 one, both labelled ``duration_mth(t) + 1``, so the check reads
    those two and no others, a cohort that took no entrants skipped, as in
    :mod:`~.CI_KR_S`.
    """
    s = duration_mth(t) + 1
    resid = 0.0
    for r in range(FULL, REDUCED + 1):                               # noqa: F821
        if pols_ci_in(t, r) == 0.0:
            continue
        base = base_benefit_pp(s)
        resid = resid + (accel_benefit_pp(s, r) + resid_nominal_pp(s, r) - base)
    return resid


def check_accel_complement():
    """True when the acceleration and its residual sum to the 기본보험금, every cohort.

    A per-policy amount, so ``val_tol`` times ``max(SA, 1)``, as in :mod:`~.CI_KR_S`.  It
    reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_accel_complement_resid(t)) <= tol
               for t in range(proj_len()))


def check_resid_floor_resid(t):
    """The residual-floor residual for month t; zero everywhere.

    Read at the policy month-end ``duration_mth(t) + 1``, where a post-CI death in month
    ``t`` is paid.  The post-CI death benefit paid, :func:`resid_db_total_pp`, must be at
    or above **both** of its limbs summed over the cohorts on the books, the nominals fixed
    at the accelerations, :func:`resid_nom_total_pp`, and 105% of the account now times
    the post-CI count, so the two shortfalls, each floored above at zero with the value
    first, so that a NaN reaches the check, must vanish.  The aggregate form alone:
    :mod:`~.CI_KR_S` reads each cohort against both limbs at every 계약해당일 too, through
    its ``resid_db_pp``, which this model forms inside the loops that read it (the
    square of the frame a cache by month and cohort would hold), so that a cohort-wise
    sweep here could compare only a maximum it took itself with that maximum's own
    operands, holding on every input (M5's review, finding 8).  The aggregate form holds
    by construction on every input ``Data`` accepts too, each cohort's benefit paid being
    the larger of its two limbs, up to the rounding of the cohorts' counts against the
    totals': so it catches an edit of the amounts paid, their maximum or their floor, and
    no input, as :func:`check_cv_carve_out_resid` does.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    floor = resid_floor_mult() * pol_val_pp(duration_mth(t) + 1)
    return (min(resid_db_total_pp(t) - resid_nom_total_pp(t), 0.0)
            + min(resid_db_total_pp(t) - floor * pols_if_ci(t), 0.0))


def check_resid_floor():
    """True when the post-CI death benefit paid is at or above both of its limbs, summed
    over the cohorts on the books, every month.

    Tested against ``val_tol`` times ``max(SA, 1)`` times ``max(pols_on_books(), 1)``: its
    aggregate terms are won amounts on that many lives, the post-CI ones and those the
    pre-CI may yet send there; at one life or fewer it is :mod:`~.CI_KR_S`'s tolerance.  It
    reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = (val_tol * max(sum_assured(), 1.0)                         # noqa: F821
           * max(pols_on_books(), 1.0))
    return all(abs(check_resid_floor_resid(t)) <= tol
               for t in range(proj_len()))


def check_cv_carve_out_resid(d):
    """The carve-out residual at policy **month-end** d; zero everywhere.

    ``min(CV'(d) - CV(d), 0)``, the value first, so that a NaN reaches the check: **a CI
    claimant is never worse off on surrender than an unaccelerated policyholder at the same
    duration** [S2] [S4].  It holds by construction on every input ``Data`` accepts, ``k``
    at most 1, so it catches a formula edit and no input, as :mod:`~.CI_KR_S`'s does.
    """
    return min(cv_pp_ci(d) - cv_pp(d), 0.0)


def check_cv_carve_out():
    """True when the post-CI surrender value is never below the pre-CI one, at every
    month-end of the frame, ``d = d_base() … end_mth()``.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_cv_carve_out_resid(d)) <= tol
               for d in range(d_base(), end_mth() + 1))


def check_loan_roll_fwd_resid(d):
    """The 보험계약대출 roll-forward residual over policy month d; zero everywhere.

    ``L(d + 1) - (L(d) + Delta(d + 1))(1 + j_L)``, the balance the month closes with against
    the one it opened with and the draw taken at its closing month-end.  Identically zero on
    a point without a loan, as in :mod:`~.CI_KR_S`.  Keyed by the policy month-end, which
    :mod:`~.CI_KR_S` passed as ``t``.
    """
    return (loan_pp(d + 1)
            - (loan_pp(d) + pol_loan_draw(d + 1)) * (1.0 + i_loan_mth()))


def check_loan_roll_fwd():
    """True when the loan balance accumulates at ``j_L`` over every policy month from
    :func:`d_base` but the last of cover.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_loan_roll_fwd_resid(d)) <= tol
               for d in range(d_base(), end_mth() - 1))


def check_net_cf_resid(t):
    """The published cash-flow statement's residual in month t; zero everywhere.

    :func:`net_cf` less the published ``result_cf()`` columns of the same row, written on
    the cells, as :mod:`~.CI_KR_S`'s is.
    """
    return (net_cf(t) - premiums(t) + claims(t, CI) + claims(t, DEATH)  # noqa: F821
            + claims(t, DEATH_CI) + claims(t, LAPSE)                 # noqa: F821
            + claims(t, LAPSE_CI) + claim_expenses(t) + expenses(t)  # noqa: F821
            + commissions(t))


def check_net_cf():
    """True when the net cash flow equals the sum of its published columns, every month.

    Tested against ``val_tol`` times ``max(SA, 1)`` times ``max(pols_on_books(), 1)``: won
    amounts on that many lives, the lives on the books at the valuation instant; at one life
    or fewer it is :mod:`~.CI_KR_S`'s tolerance.  It reads :func:`proj_len` first, as every
    check does.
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
    month.  The columns are :mod:`~.CI_KR_S`'s: ``pols_if`` is the start-of-month count of
    policies in force in **both** states, the weight on the maintenance expense of the same
    row; ``net_cf`` carries the income-positive sign; the five ``claims_*`` columns are
    published rather than their total.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_ci": [claims(t, CI) for t in ts],                # noqa: F821
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_death_ci": [claims(t, DEATH_CI) for t in ts],    # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "claims_lapse_ci": [claims(t, LAPSE_CI) for t in ts],    # noqa: F821
            "claim_expenses": [claim_expenses(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of policy counts and decrement rates, one row per month.

    The same rows as :func:`result_cf`.  :mod:`~.CI_KR_S`'s columns, with
    ``pols_new_biz``, the part of ``pols_if`` issued in month t, second, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it.  The two states side by side, so
    that the migration from ``pols_if_pre`` to ``pols_if_ci`` can be read directly; the
    three rate columns are the **monthly** decrements applied, 0 outside cover, where the
    model evaluates no rate, the report asking each month whether it is in cover first.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_if_pre": [pols_if_pre(t) for t in ts],
            "pols_if_ci": [pols_if_ci(t) for t in ts],
            "pols_if_pay": [pols_if_pay(t) for t in ts],
            "pols_ci": [pols_ci(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_death_ci": [pols_death_ci(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_lapse_ci": [pols_lapse_ci(t) for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "ci_rate_mth": [ci_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) if is_active(t) else 0.0 for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_val():
    """Result table of the account, the surrender values and the benefit levels, by t.

    Indexed by the same ``t`` as :func:`result_cf`, and every value column is the value at
    the policy month-end that **closes** month ``t``, ``d = duration_mth(t) + 1``, the
    amount a claim or a surrender arising in the row's own month is paid.
    ``accel_benefit_pp`` and ``resid_nominal_pp`` are read at that label, the full cohort
    the row's own accelerations form; ``loan_pp`` is the balance the row is netted by,
    ``d = duration_mth(t)``, as in ``claims()``.  Each column is 0 outside cover, on the
    rows before a point issued later.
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
            "cv_pp_ci": [cv_pp_ci(duration_mth(t) + 1) if is_active(t) else 0.0
                         for t in ts],
            "base_benefit_pp": [base_benefit_pp(duration_mth(t) + 1) if is_active(t)
                                else 0.0 for t in ts],
            "accel_benefit_pp": [accel_benefit_pp(duration_mth(t) + 1, FULL)  # noqa: F821
                                 if is_active(t) else 0.0 for t in ts],
            "resid_nominal_pp": [resid_nominal_pp(duration_mth(t) + 1, FULL)  # noqa: F821
                                 if is_active(t) else 0.0 for t in ts],
            "resid_db_avg_pp": [resid_db_avg_pp(t) for t in ts],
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

CI = 0

DEATH = 1

DEATH_CI = 2

LAPSE = 3

LAPSE_CI = 4

ALL = 5

CANCER = 0

AMI = 1

STROKE = 2

OTHER = 3

LTC = 4

FULL = 0

REDUCED = 1

issue_age_min = 15

issue_age_max = 60

omega_age_max = 110

sum_assured_min = 10000000.0

sum_assured_max = 200000000.0

loan_cap_rate = 0.8

net_prem_ratio = 0.8

surr_chg_rate = 0.05

surr_chg_coef_cap = 20.0

surr_chg_sa_rate = 0.01

surr_chg_years_cap = 7.0

ci_cover_end_age = 100.0

ci_wait_days = 90.0

first_year_factor = 0.5

breast_share_m = 0.005

breast_share_f = 0.268

lapse_ll_first = 0.1

lapse_ll_target = 0.001

lapse_post_paidup = 0.008

lapse_ci_factor = 0.5

expense_acq = 500000.0

expense_maint = 5000.0

expense_claim = 300000.0

inflation_rate = 0.01

comm_init_rate = 0.8

comm_renewal_rate = 0.03

roll_fwd_tol = 1e-10

val_tol = 1e-08

math = ("Module", "math")

pd = ("Module", "pandas")
