# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Term_JP_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.Term_JP_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is: ``Projection[9]``
is an ItemSpace projecting the table's tenth row, model point 10, :mod:`~.Term_JP_S`'s
anchor cell restated in force 130 months, and :func:`point_id` is its label::

    >>> Projection[9].result_cf()          # one row per month from the valuation date
    >>> Projection[9].result_pols()        # the counts behind it
    >>> Projection[9].point_id()           # 10, the row's point_id
    >>> Projection.idx = 1                 # or switch the default, before it computes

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

This is :mod:`~.Term_JP_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (JPLIB-SEC-PLAN.md §6.1), and
then made to compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
A formula of :mod:`~.Term_JP_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, or where it read a policy month as
``t``; every other formula is :mod:`~.Term_JP_S`'s own, the caps on mortality and on the
renewal decline, each with its bound second, among them.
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
most ten years later. Everything contractual reads it: the completed policy years
``duration(t) = duration_mth(t) // 12``, the contractual 1-based label
``policy_year(t) = duration(t) + 1``, the attained age ``age(t) = age_at_entry() +
duration(t)``, the term index and through it the premium of each 保険期間, the lapse table,
the months the payment mode makes a premium fall due in, the boundary months of the
renewal decline, the first month of a renewed term, renewal commission from the second
policy year and the living-needs bar before a non-renewable expiry. :func:`end_mth` is
:mod:`~.Term_JP_S`'s frame from issue on that clock, the policy month cover ends at.

