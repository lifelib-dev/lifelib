# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Term_KR_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.Term_KR_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[10]`` is an ItemSpace projecting the table's eleventh row, model point 11,
:mod:`~.Term_KR_S`'s anchor cell restated in force 130 months, and :func:`point_id` is its
label::

    >>> Projection[10].result_cf()          # one row per month from the valuation date
    >>> Projection[10].result_pols()        # the counts behind it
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

This is :mod:`~.Term_KR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.1), and
then made to compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
A formula of :mod:`~.Term_KR_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, or where it read a policy month as
``t``; every other formula is :mod:`~.Term_KR_S`'s own, the caps on mortality, on the
accidental share and on the renewal decline, each with its bound second, among them.
``products/term_life/model-sec.md`` lists the rewritten cells with the reason for each.
Making it compile changed how each cell reads its inputs and spells its codes, and no
number: every model point attribute a projection cell uses is read as a number from a
``Data`` vector, every table as an array indexed by integers, every timing and kind is an
int code (*Codes*, below), every text column is decoded into the number a formula branches
on, and every sum Python's ``sum`` took is written out as the loop ``sum`` runs.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model
point, however old the policy, month ``t`` runs from time ``t`` to time ``t + 1``, and the
frame is ``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts the months from the
valuation date to the end of cover. Row ``t`` is the same month for every point, so the
frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months**, the months the policy has been in force at
time ``t``: ``duration_mth(t) = duration_mth_init() + t``, where
:func:`duration_mth_init` is read from the model point — positive for a policy in force at
the valuation date, 0 for one issued at it, ``-k`` for one issued ``k`` months later, at
most ten years later. Everything contractual reads it: the contractual 1-based label
``policy_year(t) = duration_mth(t) // 12 + 1``, the attained 보험나이 ``age(t) =
age_at_entry() + duration_mth(t) // 12``, the renewal index and through it the premium of
each cycle, the lapse curve, the months the premium is payable in, the boundary months of
the renewal decline, the waiver's reset, the first month of a renewed cycle, renewal
commission from the second policy year and the maturity at the end of cover.
:func:`end_mth` is :mod:`~.Term_KR_S`'s frame from issue on that clock, the policy month
cover ends at.

One input reads the valuation clock instead: expense inflation,
``inflation_factor(t) = (1 + inflation_rate) ** (t // 12)``, its text unchanged, now
stepping on each anniversary of the valuation date, so that the maintenance charge is in
valuation-date won for every point alike. Acquisition and the initial commission are
charged per policy issued, in the issue month, and not inflated, as in
``basiclife.BasicTerm_SE``.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.Term_KR_S` computes: every cell the two share agrees at every argument
:mod:`~.Term_KR_S` evaluates in its sweep, but ``pols_if_init``, now the count already in
force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_kr.py`` asserts it cell by cell.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the
count carried in from ``t - 1`` (``BEF_NB``) plus the month's new business,
:func:`pols_new_biz`, before the month's decrements. A point in force at the valuation
date opens with :func:`pols_if_init`, its ``policy_count``; one issued at or after the
valuation date opens with none, and takes its ``policy_count`` as new business in its
issue month. The count carried in takes the previous month's 부활 reinstatements and gives
up the previous month's maturities, as :mod:`~.Term_KR_S`'s ``pols_if`` does. The
recursion's base is :func:`t_entry`, the first month on the books, and nothing is counted
before issue: there every count, and so every cash flow, is zero.
:mod:`~.Term_KR_S`'s four timings are kept, ``BEF_DECR``, ``BEF_LAPSE``, ``BEF_DECLINE``
and ``AFT_DECR``, and ``BEF_NB`` is the one running in force adds.
Every survivor of the frame's last month leaves through :func:`pols_maturity`, so the count
carried into ``t = proj_len()``, the month after the frame, is 0.0, as
:mod:`~.Term_KR_S`'s ``pols_if(proj_len())`` is; every flow but the pool's expiries, and
every count but the pool, is zero there too (:func:`is_active`): the pool still holds the
lapses inside the 부활 window, which expire from it as :mod:`~.Term_KR_S`'s do.

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.Term_KR_S` carries into the month
a point is valued at, measured at the valuation instant, the start of month 0, after the
previous month's reinstatements and before any month-0 event:

* :func:`premium_mth_pp_init`, the monthly premium of the 보험기간 under way, one cycle on
  a 갱신형 point and the whole term on a 비갱신형 one, fixed at that term's start at the
  scale then in force: history, read where the term began before the valuation month and
  blank elsewhere (:func:`premium_held`);
* :func:`wop_waived_frac_init`, the share of the policies in force whose premium is
  waived;
* and, in the companion ``lapse_pool_sec.csv``, the 부활 pool by vintage,
  :func:`lapse_pool_init`, the lives of each month's lapses still inside the window at the
  valuation instant, after the reinstatements already made, counted as the policies are,
  so that a point counting no policy in force keeps its pool.

Each is read from the model point or the companion, never recomputed from a Reference or a
table, which is an assumption from the valuation date on. An event that falls at the
valuation date itself is month 0's, the projection's first, made at the References and the
tables of the valuation date, as on a point issued then: on a point valued in the first
month of a renewed cycle, that 갱신's repricing is made at today's scale, the waiver resets
and the commission at a 갱신 falls at ``t = 0``. The premiums paid to date, which the
만기환급형's maturity benefit returns, need no column: a 만기환급형 point is 비갱신형, which
``Data`` holds, so they are the premium of its one term times the months it has fallen due
(:func:`cum_prem_pp`).

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/term_life/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Term_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The four assumption tables are the files :mod:`~.Term_KR_S` reads, read in place; the
model point table and the 부활 pool are this model's own. Each table has a filename
Reference and a reader Cells, both on :mod:`~.Term_KR_SEC.Data`, reached here through the
``data`` Reference:

======================  ==================================  ==========================
Reference               Cells                               File
======================  ==================================  ==========================
model_point_file        data.model_point_table()            model_point_table_sec.csv
lapse_pool_file         data.lapse_pool()                   lapse_pool_sec.csv
mort_table_file         data.mort_table()                   mort_table.csv
rate_class_file         data.rate_class_table()             rate_class_table.csv
prem_rate_file          data.prem_rate_table()              prem_rate_table.csv
lapse_table_file        data.lapse_table()                  lapse_table.csv
======================  ==================================  ==========================

No cell here but :func:`model_point`, a reporting cell, reads the readers' DataFrames, and
the label accessors read through it. Every other reads :mod:`~.Term_KR_SEC.Data`'s vectors
and arrays, one element at a time: a model point's attribute at its position,
``data.issue_age()[idx]``, decoded already into the number the formula needs, the rate
class with the sex into its two relativities; the mortality table at the sex's row and the
attained age less the table's first, ``data.mort_table_array()[sex_code(), x -
data.mort_age_first()]``, and its accidental rate beside it; the pool at the point and the
lag, ``data.lapse_pool_init()[idx, lag]``; the lapse curve's three endpoints, floats; and
the premium scale's published cells row by row, and its anchors at the form and the sex.
``Data``'s docstring lists them.

.. rubric:: Codes

What :mod:`~.Term_KR_S` spells as text, a timing or a kind, is here an int Reference named
as the text it replaces, so that every cell takes and returns C numbers. A call site reads
as it did, less the quotes: ``pols_if_at(t, BEF_DECR)``, ``claims(t, DEATH)``.

=============  =====  ===========================================================
Reference      Value  Meaning
=============  =====  ===========================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE      2      :func:`pols_if_at`: after the month's deaths, before its lapses
BEF_DECLINE    3      :func:`pols_if_at`: after its lapses, before the renewal decline
AFT_DECR       4      :func:`pols_if_at`: the end of the month, after its decrements
DEATH          0      :func:`claims`: the sum assured on death
ACC_DEATH      1      :func:`claims`: the second sum assured on accidental death
ACCEL          2      :func:`claims`: the 선지급서비스특약 acceleration
MATURITY       3      :func:`claims`: the 만기환급형's return of the premiums paid
LAPSE          4      :func:`claims`: the lapse benefit, nil by product design
ALL            5      :func:`claims`: the five kinds' total
=============  =====  ===========================================================

A code a cell takes indexes that cell's cache, a C array of six codes a month for
:func:`pols_if_at` and :func:`claims` alike, whose six kinds set the width, so codes are
numbered densely from 0. Timings are numbered in the order of their instants within the
month, ``BEF_NB`` before ``BEF_DECR``, as in every SEC model, then :mod:`~.Term_KR_S`'s three
others in its processing order; kinds in :func:`result_cf`'s order, the order
:mod:`~.Term_KR_S` adds them in its total, and then ``ALL``, which is :mod:`~.Term_KR_S`'s
``kind=None``. A code a cell does not take raises, ``invalid timing`` or ``invalid kind``:
the timing 5, inside the width, among them. They are References, not cells, so the symbol
map below does not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`sex`, :func:`renewal_type`,
:func:`rate_class`, :func:`maturity_form`, :func:`premium_mode` and
:func:`contract_boundary`, and the reports :func:`result_cf` and :func:`result_pols`
return Python values, a table row, text and DataFrames, for a reader and for the
comparison with :mod:`~.Term_KR_S`, which has every one of them but :func:`result_pols`. No
cell but these calls a label accessor or a report: every other reads the number ``Data``
decoded from the same column instead, the sex's row and the form's, the renewal structure's
and the contract boundary's flags and the class's relativities. So they stay Python when
the model compiles, and every other cell returns a C ``bint``, ``long long`` or ``double``.
Each label validates its column, as :mod:`~.Term_KR_S`'s do, :func:`premium_mode` among
them, so each returns text or raises. The seven checks, :func:`check_pols_roll_fwd`,
:func:`check_lapse_pool`, :func:`check_pols_payer`, :func:`check_prem_level`,
:func:`check_decline_timing`, :func:`check_waiver_reset` and :func:`check_net_cf`, are
reporting cells too, which no cell calls, and each compiles to a ``bint``, a verdict over
cells that compile.

.. rubric:: The age basis