One input reads the valuation clock instead: expense inflation,
``inflation_factor(t) = (1 + inflation_rate) ** (t // 12)``, stepping on each
anniversary of the valuation date, so that the maintenance charge is in valuation-date yen
for every point alike. Acquisition and the initial commission are charged per policy
issued, in the issue month, and not inflated, as in ``basiclife.BasicTerm_SE``.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.Term_JP_S` computes: every cell the two share agrees at every argument
:mod:`~.Term_JP_S` evaluates in its sweep, but ``pols_if_init``, now the count already in
force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_jp.py`` asserts it cell by cell.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the
count carried in from ``t - 1`` (``BEF_NB``) plus the month's new business,
:func:`pols_new_biz`, before the month's decrements. A point in force at the valuation
date opens with :func:`pols_if_init`, its ``policy_count``; one issued at or after the
valuation date opens with none, and takes its ``policy_count`` as new business in its
issue month. The count carried in takes the previous month's 復活 reinstatements, as
:mod:`~.Term_JP_S`'s ``pols_if`` does. The recursion's base is :func:`t_entry`, the first
month on the books, and nothing is counted before issue: there every count, and so every
cash flow, is zero. :mod:`~.Term_JP_S`'s four timings are kept, ``BEF_DECR``,
``BEF_LAPSE``, ``BEF_DECLINE`` and ``AFT_DECR``, and ``BEF_NB`` is the one running in
force adds. The count carried into ``t = proj_len()``, the month after the frame, is the
survivors whose cover expires at its end, :mod:`~.Term_JP_S`'s ``pols_if(proj_len())``, so
that the roll-forward closes in the frame's last month with survivors left; every flow and
every other count is zero there (:func:`is_active`).

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.Term_JP_S` carries into the month
a point is valued at, measured at the valuation instant, the start of month 0, after the
previous month's reinstatements and before any month-0 event:

* :func:`premium_mth_pp_init`, the monthly premium of the 保険期間 under way, fixed at that
  term's start at the scale then in force: history, read where the term began before the
  valuation month and blank elsewhere (:func:`premium_held`);
* :func:`wop_waived_frac_init`, the share of the policies in force whose premium is waived;
* :func:`cohort_frac_init`, the share of the issued cohort still in force, from which
  :func:`cohort_frac`, a chain that holds no count, carries on the share that loads
  mortality under selective lapsation;
* and, in the companion ``lapse_pool_sec.csv``, the 復活 pool by vintage, the lives of
  each month's lapses still inside the window at the valuation instant, after the
  reinstatements already made, in two columns: :func:`lapse_pool_init`, counted as the
  policies are, and :func:`lapse_pool_frac_init`, per policy issued, neither dividing by
  the count, so that a point counting no policy in force keeps its pool.

Each is read from the model point or the companion, never recomputed from a Reference,
which is an assumption from the valuation date on. An event that falls at the valuation
date itself is month 0's, the projection's first, made at the References of the valuation
date, as on a point issued then: on a point valued in the first month of a renewed term,
that 更新's repricing is made at today's scale, and its commission at 更新 falls at
``t = 0``.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/term_life/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's
IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Term_JP_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The three assumption tables are the files :mod:`~.Term_JP_S` reads, read in place; the
model point table and the 復活 pool are this model's own. Each table has a filename
Reference and a reader Cells, both on :mod:`~.Term_JP_SEC.Data`, reached here through the
``data`` Reference:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        data.model_point_table()        model_point_table_sec.csv
lapse_pool_file         data.lapse_pool()               lapse_pool_sec.csv
mort_table_file         data.mort_table()               mort_table.csv
lapse_table_file        data.lapse_table()              lapse_table.csv
prem_rate_file          data.prem_rate_table()          prem_rate_table.csv
======================  ==============================  ==========================

No cell here but :func:`model_point`, a reporting cell, reads the readers' DataFrames, and
the label accessors read through it. Every other reads :mod:`~.Term_JP_SEC.Data`'s vectors
and arrays, one element at a time: a model point's attribute at its position,
``data.issue_age()[idx]``, decoded already into the number the formula needs; the mortality
table at the sex's row and the attained age less the table's first,
``data.mort_table_array()[sex_code(), x - data.mort_age_first()]``; the lapse table at the
policy year; the pool at the point and the lag, ``data.lapse_pool_init()[idx, lag]``, and
per policy issued beside it; and the premium scale's published cells row by row, and its
anchor at the sex. ``Data``'s docstring lists them.

.. rubric:: Codes

What :mod:`~.Term_JP_S` spells as text, a timing or a kind, is here an int Reference named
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
DEATH          0      :func:`claims`: the sum assured on death and 高度障害
LIVING_NEEDS   1      :func:`claims`: the リビング・ニーズ特約 acceleration
LAPSE          2      :func:`claims`: the lapse benefit, nil by product design
ALL            3      :func:`claims`: the three kinds' total
=============  =====  ===========================================================

A code a cell takes indexes that cell's cache, a C array of five timings a month for
:func:`pols_if_at` and as wide for :func:`claims`, whose four kinds share the width, so
codes are numbered densely from 0. Timings are numbered in the order of their instants
within the month, ``BEF_NB`` before ``BEF_DECR``, as in every SEC model, then
:mod:`~.Term_JP_S`'s three others in its processing order; kinds in :func:`result_cf`'s
order, the order :mod:`~.Term_JP_S` adds them in its total, and then ``ALL``, which is
:mod:`~.Term_JP_S`'s ``kind=None``. A code a cell does not take raises, ``invalid timing``
or ``invalid kind``. They are References, not cells, so the symbol map below does not
list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`sex`, :func:`term_type`,
:func:`premium_mode` and :func:`contract_boundary`, and the reports :func:`result_cf` and
:func:`result_pols` return Python values, a table row, text and DataFrames, for a reader
and for the comparison with :mod:`~.Term_JP_S`, which has every one of them but
:func:`result_pols`. No cell but these calls a label accessor or a report: every other
reads the number ``Data`` decoded from the same column instead, the sex's row, the term
shape's and the contract boundary's flags and the mode's months between payments. So they
stay Python when the model compiles, and every other cell returns a C ``bint``,
``long long`` or ``double``. Each label validates its column, as :mod:`~.Term_JP_S`'s do,
so each returns text or raises. The five checks, :func:`check_pols_roll_fwd`,
:func:`check_lapse_pool`, :func:`check_pols_payer`, :func:`check_prem_level` and
:func:`check_net_cf`, are reporting cells too, which no cell calls, and each compiles to a
``bint``, a verdict over residual cells that compile.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` wherever that model has an
analogue — ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for
rates, ``*_pp`` for per-policy amounts, ``claims(t, kind)`` with a ``kind`` code,
``pols_if_at(t, timing)`` for the within-month in-force reads, and the annual /
``*_mth`` pair for a rate that is quoted per annum and applied per month. What running in
force adds is named as ``basiclife.BasicTerm_SE`` names it: ``duration_mth`` read from the
model point, ``policy_count``, ``pols_new_biz``, ``pols_if_at``'s ``BEF_NB`` timing,
``is_active`` and ``result_pols``'s new column. ``duration_mth_init``, the policy months
completed at the valuation date, takes ``UL_US_S``'s name; ``t_entry``, ``end_mth`` and
``cohort_frac`` are uslib's and uklib's; each opening-state cell is the cell it opens with
``_init`` added, and a cell keyed by the term index rather than the month takes ``_k``.
What compiling adds is named as ``basiclife.BasicTerm_SC`` names it: ``idx``,
``point_id`` and the ``Data`` vectors under their columns' names; a decoded text column is
the number it selects, ``sex_code`` the sex's row of the tables, ``is_nen`` and
``is_current_term`` the term shape's and the contract boundary's flags; and
``mort_table_mean_anchor`` is ``mort_table_mean`` at the anchor cell's ages. The technical
notes use compact actuarial symbols instead. The mapping is:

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
floor(t/12)                duration(t)                     Completed policy years
y(t) = 1 + floor(t/12)     policy_year(t)                  Contractual policy year
x                          age_at_entry()                  契約年齢, 満年齢
x + floor(t/12)            age(t)                          Attained age in month t
(none)                     sex()                           Rating factor, M or F
(sex decoded)              sex_code()                      The sex's row of the tables
(none)                     term_type()                     nen (renewable) or sai
(shape decoded)            is_nen()                        The 年満了 shape's flag
n                          policy_term()                   保険期間, in years
12n                        term_months()                   保険期間, in months
w_r                        renew_ceiling()                 Attained age renewal stops
N                          horizon_ceiling()               Years from entry to w_r
12N                        end_mth()                       Policy month cover ends at
(frame)                    proj_len()                      Months to the end of cover
(none)                     contract_boundary()             ceiling or current_term
(boundary decoded)         is_current_term()               current_term's flag
k                          term_index(t)                   Term index, 1 in the first
x_k                        term_start_age(k)               Attained age at term k start
m_k                        term_len(k)                     Length of term k, truncated
SA                         sum_assured()                   保険金額, level
f                          policy_fee_m()                  Flat monthly element, 248
r(sex, x_k, m_k)           prem_rate_m_k(k)                Rate per 5,000,000, term k
r(sex, x, m)               prem_rate_m(t)                  The same, in month t
qbar(x, m)                 mort_table_mean(x, m)           Mean table rate over m years
qbar(x_a, m_a)             mort_table_mean_anchor()        The anchor cell's mean
P_m(k)                     premium_mth_pp_k(k)             Term k's premium, today
(P_m at t = 0)             premium_mth_pp_init()           Premium of the term under way
(none)                     premium_held(t)                 Whether month t reads it
P_m                        premium_mth_pp(t)               Monthly premium, whole yen
P_a                        prem_pp(t)                      Annualized premium
(mode)                     prem_mode_months()              1, 6 or 12
(none)                     prem_due_pp(t)                  Premium falling due in month t
(table)                    mort_rate_at_age(x)             Table rate at an age
(table)                    mort_rate_base(t)               Table rate in month t, annual
(margin removal)           mort_be_factor                  Best-estimate factor, 0.80
lambda                     sel_lapse_lambda                Selective-lapsation loading
l_ref                      sel_lapse_ref                   Selective-lapsation reference
l(t) per policy issued     cohort_frac(t)                  Share of cohort in force
(l at t = 0)               cohort_frac_init()              The share at t = 0
lap(t) per policy issued   cohort_pool_frac(t)             Pool per policy issued
(none)                     sel_lapse_factor(t)             Mortality loading on stayers
q(t)                       mort_rate(t)                    Death and 高度障害, annual
q_m(t)                     mort_rate_mth(t)                The same, per month
w(t)                       lapse_rate(t)                   Ordinary lapse rate, annual
w_m(t)                     lapse_rate_mth(t)               The same, per month
d(t)                       decline_rate(t)                 Renewal decline, not a rate
d_0                        decline_base                    Flat decline rate, 15%
beta, d_max                decline_beta, decline_max       Decline elasticity module
(none)                     policy_count()                  Policies the point stands for
l(t)                       pols_if(t)                      Count weighting month t
(l(0))                     pols_if_init()                  Count in force at t = 0
(none)                     pols_new_biz(t)                 Policies issued in month t
(within-month)             pols_if_at(t, timing)           BEF_NB / BEF_DECR / ...
D(t)                       pols_death(t)                   Expected claims in month t
(none)                     pols_lapse(t)                   Ordinary lapses
(none)                     pols_decline(t)                 Renewal declines
lap(t)                     pols_lapse_pool(t)              Reinstatable population
(lap at t = 0, by lag)     lapse_pool_init(lag)            Pool vintage lag at t = 0
(the same per issued)      lapse_pool_frac_init(lag)       The same, per policy issued
rho                        reinstate_rate                  Reinstatement rate, annual
rho_m                      reinstate_rate_mth()            The same, per month
W                          reinstate_window                3 years [S1]
12W                        reinstate_window_m()            36 months
(none)                     pols_reinstate(t)               Reinstatements into l(t+1)
(none)                     pols_lapse_expire(t)            Pool leavers, window expired
(none)                     wop_waived_frac(t)              Fraction with premiums waived
(u at t = 0)               wop_waived_frac_init()          The fraction at t = 0
inc_m, rec_m               wop_inc_rate_mth(), ...         Waiver chain, per month
(none)                     pols_payer(t)                   Policies paying premium
A                          ln_amount()                     Accelerated amount
i_ln                       ln_interest_rate                Six-month discount rate
a(t)                       ln_share(t)                     Acceleration take-up
(payout formula)           ln_payout_pp(t)                 A - interest - premiums
P x l                      premiums(t)                     Premium income
SA x D(t)                  claims(t, kind)                 Benefit outgo by kind
ec                         expense_claim                   Claim expense per claim
ec x D(t)                  claim_expenses(t)               Claim expense outgo
(none)                     inflation_factor(t)             Expense inflation factor
E0                         expense_acq                     Acquisition expense, 15,000
e_m(t)                     expenses(t)                     Acquisition + maintenance
c0                         comm_init_pp()                  Initial commission per policy
c_r                        comm_renewal_rate               Renewal commission rate, 5%
(footnote 4)               comm_new_term(t)                Commission at a 更新
(none)                     commissions(t)                  Commission outgo
CF(t)                      net_cf(t)                       Net cash flow, income positive
(none)                     result_pols()                   The counts, month by month
=========================  ==============================  ============================

Five names needed care in :mod:`~.Term_JP_S`, and keep their reasons here.

The notes write ``q(t)`` for the decrement and ``qbar(x, m)`` for a mean of **table**
rates used by the premium scale. Those are different quantities on different bases — one
is best-estimate and one is not — so they get different names: :func:`mort_rate` is the
decrement, and :func:`mort_table_mean` averages :func:`mort_rate_at_age`, which reads the
table unadjusted.

``P_m(k)`` and ``P_a(k)`` are indexed by the *term* in the notes and by the month here.
:func:`premium_mth_pp` and :func:`prem_pp` take ``t`` and resolve the term through
:func:`term_index`; :func:`premium_mth_pp_k` is the term-keyed premium at today's scale,
which a term starting from the valuation date on is priced at, and which
:func:`comm_init_pp` reads for the first term, where :mod:`~.Term_JP_S` read the premium of
policy month 0 passed as ``t``. The premium is level within a 保険期間, and
:func:`check_prem_level` asserts it.

``prem_pp`` is the annualized premium and is **not** the premium cash flow on this grid.
:func:`prem_due_pp` is: it is what the payment mode makes fall in month ``t``, and on a
年払 point it is zero in eleven months out of twelve.

``d(t)`` is spelled :func:`decline_rate`, not any variant of ``lapse``. It is a
different event at a different time from a different population, and the name is the
first line of defence against the two being merged.

``lap(t)`` is spelled :func:`pols_lapse_pool` because it is a **stock**, the lapsed
lives still inside the three-year 復活 window, whereas :func:`pols_lapse` is the
month's **flow** into it.

.. rubric:: 更新 reprices; it does not re-issue

As in :mod:`~.Term_JP_S`: at a renewal boundary the premium is recomputed on attained age
and on the scale then in force [S1][S4][S8][S12], and **nothing else resets** —
``pols_if`` is continuous across the boundary, no acquisition expense is paid and, in the
base run, no commission, and the suicide and contestability clocks run on from the
original 責任開始日. Only 復活 restarts them [S1]; neither is monetized. Truncation at the
ceiling shortens the **term**, not the horizon: a renewal that would carry the policy past
attained age 80 renews as an 80歳満了 term instead [S1][S2][S8], which is
:func:`term_len`.

In force, the scale **then in force** is what makes the premium of the term under way
history. It was fixed when that 保険期間 began, and rate cards are repriced, so the model
point carries it, :func:`premium_mth_pp_init`, and every month of that term reads it; the
renewals from the valuation date on are priced at today's scale, which is what the
assumption tables hold.

.. rubric:: Renewal decline is not lapse

:func:`decline_rate` is non-zero **only** in a boundary month, the last month of a
保険期間, ``(duration_mth(t) + 1) mod 12n = 0`` on the policy clock, and the exits it
produces are taken **after** mortality and after ordinary lapse, as in
:mod:`~.Term_JP_S`. With the optional elasticity on, it responds to the premium jump at
the boundary, ``P_a(k+1)/P_a(k)``, and on a point in force the first jump divides the
first renewed premium by the premium of the term under way, history.

.. rubric:: One decrement, one benefit

生保標準生命表2018（死亡保険用）**includes 高度障害** inside its death rate [REG-R20], and
the contract pays one sum assured and terminates on whichever of the two events comes first
[S1][S8]. :func:`mort_rate` is therefore the combined death-and-高度障害 decrement, and
there is no disability incidence anywhere in this model; an acceleration under
リビング・ニーズ特約 splits the decrement rather than adding to it (:func:`ln_share`).

.. rubric:: Lapse pays nothing, and there is no 自動振替貸付

There is no 解約返戻金 at any duration [S1][S4][S6][S8][S9][S10][S13][S14], so an ordinary
lapse is a pure decrement: it moves :func:`pols_if` and pays nothing.
``claims(t, LAPSE)`` exists and returns zero, and ``result_cf()`` carries the zero
column. Grace, then 失効, then 復活-or-not is the whole persistency machinery here.

.. rubric:: The premium chassis

As in :mod:`~.Term_JP_S` [S2]::

    P_m(k) = f + r(sex, x_k, m_k) * SA / 5,000,000
    x_k    = x + (k - 1) * n
    m_k    = min(n, w_r - x_k)
    P_a(k) = 12 * P_m(k)

with ``f = 248`` per month and ``P_m`` rounded half up to the whole yen. The published cell
is used where one exists, and otherwise the **[std]** extension off the ``is_anchor`` row
of the matching sex, ``r(sex, x, m) = r_anchor * qbar(x, m) / qbar(x_a, m_a)``. The ¥248
is a **premium** component, not an expense recovery [S2].

.. rubric:: Modules that are off in the base run

The eight optional constructions of :mod:`~.Term_JP_S` are kept, and off in the base run:
リビング・ニーズ特約 (``living_needs``), 保険料の払込の免除 (``wop``) and 復活
(``reinstatement``), model point columns; the contract boundary (``contract_boundary``),
``current_term`` truncating at the end of the 保険期間 in force at the valuation date, which
on a point in force is :func:`end_mth`'s term, not the first; and selective lapsation,
the renewal-decline elasticity, the age-basis shift and the commission at 更新, References.
Each carries its state in force, so a point valued at any month continues as it would have
from issue, and a module a Reference switches on at the valuation date reads the state the
model point carries: the 復活 pool is carried on every point in force whether the module is
on or not, since :mod:`~.Term_JP_S` tracks and publishes it either way.

.. rubric:: The contract's bounds

:mod:`~.Term_JP_S` enforces none of the product's bounds. :func:`proj_len` holds a point to
them, through lower-case References: an issue age from ``issue_age_min``, 20, to
``issue_age_max``, 65; and a 年満了 term of the contract's 10 years, ``term_y_min`` to
``term_y_max``, renewing to a ceiling of ``renew_ceiling_max``, attained age 80, or less.
``Data`` holds a 歳満了 expiry to the contract's menu, 60, 65, 70 or 80, as it holds each
code to its set (``product-spec.md``).

Each bound is an int, which the compiled model holds as a C ``long long``: a float set on
one is truncated as it is set, 20.5 to 20, and NaN or an infinity raises as it is set,
naming nothing. modelx refuses each by name on every point, :func:`proj_len` refusing a
bound that is not a finite whole number before a message prints it as an int, so set each
as a whole number. No formula but :func:`proj_len`'s refusals reads a bound.
``reinstate_window``, which the projection computes with, is a float instead, 3.0, so that
a window that is not a whole number of years is held as set and refused in both engines
(:func:`proj_len`), and so is the age-basis shift's flag, ``mort_age_shift``, 0.0 as
shipped, refused in both unless 0 or 1, where a C ``bint`` would read NaN or 2 as on.

.. rubric:: Sign convention and premium timing

The notes' ``CF(t)`` is already **income positive** — they write ``+ = inflow`` — which
is the library-wide sign of :func:`net_cf`, so there is no outgo-positive
``liability_cf`` companion to publish. Premiums fall at the **start of the month** on the
payment mode the contract carries, on the issue clock, and claims at the **end of the
month** in which they arise.

.. rubric:: What is not modelled, and why

As in :mod:`~.Term_JP_S`: 減額, クーリング・オフ, the 復活 arrears and a **partial**
acceleration under リビング・ニーズ特約 are out of scope **[std scope]** [S1][S7][S8]
[REG-R36]. A partial acceleration cannot arise inside the composite's
¥1,000,000-¥30,000,000 envelope; :func:`proj_len` refuses a living-needs point whose sum
assured exceeds ``ln_cap`` before anything is projected, where :mod:`~.Term_JP_S` raises
only when :func:`ln_amount` is first reached.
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
    :mod:`~.Term_JP_S`'s columns, checked as :mod:`~.Term_JP_SEC.Data` reads it, for a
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
    """The sex (M / F) of the insured, a rating factor of the premium scale [S2].

    A reporting cell (the Space docstring), :mod:`~.Term_JP_S`'s, which returns the column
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
    """x: the 契約年齢 (issue age), 満年齢 with fractions discarded [S1].

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.  Age
    *last* birthday, not age nearest birthday; ``mort_age_shift`` is the optional
    correction for reading a 保険年齢 table at it.  :func:`proj_len` refuses an issue age
    outside ``issue_age_min`` to ``issue_age_max``, 20 to 65 [S1][S2].  From
    ``Data.issue_age``, ``int`` of the column as :mod:`~.Term_JP_S` reads it.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def term_type():
    """``nen`` for a 年満了 更新型 contract, ``sai`` for a 歳満了 one [S1][S4][S7].

    A 年満了 contract renews automatically at attained-age rates to the ceiling; a 歳満了
    contract has one term, one premium and no repricing [S1].  A reporting cell (the Space
    docstring), :mod:`~.Term_JP_S`'s, which returns the column as read, refusing any other
    value: each projection cell branches on ``Data``'s decode of the same column instead,
    :func:`is_nen`.
    """
    v = model_point()["term_type"]
    if v not in ("nen", "sai"):
        raise ValueError("invalid term_type: expected nen or sai")
    return v


def is_nen():
    """Whether the term shape is 年満了, ``nen``, the renewable one, from ``Data.is_nen``.

    ``Data`` decodes the ``term_type`` column as :mod:`~.Term_JP_S`'s ``term_type() ==
    "nen"`` compares it, and refuses a shape other than ``nen`` and ``sai``.
    """
    return bool(data.is_nen()[idx])                                  # noqa: F821


def policy_term():
    """n: the 保険期間 in years — the *priced* term, not the projection horizon.

    Read from ``term_y`` on a 年満了 point and implied by ``expiry_age`` on a 歳満了 one
    [S1][S4], ``Data.policy_term`` reading each as :mod:`~.Term_JP_S` does.
    :func:`proj_len` refuses a 年満了 term other than the contract's 10 years,
    ``term_y_min`` to ``term_y_max``, and ``Data`` a 歳満了 expiry other than 60, 65, 70 or
    80.
    """
    return int(data.policy_term()[idx])                              # noqa: F821


def renew_ceiling():
    """w_r: the attained age at which renewal stops, 80 on the composite [S1][S2][S8].

    :func:`proj_len` refuses a 年満了 point whose ceiling is above ``renew_ceiling_max``,
    80, the last age the shipped mortality table carries a rate for.  From
    ``Data.renew_ceiling``.
    """
    return int(data.renew_ceiling()[idx])                            # noqa: F821


def sum_assured():
    """SA: the 保険金額, level for the whole term and unchanged through 更新.

    Paid on death **or** on a 別表3 高度障害 state, whichever becomes payable first;
    either terminates the contract and the other is then not paid [S1][S4][S8][S9][S12].
    From ``Data.sum_assured``.
    """
    return float(data.sum_assured()[idx])                            # noqa: F821


def premium_mode():
    """Monthly, semiannual or annual premium payment [S1].

    A semiannual or annual payer pays on the issue clock, in the policy months that are a
    whole number of payment periods from issue (:func:`prem_due_pp`), so a point valued
    between payments pays its next premium in the month its period next starts.  A
    reporting cell (the Space docstring), which returns the column as read, refusing any
    other value as :mod:`~.Term_JP_S`'s ``prem_mode_months`` refuses it: no projection
    cell reads it here, and :func:`prem_due_pp` reads ``Data``'s decode of the same column
    instead, :func:`prem_mode_months`.
    """
    v = model_point()["premium_mode"]
    if v not in ("monthly", "semiannual", "annual"):
        raise ValueError("invalid premium_mode")
    return v


def contract_boundary():
    """``ceiling`` or ``current_term``: how far the liability is projected.

    ``current_term`` truncates the projection at the end of the 保険期間 in force at the
    valuation date — on a point in force, the term under way then, not the first
    (:func:`end_mth`).  The ESR coefficients that would settle where the boundary falls
    were not retrieved [REG-R16], so the model does not rule.  A reporting cell (the Space
    docstring), :mod:`~.Term_JP_S`'s, which returns the column as read, refusing any other
    value: each projection cell branches on ``Data``'s decode of the same column instead,
    :func:`is_current_term`.
    """
    v = model_point()["contract_boundary"]
    if v not in ("ceiling", "current_term"):
        raise ValueError("invalid contract_boundary")
    return v


def is_current_term():
    """Whether the contract boundary is ``current_term``, from ``Data.is_current_term``.

    ``Data`` decodes the ``contract_boundary`` column as :mod:`~.Term_JP_S`'s
    ``contract_boundary() == "current_term"`` compares it, and refuses a boundary other
    than ``ceiling`` and ``current_term``.
    """
    return bool(data.is_current_term()[idx])                         # noqa: F821


def living_needs():
    """Whether the リビング・ニーズ特約 acceleration module is on; false in the base run.

    ``bool`` of ``Data.living_needs``, the column ``Data`` holds to 0 or 1: ``bool`` of a
    blank is True, which would switch the module on without a word.
    """
    return bool(data.living_needs()[idx])                            # noqa: F821


def wop():
    """Whether the 保険料の払込の免除 module is on; false in the base run [S1][S8].

    ``bool`` of ``Data.wop``, the column ``Data`` holds to 0 or 1.
    """
    return bool(data.wop()[idx])                                     # noqa: F821


def reinstatement():
    """Whether the 復活 module is on; false in the base run [S1].

    ``bool`` of ``Data.reinstatement``, the column ``Data`` holds to 0 or 1.  The pool is
    tracked either way (:func:`reinstate_rate_eff`), so a point in force carries its pool
    with the module off as well as on.
    """
    return bool(data.reinstatement()[idx])                           # noqa: F821


def horizon_ceiling():
    """N: policy years from entry to the renewal ceiling.

    ``renew_ceiling() - age_at_entry()`` on a 年満了 point, because the contract renews
    until it gets there [S1][S2][S8]; the term itself on a 歳満了 point, which never
    renews [S1].
    """
    if is_nen():
        return renew_ceiling() - age_at_entry()
    return policy_term()


def end_mth():
    """The policy month cover ends at: :mod:`~.Term_JP_S`'s frame from issue.

    ``12 N`` to the ceiling, or under ``current_term`` the end of the 保険期間 in force at
    the valuation date, ``12 min(N, k0 n)``, where ``k0`` is the term index then: 1 on a
    point issued at or after the valuation date, and on a point in force the term under way
    at ``duration_mth_init()``.  On a 歳満了 point both are its one term.  The last covered
    month is ``duration_mth(t) = end_mth() - 1``, and :func:`is_active` is false from
    ``end_mth()`` on.
    """
    if is_current_term():
        k0 = 1 + max(duration_mth_init(), 0) // 12 // policy_term()
        return 12 * min(horizon_ceiling(), k0 * policy_term())
    return 12 * horizon_ceiling()


def proj_len():
    """The number of months from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``: 600 for the anchor cell issued at ``t = 0``, 470
    for it in force 130 months, and the frame from issue plus ``k`` for a point issued
    ``k`` months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point alike, first, a Reference set to a value some point would read as
      another, by which a check would pass whatever its residual, or whose refusal could
      not be formed (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's
      pool*): a contract bound, ``issue_age_min``, ``issue_age_max``, ``term_y_min``,
      ``term_y_max`` or ``renew_ceiling_max``, which only refusals read, not a finite
      number, at NaN bounding nothing and at an infinity bounding nothing or its refusal's
      ``int()`` raising ``OverflowError`` in place of the message, or not a whole number,
      each before a message prints it as an int; ``mort_age_shift`` other than 0 or 1,
      which ``not`` would read as on; an infinity in ``mort_be_factor``,
      ``sel_lapse_lambda``, ``sel_lapse_ref``, ``decline_beta`` or ``comm_new_term_rate``,
      which the mortality cap, the loading's floor, the decline's cap or the commission's
      ``<= 0.0`` would read as certain death, as no loading or as off, where NaN in each
      fails a check on every point that reads it and moves no number on the others;
      ``roll_fwd_tol`` or ``cash_tol`` not finite, at which the checks would pass every
      residual or fail them all; and ``ln_cap``, ``ln_take_up``, ``wop_inc_rate``,
      ``wop_rec_rate``, ``reinstate_rate``, ``decline_base`` or ``decline_max`` not finite,
      on every point, where their ranges are refused below on the points that read them;
    * a point the contract does not issue: an issue age below ``issue_age_min``, 20, or
      above ``issue_age_max``, 65; and on a 年満了 point, a term other than the contract's
      10 years, below ``term_y_min`` or above ``term_y_max``, both 10, or a ceiling above
      ``renew_ceiling_max``, 80.  ``Data`` refuses a 歳満了 expiry the contract does not
      write, other than 60, 65, 70 or 80, as it refuses a code outside its set;
    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * a living-needs point whose sum assured exceeds ``ln_cap``, which the contract would
      accelerate in part, out of scope (:func:`ln_amount`); a living-needs 年満了 point
      under ``current_term``, whose projection ends at the end of a term the contract
      renews, so that :mod:`~.Term_JP_S`'s bar on the frame's last twelve months would bar
      a year of a renewable term, where the clause bars only the year before a
      non-renewable expiry [S1][S7][S8]; and a living-needs point while ``ln_take_up``, a
      share of the decrement, is outside 0 to 1, a domain chosen, a share's range: below
      0 the death claims would pass the sum assured, and past 1 the accelerations would
      pass the decrement;
    * a waiver point while ``wop_inc_rate`` or ``wop_rec_rate``, an annual rate, is outside
      0 to 1 or not a number: past 1 the monthly rate ``1 - (1 - r)^(1/12)`` has no real
      value, which :mod:`~.Term_JP_S` projects as a complex number, and below 0 it is real
      and negative, a domain chosen, a probability's range;
    * a reinstatement point while ``reinstate_rate`` is outside 0 to 1, likewise;
    * a 年満了 point while ``decline_base`` or ``decline_max``, a share of the survivors, is
      outside 0 to 1, a domain chosen, a share's range, or not a finite number: past 1 the
      decline would take more lives than are left and below 0 it would add lives, and
      ``decline_max`` is the cap's bound, written second, so a NaN there would be lost
      without a word, the cap reading as absent, and an infinity would cap nothing;
    * ``reinstate_window`` that is not a whole number of years, 0 or more: a domain
      chosen, the contract's window being whole years [S1], where a window of whole months,
      2.5 years, would project, and below 0 no pool could hold its lags.  It is a float,
      3.0 as shipped, as the compiled model holds it, so that 2.5 is refused as set in both
      engines, where an int Reference would hold it as 2;
    * a point in force whose pool in ``lapse_pool_sec.csv`` does not hold exactly one lag
      for each of its last ``min(reinstate_window_m(), duration_mth_init())`` months, lags
      1 to that: the window is a Reference of this Space, which ``Data`` cannot see.

    Every report reads this cell first, so no point outside them is projected, in modelx
    as compiled.  They are the contract the compiled model's caches are sized from
    (``spec_sec.py``): a cover of at most 60 years from issue, from ``issue_age_min``, 20,
    to the ceiling, ``renew_ceiling_max``, 80, or the latest 歳満了 expiry, 80, and
    ``Data.future_horizon_mth``, 120 months, so a frame of 840 months; terms of
    ``term_y_min``, 10 years, or more, so six of them; and attained ages to 80.  Raising
    ``renew_ceiling_max`` or the horizon, or lowering ``issue_age_min`` or ``term_y_min``,
    needs the spec's sizes raised and the model rebuilt, or a report runs past the caches
    in the compiled model alone, raising ``IndexError`` where modelx projects.  A point
    without a module reads none of its References, and projects whatever finite numbers
    they are, the first rule refusing the rest on every point.  A refusal prints a
    Reference as the compiled model holds it, a rate as a float and an age, a term or a
    count of years as an int, so that the message is the same in both.
    """
    # The References are held alike on every point, before any point's own rule: a value
    # one point would refuse, every point refuses (JPLIB-SEC-PLAN.md §4).
    if not issue_age_min - issue_age_min == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a finite number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max - issue_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a finite number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not term_y_min - term_y_min == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: term_y_min must be a finite number, not "
                         f"{float(term_y_min)}")                     # noqa: F821
    if not term_y_max - term_y_max == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: term_y_max must be a finite number, not "
                         f"{float(term_y_max)}")                     # noqa: F821
    if not renew_ceiling_max - renew_ceiling_max == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: renew_ceiling_max must be a finite "
                         f"number, not {float(renew_ceiling_max)}")  # noqa: F821
    if not issue_age_min % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a whole number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a whole number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not term_y_min % 1 == 0:                                      # noqa: F821
        raise ValueError(f"point_id {point_id()}: term_y_min must be a whole number, not "
                         f"{float(term_y_min)}")                     # noqa: F821
    if not term_y_max % 1 == 0:                                      # noqa: F821
        raise ValueError(f"point_id {point_id()}: term_y_max must be a whole number, not "
                         f"{float(term_y_max)}")                     # noqa: F821
    if not renew_ceiling_max % 1 == 0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: renew_ceiling_max must be a whole "
                         f"number, not {float(renew_ceiling_max)}")  # noqa: F821
    if not (mort_age_shift == 0.0 or mort_age_shift == 1.0):         # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_age_shift must be 0 or 1, not "
                         f"{float(mort_age_shift)}")                 # noqa: F821
    if (mort_be_factor - mort_be_factor != 0.0                       # noqa: F821
            and mort_be_factor == mort_be_factor):                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_be_factor must be a finite number "
                         f"or NaN, not {float(mort_be_factor)}")     # noqa: F821
    if (sel_lapse_lambda - sel_lapse_lambda != 0.0                   # noqa: F821
            and sel_lapse_lambda == sel_lapse_lambda):               # noqa: F821
        raise ValueError(f"point_id {point_id()}: sel_lapse_lambda must be a finite "
                         f"number or NaN, not {float(sel_lapse_lambda)}")  # noqa: F821
    if (sel_lapse_ref - sel_lapse_ref != 0.0                         # noqa: F821
            and sel_lapse_ref == sel_lapse_ref):                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: sel_lapse_ref must be a finite number "
                         f"or NaN, not {float(sel_lapse_ref)}")      # noqa: F821
    if (decline_beta - decline_beta != 0.0                           # noqa: F821
            and decline_beta == decline_beta):                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: decline_beta must be a finite number "
                         f"or NaN, not {float(decline_beta)}")       # noqa: F821
    if (comm_new_term_rate - comm_new_term_rate != 0.0              # noqa: F821
            and comm_new_term_rate == comm_new_term_rate):           # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_new_term_rate must be a finite "
                         f"number or NaN, not {float(comm_new_term_rate)}")  # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: roll_fwd_tol must be a finite number, "
                         f"not {float(roll_fwd_tol)}")               # noqa: F821
    if not cash_tol - cash_tol == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: cash_tol must be a finite number, not "
                         f"{float(cash_tol)}")                       # noqa: F821
    if not ln_cap - ln_cap == 0.0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: ln_cap must be a finite number, not "
                         f"{float(ln_cap)}")                         # noqa: F821
    if not ln_take_up - ln_take_up == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: ln_take_up must be a finite number, not "
                         f"{float(ln_take_up)}")                     # noqa: F821
    if not wop_inc_rate - wop_inc_rate == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: wop_inc_rate must be a finite number, "
                         f"not {float(wop_inc_rate)}")               # noqa: F821
    if not wop_rec_rate - wop_rec_rate == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: wop_rec_rate must be a finite number, "
                         f"not {float(wop_rec_rate)}")               # noqa: F821
    if not reinstate_rate - reinstate_rate == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: reinstate_rate must be a finite number, "
                         f"not {float(reinstate_rate)}")             # noqa: F821
    if not decline_base - decline_base == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: decline_base must be a finite number, "
                         f"not {float(decline_base)}")               # noqa: F821
    if not decline_max - decline_max == 0.0:                         # noqa: F821
        raise ValueError(f"point_id {point_id()}: decline_max must be a finite number, not "
                         f"{float(decline_max)}")                    # noqa: F821
    x = age_at_entry()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    if is_nen():
        if policy_term() < term_y_min:                               # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: the term, {policy_term()} years, is below "
                f"term_y_min, {int(term_y_min)}")                    # noqa: F821
        if policy_term() > term_y_max:                               # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: the term, {policy_term()} years, is above "
                f"term_y_max, {int(term_y_max)}")                    # noqa: F821
        if renew_ceiling() > renew_ceiling_max:                      # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: the renewal ceiling, attained age "
                f"{renew_ceiling()}, is above renew_ceiling_max, "
                f"{int(renew_ceiling_max)}")                         # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id()}: duration_mth {duration_mth_init()} is at or past the "
            f"end of cover, policy month {end_mth()}")
    if living_needs():
        if ln_cap_binds():
            raise ValueError(
                f"point_id {point_id()}: the sum assured, {sum_assured()}, exceeds ln_cap, "
                f"{float(ln_cap)}: a partial acceleration, which leaves a reduced "
                f"contract in force at a reduced premium, is out of scope")  # noqa: F821
        if is_nen() and is_current_term():
            raise ValueError(
                f"point_id {point_id()}: living needs on a nen point under current_term "
                f"would bar the last twelve months of a term the contract renews; the "
                f"clause bars only the year before a non-renewable expiry")
        if not (ln_take_up >= 0.0 and ln_take_up <= 1.0):            # noqa: F821
            raise ValueError(f"point_id {point_id()}: ln_take_up must be a number from 0 "
                             f"to 1, not {float(ln_take_up)}")       # noqa: F821
    if wop():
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
    if is_nen():
        if not (decline_base >= 0.0 and decline_base <= 1.0):        # noqa: F821
            raise ValueError(f"point_id {point_id()}: decline_base must be a number from "
                             f"0 to 1, not {float(decline_base)}")   # noqa: F821
        if not (decline_max >= 0.0 and decline_max <= 1.0):          # noqa: F821
            raise ValueError(f"point_id {point_id()}: decline_max must be a number from "
                             f"0 to 1, not {float(decline_max)}")    # noqa: F821
    if not (reinstate_window >= 0.0 and reinstate_window % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: reinstate_window must be a whole number "
                         f"of years, 0 or more, not {float(reinstate_window)}")  # noqa: F821
    lags = min(reinstate_window_m(), float(max(duration_mth_init(), 0)))
    held = data.lapse_pool_count()[idx]                              # noqa: F821
    last = data.lapse_pool_last()[idx]                               # noqa: F821
    if held != lags or last != lags:
        raise ValueError(
            f"point_id {point_id()}: lapse_pool_sec.csv holds {held} lags, its last "
            f"{last}, where a point in force {max(duration_mth_init(), 0)} months holds "
            f"one for each of its last {lags:.0f}, min(reinstate_window_m(), "
            f"duration_mth), lags 1 to {lags:.0f}")
    return n


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, before any
    month-0 event; any other point counts the policies it issues.  Either way the count
    enters the projection once: as :func:`pols_if_init` for the first, as
    :func:`pols_new_biz` in the issue month for the second.  It is the one weight on every
    flow from the policies in force: every other opening-state column is a premium or a
    share, but for the 復活 pool's lives, :func:`lapse_pool_init`, counted as it counts the
    policies.  From ``Data.policy_count``.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 130 for the anchor cell in force in its
    second term, 0 for a point issued at the valuation date, and -13 for one to be issued
    13 months after it, which ``Data`` admits up to ``future_horizon_mth`` months ahead.
    It is read as ``basiclife.BasicTerm_SE`` reads it, and is the one fact the policy clock
    takes from the model point.  Its element of ``Data.duration_mth``.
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
    ``k`` months later.  It is the base of every recursion: the count, the waived share
    and the premium-level residual open there, from the opening state, and none reads a
    month before it.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover: issued, and not yet expired.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from the month cover has
    ended, ``t = proj_len()``.  Outside cover every flow is zero, and no count cell
    evaluates a rate there: no table is read at a policy year, an attained age or a term
    the policy does not have.
    """
    return 0 <= duration_mth(t) < end_mth()


def duration(t):
    """The number of **completed** policy years at the start of month t,
    ``duration_mth(t) // 12``.

    The bridge between the policy clock and every contractual schedule in the product,
    all of which are quoted in years: the 保険期間 ``n``, the renewal ceiling, the
    ``policy_year`` column of ``lapse_table.csv`` and the attained age the mortality table
    is read at.  Negative before issue.
    """
    return duration_mth(t) // 12


def policy_year(t):
    """y(t): the contractual policy year containing month t, ``1 + duration(t)``.

    The **1-based** label, and the key into ``lapse_table.csv``, whose ``policy_year``
    column is 1-based for the same reason.  It is 0 or less before issue, where nothing
    reads a table by it.
    """
    return 1 + duration(t)


def age(t):
    """x + duration(t): the attained age (満年齢) at the start of month t.

    Steps once a policy anniversary, on the policy clock, as the table is graduated by
    整数年齢.
    """
    return age_at_entry() + duration(t)


def term_index(t):
    """k: the term index — 1 in the original 保険期間, 2 after the first 更新, and so on.

    ``1 + floor(duration(t) / n)`` on a 年満了 point; 1 on a 歳満了 one, which never
    renews [S1].  ``k`` is a contractual, **1-based** label on the policy clock, so a point
    in force in its second term is in term 2 at ``t = 0``.  0 outside cover, where the
    policy has no term.
    """
    if not is_active(t):
        return 0
    if not is_nen():
        return 1
    return 1 + duration(t) // policy_term()


def term_months():
    """12 n: the length of a full 保険期間 in policy months.

    A 保険期間 *ends* in the month where ``(duration_mth(t) + 1) % term_months() == 0``,
    and that is the only month :func:`decline_rate` can be non-zero in; a term *starts*
    where ``duration_mth(t) % term_months() == 0``.
    """
    return 12 * policy_term()


def term_start_age(k):
    """x_k: the attained age at which term k starts, ``x + (k - 1) n``."""
    if not is_nen():
        return age_at_entry()
    return age_at_entry() + (k - 1) * policy_term()


def term_len(k):
    """m_k: the length of term k in years, ``min(n, w_r - x_k)``.

    Truncation at the ceiling shortens the **term**, not the horizon: a renewal that
    would carry the policy past attained age 80 renews as an 80歳満了 term instead
    [S1][S2][S8].
    """
    if not is_nen():
        return policy_term()
    return min(policy_term(), renew_ceiling() - term_start_age(k))


def omega_age():
    """The highest attained age the shipped mortality table carries.

    ``Data.mort_age_last()``, which checks the table first and holds every sex to the same
    ages, so that it is :mod:`~.Term_JP_S`'s highest age of the point's sex.  Used only to
    keep the optional age-basis shift from reading past the end of the table.
    """
    return int(data.mort_age_last())                                 # noqa: F821


def mort_rate_at_age(x):
    """The **table** mortality rate at attained age x, unadjusted.

    A **[std]** proxy for 生保標準生命表2018（死亡保険用）[REG-R18][R4], with its valuation
    margin still in it and 高度障害 included [REG-R20].  The one cell that reads
    ``Data.mort_table_array`` for the point's sex at an age the projection reaches, at its
    row :func:`sex_code` and the age less the table's first, the array's index.
    ``Data.mort_age_first`` and ``Data.mort_age_last`` check the table first, and an age
    outside them is refused, naming the point and the age, where :mod:`~.Term_JP_S`'s
    lookup raised ``KeyError``, rather than reading past the array or, below the first
    age, at a negative index, which reads from its end.
    """
    first = data.mort_age_first()                                    # noqa: F821
    if x < first or x > data.mort_age_last():                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {x}")
    return float(data.mort_table_array()[sex_code(), x - first])     # noqa: F821


def mort_table_mean(x, m):
    """qbar(x, m): the mean **table** rate over ages x .. x + m - 1.

    The shape parameter of the **[std]** premium extension, built on the table rate
    rather than on :func:`mort_rate`: a premium scale is not a best-estimate quantity.
    :mod:`~.Term_JP_S` sums the rates with Python's ``sum``, which compensates from Python
    3.12, Neumaier's improvement of Kahan's summation; here the loop is written out, the
    error of each addition carried and added back at the end where it is a finite number
    other than zero, ``abs(c) <= 1.7976931348623157e308``, the largest double, so the sum
    is ``sum``'s, bit for bit, and compiled it is C on doubles, added in the order written.
    A plain sum would part from it on many terms, and the mean feeds a premium rounded to
    the yen.  A term of no years divides by zero, which raises Python's own
    ``ZeroDivisionError`` in both engines, as :mod:`~.Term_JP_S` raises it.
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
    """qbar(x_a, m_a): the mean **table** rate over the ages of the anchor cell's term.

    The divisor of the **[std]** premium extension, ``r(sex, x, m) = r_anchor qbar(x, m) /
    qbar(x_a, m_a)``: the anchor of the point's sex, ``Data.prem_anchor_issue_age`` and
    ``Data.prem_anchor_term_y``, from the premium table.  :mod:`~.Term_JP_S`'s
    ``mort_table_mean`` at the anchor's keys, summed as :func:`mort_table_mean` sums, the
    same rates in the same order, so it is the same float; but read from
    ``Data.mort_table_array`` directly, at each age less the table's first, the age checked
    against the table's ages on both sides, and not through :func:`mort_rate_at_age`, whose
    cache the compiled model sizes for the ages a policy reaches: the anchor's are the
    premium table's, which no rule of the contract bounds.  An age outside the mortality
    table is refused as :func:`mort_rate_at_age` refuses it, naming the point and the age,
    and a term of no years divides by zero, as in :mod:`~.Term_JP_S`.
    """
    s = sex_code()
    x = data.prem_anchor_issue_age()[s]                              # noqa: F821
    m = data.prem_anchor_term_y()[s]                                 # noqa: F821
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
    if m == 0:
        raise ZeroDivisionError("float division by zero")
    return total / float(m)


def mort_rate_base(t):
    """The table rate at the attained age of month t, before the margin removal.

    An **annual** rate, read at ``age(t)``, optionally shifted to ``sqrt(q_x q_(x+1))``
    when ``mort_age_shift`` is 1, the correction for reading a 保険年齢 table [REG-R20] at
    満年齢 [S1]; :func:`proj_len` refuses a flag other than 0 or 1, which ``not`` would
    read as on.  0 outside cover, where ``age(t)`` is not an age the policy reaches in
    force.
    """
    if not is_active(t):
        return 0.0
    q = mort_rate_at_age(age(t))
    if not mort_age_shift:                                           # noqa: F821
        return q
    return (q * mort_rate_at_age(min(age(t) + 1, omega_age()))) ** 0.5


def cohort_frac_init():
    """l at the valuation instant: the share of the issued cohort still in force.

    :mod:`~.Term_JP_S`'s count entering the month a point is valued at, on its one policy
    issued, which its selective lapsation compares with ``sel_lapse_ref``: what a point in
    force carries so that the loading reads the proportion of the *original* block that has
    left, not of the block in force at the valuation date.  1 on a point not yet in force,
    which ``Data`` requires.  From ``Data.cohort_frac_init``.
    """
    return float(data.cohort_frac_init()[idx])                       # noqa: F821


def cohort_frac(t):
    """The share of the issued cohort in force at the start of month t: l(t) per policy
    issued.

    :mod:`~.Term_JP_S`'s count ``l(t)`` on its one policy issued, which its selective
    lapsation reads, here a chain of its own that holds no count: at :func:`t_entry` it is
    :func:`cohort_frac_init`, the share in force at the valuation date, 1 on a point issued
    at or after it; then the notes' roll-forward, ``l(t+1) = l(t)(1 - q_m)(1 - w_m)(1 - d)``
    plus the month's reinstatements out of the pool, ``rho_m`` times
    :func:`cohort_pool_frac`, the pool per policy issued: :mod:`~.Term_JP_S`'s own products
    in its own order, so that on a point issued at the valuation date it is
    :mod:`~.Term_JP_S`'s ``pols_if`` to the last bit.  Held so, and not as the count over
    ``policy_count()``, the share is the same floats whatever the count, so that a count
    scaled moves no per-policy value, the mortality it loads among them, and a point that
    counts no policy loads its mortality as one that counts one.  One cell a month, as the
    count's chain is.  0 before :func:`t_entry` and after ``proj_len()``.
    """
    if t < t_entry() or duration_mth(t) > end_mth():
        return 0.0
    if t == t_entry():
        return cohort_frac_init()
    return (cohort_frac(t - 1) * (1.0 - mort_rate_mth(t - 1))
            * (1.0 - lapse_rate_mth(t - 1)) * (1.0 - decline_rate(t - 1))
            + cohort_pool_frac(t - 1) * reinstate_rate_mth())


def cohort_pool_frac(t):
    """The 復活 pool per policy issued at the start of month t: lap(t) per policy issued.

    :func:`pols_lapse_pool`'s sum on :func:`cohort_frac` rather than on the count: the
    opening pool's vintages per policy issued, :func:`lapse_pool_frac_init`, read as they
    are, with no product with a count and no division, so that a point counting no policy
    in force at the valuation date returns its lapses to the share as to the count, carried
    on at ``(1 - rho_m)^t``; then the lapses of each month on the books still in
    the window, ``l(s)(1 - q_m(s)) w_m(s)``, :mod:`~.Term_JP_S`'s ``pols_lapse`` in its own
    order, carried on at ``(1 - rho_m)^(t - 1 - s)``.  The second sum is
    :mod:`~.Term_JP_S`'s ``sum`` over its vintages, written out as :func:`mort_table_mean`
    writes it, compensated, so that it is ``sum``'s float; the opening pool's vintages are
    added in a plain loop first, and the frame's sum after them.  It holds no count, and is
    what :func:`cohort_frac` takes its reinstatements from.  0 before :func:`t_entry` and
    after ``proj_len()``.  Its loops' bounds are counted to the window, a float, as
    :func:`pols_lapse_pool`'s are.
    """
    if t < t_entry() or duration_mth(t) > end_mth():
        return 0.0
    rho = reinstate_rate_mth()
    w = reinstate_window_m()
    top = 0
    while top < max(duration_mth_init(), 0) and top < w - t:
        top = top + 1
    held = 0.0
    for k in range(top, 0, -1):
        held = held + lapse_pool_frac_init(k) * (1.0 - rho) ** t
    start = t
    while start > t_entry() and t - start < w:
        start = start - 1
    total = 0.0
    c = 0.0
    for s in range(start, t):
        x = (cohort_frac(s) * (1.0 - mort_rate_mth(s)) * lapse_rate_mth(s)
             * (1.0 - rho) ** (t - 1 - s))
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return held + total


def sel_lapse_factor(t):
    """The selective-lapsation loading on mortality in month t **[std]**.

    ``1 + lambda max(0, 1 - l(t)/l_ref)``, with ``l(t)`` the share of the issued cohort in
    force, :func:`cohort_frac`, and ``l_ref = sel_lapse_ref = 1.0`` **[std]** the cohort
    at issue, so the loading is driven by the proportion of the *original* block that has
    left, on a point in force as on one issued now.  Off in the base run
    (``sel_lapse_lambda = 0``), where it returns 1 in every month.  The ``max`` is written
    value first, ``max(1 - l/l_ref, 0.0)``, so that a NaN stays NaN, where
    :mod:`~.Term_JP_S`'s ``max(0.0, ...)`` would read it as 0; the value is a float, and
    ``1 - l/l_ref`` is never ``-0.0``, so the order changes no number.  A ``sel_lapse_ref``
    of 0 divides by zero, which raises Python's own ``ZeroDivisionError``, checked before
    the division, so that the compiled model raises it with Python's words too.
    """
    share = cohort_frac(t)
    if sel_lapse_ref == 0.0:                                         # noqa: F821
        raise ZeroDivisionError("float division by zero")
    return 1.0 + sel_lapse_lambda * max(                             # noqa: F821
        1.0 - share / sel_lapse_ref, 0.0)                            # noqa: F821


def mort_rate(t):
    """q(t): the **annual** best-estimate death-and-高度障害 rate in month t.

    ``mort_be_factor`` times the table rate, then the selective-lapsation loading, capped
    at 1 with the bound second, ``min(q, 1.0)``, so that a missing input, a NaN, stays NaN
    where ``min(1.0, q)`` would read it as certain death: :mod:`~.Term_JP_S`'s cap, and no
    departure.  :func:`mort_rate_mth` is the decrement actually applied to the month.
    ``mort_be_factor = 0.80`` **[std]** is the model's largest single lever.
    """
    return min(mort_be_factor * mort_rate_base(t)                    # noqa: F821
               * sel_lapse_factor(t), 1.0)


def mort_rate_mth(t):
    """q_m(t): the monthly death-and-高度障害 decrement, ``1 - (1 - q(t))^(1/12)`` **[std]**.

    The **effective** convention: twelve months of it compound back to exactly the annual
    rate.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def lapse_rate(t):
    """w(t): the **annual** ordinary lapse rate of the policy year containing month t
    **[std]**.

    From ``lapse_table.csv``, keyed by the **contractual, 1-based** policy year and so read
    at :func:`policy_year` on the policy clock; policy years beyond the table take its last
    row, ``Data.lapse_last_year``, which checks the table first.  0 outside cover, where
    the month has no policy year: before issue :func:`policy_year` is 0 or less, where
    :mod:`~.Term_JP_S`'s lookup raised ``KeyError``.  Inside it, this is the one cell that
    reads ``Data.lapse_table_array``, indexed by the policy year, which is 1 or more in
    cover and at most the table's last, since every later year is read at it: so both ends
    of the table hold the key, and no read meets the array's padding at index 0.  A lapse
    pays nothing [S1][S4][S8].
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table_array()[y])                        # noqa: F821


def lapse_rate_mth(t):
    """w_m(t): the monthly ordinary lapse rate, ``1 - (1 - w(t))^(1/12)`` **[std]**.

    The same effective convention as :func:`mort_rate_mth`.  ``Data`` holds the table's
    rates to 0 to 1, a probability's range: past 1 this has no real value, and below 0 it
    is negative.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def decline_rate(t):
    """d(t): the renewal-decline rate — non-zero **only** in a boundary month **[std]**.

    A proportion of survivors leave at each 更新 rather than accept the repriced contract.
    It is a one-off proportion of the survivors of the month the 保険期間 ends, not a rate
    per unit time, and is never converted to a monthly rate.  Non-zero where a 保険期間
    ends, ``(duration_mth(t) + 1) mod 12n = 0`` on the policy clock; zero on a 歳満了
    point, which never renews [S1], in the last covered month, ``duration_mth(t) =
    end_mth() - 1``, where the cover ends rather than renewing, and outside cover.

    The optional elasticity ``d = min(d_0 (P_a(k+1)/P_a(k))^beta, d_max)`` responds to the
    premium jump; ``decline_beta = 0`` in the base run gives the flat 15%.  On a point in
    force, the jump at the end of the term under way divides the renewed premium, at
    today's scale, by the premium of the term under way, :func:`premium_mth_pp_init`.  The
    cap is :mod:`~.Term_JP_S`'s, with its bound second, so a NaN jump stays NaN; a NaN
    bound it would lose, ``min(x, nan)`` being ``x``, so :func:`proj_len` refuses a
    ``decline_max`` that is not a finite number from 0 to 1 on every 年満了 point, before
    this is read; 0 to 1 is a domain chosen, a share's range, and so is ``decline_base``'s.

    A premium of 0 at today's scale, which a premium table with no policy fee can give,
    divides by zero: that raises Python's own ``ZeroDivisionError``, checked before the
    division, so that the compiled model raises it with Python's words too.  And
    ``jump^beta`` passes the largest float only where ``decline_beta`` is far outside the
    product, at a jump of 2, above about 1,000.  Python's float power raises
    ``OverflowError`` past the largest float, where C's ``pow`` gives an infinity, so where
    the power is infinite from a finite base and a finite power the cell calls Python's
    own, which raises the platform's message in the compiled model as in modelx
    (USLIB-SEC-PLAN.md, *Record -- M22*); modelx never reaches the call, its own power
    raising first.
    """
    if not is_nen() or not is_active(t):
        return 0.0
    if ((duration_mth(t) + 1) % term_months() != 0
            or duration_mth(t) >= end_mth() - 1):
        return 0.0
    after = prem_pp(t + 1)
    before = prem_pp(t)
    if before == 0.0:
        raise ZeroDivisionError("float division by zero")
    jump = after / before
    grown = jump ** decline_beta                                     # noqa: F821
    if (grown - grown != 0.0 and jump - jump == 0.0
            and decline_beta - decline_beta == 0.0):                 # noqa: F821
        raise float.__pow__(jump, decline_beta)                      # noqa: F821
    return min(decline_base * grown, decline_max)                    # noqa: F821


def policy_fee_m():
    """f: the flat monthly element inside the premium, ¥248 [S2].

    A **premium** component, not an expense recovery.  Read from the ``is_anchor`` row of
    the matching sex, ``Data.prem_anchor_fee``, which checks the premium table first.
    """
    return float(data.prem_anchor_fee()[sex_code()])                 # noqa: F821


def prem_rate_m_k(k):
    """r(sex, x_k, m_k): the marginal monthly rate per ¥5,000,000 of cover of term k.

    At today's scale: the published cell where one exists [S2], and otherwise the
    **[std]** extension off the ``is_anchor`` row of the matching sex,
    ``r(sex, x, m) = r_anchor * qbar(x, m) / qbar(x_a, m_a)``.  :mod:`~.Term_JP_S`'s
    ``prem_rate_m`` keyed by the term rather than the month, so that a term can be priced
    without a month passed as ``t``.  The published cells are ``Data``'s row by row, a
    sex, an issue age, a term and a rate, and the term's is the one whose three keys are
    the point's sex, :func:`term_start_age` and :func:`term_len`, as :mod:`~.Term_JP_S`'s
    lookup matches them; ``Data.prem_cell_count``, which the loop reads first, checks the
    table before a cell of it is read.  :func:`mort_table_mean_anchor`, the extension's
    divisor, at 0 raises Python's own ``ZeroDivisionError``, checked before the division.
    """
    s = sex_code()
    x_k = term_start_age(k)
    m_k = term_len(k)
    for i in range(data.prem_cell_count()):                          # noqa: F821
        if (data.prem_cell_sex()[i] == s                             # noqa: F821
                and data.prem_cell_issue_age()[i] == x_k             # noqa: F821
                and data.prem_cell_term_y()[i] == m_k):              # noqa: F821
            return float(data.prem_cell_rate()[i])                   # noqa: F821
    rate = float(data.prem_anchor_rate()[s]) * mort_table_mean(x_k, m_k)  # noqa: F821
    anchor = mort_table_mean_anchor()
    if anchor == 0.0:
        raise ZeroDivisionError("float division by zero")
    return rate / anchor


def prem_rate_m(t):
    """r(sex, x_k, m_k): the marginal monthly rate per ¥5,000,000 of cover in month t.

    :func:`prem_rate_m_k` of the term under way, at today's scale, as
    :mod:`~.Term_JP_S` reads it; 0 outside cover, where the policy has no term (on the
    ceiling, :mod:`~.Term_JP_S`'s ``prem_rate_m(proj_len())`` divides by zero).  In the
    months of the term under way at the valuation date that began before it, the premium
    the point pays is the column's, :func:`premium_mth_pp_init`, and this is the rate
    today's scale gives that term, which no formula reads there.
    """
    if not is_active(t):
        return 0.0
    return prem_rate_m_k(term_index(t))


def premium_mth_pp_k(k):
    """P_m(k): the monthly premium per policy of term k at today's scale, in whole yen.

    ``f + r(sex, x_k, m_k) SA / 5,000,000``, rounded half up to the yen [S2][S9][S10]:
    :mod:`~.Term_JP_S`'s ``premium_mth_pp`` keyed by the term.  Every term that starts
    from the valuation date on is priced at it, the first term of a point issued then
    among them, which :func:`comm_init_pp` reads.

    No Python call kept but this one: the rounding is :mod:`~.Term_JP_S`'s ``int`` of a
    float, which compiled is a Python int converted back to a C double, the one call into
    Python a projection cell makes outside its refusals (``model-sec.md``, *No Python call
    kept*).  It is exact at every finite value, raises as modelx raises at an infinity, and
    runs once a term, the cell being cached by ``k``.
    """
    return float(int(policy_fee_m()
                     + prem_rate_m_k(k) * sum_assured() / 5000000.0 + 0.5))


def premium_mth_pp_init():
    """P_m at the valuation instant: the monthly premium of the 保険期間 under way.

    History, in whole yen: fixed when that term began, at the scale then in force — at
    issue for the first term and for every 歳満了 point, at the 更新 for a renewed term —
    and rate cards are repriced, so it is read from the model point, never recomputed from
    today's ``prem_rate_table.csv`` and ``mort_table.csv`` as :mod:`~.Term_JP_S` would.  It
    takes DIA's frozen-weight shape: ``Data`` holds it present exactly where it is read,
    on a point in force whose term under way began before the valuation month
    (:func:`premium_held`), and blank on every other point, whose term under way, if any,
    starts at the valuation date or later and is priced at today's scale.  A blank is 0.0
    here, ``Data.premium_mth_pp_init``'s, beside the flag ``Data.has_premium_mth_pp_init``
    that :func:`premium_held` reads, so that no NaN reaches a formula and the 0.0 is never
    read.  ``Data`` holds it above 0, since every premium holds the ¥248 policy fee [S2],
    and the decline at the end of the term divides by it (:func:`decline_rate`).
    """
    return float(data.premium_mth_pp_init()[idx])                    # noqa: F821


def premium_held(t):
    """Whether month t's premium is :func:`premium_mth_pp_init`, the column's.

    True in the months of the 保険期間 under way at the valuation date, where that term
    began before the valuation month: on a point carrying the premium, which
    ``Data.has_premium_mth_pp_init`` flags and ``Data`` holds exactly where
    ``duration_mth_init() > 0`` and ``duration_mth_init() % term_months() != 0``, not
    valued in a term's first month, and in a month of that term, ``term_index(t) ==
    term_index(0)``.  False on a point issued at or after the valuation date, in a term's
    first month, which is month 0's 更新 at today's scale, in every later term, and outside
    cover.
    """
    if not data.has_premium_mth_pp_init()[idx]:                      # noqa: F821
        return False
    return bool(term_index(t) == term_index(0))


def premium_mth_pp(t):
    """P_m: the monthly premium per policy in month t, in whole yen.

    The premium of the 保険期間 under way: :func:`premium_mth_pp_init`, history, in the
    months of the term under way at the valuation date that began before it
    (:func:`premium_held`), and otherwise :func:`premium_mth_pp_k` of the month's term, at
    today's scale.  Level within a 保険期間 and recomputed at each 更新 on attained age
    [S1][S4][S8][S12].  0 outside cover.  On the anchor cell issued at the valuation date
    this reproduces the published ¥974: ``248 + 2 x 363``.
    """
    if not is_active(t):
        return 0.0
    if premium_held(t):
        return premium_mth_pp_init()
    return premium_mth_pp_k(term_index(t))


def prem_mode_months():
    """The number of months between premium payments: 1, 6 or 12 [S1].

    月払 pays every month, 半年払 every sixth and 年払 every twelfth, on the issue clock.
    Mode discounts are insurer-set and unpublished [S1][S7][S9][S14], so a 年払 policy pays
    ``12 P_m`` once rather than a discounted annual premium **[std]**.  ``Data`` decodes
    it from the ``premium_mode`` column, as :mod:`~.Term_JP_S` reads the text, refusing any
    other mode: ``Data.prem_mode_months``.
    """
    return int(data.prem_mode_months()[idx])                         # noqa: F821


def prem_due_pp(t):
    """The premium falling due per paying policy at the start of month t.

    ``P_m`` every month on 月払; ``prem_mode_months()`` months' premium in the policy
    months that are a whole number of payment periods from issue,
    ``duration_mth(t) % prem_mode_months() == 0``, and nothing in between on 半年払 and
    年払: the payment clock runs from **issue**, as in :mod:`~.Term_JP_S`, so a point
    valued between payments pays its next premium where its period next starts.  Zero
    outside cover.
    """
    if not is_active(t):
        return 0.0
    p = prem_mode_months()
    return premium_mth_pp(t) * p if duration_mth(t) % p == 0 else 0.0


def prem_pp(t):
    """P_a: the annualized gross premium per policy in month t, ``12 P_m``.

    **Not a cash flow on this grid** — :func:`prem_due_pp` is — but the pricing quantity
    the contract is repriced on and the base the commission scale is quoted against.
    """
    return 12.0 * premium_mth_pp(t)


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

    ``pols_if_at(t, BEF_DECR)``: the count carried in from month t - 1, plus month t's new
    business, before month t's decrements.  On a point issued at ``t = 0`` that is exactly
    :mod:`~.Term_JP_S`'s ``pols_if``.  It is continuous across a renewal boundary.  At
    ``t = proj_len()`` it is the survivors whose cover expires at the end of the frame, as
    :mod:`~.Term_JP_S`'s is; 0 before issue and after that.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t.

    ``BEF_NB``
        The count carried in from month t - 1, before month t's new business: the
        survivors of month t - 1's deaths, lapses and declines, out of month t - 1's
        ``BEF_DECR`` count, plus month t - 1's 復活 reinstatements, as
        :mod:`~.Term_JP_S`'s ``pols_if`` adds them.  At :func:`t_entry`, the first month
        on the books, it is :func:`pols_if_init` (0 for a point issued at or after the
        valuation date), and the recursion reads no earlier month.  It runs to ``t =
        proj_len()``, where it is the survivors whose cover expires, and is 0 before
        ``t_entry()`` and after ``proj_len()``.

    ``BEF_DECR``
        ``BEF_NB`` plus :func:`pols_new_biz`: l(t), the count that weights month t, which
        :func:`pols_if` returns.

    ``BEF_LAPSE``
        after deaths, before ordinary lapse.

    ``BEF_DECLINE``
        after ordinary lapse, before the renewal decline.

    ``AFT_DECR``
        after all three decrements — the end-of-month state, before any 復活
        reinstatement is added back.

    These are int References, 0 to 4, named as :mod:`~.Term_JP_S`'s strings (the Space
    docstring's *Codes*).  The last three are 0 outside cover, before any rate is read.
    ``BEF_NB`` forms month t - 1's ``BEF_DECR`` count itself, as ``BEF_NB`` plus
    :func:`pols_new_biz` at t - 1, and takes it through the three decrements in one
    product, in :mod:`~.Term_JP_S`'s order, rather than calling for them: the same products
    in the same order, so the same numbers, and the chain of calls from month t back to
    :func:`t_entry` is one cell a month, where :mod:`~.Term_JP_S`'s ``pols_if`` chain runs
    four: a compiled model runs that chain on the C stack.  Any other timing raises.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if t < t_entry() or duration_mth(t) > end_mth():
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return ((pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1))      # noqa: F821
                * (1.0 - mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1))
                * (1.0 - decline_rate(t - 1)) + pols_reinstate(t - 1))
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
        return pols_if_at(t, BEF_DECLINE) * (1.0 - decline_rate(t))    # noqa: F821
    raise ValueError("invalid timing")


def pols_death(t):
    """D(t) = l(t) q_m(t): expected death and 高度障害 claims in month t.

    One decrement covering both [REG-R20][S1][S8].  Zero outside cover, before any rate is
    read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, BEF_DECR) * mort_rate_mth(t)                  # noqa: F821


def pols_lapse(t):
    """Ordinary lapses at the end of month t, from the survivors of mortality.

    Pays nothing; with or without the 復活 module these lives flow into
    :func:`pols_lapse_pool`.  Zero outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, BEF_LAPSE) * lapse_rate_mth(t)                # noqa: F821


def pols_decline(t):
    """Renewal declines at the end of a boundary month, after ordinary lapse.

    Zero in every month that is not the last month of a 保険期間, on a 歳満了 point and
    outside cover.  Nothing is paid.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, BEF_DECLINE) * decline_rate(t)                # noqa: F821


def reinstate_rate_eff():
    """rho: the 復活 reinstatement rate actually applied — zero unless the module is on.

    With the module off the pool still tracks the lapsed-but-reinstatable population, and
    nothing is reinstated out of it.  ``float`` of the Reference, as the compiled model
    holds it, so that a rate written as an int is the same float in both.
    """
    return float(reinstate_rate) if reinstatement() else 0.0         # noqa: F821


def reinstate_window_m():
    """W: the 復活 window in policy **months**, ``12 reinstate_window``, a float.

    Three years [S1], 36.0 months.  It is also the number of lags a point in force carries
    in ``lapse_pool_sec.csv``, up to its months in force, which :func:`proj_len` checks.
    The Reference is a float, 3.0, as the compiled model holds it, and :func:`proj_len`
    refuses a window that is not a whole number of years, so this is a whole number of
    months held as a float.  No cell converts it: each compares a count of months with it,
    ``t - s < W``, and counts a loop's bound up to it, where ``int`` of a double would be a
    call into Python in the compiled model (``model-sec.md``, *No Python call kept*).
    """
    return 12.0 * reinstate_window                                   # noqa: F821


def lapse_pool_init(lag):
    """Pool vintage ``lag`` at the valuation instant: the lives of the lapses of the
    policy month ``lag`` months before the valuation date still in the 復活 window, counted
    as the policies are.

    :mod:`~.Term_JP_S`'s pool at the start of the month a point is valued at holds each
    month's lapses, ``L``, less the reinstatements made out of them since, at the rates of
    those months: vintage ``k`` holds ``L(d - k)(1 - rho_m)^(k - 1)``, for ``k`` from 1 to
    ``min(W, d)``, ``d`` the months in force.  Measured at the instant, not at incidence,
    so that a reinstatement rate changed at the valuation date reaches back over no month
    already run.  History, read from the companion ``lapse_pool_sec.csv``, keyed
    ``(point_id, lag)``, carried on every point in force with the module on or off, since
    :mod:`~.Term_JP_S` tracks the pool either way: its column ``lapse_pool_init``, lives
    counted as ``policy_count`` counts the policies, which :func:`pols_lapse_pool` and
    :func:`pols_lapse_expire` read with no factor.  Beside it,
    :func:`lapse_pool_frac_init` carries the same lives per policy issued, for the
    cohort's share.  Neither is a ratio to the count in force, so a point that counts no
    policy in force at the valuation instant, every policy having died, lapsed or
    declined, still carries the lapses it may yet take back, and they come back into its
    count (JPLIB-SEC-PLAN.md §4, *Settled by Term's E step*).

    ``Data.lapse_pool_init`` at this point and lag, after :func:`proj_len`, which refuses a
    point whose pool does not hold exactly the lags it reads, naming it.  Then a lag below
    1 or past the point's last, ``Data.lapse_pool_last``, is refused, naming the point and
    the lag, where stage ``E``'s ``.loc`` raised pandas' ``KeyError``, so that no read
    meets ``Data``'s padding.  The parameter is ``lag``, not the term index ``k``, so that
    the compiled model sizes its cache by the months a lag can run to, below the months of
    cover, apart from the terms'.
    """
    proj_len()
    if lag < 1 or lag > data.lapse_pool_last()[idx]:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_pool_sec.csv holds no lag {lag}")
    return float(data.lapse_pool_init()[idx, lag])                   # noqa: F821


def lapse_pool_frac_init(lag):
    """Pool vintage ``lag`` at the valuation instant per policy issued: the lives of the
    lapses of the policy month ``lag`` months before the valuation date still in the 復活
    window, as a share of the issued cohort.

    :func:`lapse_pool_init`'s lives measured as :func:`cohort_frac_init` measures the
    policies in force, per policy issued, read from the companion's column
    ``lapse_pool_frac_init``; :func:`cohort_pool_frac` reads it, with no factor, so that
    the cohort's share takes back the lapses its count takes back, whatever the count and
    at a count of 0.  It holds no count: scaling the policies leaves it alone.

    ``Data.lapse_pool_frac_init`` at this point and lag, an array of the shape of
    ``Data.lapse_pool_init``'s, after :func:`proj_len`, and refusing a lag the point does
    not hold, as :func:`lapse_pool_init` reads and refuses.
    """
    proj_len()
    if lag < 1 or lag > data.lapse_pool_last()[idx]:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_pool_sec.csv holds no lag {lag}")
    return float(data.lapse_pool_frac_init()[idx, lag])              # noqa: F821


def pols_lapse_pool(t):
    """lap(t): lapsed lives still inside the three-year 復活 window at the start of month t.

    A **stock**, where :func:`pols_lapse` is the flow into it, tracked by vintage because
    the window runs from each life's own 失効::

        lap(t) = sum over vintages s in the window of pols_lapse(s) (1 - rho_m)^(t - 1 - s)

    with ``W = reinstate_window_m() = 36`` months [S1].  The vintages are of two kinds.
    Those that lapsed before the valuation date are the opening pool: vintage ``k``,
    :func:`lapse_pool_init`, the lives themselves, read with no factor, so that a point
    counting no policy in force at the valuation date keeps its pool, carried on at
    ``(1 - rho_m)^t``, while it is in the window, ``k <= W - t``, added first, oldest
    first, in a plain loop.  Those of the months on the books from :func:`t_entry`, ``s``
    from ``max(t_entry(), t - W)`` to ``t - 1``, are :mod:`~.Term_JP_S`'s sum, oldest
    first, written out as :func:`mort_table_mean` writes it, compensated, so that it is
    ``sum``'s float, and added after.  So on a point issued at or after the valuation date,
    which has no opening pool, this is :mod:`~.Term_JP_S`'s sum itself.  Renewal declines
    never enter it.  Defined to ``t = proj_len()``, which the pool's roll-forward reads; 0
    before ``t_entry()`` and after that.

    The window is a float (:func:`reinstate_window_m`), so each loop's bound is counted to
    it rather than taken as ``int`` of it: the opening pool's up from 0 while below
    ``W - t`` and the months in force, the frame's back from ``t`` while within ``W`` of
    it and on the books.  Each count runs no further than its loop, and each bound is
    the integer :mod:`~.Term_JP_S`'s ``range`` takes.
    """
    if t < t_entry() or duration_mth(t) > end_mth():
        return 0.0
    rho = reinstate_rate_mth()
    w = reinstate_window_m()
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


def reinstate_rate_mth():
    """rho_m: the monthly reinstatement rate, ``1 - (1 - rho)^(1/12)`` **[std]**.

    Zero unless the module is on.  :func:`proj_len` holds ``reinstate_rate`` to 0 to 1 on
    a reinstatement point, a probability's range: past 1 this has no real value, and below
    0 it is negative.
    """
    return 1.0 - (1.0 - reinstate_rate_eff()) ** (1.0 / 12.0)


def pols_reinstate(t):
    """Reinstatements out of the pool into ``pols_if(t + 1)``: ``lap(t) rho_m``.

    復活 is available for three years against arrears at 年6% compound [S1], on evidence
    of health [S8]; the arrears are not monetized.  Zero in the base run, and outside
    cover, where there is no contract to reinstate into.
    """
    if not is_active(t):
        return 0.0
    return pols_lapse_pool(t) * reinstate_rate_mth()


def pols_lapse_expire(t):
    """Lives leaving the pool in month t because their three-year window has run out.

    The vintage that lapsed ``W`` months before month t, net of the reinstatements taken
    out of it along the way: :mod:`~.Term_JP_S`'s ``pols_lapse(t - W) (1 - rho_m)^W`` where
    that month is on the books, from :func:`t_entry`; where it is before the valuation
    date, the opening pool's vintage ``k = W - t``, ``lapse_pool_init(k)
    (1 - rho_m)^(t + 1)``, the same lives carried on from the valuation instant; and zero
    where the vintage would predate issue.  The window is a float
    (:func:`reinstate_window_m`): which of the three it is is a comparison with it, and the
    month ``t - W`` or the lag ``W - t`` is counted to it, as :func:`pols_lapse_pool`
    counts its bounds, where ``int`` of it would be a call into Python compiled.
    """
    w = reinstate_window_m()
    rho = reinstate_rate_mth()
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


def wop_inc_rate_mth():
    """The monthly 別表4 waiver incidence, ``1 - (1 - wop_inc_rate)^(1/12)`` **[std]**.

    :mod:`~.Term_JP_S`'s formula, uncapped: on a waiver point :func:`proj_len` refuses a
    ``wop_inc_rate`` outside 0 to 1, below which this is negative and past which it has no
    real value.
    """
    return 1.0 - (1.0 - wop_inc_rate) ** (1.0 / 12.0)                # noqa: F821


def wop_rec_rate_mth():
    """The monthly recovery rate out of the waiver state **[std]**; zero in every run.

    :mod:`~.Term_JP_S`'s formula, uncapped, and refused outside 0 to 1 as
    :func:`wop_inc_rate_mth`'s rate is.
    """
    return 1.0 - (1.0 - wop_rec_rate) ** (1.0 / 12.0)                # noqa: F821


def wop_waived_frac_init():
    """u at the valuation instant: the share of the policies in force whose premium is
    waived.

    :func:`wop_waived_frac`'s value entering month 0, read from the model point.  The
    180-day test sits in the trigger, so there is no deferral and no pipeline: a life that
    meets the trigger is waived from the next month.  0 on a point not yet in force or
    without the waiver, which ``Data`` requires.  From ``Data.wop_waived_frac_init``.
    """
    return float(data.wop_waived_frac_init()[idx])                   # noqa: F821


def wop_waived_frac(t):
    """The fraction of in-force policies with premiums waived at the start of month t.

    A two-state incidence chain **[std]**, ``u(t+1) = u(t)(1 - rec_m) + (1 - u(t))
    inc_m``, stepping once a **month**, from :func:`wop_waived_frac_init` at
    :func:`t_entry`, 0 on a point issued at or after the valuation date.  The trigger is an
    **accident** producing a 別表4 state within 180 days [S1][S8][S12][S14], a lower bar
    than the 別表3 test for 高度障害, so this incidence is **not** the 高度障害 incidence.
    ``wop_inc_rate = 0.0008`` is an **arbitrary placeholder**.  At rates from 0 to 1, which
    :func:`proj_len` holds them to, and from an opening share ``Data`` holds to 0 to 1,
    the share stays from 0 to 1.  Zero unless the module is on, and outside cover.
    """
    if not wop() or not is_active(t):
        return 0.0
    if t == t_entry():
        return wop_waived_frac_init()
    u = wop_waived_frac(t - 1)
    return u * (1.0 - wop_rec_rate_mth()) + (1.0 - u) * wop_inc_rate_mth()


def pols_waived(t):
    """In-force policies whose premiums are waived in month t; zero in the base run and
    outside cover."""
    if not is_active(t):
        return 0.0
    return pols_if_at(t, BEF_DECR) * wop_waived_frac(t)                # noqa: F821


def pols_payer(t):
    """In-force policies actually paying premium in month t.

    ``l(t)`` less the waived fraction.  Equal to :func:`pols_if` unless the
    保険料の払込の免除 module is on.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, BEF_DECR) - pols_waived(t)                    # noqa: F821


def ln_cap_binds():
    """Whether the リビング・ニーズ特約 cap would **reduce** a single-contract payment.

    ``sum_assured() > ln_cap``, a **strict** inequality, and False on every shipped model
    point: the ¥30,000,000 cap is per **insured** [S1][S7][S8][S12], exactly reached at the
    composite's ceiling and never reducing anything.  :func:`proj_len` refuses a
    living-needs point where it is True.
    """
    return bool(sum_assured() > ln_cap)                              # noqa: F821


def ln_amount():
    """A: the accelerated amount under リビング・ニーズ特約, ``min(SA, cap)``.

    Zero unless the module is on.  A **partial** acceleration is out of scope and is
    rejected by name, here as in :mod:`~.Term_JP_S`, and by :func:`proj_len` before any
    projection reaches it.
    """
    if not living_needs():
        return 0.0
    if ln_cap_binds():
        raise ValueError(
            "partial acceleration is out of scope: sum_assured exceeds ln_cap, "
            "which leaves a reduced contract in force at a reduced premium")
    return sum_assured()


def ln_available(t):
    """Whether an acceleration can be claimed in month t.

    The rider is barred within **one year** of a non-renewable expiry [S1][S7][S8], the
    last twelve months of cover, ``duration_mth(t) >= end_mth() - 12`` on the policy
    clock, and outside cover.  :func:`proj_len` refuses the module on a 年満了 point under
    ``current_term``, where the frame's end is not a non-renewable expiry.
    """
    return bool(living_needs() and is_active(t)
                and duration_mth(t) < end_mth() - 12)


def ln_share(t):
    """a(t): the share of the month's decrement arriving as an acceleration **[std]**.

    A split of the existing death-and-高度障害 decrement, not an additional incidence.
    ``ln_take_up = 0.10`` is an **arbitrary placeholder**, which :func:`proj_len` holds to
    0 to 1 on a living-needs point, a domain chosen: below 0 the death claims would pass
    the sum assured, and past 1 the accelerations would pass the decrement.
    ``float`` of the Reference, as the compiled model holds it.
    """
    return float(ln_take_up) if ln_available(t) else 0.0            # noqa: F821


def ln_payout_pp(t):
    """The リビング・ニーズ特約 payment per accelerated claim in month t.

    ``A - A i_ln / 2 - six months' premiums on A`` [S1][S7][S8][S12], the premium element
    the month's premium, the column's in the term under way at the valuation date, pro-rated
    by ``A / SA`` **[std]**.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    a = ln_amount()
    if a <= 0.0:
        return 0.0
    return (a * (1.0 - ln_interest_rate * 0.5)                       # noqa: F821
            - 6.0 * premium_mth_pp(t) * a / sum_assured())


def premiums(t):
    """Premium income at the start of month t, an inflow.

    :func:`prem_due_pp` — the instalment the mode makes fall in this month — on the
    policies actually paying, :func:`pols_payer`.
    """
    return prem_due_pp(t) * pols_payer(t)


def claims(t, kind):
    """Benefit outgo at the end of month t, by kind, and the three kinds' total.

    ``DEATH``
        the sum assured on the month's death and 高度障害 claims,
        ``SA (1 - a(t)) D(t)``.

    ``LIVING_NEEDS``
        the discounted リビング・ニーズ特約 acceleration on the share ``a(t)``
        of the same decrement.  Zero in the base run.

    ``LAPSE``
        zero, always: there is no 解約返戻金 and no paid-up value at any
        duration [S1][S4][S6][S8][S9][S10][S13][S14].

    ``ALL``
        the three kinds' total, :mod:`~.Term_JP_S`'s ``claims(t)``, whose ``kind=None``
        sums the three with Python's ``sum``, which compiles to no C.  It is written left
        to right from ``0.0``, ``0.0 + DEATH + LIVING_NEEDS + LAPSE``, which is ``sum``'s
        float wherever at most two kinds are non-zero in a month: ``sum`` carries the
        rounding error of each addition, Neumaier's way, and adds it back once at the end,
        and the error of a single addition, added back, rounds to the sum it came from.
        Here the lapse kind is 0.0 in every month, so at most two kinds are ever non-zero,
        the death claims and the acceleration; and ``0.0 +`` the first kind is ``sum``'s
        start, the int 0, which turns a negative zero to ``0.0``.  So the total is
        :mod:`~.Term_JP_S`'s float in every month.

    These are int References, 0 to 3, named as :mod:`~.Term_JP_S`'s strings (the Space
    docstring's *Codes*), and any other raises.
    """
    if kind == DEATH:                                                # noqa: F821
        return sum_assured() * (1.0 - ln_share(t)) * pols_death(t)
    if kind == LIVING_NEEDS:                                         # noqa: F821
        return ln_payout_pp(t) * ln_share(t) * pols_death(t)
    if kind == LAPSE:                                                # noqa: F821
        return 0.0
    if kind == ALL:                                                  # noqa: F821
        return (0.0 + claims(t, DEATH) + claims(t, LIVING_NEEDS)       # noqa: F821
                + claims(t, LAPSE))                                    # noqa: F821
    raise ValueError("invalid kind")


def claim_expenses(t):
    """ec D(t): the claim handling expense on the month's claims **[std]**.

    ¥30,000 per claim, uninflated, on the whole decrement.
    """
    return expense_claim * pols_death(t)                             # noqa: F821


def inflation_factor(t):
    """The expense inflation factor in month t, ``(1 + pi)^(t // 12)`` **[std]**, pi = 1%.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance charge it inflates is in valuation-date yen, whatever the policy's age, and
    every point of a block inflates alike, stepping on each anniversary of the valuation
    date, in annual steps as :mod:`~.Term_JP_S`'s does.  :mod:`~.Term_JP_S` inflates from
    issue, ``(1 + pi)^(policy_year(t) - 1)``; on a point issued at ``t = 0`` the two are
    the same.

    The exponent is a whole number of years, so the power is real whatever the base.  It
    passes the largest float within the longest frame only where ``inflation_rate`` is
    above about 25,000 a year in size; there the cell raises Python's ``OverflowError`` in
    both engines, as :func:`decline_rate` does.
    """
    base = 1.0 + inflation_rate                                      # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def expenses(t):
    """E0 and e_m(t): acquisition and inflating maintenance expense in month t **[std]**.

    ¥15,000 per policy issued, ``expense_acq * pols_new_biz(t)``: in the issue month,
    never for a point already in force at the valuation date, and not inflated, as in
    ``basiclife.BasicTerm_SE``; :mod:`~.Term_JP_S` charges it on the count at ``t = 0``,
    which on a point issued then is the count issued.  Then ¥4,000 per policy per year,
    ``4,000 / 12`` a month, inflating on the valuation clock, both at the start of the
    month.  No acquisition expense is charged at a 更新.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return (expense_acq * pols_new_biz(t)                            # noqa: F821
            + (expense_maint / 12.0 * inflation_factor(t)            # noqa: F821
               * pols_if_at(t, BEF_DECR)))                             # noqa: F821


def comm_init_pp():
    """c0: initial commission per policy issued **[std]**, 50% of the first year's P_a.

    ``comm_init_rate * 12 P_m(1)``: the first term's premium at today's scale,
    :func:`premium_mth_pp_k` of term 1, which is what a policy issued at or after the
    valuation date pays, where :mod:`~.Term_JP_S` read ``prem_pp(0)``, the premium of
    policy month 0 passed as ``t``.  Charged on new business alone, through
    :func:`pols_new_biz`, and never clawed back, so a point in force needs no record of
    what it paid.
    """
    return comm_init_rate * (12.0 * premium_mth_pp_k(1))             # noqa: F821


def comm_new_term(t):
    """Commission paid at a 更新 **[std]**; zero in the base run.

    Set ``comm_new_term_rate`` to switch it on; it then falls in the first **month** of each
    term after the first, ``duration_mth(t) = (k - 1) 12n`` on the policy clock, charged
    on the annualized premium ``P_a`` of the renewed term.  On a point valued in the first
    month of a renewed term it falls at ``t = 0``, month 0's 更新.  Zero outside cover.
    """
    if comm_new_term_rate <= 0.0 or not is_active(t) or term_index(t) <= 1:  # noqa: F821
        return 0.0
    if duration_mth(t) != (term_index(t) - 1) * term_months():
        return 0.0
    return comm_new_term_rate * prem_pp(t) * pols_if_at(             # noqa: F821
        t, BEF_DECR)                                                   # noqa: F821


def commissions(t):
    """Commission outgo in month t **[std]**.

    The initial commission on the policies issued in the month,
    ``comm_init_pp() * pols_new_biz(t)``, then 5% of premium income from the second policy
    year, ``duration_mth(t) >= 12`` on the policy clock, plus any commission at a 更新
    (off in the base run).  No clawback is modelled: the notes record no Japanese clawback
    evidence.
    """
    init = comm_init_pp() * pols_new_biz(t)
    renew = comm_renewal_rate * premiums(t) if duration_mth(t) >= 12 else 0.0  # noqa: F821
    return init + renew + comm_new_term(t)


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**.

    Premiums less claims, their total ``claims(t, ALL)``, claim expense, maintenance and
    acquisition expense and commission; lapse and the renewal decline act only through
    :func:`pols_if`.
    """
    return (premiums(t) - claims(t, ALL) - claim_expenses(t)          # noqa: F821
            - expenses(t) - commissions(t))


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``l(t) - l'(t+1) - D(t) - lapses - declines + reinstatements``, the notes' identity,
    where ``l'(t+1)`` is the count carried into month t + 1 before its new business,
    ``pols_if_at(t + 1, BEF_NB)``, which is no part of month t's movement: a point issued
    in month t + 1 would otherwise appear to gain lives in month t from nowhere.  On a
    point issued at the valuation date it is :mod:`~.Term_JP_S`'s residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB) - pols_death(t)     # noqa: F821
            - pols_lapse(t) - pols_decline(t) + pols_reinstate(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every month of the frame.

    No argument, one bool over all t.  The tolerance is ``roll_fwd_tol`` times
    ``max(policy_count() + pols_lapse_pool(t_entry()), 1)``, the lives on the books at
    the valuation instant, the policies in force and the lapses the pool holds, since the
    residual accumulates rounding on that many lives, the pool's taken back into the count;
    at one life or fewer it is :mod:`~.Term_JP_S`'s.  A point counting no policy in force
    still carries its pool, and closes on it (JPLIB-SEC-PLAN.md §4, *Settled by
    WholeLife's E step*).  It reads :func:`proj_len` first, as every check does, which
    refuses ``roll_fwd_tol`` and ``cash_tol`` not finite, so that no check answers under a
    tolerance the frame refuses.
    """
    proj_len()
    tol = roll_fwd_tol * max(policy_count() + pols_lapse_pool(t_entry()), 1.0)  # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(proj_len()))


def check_lapse_pool_resid(t):
    """The 復活 pool roll-forward residual in month t; zero everywhere.

    ``lap(t) - lap(t+1) - reinstatements - window expiries + lapses``, closing with the
    module off as well as on, and over the opening vintages as over the frame's.
    """
    return (pols_lapse_pool(t) - pols_lapse_pool(t + 1)
            - pols_reinstate(t) - pols_lapse_expire(t) + pols_lapse(t))


def check_lapse_pool():
    """True when the 復活 pool ledger closes in every month of the frame, to
    ``roll_fwd_tol`` times ``max(policy_count() + pols_lapse_pool(t_entry()), 1)``, the
    lives on the books at the valuation instant, as :func:`check_pols_roll_fwd`'s, which
    reads :func:`proj_len` first as this does."""
    proj_len()
    tol = roll_fwd_tol * max(policy_count() + pols_lapse_pool(t_entry()), 1.0)  # noqa: F821
    return all(abs(check_lapse_pool_resid(t)) <= tol for t in range(proj_len()))


def check_pols_payer_resid(t):
    """The premium-paying population residual in month t; zero everywhere.

    ``l(t) - payers - waived``.
    """
    return pols_if_at(t, BEF_DECR) - pols_payer(t) - pols_waived(t)    # noqa: F821


def check_pols_payer():
    """True when payers and waived lives partition the in-force in every month of the
    frame, to ``roll_fwd_tol`` times ``max(policy_count() + pols_lapse_pool(t_entry()),
    1)``, the lives on the books at the valuation instant, as
    :func:`check_pols_roll_fwd`'s, which reads :func:`proj_len` first as this does."""
    proj_len()
    tol = roll_fwd_tol * max(policy_count() + pols_lapse_pool(t_entry()), 1.0)  # noqa: F821
    return all(abs(check_pols_payer_resid(t)) <= tol for t in range(proj_len()))


def check_prem_level_resid(t):
    """The premium-level residual in month t; zero everywhere.

    ``P_a(t) - P_a(t-1)`` inside a 保険期間, and zero by definition in the first month of a
    term and in the first month on the books, :func:`t_entry`, which reads no month before
    it.  On a point in force the term under way pays the column's premium throughout, and
    each later term today's.
    """
    if t <= t_entry() or term_index(t) != term_index(t - 1):
        return 0.0
    return prem_pp(t) - prem_pp(t - 1)


def check_prem_level():
    """True when the premium is level within every 保険期間 of the projection.

    A per-policy amount, so ``roll_fwd_tol`` unscaled, as in :mod:`~.Term_JP_S`.  It reads
    :func:`proj_len` first, as every check does, which refuses ``roll_fwd_tol`` not finite,
    so that no check answers under a tolerance the frame refuses.
    """
    proj_len()
    return all(abs(check_prem_level_resid(t)) <= roll_fwd_tol      # noqa: F821
               for t in range(proj_len()))


def check_net_cf_resid(t):
    """The published cash flow statement's ledger residual in month t; zero.

    :func:`net_cf` less the sum of the cells ``result_cf()``'s columns publish, in the
    columns' order: :mod:`~.Term_JP_S` reads the columns of ``result_cf()``, a report,
    which no compiled cell calls, and each column holds the cell's value, so the same
    subtractions on the cells are its float.  0 at and past ``proj_len()``, where
    ``result_cf()`` has no row, so that the cell answers in the month after the frame as
    every other cell of ``t`` does.
    """
    if t >= proj_len():
        return 0.0
    return (net_cf(t) - (premiums(t) - claims(t, DEATH)              # noqa: F821
                         - claims(t, LIVING_NEEDS) - claims(t, LAPSE)  # noqa: F821
                         - claim_expenses(t) - expenses(t) - commissions(t)))


def check_net_cf():
    """True when the published cash flow statement adds up in every month of the frame.

    Tested against ``cash_tol`` times ``max(policy_count() + pols_lapse_pool(t_entry()),
    1)``: yen amounts on that many lives, the policies in force and the lapses the pool
    holds at the valuation instant, which come back into cover and pay premiums, re-read
    out of the ``result_cf()`` DataFrame; at one life or fewer it is :mod:`~.Term_JP_S`'s
    tolerance.  It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = cash_tol * max(policy_count() + pols_lapse_pool(t_entry()), 1.0)  # noqa: F821
    return all(abs(check_net_cf_resid(t)) <= tol for t in range(proj_len()))


def result_cf():
    """Result table of cashflows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up
    and sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are :mod:`~.Term_JP_S`'s: ``pols_if`` is the count that weights
    every cash flow on the same row, ``net_cf`` carries the notes' own income-positive sign,
    and ``claims_lapse`` is a column of zeros by product design.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],            # noqa: F821
            "claims_living_needs": [claims(t, LIVING_NEEDS) for t in ts],  # noqa: F821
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

    The same rows as :func:`result_cf`.  :mod:`~.Term_JP_S`'s columns, with
    ``pols_new_biz``, the part of ``pols_if`` issued in month t, second, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it: row by row, ``pols_if`` at
    ``t + 1`` is ``pols_if`` less the month's deaths, lapses and declines, plus its
    reinstatements and the new business of month ``t + 1``.  The rates, the term index
    and the premiums are 0 outside cover, where the model evaluates no rate.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_decline": [pols_decline(t) for t in ts],
            "pols_reinstate": [pols_reinstate(t) for t in ts],
            "pols_lapse_pool": [pols_lapse_pool(t) for t in ts],
            "pols_payer": [pols_payer(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "decline_rate": [decline_rate(t) if is_active(t) else 0.0 for t in ts],
            "term_index": [term_index(t) for t in ts],
            "prem_pp": [prem_pp(t) for t in ts],
            "prem_due_pp": [prem_due_pp(t) for t in ts],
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

LIVING_NEEDS = 1

LAPSE = 2

ALL = 3

issue_age_min = 20

issue_age_max = 65

term_y_min = 10

term_y_max = 10

renew_ceiling_max = 80

mort_be_factor = 0.8

mort_age_shift = 0.0

sel_lapse_lambda = 0.0

sel_lapse_ref = 1.0

decline_base = 0.15

decline_beta = 0.0

decline_max = 0.5

expense_acq = 15000.0

expense_maint = 4000.0

expense_claim = 30000.0

inflation_rate = 0.01

comm_init_rate = 0.5

comm_renewal_rate = 0.05

comm_new_term_rate = 0.0

ln_cap = 30000000.0

ln_interest_rate = 0.02

ln_take_up = 0.1

wop_inc_rate = 0.0008

wop_rec_rate = 0.0

reinstate_rate = 0.1

reinstate_window = 3.0

roll_fwd_tol = 1e-12

cash_tol = 1e-8

pd = ("Module", "pandas")