Every age in this model is **보험나이** (*boheom nai*, insurance age): 만나이 with
fractions of six months or more rounded up, incrementing on the **policy anniversary** and
not on the birthday [S2 제22조] [REG-R25 제21조]. It is the contractual age, the index of
every Korean rate card, and the basis the 경험생명표 is graduated on, so the model point
ages, the premium table and the mortality table are all on one basis and no shift is
applied. Its step falls on the policy clock, at ``duration_mth(t) = 12, 24, ...``, wherever
the valuation date falls.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` wherever that model has an
analogue — ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for
rates, ``*_pp`` for per-policy amounts, ``claims(t, kind)`` with a ``kind`` code,
``pols_if_at(t, timing)`` for the within-month in-force reads. What running in force adds
is named as ``basiclife.BasicTerm_SE`` names it: ``duration_mth`` read from the model
point, ``policy_count``, ``pols_new_biz``, ``pols_if_at``'s ``BEF_NB`` timing,
``is_active`` and ``result_pols``'s new column. ``duration_mth_init``, the policy months
completed at the valuation date, takes ``UL_US_S``'s name; ``t_entry`` and ``end_mth`` are
uslib's and uklib's; each opening-state cell is the cell it opens with ``_init`` added, and
a cell keyed by the renewal index rather than the month takes ``_k``. What compiling adds
is named as ``basiclife.BasicTerm_SC`` names it: ``idx``, ``point_id`` and the ``Data``
vectors under their columns' names; a decoded text column is the number it selects,
``sex_code`` the sex's row of the tables, ``form_code`` the form's, and ``is_gaengsin``,
``is_rop`` and ``is_current_term`` the flags of the renewal structure, the maturity form
and the contract boundary; and ``mort_table_mean_anchor`` is ``mort_table_mean`` at the
anchor cell's ages. The technical notes use compact actuarial symbols instead. The mapping
is:

=========================  ==============================  ============================
Notes symbol               Cells                           Meaning
=========================  ==============================  ============================
(row label)                model_point()                   The selected model point row
(none)                     point_id()                      The model point's label
t                          (the index of result_cf)        Month from valuation, 0-based
(none)                     duration_mth_init()             Policy months at t = 0
(none)                     duration_mth(t)                 Policy months at month t
(none)                     t_entry()                       First month on the books
(none)                     is_active(t)                    Whether month t is in cover
y(t)                       policy_year(t)                  Policy year label, 1-based
x                          age_at_entry()                  가입나이, 보험나이
x + floor(d/12)            age(t)                          Attained 보험나이 in month t
(none)                     sex()                           Rating factor, M or F
(sex decoded)              sex_code()                      The sex's row of the tables
(none)                     renewal_type()                  gaengsin or bi_gaengsin
(structure decoded)        is_gaengsin()                   The 갱신형's flag
(none)                     rate_class()                    표준체 / 비흡연자 / 건강체 ...
(none)                     maturity_form()                 pure or rop (만기환급형)
(form decoded)             form_code()                     The form's row of the scale
(form decoded)             is_rop()                        The 만기환급형's flag
n                          policy_term()                   보험기간, in years
n_p                        pay_term()                      납입기간, in years
w_r                        renew_ceiling()                 보험나이 renewal stops
(horizon)                  horizon_ceiling()               Years from entry to w_r
N_y                        proj_years()                    Frame from issue, in years
12 N_y                     end_mth()                       Policy month cover ends at
(frame)                    proj_len()                      Months to the end of cover
(none)                     contract_boundary()             ceiling or current_term
(boundary decoded)         is_current_term()               current_term's flag
k                          term_index(t)                   Renewal index, 1 in the first
x_k                        term_start_age(k)               보험나이 at cycle k start
m_k                        term_len(k)                     Length of cycle k, truncated
m_k^p                      term_pay_years(k)               Paying years inside cycle k
SA                         sum_assured()                   보험가입금액, level
i_p                        prem_int_rate                   적용이율, 2.50%
g                          pay_factor(k)                   Shortened-pay uplift
r(sex, x_k, m_k)           prem_rate_mth_k(k)              Rate per 100,000,000, cycle k
r(sex, x, m)               prem_rate_mth(t)                The same, in month t
qbar(x, m)                 mort_table_mean(x, m)           Mean table rate over m years
qbar(x_a, m_a)             mort_table_mean_anchor()        The anchor cell's mean
P_m(k)                     premium_mth_pp_k(k)             Cycle k's premium, today
(P_m at t = 0)             premium_mth_pp_init()           Premium of the term under way
(none)                     premium_held(t)                 Whether month t reads it
P_m                        premium_mth_pp(t)               Monthly office premium
P_a                        prem_pp(t)                      Annualized premium, 12 P_m
(none)                     prem_payable(t)                 1 inside the 납입기간, else 0
(none)                     cum_prem_pp(t)                  Premiums paid to date, per pol
(table)                    mort_rate_at_age(x)             표준체 table rate at an age
(table)                    acc_mort_rate_at_age(x)         예정 재해사망률 at an age
(class)                    class_mort_ratio()              Rate-class mortality ratio
(class)                    class_prem_ratio()              Rate-class premium ratio
(basis)                    mort_rate_base(t)               Class table rate in month t
(margin removal)           mort_be_factor                  Best-estimate factor, 0.85
q(t)                       mort_rate(t)                    Annual death rate at age(t)
q^m(t)                     mort_rate_mth(t)                Monthly death decrement
a_q(t)                     acc_mort_share(t)               Accidental share of q(t)
w(t)                       lapse_rate(t)                   Annual ordinary lapse rate
w^m(t)                     lapse_rate_mth(t)               Monthly lapse decrement
d(t)                       renewal_decline_rate(t)         Renewal-decline rate
d_0                        renewal_decline_base            Flat decline rate, 20%
beta                       renewal_decline_beta            Decline elasticity, 0 off
d_max                      renewal_decline_max             The decline's cap, 40%
(none)                     policy_count()                  Policies the point stands for
l(0)                       pols_if_init()                  Count in force at t = 0
(none)                     pols_new_biz(t)                 Policies issued in month t
l(t)                       pols_if(t)                      Count weighting month t
(within-month)             pols_if_at(t, timing)           BEF_NB / BEF_DECR / ...
D(t)                       pols_death(t)                   Expected death claims
(none)                     pols_lapse(t)                   Ordinary lapses
(none)                     pols_decline(t)                 Renewal declines
(none)                     pols_maturity(t)                Cover ending at the horizon
lap(t)                     pols_lapse_pool(t)              Reinstatable population
(lap at t = 0, by lag)     lapse_pool_init(lag)            Pool vintage lag at t = 0
rho                        reinstate_rate_eff()            Reinstatement rate, monthly
(window)                   reinstate_window                36 months [S2 제28조]
(none)                     pols_reinstate(t)               부활 into l(t+1)
(none)                     pols_lapse_expire(t)            Pool leavers, window expired
u(t)                       wop_waived_frac(t)              Fraction premium-waived
(u at t = 0)               wop_waived_frac_init()          The fraction at t = 0
(none)                     pols_waived(t)                  Policies with premiums waived
(none)                     pols_payer(t)                   Policies paying premium
A                          accel_amount()                  선지급 accelerated amount
i_s                        accel_disc_rate                 평균공시이율, 2.50%
a(t)                       accel_share(t)                  Acceleration take-up
(payout formula)           accel_payout_pp(t)              Discounted acceleration
P_m x payers               premiums(t)                     Premium income
SA x D(t)                  claims(t, kind)                 Benefit outgo by kind
ec                         expense_claim                   Claim expense per claim
ec x D(t)                  claim_expenses(t)               Claim expense outgo
(none)                     inflation_factor(t)             Expense inflation factor
E0                         expense_acq                     Acquisition expense
e(t)                       expenses(t)                     Acquisition + maintenance
c0                         comm_init_pp()                  Initial commission per policy
c_r                        comm_renewal_rate               Renewal commission rate
(none)                     comm_new_term(t)                Commission at a 갱신
(none)                     commissions(t)                  Commission outgo
CF(t)                      net_cf(t)                       Net cash flow, income positive
(none)                     result_pols()                   The counts, month by month
=========================  ==============================  ============================

Four names needed care in :mod:`~.Term_KR_S`, and keep their reasons here.

``d(t)`` is spelled :func:`renewal_decline_rate` and never any variant of ``lapse``, and
never ``renew_rate``, which reads as its complement. It is a different event at a
different time from a different population.

``q(t)`` is the decrement and ``qbar(x, m)`` is a mean of **table** rates used by the
premium scale. Those are different quantities on different bases — one is best-estimate
and one is not — so :func:`mort_rate` is the decrement and :func:`mort_table_mean`
averages :func:`mort_rate_at_age`, which reads the table unadjusted.

``P_m(k)`` is indexed by the *renewal cycle* in the notes and by the month here.
:func:`premium_mth_pp` takes ``t`` and resolves the cycle through :func:`term_index`;
:func:`premium_mth_pp_k` is the cycle-keyed premium at today's scale, which a cycle starting
from the valuation date on is priced at, and which :func:`comm_init_pp` reads for the first
cycle, where :mod:`~.Term_KR_S` read the premium of policy month 0 passed as ``t``. The
premium is level within a 보험기간, and :func:`check_prem_level` asserts it.

``lap(t)`` is spelled :func:`pols_lapse_pool` because it is a **stock**, the lapsed lives
still inside the three-year 부활 window, whereas :func:`pols_lapse` is the month's **flow**
into it.

.. rubric:: 갱신 reprices, and it also resets things

As in :mod:`~.Term_KR_S`: at a renewal boundary the premium is recomputed at attained
보험나이 on the whole 기초율 then in force [S9] [S15], the renewal is issued on a new
product code [S9] [S15], and the count is continuous across the boundary. **A premium
waiver already running does not survive the renewal** [S6]: :func:`wop_waived_frac` resets
to zero in the first month of every renewed cycle, on the policy clock, and
:func:`check_waiver_reset` asserts it. The suicide and contestability clocks do not restart
and neither is monetized. No acquisition expense and, in the base run, no commission is
paid at a renewal (``comm_new_term_rate`` is 0). Truncation at the ceiling shortens the
**cycle**, not the horizon [S6]: :func:`term_len`.

In force, the scale **then in force** is what makes the premium of the term under way
history. It was fixed when that 보험기간 began, and rate cards are repriced, so the model
point carries it, :func:`premium_mth_pp_init`, and every month of that term reads it: the
premiums, the acceleration's premium deduction, the premium-level check and the renewal
decline at the cycle's end, whose jump divides the renewed premium by it. The renewals
from the valuation date on are priced at today's scale, which is what the assumption
tables and the References hold; the 적용이율, ``prem_int_rate``, a Reference, prices the
shortened-pay uplift of every cycle priced from the valuation date on, and of none
before it.

.. rubric:: Renewal decline is not lapse

:func:`renewal_decline_rate` is non-zero **only** in a boundary month, the last month of a
cycle that is not the last of the frame, ``(duration_mth(t) + 1) mod 12n = 0`` on the
policy clock, and the exits it produces are taken **after** mortality and after ordinary
lapse, as in :mod:`~.Term_KR_S`. The rate is **[std] 20%**, published nowhere in Korea
[S7] [S16]; ``renewal_decline_max`` is the top of an arguable range of 5% to 40%, and with
the optional elasticity on the decline responds to the premium jump at the boundary,
``P_a(k+1)/P_a(k)``.

.. rubric:: One decrement, one benefit

A Korean term policy pays the 보험가입금액 on death within the 보험기간 and nothing else
[S2 제4조·제23조]; there is no Korean analogue of the Japanese 高度障害保険金. What the 장해
state does instead is switch the premium off, the 보험료 납입면제 on a 장해지급률 of 50% or
more from any cause [S2 제5조], which is :func:`wop_waived_frac`; and an acceleration under
선지급서비스특약 splits the death decrement rather than adding to it (:func:`accel_share`),
as the 재해사망 uplift does (:func:`acc_mort_share`).

.. rubric:: Lapse pays nothing, and there is no policy loan

On the representative 전기납 무해지 contract the 약관 pays **nothing at any duration** [S2
제33조제2항], and the [S1] carrier's published 해약환급금 예시 for the same shape shows 0.0% at
all eleven durations printed [S1]. So an ordinary lapse is a pure decrement:
``claims(t, LAPSE)`` exists and returns zero, and ``result_cf()`` carries the zero
column. There is no 보험계약대출 and no 자동대출납입 in fact [S2 제34조] [REG-R28].

.. rubric:: The premium chassis

As in :mod:`~.Term_KR_S`::

    P_m(k) = r(form, sex, x_k, m_k) * c_p(class, sex) * g(k) * SA / 100,000,000
    x_k    = x + (k - 1) * n
    m_k    = min(n, w_r - x_k)
    P_a(k) = 12 * P_m(k)

rounded half up to the nearest 10 won, the granularity the anchor carrier quotes [S12]. The
published cell is used where one exists, and otherwise the **[std]** extension off the
``is_anchor`` row of the matching form and sex, ``r = r_anchor * qbar(x, m) / qbar(x_a,
m_a)``.

.. rubric:: Modules that are off in the base run

The modules of :mod:`~.Term_KR_S` are kept: 보험료 납입면제 (``waiver``),
선지급서비스특약 (``accel``), 부활 (``reinstatement``) and the 재해사망 uplift
(``acc_death``), model point columns; the contract boundary (``contract_boundary``),
``current_term`` truncating at the end of the cycle in force at the valuation date, which
on a point in force is :func:`end_mth`'s cycle, not the first; and the renewal-decline
elasticity and the commission at a 갱신, References. Each carries its state in force, so a
point valued at any month continues as it would have from issue, and a module a Reference
switches on at the valuation date reads the state the model point carries: the 부활 pool is
carried on every point in force whether the module is on or not, since
:mod:`~.Term_KR_S` tracks and publishes it either way.

.. rubric:: The contract's bounds

:mod:`~.Term_KR_S` enforces none of the product's bounds. :func:`proj_len` holds a point to
them, through lower-case References: an issue age from ``issue_age_min``, 19, to
``issue_age_max``, 65; a 갱신형 ceiling of ``renew_ceiling_max``, 보험나이 80, or less; and
a sum assured from ``sum_assured_min``, 30,000,000 won, to ``sum_assured_max``,
500,000,000. ``Data`` holds the menus to their sets, as it holds each code: a 년만기 term of
10, 20 or 30 years or a 세만기 expiry of 60, 65, 70, 80 or 90, the 갱신형's 10-year cycle,
전기납, 10년납 or 20년납, 월납, and cover in units of 10,000,000 won (``product-spec.md``).

Each bound on an age is an int, which the compiled model holds as a C ``long long``: a
float set on one is truncated as it is set, 19.5 to 19, and NaN or an infinity raises as it
is set, naming nothing. modelx refuses each by name on every point, :func:`proj_len`
refusing a bound that is not a finite whole number before a message prints it as an int,
so set each as a whole number; the sums assured are amounts, floats, as the compiled model
holds them. No formula but :func:`proj_len`'s refusals reads a bound, so a bound truncated
changes which points are refused, never a number of a point both engines accept.
``reinstate_window`` and ``accel_prognosis_months``, which the projection computes with,
are floats instead, 36.0 and 12.0, C ``double`` s compiled, refused in both engines unless
each is a whole number of months, so that a window or a prognosis that is not is refused
as set, where an int would be truncated when the model compiles (KRLIB-SEC-PLAN.md §6.1,
*Decided* 5). The window's months are counted to, never converted: the pool's loops count
their bounds up to it, the vintage that expires is found by counting to it, and
:func:`proj_len` compares the pool's lags with ``min(W, d)`` as a float.

.. rubric:: Sign convention and the timing of the monthly step

:func:`net_cf` is **income positive** — premiums less claims, claim expense, expenses and
commission — the library-wide sign, so there is no outgo-positive ``liability_cf``
companion. Premiums are monthly in advance, claims fall at the end of the month of death,
and the decrements act inside the month they belong to.

.. rubric:: What is not modelled, and why

As in :mod:`~.Term_KR_S`: 감액 is a re-parameterization of the model point rather than a
decrement **[std scope]**; 증액 is not available; 청약철회 and the 위법계약의 해지 are out of
scope; the rate class is a state the contract moves in both directions and this model does
not carry the transition [S2 건강체서비스특약Ⅱ 제4조] [S11] [S12]; and the claim timetable
pays at the step the claim arises in [S2 제9조]. The 부활 arrears are not monetized.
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

    Row ``idx`` of this model's own table, which carries the in-force interface beside
    :mod:`~.Term_KR_S`'s columns, checked as :mod:`~.Term_KR_SEC.Data` reads it, for a
    reader who wants every column at once: a reporting cell (the Space docstring), which no
    projection cell reads.  Each attribute a formula reads has an accessor below, which
    reads its own ``Data`` vector instead.
    """
    return data.model_point_table().iloc[idx]                        # noqa: F821


def point_id():
    """The label of the selected model point, its ``point_id``, from ``Data.point_id``.

    ``Projection`` is indexed by position, ``idx``, as ``basiclife.BasicTerm_SC`` is; the
    label is what a reader finds in the table, so every refusal names it.
    """
    return int(data.point_id()[idx])                                 # noqa: F821


def sex():
    """The sex (M / F) of the 피보험자, a rating factor of every Korean rate card [S4].

    A reporting cell (the Space docstring), :mod:`~.Term_KR_S`'s, which returns the column
    as read, refusing any other value: no projection cell reads it here, and each reads
    ``Data``'s decode of the same column instead, :func:`sex_code`.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def sex_code():
    """The row of the mortality table and of the premium scale the sex selects, from
    ``Data.sex_code``: 0 for M, 1 for F.

    ``Data`` decodes the ``sex`` column into the row ``Data.mort_table_array`` and the
    premium scale's vectors number the sexes by, and refuses a sex other than the two.
    """
    return int(data.sex_code()[idx])                                 # noqa: F821


def age_at_entry():
    """x: the 가입나이 (issue age) in **보험나이** [S2 제22조] [REG-R25 제21조].

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.
    :func:`proj_len` refuses an issue age outside ``issue_age_min`` to ``issue_age_max``,
    19 to 65, the composite's envelope [S1] [S6] [S9] [S11] [S12].  From
    ``Data.issue_age``, ``int`` of the column as :mod:`~.Term_KR_S` reads it, which ``Data``
    holds to a whole number.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def renewal_type():
    """``gaengsin`` for a 갱신형 contract, ``bi_gaengsin`` for a 비갱신형 one.

    A 갱신형 contract renews automatically at attained 보험나이 to the ceiling with no 고지
    and no underwriting [S6] [S9] [S15]; a 비갱신형 contract has one 보험기간, one premium
    and no repricing [S1] [S12].  A reporting cell (the Space docstring),
    :mod:`~.Term_KR_S`'s, which returns the column as read, refusing any other value: each
    projection cell branches on ``Data``'s decode of the same column instead,
    :func:`is_gaengsin`.
    """
    v = model_point()["renewal_type"]
    if v not in ("gaengsin", "bi_gaengsin"):
        raise ValueError("invalid renewal_type: expected gaengsin or bi_gaengsin")
    return v


def is_gaengsin():
    """Whether the contract is 갱신형, ``gaengsin``, the renewable one, from
    ``Data.is_gaengsin``.

    ``Data`` decodes the ``renewal_type`` column as :mod:`~.Term_KR_S`'s ``renewal_type()
    == "gaengsin"`` compares it, and refuses a structure other than ``gaengsin`` and
    ``bi_gaengsin``.
    """
    return bool(data.is_gaengsin()[idx])                             # noqa: F821


def rate_class():
    """The underwriting class: 표준체 / 비흡연자 / 건강체 / 슈퍼건강체.

    Spelled ``standard`` / ``nonsmoker`` / ``preferred`` / ``super_preferred``.  The class
    is a **state and not a parameter** in the contract, moving in both directions [S2
    건강체서비스특약Ⅱ 제4조]; this model does not carry the transition.  A reporting cell
    (the Space docstring), :mod:`~.Term_KR_S`'s, which returns the column as read, refusing
    any other value: no projection cell reads it here, and each reads ``Data``'s decode of
    the class and the sex instead, :func:`class_mort_ratio` and :func:`class_prem_ratio`.
    """
    v = model_point()["rate_class"]
    if v not in ("standard", "nonsmoker", "preferred", "super_preferred"):
        raise ValueError("invalid rate_class")
    return v


def maturity_form():
    """``pure`` for the 순수보장형, ``rop`` for the 만기환급형 [S1] [S8] [S12].

    The 만기환급형 returns exactly 100% of the premiums paid at maturity, computed as if any
    waived premiums had been paid [S1] [S12].  ``Data`` holds it to a 비갱신형 point, the
    contract writing no 갱신형 만기환급형 (KRLIB-SEC-PLAN.md §6.1, *Decided* 2), so that its
    premiums paid are one term's premium, which the point carries (:func:`cum_prem_pp`).
    A reporting cell (the Space docstring), :mod:`~.Term_KR_S`'s, which returns the column
    as read, refusing any other value: each projection cell reads ``Data``'s decode of the
    same column instead, :func:`form_code` and :func:`is_rop`.
    """
    v = model_point()["maturity_form"]
    if v not in ("pure", "rop"):
        raise ValueError("invalid maturity_form: expected pure or rop")
    return v


def form_code():
    """The premium scale's form the maturity form selects, from ``Data.form_code``: 0 for
    pure, the 순수보장형, 1 for rop, the 만기환급형.

    ``Data`` decodes the ``maturity_form`` column into the form the premium scale's cells
    and anchors are numbered by, and refuses a form other than the two.
    """
    return int(data.form_code()[idx])                                # noqa: F821


def is_rop():
    """Whether the maturity form is the 만기환급형, ``rop``, whose maturity returns the
    premiums paid: ``Data.form_code`` is 1 there.

    :mod:`~.Term_KR_S`'s comparison, ``maturity_form() == "rop"``, on ``Data``'s decode of
    the column.
    """
    return bool(data.form_code()[idx] == 1)                          # noqa: F821


def policy_term():
    """n: the 보험기간 in years — the *priced* term, not the projection horizon.

    Read from ``term_y`` on a 년만기 point and implied by ``expiry_age`` on a 세만기 one,
    ``term_y`` 0 [S1] [S9] [S12] [S17].  On a 갱신형 contract this is the length of one
    **cycle**, 10 years, which ``Data`` holds, and the horizon is :func:`horizon_ceiling`.
    ``Data.policy_term`` reads each column as :mod:`~.Term_KR_S` does.
    """
    return int(data.policy_term()[idx])                              # noqa: F821


def pay_term():
    """n_p: the 납입기간, in policy years from issue, over which premium is payable.

    ``0`` in the model point table means **전기납**, which resolves to the frame from issue
    in years, :func:`proj_years`, as :mod:`~.Term_KR_S` resolves it, so the payment period
    never ends before the cover does.  Under ``current_term`` on a 갱신형 point valued in a
    later cycle that frame is the cycle in force, and the lapse curve's 납입기간 follows it
    (KRLIB-SEC-PLAN.md §6.1, *Decided* 1).  Shortened pay, 10년납 or 20년납, is the only way
    the 무해지 form's post-완납 step-up can arise, and with it the 0.8% ultimate lapse
    [REG-R27].
    """
    v = data.pay_term_y()[idx]                                       # noqa: F821
    return proj_years() if v <= 0 else int(v)


def renew_ceiling():
    """w_r: the 보험나이 at which renewal stops, 80 on the composite [S6].

    :func:`proj_len` refuses a 갱신형 point whose ceiling is above ``renew_ceiling_max``,
    80.  Inert on a 비갱신형 point.  From ``Data.renew_ceiling``.
    """
    return int(data.renew_ceiling()[idx])                            # noqa: F821


def sum_assured():
    """SA: the 보험가입금액, level for the whole term and unchanged through a 갱신.

    Paid on death within the 보험기간 and on nothing else [S2 제4조·제23조].
    :func:`proj_len` refuses one outside ``sum_assured_min`` to ``sum_assured_max``,
    30,000,000 to 500,000,000 won, and ``Data`` one that is not a whole number of 10,000,000
    won.  From ``Data.sum_assured``.
    """
    return float(data.sum_assured()[idx])                            # noqa: F821


def premium_mode():
    """The 납입주기 — **월납** (monthly), the only mode the contract writes [S1] [S6] [S12].

    A reporting cell (the Space docstring), read by no formula: the month's premium is
    ``premium_mth_pp`` whatever the column says, so ``Data`` refuses any other mode, where
    :mod:`~.Term_KR_S` would project an annual payer as monthly without a word.  It
    returns the column as read and refuses any other value, as the other labels do, so
    that it returns text or raises, whatever ``Data`` holds.
    """
    v = model_point()["premium_mode"]
    if v != "monthly":
        raise ValueError("invalid premium_mode: expected monthly")
    return v


def contract_boundary():
    """``ceiling`` or ``current_term``: how far the liability is projected.

    ``current_term`` truncates the projection at the end of the cycle in force at the
    valuation date — on a point in force, the cycle under way then, not the first
    (:func:`end_mth`).  Nothing retrieved settles the boundary [REG-R60], so the model does
    not rule.  A reporting cell (the Space docstring), :mod:`~.Term_KR_S`'s, which returns
    the column as read, refusing any other value: each projection cell branches on
    ``Data``'s decode of the same column instead, :func:`is_current_term`.
    """
    v = model_point()["contract_boundary"]
    if v not in ("ceiling", "current_term"):
        raise ValueError("invalid contract_boundary")
    return v


def is_current_term():
    """Whether the contract boundary is ``current_term``, from ``Data.is_current_term``.

    ``Data`` decodes the ``contract_boundary`` column as :mod:`~.Term_KR_S`'s
    ``contract_boundary() == "current_term"`` compares it, and refuses a boundary other
    than ``ceiling`` and ``current_term``.
    """
    return bool(data.is_current_term()[idx])                         # noqa: F821


def acc_death():
    """Whether the 재해사망 uplift module is on; false in the base run [S6] [S10].

    ``bool`` of ``Data.acc_death``, the column ``Data`` holds to 0 or 1: ``bool`` of a
    blank is True, which would switch the module on without a word.
    """
    return bool(data.acc_death()[idx])                               # noqa: F821


def waiver():
    """Whether the 보험료 납입면제 module is on; false in the base run.

    ``bool`` of ``Data.waiver``, the column ``Data`` holds to 0 or 1.
    """
    return bool(data.waiver()[idx])                                  # noqa: F821


def accel():
    """Whether the 선지급서비스특약 module is on; false in the base run [S2] [S12].

    ``bool`` of ``Data.accel``, the column ``Data`` holds to 0 or 1.
    """
    return bool(data.accel()[idx])                                   # noqa: F821


def reinstatement():
    """Whether the 부활 module is on; false in the base run [S2 제28조].

    ``bool`` of ``Data.reinstatement``, the column ``Data`` holds to 0 or 1.  The pool is
    tracked either way (:func:`reinstate_rate_eff`), so a point in force carries its pool
    with the module off as well as on.
    """
    return bool(data.reinstatement()[idx])                           # noqa: F821


def horizon_ceiling():
    """The number of policy **years** from entry to the renewal ceiling.

    ``renew_ceiling() - age_at_entry()`` on a 갱신형 point, because the contract renews
    until it gets there [S6]; the term itself on a 비갱신형 point, which never renews
    [S1] [S12].
    """
    if is_gaengsin():
        return renew_ceiling() - age_at_entry()
    return policy_term()


def end_mth():
    """The policy month cover ends at: :mod:`~.Term_KR_S`'s frame from issue, ``12 N_y``.

    ``12 horizon_ceiling()`` on the long reading of the boundary, or under ``current_term``
    the end of the cycle in force at the valuation date, ``12 min(N_y, k0 n)``, where
    ``k0`` is the renewal index then: 1 on a point issued at or after the valuation date,
    and on a point in force the cycle under way at ``duration_mth_init()``.  On a 비갱신형
    point both are its one term.  The last covered month is ``duration_mth(t) = end_mth() -
    1``, and :func:`is_active` is false from ``end_mth()`` on.  :mod:`~.Term_KR_S` has a
    twin for ``current_term`` in the first cycle alone: in a later cycle the frame equals
    :mod:`~.Term_KR_S`'s with its ceiling lowered to that cycle's end (KRLIB-SEC-PLAN.md
    §6.1, *Decided* 1).
    """
    if is_current_term():
        k0 = 1 + max(duration_mth_init(), 0) // 12 // policy_term()
        return 12 * min(horizon_ceiling(), k0 * policy_term())
    return 12 * horizon_ceiling()


def proj_years():
    """N_y: the frame from issue in policy **years**, ``end_mth() // 12``.

    The horizon in the unit the contract states it in, which 전기납 resolves to
    (:func:`pay_term`): the renewal ceiling's on the long reading, and under
    ``current_term`` the end of the cycle in force at the valuation date.
    """
    return end_mth() // 12


def proj_len():
    """The number of months from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``: 240 for the anchor cell issued at ``t = 0``, 110
    for it in force 130 months, and the frame from issue plus ``k`` for a point issued
    ``k`` months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() -
    1``; ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point alike, first, a Reference set to a value some point would read as
      another, by which a check would pass whatever its residual, or whose refusal could
      not be formed (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the
      reviews of M10, M4 and Term's pool*, *of M5* and *of M7*): a contract bound,
      ``issue_age_min``, ``issue_age_max`` or ``renew_ceiling_max``, which only refusals
      read, not a finite number, at NaN bounding nothing and at an infinity bounding
      nothing or its refusal's ``int()`` raising ``OverflowError`` in place of the message,
      or not a whole number; ``sum_assured_min`` or ``sum_assured_max`` not a finite
      number; an infinity in ``mort_be_factor``, which the mortality cap would read as
      certain death or carry on as no number, where NaN fails a check on every point;
      ``roll_fwd_tol`` or ``cash_tol`` not finite, at which the checks would pass every
      residual or fail them all; and ``lapse_be_factor``, ``prem_int_rate``,
      ``renewal_decline_base``, ``renewal_decline_beta``, ``renewal_decline_max``,
      ``comm_new_term_rate``, ``accel_cap``, ``accel_full_limit``, ``accel_share_max``,
      ``accel_disc_rate``, ``accel_prognosis_months``, ``accel_take_up``,
      ``wop_inc_rate``, ``wop_rec_rate`` or ``reinstate_rate`` not finite, on every point,
      each read by a whole kind of point alone or held to a range below on the points
      that read it;
    * a point the contract does not issue: an issue age below ``issue_age_min``, 19, or
      above ``issue_age_max``, 65; a 갱신형 ceiling above ``renew_ceiling_max``, 80; and a
      sum assured below ``sum_assured_min``, 30,000,000, or above ``sum_assured_max``,
      500,000,000.  ``Data`` refuses a term, an expiry, a payment period or a unit of
      cover the contract does not write, as it refuses a code outside its set;
    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * a ``lapse_be_factor`` below 0, a domain chosen, a rate's range, or one that takes the
      lapse table's largest rate, ``Data.lapse_rate_max``, past 1, where
      :mod:`~.Term_KR_S`'s monthly rate ``1 - (1 - w)^(1/12)`` has no real value and its
      counts go complex with every check passing;
    * on a shortened-pay point, a ``prem_int_rate`` at or below -1, a domain chosen,
      where the discount factor ``1 / (1 + i)`` of the uplift is not positive;
    * on a 갱신형 point, a ``renewal_decline_base`` or ``renewal_decline_max``, a share of
      the survivors, outside 0 to 1, a domain chosen, a share's range: past 1 the decline
      would take more lives than are left and below 0 it would add lives;
      ``renewal_decline_max`` is the cap's bound, written second, so a NaN there would be
      lost without a word, the cap reading as absent, and the first rule refuses it;
    * on an acceleration point, an ``accel_cap`` or an ``accel_full_limit`` below 0, an
      amount's range; an ``accel_share_max`` or an ``accel_take_up`` outside 0 to 1, a
      share's range, a take-up below 0 paying death claims past the sum assured and past 1
      paying negative ones; an ``accel_disc_rate`` at or below -1, where the payout's
      discount ``v^(m/24)`` has no real value; and an ``accel_prognosis_months`` that is
      not a whole number of months, 0 or more, a domain chosen, where 6.5 would project
      without a word;
    * on a waiver point, a ``wop_inc_rate`` or ``wop_rec_rate``, an annual rate, outside 0
      to 1: past 1 the monthly rate has no real value, which :mod:`~.Term_KR_S` projects
      as a complex number, and below 0 it is real and negative, a domain chosen, a
      probability's range;
    * on a reinstatement point, a ``reinstate_rate`` outside 0 to 1, likewise;
    * ``reinstate_window`` that is not a whole number of months, 0 or more: a domain
      chosen, the contract's window being 36 months [S2 제28조], where 30.5 would project,
      and below 0 no pool could hold its lags.  It is a float, 36.0 as shipped, so that a
      window of 30.5 is refused as set, where an int Reference would hold it as 30 once
      the model compiles;
    * a point in force whose pool in ``lapse_pool_sec.csv`` does not hold exactly one lag
      for each of its last ``min(reinstate_window, duration_mth_init())`` months, lags 1 to
      that: the window is a Reference of this Space, which ``Data`` cannot see.

    Every report and check reads this cell first, so no point outside them is projected.
    They are the contract the compiled model's caches will be sized from: a cover of at
    most 71 years from issue, the 세만기 90 from ``issue_age_min``, 19, and
    ``Data.future_horizon_mth``, 120 months; cycles of 10 years to the ceiling, so seven
    of them; and attained ages to 94, a 30년만기 from 65.  A point without a module reads
    none of its References, and projects whatever finite numbers they are, the first rule
    refusing the rest on every point.  A refusal prints a Reference as the compiled model
    holds it, a rate or an amount as a float and an age as an int, so that the message is
    the same in both.
    """
    # The References are held alike on every point, before any point's own rule: a value
    # one point would refuse, every point refuses (KRLIB-SEC-PLAN.md §4).
    if not issue_age_min - issue_age_min == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a finite number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max - issue_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a finite number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not renew_ceiling_max - renew_ceiling_max == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: renew_ceiling_max must be a finite "
                         f"number, not {float(renew_ceiling_max)}")  # noqa: F821
    if not issue_age_min % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a whole number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a whole number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not renew_ceiling_max % 1 == 0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: renew_ceiling_max must be a whole "
                         f"number, not {float(renew_ceiling_max)}")  # noqa: F821
    if not sum_assured_min - sum_assured_min == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: sum_assured_min must be a finite number, "
                         f"not {float(sum_assured_min)}")            # noqa: F821
    if not sum_assured_max - sum_assured_max == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: sum_assured_max must be a finite number, "
                         f"not {float(sum_assured_max)}")            # noqa: F821
    if (mort_be_factor - mort_be_factor != 0.0                       # noqa: F821
            and mort_be_factor == mort_be_factor):                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_be_factor must be a finite number "
                         f"or NaN, not {float(mort_be_factor)}")     # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: roll_fwd_tol must be a finite number, "
                         f"not {float(roll_fwd_tol)}")               # noqa: F821
    if not cash_tol - cash_tol == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: cash_tol must be a finite number, not "
                         f"{float(cash_tol)}")                       # noqa: F821
    if not lapse_be_factor - lapse_be_factor == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_be_factor must be a finite number, "
                         f"not {float(lapse_be_factor)}")            # noqa: F821
    if not prem_int_rate - prem_int_rate == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: prem_int_rate must be a finite number, "
                         f"not {float(prem_int_rate)}")              # noqa: F821
    if not renewal_decline_base - renewal_decline_base == 0.0:       # noqa: F821
        raise ValueError(f"point_id {point_id()}: renewal_decline_base must be a finite "
                         f"number, not {float(renewal_decline_base)}")  # noqa: F821
    if not renewal_decline_beta - renewal_decline_beta == 0.0:       # noqa: F821
        raise ValueError(f"point_id {point_id()}: renewal_decline_beta must be a finite "
                         f"number, not {float(renewal_decline_beta)}")  # noqa: F821
    if not renewal_decline_max - renewal_decline_max == 0.0:         # noqa: F821
        raise ValueError(f"point_id {point_id()}: renewal_decline_max must be a finite "
                         f"number, not {float(renewal_decline_max)}")  # noqa: F821
    if not comm_new_term_rate - comm_new_term_rate == 0.0:           # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_new_term_rate must be a finite "
                         f"number, not {float(comm_new_term_rate)}")  # noqa: F821
    if not accel_cap - accel_cap == 0.0:                             # noqa: F821
        raise ValueError(f"point_id {point_id()}: accel_cap must be a finite number, not "
                         f"{float(accel_cap)}")                      # noqa: F821
    if not accel_full_limit - accel_full_limit == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id()}: accel_full_limit must be a finite "
                         f"number, not {float(accel_full_limit)}")   # noqa: F821
    if not accel_share_max - accel_share_max == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: accel_share_max must be a finite number, "
                         f"not {float(accel_share_max)}")            # noqa: F821
    if not accel_disc_rate - accel_disc_rate == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: accel_disc_rate must be a finite number, "
                         f"not {float(accel_disc_rate)}")            # noqa: F821
    if not accel_prognosis_months - accel_prognosis_months == 0.0:   # noqa: F821
        raise ValueError(f"point_id {point_id()}: accel_prognosis_months must be a finite "
                         f"number, not {float(accel_prognosis_months)}")  # noqa: F821
    if not accel_take_up - accel_take_up == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: accel_take_up must be a finite number, "
                         f"not {float(accel_take_up)}")              # noqa: F821
    if not wop_inc_rate - wop_inc_rate == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: wop_inc_rate must be a finite number, "
                         f"not {float(wop_inc_rate)}")               # noqa: F821
    if not wop_rec_rate - wop_rec_rate == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: wop_rec_rate must be a finite number, "
                         f"not {float(wop_rec_rate)}")               # noqa: F821
    if not reinstate_rate - reinstate_rate == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: reinstate_rate must be a finite number, "
                         f"not {float(reinstate_rate)}")             # noqa: F821
    x = age_at_entry()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    if is_gaengsin() and renew_ceiling() > renew_ceiling_max:        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the renewal ceiling, attained age {renew_ceiling()}, "
            f"is above renew_ceiling_max, {int(renew_ceiling_max)}")  # noqa: F821
    if sum_assured() < sum_assured_min or sum_assured() > sum_assured_max:  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the sum assured, {sum_assured()}, is outside "
            f"sum_assured_min to sum_assured_max, {float(sum_assured_min)} to "
            f"{float(sum_assured_max)}")                             # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id()}: duration_mth {duration_mth_init()} is at or past the "
            f"end of cover, policy month {end_mth()}")
    if not lapse_be_factor >= 0.0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_be_factor must be a number, 0 or "
                         f"more, not {float(lapse_be_factor)}")      # noqa: F821
    worst = lapse_be_factor * data.lapse_rate_max()                  # noqa: F821
    if worst > 1.0:
        raise ValueError(
            f"point_id {point_id()}: lapse_be_factor, {float(lapse_be_factor)}, takes the "
            f"lapse table's largest rate, {data.lapse_rate_max()!r}, to {worst!r}, past "
            f"1, where a year's lapses would pass the lives left")   # noqa: F821
    if pay_term() < proj_years() and not prem_int_rate > -1.0:       # noqa: F821
        raise ValueError(f"point_id {point_id()}: prem_int_rate must be a number above -1 "
                         f"on a shortened-pay point, not {float(prem_int_rate)}")  # noqa: F821
    if is_gaengsin():
        if not (renewal_decline_base >= 0.0 and renewal_decline_base <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: renewal_decline_base must be a number "
                             f"from 0 to 1, not {float(renewal_decline_base)}")  # noqa: F821
        if not (renewal_decline_max >= 0.0 and renewal_decline_max <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: renewal_decline_max must be a number "
                             f"from 0 to 1, not {float(renewal_decline_max)}")  # noqa: F821
    if accel():
        if not accel_cap >= 0.0:                                     # noqa: F821
            raise ValueError(f"point_id {point_id()}: accel_cap must be a number, 0 or "
                             f"more, not {float(accel_cap)}")        # noqa: F821
        if not accel_full_limit >= 0.0:                              # noqa: F821
            raise ValueError(f"point_id {point_id()}: accel_full_limit must be a number, 0 "
                             f"or more, not {float(accel_full_limit)}")  # noqa: F821
        if not (accel_share_max >= 0.0 and accel_share_max <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: accel_share_max must be a number from "
                             f"0 to 1, not {float(accel_share_max)}")  # noqa: F821
        if not accel_disc_rate > -1.0:                               # noqa: F821
            raise ValueError(f"point_id {point_id()}: accel_disc_rate must be a number "
                             f"above -1, not {float(accel_disc_rate)}")  # noqa: F821
        if not (accel_prognosis_months >= 0.0                        # noqa: F821
                and accel_prognosis_months % 1.0 == 0.0):            # noqa: F821
            raise ValueError(f"point_id {point_id()}: accel_prognosis_months must be a "
                             f"whole number of months, 0 or more, not "
                             f"{float(accel_prognosis_months)}")     # noqa: F821
        if not (accel_take_up >= 0.0 and accel_take_up <= 1.0):      # noqa: F821
            raise ValueError(f"point_id {point_id()}: accel_take_up must be a number from "
                             f"0 to 1, not {float(accel_take_up)}")  # noqa: F821
    if waiver():
        if not (wop_inc_rate >= 0.0 and wop_inc_rate <= 1.0):        # noqa: F821
            raise ValueError(f"point_id {point_id()}: wop_inc_rate must be a number from "
                             f"0 to 1, not {float(wop_inc_rate)}")   # noqa: F821
        if not (wop_rec_rate >= 0.0 and wop_rec_rate <= 1.0):        # noqa: F821
            raise ValueError(f"point_id {point_id()}: wop_rec_rate must be a number from "
                             f"0 to 1, not {float(wop_rec_rate)}")   # noqa: F821
    if reinstatement():
        if not (reinstate_rate >= 0.0 and reinstate_rate <= 1.0):    # noqa: F821
            raise ValueError(f"point_id {point_id()}: reinstate_rate must be a number "
                             f"from 0 to 1, not {float(reinstate_rate)}")  # noqa: F821
    if not (reinstate_window >= 0.0 and reinstate_window % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: reinstate_window must be a whole number "
                         f"of months, 0 or more, not {float(reinstate_window)}")  # noqa: F821
    lags = min(float(reinstate_window), float(max(duration_mth_init(), 0)))  # noqa: F821
    held = data.lapse_pool_count()[idx]                              # noqa: F821
    last = data.lapse_pool_last()[idx]                               # noqa: F821
    if held != lags or last != lags:
        raise ValueError(
            f"point_id {point_id()}: lapse_pool_sec.csv holds {held} lags, its last "
            f"{last}, where a point in force {max(duration_mth_init(), 0)} months holds "
            f"one for each of its last {lags:.0f}, min(reinstate_window, duration_mth), "
            f"lags 1 to {lags:.0f}")
    return n


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, before any
    month-0 event; any other point counts the policies it issues.  Either way the count
    enters the projection once: as :func:`pols_if_init` for the first, as
    :func:`pols_new_biz` in the issue month for the second.  It is the one weight on every
    flow from the policies in force: every other opening-state column is a premium or a
    share, but for the 부활 pool's lives, :func:`lapse_pool_init`, counted as it counts the
    policies.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 130 for the anchor cell in force in its
    eleventh policy year, 0 for a point issued at the valuation date, and -13 for one to be
    issued 13 months after it, which ``Data`` admits up to ``future_horizon_mth`` months
    ahead.  It is read as ``basiclife.BasicTerm_SE`` reads it, and is the one fact the
    policy clock takes from the model point.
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
    ``k`` months later.  It is the base of every recursion: the count, the waived share,
    the pool's vintages and the premium-level residual open there, from the opening state,
    and none reads a month before it.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover: issued, and not yet expired.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from the month cover has
    ended, ``t = proj_len()``.  Outside cover every flow is zero but the pool's expiries,
    and every count but the pool: at ``t = proj_len()`` :func:`pols_lapse_pool` still holds
    the lapses inside the 부활 window, and :func:`pols_lapse_expire` lets them go from it
    then and after, as :mod:`~.Term_KR_S`'s do.  No count cell evaluates a rate outside
    cover: no table is read at a policy year, an attained age or a cycle the policy does
    not have.
    """
    return 0 <= duration_mth(t) < end_mth()


def age(t):
    """x + floor(d / 12): the attained **보험나이** in month t, ``d = duration_mth(t)``.

    보험나이 increments on the **policy anniversary** and not on the birthday [S2 제22조],
    so it steps on the policy clock, twelve policy months apart, wherever the valuation
    date falls: ``age(0)`` is the attained age at the valuation date.
    """
    return age_at_entry() + duration_mth(t) // 12


def policy_year(t):
    """y(t): the contractual policy year containing month t, ``duration_mth(t) // 12 + 1``.

    The **1-based** contractual label on the policy clock.  It is what the 납입기간, the
    보험기간 and the disclosed 적용해지율 vector are written in, so :func:`lapse_rate` reads
    it.  It is 0 or less before issue, where nothing reads a table by it.
    """
    return duration_mth(t) // 12 + 1


def term_index(t):
    """k: the renewal index — 1 in the original 보험기간, 2 after the first 갱신.

    ``1 + floor(floor(d / 12) / n)`` on a 갱신형 point, ``d = duration_mth(t)``; always 1
    on a 비갱신형 one, which never renews [S1] [S12].  ``k`` is a contractual, **1-based**
    label on the policy clock, so a point in force in its second cycle is in cycle 2 at
    ``t = 0``.  0 outside cover, where the policy has no cycle.  **The premium is a function
    of k and not of t**.
    """
    if not is_active(t):
        return 0
    if not is_gaengsin():
        return 1
    return 1 + (duration_mth(t) // 12) // policy_term()


def term_start_age(k):
    """x_k: the attained 보험나이 at which cycle k starts, ``x + (k - 1) n``.

    ``k`` is the contractual 1-based cycle label: cycle ``k`` starts at policy month
    ``12 (k - 1) n``.
    """
    if not is_gaengsin():
        return age_at_entry()
    return age_at_entry() + (k - 1) * policy_term()


def term_len(k):
    """m_k: the length of cycle k in years, ``min(n, w_r - x_k)``.

    The ceiling **truncates rather than refuses** [S6]: the truncated cycle is priced over
    its own shorter length, which is why this feeds :func:`prem_rate_mth_k`.
    """
    if not is_gaengsin():
        return policy_term()
    return min(policy_term(), renew_ceiling() - term_start_age(k))


def term_pay_years(k):
    """m_k^p: the years of premium payment falling inside cycle k.

    Equal to :func:`term_len` on a 전기납 contract and on every cycle of a 갱신형 one, and
    shorter on a 비갱신형 contract bought with a shortened 납입기간.  Zero once the 납입기간
    has run out.
    """
    start = (k - 1) * policy_term() if is_gaengsin() else 0
    return max(0, min(start + term_len(k), pay_term()) - start)


def class_mort_ratio():
    """The rate class's mortality relativity to 표준체, from *rate_class_table.csv*.

    Computed from the anchor carrier's own class-by-class 예정 경험사망률 [S12], held flat
    across ages **[std]**.  From ``Data.class_mort_ratio``, the point's row of the table
    by its class and sex, read after ``Data.rate_class_ratios`` has checked the table.
    """
    return float(data.class_mort_ratio()[idx])                       # noqa: F821


def class_prem_ratio():
    """The rate class's premium relativity to 표준체, from *rate_class_table.csv*.

    From the published premium grid [S12]; it sits above the mortality ratio in the three
    male classes and below it in two female ones, and nothing retrieved explains the
    reversal, so the two are separate columns.  From ``Data.class_prem_ratio``, read as
    :func:`class_mort_ratio` reads its own.
    """
    return float(data.class_prem_ratio()[idx])                       # noqa: F821


def mort_rate_at_age(x):
    """The **표준체 table** mortality rate at attained 보험나이 x, unadjusted.

    A **[std]** construction of the 예정 경험사망률 basis [S12] [REG-R33]; see
    :mod:`~.Term_KR_SEC.Data`.  ``Data.mort_age_first`` and ``Data.mort_age_last`` check
    the table first, and an age outside them is refused, naming the point and the age,
    where :mod:`~.Term_KR_S`'s lookup raised ``KeyError`` naming neither: the array,
    ``Data.mort_table_array``, is read at the sex's row and the age less the table's first,
    so an age below the first would read it at a negative index, which numpy and a compiled
    memoryview both read from the other end.  One of the array's two readers, with
    :func:`mort_table_mean_anchor`.
    """
    first = data.mort_age_first()                                    # noqa: F821
    if x < first or x > data.mort_age_last():                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {x}")
    return float(data.mort_table_array()[sex_code(), x - first])     # noqa: F821


def acc_mort_rate_at_age(x):
    """The **예정 재해사망률** (accidental-death rate) at attained 보험나이 x [S6].

    Used only to split the death decrement for the 재해사망 uplift variant, never as a
    decrement of its own.  An age outside the table is refused, naming the point and the
    age, as :func:`mort_rate_at_age` refuses it, before ``Data.acc_mort_table_array`` is
    read, its one reader.
    """
    first = data.mort_age_first()                                    # noqa: F821
    if x < first or x > data.mort_age_last():                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {x}")
    return float(data.acc_mort_table_array()[sex_code(), x - first])  # noqa: F821


def mort_table_mean(x, m):
    """qbar(x, m): the mean **표준체 table** rate over ages x .. x + m - 1.

    The shape parameter of the **[std]** premium extension, built on the table rate rather
    than on :func:`mort_rate`: a premium scale is not a best-estimate quantity.
    :mod:`~.Term_KR_S` sums the rates with Python's ``sum``, which a compiled cell cannot
    call, so the sum here is the loop ``sum`` runs on floats from Python 3.12, written out
    over the same rates in the same order: Neumaier's improvement of Kahan's summation,
    the rounding error of each addition carried and added back once at the end, unless it
    is not a finite number.  So it is :mod:`~.Term_KR_S`'s float to the last bit.  A term
    of no years raises Python's ``ZeroDivisionError`` before the division, as
    :mod:`~.Term_KR_S`'s ``sum`` over no rate, the int 0, divided by 0.0 raises it; no
    projection reaches one, every term holding a year or more.  The premium table's anchor
    reads :func:`mort_table_mean_anchor` instead.
    """
    total = 0.0
    c = 0.0
    for a in range(x, x + m):
        q = mort_rate_at_age(a)
        u = total + q
        if abs(total) >= abs(q):
            c = c + ((total - u) + q)
        else:
            c = c + ((q - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    if m == 0:
        raise ZeroDivisionError("float division by zero")
    return total / float(m)


def mort_table_mean_anchor():
    """qbar(x_a, m_a): the mean **표준체 table** rate over the ages of the anchor cell, the
    ``is_anchor`` row of the premium table for the point's form and sex.

    :func:`mort_table_mean` at the anchor's issue age and term, which is how
    :mod:`~.Term_KR_S` reads it, written apart: the anchor's issue age and term are the
    premium table's, an input, and :func:`mort_table_mean`'s cache, which ``spec_sec.py``
    sizes from the contract, need not hold them.  So this reads the mortality table itself
    at each age, ``Data.mort_table_array`` at the sex's row, refusing an age the table
    lacks, naming the point and the age, as :func:`mort_rate_at_age` refuses it, and sums
    the rates by the same loop in the same order, :mod:`~.Term_KR_S`'s float to the last
    bit.  ``Data`` holds every rate above 0 and every anchor's term to a year or more, so
    the mean is above 0, and the extension's division by it meets no zero.
    """
    f = form_code()
    s = sex_code()
    x = data.prem_anchor_issue_age()[f, s]                           # noqa: F821
    m = data.prem_anchor_term_y()[f, s]                              # noqa: F821
    first = data.mort_age_first()                                    # noqa: F821
    total = 0.0
    c = 0.0
    for a in range(x, x + m):
        if a < first or a > data.mort_age_last():                    # noqa: F821
            raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at "
                             f"attained age {a}")
        q = float(data.mort_table_array()[s, a - first])             # noqa: F821
        u = total + q
        if abs(total) >= abs(q):
            c = c + ((total - u) + q)
        else:
            c = c + ((q - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total / float(m)


def mort_rate_base(t):
    """The class-adjusted **table** rate at the attained age of month t.

    ``mort_rate_at_age(age(t)) * class_mort_ratio()``, a pricing rate; the best-estimate
    factor is applied by :func:`mort_rate`.  0 outside cover, where ``age(t)`` is not an
    age the policy reaches in force.
    """
    if not is_active(t):
        return 0.0
    return mort_rate_at_age(age(t)) * class_mort_ratio()


def mort_rate(t):
    """q(t): the **annual** best-estimate death rate at the attained age of month t.

    ``mort_be_factor`` times the class-adjusted table rate, capped at 1 with the bound
    second, ``min(q, 1.0)``, so that a missing input, a NaN, stays NaN where ``min(1.0,
    q)`` would read it as certain death: :mod:`~.Term_KR_S`'s cap since M0, and no
    departure.  ``mort_be_factor = 0.85`` **[std]** is the model's largest single lever.
    """
    return min(mort_be_factor * mort_rate_base(t), 1.0)              # noqa: F821


def mort_rate_mth(t):
    """q^m(t): the monthly death decrement, ``1 - (1 - q(t))^(1/12)`` **[std]**.

    The uniform-force conversion of the annual rate of the policy year month ``t`` falls
    in: twelve months of it compound back to the annual rate.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def acc_mort_share(t):
    """a_q(t): the accidental share of month t's death decrement [S6] [S10].

    ``acc_mort_rate_at_age / mort_rate_at_age`` on the **표준체 table** basis, capped at 1
    with the bound second, ``min(share, 1.0)``, so that a NaN stays NaN where ``min(1.0,
    share)`` would read it as every death accidental: :mod:`~.Term_KR_S`'s cap since M0.
    ``Data`` holds every table rate above 0, so the division never meets one.  It enters
    the cash flows only where :func:`acc_death` is on.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return min(acc_mort_rate_at_age(age(t)) / mort_rate_at_age(age(t)), 1.0)


def lapse_rate(t):
    """w(t): the ordinary lapse rate of the policy year containing month t.

    The supervisor's **로그-선형 원칙모형** between the disclosed endpoints [S12] [S1]
    [REG-R27]::

        w(t) = start * (end / start) ** (y / (n_p - 1))   for y <  n_p
        w(t) = post                                       for y >= n_p

    times ``lapse_be_factor``, read at the **0-based policy year** ``y = policy_year(t) -
    1`` on the policy clock, the 납입기간 ``n_p`` being :func:`pay_term`'s.  The three rates
    are ``Data.lapse_rate_start``, ``Data.lapse_rate_end`` and ``Data.lapse_rate_post``,
    which check the table first, where :mod:`~.Term_KR_S` read the table by ``.loc`` in
    every call.  0 outside cover, where the month has no policy year: before issue
    :func:`policy_year` is 0 or less, where :mod:`~.Term_KR_S`'s curve would extrapolate
    past its first rate without a word.  :func:`proj_len` refuses a ``lapse_be_factor``
    that takes a rate past 1.  A lapse pays nothing [S1] [S2 제33조제2항] [S12].
    """
    if not is_active(t):
        return 0.0
    start = data.lapse_rate_start()                                  # noqa: F821
    end = data.lapse_rate_end()                                      # noqa: F821
    post = data.lapse_rate_post()                                    # noqa: F821
    n_p = pay_term()
    y = policy_year(t) - 1
    if y >= n_p:
        rate = post
    elif n_p <= 1:
        rate = end
    else:
        rate = start * (end / start) ** (y / (n_p - 1.0))
    return lapse_be_factor * rate                                    # noqa: F821


def lapse_rate_mth(t):
    """w^m(t): the monthly lapse rate, ``1 - (1 - w(t))^(1/12)`` **[std]**.

    The same uniform-force conversion as :func:`mort_rate_mth`: twelve monthly exits
    compound to the year's annual rate exactly.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def renewal_decline_rate(t):
    """d(t): the renewal-decline rate — non-zero **only** in a boundary month **[std]**.

    A boundary month is the **last month** of a cycle that is not the last of the frame:
    ``(duration_mth(t) + 1) mod 12n = 0`` on the policy clock and ``duration_mth(t) <
    end_mth() - 1``, so a ten-year cycle declines at policy months 119, 239, 359 and the
    repriced premium takes effect at 120, 240, 360.  Zero on a 비갱신형 point, which never
    renews [S1] [S12], in the last covered month, where cover ends at the ceiling rather
    than renewing, and outside cover.

    The optional elasticity ``d = min(d_0 (P_a(k+1)/P_a(k))^beta, d_max)`` responds to the
    premium jump; ``renewal_decline_beta = 0`` in the base run gives the flat 20%.  On a
    point in force, the jump at the end of the cycle under way divides the renewed premium,
    at today's scale, by the premium of the cycle under way, :func:`premium_mth_pp_init`,
    history.  The cap is :mod:`~.Term_KR_S`'s, with its bound second, so a NaN jump stays
    NaN; a NaN bound it would lose, ``min(x, nan)`` being ``x``, so :func:`proj_len`
    refuses a ``renewal_decline_max`` that is not a finite number from 0 to 1 on every
    갱신형 point, before this is read.

    A premium of 0 under way, which a premium table's rate of 0 or a class's premium
    relativity of 0 gives, divides the jump by zero: it raises Python's
    ``ZeroDivisionError`` before the division, as :mod:`~.Term_KR_S` raises it, where a
    compiled division by a C double would raise Cython's words.  And the elastic power is
    written in uslib's M22 form: where it is infinite from a finite jump and elasticity,
    which Python's float power refuses with ``OverflowError`` and C's ``pow`` gives as an
    infinity, the cell calls Python's own power, so that the compiled model raises as
    :mod:`~.Term_KR_S` does; from a jump of 0 at an elasticity below 0 that power raises
    Python's ``ZeroDivisionError`` likewise.
    """
    if not is_gaengsin() or not is_active(t):
        return 0.0
    if ((duration_mth(t) + 1) % (12 * policy_term()) != 0
            or duration_mth(t) >= end_mth() - 1):
        return 0.0
    after = prem_pp(t + 1)
    before = prem_pp(t)
    if before == 0.0:
        raise ZeroDivisionError("float division by zero")
    jump = after / before
    grown = jump ** renewal_decline_beta                             # noqa: F821
    if (grown - grown != 0.0 and jump - jump == 0.0
            and renewal_decline_beta - renewal_decline_beta == 0.0):  # noqa: F821
        raise float.__pow__(jump, renewal_decline_beta)              # noqa: F821
    return min(renewal_decline_base * grown, renewal_decline_max)    # noqa: F821


def pay_factor(k):
    """g(k): the **[std]** shortened-pay uplift on the premium of cycle k.

    ``a-due(m_k) / a-due(m_k^p)`` at the 적용이율, ``prem_int_rate``: 1.0 on a 전기납
    contract, and 1.78 on a 20-year term bought 10년납.  A Reference, today's: it prices
    each cycle priced from the valuation date on, and never the premium of the term under
    way, which the point carries.  :func:`proj_len` refuses a rate at or below -1 on a
    shortened-pay point.  A rate of 0 there gives a discount factor of 1, and the uplift's
    denominator 0: it raises Python's ``ZeroDivisionError`` before the division, as
    :mod:`~.Term_KR_S` raises it, where a compiled division would raise Cython's words.  A
    rate just above -1 takes the discount factor to the power of the term past the largest
    float, which Python's float power refuses with ``OverflowError``: each power is written
    in uslib's M22 form, calling Python's own power where C's gives an infinity from a
    finite base, so that the compiled model raises as :mod:`~.Term_KR_S` does.
    """
    m = term_len(k)
    m_p = term_pay_years(k)
    if m_p <= 0 or m_p >= m:
        return 1.0
    v = 1.0 / (1.0 + prem_int_rate)                                  # noqa: F821
    whole = v ** m
    if whole - whole != 0.0 and v - v == 0.0:
        raise float.__pow__(v, m)
    paying = v ** m_p
    if paying - paying != 0.0 and v - v == 0.0:
        raise float.__pow__(v, m_p)
    if 1.0 - paying == 0.0:
        raise ZeroDivisionError("float division by zero")
    return ((1.0 - whole) / (1.0 - paying))


def prem_rate_mth_k(k):
    """r(form, sex, x_k, m_k): the monthly 표준체 rate per 100,000,000 won of cycle k.

    At today's scale: the **published cell** where one exists, and otherwise the **[std]**
    extension off the ``is_anchor`` row of the matching form and sex, ``r = r_anchor *
    qbar(x_k, m_k) / qbar(x_a, m_a)`` [S12] [S6] [S7].  :mod:`~.Term_KR_S`'s
    ``prem_rate_mth`` keyed by the cycle rather than the month, so that a cycle can be
    priced without a month passed as ``t``.  The published cells are ``Data``'s vectors,
    row by row, scanned for the point's form and sex and the cycle's start age and length,
    as :mod:`~.Term_KR_S`'s lookup finds the one row of that key, which ``Data`` holds
    unique; ``Data.prem_cell_count``, which the scan reads first, checks the table before a
    cell of it is read.  The anchor's rate is ``Data``'s by form and sex, and its mean
    :func:`mort_table_mean_anchor`.
    """
    f = form_code()
    s = sex_code()
    x_k = term_start_age(k)
    m_k = term_len(k)
    for i in range(data.prem_cell_count()):                          # noqa: F821
        if (data.prem_cell_form()[i] == f                            # noqa: F821
                and data.prem_cell_sex()[i] == s                     # noqa: F821
                and data.prem_cell_issue_age()[i] == x_k             # noqa: F821
                and data.prem_cell_term_y()[i] == m_k):              # noqa: F821
            return float(data.prem_cell_rate()[i])                   # noqa: F821
    rate = float(data.prem_anchor_rate()[f, s]) * mort_table_mean(x_k, m_k)  # noqa: F821
    return rate / mort_table_mean_anchor()


def prem_rate_mth(t):
    """r(form, sex, x_k, m_k): the monthly 표준체 rate per 100,000,000 won in month t.

    :func:`prem_rate_mth_k` of the cycle under way, at today's scale, as
    :mod:`~.Term_KR_S` reads it; 0 outside cover, where the policy has no cycle.  In the
    months of the term under way at the valuation date that began before it, the premium
    the point pays is the column's, :func:`premium_mth_pp_init`, and this is the rate
    today's scale gives that term, which no formula reads there.
    """
    if not is_active(t):
        return 0.0
    return prem_rate_mth_k(term_index(t))


def premium_mth_pp_k(k):
    """P_m(k): the monthly 영업보험료 per policy of cycle k at today's scale.

    ``r * c_p * g * SA / 100,000,000``, rounded half up to the nearest **10 won**, the
    granularity the anchor carrier quotes [S12]: :mod:`~.Term_KR_S`'s ``premium_mth_pp``
    keyed by the cycle.  Every cycle that starts from the valuation date on is priced at
    it, the first cycle of a point issued then among them, which :func:`comm_init_pp`
    reads.

    No Python call kept but this one: the rounding is :mod:`~.Term_KR_S`'s ``int`` of a
    float, which compiled is a Python int converted back to a C double, the one call into
    Python a projection cell makes outside its refusals (``model-sec.md``, *No Python call
    kept*).  It is exact at every finite value, raises as modelx raises at an infinity, and
    runs once a cycle, the cell being cached by ``k``.
    """
    raw = (prem_rate_mth_k(k) * class_prem_ratio() * pay_factor(k)
           * sum_assured() / 100000000.0)
    return float(int(raw / 10.0 + 0.5) * 10)


def premium_mth_pp_init():
    """P_m at the valuation instant: the monthly premium of the 보험기간 under way.

    History, in whole won: fixed when that term began, at the scale then in force — at
    issue for the first cycle and for every 비갱신형 point, at the 갱신 for a renewed
    cycle — and rate cards are repriced, so it is read from the model point, never
    recomputed from today's ``prem_rate_table.csv``, ``rate_class_table.csv``,
    ``mort_table.csv`` and ``prem_int_rate`` as :mod:`~.Term_KR_S` would.  It takes DIA's
    frozen-weight shape: ``Data`` holds it present exactly where it is read, on a point in
    force whose term under way began before the valuation month (:func:`premium_held`), and
    blank on every other point, whose term under way, if any, starts at the valuation date
    or later and is priced at today's scale.  From ``Data.premium_mth_pp_init``, 0.0 where
    the column is blank, beside the flag ``Data.has_premium_mth_pp_init``, 0 there, which
    :func:`premium_held` asks first, so that no formula reads a blank (USLIB-SEC-PLAN.md
    R8).  ``Data`` holds it above 0, since the renewal decline at the end of the cycle
    divides by it (KRLIB-SEC-PLAN.md §6.1, *Decided* 4).
    """
    return float(data.premium_mth_pp_init()[idx])                    # noqa: F821


def premium_held(t):
    """Whether month t's premium is :func:`premium_mth_pp_init`, the column's.

    True in the months of the 보험기간 under way at the valuation date, where that term
    began before the valuation month: on a point carrying the premium, the flag
    ``Data.has_premium_mth_pp_init``, which ``Data`` holds exactly where
    ``duration_mth_init() > 0`` and ``duration_mth_init() % (12 n) != 0``, not valued in a
    cycle's first month, and in a month of that term, ``term_index(t) == term_index(0)``.  False on a point issued at or after the valuation date, in a
    cycle's first month, which is month 0's 갱신 at today's scale, in every later cycle, and
    outside cover.
    """
    if not data.has_premium_mth_pp_init()[idx]:                      # noqa: F821
        return False
    return bool(term_index(t) == term_index(0))


def premium_mth_pp(t):
    """P_m: the monthly 영업보험료 (office premium) per policy in month t.

    The premium of the 보험기간 under way: :func:`premium_mth_pp_init`, history, in the
    months of the term under way at the valuation date that began before it
    (:func:`premium_held`), and otherwise :func:`premium_mth_pp_k` of the month's cycle, at
    today's scale.  Level within a 보험기간 and recomputed at each 갱신 at attained 보험나이
    on the whole 기초율 then in force [S9] [S15].  0 outside cover.  On the anchor cell
    issued at the valuation date this reproduces the published 15,080 won [S12] [S4].
    """
    if not is_active(t):
        return 0.0
    if premium_held(t):
        return premium_mth_pp_init()
    return premium_mth_pp_k(term_index(t))


def prem_pp(t):
    """P_a: the annualized 영업보험료 per policy in month t, ``12 P_m``.

    A reporting quantity and the base of the commission scale, not a cash flow on this
    grid: :func:`premiums` collects ``P_m`` each month.
    """
    return 12.0 * premium_mth_pp(t)


def prem_payable(t):
    """1 while month t falls inside the 납입기간, on the policy clock, 0 after 납입완료.

    ``duration_mth(t) < 12 n_p``, the last paying month being policy month ``12 n_p - 1``;
    0 outside cover.  On a 전기납 contract this is 1 for the whole frame, which is why the
    representative form has no post-완납 period at all [S2 제33조제2항].
    """
    return 1.0 if is_active(t) and duration_mth(t) < 12 * pay_term() else 0.0


def cum_prem_pp(t):
    """Scheduled premiums paid per policy to the end of month t, on a 만기환급형 point.

    The 만기환급형's maturity benefit is 100% of 「이미 납입한 주계약 보험료」 computed **as
    if any waived premiums had been paid** [S1] [S12], so this is the scheduled premium and
    not the collected one.  ``Data`` holds a 만기환급형 point to 비갱신형, whose one term has
    one premium, so the premiums paid are that premium times the months it has fallen due,
    ``premium_mth_pp(t) * min(duration_mth(t) + 1, 12 n_p)``: the column's on a point in
    force, today's on new business, and :mod:`~.Term_KR_S`'s ``sum`` over the months from
    issue exactly, each premium a whole number of won (KRLIB-SEC-PLAN.md §6.1, *Decided*
    2).  No column carries the premiums paid.  Read on a 만기환급형 point alone; 0 outside
    cover.  On a 갱신형 point, which no 만기환급형 is, it is no record of the premiums paid,
    each cycle having been priced afresh: from the first 갱신 on it departs from
    :mod:`~.Term_KR_S`'s sum, and no formula reads it there.
    """
    if not is_active(t):
        return 0.0
    return premium_mth_pp(t) * min(duration_mth(t) + 1, 12 * pay_term())


def pols_if_init():
    """Policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``
    (``duration_mth_init() > 0``), and 0 for one issued at or after it, whose policies
    enter through :func:`pols_new_biz` in the issue month instead, as in
    ``basiclife.BasicTerm_SE``.  So on a point issued at ``t = 0`` this is 0, and
    ``pols_if(0)`` is the issued count.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_if(t):
    """l(t): the number of policies in force at time t, the count that weights row t.

    ``pols_if_at(t, BEF_DECR)``: the count carried in from month t - 1, plus month t's
    new business, before month t's decrements.  On a point issued at ``t = 0`` that is
    exactly :mod:`~.Term_KR_S`'s ``pols_if``.  It is continuous across a renewal boundary.
    At ``t = proj_len()`` it is 0.0, every survivor having left through
    :func:`pols_maturity` in the frame's last month, as :mod:`~.Term_KR_S`'s is; 0 before
    issue and after that.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t.

    ``BEF_NB``
        The count carried in from month t - 1, before month t's new business: the
        survivors of month t - 1's deaths, lapses and declines, out of month t - 1's
        ``BEF_DECR`` count, plus month t - 1's 부활 reinstatements, less month t - 1's
        maturities, as :mod:`~.Term_KR_S`'s ``pols_if`` adds and takes them.  At
        :func:`t_entry`, the first month on the books, it is :func:`pols_if_init` (0 for a
        point issued at or after the valuation date), and the recursion reads no earlier
        month.  It runs to ``t = proj_len()``, where it is 0.0, the survivors having
        matured, and is 0 before ``t_entry()`` and after ``proj_len()``.

    ``BEF_DECR``
        ``BEF_NB`` plus :func:`pols_new_biz`: l(t), the count that weights month t,
        which :func:`pols_if` returns.

    ``BEF_LAPSE``
        after deaths, before ordinary lapse.

    ``BEF_DECLINE``
        after ordinary lapse, before the renewal decline.

    ``AFT_DECR``
        after all three decrements — the end-of-month state, before any 부활
        reinstatement is added back and before the horizon's :func:`pols_maturity`
        removes the remainder.

    These are int References, 0 to 4, named as :mod:`~.Term_KR_S`'s strings (the Space
    docstring's *Codes*).  The last three are 0 outside cover, before any rate is read.
    ``BEF_NB`` forms month t - 1's ``BEF_DECR`` count itself, as ``BEF_NB`` plus
    :func:`pols_new_biz` at t - 1, and takes it through the three decrements in one product, in :mod:`~.Term_KR_S`'s
    order, rather than calling for them: the same products in the same order, so the same
    numbers, and the chain of calls from month t back to :func:`t_entry` is one cell a
    month, where :mod:`~.Term_KR_S`'s ``pols_if`` chain runs four: a compiled model runs
    that chain on the C stack.  Any other timing raises.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if t < t_entry() or duration_mth(t) > end_mth():
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return (((pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1))  # noqa: F821
                 * (1.0 - mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1))
                 * (1.0 - renewal_decline_rate(t - 1)) + pols_reinstate(t - 1))
                - pols_maturity(t - 1))
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)                 # noqa: F821
    if timing == BEF_LAPSE:                                          # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    if timing == BEF_DECLINE:                                        # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if_at(t, BEF_LAPSE) * (1.0 - lapse_rate_mth(t))    # noqa: F821
    if timing == AFT_DECR:                                           # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if_at(t, BEF_DECLINE) * (1.0 - renewal_decline_rate(t))  # noqa: F821
    raise ValueError("invalid timing")


def pols_death(t):
    """D(t) = l(t) q^m(t): expected death claims in month t.

    One decrement carrying one benefit [S2 제5조].  Zero outside cover, before any rate is
    read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, BEF_DECR) * mort_rate_mth(t)                  # noqa: F821


def pols_lapse(t):
    """Ordinary lapses at the end of month t, from the survivors of mortality.

    Pays nothing on this form [S1] [S2 제33조제2항] [S12]; with or without the 부활 module
    these lives flow into :func:`pols_lapse_pool`.  Zero outside cover, before any rate is
    read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, BEF_LAPSE) * lapse_rate_mth(t)                # noqa: F821


def pols_decline(t):
    """Renewal declines at the end of a boundary month, after ordinary lapse.

    Zero in every month that is not the last month of a cycle, on a 비갱신형 point and
    outside cover.  Nothing is paid.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, BEF_DECLINE) * renewal_decline_rate(t)        # noqa: F821


def pols_maturity(t):
    """Policies whose cover ends at the horizon, in the last covered month alone.

    The count whose cover ends at the scheduled end of the contract, policy month
    ``end_mth() - 1`` on the policy clock, whether or not anything is paid for it —
    nothing on the 순수보장형, and 100% of the premiums paid on the 만기환급형 [S1] [S12].
    Reinstatements arriving in that month are inside it.  0 in every other month and
    outside cover.
    """
    if not is_active(t) or duration_mth(t) != end_mth() - 1:
        return 0.0
    return pols_if_at(t, AFT_DECR) + pols_reinstate(t)                 # noqa: F821


def reinstate_rate_eff():
    """rho: the monthly 부활 reinstatement rate actually applied — zero unless the module
    is on.

    ``1 - (1 - reinstate_rate)^(1/12)``, :mod:`~.Term_KR_S`'s.  With the module off the
    pool still tracks the lapsed-but-reinstatable population, and nothing is reinstated out
    of it.  :func:`proj_len` holds ``reinstate_rate`` to 0 to 1 on a reinstatement point.
    """
    if not reinstatement():
        return 0.0
    return 1.0 - (1.0 - reinstate_rate) ** (1.0 / 12.0)              # noqa: F821


def lapse_pool_init(lag):
    """Pool vintage ``lag`` at the valuation instant: the lives of the lapses of the
    policy month ``lag`` months before the valuation date still in the 부활 window,
    counted as the policies are.

    :mod:`~.Term_KR_S`'s pool at the start of the month a point is valued at holds each
    month's lapses, ``L``, less the reinstatements made out of them since, at the rates of
    those months: vintage ``k`` holds ``L(d - k)(1 - rho)^(k - 1)``, for ``k`` from 1 to
    ``min(W, d)``, ``d`` the months in force.  Measured at the instant, not at incidence,
    so that a reinstatement rate changed at the valuation date reaches back over no month
    already run.  History, read from the companion ``lapse_pool_sec.csv``, keyed
    ``(point_id, lag)``, carried on every point in force with the module on or off, since
    :mod:`~.Term_KR_S` tracks the pool either way.  It is not a ratio to the count in force,
    so a point that counts no policy in force at the valuation instant, every policy having
    died, lapsed or declined, still carries the lapses it may yet take back, and they come
    back into its count (KRLIB-SEC-PLAN.md §6.1, after JPLIB-SEC-PLAN.md §4, *Settled by
    Term's E step*).

    Read after :func:`proj_len`, which refuses a point whose pool does not hold exactly the
    lags it reads, naming it; then a lag below 1 or past the point's last,
    ``Data.lapse_pool_last``, is refused, naming the point and the lag, before
    ``Data.lapse_pool_init``, the array by point and lag, is read: it holds NaN at lag 0
    and past the point's last lag, and a lag past its width would read past it, which a
    compiled memoryview does not check.  The array's one reader.  The parameter is
    ``lag``, not the cycle index ``k``, so that a compiled model sizes its cache by the
    months a lag can run to, apart from the cycles'.
    """
    proj_len()
    if lag < 1 or lag > data.lapse_pool_last()[idx]:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_pool_sec.csv holds no lag {lag}")
    return float(data.lapse_pool_init()[idx, lag])                   # noqa: F821


def pols_lapse_pool(t):
    """lap(t): lapsed lives still inside the three-year 부활 window at the start of month t.

    A **stock**, where :func:`pols_lapse` is the flow into it, tracked by vintage because
    the window runs from each life's own 해지::

        lap(t) = sum over vintages s in the window of pols_lapse(s) (1 - rho)^(t - 1 - s)

    with ``W = reinstate_window = 36`` months [S2 제28조].  The vintages are of two kinds.
    Those that lapsed before the valuation date are the opening pool: vintage ``k``,
    :func:`lapse_pool_init`, the lives themselves, read with no factor, carried on at
    ``(1 - rho)^t``, while it is in the window, ``k <= W - t``, added first, oldest first,
    in a plain loop.  Those of the months on the books from :func:`t_entry`, ``s`` from
    ``max(t_entry(), t - W)`` to ``t - 1``, are :mod:`~.Term_KR_S`'s ``sum``, oldest first,
    added after: Python's ``sum``, which a compiled cell cannot call, written out as the
    loop ``sum`` runs on floats from Python 3.12, Neumaier's improvement of Kahan's
    summation, over the same terms in the same order.  So on a point issued at or after
    the valuation date, which has no opening pool, this is :mod:`~.Term_KR_S`'s sum itself,
    to the last bit.  Renewal declines never enter it.
    Defined to ``t = proj_len()``, which the pool's roll-forward reads; 0 before
    ``t_entry()`` and after that.

    The window is a float, 36.0, so each loop's bound is counted to it rather than taken
    as ``int`` of it: the opening pool's up from 0 while below ``W - t`` and the months in
    force, the frame's back from ``t`` while within ``W`` of it and on the books.  Each
    count runs no further than its loop, and each bound is the integer
    :mod:`~.Term_KR_S`'s ``range`` takes.
    """
    if t < t_entry() or duration_mth(t) > end_mth():
        return 0.0
    rho = reinstate_rate_eff()
    w = reinstate_window                                             # noqa: F821
    top = 0
    while top < max(duration_mth_init(), 0) and top < w - t:
        top = top + 1
    held = 0.0
    for k in range(top, 0, -1):
        held = held + lapse_pool_init(k) * (1.0 - rho) ** t
    start = t
    while start > t_entry() and t - start < w:
        start = start - 1
    total = 0.0
    c = 0.0
    for s in range(start, t):
        x = pols_lapse(s) * (1.0 - rho) ** (t - 1 - s)
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return held + total


def pols_reinstate(t):
    """Reinstatements out of the pool into ``pols_if(t + 1)``: ``lap(t) rho``.

    부활 is available for **three years** from the termination date and expressly covers a
    policy with no surrender value [S2 제28조]; the arrears are not monetized.  Zero in the
    base run, and outside cover, where there is no contract to reinstate into.
    """
    if not is_active(t):
        return 0.0
    return pols_lapse_pool(t) * reinstate_rate_eff()


def pols_lapse_expire(t):
    """Lives leaving the pool in month t because their three-year window has run out.

    The vintage that lapsed ``W`` months before month t, net of the reinstatements taken
    out of it along the way: :mod:`~.Term_KR_S`'s ``pols_lapse(t - W) (1 - rho)^W`` where
    that month is on the books, from :func:`t_entry`; where it is before the valuation
    date, the opening pool's vintage ``k = W - t``, ``lapse_pool_init(k) (1 - rho)^(t +
    1)``, the same lives carried on from the valuation instant; and zero where the vintage
    would predate issue.  The window is a float, 36.0: which of the three it is is a
    comparison with it, and the month ``t - W`` or the lag ``W - t`` is counted to it, as
    :func:`pols_lapse_pool` counts its bounds.  They are gone for good: after the window
    there is no 부활 [S2 제28조].
    """
    w = reinstate_window                                             # noqa: F821
    rho = reinstate_rate_eff()
    if t - t_entry() >= w:
        s = t
        while t - s < w:
            s = s - 1
        return pols_lapse(s) * (1.0 - rho) ** w
    if 0 <= t < w and w - t <= max(duration_mth_init(), 0):
        k = 0
        while k < w - t:
            k = k + 1
        return lapse_pool_init(k) * (1.0 - rho) ** (t + 1)
    return 0.0


def wop_waived_frac_init():
    """u at the valuation instant: the share of the policies in force whose premium is
    waived.

    :func:`wop_waived_frac`'s value entering month 0, read from the model point,
    :mod:`~.Term_KR_S`'s ``u(d)``.  The 장해 test sits in the trigger, so there is no
    deferral and no pipeline.  ``Data`` holds it 0 where :mod:`~.Term_KR_S` holds it 0: on a
    point not yet in force or without the waiver, in a 갱신형 cycle's first month, where the
    waiver resets [S6], and from 납입완료 on.  From ``Data.wop_waived_frac_init``.
    """
    return float(data.wop_waived_frac_init()[idx])                   # noqa: F821


def wop_waived_frac(t):
    """u(t): the fraction of in-force policies with premiums waived at time t.

    A two-state incidence chain **[std]**, ``u(t+1) = u(t)(1 - rec) + (1 - u(t)) inc``,
    stepping once a month, from :func:`wop_waived_frac_init` at :func:`t_entry`, 0 on a
    point issued at or after the valuation date.  **It resets at every 갱신** [S6]: zero
    again in the first month of every renewed cycle, on the policy clock, which
    :func:`check_waiver_reset` asserts.  **It is zero from 납입완료 on**, there being no
    premium left to waive [S2 제5조제1항].  ``wop_inc_rate = 0.0008`` is an **arbitrary
    placeholder**; the waiver is **cause-neutral** and must not be scaled off
    :func:`mort_rate`.  Zero unless the module is on, and outside cover.
    """
    if not waiver() or not is_active(t) or duration_mth(t) >= 12 * pay_term():
        return 0.0
    if t == t_entry():
        return wop_waived_frac_init()
    if term_index(t) != term_index(t - 1):
        return 0.0
    u = wop_waived_frac(t - 1)
    return u * (1.0 - wop_rec_rate_mth()) + (1.0 - u) * wop_inc_rate_mth()


def wop_inc_rate_mth():
    """The monthly 납입면제 incidence, ``1 - (1 - wop_inc_rate)^(1/12)`` **[std]** — zero
    unless the module is on.

    :mod:`~.Term_KR_S`'s formula, uncapped: on a waiver point :func:`proj_len` refuses a
    ``wop_inc_rate`` outside 0 to 1, below which this is negative and past which it has no
    real value.  Off a waiver point the rate is read by no formula, the waived share being
    0, and refused by no frame, so it answers 0.0 before the rate is read, as
    :func:`reinstate_rate_eff` does off a reinstatement point: past 1 the power would be a
    complex number in modelx and NaN compiled, where C's ``pow`` takes a negative base.
    :mod:`~.Term_KR_S` computes it on a waiver point alone, where the two agree.
    """
    if not waiver():
        return 0.0
    return 1.0 - (1.0 - wop_inc_rate) ** (1.0 / 12.0)                # noqa: F821


def wop_rec_rate_mth():
    """The monthly recovery rate out of the waived state, from ``wop_rec_rate`` **[std]** —
    zero unless the module is on.

    Zero in the base run.  :mod:`~.Term_KR_S`'s formula, uncapped, and refused outside 0
    to 1 as :func:`wop_inc_rate_mth`'s rate is; 0.0 off a waiver point, before the rate is
    read, as :func:`wop_inc_rate_mth` is.
    """
    if not waiver():
        return 0.0
    return 1.0 - (1.0 - wop_rec_rate) ** (1.0 / 12.0)                # noqa: F821


def pols_waived(t):
    """In-force policies whose premiums are waived in month t; zero in the base run.

    Mortality and lapse are assumed independent of the waiver state **[std]**, which is
    what lets the waived population be carried as a fraction of the in-force.  Zero outside
    cover.
    """
    if not is_active(t):
        return 0.0
    return (pols_if_at(t, BEF_DECR) * wop_waived_frac(t)              # noqa: F821
            * prem_payable(t))


def pols_payer(t):
    """In-force policies actually paying premium in month t.

    ``l(t)`` inside the 납입기간, less the waived fraction; zero after 납입완료 and outside
    cover.
    """
    if not is_active(t):
        return 0.0
    return (pols_if_at(t, BEF_DECR) * prem_payable(t)                 # noqa: F821
            - pols_waived(t))


def accel_cap_binds():
    """Whether the 선지급 cap would **reduce** a single-contract acceleration.

    ``0.5 SA > 50,000,000``, a **strict** inequality [S2 제4조]: at the anchor's
    100,000,000 won the cap is exactly reached and reduces nothing.  A reporting cell,
    which no formula reads.
    """
    return bool(sum_assured() > accel_full_limit                     # noqa: F821
                and accel_share_max * sum_assured() > accel_cap)     # noqa: F821


def accel_amount():
    """A: the accelerated amount under 선지급서비스특약; zero unless the module is on.

    ``SA`` where the sum assured is within the 10,000,000 won full-payment window, and
    ``min(0.5 SA, 50,000,000)`` above it [S2 제4조], the cap's bound second, as in
    :mod:`~.Term_KR_S`.  :func:`proj_len` refuses ``accel_cap`` and ``accel_full_limit``
    not finite on every point, where a NaN would be read as no cap or as the full-payment
    window's far side.
    """
    if not accel():
        return 0.0
    sa = sum_assured()
    if sa <= accel_full_limit:                                       # noqa: F821
        return sa
    return min(accel_share_max * sa, accel_cap)                      # noqa: F821


def accel_available(t):
    """Whether an acceleration can be claimed in month t.

    True in **every** month of cover where the module is on: the Korean
    선지급서비스특약 has no bar near expiry [S2 제3조·제4조] [S10] [S12] [S17].  False
    outside cover.
    """
    return bool(accel() and is_active(t))


def accel_share(t):
    """a(t): the share of month t's decrement arriving as an acceleration **[std]**.

    A split of the existing death decrement, not an additional incidence.
    ``accel_take_up = 0.10`` is an **arbitrary placeholder**, which :func:`proj_len` holds
    to 0 to 1 on an acceleration point.  ``float`` of the Reference, as the compiled model
    will hold it.
    """
    return float(accel_take_up) if accel_available(t) else 0.0       # noqa: F821


def accel_payout_pp(t):
    """The 선지급 payment per accelerated claim in month t.

    The accelerated amount discounted over the prognosis at the 평균공시이율, less the
    similarly discounted premiums that would have fallen due on it [S2 제4조제6항]::

        payout = A v^(m/12) - m P_m (A / SA) v^(m/24)

    with ``m = accel_prognosis_months = 12`` [S2 제3조] and ``v`` at ``accel_disc_rate``.
    The premium is the month's, the column's in the term under way at the valuation date,
    and is deducted wherever the month is payable, in the last eleven months before 납입완료
    or expiry too, where fewer fall due: :mod:`~.Term_KR_S`'s, kept in both models and
    recorded (KRLIB-SEC-PLAN.md §6.1, *Decided* 6).  Zero outside cover.  A discount rate
    below 0 over a prognosis long enough takes ``v`` to its power past the largest float,
    which Python's float power refuses with ``OverflowError``: each power is written in
    uslib's M22 form, calling Python's own power where C's gives an infinity from a finite
    base, so that the compiled model raises as :mod:`~.Term_KR_S` does.
    """
    if not is_active(t):
        return 0.0
    a = accel_amount()
    if a <= 0.0:
        return 0.0
    yrs = accel_prognosis_months / 12.0                              # noqa: F821
    v = 1.0 / (1.0 + accel_disc_rate)                                # noqa: F821
    prem = (accel_prognosis_months * premium_mth_pp(t)               # noqa: F821
            * a / sum_assured() * prem_payable(t))
    whole = v ** yrs
    if whole - whole != 0.0 and v - v == 0.0 and yrs - yrs == 0.0:
        raise float.__pow__(v, yrs)
    half = v ** (yrs / 2.0)
    if half - half != 0.0 and v - v == 0.0 and yrs - yrs == 0.0:
        raise float.__pow__(v, yrs / 2.0)
    return a * whole - prem * half


def premiums(t):
    """Premium income at the start of month t, an inflow.

    ``P_m`` on the policies actually paying, :func:`pols_payer`, monthly in advance.
    """
    return premium_mth_pp(t) * pols_payer(t)


def claims(t, kind):
    """Benefit outgo at the end of month t, by kind, and the five kinds' total.

    ``DEATH``
        the 보험가입금액 on the month's death claims, net of the share arriving as an
        acceleration: ``SA (1 - a(t)) D(t)`` [S2 제4조].

    ``ACC_DEATH``
        the **second** sum assured on the accidental subset, on the 재해사망 uplift
        variant only: ``SA a_q(t) (1 - a(t)) D(t)`` [S6] [S10].  Zero elsewhere.

    ``ACCEL``
        the discounted 선지급서비스특약 acceleration on the share ``a(t)`` of the same
        decrement.  Zero in the base run.

    ``MATURITY``
        the 만기보험금 of the 만기환급형: 100% of the premiums paid, computed as if any
        waived premiums had been paid, on the policies reaching the horizon [S1] [S12].

    ``LAPSE``
        zero, always: there is no 해약환급금 at any duration on this form [S1] [S2
        제33조제2항] [S12].

    ``ALL``
        the five kinds' total, :mod:`~.Term_KR_S`'s ``claims(t)``, whose ``kind=None``
        sums the five in its order with Python's ``sum``, which compiles to no C.  Up to
        four are non-zero in a month, the death claim, the accidental second sum assured,
        the acceleration and, at maturity, the 만기환급형's return, and where three are, a
        total added left to right parts from ``sum``'s in its last bit, ``sum``
        compensating its additions since Python 3.12.  So the total is the loop ``sum``
        runs on floats, written out over the five kinds in :mod:`~.Term_KR_S`'s order,
        ``DEATH`` to ``LAPSE``: Neumaier's improvement of Kahan's summation, the rounding
        error of each addition carried and added back once at the end, unless it is not a
        finite number; its start, ``0.0 +`` the first kind, is ``sum``'s, the int 0, which
        turns a negative zero to ``0.0``.  So it is :mod:`~.Term_KR_S`'s float in every
        month.

    These are int References, ``DEATH`` 0 to ``LAPSE`` 4 in :mod:`~.Term_KR_S`'s order and
    ``ALL`` 5, named as :mod:`~.Term_KR_S`'s strings (the Space docstring's *Codes*), and
    any other raises.  Every kind is zero outside cover, through the counts.
    """
    if kind == ALL:                                                  # noqa: F821
        total = 0.0
        c = 0.0
        for k in range(DEATH, LAPSE + 1):                            # noqa: F821
            x = claims(t, k)
            u = total + x
            if abs(total) >= abs(x):
                c = c + ((total - u) + x)
            else:
                c = c + ((x - u) + total)
            total = u
        if c != 0.0 and abs(c) <= 1.7976931348623157e308:
            total = total + c
        return total
    if kind == DEATH:                                                # noqa: F821
        return sum_assured() * (1.0 - accel_share(t)) * pols_death(t)
    if kind == ACC_DEATH:                                            # noqa: F821
        if not acc_death():
            return 0.0
        return (sum_assured() * acc_mort_share(t)
                * (1.0 - accel_share(t)) * pols_death(t))
    if kind == ACCEL:                                                # noqa: F821
        return accel_payout_pp(t) * accel_share(t) * pols_death(t)
    if kind == MATURITY:                                             # noqa: F821
        if not is_rop():
            return 0.0
        return cum_prem_pp(t) * pols_maturity(t)
    if kind == LAPSE:                                                # noqa: F821
        return 0.0
    raise ValueError("invalid kind")


def claim_expenses(t):
    """ec D(t): the claim handling expense on month t's death claims **[std]**.

    300,000 won per claim, uninflated, on the whole death decrement.
    """
    return expense_claim * pols_death(t)                             # noqa: F821


def inflation_factor(t):
    """The expense inflation factor in month t, ``(1 + pi)^(t // 12)`` **[std]**.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance charge it inflates is in valuation-date won, whatever the policy's age, and
    every point of a block inflates alike, stepping on each anniversary of the valuation
    date (D7).  :mod:`~.Term_KR_S`'s text, which inflated from issue on its own clock; on a
    point issued at ``t = 0`` the two are the same.  ``inflation_rate = 0.02``.

    Written in uslib's M22 form: where the power is infinite from a finite base, which
    Python's float power refuses with ``OverflowError`` and C's ``pow`` gives as an
    infinity, the cell calls Python's own power, so that the compiled model raises as
    :mod:`~.Term_KR_S` does; from a base that is not finite, an inflation of NaN or
    infinity, it returns the NaN or the infinity Python's power gives, in both engines.
    """
    base = 1.0 + inflation_rate                                      # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def expenses(t):
    """E0 and e(t): acquisition and inflating maintenance expense in month t **[std]**.

    120,000 won per policy issued, ``expense_acq * pols_new_biz(t)``: in the issue month,
    never for a point already in force at the valuation date, and not inflated, as in
    ``basiclife.BasicTerm_SE``; :mod:`~.Term_KR_S` charges it on the count at ``t = 0``,
    which on a point issued then is the count issued.  Then 2,000 won per policy per month,
    inflating on the valuation clock, both at the start of the month.  No acquisition
    expense is charged at a 갱신.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return (expense_acq * pols_new_biz(t)                            # noqa: F821
            + (expense_maint * inflation_factor(t)                   # noqa: F821
               * pols_if_at(t, BEF_DECR)))                            # noqa: F821


def comm_init_pp():
    """c0: initial commission per policy issued **[std]**, 60% of the first cycle's P_a.

    ``comm_init_rate * 12 P_m(1)``: the first cycle's premium at today's scale,
    :func:`premium_mth_pp_k` of cycle 1, which is what a policy issued at or after the
    valuation date pays, where :mod:`~.Term_KR_S` read ``prem_pp(0)``, the premium of policy
    month 0 passed as ``t``.  Charged on new business alone, through :func:`pols_new_biz`,
    and never clawed back, so a point in force needs no record of what it paid.
    """
    return comm_init_rate * (12.0 * premium_mth_pp_k(1))             # noqa: F821


def comm_new_term(t):
    """Commission paid at a 갱신 **[std]**; zero in the base run.

    Set ``comm_new_term_rate`` to switch it on; it then falls in the first **month** of
    each cycle after the first, ``duration_mth(t) = 12 (k - 1) n`` on the policy clock, on
    the annualized premium of the renewed cycle.  On a point valued in the first month of
    a renewed cycle it falls at ``t = 0``, month 0's 갱신.  Zero outside cover.
    """
    if comm_new_term_rate <= 0.0 or not is_active(t) or term_index(t) <= 1:  # noqa: F821
        return 0.0
    if duration_mth(t) != (term_index(t) - 1) * 12 * policy_term():
        return 0.0
    return comm_new_term_rate * prem_pp(t) * pols_if_at(              # noqa: F821
        t, BEF_DECR)                                                   # noqa: F821


def commissions(t):
    """Commission outgo in month t **[std]**.

    The initial commission on the policies issued in the month,
    ``comm_init_pp() * pols_new_biz(t)``, then 3% of premium income from the second policy
    year, ``duration_mth(t) >= 12`` on the policy clock, while premiums are payable, plus
    any commission at a 갱신 (off in the base run).  No clawback is modelled.
    """
    init = comm_init_pp() * pols_new_biz(t)
    renew = comm_renewal_rate * premiums(t) if duration_mth(t) >= 12 else 0.0  # noqa: F821
    return init + renew + comm_new_term(t)


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**.

    Premiums less claims, claim expense, maintenance and acquisition expense and
    commission; lapse and the renewal decline act only through :func:`pols_if`.
    """
    return (premiums(t) - claims(t, ALL) - claim_expenses(t)          # noqa: F821
            - expenses(t) - commissions(t))


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``l(t) - l'(t+1) - D(t) - lapses - declines - maturities + reinstatements``, where
    ``l'(t+1)`` is the count carried into month t + 1 before its new business,
    ``pols_if_at(t + 1, BEF_NB)``, which is no part of month t's movement: a point issued
    in month t + 1 would otherwise appear to gain lives in month t from nowhere.  On a point
    issued at the valuation date it is :mod:`~.Term_KR_S`'s residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB) - pols_death(t)    # noqa: F821
            - pols_lapse(t)
            - pols_decline(t) - pols_maturity(t) + pols_reinstate(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every month of the frame.

    No argument, one bool over all t.  The tolerance is ``roll_fwd_tol`` times
    ``max(policy_count() + pols_lapse_pool(t_entry()), 1)``, the lives on the books at the
    valuation instant, the policies in force and the lapses the pool holds, since the
    residual accumulates rounding on that many lives, the pool's taken back into the count;
    at one life or fewer it is :mod:`~.Term_KR_S`'s.  It reads :func:`proj_len` first, as
    every check does, which refuses ``roll_fwd_tol`` and ``cash_tol`` not finite.
    """
    proj_len()
    tol = roll_fwd_tol * max(policy_count() + pols_lapse_pool(t_entry()), 1.0)  # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(proj_len()))


def check_lapse_pool_resid(t):
    """The 부활 pool roll-forward residual in month t; zero everywhere.

    ``lap(t) - lap(t+1) - reinstatements - window expiries + lapses``, closing with the
    module off as well as on, and over the opening vintages as over the frame's.
    """
    return (pols_lapse_pool(t) - pols_lapse_pool(t + 1)
            - pols_reinstate(t) - pols_lapse_expire(t) + pols_lapse(t))


def check_lapse_pool():
    """True when the 부활 pool ledger closes in every month of the frame, to
    ``roll_fwd_tol`` times ``max(policy_count() + pols_lapse_pool(t_entry()), 1)``, the
    lives on the books at the valuation instant, as :func:`check_pols_roll_fwd`'s, which
    reads :func:`proj_len` first as this does."""
    proj_len()
    tol = roll_fwd_tol * max(policy_count() + pols_lapse_pool(t_entry()), 1.0)  # noqa: F821
    return all(abs(check_lapse_pool_resid(t)) <= tol for t in range(proj_len()))


def check_pols_payer_resid(t):
    """The premium-paying population residual in month t; zero everywhere.

    ``l(t) x prem_payable(t) - payers - waived``: payers and waived lives partition the
    population that owes a premium at all.
    """
    return (pols_if_at(t, BEF_DECR) * prem_payable(t)                 # noqa: F821
            - pols_payer(t) - pols_waived(t))


def check_pols_payer():
    """True when payers and waived lives partition the premium-owing in-force in every
    month of the frame, to ``roll_fwd_tol`` times ``max(policy_count() +
    pols_lapse_pool(t_entry()), 1)``, as :func:`check_pols_roll_fwd`'s, which reads
    :func:`proj_len` first as this does."""
    proj_len()
    tol = roll_fwd_tol * max(policy_count() + pols_lapse_pool(t_entry()), 1.0)  # noqa: F821
    return all(abs(check_pols_payer_resid(t)) <= tol for t in range(proj_len()))


def check_prem_level_resid(t):
    """The premium-level residual in month t; zero everywhere.

    ``P_a(t) - P_a(t-1)`` inside a 보험기간, and zero by definition in the first month of a
    cycle and in the first month on the books, :func:`t_entry`, which reads no month before
    it.  On a point in force the term under way pays the column's premium throughout, and
    each later cycle today's.
    """
    if t <= t_entry() or term_index(t) != term_index(t - 1):
        return 0.0
    return prem_pp(t) - prem_pp(t - 1)


def check_prem_level():
    """True when the premium is level within every 보험기간 of the projection.

    A per-policy amount, so ``roll_fwd_tol`` unscaled, as in :mod:`~.Term_KR_S`.  It reads
    :func:`proj_len` first, as every check does.
    """
    proj_len()
    return all(abs(check_prem_level_resid(t)) <= roll_fwd_tol      # noqa: F821
               for t in range(proj_len()))


def check_decline_timing():
    """True when the renewal decline falls on renewal boundaries and nowhere else.

    The decline rate must be non-zero in exactly those months of cover that end a 갱신
    cycle short of the frame's end — ``(duration_mth(t) + 1) mod 12n = 0`` with
    ``duration_mth(t) < end_mth() - 1`` on the policy clock — and zero in every other month
    of the frame, the last covered month and the months before issue among them, where
    ``(duration_mth(t) + 1) mod 12n`` is 0 at policy month -1, and on every month of a
    비갱신형 point.  A decline that is not a number fails it in any month, where
    :mod:`~.Term_KR_S`'s comparison, ``d > 0``, passed one outside a boundary
    (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).  It
    reads :func:`proj_len` first, as every check does.
    """
    for t in range(proj_len()):
        boundary = (is_gaengsin() and is_active(t)
                    and (duration_mth(t) + 1) % (12 * policy_term()) == 0
                    and duration_mth(t) < end_mth() - 1)
        d = renewal_decline_rate(t)
        if not d == d or boundary != (d > 0.0):
            return False
    return True


def check_waiver_reset():
    """True when no premium waiver survives a 갱신 into the next cycle.

    The waived fraction must be zero in the first month of every cycle in the frame,
    ``duration_mth(t) mod 12n = 0`` on the policy clock [S6]; on a 비갱신형 point that is
    the issue month alone, and on a point with the module off the check is vacuous, as
    :mod:`~.Term_KR_S`'s is.  A waived fraction that is not a number fails it, where
    :mod:`~.Term_KR_S`'s comparison, ``abs(u) > tol``, passed one.  Per policy, so
    ``roll_fwd_tol`` unscaled.  It reads :func:`proj_len` first, as every check does.
    """
    for t in range(proj_len()):
        if is_active(t) and duration_mth(t) % (12 * policy_term()) == 0:
            if not abs(wop_waived_frac(t)) <= roll_fwd_tol:          # noqa: F821
                return False
    return True


def check_net_cf_resid(t):
    """The published cash flow statement's ledger residual in month t; zero.

    :func:`net_cf` less the sum of the **columns of** ``result_cf()``, so a reader adding
    up the printed statement gets the printed total, as :mod:`~.Term_KR_S`'s.  Written on
    the cells each column is made of, the kinds of :func:`claims` one by one, in the
    report's order, which are the same floats in the same order as :mod:`~.Term_KR_S`'s
    reading of the report's row, so that the residual compiles, a report being a reporting
    cell no compiled cell calls (USLIB-SEC-PLAN.md R17), and is :mod:`~.Term_KR_S`'s to
    the last bit.  0 at and past ``proj_len()``, where ``result_cf()`` has no row, so that
    the cell answers in the month after the frame as every other cell of ``t`` does.
    """
    if t >= proj_len():
        return 0.0
    return (net_cf(t) - (premiums(t) - claims(t, DEATH) - claims(t, ACC_DEATH)  # noqa: F821
                         - claims(t, ACCEL) - claims(t, MATURITY)    # noqa: F821
                         - claims(t, LAPSE) - claim_expenses(t)      # noqa: F821
                         - expenses(t) - commissions(t)))


def check_net_cf():
    """True when the published cash flow statement adds up in every month of the frame.

    Tested against ``cash_tol`` times ``max(policy_count() + pols_lapse_pool(t_entry()),
    1)``: won amounts on that many lives, the policies in force and the lapses the pool
    holds at the valuation instant, which come back into cover and pay premiums, re-read
    out of the ``result_cf()`` DataFrame; at one life or fewer it is :mod:`~.Term_KR_S`'s
    tolerance.  It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = cash_tol * max(policy_count() + pols_lapse_pool(t_entry()), 1.0)  # noqa: F821
    return all(abs(check_net_cf_resid(t)) <= tol for t in range(proj_len()))


def result_cf():
    """Result table of cashflows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up
    and sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are :mod:`~.Term_KR_S`'s: ``pols_if`` is the count that weights
    every cash flow on the same row, ``net_cf`` is income positive, and ``claims_lapse`` is
    a column of zeros by product design.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],            # noqa: F821
            "claims_acc_death": [claims(t, ACC_DEATH) for t in ts],    # noqa: F821
            "claims_accel": [claims(t, ACCEL) for t in ts],            # noqa: F821
            "claims_maturity": [claims(t, MATURITY) for t in ts],      # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],            # noqa: F821
            "claim_expenses": [claim_expenses(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of policy counts, decrement rates and the premium, one row per month.

    The same rows as :func:`result_cf`.  :mod:`~.Term_KR_S`'s columns, with
    ``pols_new_biz``, the part of ``pols_if`` issued in month t, second, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it: row by row, ``pols_if`` at
    ``t + 1`` is ``pols_if`` less the month's deaths, lapses, declines and maturities, plus
    its reinstatements and the new business of month ``t + 1``.  The rates, the renewal
    index and the premium are 0 outside cover, where the model evaluates no rate.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_decline": [pols_decline(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "pols_reinstate": [pols_reinstate(t) for t in ts],
            "pols_lapse_pool": [pols_lapse_pool(t) for t in ts],
            "pols_payer": [pols_payer(t) for t in ts],
            "pols_waived": [pols_waived(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "renewal_decline_rate": [renewal_decline_rate(t) if is_active(t) else 0.0
                                     for t in ts],
            "term_index": [term_index(t) for t in ts],
            "prem_pp": [prem_pp(t) for t in ts],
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

BEF_DECLINE = 3

AFT_DECR = 4

DEATH = 0

ACC_DEATH = 1

ACCEL = 2

MATURITY = 3

LAPSE = 4

ALL = 5

issue_age_min = 19

issue_age_max = 65

renew_ceiling_max = 80

sum_assured_min = 30000000.0

sum_assured_max = 500000000.0

mort_be_factor = 0.85

lapse_be_factor = 1.0

prem_int_rate = 0.025

renewal_decline_base = 0.2

renewal_decline_beta = 0.0

renewal_decline_max = 0.4

expense_acq = 120000.0

expense_maint = 2000.0

expense_claim = 300000.0

inflation_rate = 0.02

comm_init_rate = 0.6

comm_renewal_rate = 0.03

comm_new_term_rate = 0.0

accel_cap = 50000000.0

accel_full_limit = 10000000.0

accel_share_max = 0.5

accel_disc_rate = 0.025

accel_prognosis_months = 12.0

accel_take_up = 0.1

wop_inc_rate = 0.0008

wop_rec_rate = 0.0

reinstate_rate = 0.1

reinstate_window = 36.0

roll_fwd_tol = 1e-12

cash_tol = 1e-06

pd = ("Module", "pandas")
